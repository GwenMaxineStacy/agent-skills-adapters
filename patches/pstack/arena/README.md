# Patch: arena cross-agent orchestration, model routing, and Windows temp paths

- **Cause**: Hardcodes `~/.cursor/rules/pstack-models.mdc`, Cursor-specific model slugs, `run_in_background: true`, POSIX `/tmp/...` paths, and out-of-scope `principle-*` skills.
- **Change**: Generalize candidate/judge dispatch and model diversity to host-authorized routing, use OS temp dir fallback alongside `git worktree`, forbid simulated subagents, and inline the brief intent of referenced principles.
- **Removable when**: Upstream supports host-agnostic subagent/model dispatch and cross-platform temp paths.

The Alma lead and worker permissions cover arena. Remove 999-alma.patch when upstream supplies equivalent host routing, invocation policy and permission handling.
