---
name: how
description: "Use for \"how does X work\", code walkthroughs before changing something, and placement / ownership / layering questions (\"where should this live\", \"which package owns this\", \"is this the right layer\"). Explains subsystem architecture, runtime flow, onboarding mental models. Use why for motivation."
disable-model-invocation: true
---

# How

Explore the codebase to answer "how does X work?" questions.

If the scope is ambiguous, state your interpretation and explore. The user can redirect.

## 1. Explain

Dispatch one independent read-only subagent using the host environment's authorized subagent mechanism (for example, Cursor's `Task` with `subagent_type: generalPurpose` and `readonly: true`, or your active orchestrator's read-only worker) that explores and explains in one pass within the requested scope. If the current environment lacks read-only subagent dispatch, report that limitation instead of pretending a single context is an independent subagent, and perform a read-only exploration directly. Give the subagent the user's question and this brief:

> You are writing an architectural explanation for a senior engineer. Explore the codebase and write an explanation that a senior engineer unfamiliar with this area could read and walk away with a solid mental model. They should understand the architecture well enough to start working in it confidently. You have read-only access to the codebase.

## 2. Present

Present the subagent's output. Light edits for clarity or context from the conversation are fine. Do not substantially rewrite it.
