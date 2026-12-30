---
name: principle-fix-root-causes
description: "Apply when debugging. Trace each symptom back to the first place the system went wrong and fix it there. A guard is a fix only when the state it handles is legitimate."
disable-model-invocation: true
---

**Alma execution contract** (including linked material). Respect user scope, host permissions and assigned specialists. Only the lead delegates and integrates. For independent work use this bundle's swarm workflow when available, otherwise check `alma lead help` before using Lead. Workers report evidence and blockers in their assigned thread and never delegate. Treat other clients' tools and paths as examples. Obtain authorization for writes, publication, tracker changes and recurring jobs. Manage agent configuration through Magpie Library only, then sync and verify the intended clients.

# Fix Root Causes

Fix the fault, not the place where it surfaced. The root cause is the first place the system did something it should not do, or failed to handle a state it should handle.

- Reproduce first. Ask "why" until the answer is a wrong decision in the code. When stuck, instrument and read the actual state.
- Ask whether the state that triggered the symptom is legitimate. If it is, handle it where the code broke. If it should never exist, a check there hides the bug, so find what produced it. Guards, retries, swallowed errors, clamped values, and discarded state are the usual ways to hide a bug.
- Fix the pattern, not the instance. Find every place with the same fault.
- If the deciding fact took a deep dig, propose the cheap, always-on signal that would have shown it at first look.
