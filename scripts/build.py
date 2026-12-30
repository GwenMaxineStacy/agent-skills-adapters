#!/usr/bin/env python3
"""Deterministic, atomic builder and release-bundle rollback manager for agent-skills-adapters.

Builds skills/<skill-id>/ from pinned upstream caches, applies strict patches,
merges zh-CN agents/openai.yaml metadata, and regenerates docs/CHEATSHEET.zh-CN.md.
Supports full consistent bundle rollback (.release.last-good) and verified Git ref restoration.
"""

from __future__ import annotations

import argparse
import json
import yaml
import shutil
import subprocess
import sys
import tarfile
import tempfile
from io import BytesIO
from pathlib import Path

from core import (
    BuildError,
    EXCLUDED_UPSTREAM_PREFIXES,
    REPO_ROOT,
    apply_patches_strict,
    atomic_swap_dir,
    hash_directory,
    is_valid_git_sha1,
    is_valid_sha256,
    load_all_locales,
    load_all_manifests,
    merge_openai_yaml,
    parse_frontmatter,
    resolve_upstream_repo_at_sha,
    safe_extract_tar,
)

RELEASE_COUPLED_DIRS = ("skills", "upstream", "locales", "patches")
RELEASE_CHEATSHEET_REL = Path("docs") / "CHEATSHEET.zh-CN.md"

CATEGORY_ORDER = [
    "需求表达",
    "需求澄清",
    "项目理解",
    "架构设计",
    "领域建模",
    "功能开发",
    "Bug 调查",
    "测试驱动开发",
    "代码审查",
    "多 Agent 协作",
    "性能优化",
    "自动化验收",
    "文档编写",
    "项目维护",
    "经验总结",
]

CONFUSING_PAIRS = [
    ("how vs why", "`how` 查“现在代码怎么运行、归哪一层管”；`why` 查 Git 提交与 PR 记录里的“当初为什么这么设计”。"),
    ("sharpen vs reframe", "`sharpen` 在现有需求上提高深度与可验证标准；`reframe` 帮你把模糊描述翻译成准确的专业术语并借用相邻领域成熟解法。"),
    ("arena vs interrogate", "`arena` 让多个独立候选并行产出实现/方案再择优嫁接；`interrogate` 让多个对抗审查者专门找茬并只保留实测复现的缺陷，不做修复。"),
    ("blast-radius vs code-review", "`blast-radius` 专注排查 diff 之外的隐式破坏并用实测代码证明“安全前提”；`code-review` 并行对照仓库规范与需求规约做全面审查。"),
    ("correct vs diagnosing-bugs", "`diagnosing-bugs` 解决眼前单个疑难 Bug（先建复现回路再定位）；`correct` 针对反复出现的错误类型，升级为架构/类型/Lint/测试级长期防线。"),
    ("create-verification-skill vs maintain-verification-skill", "`create-verification-skill` 从零为项目生成可实跑取证的验收技能和功能地图；`maintain-verification-skill` 在业务演进后巡检并修复过时的地图和脚本。"),
    ("poteto-mode vs software-factory", "`poteto-mode` 是单任务/多阶段实时开发的端到端工程模式与剧本库；`software-factory` 是设计“工单 → 自动执行器 → 审查刹车 → 合并”整套自动化研发工厂的架构语言。"),
    ("handoff vs claude-handoff", "`handoff` 生成跨客户端通用的交接摘要文档；`claude-handoff` 是 Claude Code 专属版本，会直接调用 `claude --bg` 拉起后台会话。"),
    ("grill-me vs grill-with-docs vs grilling", "`grilling` 是底层追问引擎（模型可自动触发）；`grill-me` 是手动触发的纯方案拷打；`grill-with-docs` 在拷打的同时把敲定的概念和决策直接落盘成术语表与 ADR。"),
]


