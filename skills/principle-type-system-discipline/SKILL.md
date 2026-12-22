---
name: principle-type-system-discipline
description: "Apply when designing types, reviewing a function signature, or writing code in any statically-typed language. Make illegal states unrepresentable, brand semantic primitives, parse external data at boundaries, exhaust variants, derive from authoritative schemas."
disable-model-invocation: true
---

**Orca execution contract** (also applies to all linked material). Follow user scope and host approvals. Treat downstream Git, tracker, publication, recurring jobs and persistent changes as conditional on authorization. Only the lead allocates worktrees, integrates or delegates via swarm and official orchestration. Workers stay in their assigned scope, report blockers and never dispatch. Use assigned Edge, desktop and project specialists. Manage agent configuration only via Magpie Library, sync and verify. Treat foreign client tools, paths and model examples as references, never fallback instructions in Orca.

# Type System Discipline

Make the compiler reject impossible states, mismatched primitives, and unhandled variants.

- **Brand semantic primitives.** If two arguments share a primitive type but mean different things, give each its own type. Validate once at creation.
- **External data is untyped until parsed.** JSON, RPC payloads, CLI args, config, environment variables, and database rows go through a parse function at the boundary that returns the typed model.
- **Derive types from authoritative schemas.** When a schema file owns a shape, derive the type from it instead of hand-rolling a parallel one.

For TypeScript syntax, see the **typescript-best-practices** skill.
