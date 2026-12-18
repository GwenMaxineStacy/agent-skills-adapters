"""Unit and integration tests for agent-skills-adapters (stdlib unittest)."""

from __future__ import annotations

import shutil
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))

from build import build_all, rollback  # noqa: E402
from core import (  # noqa: E402
    BuildError,
    apply_patches_strict,
    hash_directory,
    merge_openai_yaml,
    parse_frontmatter,
)
from validate import validate_repo  # noqa: E402

UPSTREAM_CACHE = REPO_ROOT.parent / "_upstream_cache"


class TestCoreUnit(unittest.TestCase):
    def test_merge_openai_yaml_preserves_existing_policy_and_extra_fields(self) -> None:
        existing = (
            "interface:\n"
            "  display_name: \"Ask Matt\"\n"
            "  short_description: \"Old desc\"\n"
            "  icon_small: \"./assets/icon.svg\"\n"
            "policy:\n"
            "  allow_implicit_invocation: false\n"
            "dependencies:\n"
            "  tools:\n"
            "    - type: mcp\n"
            "      value: example\n"
        )
        merged = merge_openai_yaml(existing, "技能路由助手", "根据场景推荐合适技能", True)
        parsed = yaml.safe_load(merged)
        self.assertEqual(parsed["interface"]["display_name"], "技能路由助手")
        self.assertEqual(parsed["interface"]["short_description"], "技能路由助手｜根据场景推荐合适技能")
        self.assertEqual(parsed["interface"]["icon_small"], "./assets/icon.svg")
        self.assertIs(parsed["policy"]["allow_implicit_invocation"], False)
        self.assertEqual(parsed["dependencies"]["tools"][0]["value"], "example")

    def test_merge_openai_yaml_creates_policy_for_manual_skill_without_existing_file(self) -> None:
        merged = merge_openai_yaml(None, "实现原理分析", "调查运行机制", True)
        parsed = yaml.safe_load(merged)
        self.assertEqual(parsed["interface"]["display_name"], "实现原理分析")
        self.assertIs(parsed["policy"]["allow_implicit_invocation"], False)

    def test_parse_frontmatter_rejects_missing_delimiters(self) -> None:
        with self.assertRaises(ValueError):
            parse_frontmatter("# No frontmatter here\n")

    def test_strict_patch_fails_loudly_on_context_mismatch(self) -> None:
        with tempfile.TemporaryDirectory(prefix="测试 空格路径 ") as tmp:
            tdir = Path(tmp)
            sdir = tdir / "skill"
            pdir = tdir / "patch"
            sdir.mkdir()
            pdir.mkdir()
            (sdir / "SKILL.md").write_text("completely different content\n", encoding="utf-8")
            (pdir / "001-bad.patch").write_text(
                "--- a/SKILL.md\n+++ b/SKILL.md\n@@ -1,1 +1,1 @@\n-expected old line\n+new line\n",
                encoding="utf-8",
            )
            with self.assertRaises(BuildError):
                apply_patches_strict(sdir, pdir)
            # Original content must remain untouched on failure
            self.assertEqual((sdir / "SKILL.md").read_text(encoding="utf-8"), "completely different content\n")


class TestBuildAndValidateIntegration(unittest.TestCase):
    def test_validate_current_repo_passes_cleanly(self) -> None:
        errors = validate_repo(REPO_ROOT)
        self.assertEqual(errors, [], f"Validation errors: {errors}")

    def test_deterministic_rebuild_produces_identical_hashes(self) -> None:
        if not UPSTREAM_CACHE.exists():
            self.skipTest("Upstream cache not present")
        before = hash_directory(REPO_ROOT / "skills")
        build_all(UPSTREAM_CACHE, repo_root=REPO_ROOT, verify_hashes=True, write_docs=False)
        after = hash_directory(REPO_ROOT / "skills")
        self.assertEqual(before, after)

    def test_failed_build_does_not_corrupt_existing_skills_and_rollback_works(self) -> None:
        with tempfile.TemporaryDirectory(prefix="build_iso_中文 空格_") as tmp:
            iso = Path(tmp) / "repo"
            for sub in ("upstream", "locales", "patches", "licenses", "docs"):
                shutil.copytree(REPO_ROOT / sub, iso / sub)
            # Initial clean build
            if not UPSTREAM_CACHE.exists():
                self.skipTest("Upstream cache not present")
            build_all(UPSTREAM_CACHE, repo_root=iso, verify_hashes=True, write_docs=True)
            good_hashes = hash_directory(iso / "skills")
            self.assertEqual(validate_repo(iso), [])

            # Inject a broken patch and confirm build fails without corrupting skills/
            bad_patch = iso / "patches" / "pstack" / "how" / "999-broken.patch"
            bad_patch.write_text(
                "--- a/SKILL.md\n+++ b/SKILL.md\n@@ -1,1 +1,1 @@\n-NONEXISTENT\n+BROKEN\n",
                encoding="utf-8",
            )
            with self.assertRaises(BuildError):
                build_all(UPSTREAM_CACHE, repo_root=iso, verify_hashes=True, write_docs=False)
            self.assertEqual(hash_directory(iso / "skills"), good_hashes)

            # Remove bad patch, rebuild once to create .skills.last-good, then mutate and test rollback
            bad_patch.unlink()
            build_all(UPSTREAM_CACHE, repo_root=iso, verify_hashes=True, write_docs=False)
            (iso / "skills" / "how" / "SKILL.md").write_text("CORRUPTED", encoding="utf-8")
            rollback(iso)
            self.assertEqual(hash_directory(iso / "skills"), good_hashes)


if __name__ == "__main__":
    unittest.main()
