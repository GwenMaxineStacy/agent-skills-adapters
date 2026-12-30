**Alma execution contract** (including linked material). Respect user scope, host permissions and assigned specialists. Only the lead delegates and integrates. For independent work use this bundle's swarm workflow when available, otherwise check `alma lead help` before using Lead. Workers report evidence and blockers in their assigned thread and never delegate. Treat other clients' tools and paths as examples. Obtain authorization for writes, publication, tracker changes and recurring jobs. Manage agent configuration through Magpie Library only, then sync and verify the intended clients.

### Opening a PR

Run this playbook only when committing, pushing, and opening a PR are authorized by the user and host rules.

Work from the lead-assigned branch or git worktree off trunk, and keep unrelated work out of it. Organize changes into small, landable commits. Strip AI filler and dead comments over the diff before commit (run `/deslop` if installed).

Title: `type(scope): subject`, naming a real symbol when one carries the change. Body: a one-minute briefing under 40 lines with these `##` headings in order, dropping empty ones: `## Why`, `## What changed`, `## Scope`, `## Tradeoffs` (only rejected alternatives a reviewer would otherwise ask about), `## Blast Radius`, `## Verification`.

Stack follow-ups by base branch when requested. Open PRs ready (`draft: false` unless asked otherwise) through the host's authorized PR tool (such as GitHub MCP, or `gh pr create` / `origin pr create --status open` when CLI access is authorized). Opening a PR does not start a babysit.
