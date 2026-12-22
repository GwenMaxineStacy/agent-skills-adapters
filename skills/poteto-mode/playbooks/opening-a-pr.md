**Orca execution contract** (also applies to all linked material). Follow user scope and host approvals. Treat downstream Git, tracker, publication, recurring jobs and persistent changes as conditional on authorization. Only the lead allocates worktrees, integrates or delegates via swarm and official orchestration. Workers stay in their assigned scope, report blockers and never dispatch. Use assigned Edge, desktop and project specialists. Manage agent configuration only via Magpie Library, sync and verify. Treat foreign client tools, paths and model examples as references, never fallback instructions in Orca.

### Opening a PR

Run this playbook only when committing, pushing, and opening a PR are authorized by the user and host rules.

Work from the lead-assigned branch or git worktree off trunk, and keep unrelated work out of it. Organize changes into small, landable commits. Strip AI filler and dead comments over the diff before commit (run `/deslop` if installed).

Title: `type(scope): subject`, naming a real symbol when one carries the change. Body: a one-minute briefing under 40 lines with these `##` headings in order, dropping empty ones: `## Why`, `## What changed`, `## Scope`, `## Tradeoffs` (only rejected alternatives a reviewer would otherwise ask about), `## Blast Radius`, `## Verification`.

Stack follow-ups by base branch when requested. Open PRs ready (`draft: false` unless asked otherwise) through the host's authorized PR tool (such as GitHub MCP, or `gh pr create` / `origin pr create --status open` when CLI access is authorized). Opening a PR does not start a babysit.
