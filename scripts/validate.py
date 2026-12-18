#!/usr/bin/env python3
"""Static validator for agent-skills-adapters.

Checks all 16 static invariants required for release readiness.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

import yaml

from core import (
    EXPECTED_MATT_COUNT,
    EXPECTED_PSTACK_COUNT,
    EXPECTED_TOTAL_SKILLS,
    REPO_ROOT,
    hash_directory,
    load_all_locales,
    format_openai_short_description,
    load_all_manifests,
    parse_frontmatter,
)

SECRET_PATTERNS = [
    re.compile(r"ghp_[A-Za-z0-9]{20,}"),
    re.compile(r"github_pat_[A-Za-z0-9_]{20,}"),
    re.compile(r"sk-[A-Za-z0-9]{20,}"),
    re.compile(r"AIza[0-9A-Za-z\-_]{35}"),
    re.compile(r"-----BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY-----"),
]

MD_LINK_RE = re.compile(r"\[[^\]]+\]\(([^)#\s]+)\)")


def validate_repo(repo_root: Path = REPO_ROOT) -> list[str]:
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

        # Verify invocation policy preserved
        expected_dmi = bool(s.get("disable_model_invocation", False))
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
                if expected_dmi:
                    pol = oy.get("policy", {})
                    if pol.get("allow_implicit_invocation") is not False:
                        errors.append(f"[{sid}] openai.yaml missing policy.allow_implicit_invocation: false")
            except Exception as e:
                errors.append(f"[{sid}] Invalid agents/openai.yaml: {e}")

        # Verify relative markdown links inside SKILL.md point to existing files (ignoring fenced/inline code examples)
        body_no_code = re.sub(r"```.*?```", "", body, flags=re.S)
        body_no_code = re.sub(r"`[^`]+`", "", body_no_code)
        for target in MD_LINK_RE.findall(body_no_code):
            if target.startswith(("http://", "https://", "mailto:", "../")):
                continue
            ref_path = (sdir / target).resolve()
            if not ref_path.exists():
                errors.append(f"[{sid}] Broken relative link in SKILL.md: {target}")

        # Verify unmodified files match upstream hashes; modified files have patch docs
        actual_hashes = hash_directory(sdir)
        upstream_hashes = s.get("upstream_hashes", {})
        patch_dir = repo_root / "patches" / src_key / sid
        has_patch = patch_dir.is_dir() and (
            any(patch_dir.glob("*.patch")) or (patch_dir / "additions").is_dir()
        )
        if has_patch and not (patch_dir / "README.md").is_file():
            errors.append(f"[{sid}] Patch directory missing README.md explanation")

        for rel, up_hash in upstream_hashes.items():
            if rel == "agents/openai.yaml":
                continue
            cur_hash = actual_hashes.get(rel)
            if cur_hash is None:
                errors.append(f"[{sid}] Upstream file missing from build: {rel}")
            elif cur_hash != up_hash and not has_patch:
                errors.append(f"[{sid}] Unpatched file differs from upstream hash: {rel}")

        # Secret scan across text files
        for p in sdir.rglob("*"):
            if not p.is_file() or p.suffix.lower() in {".png", ".jpg", ".gif", ".webp", ".pdf"}:
                continue
            content = p.read_text(encoding="utf-8", errors="replace")
            for pat in SECRET_PATTERNS:
                if pat.search(content):
                    errors.append(f"[{sid}] Potential secret detected in {p.relative_to(sdir)}")

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate built skills and metadata")
    parser.parse_args()
    errors = validate_repo()
    if errors:
        print(f"VALIDATION FAILED ({len(errors)} errors):", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1
    print("VALIDATION PASSED: all 53 skills, hashes, frontmatter, openai.yaml, links, licenses, and secret scans clean.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
