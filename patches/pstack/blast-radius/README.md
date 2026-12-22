# Patch: blast-radius optional unslop dependency

- **Cause**: Line 48 requires `unslop`, which is outside the maintained 53-skill scope.
- **Change**: Keep `unslop` as optional when installed and state the concise-writing intent inline so the skill works standalone.
- **Removable when**: `unslop` is added to scope or upstream removes the hard reference.

Orca role and authorization boundaries apply to blast-radius. Remove 999-orca.patch when upstream supplies equivalent host routing, invocation policy and permission handling.
