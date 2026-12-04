---
id: T-10574
type: FIX
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T19:10:19Z
updated: 2026-12-03T19:10:54Z
asked: derived
---
# Guard stops refusing lane bookkeeping and its own interpreter writes: brief:path on ANDON.md and .fm-scratch, interpreter-code race (T-8614 part 2)
## Raw request
> Guard stops refusing lane bookkeeping and its own interpreter writes: brief:path on ANDON.md and .fm-scratch, interpreter-code race (T-8614 part 2)
## Interpretation
Reading 1 (chosen): lane bookkeeping files (ANDON.md, .fm-scratch plans) are exempt from brief:path in a briefed lane, and the interpreter-code guard's race on a lane's own write is fixed at its cause; every other refusal stays. Reading 2 (ruled out): exempt whole directories or add a bypass flag, because the guard is a safety layer and any widening must be by exact name.
## Assumptions (confidence)
## Acceptance criteria
- [ ] in a briefed lane a write to ANDON.md or a .fm-scratch plan passes brief:path while a source file outside the brief and anything under .git stay refused — verify with `python3 plugin/tests/run.py test_guard_sampo -k t8614_briefpath`
- [ ] the interpreter-code guard no longer refuses a lane's own legitimate write in the replayed race shape, and a real write to Sampo's modules from interpreter code is still refused — verify with `python3 plugin/tests/run.py test_guard_sampo -k t8614_race`
## Non-goals
## Approach (options → choice → why)
Option 1: add a narrow name test (ANDON.md at the lane root, files under .fm-scratch) in _in_briefed_lane's callers, with negative tests for a source file and .git; find the race in the interpreter-code check near fmguard.py 7400 from the ledger shape and fix its cause; likely outcome: two small guard diffs. Option 2: use-what-exists: reuse _strictly_under and the .git exclusion already in _in_briefed_lane; likely outcome: folded into option 1. Option 3: do-less: only the bookkeeping exemption; fails if the largest count (the race, about 326) keeps firing. Option 4: retry the guard check on refusal; fails if it hides a real violation or doubles the hook cost. Choice 1 (75%): exact names, cause-level fix for the race.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write failing tests t8614_briefpath and t8614_race from the ledger shapes plus negative tests  <- CURRENT
2. [ ] fmguard.py _in_briefed_lane and its callers: exempt named bookkeeping files only
3. [ ] Find the interpreter-code race (fmguard.py near line 7400), fix its cause, run test_guard_sampo
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T19:10:19Z created
## Follow-ups captured
