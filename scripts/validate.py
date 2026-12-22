#!/usr/bin/env python3
"""Static and clean-room tree validator for agent-skills-adapters.

Checks all 18 invariants required for release readiness, including:
- 40-char git commit SHAs and 64-char lowercase hex SHA-256 manifest validation
- Exact patch-target accounting (unpatched files inside patched skills must still match upstream byte-for-byte; no extra files allowed)
- Full clean-room reconstruction & file-by-file comparison against skills/ and docs/CHEATSHEET.zh-CN.md whenever upstream_cache is available
- Optional --diff-base manifest drift check against unrelated hash edits
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
import tempfile
from pathlib import Path

import yaml

from build import RELEASE_CHEATSHEET_REL, stage_expected_skills
from core import (
    BuildError,
    EXPECTED_MATT_COUNT,
    EXPECTED_PSTACK_COUNT,
    EXPECTED_TOTAL_SKILLS,
    REPO_ROOT,
    format_openai_short_description,
    hash_directory,
    inspect_patch_targets,
    is_valid_git_sha1,
    is_valid_sha256,
    load_all_locales,
    load_all_manifests,
    parse_frontmatter,
)
from sync_upstream import load_manifests_from_git_ref, verify_manifest_diff

SECRET_PATTERNS = [
    re.compile(r"ghp_[A-Za-z0-9]{20,}"),
    re.compile(r"gho_[A-Za-z0-9]{20,}"),
    re.compile(r"github_pat_[A-Za-z0-9_]{20,}"),
    re.compile(r"sk-[A-Za-z0-9]{20,}"),
    re.compile(r"AIza[0-9A-Za-z\-_]{35}"),
    re.compile(r"-----BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY-----"),
]

MD_LINK_RE = re.compile(r"\[[^\]]+\]\(([^)#\s]+)\)")
DEFAULT_UPSTREAM_CACHE = REPO_ROOT.parent / "_upstream_cache"


def validate_repo(
    repo_root: Path = REPO_ROOT,
    upstream_cache: Path | None = DEFAULT_UPSTREAM_CACHE,
    require_upstream_cache: bool = False,
    diff_base: str | None = None,
) -> list[str]:
    errors: list[str] = []

    # 1. Licenses exist
    for lic in ("MATT-POCOCK-MIT.txt", "LAUREN-TAN-PSTACK-MIT.txt"):
        p = repo_root / "licenses" / lic
        if not p.is_file() or "MIT License" not in p.read_text(encoding="utf-8"):
            errors.append(f"Missing or invalid license file: {lic}")

    manifests = load_all_manifests(repo_root)
    locales = load_all_locales(repo_root)

    all_skills: list[tuple[dict, dict]] = []
    seen_ids: set[str] = set()
    counts = {}

    for m in manifests:
        src = m["source"]
        pinned_sha = m.get("pinned_sha")
        if not is_valid_git_sha1(pinned_sha):
            errors.append(f"[{src}] Invalid 40-char lowercase hex pinned_sha: {pinned_sha!r}")
        counts[src] = len(m["skills"])
        for s in m["skills"]:
            sid = s["id"]
            if sid in seen_ids:
                errors.append(f"Duplicate skill id in manifests: {sid}")
            seen_ids.add(sid)
            all_skills.append((m, s))

    if len(all_skills) != EXPECTED_TOTAL_SKILLS:
        errors.append(f"Expected {EXPECTED_TOTAL_SKILLS} skills, found {len(all_skills)}")
    if counts.get("matt") != EXPECTED_MATT_COUNT:
        errors.append(f"Expected {EXPECTED_MATT_COUNT} Matt skills, found {counts.get('matt')}")
    if counts.get("pstack") != EXPECTED_PSTACK_COUNT:
        errors.append(f"Expected {EXPECTED_PSTACK_COUNT} pstack skills, found {counts.get('pstack')}")

    skills_dir = repo_root / "skills"
    if not skills_dir.is_dir():
        errors.append("skills/ directory does not exist (run scripts/build.py first)")
        return errors

    actual_skill_dirs = sorted(p.name for p in skills_dir.iterdir() if p.is_dir())
    if set(actual_skill_dirs) != seen_ids:
        errors.append(
            f"skills/ directory mismatch: extra={sorted(set(actual_skill_dirs)-seen_ids)}, "
            f"missing={sorted(seen_ids-set(actual_skill_dirs))}"
        )

    for m, s in all_skills:
        sid = s["id"]
        src_key = m["source"]
        sdir = skills_dir / sid
        if not sdir.is_dir():
            errors.append(f"[{sid}] Built directory missing")
            continue

        # Validate every upstream_hashes entry format (64-char lowercase hex SHA-256)
        upstream_hashes = s.get("upstream_hashes", {})
        if not isinstance(upstream_hashes, dict) or not upstream_hashes:
            errors.append(f"[{sid}] Missing or empty upstream_hashes in manifest")
            upstream_hashes = {}
        for rel_k, h_val in upstream_hashes.items():
            if not is_valid_sha256(h_val):
                errors.append(
                    f"[{sid}] Invalid 64-char lowercase hex SHA-256 for '{rel_k}': {h_val!r}"
                )

        # Locale checks
        loc = locales.get(sid)
        if not loc:
            errors.append(f"[{sid}] Missing zh-CN locale entry")
            continue
        for req_k in ("display_name", "short_description", "category", "when_to_use", "example"):
            if not isinstance(loc.get(req_k), str) or not loc[req_k].strip():
                errors.append(f"[{sid}] Missing/empty locale field: {req_k}")

        # SKILL.md checks
        skill_md = sdir / "SKILL.md"
        if not skill_md.is_file():
            errors.append(f"[{sid}] Missing SKILL.md")
            continue
        text = skill_md.read_text(encoding="utf-8")
        try:
            fm, body = parse_frontmatter(text)
        except Exception as e:
            errors.append(f"[{sid}] Invalid SKILL.md frontmatter: {e}")
            continue

        if fm.get("name") != sid:
            errors.append(f"[{sid}] Frontmatter name '{fm.get('name')}' != directory id '{sid}'")
        if not fm.get("description") or not isinstance(fm["description"], str):
            errors.append(f"[{sid}] Missing/invalid frontmatter description")

        expected_dmi = bool(s.get("disable_model_invocation", False)) and sid not in json.loads((repo_root / "upstream/implicit.json").read_text(encoding="utf-8"))
        actual_dmi = bool(fm.get("disable-model-invocation", False))
        if expected_dmi != actual_dmi:
            errors.append(
                f"[{sid}] disable-model-invocation drifted: expected={expected_dmi}, actual={actual_dmi}"
            )

        # Verify agents/openai.yaml
        oy_path = sdir / "agents" / "openai.yaml"
        if not oy_path.is_file():
            errors.append(f"[{sid}] Missing agents/openai.yaml")
        else:
            try:
                oy = yaml.safe_load(oy_path.read_text(encoding="utf-8"))
                iface = oy.get("interface", {})
                if iface.get("display_name") != loc["display_name"]:
                    errors.append(f"[{sid}] openai.yaml display_name mismatch")
                expected_sd = format_openai_short_description(loc["display_name"], loc["short_description"])
                if iface.get("short_description") != expected_sd:
                    errors.append(f"[{sid}] openai.yaml short_description mismatch")
                if not expected_dmi and oy.get("policy", {}).get("allow_implicit_invocation") is False:
                    errors.append(f"[{sid}] implicit invocation blocked")
                if expected_dmi:
                    pol = oy.get("policy", {})
                    if pol.get("allow_implicit_invocation") is not False:
                        errors.append(f"[{sid}] openai.yaml missing policy.allow_implicit_invocation: false")
            except Exception as e:
                errors.append(f"[{sid}] Invalid agents/openai.yaml: {e}")

        # Verify relative markdown links inside SKILL.md point to existing files (ignoring code spans/fences)
        body_no_code = re.sub(r"```.*?```", "", body, flags=re.S)
        body_no_code = re.sub(r"`[^`]+`", "", body_no_code)
        for target in MD_LINK_RE.findall(body_no_code):
            if target.startswith(("http://", "https://", "mailto:", "../")):
                continue
            ref_path = (sdir / target).resolve()
            if not ref_path.exists():
                errors.append(f"[{sid}] Broken relative link in SKILL.md: {target}")

        # Exact patch-target accounting: even in patched skills, unpatched files MUST match upstream_hashes,
        # and no undocumented extra files may exist.
        actual_hashes = hash_directory(sdir)
        patch_dir = repo_root / "patches" / src_key / sid
        try:
            patched_targets, added_targets = inspect_patch_targets(patch_dir)
        except BuildError as e:
            errors.append(f"[{sid}] {e}")
            patched_targets, added_targets = set(), set()

        has_patch = bool(patched_targets or added_targets)
        if has_patch and not (patch_dir / "README.md").is_file():
            errors.append(f"[{sid}] Patch directory missing README.md explanation")

        expected_built_files = set(upstream_hashes) | added_targets | {"agents/openai.yaml"}
        extra_built_files = sorted(set(actual_hashes) - expected_built_files)
        if extra_built_files:
            errors.append(f"[{sid}] Unexpected extra file(s) in built skill: {extra_built_files}")

        for added_rel in sorted(added_targets):
            if added_rel not in actual_hashes:
                errors.append(f"[{sid}] Declared patch addition missing from built skill: {added_rel}")

        for patched_rel in sorted(patched_targets):
            if patched_rel not in upstream_hashes:
                errors.append(f"[{sid}] Patch targets non-upstream file: {patched_rel}")

        for rel, up_hash in upstream_hashes.items():
            if rel == "agents/openai.yaml":
                continue
            cur_hash = actual_hashes.get(rel)
            if cur_hash is None:
                errors.append(f"[{sid}] Upstream file missing from build: {rel}")
            elif rel not in patched_targets and cur_hash != up_hash:
                errors.append(f"[{sid}] Unpatched file differs from upstream hash: {rel}")

        # Secret scan across text files
        for p in sdir.rglob("*"):
            if not p.is_file() or p.suffix.lower() in {".png", ".jpg", ".gif", ".webp", ".pdf"}:
                continue
            content = p.read_text(encoding="utf-8", errors="replace")
            for pat in SECRET_PATTERNS:
                if pat.search(content):
                    errors.append(f"[{sid}] Potential secret detected in {p.relative_to(sdir)}")

    # Clean-room full-tree reconstruction & byte-for-byte comparison against skills/ and CHEATSHEET
    if require_upstream_cache and (upstream_cache is None or not upstream_cache.is_dir()):
        errors.append(f"Required upstream cache directory not found: {upstream_cache}")
    elif not errors and upstream_cache is not None and upstream_cache.is_dir():
        clean_tmp = Path(tempfile.mkdtemp(prefix=".validate_cleanroom_"))
        try:
            expected_skills_dir = clean_tmp / "skills"
            scratch_dir = clean_tmp / "scratch"
            scratch_dir.mkdir(parents=True, exist_ok=True)
            _, expected_cheatsheet = stage_expected_skills(
                upstream_cache=upstream_cache,
                staged_skills=expected_skills_dir,
                scratch_root=scratch_dir,
                repo_root=repo_root,
                verify_hashes=True,
            )
            for _, s in all_skills:
                sid = s["id"]
                exp_map = hash_directory(expected_skills_dir / sid)
                act_map = hash_directory(skills_dir / sid)
                if exp_map != act_map:
                    diff_files = sorted(
                        (set(exp_map) ^ set(act_map))
                        | {k for k in set(exp_map) & set(act_map) if exp_map[k] != act_map[k]}
                    )
                    errors.append(
                        f"[{sid}] Published directory diverges from clean-room build on: {diff_files}"
                    )

            cs_path = repo_root / RELEASE_CHEATSHEET_REL
            if not cs_path.is_file():
                errors.append(f"Missing generated cheatsheet: {RELEASE_CHEATSHEET_REL}")
            elif cs_path.read_text(encoding="utf-8") != expected_cheatsheet:
                errors.append(f"{RELEASE_CHEATSHEET_REL} is out of sync with upstream/locales metadata")
        except BuildError as e:
            errors.append(f"Clean-room reconstruction failed: {e}")
        finally:
            shutil.rmtree(clean_tmp, ignore_errors=True)

    # Optional git diff-base check against unrelated manifest hash edits
    if diff_base:
        if upstream_cache is None or not upstream_cache.is_dir():
            errors.append(f"--diff-base requires a valid --upstream-cache: {upstream_cache}")
        else:
            try:
                base_m = load_manifests_from_git_ref(diff_base, repo_root=repo_root)
                cur_m = {
                    name: json.loads((repo_root / "upstream" / name).read_text(encoding="utf-8"))
                    for name in ("matt.json", "pstack.json")
                }
                errors.extend(verify_manifest_diff(base_m, cur_m, upstream_cache))
            except BuildError as e:
                errors.append(str(e))

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate built skills and metadata")
    parser.add_argument(
        "--upstream-cache",
        type=Path,
        default=DEFAULT_UPSTREAM_CACHE,
        help="Path containing cloned upstream repositories for clean-room tree verification",
    )
    parser.add_argument(
        "--no-upstream-cache",
        action="store_true",
        help="Run offline static & patch-target validation without clean-room upstream comparison",
    )
    parser.add_argument(
        "--require-upstream-cache",
        action="store_true",
        help="Fail if --upstream-cache is absent",
    )
    parser.add_argument(
        "--diff-base",
        type=str,
        default=None,
        help="Git ref (e.g. origin/main) to verify manifest hash changes against upstream git diffs",
    )
    args = parser.parse_args()

    cache_arg = None if args.no_upstream_cache else args.upstream_cache
    errors = validate_repo(
        upstream_cache=cache_arg,
        require_upstream_cache=args.require_upstream_cache,
        diff_base=args.diff_base,
    )
    if errors:
        print(f"VALIDATION FAILED ({len(errors)} errors):", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1
    mode_note = (
        "with clean-room upstream tree comparison"
        if (cache_arg is not None and cache_arg.is_dir())
        else "offline static + patch-target mode"
    )
    print(
        f"VALIDATION PASSED ({mode_note}): all 97 skills, 64-char SHA-256 hashes, frontmatter, "
        "openai.yaml, patch targets, links, licenses, and secret scans clean."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