def generate_cheatsheet(manifests: list[dict], locales: dict[str, dict]) -> str:
    rows_by_cat: dict[str, list[dict]] = {c: [] for c in CATEGORY_ORDER}
    for m in manifests:
        author_label = m["author"]
        for s in m["skills"]:
            sid = s["id"]
            loc = locales[sid]
            cat = loc["category"]
            if cat not in rows_by_cat:
                rows_by_cat[cat] = []
            rows_by_cat[cat].append(
                {
                    "id": sid,
                    "display_name": loc["display_name"],
                    "short_description": loc["short_description"],
                    "when_to_use": loc["when_to_use"],
                    "example": loc["example"],
                    "author": author_label,
                    "compat": f"{s['audit_class']} 类（{s['compat_summary']}）",
                }
            )

    lines = [
        "# 95 个 Agent Skills 中文使用速查表",
        "",
        "> 本文件由 `scripts/build.py` 从 `upstream/*.json` 与 `locales/zh-CN/*.json` 自动生成，请勿手工编辑。",
        "",
        "## 按使用场景分类",
        "",
    ]

    # Keep the preferred order, then include new categories in manifest order.
    for cat, items in rows_by_cat.items():
        if not items:
            continue
        lines.append(f"### {cat}（{len(items)}）")
        lines.append("")
        lines.append("| 英文 ID | 中文名称 | 通俗解释 | 什么时候使用 | 使用示例 | 作者 | 兼容性 |")
        lines.append("|---|---|---|---|---|---|---|")
        for it in sorted(items, key=lambda x: x["id"]):
            lines.append(
                f"| `{it['id']}` | {it['display_name']} | {it['short_description']} | "
                f"{it['when_to_use']} | {it['example']} | {it['author']} | {it['compat']} |"
            )
        lines.append("")

    lines.append("## 容易混淆的技能对比")
    lines.append("")
    for pair, desc in CONFUSING_PAIRS:
        lines.append(f"- **{pair}**：{desc}")
    lines.append("")
    return "\n".join(lines)


def stage_expected_skills(
    upstream_cache: Path,
    staged_skills: Path,
    scratch_root: Path,
    repo_root: Path = REPO_ROOT,
    verify_hashes: bool = True,
) -> tuple[dict[str, list[str]], str]:
    """Reconstruct all 95 expected skill directories and expected cheatsheet text into staged_skills."""
    manifests = load_all_manifests(repo_root)
    locales = load_all_locales(repo_root)
    staged_skills.mkdir(parents=True, exist_ok=True)
    report: dict[str, list[str]] = {}

    for manifest in manifests:
        source_key = manifest["source"]
        pinned_sha = manifest.get("pinned_sha", "")
        if not is_valid_git_sha1(pinned_sha):
            raise BuildError(f"[{source_key}] Invalid 40-char lowercase hex pinned_sha: {pinned_sha!r}")

        repo_cache = resolve_upstream_repo_at_sha(
            upstream_cache / manifest["cache_dir"],
            pinned_sha,
            scratch_root,
        )

        for skill in manifest["skills"]:
            sid = skill["id"]
            if sid not in locales:
                raise BuildError(f"Missing zh-CN locale metadata for skill: {sid}")

            src_dir = repo_cache / skill["upstream_path"]
            if not src_dir.is_dir():
                raise BuildError(f"Upstream skill path missing: {src_dir}")

            excl_prefixes = EXCLUDED_UPSTREAM_PREFIXES.get(sid, ())

            if verify_hashes and "upstream_hashes" in skill:
                expected_hashes = skill["upstream_hashes"]
                for rel_k, h_val in expected_hashes.items():
                    if not is_valid_sha256(h_val):
                        raise BuildError(
                            f"Invalid 64-char lowercase hex SHA-256 for {sid}/{rel_k}: {h_val!r}"
                        )
                actual_hashes = hash_directory(src_dir, exclude_prefixes=excl_prefixes)
                if actual_hashes != expected_hashes:
                    added = sorted(set(actual_hashes) - set(expected_hashes))
                    removed = sorted(set(expected_hashes) - set(actual_hashes))
                    changed = sorted(
                        k
                        for k in set(actual_hashes) & set(expected_hashes)
                        if actual_hashes[k] != expected_hashes[k]
                    )
                    raise BuildError(
                        f"Upstream hash mismatch for {sid}: added={added}, removed={removed}, changed={changed}"
                    )

            dst_dir = staged_skills / sid

            def _ignore_excluded(cur_dir: str, names: list[str], _src=src_dir, _prefs=excl_prefixes) -> list[str]:
                if not _prefs:
                    return []
                rel_base = Path(cur_dir).relative_to(_src).as_posix()
                ignored = []
                for n in names:
                    rel_item = n if rel_base == "." else f"{rel_base}/{n}"
                    if any((rel_item + "/").startswith(p) or rel_item.startswith(p) for p in _prefs):
                        ignored.append(n)
                return ignored

            shutil.copytree(src_dir, dst_dir, ignore=_ignore_excluded)

            patch_dir = repo_root / "patches" / source_key / sid
            applied = apply_patches_strict(dst_dir, patch_dir)

            skill_md_path = dst_dir / "SKILL.md"
            fm, _ = parse_frontmatter(skill_md_path.read_text(encoding="utf-8"))
            disable_model_inv = bool(fm.get("disable-model-invocation", False))

            openai_yaml_path = dst_dir / "agents" / "openai.yaml"
            existing_yaml = (
                openai_yaml_path.read_text(encoding="utf-8")
                if openai_yaml_path.exists()
                else None
            )
            loc = locales[sid]
            merged_yaml = merge_openai_yaml(
                existing_yaml_text=existing_yaml,
                display_name=loc["display_name"],
                short_description=loc["short_description"],
                disable_model_invocation=disable_model_inv,
            )
            if sid in json.loads((repo_root / "upstream/implicit.json").read_text(encoding="utf-8")):
                if disable_model_inv:
                    raise BuildError(f"Manual frontmatter conflicts with approved trigger: {sid}")
                metadata = yaml.safe_load(merged_yaml)
                metadata.setdefault("policy", {})["allow_implicit_invocation"] = True
                merged_yaml = yaml.safe_dump(metadata, allow_unicode=True, sort_keys=False)
            openai_yaml_path.parent.mkdir(parents=True, exist_ok=True)
            openai_yaml_path.write_text(merged_yaml, encoding="utf-8", newline="\n")

            report[sid] = applied

    cheatsheet = generate_cheatsheet(manifests, locales)
    return report, cheatsheet


