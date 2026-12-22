# Patch: create-verification-skill decouple .cursor/skills path

- **Cause**: Lines 9, 25, and 36 hardcode `.cursor/skills/verify-<app>/`.
- **Change**: Decouple target path from Cursor so project skills follow the active host convention / Magpie Library without writing to arbitrary agent directories.
- **Removable when**: Upstream adopts a host-agnostic project skill path.

Orca role and authorization boundaries apply to create-verification-skill. Remove 999-orca.patch when upstream supplies equivalent host routing, invocation policy and permission handling.
