# Patch: poteto-mode recursive cross-agent orchestration, permission, and Windows adaptation

- **Cause**: `poteto-mode/SKILL.md`, `worker.md`, and 19 companion `playbooks/*.md` files hardcode Cursor-specific dispatch (`poteto-agent`, `Task`, `/loop`, `create-skill`, `Cursor cloud agent`, `~/.cursor/rules/pstack-models.mdc`, `~/.cursor/projects/*`), private `cursor-team-kit` tools (`/deslop`, `control-ui`, `control-cli`), hardcoded model slugs (`claude-opus-5-5-*`), POSIX-only `/tmp` & macOS `xcrun` cleanup assumptions, and autonomous worker scope-expansion / out-of-band PR / force-push rules that conflict with host orchestration (Orca) and user authorization gates.
- **Change**:
  - `001-cross-agent-subagents-and-permissions.patch`: Adapts `SKILL.md` to host-authorized worker orchestration, lead-assigned worktrees, user/host permission precedence, optional out-of-scope pstack skills, and host browser/desktop/CLI verification subagents.
  - `002-companion-files-cross-agent.patch`: Recursively aligns `worker.md` and 19 `playbooks/*.md` files so workers stay strictly within assigned task scope and worktrees, respect commit/push/PR/merge approval gates, support GitHub MCP and cross-platform Windows temp/worktree tooling, and degrade cleanly when optional pstack/Cursor plugins are absent.
- **Removable when**: Upstream decouples `poteto-mode` and its playbooks from Cursor-specific task/model/plugin plumbing and enforces host permission/orchestration boundaries across companion files.

Orca role and authorization boundaries apply to poteto-mode. Remove 999-orca.patch when upstream supplies equivalent host routing, invocation policy and permission handling.
