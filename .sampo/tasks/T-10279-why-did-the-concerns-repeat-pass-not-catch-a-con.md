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
builder_proc: archbox-hardened|pid:[4026531836]|4374|1448734
---
# Why did the concerns repeat pass not catch a concern said again and again? (3 steers in…
## Raw request
> Why did the concerns repeat pass not catch a concern said again and again? (3 steers in 7 days)
> CONTEXT: steer-recur K-CEEE05 2026-W49: 3 avoidable steers of the concern K-CEEE05 between 2026-11-30T15:13:01Z and 2026-12-02T23:12:04Z; the mechanism that should have caught it is the concerns repeat pass (sampo concerns act, run by sampo steers --tick), which files or reopens a task when a concern is said again.
> CONTEXT: its last 3 firings in the ledger (kinds capture): 2026-12-03T00:38:12Z capture T-10271 {"deferred_from": "T-10254", "findings": 2, "source": "discovered"}; 2026-12-03T00:39:04Z capture T-10272 {"deferred_from": "T-7914", "findings": 1, "source": "discovered"}; 2026-12-03T01:13:28Z capture T-10277 {"deferred_from": "T-10009", "findings": 2, "source": "discovered"}
> CONTEXT: the thoughts the agent skipped, as the meter read them: verify that recent work was actually pushed to GitHub and report the status without being asked | check the actual git push status to GitHub rather than assuming local activity implies remote sync | check the last push timestamp on the main branch to verify recent activity
> CONTEXT: the fix is to that mechanism (why it did not act, or acted on the wrong thing), never a new one beside it.
## Interpretation
Reading 1 (chosen): concern K-CEEE05 (code not reaching GitHub) was said 3 times, 2026-11-30 to 2026-12-02. Its one linked task is T-9176, an overnight-watchdog task linked only because it was captured in the same session within LINK_S of the first message. T-9176 has stayed status captured since 2026-12-01 and never ran. concerns.repeated() counts any non-closed linked task as the work under way (trigger open), so act() only ran _raise: a log line on a task nobody started. No FIX was filed and nothing reopened, so the concern went unworked for 2 days. The fix is to that pass: an open link that is still captured and idle past a day is not work under way. Reading 2 (ruled out): the pass never fired. The ledger shows it did, as a repeat event with action raised on T-9176 at 2026-12-03T01:29:26Z; it fired and acted on the wrong thing. Reading 3 (ruled out): fix the capture-to-concern linking so T-9176 is never linked. Linking by session proximity is deliberate (LINK_S) and a mislink can always occur, so the pass must still cope with a linked task that never moves.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a concern said again while its only linked task is still captured and older than IDLE_CAPTURED_H hours is returned by repeated() as trigger idle and acted on once by act() with a linked FIX filed (not a bare raise) — verify with `python3 plugin/tests/run.py test_concerns_repeat -k IdleTask`
- [ ] a linked task that is planned or active, or captured for less than IDLE_CAPTURED_H hours, still gets the raised action (T-5976 path unchanged) and the other repeat tests pass — verify with `python3 plugin/tests/run.py test_concerns_repeat`
- [ ] the concerns suites around it pass — verify with `python3 plugin/tests/run.py test_concerns test_concerns_hold test_concerns_order`
## Non-goals
## Approach (options → choice → why)
Option 1: in repeated(), split opened into live and idle (status captured and the latest saying at least IDLE_CAPTURED_H hours after its created stamp); when every opened task is idle, return trigger idle with the newest idle task, and in act() send idle to _capture (a linked FIX with the surface step, key CONTEXT: K-ID reported again) set urgent, plus a log line on the idle task naming the new FIX; likely outcome: a concern said again over an untouched captured task becomes a worked FIX the runner takes, one saying one action, existing open and closed paths unchanged. Option 2: use-what-exists: promote the idle linked task (set priority urgent and status planned) instead of filing a new one; likely outcome: wrong when the link is a mislink like T-9176 (a watchdog), it would push an unrelated task up the queue. Option 3: do-less: raise only the idle task priority to urgent; fails if: the task is unrelated to the concern, so the runner then does the wrong work first. Option 4: tighten linking in _captured_from so a capture links only when its text shares words with the concern; fails if: the meter and text overlap is fuzzy, it drops true links and still leaves any real-but-untouched captured task silent. Choice 1 (80%): it fixes the mechanism that acted on the wrong thing, reuses _capture and eco.capture_once dedupe (no second mechanism), and leaves the T-5976 open-task path unchanged for tasks that are planned or recently captured.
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
