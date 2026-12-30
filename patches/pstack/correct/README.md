# Patch: correct commit and instruction-file authorization boundaries

- **Cause**: Lines 26 and 30 imply automatic git commits and direct edits to agent instruction files without checking host/user authorization.
- **Change**: Clarify that commits and edits to global/protected instruction files follow the host's and user's explicit authorization rules.
- **Removable when**: Upstream explicitly scopes commit and instruction-file permissions.

The Alma lead and worker permissions cover correct. Remove 999-alma.patch when upstream supplies equivalent host routing, invocation policy and permission handling.
