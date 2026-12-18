# Patch: interrogate cross-agent adversarial subagents

- **Cause**: Line 17 hardcodes Cursor's `generalPurpose` subagent type and `interrogate reviewers` rule line.
- **Change**: Align with adapted `arena` host-authorized subagent dispatch while preserving execution-capable isolated worktrees and real-run proof requirements.
- **Removable when**: Upstream adopts host-agnostic subagent dispatch.
