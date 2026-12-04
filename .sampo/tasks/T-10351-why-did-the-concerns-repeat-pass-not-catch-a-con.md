---
id: T-10351
type: FIX
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: steer-recur
created: 2026-12-03T12:47:27Z
updated: 2026-12-04T00:59:34Z
asked: derived
trigger: steer-recur
trigger_key: dbbe355fa1edb518
builder: 2026-12-04T00:59:34Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|4374|1448734
---
# Why did the concerns repeat pass not catch a concern said again and again? (3 steers in…
## Raw request
> Why did the concerns repeat pass not catch a concern said again and again? (3 steers in 7 days)
> CONTEXT: steer-recur K-042E8B 2026-W49: 3 avoidable steers of the concern K-042E8B between 2026-12-02T06:28:57Z and 2026-12-03T12:37:25Z; the mechanism that should have caught it is the concerns repeat pass (sampo concerns act, run by sampo steers --tick), which files or reopens a task when a concern is said again.
> CONTEXT: its last 3 firings in the ledger (kinds capture): 2026-12-03T08:16:39Z capture T-10329 {"source": "discovered", "type": "FIX", "via": "fold"}; 2026-12-03T08:32:52Z capture T-10335 {"source": "discovered", "trigger": "lane-stuck", "type": "FIX"}; 2026-12-03T12:47:18Z capture T-10350 {"source": "discovered", "trigger": "discovered", "type": "FIX"}
> CONTEXT: the thoughts the agent skipped, as the meter read them: Compare the current state against the standing deadline and previous reports to proactively signal the stagnation and urgency, rather than … | proactively send a status update before being asked, especially given the standing instruction to not sit idle and the user's previous comp… | provide a status of the merge queue and a plan for Sampo's performance advantage without being asked
> CONTEXT: the fix is to that mechanism (why it did not act, or acted on the wrong thing), never a new one beside it.
## Interpretation
Reading 1 (chosen): concern K-042E8B was said a third time at 2026-12-03T12:37:25Z; the concerns repeat pass DID act on it (ledger concerns.jsonl: a repeat event, trigger said, task T-10350, captured at 12:47:20, the first pass tick after the third saying, which is the earliest the UNLINKED_N=3 rule allows), and 7 seconds later steerrecur.tick filed this task claiming the pass did not act, because it counts the same three steers the pass had just consumed (it only skips rows older than its own last filing, never rows the pass already acted on). So the defect is in the steer-recur trigger (plugin/lib/sampo/steerrecur.py tick), not in the repeat pass: it files a false 'why did it not catch it' task for a concern the pass caught on the first possible tick. Reading 2 (ruled out): the repeat pass is slow or missed the concern, so lower UNLINKED_N or tick faster, because the ledger shows it acted at the first tick after the threshold and the sibling batch-closed gap is already planned separately as T-8874.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a concern whose third avoidable steer was already acted on by the concerns repeat pass (a repeat event with since at that steer) files no steer-recur task, while three newer steers still file one — verify with `python3 plugin/tests/run.py test_steer_recur -k ActedOn`
- [ ] the existing steer-recur tests still pass — verify with `python3 plugin/tests/run.py test_steer_recur`
## Non-goals
## Approach (options → choice → why)
Option 1: in steerrecur.tick, for a concern group drop the rows at or before the newest repeat event's since for that concern (concerns._events, event repeat), exactly as it already drops rows before its own last filing, so a recurrence is MIN_ROWS new steers after the pass last acted; likely outcome: the false meta-task stops, a real miss (3 new steers after an act, or an act that never happened) still files, small change plus tests. Option 2: use-what-exists: fold the cutoff into the existing done variable (max of _filed_at and the last repeat since) so one comparison covers both and no new loop is added; likely outcome: same behaviour as option 1 in about 6 lines, this is the way option 1 is written. Option 3: do-less: only run steerrecur.safe_tick before concerns.safe_tick or wait one tick; fails if: the pass and the trigger run in one meter tick in either order, and a late trigger still counts the acted-on rows once the repeat event exists. Option 4: raise UNLINKED_N or MIN_ROWS so the two never coincide; fails if: it delays the real catch of a concern for everyone and the two thresholds are still equal at the new value. Choice 2 (85%): smallest change at the actual cause, reuses the existing cutoff mechanism, keeps the real signal.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Test first: in plugin/tests/test_steer_recur.py add class ActedOn(Recur) with a helper that writes a repeat event via cn._write(self.p, {'event': 'repeat', 'concern': kid, 'task': 'T-9999', 'action': 'captured', 'trigger': 'said', 'since': <the third row's at>, 'ts': c.now()}); tests: (a) three steers of one concern then that repeat event: sr.tick returns [] and files no task; (b) the same plus three newer steers of the concern after the event: files one task; (c) a repeat event for a different concern does not hide this concern; (d) no repeat event: still files (the existing Concern tests). Run it red.  <- CURRENT
2. [ ] Fix plugin/lib/sampo/steerrecur.py tick: for g kind concern compute acted = max since of cn._events(p) repeat events for g['group'] (empty string when none), and set done = max(_filed_at(p, g['group']), acted) before the row filter; update the module docstring and tick docstring with one line saying the pass's own acts count as having caught the rows (T-10351).
3. [ ] Run python3 plugin/tests/run.py test_steer_recur and test_concerns_repeat, fix any fallout, and log the cause (steer-recur filed 7 s after the pass acted on the same three steers) on the task.
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_steer_recur -k ActedOn` → ✗ exit 1 · run.py: no test matches test_steer_recur with -k ActedOn [ran] [world c30dcdb9a4] (2026-12-03T19:12:43Z)
- (ac 1) `python3 plugin/tests/run.py test_steer_recur -k ActedOn` → ✗ exit 1 · run.py: no test matches test_steer_recur with -k ActedOn [ran] [world c30dcdb9a4] (2026-12-04T00:59:17Z)
## Log
- 2026-12-03T12:47:27Z created
- 2026-12-04T00:59:34Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-10351.builder.md
## Follow-ups captured
