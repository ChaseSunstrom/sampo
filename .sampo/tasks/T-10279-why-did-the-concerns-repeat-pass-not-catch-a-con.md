---
id: T-10279
type: FIX
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: steer-recur
created: 2026-12-03T01:29:36Z
updated: 2026-12-04T01:01:43Z
asked: derived
trigger: steer-recur
trigger_key: d4e4e36ac9b89325
builder: 2026-12-04T01:01:43Z
builder_model: haiku
---
# Why did the concerns repeat pass not catch a concern said again and again? (3 steers in…
## Raw request
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] a concern said again while its only linked task is still captured and older than IDLE_CAPTURED_H hours is returned by repeated() as trigger idle and acted on once by act() with a linked FIX filed (not a bare raise) — verify with `python3 plugin/tests/run.py test_concerns_repeat -k IdleTask`
- [ ] a linked task that is planned or active, or captured for less than IDLE_CAPTURED_H hours, still gets the raised action (T-5976 path unchanged) and the other repeat tests pass — verify with `python3 plugin/tests/run.py test_concerns_repeat`
- [ ] the concerns suites around it pass — verify with `python3 plugin/tests/run.py test_concerns test_concerns_hold test_concerns_order`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Test first in plugin/tests/test_concerns_repeat.py: class IdleTaskRepeat(Repeat) built like test_OpenTaskRepeatRaised, with the linked captured task created 40 h ago (set b.meta created via stamp) and the second saying 1 h ago; assert repeated() gives one row with trigger idle and task the linked id; act() returns action captured for a new FIX whose Raw request holds CONTEXT: <K-id> reported again and whose current step is the surface step, its priority is urgent, the idle task's Log names that FIX; act() again is empty; a planned task and a captured task created 2 h ago both still give raised. Run it red.  <- CURRENT
2. [ ] Fix plugin/lib/sampo/concerns.py: add IDLE_CAPTURED_H = 24 beside REPEAT_DAYS; in repeated() split opened into live and idle (status captured, last_said minus created at least IDLE_CAPTURED_H hours) and when none is live use trigger idle with the newest idle task; add idle to the why dict in _capture; in act() route idle to _capture, set priority urgent on the FIX, and append a log line on the idle task naming it; update the repeated() and act() docstrings.
3. [ ] Run python3 plugin/tests/run.py test_concerns_repeat test_concerns test_concerns_hold test_concerns_order; fix fallout; then sampo check --affected and log the cause (a captured linked task counted as work under way) to the task.
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_concerns_repeat -k IdleTask` → ✗ exit 1 · run.py: no test matches test_concerns_repeat with -k IdleTask [ran] [world c30dcdb9a4] (2026-12-03T19:16:35Z)
- (ac 1) `python3 plugin/tests/run.py test_concerns_repeat -k IdleTask` → ✗ exit 1 · run.py: no test matches test_concerns_repeat with -k IdleTask [ran] [world c30dcdb9a4] (2026-12-04T01:01:28Z)
## Log
- 2026-12-03T01:29:36Z created
- 2026-12-04T01:01:43Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-10279.builder.md
## Follow-ups captured
