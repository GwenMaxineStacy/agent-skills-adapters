#!/usr/bin/env python3
"""Upstream synchronization, programmatic manifest hash updater, and diff guard for agent-skills-adapters.

Checks latest commits on mattpocock/skills and cursor/plugins, programmatically
updates upstream/*.json with verified 64-char SHA-256 hashes (never hand-edited),
and verifies that manifest hash edits match actual upstream Git commit diffs.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

from core import (
    BuildError,
    EXCLUDED_UPSTREAM_PREFIXES,
    REPO_ROOT,
    hash_directory,
    is_valid_git_sha1,
    is_valid_sha256,
    load_all_manifests,
)

HIGH_RISK_PATTERNS = re.compile(
    r"PreToolUse|PostToolUse|--force|git push|delete|deploy|disable-model-invocation|"
    r"settings\.json|secret|token|credentials|autonomous|auto-commit",
    re.I,
)
MEDIUM_RISK_PATTERNS = re.compile(
    r"subagent|Task\b|worktree|model|scripts/|playbooks/|dependencies|openai\.yaml",
    re.I,
)


def git_run(args: list[str], cwd: Path) -> str:
    res = subprocess.run(["git", *args], cwd=str(cwd), capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} failed: {res.stderr.strip()}")
    return res.stdout.strip()


def refresh_cache(repo_url: str, cache_dir: Path, sparse_paths: list[str] | None = None) -> str:
    if not cache_dir.exists():
        cache_dir.parent.mkdir(parents=True, exist_ok=True)
        if sparse_paths:
            git_run(["clone", "-c", "core.autocrlf=false", "--filter=blob:none", "--sparse", repo_url, str(cache_dir.resolve())], cache_dir.parent)
            git_run(["sparse-checkout", "set", "--no-cone", *sparse_paths], cache_dir)
        else:
            git_run(["clone", "-c", "core.autocrlf=false", repo_url, str(cache_dir.resolve())], cache_dir.parent)
    else:
        git_run(["fetch", "origin"], cache_dir)
        # Resolve remote default branch robustly even when HEAD is detached
        remote_head = subprocess.run(
            ["git", "symbolic-ref", "--short", "refs/remotes/origin/HEAD"],
            cwd=str(cache_dir),
            capture_output=True,
            text=True,
        )
        target_ref = remote_head.stdout.strip() if remote_head.returncode == 0 else "origin/main"
        git_run(["checkout", "-B", target_ref.split("/", 1)[-1], target_ref], cache_dir)
    return git_run(["rev-parse", "HEAD"], cache_dir)


def classify_risk(changed_files: list[str], skill_dir: Path) -> str:
    if any(f.endswith((".sh", ".ps1", ".ts", ".js", ".py")) for f in changed_files):
        return "high"
    combined_text = ""
    for rel in changed_files:
        p = skill_dir / rel
        if p.is_file():
            combined_text += p.read_text(encoding="utf-8", errors="replace") + "\n"
    if HIGH_RISK_PATTERNS.search(combined_text):
        return "high"
    if MEDIUM_RISK_PATTERNS.search(combined_text):
        return "medium"
    return "low"


def check_upstream(upstream_cache: Path, fetch: bool = False, repo_root: Path = REPO_ROOT) -> dict[str, Any]:
    manifests = load_all_manifests(repo_root)
    summary: dict[str, Any] = {"sources": {}, "total_changed_skills": 0}

    for m in manifests:
        src = m["source"]
        cdir = upstream_cache / m["cache_dir"]
        if fetch:
            sparse = ["/pstack", "/LICENSE", "/README.md"] if src == "pstack" else None
            latest_sha = refresh_cache(m["repo_url"], cdir, sparse_paths=sparse)
        else:
            latest_sha = git_run(["rev-parse", "HEAD"], cdir) if cdir.exists() else "MISSING_CACHE"

        pinned_sha = m["pinned_sha"]
        skills_root = cdir / m["skills_root"]
        discovered = {
            p.parent.name: p.parent.relative_to(cdir).as_posix()
            for p in sorted(skills_root.rglob("SKILL.md"))
        } if skills_root.exists() else {}

        tracked_ids = {s["id"] for s in m["skills"]}
        new_upstream_skills = sorted(set(discovered) - tracked_ids)
        missing_upstream_skills = sorted(tracked_ids - set(discovered))

        changed_skills = []
        for s in m["skills"]:
            sid = s["id"]
            sdir = cdir / s["upstream_path"]
            if not sdir.is_dir():
                changed_skills.append({"id": sid, "status": "missing_or_moved", "risk": "high"})
                continue
            cur_hashes = hash_directory(sdir, exclude_prefixes=EXCLUDED_UPSTREAM_PREFIXES.get(sid, ()))
            old_hashes = s.get("upstream_hashes", {})
            if cur_hashes != old_hashes:
                changed_files = sorted(
                    (set(cur_hashes) ^ set(old_hashes))
                    | {k for k in set(cur_hashes) & set(old_hashes) if cur_hashes[k] != old_hashes[k]}
                )
                changed_skills.append(
                    {
                        "id": sid,
                        "status": "modified",
                        "changed_files": changed_files,
                        "risk": classify_risk(changed_files, sdir),
                    }
                )

        summary["total_changed_skills"] += len(changed_skills)
        summary["sources"][src] = {
            "repo_url": m["repo_url"],
            "pinned_sha": pinned_sha,
            "latest_sha": latest_sha,
            "sha_changed": pinned_sha != latest_sha,
            "changed_skills": changed_skills,
            "missing_upstream_skills": missing_upstream_skills,
            "new_upstream_skills_count": len(new_upstream_skills),
            "new_upstream_skills_sample": new_upstream_skills[:20],
        }

    return summary


def update_manifests(
    upstream_cache: Path,
    repo_root: Path = REPO_ROOT,
    bump_unchanged_sha: bool = False,
) -> dict[str, Any]:
    """Programmatically update upstream/*.json SHAs and 64-char SHA-256 hashes from upstream_cache."""
    updated_report: dict[str, Any] = {"sources": {}}

    for fname in ("matt.json", "pstack.json"):
        mpath = repo_root / "upstream" / fname
        manifest = json.loads(mpath.read_text(encoding="utf-8"))
        src = manifest["source"]
        cdir = upstream_cache / manifest["cache_dir"]
        if not cdir.exists():
            raise BuildError(f"Missing upstream cache for {src}: {cdir}")

        latest_sha = git_run(["rev-parse", "HEAD"], cdir)
        if not is_valid_git_sha1(latest_sha):
            raise BuildError(f"Invalid git HEAD SHA in {cdir}: {latest_sha!r}")

        changed_skill_ids: list[str] = []
        for s in manifest["skills"]:
            sid = s["id"]
            sdir = cdir / s["upstream_path"]
            if not sdir.is_dir():
                raise BuildError(f"Tracked skill directory missing upstream: {src}/{sid} ({sdir})")
            cur_hashes = hash_directory(sdir, exclude_prefixes=EXCLUDED_UPSTREAM_PREFIXES.get(sid, ()))
            for rel, h_val in cur_hashes.items():
                if not is_valid_sha256(h_val):
                    raise BuildError(f"Computed invalid SHA-256 for {sid}/{rel}: {h_val!r}")
            if cur_hashes != s.get("upstream_hashes", {}):
                s["upstream_hashes"] = cur_hashes
                changed_skill_ids.append(sid)

        if changed_skill_ids or bump_unchanged_sha:
            manifest["pinned_sha"] = latest_sha
            mpath.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

        updated_report["sources"][src] = {
            "pinned_sha": manifest["pinned_sha"],
            "changed_skills": changed_skill_ids,
        }

    return updated_report


def verify_manifest_diff(
    base_manifests: dict[str, dict[str, Any]],
    current_manifests: dict[str, dict[str, Any]],
    upstream_cache: Path,
) -> list[str]:
    """Verify every hash change in upstream/*.json matches actual upstream git changes in old_sha..new_sha."""
    errors: list[str] = []

    for fname in ("matt.json", "pstack.json"):
        if fname not in base_manifests or fname not in current_manifests:
            errors.append(f"Missing manifest {fname} in diff verification")
            continue
        base_m = base_manifests[fname]
        cur_m = current_manifests[fname]
        src = cur_m.get("source", fname)
        old_sha = base_m.get("pinned_sha", "")
        new_sha = cur_m.get("pinned_sha", "")

        if not is_valid_git_sha1(old_sha) or not is_valid_git_sha1(new_sha):
            errors.append(f"[{src}] Invalid 40-char git SHA: old={old_sha!r}, new={new_sha!r}")
            continue

        cdir = upstream_cache / cur_m["cache_dir"]
        upstream_changed_paths: set[str] = set()
        if old_sha != new_sha:
            if not cdir.exists():
                errors.append(f"[{src}] Upstream cache missing for diff check: {cdir}")
                continue
            for sha in (old_sha, new_sha):
                chk = subprocess.run(["git", "cat-file", "-e", f"{sha}^{{commit}}"], cwd=str(cdir), capture_output=True)
                if chk.returncode != 0:
                    subprocess.run(["git", "fetch", "origin", sha], cwd=str(cdir), capture_output=True)
            diff_res = subprocess.run(
                ["git", "diff", "--name-only", old_sha, new_sha],
                cwd=str(cdir),
                capture_output=True,
                text=True,
            )
            if diff_res.returncode != 0:
                errors.append(
                    f"[{src}] Cannot compute upstream git diff {old_sha[:10]}..{new_sha[:10]}: {diff_res.stderr.strip()}"
                )
                continue
            upstream_changed_paths = {line.strip() for line in diff_res.stdout.splitlines() if line.strip()}

        base_skills = {s["id"]: s for s in base_m.get("skills", [])}
        for s in cur_m.get("skills", []):
            sid = s["id"]
            cur_hashes = s.get("upstream_hashes", {})
            for rel, h_val in cur_hashes.items():
                if not is_valid_sha256(h_val):
                    errors.append(f"[{src}/{sid}] Invalid 64-char SHA-256 for '{rel}': {h_val!r}")

            if sid not in base_skills:
                continue
            old_hashes = base_skills[sid].get("upstream_hashes", {})
            if cur_hashes == old_hashes:
                continue

            changed_rels = sorted(
                (set(cur_hashes) ^ set(old_hashes))
                | {k for k in set(cur_hashes) & set(old_hashes) if cur_hashes[k] != old_hashes[k]}
            )
            up_prefix = s["upstream_path"].rstrip("/")
            for rel in changed_rels:
                full_up_path = f"{up_prefix}/{rel}"
                if full_up_path not in upstream_changed_paths:
                    errors.append(
                        f"[{src}/{sid}] Unrelated manifest hash mutation for '{rel}' "
                        f"(not modified in upstream {old_sha[:10]}..{new_sha[:10]})"
                    )

    return errors


def load_manifests_from_git_ref(git_ref: str, repo_root: Path = REPO_ROOT) -> dict[str, dict[str, Any]]:
    loaded: dict[str, dict[str, Any]] = {}
    for fname in ("matt.json", "pstack.json"):
        res = subprocess.run(
            ["git", "show", f"{git_ref}:upstream/{fname}"],
            cwd=str(repo_root),
            capture_output=True,
            text=True,
        )
        if res.returncode != 0:
            raise BuildError(f"Cannot read {git_ref}:upstream/{fname}: {res.stderr.strip()}")
        loaded[fname] = json.loads(res.stdout)
    return loaded


def main() -> int:
    parser = argparse.ArgumentParser(description="Check and sync upstream repositories")
    parser.add_argument(
        "--upstream-cache",
        type=Path,
        default=REPO_ROOT.parent / "_upstream_cache",
    )
    parser.add_argument("--fetch", action="store_true", help="Fetch latest commits from GitHub")
    parser.add_argument(
        "--update-manifests",
        action="store_true",
        help="Programmatically update upstream/*.json SHAs and 64-char SHA-256 hashes",
    )
    parser.add_argument(
        "--verify-manifest-diff",
        type=str,
        default=None,
        metavar="BASE_REF",
        help="Verify manifest hash changes against BASE_REF (e.g. origin/main) match upstream git diffs",
    )
    parser.add_argument("--json", action="store_true", help="Output machine-readable JSON")
    args = parser.parse_args()

    try:
        result = check_upstream(args.upstream_cache, fetch=args.fetch)
        if args.update_manifests:
            result["updated_manifests"] = update_manifests(args.upstream_cache)
        if args.verify_manifest_diff:
            base_m = load_manifests_from_git_ref(args.verify_manifest_diff)
            cur_m = {
                name: json.loads((REPO_ROOT / "upstream" / name).read_text(encoding="utf-8"))
                for name in ("matt.json", "pstack.json")
            }
            diff_errors = verify_manifest_diff(base_m, cur_m, args.upstream_cache)
            if diff_errors:
                for err in diff_errors:
                    print(f"MANIFEST DIFF ERROR: {err}", file=sys.stderr)
                return 1
            result["manifest_diff_verified_against"] = args.verify_manifest_diff

        if args.json:
            print(json.dumps(result, indent=2, ensure_ascii=False))
        else:
            for src, info in result["sources"].items():
                print(
                    f"[{src}] pinned={info['pinned_sha'][:10]} latest={info['latest_sha'][:10]} "
                    f"changed_skills={len(info['changed_skills'])}"
                )
                for cs in info["changed_skills"]:
                    print(f"  - {cs['id']}: {cs['status']} (risk={cs['risk']})")
        return 0
    except Exception as e:
        print(f"SYNC FAILED: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
