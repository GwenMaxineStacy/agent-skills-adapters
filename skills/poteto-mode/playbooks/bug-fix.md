**Orca execution contract** (also applies to all linked material). Follow user scope and host approvals. Treat downstream Git, tracker, publication, recurring jobs and persistent changes as conditional on authorization. Only the lead allocates worktrees, integrates or delegates via swarm and official orchestration. Workers stay in their assigned scope, report blockers and never dispatch. Use assigned Edge, desktop and project specialists. Manage agent configuration only via Magpie Library, sync and verify. Treat foreign client tools, paths and model examples as references, never fallback instructions in Orca.

### Bug fix

**You own this task. Plan, review, verify.** Delegate investigation and the fix to subagents, stay in the lead. Pick each subagent's reasoning level for the job, per the Subagents section.

Be scientific. Every shipped line traces to runtime evidence. Belt-and-suspenders that "might help" is a hypothesis, not a fix. It does not ship. When evidence refutes a hypothesis, revert what it motivated. The smallest change the evidence justifies ships, nothing more.

1. Reproduce it yourself on the matching surface via the project's verification skill or the host's dedicated browser/desktop/CLI subagent (`control-ui` / `control-cli` in Cursor), even when a debug protocol suggests asking the user first. Ask the user only with a specific reason the available runners cannot reach the target. If it won't reproduce directly, synthesize the trigger, tighten conditions, or instrument until it fires.
2. Binary-search the cause. Form candidate hypotheses, then rule them out until one survives. Seed them with a trace of the affected subsystem and the **why** skill for regression history. Each pass, take the split that cuts the most remaining problem space, get runtime evidence, eliminate. When program state is unclear, add instrumentation or logging and read it as the code runs. Don't guess. For stubborn hunts, iterate systematically (using the host's authorized loop mechanism or Cursor's `/loop` when available). Confirm the surviving *mechanism* with runtime evidence before step 3 or an `interrogate` fan-out.
3. Plan the fix. If it crosses a function boundary, design the interface shape explicitly (using `architect` if installed). Delegate implementation to a host-orchestrated worker using your host's configured bug-fix model with a bounded scope and lead-assigned worktree.
4. Verify on the same surface. The original repro now passes. "Inconclusive" or wrong-surface is not a pass. Flag it. Unit tests show branch behavior, not bug absence.
5. Stage the commits so the failing repro lands before the fix in git history. See the **tdd** skill for the failing-test-first cadence when the bug has a cheap local test path. Skip it when the test would be expensive, integration-heavy, or unclear.
   This is the canonical **sequence-verifiable-units** principle skill, the failing test first and the fix on top.
6. If committing and opening a PR are requested and authorized, run **Opening a PR**.

**Reply:** what was broken, root cause, fix, how you verified. Paste failing-then-passing repro output verbatim.
