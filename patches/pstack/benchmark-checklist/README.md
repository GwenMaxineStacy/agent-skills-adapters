# Patch: benchmark-checklist Windows profiling equivalents

- **Cause**: Lines 17 and 21 name only Unix commands (`uptime`, `nproc`, `top`, `pidstat`, `perf`, `strace`).
- **Change**: Keep all original commands and append native Windows PowerShell/ETW equivalents.
- **Removable when**: Upstream includes Windows diagnostic equivalents.
