#!/usr/bin/env python3
"""Deterministic, atomic builder for agent-skills-adapters.

Builds skills/<skill-id>/ from pinned upstream caches, applies strict patches,
merges zh-CN agents/openai.yaml metadata, and regenerates docs/CHEATSHEET.zh-CN.md.
Supports rollback to the previous verified snapshot on failure or explicit --rollback.
"""

from __future__ import annotations

import argparse
import shutil
import sys
import tempfile
from pathlib import Path

from core import (
    BuildError,
    EXCLUDED_UPSTREAM_PREFIXES,
    REPO_ROOT,
    apply_patches_strict,
    atomic_swap_dir,
    hash_directory,
    load_all_locales,
    load_all_manifests,
    merge_openai_yaml,
    parse_frontmatter,
)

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
        "# 53 个 Agent Skills 中文使用速查表",
        "",
        "> 本文件由 `scripts/build.py` 从 `upstream/*.json` 与 `locales/zh-CN/*.json` 自动生成，请勿手工编辑。",
        "",
        "## 按使用场景分类",
        "",
    ]

    for cat in CATEGORY_ORDER:
        items = rows_by_cat.get(cat, [])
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


def build_all(
    upstream_cache: Path,
    repo_root: Path = REPO_ROOT,
    verify_hashes: bool = True,
    write_docs: bool = True,
) -> dict[str, list[str]]:
    manifests = load_all_manifests(repo_root)
    locales = load_all_locales(repo_root)

    staging_root = Path(tempfile.mkdtemp(prefix=".build_stage_", dir=str(repo_root)))
    staged_skills = staging_root / "skills"
    staged_skills.mkdir(parents=True, exist_ok=True)
    report: dict[str, list[str]] = {}

    try:
        for manifest in manifests:
            source_key = manifest["source"]
            repo_cache = upstream_cache / manifest["cache_dir"]
            if not repo_cache.exists():
                raise BuildError(f"Missing upstream cache directory: {repo_cache}")

            for skill in manifest["skills"]:
                sid = skill["id"]
                if sid not in locales:
                    raise BuildError(f"Missing zh-CN locale metadata for skill: {sid}")

                src_dir = repo_cache / skill["upstream_path"]
                if not src_dir.is_dir():
                    raise BuildError(f"Upstream skill path missing: {src_dir}")

                excl_prefixes = EXCLUDED_UPSTREAM_PREFIXES.get(sid, ())

                # Verify upstream source file hashes match pinned manifest
                if verify_hashes and "upstream_hashes" in skill:
                    actual_hashes = hash_directory(src_dir, exclude_prefixes=excl_prefixes)
                    expected_hashes = skill["upstream_hashes"]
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

                # Apply strict patches if any
                patch_dir = repo_root / "patches" / source_key / sid
                applied = apply_patches_strict(dst_dir, patch_dir)

                # Parse SKILL.md frontmatter to preserve invocation policy
                skill_md_path = dst_dir / "SKILL.md"
                fm, _ = parse_frontmatter(skill_md_path.read_text(encoding="utf-8"))
                disable_model_inv = bool(fm.get("disable-model-invocation", False))

                # Losslessly merge or create agents/openai.yaml with zh-CN display metadata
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
                openai_yaml_path.parent.mkdir(parents=True, exist_ok=True)
                openai_yaml_path.write_text(merged_yaml, encoding="utf-8")

                report[sid] = applied

        backup_dir = repo_root / ".skills.last-good"
        atomic_swap_dir(staged_skills, repo_root / "skills", backup_dir=backup_dir)

        if write_docs:
            cheatsheet = generate_cheatsheet(manifests, locales)
            (repo_root / "docs" / "CHEATSHEET.zh-CN.md").write_text(
                cheatsheet, encoding="utf-8"
            )
    finally:
        if staging_root.exists():
            shutil.rmtree(staging_root, ignore_errors=True)

    return report


def rollback(repo_root: Path = REPO_ROOT) -> None:
    backup_dir = repo_root / ".skills.last-good"
    target_dir = repo_root / "skills"
    if not backup_dir.exists():
        raise BuildError("No .skills.last-good backup snapshot available for rollback.")
    tmp_stage = Path(tempfile.mkdtemp(prefix=".rollback_stage_", dir=str(repo_root)))
    try:
        shutil.copytree(backup_dir, tmp_stage / "skills")
        atomic_swap_dir(tmp_stage / "skills", target_dir, backup_dir=None)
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
        help="Restore skills/ from .skills.last-good snapshot",
    )
    args = parser.parse_args()

    try:
        if args.rollback:
            rollback()
            print("Rolled back skills/ from .skills.last-good")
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
