# Patch: poteto-mode cross-agent dispatch, permission boundaries, and optional dependencies

- **Cause**: Hardcodes Cursor `poteto-agent`, `Task`, `~/.cursor/rules/pstack-models.mdc`, Cursor-specific model slugs, `cursor-team-kit`, unconditional external MCP actions, and 30+ out-of-scope pstack skills.
- **Change**: Generalize subagent/model dispatch to host-authorized routing, align Autonomy with host/user permission precedence, and mark out-of-scope skills as optional with inline fallback.
- **Removable when**: Upstream decouples `poteto-mode` from Cursor-specific task/model plumbing and respects host permission boundaries.
