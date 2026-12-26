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
---
# Why did the concerns repeat pass not catch a concern said again and again? (3 steers in…
## Raw request
## Interpretation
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
