---
name: arena
description: "Compare independent candidates for a contested design, risky rewrite or optimization with multiple plausible approaches. 比较备选方案。"
---

**Orca execution contract** (also applies to all linked material). Follow user scope and host approvals. Treat downstream Git, tracker, publication, recurring jobs and persistent changes as conditional on authorization. Only the lead allocates worktrees, integrates or delegates via swarm and official orchestration. Workers stay in their assigned scope, report blockers and never dispatch. Use assigned Edge, desktop and project specialists. Manage agent configuration only via Magpie Library, sync and verify. Treat foreign client tools, paths and model examples as references, never fallback instructions in Orca.

# Arena

Open a todolist with one entry per phase (Frame, Fan out, Cross-judge, Pick, Graft, Verify) before launching anything.

## Phase A: Frame

Every candidate gets the same prompt, so the prompt is the contract.

1. State the artifact each candidate is producing.
2. Derive the rubric, 3-6 concrete gradeable criteria for what success looks like on *this* task. It is the picker's tool in Phase D. Candidates only see the task.
3. Pick at least two independent runners using the host environment's authorized model/worker routing (respecting `~/.cursor/rules/pstack-models.mdc` if present in Cursor, or the user's global orchestrator/model rules elsewhere). Aim for model/vendor diversity and high reasoning depth for judgment-sensitive tasks; repeat a model only when the work is generation-bound. Do not expand budgets or invoke unauthorized models. If only one model is available in the current environment, state that explicitly and still enforce separate contexts/outputs.
4. Give each candidate its own isolated output location (a separate `git worktree` where possible, otherwise a unique directory under the OS temporary directory such as `<os-temp>/arena-<slug>/candidate-<n>/`), eliminating shared mutable state before fan-out.

## Phase B: Fan out

Spawn all N independent subagents in parallel using the host's authorized concurrent worker mechanism (for example `run_in_background: true` in Cursor or parallel workers in your orchestrator), each with the task, the path to the shared grounding, its own isolated output path, and instructions to produce the artifact and a short rationale naming the alternatives it considered and what it rejected. If the host cannot run independent subagents, report that limitation explicitly instead of role-playing multiple candidates in one context.

If a candidate produces no output, proceed with N-1 and note the dropout.

## Phase C: Cross-judge

After all Phase B candidates complete, spawn one independent read-only judge using an authorized model from a different vendor/family than the parent when available (respecting `~/.cursor/rules/pstack-models.mdc` if present). If cross-vendor selection is unavailable or the parent model is unknown, state that explicitly in the output rather than silently skipping the diversity check. While you read in Phase D, the judge scores each candidate, by path label, on each rubric criterion and recommends a base.

## Phase D: Pick a base

Read every candidate end to end before picking. Score each against the rubric criterion by criterion, not on holistic feel, and compare with the cross-judge when Phase C ran one. Agreement on the base confirms the pick. Disagreement means one of you is biased or the rubric was ambiguous. Read both rationales before deciding.

Pick the base a future maintainer can extend most easily without breaking invariants. When two feel tied, prefer the cleaner boundary or smaller API, per the Laziness Protocol.

## Phase E: Graft

Walk each losing candidate once more for what is worth porting into the base, usually one or two things per candidate, not most of it. Fold each graft in by hand (redesigning coherently as if the grafted idea had been foundational from day one) so the result stays coherent under one mental model. Don't paste mechanically.

If the candidates converge on one shape, that is strong agreement. Note it and ship the consensus shape. No graft is needed. If they wildly diverge, Phase A was under-specified. Reframe and re-run rather than averaging the divergence.

## Phase F: Verify

Verify the synthesized artifact against the real runtime/tests (not a proxy or 'it compiles'). If verification finds a problem the arena missed, either Phase A was wrong (re-frame and re-run) or a candidate caught it and you missed the graft (go back to Phase E). Don't paper over it.

## Outputs

One synthesized artifact, with a short synthesis note alongside naming the base and why, the cross-judge's verdict or that Phase C skipped the judge, each graft with its source candidate, what was rejected and why, any convergence or dropouts, and the verification result.