def _save_release_snapshot(repo_root: Path) -> None:
    """Save a complete coupled snapshot (skills, upstream, locales, patches, cheatsheet) before swap."""
    skills_dir = repo_root / "skills"
    if not skills_dir.is_dir():
        return
    snap_stage = Path(tempfile.mkdtemp(prefix=".snap_stage_", dir=str(repo_root)))
    try:
        bundle_dir = snap_stage / "bundle"
        bundle_dir.mkdir(parents=True, exist_ok=True)
        for sub in RELEASE_COUPLED_DIRS:
            src = repo_root / sub
            if src.is_dir():
                shutil.copytree(src, bundle_dir / sub)
        cs = repo_root / RELEASE_CHEATSHEET_REL
        if cs.is_file():
            dst_cs = bundle_dir / RELEASE_CHEATSHEET_REL
            dst_cs.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(cs, dst_cs)
        atomic_swap_dir(bundle_dir, repo_root / ".release.last-good", backup_dir=None)
    finally:
        if snap_stage.exists():
            shutil.rmtree(snap_stage, ignore_errors=True)


def build_all(
    upstream_cache: Path,
    repo_root: Path = REPO_ROOT,
    verify_hashes: bool = True,
    write_docs: bool = True,
) -> dict[str, list[str]]:
    staging_root = Path(tempfile.mkdtemp(prefix=".build_stage_", dir=str(repo_root)))
    staged_skills = staging_root / "skills"
    scratch_root = staging_root / "scratch"
    scratch_root.mkdir(parents=True, exist_ok=True)

    try:
        report, cheatsheet = stage_expected_skills(
            upstream_cache=upstream_cache,
            staged_skills=staged_skills,
            scratch_root=scratch_root,
            repo_root=repo_root,
            verify_hashes=verify_hashes,
        )

        # Save complete coupled release snapshot prior to mutating skills/ and docs/
        _save_release_snapshot(repo_root)

        backup_dir = repo_root / ".skills.last-good"
        atomic_swap_dir(staged_skills, repo_root / "skills", backup_dir=backup_dir)

        if write_docs:
            cs_path = repo_root / RELEASE_CHEATSHEET_REL
            cs_path.parent.mkdir(parents=True, exist_ok=True)
            cs_path.write_text(cheatsheet, encoding="utf-8", newline="\n")
    finally:
        if staging_root.exists():
            shutil.rmtree(staging_root, ignore_errors=True)

    return report


