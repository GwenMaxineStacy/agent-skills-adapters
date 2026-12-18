#!/usr/bin/env python3
"""Upstream synchronization and diff analyzer for agent-skills-adapters.

Checks latest commits on mattpocock/skills and cursor/plugins, compares against
pinned SHAs and file hashes in upstream/*.json, classifies change risk (low/medium/high),
and reports added/removed/renamed upstream skills without mutating main automatically.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

from core import EXCLUDED_UPSTREAM_PREFIXES, REPO_ROOT, hash_directory, load_all_manifests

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
            git_run(["clone", "--depth", "1", "--filter=blob:none", "--sparse", repo_url, str(cache_dir)], cache_dir.parent)
            git_run(["sparse-checkout", "set", "--no-cone", *sparse_paths], cache_dir)
        else:
            git_run(["clone", "--depth", "1", repo_url, str(cache_dir)], cache_dir.parent)
    else:
        git_run(["fetch", "--depth", "1", "origin"], cache_dir)
        branch = git_run(["symbolic-ref", "--short", "HEAD"], cache_dir)
        git_run(["reset", "--hard", f"origin/{branch}"], cache_dir)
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


def main() -> int:
    parser = argparse.ArgumentParser(description="Check upstream repositories for updates")
    parser.add_argument(
        "--upstream-cache",
        type=Path,
        default=REPO_ROOT.parent / "_upstream_cache",
    )
    parser.add_argument("--fetch", action="store_true", help="Fetch latest commits from GitHub")
    parser.add_argument("--json", action="store_true", help="Output machine-readable JSON")
    args = parser.parse_args()

    result = check_upstream(args.upstream_cache, fetch=args.fetch)
    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        for src, info in result["sources"].items():
            print(f"[{src}] pinned={info['pinned_sha'][:10]} latest={info['latest_sha'][:10]} changed_skills={len(info['changed_skills'])}")
            for cs in info["changed_skills"]:
                print(f"  - {cs['id']}: {cs['status']} (risk={cs['risk']})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
