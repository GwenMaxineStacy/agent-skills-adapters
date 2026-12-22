# Patch: diagnosing-bugs Windows HITL script

- **Cause**: `scripts/hitl-loop.template.sh` requires Bash; native Windows PowerShell environments without Git Bash/WSL cannot run it directly.
- **Change**: Add `scripts/hitl-loop.template.ps1` (preserving identical `KEY=VALUE` output semantics) and reference it alongside `.sh` in `SKILL.md`.
- **Removable when**: Upstream adds native PowerShell/cross-platform HITL template support.

Orca role and authorization boundaries apply to diagnosing-bugs. Remove 999-orca.patch when upstream supplies equivalent host routing, invocation policy and permission handling.
