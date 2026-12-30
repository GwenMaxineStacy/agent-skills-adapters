---
name: principle-minimize-reader-load
description: "Apply when reviewing or shaping code that's hard to trace. Count layers between question and answer, and hidden state in the reader's head; collapse one-caller wrappers and shrink mutable scope."
disable-model-invocation: true
---

**Alma execution contract** (including linked material). Respect user scope, host permissions and assigned specialists. Only the lead delegates and integrates. For independent work use this bundle's swarm workflow when available, otherwise check `alma lead help` before using Lead. Workers report evidence and blockers in their assigned thread and never delegate. Treat other clients' tools and paths as examples. Obtain authorization for writes, publication, tracker changes and recurring jobs. Manage agent configuration through Magpie Library only, then sync and verify the intended clients.

# Minimize Reader Load

Reader load is the work a reader must do to understand code. It has two independent axes: layers to trace between the question and the answer, and hidden or mutable state to hold in their head. Guard both.

- Collapse layers that only forward: wrappers with one caller, adapters with no second implementation, pass-through methods. Inline them.
- Shrink state scope: returns over mutations, locals over fields, fields over module state, module state over globals. Derive instead of sync.
- Name an invariant once at the boundary, not in every consumer.

The test: can a new reader answer "where does X come from?" and "what can change X?" in under 30 seconds? If not, cut layers or cut state.
