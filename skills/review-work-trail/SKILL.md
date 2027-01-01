---
name: review-work-trail
description: "Audit a worker's decision trail and runtime evidence, run an independent cross-model blind review, and deliver the Attention gate. 主代理验账、跨厂商盲审与交付把关。"
---

**Alma execution contract** (including linked material). Respect user scope, host permissions and assigned specialists. Only the lead delegates and integrates. Check `alma lead help` and `alma lead status --json` before spawning reviewers. Workers report evidence and blockers in their assigned thread and never delegate. Treat other clients' tools and paths as examples. Obtain authorization for writes, publication, tracker changes and recurring jobs. Manage agent configuration through Magpie Library only, then sync and verify the intended clients.

# Review work trail

Lead-only acceptance gate for runs that produced a `show-me-your-work` decision trail (`decisions.tsv` or `.audit/<task-slug>.tsv`).

## 1. Spot-check the worker's trail and evidence

Read the worker's TSV log top to bottom (`column -s$'\t' -t decisions.tsv` in a terminal) and verify the pointers before launching a reviewer:

- Every claimed fix, verification, or decision resolves to a real commit SHA, `file:line`, artifact, or command output.
- No history rows were edited or deleted; corrections appear as superseding rows.
- Any missing proof is sent back to the worker thread (`alma lead send`) before sign-off.

## 2. Run an independent cross-model blind review

Before delivering results to the user, spawn an isolated reviewer on a **different vendor's model** than the one that did the work. Self-review is never a substitute.

- Use `alma lead spawn --agent alma --isolated` with explicit context: the goal, diff/commit pointers, the `decisions.tsv` path, and the relevant run transcript or worker summary.
- Instruct the reviewer to scan (not redo) the work for:
  - Decisions logged with weak or absent evidence.
  - Verification steps skipped or claimed without proof in the transcript.
  - Choices that look risky in hindsight (premature, scope-creeping, papering over a symptom).
  - Gaps the user would otherwise miss on a casual skim.
- Wait for the reviewer's completed reply (`alma lead wait`), verify its actual model identifier, and archive the blind-review thread once done.

## 3. Deliver the Attention gate

Every user-facing reply for a run that produced a trail ends with an `Attention` section:

- Lead with the reviewer's verified model on its own line (`reviewed by <model>`).
- List each flag pointing to specific rows or moments. `"No flags"` is a valid value; omitting the model name is not.
