# Changelog

All notable changes to `agent-skills-adapters` are documented in this file.

## [1.0.0] - 2026-12-18

### Initial Release
- Pinned official upstreams:
  - `mattpocock/skills` (`main` @ `61703f8f71d668e40369940cc95e0d758d02e67b`, 39 skills, MIT)
  - `cursor/plugins` `pstack` (`main` @ `6ddd43568b1b1629fa4a51a7e834324e8fae88eb`, 14 skills, MIT)
- Completed 53-skill compatibility audit (`reports/audit-53-skills.md`, `reports/audit-53-skills.json`):
  - 40 Class B skills (upstream body byte-identical; zh-CN `agents/openai.yaml` added/merged).
  - 11 Class C skills (minimal unified diff patches for cross-agent subagent dispatch, model routing, `.cursor/skills` decoupling, host permission boundaries, and Windows PowerShell/profiling counterparts).
  - 2 Class D skills (`git-guardrails-claude-code`, `claude-handoff`) preserved as Claude Code-specific.
- Added standalone `locales/zh-CN/{matt,pstack}.json` metadata and lossless `agents/openai.yaml` merging preserving upstream `policy` and `dependencies`.
- Implemented reproducible atomic builder (`scripts/build.py`), 16-point static validator (`scripts/validate.py`), upstream diff/risk analyzer (`scripts/sync_upstream.py`), and stdlib test suite (`tests/test_suite.py`).
- Generated zh-CN cheatsheet (`docs/CHEATSHEET.zh-CN.md`), client localization matrix, Magpie integration guide, Windows acceptance checklist/prompt, update/rollback runbook, `AGENTS.md`, and Gemini scheduled maintenance prompt.

### Orca Display Adaptation
- Formatted `agents/openai.yaml` `interface.short_description` as `<中文名称>｜<中文简介>` across all 53 skills so Orca's Codex skill picker (`interface.shortDescription` priority) displays both Chinese name and description while preserving English skill IDs and unmodified `SKILL.md` descriptions.
- Updated `AGENTS.md`, `docs/WINDOWS-ACCEPTANCE.md`, and `docs/GEMINI-SCHEDULED-PROMPT.md` with Orca-specific verification and ongoing localization tracking.
