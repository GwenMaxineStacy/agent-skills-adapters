**Orca execution contract** (also applies to all linked material). Follow user scope and host approvals. Treat downstream Git, tracker, publication, recurring jobs and persistent changes as conditional on authorization. Only the lead allocates worktrees, integrates or delegates via swarm and official orchestration. Workers stay in their assigned scope, report blockers and never dispatch. Use assigned Edge, desktop and project specialists. Manage agent configuration only via Magpie Library, sync and verify. Treat foreign client tools, paths and model examples as references, never fallback instructions in Orca.

### Pause safely

**You own a clean stop. Leave a checkpoint a cold-start agent can resume from.** This is explicit only. On "keep going", "going to bed, keep going", or "don't stop", do not pause.

1. Stop at a safe boundary. Finish the current atomic step or back out of it. Start nothing new, and cancel any nested subagents.
2. Take no irreversible action to pause. No PR and no push unless you already had one out.
3. Make the work durable. If local commits are authorized on the current feature branch, save uncommitted edits as one clear `wip:` commit (noting in one line if the tree is broken); otherwise leave the working tree intact and record exact modified paths.
4. Write the resume note off-context. Capture intent, what you were doing, progress and what's verified, current state, next steps, key files, and gotchas. Write it to a cross-platform OS temp path (such as `$TMPDIR/<slug>-resume.md`, `$env:TEMP\<slug>-resume.md` on Windows, or `/tmp/<slug>-resume.md`). If a decision trail exists, point at it instead of duplicating it.

**Reply:** where you are in the loop, what's on disk versus still in your head (paths, no diff dumps), the commits you made and whether the tree is clean, and the first action on resume. This is a pause, not a final report.
