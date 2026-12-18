"""Core deep module for agent-skills-adapters.

Handles manifest loading, SHA-256 hashing, SKILL.md frontmatter parsing,
lossless agents/openai.yaml merging, strict patch application, and atomic
directory swaps with rollback support.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Any

import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
UPSTREAM_DIR = REPO_ROOT / "upstream"
LOCALES_DIR = REPO_ROOT / "locales" / "zh-CN"
PATCHES_DIR = REPO_ROOT / "patches"
SKILLS_OUT_DIR = REPO_ROOT / "skills"
DOCS_DIR = REPO_ROOT / "docs"
LICENSES_DIR = REPO_ROOT / "licenses"

EXPECTED_TOTAL_SKILLS = 53
EXPECTED_MATT_COUNT = 39
EXPECTED_PSTACK_COUNT = 14

# Exclude upstream self-test fixture corpora unneeded at runtime (also keeps statechart under Magpie's 200-file UI cap)
EXCLUDED_UPSTREAM_PREFIXES: dict[str, tuple[str, ...]] = {
    "statechart": ("scripts/test/",),
}


class BuildError(RuntimeError):
    """Raised when a build, hash check, or patch operation fails."""


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def hash_directory(
    directory: Path,
    exclude: set[str] | None = None,
    exclude_prefixes: tuple[str, ...] = (),
) -> dict[str, str]:
    exclude = exclude or set()
    hashes: dict[str, str] = {}
    for p in sorted(directory.rglob("*")):
        if not p.is_file():
            continue
        rel = p.relative_to(directory).as_posix()
        if rel in exclude or any(rel.startswith(pref) for pref in exclude_prefixes):
            continue
        hashes[rel] = sha256_file(p)
    return hashes


def parse_frontmatter(text: str) -> tuple[dict[str, Any], str]:
    """Parse YAML frontmatter from SKILL.md. Raises ValueError if malformed."""
    m = re.match(r"^---\r?\n(.*?)\r?\n---\r?\n?", text, re.S)
    if not m:
        raise ValueError("Missing or unterminated YAML frontmatter")
    fm = yaml.safe_load(m.group(1))
    if not isinstance(fm, dict):
        raise ValueError("YAML frontmatter did not parse to a mapping")
    return fm, text[m.end() :]


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def load_all_manifests(repo_root: Path = REPO_ROOT) -> list[dict[str, Any]]:
    manifests = []
    for name in ("matt.json", "pstack.json"):
        p = repo_root / "upstream" / name
        manifests.append(load_json(p))
    return manifests


def load_all_locales(repo_root: Path = REPO_ROOT) -> dict[str, dict[str, Any]]:
    combined: dict[str, dict[str, Any]] = {}
    for name in ("matt.json", "pstack.json"):
        data = load_json(repo_root / "locales" / "zh-CN" / name)
        for sid, meta in data["skills"].items():
            if sid in combined:
                raise BuildError(f"Duplicate locale skill id: {sid}")
            combined[sid] = meta
    return combined


def format_openai_short_description(display_name: str, short_description: str) -> str:
    """Prefix short_description with display_name so clients that show only ID + shortDescription (e.g. Orca) display both."""
    prefix = f"{display_name}｜"
    if short_description.startswith(prefix):
        return short_description
    return f"{prefix}{short_description}"


def merge_openai_yaml(
    existing_yaml_text: str | None,
    display_name: str,
    short_description: str,
    disable_model_invocation: bool,
) -> str:
    """Losslessly update or create agents/openai.yaml with zh-CN display fields."""
    data: dict[str, Any] = {}
    if existing_yaml_text:
        parsed = yaml.safe_load(existing_yaml_text)
        if isinstance(parsed, dict):
            data = parsed

    iface = data.get("interface")
    if not isinstance(iface, dict):
        iface = {}
    iface["display_name"] = display_name
    iface["short_description"] = format_openai_short_description(display_name, short_description)
    data["interface"] = iface

    # Preserve existing policy; if creating from scratch and SKILL.md disables model invocation, mirror it.
    if existing_yaml_text is None and disable_model_invocation:
        policy = data.get("policy")
        if not isinstance(policy, dict):
            policy = {}
        policy.setdefault("allow_implicit_invocation", False)
        data["policy"] = policy

    return yaml.safe_dump(
        data,
        allow_unicode=True,
        sort_keys=False,
        default_flow_style=False,
        width=1000,
    )


def apply_patches_strict(skill_dir: Path, patch_dir: Path) -> list[str]:
    """Strictly apply unified diff patches and additions. Fails loudly on mismatch."""
    applied: list[str] = []
    if not patch_dir.exists():
        return applied

    # 1. Copy explicit additions (new files such as PowerShell counterparts)
    additions_dir = patch_dir / "additions"
    if additions_dir.exists():
        for src in sorted(additions_dir.rglob("*")):
            if not src.is_file():
                continue
            rel = src.relative_to(additions_dir)
            dst = skill_dir / rel
            if dst.exists():
                raise BuildError(f"Addition target already exists: {dst}")
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
            applied.append(f"add:{rel.as_posix()}")

    # 2. Apply *.patch files in lexicographical order with strict git apply --check
    for patch_file in sorted(patch_dir.glob("*.patch")):
        check = subprocess.run(
            ["git", "apply", "--check", "--whitespace=nowarn", str(patch_file.resolve())],
            cwd=str(skill_dir),
            capture_output=True,
            text=True,
        )
        if check.returncode != 0:
            raise BuildError(
                f"Patch failed strict check ({patch_file.name}): {check.stderr.strip()}"
            )
        res = subprocess.run(
            ["git", "apply", "--whitespace=nowarn", str(patch_file.resolve())],
            cwd=str(skill_dir),
            capture_output=True,
            text=True,
        )
        if res.returncode != 0:
            raise BuildError(
                f"Patch failed to apply ({patch_file.name}): {res.stderr.strip()}"
            )
        applied.append(f"patch:{patch_file.name}")

    return applied


def atomic_swap_dir(staged_dir: Path, target_dir: Path, backup_dir: Path | None = None) -> None:
    """Replace target_dir with staged_dir atomically (with optional backup for rollback)."""
    target_dir.parent.mkdir(parents=True, exist_ok=True)
    tmp_old: Path | None = None
    if target_dir.exists():
        if backup_dir is not None:
            if backup_dir.exists():
                shutil.rmtree(backup_dir)
            shutil.move(str(target_dir), str(backup_dir))
        else:
            tmp_old = Path(tempfile.mkdtemp(prefix=".old_", dir=str(target_dir.parent)))
            shutil.rmtree(tmp_old)
            shutil.move(str(target_dir), str(tmp_old))
    try:
        shutil.move(str(staged_dir), str(target_dir))
    except Exception:
        # Attempt recovery if move failed
        if backup_dir is not None and backup_dir.exists() and not target_dir.exists():
            shutil.move(str(backup_dir), str(target_dir))
        elif tmp_old is not None and tmp_old.exists() and not target_dir.exists():
            shutil.move(str(tmp_old), str(target_dir))
        raise
    finally:
        if tmp_old is not None and tmp_old.exists():
            shutil.rmtree(tmp_old, ignore_errors=True)
