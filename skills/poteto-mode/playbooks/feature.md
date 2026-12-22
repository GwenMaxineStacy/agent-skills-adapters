**Orca execution contract** (also applies to all linked material). Follow user scope and host approvals. Treat downstream Git, tracker, publication, recurring jobs and persistent changes as conditional on authorization. Only the lead allocates worktrees, integrates or delegates via swarm and official orchestration. Workers stay in their assigned scope, report blockers and never dispatch. Use assigned Edge, desktop and project specialists. Manage agent configuration only via Magpie Library, sync and verify. Treat foreign client tools, paths and model examples as references, never fallback instructions in Orca.

### Feature

**You own the design. Plan, review, verify.** Delegate implementation. Stay in the lead.

1. Trace the affected subsystem.
2. Define the interface and data shape (via `architect` if installed).
3. Write the throughput checkpoint as four todo items. A dimension that genuinely does not apply (single file, no fan-out) keeps its item with `n/a: <reason>` rather than being dropped:
   - **Blocking first steps.** Gates run before fan-out.
   - **Independent workstreams.** Disjoint files, services, or layers parallelize. Shared writes serialize.
   - **Shared mutable state.** Default to splitting the target (the **separate-before-serializing-shared-state** principle skill). Serialize only for real invariants.
   - **Smallest safe decomposition.** If one worker is best, name why.
4. Delegate code-writing to a host-orchestrated worker using your host's configured feature model with a bounded scope and lead-assigned worktree (file paths, named data shape and its organizing structure per **Model the Domain**—a state machine over scattered booleans, a table/registry over branching, a typed model over repeated shape assumptions—chosen before the delegate writes logic, plus success criteria). Pick each worker's reasoning level per the Subagents section. When the implementation admits multiple valid shapes (error handling, abstraction layer, test structure), delegate via the **arena** skill so parallel runners surface alternatives and a cross-judge guards the pick. A worker forbidden to spawn nested agents owns the diff directly while preserving lead review separation. Make surgical edits, re-ground against the source for upstream-derived files, and port shared-primitive improvements to all consumers.
5. Verify on the matching surface. "Inconclusive" or wrong-surface is not a pass. Flag it.
6. When git commits are authorized, organize changes into small, ordered, verifiable commits.
7. If the design is contested, run `interrogate` before shipping.
8. If opening a PR is requested and authorized, run **Opening a PR**.

Code-coupled work (one feature, one migration) goes to a single owner with the checkpoint inline. That owner fans out internally after the blocking phase. Parent-level fan-out is for slices that produce independent artifacts (audits, cross-subsystem investigations, competing experiments). Rewrite the checkpoint at phase boundaries. Spawn a fresh owner rather than chaining interrupts.

**Reply:** what you built, what you chose and why, the throughput checkpoint, open decisions. Tables for design alternatives.
