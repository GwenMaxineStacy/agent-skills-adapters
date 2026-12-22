**Orca execution contract** (also applies to all linked material). Follow user scope and host approvals. Treat downstream Git, tracker, publication, recurring jobs and persistent changes as conditional on authorization. Only the lead allocates worktrees, integrates or delegates via swarm and official orchestration. Workers stay in their assigned scope, report blockers and never dispatch. Use assigned Edge, desktop and project specialists. Manage agent configuration only via Magpie Library, sync and verify. Treat foreign client tools, paths and model examples as references, never fallback instructions in Orca.

### Autonomous run

**You own the exit condition. Define done, then drive to it without stopping.**

1. State the exit condition as a checkable predicate before the first iteration (tests green, repro fixed, all N PRs merged, pixel-diff zero).
2. Confirm explicit user authorization for an unattended loop, then pick the host's authorized loop/watcher mechanism (or Cursor's `/loop` when in Cursor). Size polling or watcher wakeups to when the result is worth re-checking, and pick each subagent's reasoning level per the Subagents section.
3. Each iteration makes the smallest change the evidence justifies, verifies it against the predicate, checkpoints or commits locally only within authorized git rules if it advanced, and discards changes that didn't help. Belt-and-suspenders that "might help" gets reverted, not left to ride.
   Sequence the work into verifiable units, verifying each unit before the next instead of batching checks at the end.
4. Keep strict scope discipline: fix only blockers directly required to satisfy the authorized exit predicate within the assigned worktree. Record out-of-scope bugs, broken unrelated tooling, or follow-up cleanup in your report rather than self-expanding scope or opening unauthorized out-of-band PRs. Respect host approval gates, and surface irreversible actions, genuine product/preference decisions, permission boundaries, or real dead ends.
5. Checkpoint every iteration (via **show-me-your-work** if installed, or a gitignored scratch log), recording what changed and whether the predicate moved.
6. Stop when the predicate is met. A plateau is not a stop, so keep going and pivot your approach to push past it. Surface a genuine dead end rather than spinning, and never relax the predicate to declare victory.

**Reply:** the exit condition, iterations run, what landed, what was discarded, final predicate state.
