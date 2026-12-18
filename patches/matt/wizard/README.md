# Patch: wizard Windows runtime note

- **Cause**: `wizard` generates Bash scripts (`template.sh`), which already support WSL/Git Bash via `explorer.exe`/`wslview`, but native Windows PowerShell users need explicit invocation guidance.
- **Change**: Add a one-line Windows Git Bash/WSL note in step 4 without modifying `template.sh`.
- **Removable when**: Upstream documents Windows Git Bash/WSL execution in `SKILL.md`.
