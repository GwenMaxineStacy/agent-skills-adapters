# Patch: how cross-agent read-only subagent

- **Cause**: Line 15 hardcodes Cursor's `Task` tool (`subagent_type: generalPurpose`, `readonly: true`), which does not exist in Codex, Claude Code, Antigravity, AGY CLI, Pi, or Orca.
- **Change**: Express the capability as an independent read-only subagent via the host's authorized mechanism while keeping Cursor compatibility and forbidding simulated subagents.
- **Removable when**: Upstream expresses read-only subagent dispatch in a host-agnostic way.

Orca role and authorization boundaries apply to how. Remove 999-orca.patch when upstream supplies equivalent host routing, invocation policy and permission handling.
