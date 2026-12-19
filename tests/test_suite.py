"""Unit and integration tests for agent-skills-adapters (stdlib unittest)."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))

from build import build_all, restore_git_ref, rollback  # noqa: E402
from core import (  # noqa: E402
    BuildError,
    apply_patches_strict,
    hash_directory,
    merge_openai_yaml,
    parse_frontmatter,
)
from sync_upstream import update_manifests, verify_manifest_diff  # noqa: E402
from validate import validate_repo  # noqa: E402

UPSTREAM_CACHE = REPO_ROOT.parent / "_upstream_cache"


def _copy_isolated_repo(dst: Path, include_skills: bool = False) -> Path:
    subs = ["upstream", "locales", "patches", "licenses", "docs"]
    if include_skills and (REPO_ROOT / "skills").exists():
        subs.append("skills")
    for sub in subs:
        shutil.copytree(REPO_ROOT / sub, dst / sub)
    return dst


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
            self.assertEqual((sdir / "SKILL.md").read_text(encoding="utf-8"), "completely different content\n")


class TestAuditRegressions(unittest.TestCase):
    def test_validate_rejects_malformed_63_char_sha256_regression_pr1(self) -> None:
        """Regression test for PR #1: 63-char SHA256 on software-factory/RUNNERS.md must fail validation immediately."""
        with tempfile.TemporaryDirectory(prefix="pr1_sha_reg_") as tmp:
            iso = _copy_isolated_repo(Path(tmp) / "repo", include_skills=True)
            matt_path = iso / "upstream" / "matt.json"
            data = json.loads(matt_path.read_text(encoding="utf-8"))
            for s in data["skills"]:
                if s["id"] == "software-factory":
                    # Exact 63-char truncated hash from PR #1 commit a6fd8f2e
                    s["upstream_hashes"]["RUNNERS.md"] = (
                        "85aacfb9acac67948c1659562d60b52c2a13936faddd24de26c9094b35ff0e7"
                    )
            matt_path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

            errors = validate_repo(iso, upstream_cache=None)
            self.assertTrue(
                any("software-factory" in e and "RUNNERS.md" in e and "64-char" in e for e in errors),
                f"Expected 64-char hex error for software-factory/RUNNERS.md, got: {errors}",
            )

    def test_validate_catches_unpatched_companion_file_tampering_in_patched_skill(self) -> None:
        """Regression test for P1 validator loophole: tampering with unpatched or patched files inside a patched skill must fail."""
        with tempfile.TemporaryDirectory(prefix="patch_loophole_") as tmp:
            iso = _copy_isolated_repo(Path(tmp) / "repo", include_skills=True)

            # 1. Modify an unpatched companion file inside poteto-mode (offline check without upstream_cache)
            triage_file = iso / "skills" / "poteto-mode" / "references" / "bugbot-triage.md"
            orig_triage = triage_file.read_text(encoding="utf-8")
            triage_file.write_text(orig_triage + "\nUNPATCHED TAMPERING\n", encoding="utf-8")
            errors_unpatched = validate_repo(iso, upstream_cache=None)
            self.assertTrue(
                any("poteto-mode" in e and "references/bugbot-triage.md" in e for e in errors_unpatched),
                f"Expected unpatched companion file tamper error, got: {errors_unpatched}",
            )
            triage_file.write_text(orig_triage, encoding="utf-8")

            # 2. Drop an unexpected extra file inside a patched skill
            extra_file = iso / "skills" / "poteto-mode" / "rogue.txt"
            extra_file.write_text("rogue", encoding="utf-8")
            errors_extra = validate_repo(iso, upstream_cache=None)
            self.assertTrue(
                any("poteto-mode" in e and "rogue.txt" in e for e in errors_extra),
                f"Expected unexpected extra file error, got: {errors_extra}",
            )
            extra_file.unlink()

            # 3. Clean-room comparison catches direct edits even to a patched file (SKILL.md)
            if UPSTREAM_CACHE.exists():
                build_all(UPSTREAM_CACHE, repo_root=iso, verify_hashes=True, write_docs=True)
                patched_skill_md = iso / "skills" / "poteto-mode" / "SKILL.md"
                patched_skill_md.write_text(
                    patched_skill_md.read_text(encoding="utf-8") + "\nDRIFT AFTER PATCH\n",
                    encoding="utf-8",
                )
                errors_cleanroom = validate_repo(iso, upstream_cache=UPSTREAM_CACHE, require_upstream_cache=True)
                self.assertTrue(
                    any("poteto-mode" in e and "SKILL.md" in e for e in errors_cleanroom),
                    f"Expected clean-room mismatch on tampered patched SKILL.md, got: {errors_cleanroom}",
                )

    def test_sync_update_manifests_and_unrelated_hash_drift_guard(self) -> None:
        """Regression test for P0 manifest automation: programmatic hash generation & unrelated hash mutation block."""
        if not UPSTREAM_CACHE.exists():
            self.skipTest("Upstream cache not present")
        with tempfile.TemporaryDirectory(prefix="sync_guard_") as tmp:
            iso = _copy_isolated_repo(Path(tmp) / "repo", include_skills=False)
            base_manifests = {
                name: json.loads((iso / "upstream" / name).read_text(encoding="utf-8"))
                for name in ("matt.json", "pstack.json")
            }

            # Programmatically update manifests against current UPSTREAM_CACHE
            updated = update_manifests(UPSTREAM_CACHE, repo_root=iso)
            self.assertIn("matt", updated["sources"])
            cur_manifests = {
                name: json.loads((iso / "upstream" / name).read_text(encoding="utf-8"))
                for name in ("matt.json", "pstack.json")
            }
            # Legitimate upstream diff must pass verify_manifest_diff
            drift_errors = verify_manifest_diff(base_manifests, cur_manifests, UPSTREAM_CACHE)
            self.assertEqual(drift_errors, [])

            # Now simulate an accidental hash edit on an unrelated skill (software-factory/RUNNERS.md)
            for s in cur_manifests["matt.json"]["skills"]:
                if s["id"] == "software-factory":
                    s["upstream_hashes"]["RUNNERS.md"] = "a" * 64
            drift_errors_bad = verify_manifest_diff(base_manifests, cur_manifests, UPSTREAM_CACHE)
            self.assertTrue(
                any("software-factory" in e for e in drift_errors_bad),
                f"Expected unrelated hash drift error for software-factory, got: {drift_errors_bad}",
            )

    def test_full_bundle_rollback_restores_manifests_locales_patches_docs_and_skills(self) -> None:
        """Regression test for P2 rollback: --rollback restores all coupled release files, not only skills/."""
        if not UPSTREAM_CACHE.exists():
            self.skipTest("Upstream cache not present")
        with tempfile.TemporaryDirectory(prefix="full_rollback_") as tmp:
            iso = _copy_isolated_repo(Path(tmp) / "repo", include_skills=False)
            # Ensure upstream cache matches pinned SHA for clean build
            update_manifests(UPSTREAM_CACHE, repo_root=iso)
            build_all(UPSTREAM_CACHE, repo_root=iso, verify_hashes=True, write_docs=True)
            # Second build creates .release.last-good snapshot of the verified state
            build_all(UPSTREAM_CACHE, repo_root=iso, verify_hashes=True, write_docs=True)

            good_state = {
                sub: hash_directory(iso / sub)
                for sub in ("skills", "upstream", "locales", "patches")
            }
            good_cheatsheet = (iso / "docs" / "CHEATSHEET.zh-CN.md").read_text(encoding="utf-8")

            # Corrupt all 5 coupled components simultaneously
            (iso / "skills" / "how" / "SKILL.md").write_text("CORRUPTED SKILL", encoding="utf-8")
            (iso / "upstream" / "pstack.json").write_text('{"corrupted": true}\n', encoding="utf-8")
            (iso / "locales" / "zh-CN" / "pstack.json").write_text('{"corrupted": true}\n', encoding="utf-8")
            (iso / "patches" / "pstack" / "how" / "README.md").write_text("CORRUPTED PATCH DOC", encoding="utf-8")
            (iso / "docs" / "CHEATSHEET.zh-CN.md").write_text("CORRUPTED CHEATSHEET", encoding="utf-8")

            rollback(iso)

            for sub, expected_hashes in good_state.items():
                self.assertEqual(hash_directory(iso / sub), expected_hashes, f"Rollback missed {sub}/")
            self.assertEqual(
                (iso / "docs" / "CHEATSHEET.zh-CN.md").read_text(encoding="utf-8"),
                good_cheatsheet,
            )
            self.assertEqual(validate_repo(iso, upstream_cache=UPSTREAM_CACHE, require_upstream_cache=True), [])

    def test_statechart_trimmed_package_has_no_test_refs_and_runs_e2e(self) -> None:
        """Verify excluded statechart/scripts/test/ is test-only and trimmed CLI passes TLA+ & Lean E2E."""
        sc_dir = REPO_ROOT / "skills" / "statechart"
        self.assertFalse((sc_dir / "scripts" / "test").exists())

        # 1. Verify no runtime TS/Lean file imports from test/
        for p in sc_dir.rglob("*"):
            if not p.is_file() or p.name == "package.json":
                continue
            txt = p.read_text(encoding="utf-8", errors="ignore")
            self.assertNotRegex(txt, r"""from\s+["'][^"']*test/""", f"Runtime import from test/ in {p}")

        # 2. Run real E2E conversion & verification on trimmed CLI if node + upstream corpus exist
        node_bin = shutil.which("node")
        upstream_test_dir = (
            UPSTREAM_CACHE / "cursor-plugins" / "pstack" / "skills" / "statechart" / "scripts" / "test"
        )
        if not node_bin or not upstream_test_dir.is_dir():
            self.skipTest("Statechart replay needs Node and the upstream test corpus")

        cli_path = sc_dir / "scripts" / "statechart.ts"
        # Lean E2E (Clean -> exit 0, WithSorry -> exit 1)
        for case_name, expected_rc in (("Clean", 0), ("WithSorry", 1)):
            case_dir = upstream_test_dir / "lean-corpus" / case_name
            facts = json.loads((case_dir / "facts.json").read_text(encoding="utf-8"))
            with tempfile.TemporaryDirectory(prefix=f"sc_lean_{case_name}_") as out_parent:
                out_dir = Path(out_parent) / "out"
                env = os.environ.copy()
                env["STATECHART_LEAN_REPLAY"] = str(case_dir)
                res = subprocess.run(
                    [node_bin, str(cli_path), f"{case_name}.lean", facts["target"], "--out", str(out_dir)],
                    capture_output=True,
                    text=True,
                    env=env,
                )
                self.assertEqual(res.returncode, expected_rc, res.stderr)
                for fname in ("report.md", "lemmas.mmd", "proof.mmd"):
                    self.assertEqual(
                        (out_dir / fname).read_text(encoding="utf-8").strip(),
                        (case_dir / fname).read_text(encoding="utf-8").strip(),
                    )

        # TLA+ E2E (Login -> exit 0, CounterDeadlock -> exit 1)
        java_stub = upstream_test_dir / "java.ts"
        for case_name, expected_rc in (("Login", 0), ("CounterDeadlock", 1)):
            case_dir = upstream_test_dir / "corpus" / case_name
            view_file = case_dir / "view.mjs"
            with tempfile.TemporaryDirectory(prefix=f"sc_tla_{case_name}_") as out_parent:
                out_dir = Path(out_parent) / "out"
                cmd = [node_bin, str(cli_path), str(case_dir / f"{case_name}.tla")]
                if view_file.is_file():
                    cmd.extend(["--view", str(view_file)])
                cmd.extend(["--out", str(out_dir)])
                env = os.environ.copy()
                env.update(
                    {
                        "JAVA": str(java_stub),
                        "TLA2TOOLS": os.devnull,
                        "STATECHART_REPLAY": str(case_dir),
                    }
                )
                if os.name == "nt":
                    # Windows cannot execute the upstream Java replay stub by shebang.
                    preload = Path(__file__).with_name("windows-java-replay.cjs").as_posix()
                    env["NODE_OPTIONS"] = f'{env.get("NODE_OPTIONS", "")} --require "{preload}"'.strip()
                res = subprocess.run(cmd, capture_output=True, text=True, env=env)
                self.assertEqual(res.returncode, expected_rc, res.stderr)
                for fname in ("report.md", "chart.mmd"):
                    self.assertEqual(
                        (out_dir / fname).read_text(encoding="utf-8").strip(),
                        (case_dir / fname).read_text(encoding="utf-8").strip(),
                    )


