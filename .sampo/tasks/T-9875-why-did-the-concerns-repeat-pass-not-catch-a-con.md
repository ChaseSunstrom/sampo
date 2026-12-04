---
id: T-9875
type: FIX
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: steer-recur
created: 2026-12-02T03:09:32Z
updated: 2026-12-04T01:00:18Z
asked: derived
trigger: steer-recur
trigger_key: e80b06ee87312423
inferred_deps: [T-6815, T-8288, T-8457, T-9870, T-9871]
inferred_why: T-6815: named in its request; T-8288: named in its request; T-8457: named in its request; T-9870: named in its request; T-9871: named in its request
builder: 2026-12-04T01:00:18Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|4374|1448734
---
# Why did the concerns repeat pass not catch a concern said again and again? (3 steers in…
## Raw request
> Why did the concerns repeat pass not catch a concern said again and again? (3 steers in 7 days)
> CONTEXT: steer-recur K-1A281B 2026-W49: 3 avoidable steers of the concern K-1A281B between 2026-12-01T03:12:39Z and 2026-12-02T01:55:02Z; the mechanism that should have caught it is the concerns repeat pass (sampo concerns act, run by sampo steers --tick), which files or reopens a task when a concern is said again.
> CONTEXT: its last 3 firings in the ledger (kinds capture): 2026-12-02T02:59:07Z capture T-9870 {"deferred_from": "T-6815", "findings": 3, "source": "discovered"}; 2026-12-02T02:59:23Z capture T-9871 {"deferred_from": "T-8457", "findings": 3, "source": "discovered"}; 2026-12-02T03:01:45Z capture T-9872 {"about": ["T-8288"], "source": "discovered", "type": "SECURITY"}
> CONTEXT: the thoughts the agent skipped, as the meter read them: proactively deploy available subagents to handle pending fixes to maximize throughput instead of waiting for the current single runner | the standing instructions explicitly demanded the complete, ambitious version and using subagents for speed, so the delay was a violation o… | automate the 34 manual closes with a script or subagents instead of doing them by hand
> CONTEXT: the fix is to that mechanism (why it did not act, or acted on the wrong thing), never a new one beside it.
## Interpretation
Reading 1 (chosen): the steer-recur meta-task for concern K-1A281B asks why the concerns repeat pass did not act. Read from the ledgers: the pass wrote no repeat event for K-1A281B until 20.6 h after its third steer because the unlinked-concern trigger had not landed on trunk yet (it landed later the same day and then acted at once, filing T-10248), so the pass itself is fixed and T-10248 now carries the concern's own work. What is still wrong in the mechanism that filed this task (plugin/lib/sampo/steerrecur.py, data/steer-mechanisms.json): for a concern group it shows as the pass's 'last firings' any three discovered captures in the whole ledger (unrelated review-finding captures T-9870..T-9872), never the pass's own repeat events for that concern in concerns.jsonl, so the task points the fixer at the wrong evidence; and it still files a meta-task for a concern the pass already acted on, a second task about the same concern beside the one the pass filed. Reading 2 (ruled out): re-fix concerns.repeated() or add another trigger: repeated() already handles said, open, closed, proof and remeasure, and the group's pass acted once the code landed; the instruction says fix the mechanism, never add one beside it. Reading 3 (ruled out): fix lane landing delay: a different task family.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a concern group's meta-task shows the concern's own repeat events as the pass's firings, not unrelated discovered captures, and says the pass did not act when it wrote none — verify with `python3 plugin/tests/run.py test_steer_recur -k ConcernOwnFirings`
- [ ] a concern whose newest saying a repeat event already covers files no meta-task, while one said again after that event, or never acted on, still files one — verify with `python3 plugin/tests/run.py test_steer_recur -k ConcernActedOn`
- [ ] the existing steer-recur and concerns repeat tests still pass — verify with `python3 plugin/tests/run.py test_steer_recur test_concerns_repeat`
## Non-goals
## Approach (options → choice → why)
Option 1: in steerrecur, for a concern group read the pass's own repeat events (concerns._events, event repeat, this concern id) as its firings, say 'no repeat event for this concern: the pass did not act on it' when none, and skip filing when a repeat event's since is at or after the group's newest row (the pass acted on the latest saying, so a task already stands for it); likely outcome: the context shows real evidence and no duplicate meta-task, roughly 25 lines in steerrecur.py plus tests, works for the CC plugin and headless runs since tick is model-free. Option 2: use-what-exists: change the concern spec in steer-mechanisms.json to a different ledger kind with a match on the concern; likely outcome: the ledger has no repeat event (the pass writes concerns.jsonl, not the ledger), so it shows nothing; fails because the data is in the wrong file. Option 3: do-less: only drop this task as covered by T-10248; fails if: the next concern the pass handles gets the same wrong firings and a duplicate meta-task, so the class repeats (this is the 40th such task). Option 4: make the pass write a ledger event kind repeat too so the data file can name it; fails if: it doubles every write on a hot path and spreads the fix over two modules for one reader. Choice 1 (80%): reads the pass's own record where it is, smallest change, closes both faults.
## Risks and rollback
Risk: a concern whose repeat event covers its newest saying files no meta-task, so a pass that acted on the wrong thing is no longer reported; mitigated because the event must be at or after the newest row and a later saying files again. Only steerrecur.py and its tests change; rollback is reverting that one commit, no state or data file migrates.
## Execution prompt
## Steps
1. [ ] Test first: in plugin/tests/test_steer_recur.py add class ConcernOwnFirings(Concern) (a concern of three rows, an unrelated discovered capture logged with c.log_event, a repeat event for another concern and none for this one: the filed raw text names no unrelated capture and says the pass did not act; with a repeat event for this concern the text names its task and action) and class ConcernActedOn(Concern) (repeat event since equal to the newest row: tick files nothing; since older than the newest row, or an event of another concern: files one); all red today  <- CURRENT
2. [ ] Fix plugin/lib/sampo/steerrecur.py: add pass_firings(p, group) reading concerns._events for event repeat of this concern id (last FIRINGS, redacted by _firing's rules), use it in _text for kind concern, and in tick skip a concern group whose repeat event since is at or after its newest row; leave the roots path and the data file untouched except the concern spec text if it names captures
3. [ ] Run python3 plugin/tests/run.py test_steer_recur test_concerns_repeat and test_concerns; fix fallout; log on T-9875 that the K-1A281B repeat was acted on by T-10248 once the unlinked trigger landed, and add one changelog line
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_steer_recur -k ConcernOwnFirings` → ✗ exit 1 · run.py: no test matches test_steer_recur with -k ConcernOwnFirings [ran] [world c30dcdb9a4] (2026-12-03T19:13:40Z)
- (ac 2) `python3 plugin/tests/run.py test_steer_recur -k ConcernActedOn` → ✗ exit 1 · run.py: no test matches test_steer_recur with -k ConcernActedOn [ran] [world c30dcdb9a4] (2026-12-03T19:13:40Z)
- (ac 1) `python3 plugin/tests/run.py test_steer_recur -k ConcernOwnFirings` → ✗ exit 1 · run.py: no test matches test_steer_recur with -k ConcernOwnFirings [ran] [world c30dcdb9a4] (2026-12-04T01:00:02Z)
- (ac 2) `python3 plugin/tests/run.py test_steer_recur -k ConcernActedOn` → ✗ exit 1 · run.py: no test matches test_steer_recur with -k ConcernActedOn [ran] [world c30dcdb9a4] (2026-12-04T01:00:02Z)
## Log
- 2026-12-02T03:09:32Z created
- 2026-12-03T19:13:19Z set tier=M
- 2026-12-04T01:00:18Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-9875.builder.md
## Follow-ups captured
