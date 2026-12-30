# Changelog

All notable changes to `agent-skills-adapters` are documented in this file.

## Unreleased

- Route the 95 current entries through Alma Lead where delegation is needed. Keep native Codex as a separate capability.
- Check thread results, worktree ownership, patch reproducibility and client-specific availability.

## [1.1.0] - 2026-12-22

- Expand the previous 53-skill bundle to 97 entries with host adaptations and reviewed implicit triggers.
- Support native Codex and host-managed worker lifecycles in swarm. Local host policy controls eligible models, tools and permissions.

## [1.0.1] - 2026-12-19

### P0–P2 Audit Remediation & Upstream Sync
- **Fixed PR #1 SHA-256 truncation & automated manifest generation (P0)**:
  - Restored `software-factory/RUNNERS.md` full 64-char SHA-256 (`85aacfb9...ff70e7`) while syncing `mattpocock/skills` to `349eb107553f051004ac8fb48323ba4e0e804193` (`wizard/template.sh` undecodable `.env` re-prompt fix).
  - Added `scripts/sync_upstream.py --update-manifests` and `--verify-manifest-diff <base-ref>` to generate 64-char SHA-256 hashes programmatically and block unrelated skill hash mutations.
  - Enforced 40-char git SHA and 64-char lowercase hex SHA-256 format checks across all manifests in `scripts/validate.py` and `scripts/build.py`.
- **Recursive `poteto-mode` companion-file compatibility patches (P1)**:
  - Added `patches/pstack/poteto-mode/002-companion-files-cross-agent.patch` and refined `001-cross-agent-subagents-and-permissions.patch` to recursively adapt `worker.md` and 19 `playbooks/*.md` files (`autonomous-run`, `autopilot-full`, `bug-fix`, `feature`, `hillclimb`, `worktree-cleanup`, `opening-a-pr`, `shipping`, `babysit`, etc.), aligning worker scope boundaries, lead-allocated worktrees, user commit/push/PR/merge approval gates, GitHub MCP support, and Windows temp/worktree paths.
- **Closed patched-skill validator loophole with clean-room tree comparison (P1)**:
  - Upgraded `scripts/validate.py` to enforce exact patch-target accounting (unpatched companion files inside patched skills must still match `upstream_hashes` byte-for-byte; zero extra files allowed) plus full clean-room expected-vs-actual directory tree comparison whenever `--upstream-cache` is present.
- **Restored daily full clean-room build & validation in scheduled maintenance (P1)**:
  - Updated `docs/GEMINI-SCHEDULED-PROMPT.md` and the live Gemini scheduled task to run full upstream download, clean-room rebuild, 18-point validation, and all unit/regression tests every day even when upstream commits have not changed.
- **Full consistent release-bundle & Git Tag rollback (P2)**:
  - Upgraded `scripts/build.py` to snapshot and restore the complete coupled release bundle (`skills/`, `upstream/`, `locales/`, `patches/`, `docs/CHEATSHEET.zh-CN.md`) via `--rollback` (`.release.last-good`) and `--restore-git-ref <tag-or-sha>`.
- **Documentation, public repo visibility, dynamic Magpie paths & `statechart` E2E verification (P2)**:
  - Updated `README.md`, `docs/MAGPIE-INTEGRATION.md`, and `docs/WINDOWS-ACCEPTANCE.md` for public repository access and dynamic Windows XDG Magpie config path resolution (`%USERPROFILE%\.config\magpie\library\skills\`).
  - Unified `statechart` file-count documentation (`56` published files after excluding `443` test-only `scripts/test/` files) and added automated Node.js TLA+ & Lean 4 E2E verification in `tests/test_suite.py` (12/12 tests passing).

## [1.0.0] - 2026-12-18

### Initial Release
- Pinned official upstreams:
  - `mattpocock/skills` (`main` @ `61703f8f71d668e40369940cc95e0d758d02e67b`, 39 skills, MIT)
  - `cursor/plugins` `pstack` (`main` @ `6ddd43568b1b1629fa4a51a7e834324e8fae88eb`, 14 skills, MIT)
- Completed 53-skill compatibility audit (`reports/audit-53-skills.md`):
  - 40 Class B skills (upstream body byte-identical; zh-CN `agents/openai.yaml` added/merged).
  - 11 Class C skills (minimal unified diff patches for cross-agent subagent dispatch, model routing, `.cursor/skills` decoupling, host permission boundaries, and Windows PowerShell/profiling counterparts).
  - 2 Class D skills (`git-guardrails-claude-code`, `claude-handoff`) preserved as Claude Code-specific.
- Added standalone `locales/zh-CN/{matt,pstack}.json` metadata and lossless `agents/openai.yaml` merging preserving upstream `policy` and `dependencies`.
- Implemented reproducible atomic builder (`scripts/build.py`), static validator (`scripts/validate.py`), upstream diff/risk analyzer (`scripts/sync_upstream.py`), and stdlib test suite (`tests/test_suite.py`).
- Generated zh-CN cheatsheet (`docs/CHEATSHEET.zh-CN.md`), client localization matrix, Magpie integration guide, Windows acceptance checklist/prompt, update/rollback runbook, `AGENTS.md`, and Gemini scheduled maintenance prompt.

### Client Display Adaptation
- Formatted `agents/openai.yaml` `interface.short_description` as `<中文名称>｜<中文简介>` across all 53 skills so a picker showing only the short description can display both Chinese name and description while preserving English skill IDs and unmodified `SKILL.md` descriptions.
- Updated `AGENTS.md`, `docs/WINDOWS-ACCEPTANCE.md`, and `docs/GEMINI-SCHEDULED-PROMPT.md` with client verification and ongoing localization tracking.
