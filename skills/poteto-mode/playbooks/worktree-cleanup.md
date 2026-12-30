**Alma execution contract** (including linked material). Respect user scope, host permissions and assigned specialists. Only the lead delegates and integrates. For independent work use this bundle's swarm workflow when available, otherwise check `alma lead help` before using Lead. Workers report evidence and blockers in their assigned thread and never delegate. Treat other clients' tools and paths as examples. Obtain authorization for writes, publication, tracker changes and recurring jobs. Manage agent configuration through Magpie Library only, then sync and verify the intended clients.

### Worktree and simulator cleanup

1. Inspect `git worktree list --porcelain`, `alma herdr workspaces` and, in the lead chat, `alma lead status --json`. Check free space with `df -h .` or PowerShell's `Get-PSDrive`. The optional `scripts/worktree-audit.sh` checks Cursor transcripts only. Missing chat data cannot establish inactivity in Alma. Protect active, dirty and unconfirmed worktrees. Get explicit authorization before removal.
2. The bucket is advice, not permission. Active and pinned host sessions/workspaces are the real source of truth. Get the active worktree set from the user or host workspace manager and cross-check every candidate before proposing deletion.
3. For each uncertain path ask its owner or check authorized thread evidence. The lead may request a read-only inspection. A worker must return uncertainties to the lead. Missing or incomplete evidence keeps the path out of the removal set.
4. Check tracked changes, untracked and ignored files, and detached commits for each candidate. Report what would be lost. Preserve anything dirty, unconfirmed or in use.
5. Recheck ownership and status immediately before each approved removal. Use `git worktree remove <path>` for a confirmed clean worktree. If Git refuses, stop and report why. Leave other worktrees and branches intact. Recheck disk space and `git worktree list`.
6. Optional platform caches (only when explicitly requested and confirmed by the user). On macOS, iOS simulator runtimes (`xcrun simctl`) and Xcode `DerivedData` are common space hogs; on Windows/Linux/macOS, check package manager caches (`pnpm`, `uv`, `npm`, `cargo`, `yarn`) only with user approval. Never delete IDE/client state databases without explicit user instruction.

This is the one playbook that deletes user state with no code review to catch a slip, so the gates above are the review.

**Reply:** `df -h /` before and after with space reclaimed, the worktrees pruned, and a one-line reason for each held back (in-use by which chat, or uncommitted work).