def rollback(repo_root: Path = REPO_ROOT) -> None:
    """Atomically restore the full coupled release bundle (skills, upstream, locales, patches, cheatsheet)."""
    bundle_backup = repo_root / ".release.last-good"
    legacy_backup = repo_root / ".skills.last-good"

    if bundle_backup.is_dir():
        tmp_stage = Path(tempfile.mkdtemp(prefix=".rollback_stage_", dir=str(repo_root)))
        try:
            for sub in RELEASE_COUPLED_DIRS:
                src = bundle_backup / sub
                if src.is_dir():
                    shutil.copytree(src, tmp_stage / sub)
            for sub in RELEASE_COUPLED_DIRS:
                staged_sub = tmp_stage / sub
                if staged_sub.is_dir():
                    atomic_swap_dir(staged_sub, repo_root / sub, backup_dir=None)
            snap_cs = bundle_backup / RELEASE_CHEATSHEET_REL
            if snap_cs.is_file():
                dst_cs = repo_root / RELEASE_CHEATSHEET_REL
                dst_cs.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(snap_cs, dst_cs)
        finally:
            if tmp_stage.exists():
                shutil.rmtree(tmp_stage, ignore_errors=True)
        return

    if legacy_backup.is_dir():
        tmp_stage = Path(tempfile.mkdtemp(prefix=".rollback_stage_", dir=str(repo_root)))
        try:
            shutil.copytree(legacy_backup, tmp_stage / "skills")
            atomic_swap_dir(tmp_stage / "skills", repo_root / "skills", backup_dir=None)
        finally:
            if tmp_stage.exists():
                shutil.rmtree(tmp_stage, ignore_errors=True)
        return

    raise BuildError("No .release.last-good or .skills.last-good backup snapshot available for rollback.")


def restore_git_ref(git_ref: str, repo_root: Path = REPO_ROOT) -> None:
    """Restore the full coupled release bundle from a verified Git tag or commit SHA without rewriting history."""
    verify = subprocess.run(
        ["git", "rev-parse", "--verify", f"{git_ref}^{{commit}}"],
        cwd=str(repo_root),
        capture_output=True,
        text=True,
    )
    if verify.returncode != 0:
        raise BuildError(f"Unknown or invalid Git ref for release rollback: {git_ref}")

    archive_paths = [*RELEASE_COUPLED_DIRS, RELEASE_CHEATSHEET_REL.as_posix()]
    archive = subprocess.run(
        ["git", "-c", "core.autocrlf=false", "archive", "--format=tar", git_ref, "--", *archive_paths],
        cwd=str(repo_root),
        capture_output=True,
    )
    if archive.returncode != 0:
        raise BuildError(
            f"git archive failed for ref {git_ref}: {archive.stderr.decode('utf-8', 'replace').strip()}"
        )

    tmp_stage = Path(tempfile.mkdtemp(prefix=".git_restore_stage_", dir=str(repo_root)))
    try:
        extracted = tmp_stage / "extracted"
        extracted.mkdir(parents=True, exist_ok=True)
        with tarfile.open(fileobj=BytesIO(archive.stdout), mode="r:") as tf:
            safe_extract_tar(tf, extracted)

        for sub in RELEASE_COUPLED_DIRS:
            staged_sub = extracted / sub
            if not staged_sub.is_dir():
                raise BuildError(f"Git ref {git_ref} is missing required directory '{sub}/'")

        _save_release_snapshot(repo_root)
        for sub in RELEASE_COUPLED_DIRS:
            atomic_swap_dir(extracted / sub, repo_root / sub, backup_dir=None)
        restored_cs = extracted / RELEASE_CHEATSHEET_REL
        if restored_cs.is_file():
            dst_cs = repo_root / RELEASE_CHEATSHEET_REL
            dst_cs.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(restored_cs, dst_cs)
    finally:
        if tmp_stage.exists():
            shutil.rmtree(tmp_stage, ignore_errors=True)


def main() -> int:
    parser = argparse.ArgumentParser(description="Build adapted agent skills")
    parser.add_argument(
        "--upstream-cache",
        type=Path,
        default=REPO_ROOT.parent / "_upstream_cache",
        help="Path containing cloned upstream repositories",
    )
    parser.add_argument(
        "--skip-hash-check",
        action="store_true",
        help="Skip pinned upstream hash verification (use only when testing new upstream commits)",
    )
    parser.add_argument(
        "--rollback",
        action="store_true",
        help="Restore full coupled bundle (skills, upstream, locales, patches, cheatsheet) from .release.last-good",
    )
    parser.add_argument(
        "--restore-git-ref",
        type=str,
        default=None,
        help="Restore full coupled bundle from a verified Git tag or commit SHA (e.g. v1.0.0)",
    )
    args = parser.parse_args()

    try:
        if args.rollback:
            rollback()
            print("Rolled back full release bundle from .release.last-good")
            return 0
        if args.restore_git_ref:
            restore_git_ref(args.restore_git_ref)
            print(f"Restored full release bundle from git ref {args.restore_git_ref}")
            return 0
        report = build_all(
            upstream_cache=args.upstream_cache,
            verify_hashes=not args.skip_hash_check,
        )
        patched = sum(1 for v in report.values() if v)
        print(f"Built {len(report)} skills successfully ({patched} with adaptation patches).")
        return 0
    except BuildError as e:
        print(f"BUILD FAILED: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
