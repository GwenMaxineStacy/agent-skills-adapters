---
name: swarm
description: "For leads handling cross-module audits, independent investigations, parallel development, competing fixes or independent verification. Choose worker count and models dynamically. 全面检查、跨模块开发、并行排障和独立复验时主动使用。Skip trivial single lookups and dispatched workers."
---

**Alma execution contract** (including linked material). Respect user scope, host permissions and assigned specialists. Only the lead delegates and integrates. For independent work use this bundle's swarm workflow when available, otherwise check `alma lead help` before using Lead. Workers report evidence and blockers in their assigned thread and never delegate. Treat other clients' tools and paths as examples. Obtain authorization for writes, publication, tracker changes and recurring jobs. Manage agent configuration through Magpie Library only, then sync and verify the intended clients.

# Coordinate independent work in Alma

A worker returns its own result to the lead without dispatching. A lead handles trivial lookups directly. Use independent contexts when tasks need separate evidence, competing solutions or verification. This skill is distinct from the herdr-only `alma swarm` command.

## Frame

Check `alma lead help` and `alma lead status --json` in the current chat. Reuse a matching active assignment. If this conversation is not a lead, start it with `alma lead start --goal "$goal"` only when delegation is authorized. A failed status query for another reason needs diagnosis first. If Lead is unavailable, use an authorized native route below or report the missing capability. Never simulate independent workers.

Freeze the scope, baseline SHA, local changes, sole integrator and acceptance evidence. Schedule implement-spec tickets only after their dependencies pass. For arena candidates fix the same criteria and decision rule in advance. For measurements fix the sample unit, count, order and environment.

## Dispatch

Recompute ready work after each result. Limit concurrency by independent outputs, shared files, available capacity and budgets. Check available tools, permissions and models with the host. Use `alma models` for model discovery. Prioritize task fit, respect shared limits and distinguish unknown quota from exhaustion. A low positive balance alone is no reason to switch. Report the actual route only if observable.

Each brief specifies goal, inputs, scope, allowed tools, baseline, verification, remaining resources and a ban on further delegation. Read-only assignments stay read-only. For an independent review supply all necessary context explicitly and use `alma lead spawn --agent alma --isolated "$title" "$brief"`. Context isolation does not grant filesystem isolation or enforce read-only access.

For local coding, verify the folder and computer with `alma herdr where "$root"` and `alma herdr workspaces`. Do not route remotely without approval. Use `alma lead spawn --agent codex --cwd "$root" "$title" "$brief"` only with a matching authorized workspace and available agent. Add `--new-workspace` only when creation is authorized and needed. Record the returned thread ref. If launch is ambiguous check status before retrying.

The lead allocates distinct worktrees for concurrent writes and serializes shared resources. Start with inspection only. Require root, branch, HEAD and dirty paths in the first reply. After verifying them, release only the agreed paths with `alma lead send "$ref" "$clearance"`. A workspace or thread alone does not isolate files.

When native Codex tools are explicitly available and authorized, the lead may instead use `spawn_agent`, track `agent_id`, wait for a completed reply and use native messages for the same clearance and evidence. Use `close_agent` only after acceptance. Never dispatch the same slice on both routes.

## Aggregate

Use `alma lead wait "$ref" --timeout 9m`, then `alma lead status --json` and `alma lead read "$ref" --limit 20`. A timeout or idle thread alone does not establish completion. Verify the result against the assigned revision and evidence. Ask the same thread for missing proof with `alma lead send "$ref" "$followup"`, then wait again. Keep blocked slices open and check the prior assignment before replacing it.

Resolve disagreements by reproduction. Only the lead integrates authorized changes, reruns acceptance checks and reports defects, gaps, remaining processes and worktrees. Archive accepted threads with `alma lead archive "$ref"` only when authorized. Archiving does not prove resource cleanup.
