---
id: T-7419
type: PERFORMANCE
tier: M
status: captured
priority: normal
scope: [plugin/lib/sampo/serve.py]
depends_on: []
source: user
created: 2026-11-27T18:22:33Z
updated: 2026-11-29T23:27:06Z
asked: verbatim
inferred_deps: [T-7044, T-7329, T-7411]
inferred_why: T-7044: named in its request; T-7329: named in its request; T-7411: named in its request
batched_in: T-8379
---
# Stuck-lane classifier and action table: one pass in the runner sorts every returned,…
## Raw request
> PERF: Stuck-lane classifier and action table: one pass in the runner sorts every returned, unlanded lane into one cause (pilot not started, changes asked, dirty tree, blocked, recovery cap, exception dead-end, close field missing, leftovers, empty NUMBERS, conflict, waits on a blocked base) and takes that cause's action (resume the builder with the reason, re-pilot, fill the field, recover, file a task); `sampo lane stuck` prints the table with counts and ages. DONE-WHEN: a fixture of one lane per cause gets the right action each, and no lane sits in "other" @plugin/lib/sampo/serve.py
> CONTEXT: User 2026-11-27: "why is landing taking so long? and how can we make it so the runner/pilot can capture tasks on their own and such? literally everything possible, etc."
> CONTEXT: Measured 2026-11-27: builder-done to on trunk median 39.97 h, p90 136 h; 53 lanes returned and not landed, 16 parked past 2 h, 100 at the pilot stage; the runner says every minute "7 slot(s) free, none filled; 138 waits on an unlanded lane's files". Causes: A pilot refused closed tasks (T-7414), B take-back gaps (T-7386; blocked and capped lanes still get no action), C ~52 hand closes (T-7329, T-7411, T-6137, T-7044), D EXCEPTION_TRIES dead-ends, E denied lens reads (T-7418), F empty NUMBERS. Every one was found by the lead reading logs hours or days later.
> CONTEXT: Brainstorm record: research brainstorm-20261127 (266 ideas, 6 lenses, 4 rounds). Existing pieces to build on, not duplicate: eco.capture_once (core.py ~9120, repeat-exception andon), watchdog.hoist (stage alarms), lanepilot's deferred out-of-scope findings, train_base_red captures.
> MUST: everything general (any repo and language), works headless and in the Claude Code plugin; the SubagentStop hook path reads no git and runs no subprocess; Haiku-first, cheap; every self-filed task is deduped by a stable key and carries its evidence line.
> NEVER: a lead turn needed for a routine stuck lane; a finding that only prints to a log.
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-27T18:22:33Z created
- 2026-11-27T18:31:49Z steer (T-7386 review F1, declined there): a returned lane with a dirty tree and no other cause is never taken back. Classify it here as 'dirty, no cause' with a git status cached per lane HEAD + builder_returned stamp (no git per lane per pass), skip lanes whose _stop(b)[0] == 'merged', and report 'occupied' (a cwd inside the lane, T-7386 F2) as its own cause with the holding pid's age
- 2026-11-29T23:27:06Z batched into T-8379
## Follow-ups captured
