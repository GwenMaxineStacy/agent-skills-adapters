# Patch: interrogate cross-agent adversarial subagents

- **Cause**: Line 17 hardcodes Cursor's `generalPurpose` subagent type and `interrogate reviewers` rule line.
- **Change**: Align with adapted `arena` host-authorized subagent dispatch while preserving execution-capable isolated worktrees and real-run proof requirements.
- **Removable when**: Upstream adopts host-agnostic subagent dispatch.

The Alma lead and worker permissions cover interrogate. Remove 999-alma.patch when upstream supplies equivalent host routing, invocation policy and permission handling.
