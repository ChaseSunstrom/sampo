---
id: T-6529
type: FIX
tier: S
status: planned
priority: normal
scope: [plugin/lib/sampo/ahead.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanepilot.py]
depends_on: []
source: discovered
created: 2026-11-25T20:31:48Z
updated: 2026-12-02T05:43:32Z
asked: derived
plan_verify: [python3 -m pytest -q plugin/tests/test_ahead.py, python3 -m pytest -q plugin/tests/test_lanes.py, python3 -m pytest -q plugin/tests/test_lock_wait.py]
batched_in: T-8301
---
# FIX: T-6158 review LOWs: reftable _lane_head returns empty so the lane-start memo key drops HEAD; lane-start-memo.json read-modify-write has no lock across PreToolUse processes; ahead.fresh accepts rows up to 60 s in the future; a wall-clock test near test_lanes ~8172 is time-dependent
## Raw request
> FIX: T-6158 review LOWs: reftable _lane_head returns empty so the lane-start memo key drops HEAD; lane-start-memo.json read-modify-write has no lock across PreToolUse processes; ahead.fresh accepts rows up to 60 s in the future; a wall-clock test near test_lanes ~8172 is time-dependent
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] the four LOW items are each either fixed with a red-then-green test or left with a reason in the task log — verify with `sampo task show T-6358 --full`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] triage the four LOW items: fix or record why not  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-25T20:31:48Z created
- 2026-11-27T12:28:46Z planning pass: scope plugin/lib/sampo/ahead.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanepilot.py
- 2026-11-29T23:25:32Z batched into T-8301
## Follow-ups captured
- [ ] FIX: FIX: lane pilot: a same-tip review where the lane's content id is unreadable on both reads records an ok audit with tree '' (lanepilot.py _pilot audit record), so an edit hidden by a persistently unreadable id goes unseen; decide: record i… (f-ddb5d94b discovered) — whole text: audits/T-6529.finding-ddb5d94b.md
- [ ] FIX: a shape-red HEAD (short) with a requeued record in pending turns off narrowing for every plain record too: _pm_pass's short branch (lanes.py ~11091) needs no requeued record; the requeued branch (~11105) needs not short (f-e5bb971e discovered)
- [ ] FIX: pilot: an escalation whose mark waited on a busy project lock is never named by sampo next (the stamp keeps the tip; lanepilot.py mark path ~2466) (f-aa10159d discovered)
- [ ] FIX: FIX: T-6968 AC3 remaining: re-exec-on-code-change coverage for the verify and accept verbs and for the lane-removal kill path (lanes.py end_lane_procs); ship (ship_yield) and pilot (pilot round) already have StaleCodeLoop tests. (f-4dfed879 followup)
