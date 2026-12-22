# Patch: maintain-verification-skill decouple .cursor/skills discovery path

- **Cause**: Line 25 assumes verification skills live under `.cursor/skills/verify-*/`.
- **Change**: Discover project-local `verify-*` skills across host-supported project skill locations / Magpie-managed paths.
- **Removable when**: Upstream supports multi-agent project skill discovery paths.

Orca role and authorization boundaries apply to maintain-verification-skill. Remove 999-orca.patch when upstream supplies equivalent host routing, invocation policy and permission handling.