class TestBuildAndValidateIntegration(unittest.TestCase):
    def test_validate_current_repo_passes_cleanly(self) -> None:
        errors = validate_repo(REPO_ROOT, upstream_cache=UPSTREAM_CACHE if UPSTREAM_CACHE.exists() else None)
        self.assertEqual(errors, [], f"Validation errors: {errors}")

    def test_deterministic_rebuild_produces_identical_hashes(self) -> None:
        if not UPSTREAM_CACHE.exists():
            self.skipTest("Upstream cache not present")
        before = hash_directory(REPO_ROOT / "skills")
        with tempfile.TemporaryDirectory(prefix="deterministic_") as tmp:
            iso = _copy_isolated_repo(Path(tmp) / "repo")
            build_all(UPSTREAM_CACHE, repo_root=iso, verify_hashes=True, write_docs=True)
            after = hash_directory(iso / "skills")
            cheatsheet = Path("docs/CHEATSHEET.zh-CN.md")
            self.assertEqual((iso / cheatsheet).read_bytes(), (REPO_ROOT / cheatsheet).read_bytes())
        self.assertEqual(before, after)

    def test_failed_build_does_not_corrupt_existing_skills_and_git_restore_works(self) -> None:
        if not UPSTREAM_CACHE.exists():
            self.skipTest("Upstream cache not present")
        with tempfile.TemporaryDirectory(prefix="build_iso_中文 空格_") as tmp:
            iso = _copy_isolated_repo(Path(tmp) / "repo", include_skills=False)
            update_manifests(UPSTREAM_CACHE, repo_root=iso)
            build_all(UPSTREAM_CACHE, repo_root=iso, verify_hashes=True, write_docs=True)
            good_hashes = hash_directory(iso / "skills")
            self.assertEqual(validate_repo(iso, upstream_cache=UPSTREAM_CACHE, require_upstream_cache=True), [])

            bad_patch = iso / "patches" / "pstack" / "how" / "999-broken.patch"
            bad_patch.write_text(
                "--- a/SKILL.md\n+++ b/SKILL.md\n@@ -1,1 +1,1 @@\n-NONEXISTENT\n+BROKEN\n",
                encoding="utf-8",
            )
            with self.assertRaises(BuildError):
                build_all(UPSTREAM_CACHE, repo_root=iso, verify_hashes=True, write_docs=False)
            self.assertEqual(hash_directory(iso / "skills"), good_hashes)

            # Initialize a temporary git repo to verify restore_git_ref restores full tagged release state
            bad_patch.unlink()
            subprocess.run(["git", "init", "-q"], cwd=str(iso), check=True)
            subprocess.run(["git", "config", "user.name", "Gwen Stacy"], cwd=str(iso), check=True)
            subprocess.run(
                ["git", "config", "user.email", "97998127+GwenMaxineStacy@users.noreply.github.com"],
                cwd=str(iso),
                check=True,
            )
            subprocess.run(["git", "add", "."], cwd=str(iso), check=True)
            subprocess.run(["git", "commit", "-q", "-m", "release v1.0.0"], cwd=str(iso), check=True)
            subprocess.run(["git", "tag", "v1.0.0"], cwd=str(iso), check=True)

            # Mutate multiple directories on a later commit, then restore v1.0.0
            (iso / "skills" / "how" / "SKILL.md").write_text("LATER MUTATION", encoding="utf-8")
            (iso / "docs" / "CHEATSHEET.zh-CN.md").write_text("LATER CHEATSHEET", encoding="utf-8")
            restore_git_ref("v1.0.0", repo_root=iso)
            self.assertEqual(hash_directory(iso / "skills"), good_hashes)
            self.assertEqual(validate_repo(iso), [])


if __name__ == "__main__":
    unittest.main()
