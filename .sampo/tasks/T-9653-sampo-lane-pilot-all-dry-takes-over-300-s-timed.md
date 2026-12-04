---
id: T-9653
type: FIX
tier: S
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T19:46:27Z
updated: 2026-12-03T18:48:23Z
asked: derived
---
# Sampo lane pilot --all --dry takes over 300 s (timed out)
## Raw request
> FIX: sampo lane pilot --all --dry takes over 300 s (timed out)
## Interpretation
Reading 1 (chosen): `sampo lane pilot --all --dry` is meant to be a read-only plan (each lane's lenses and model) but it ran over 400 s here with 40+ min of CPU, so cut that to well under a minute by removing the two measured costs: (a) plan() -> gate() -> lanes.land_holds() -> selfgate.gate() replays guard verdicts for the base and the branch (about 68 s of wall and most of the CPU in a profile of --max 1), which is a hold check the real pilot and the land run again anyway; (b) _awaiting() -> _stamped() -> _inputs() -> steer.task_steers() -> steer._task_events() rescans the whole ledger.jsonl once per call (175 calls, about 26 s). Reading 2 (ruled out): raise the thread count above 4 or add a timeout that cuts the dry run short, because T-7110 already made the plans overlap and the profile shows the time is in two repeated, cacheable or skippable costs, not in too little parallelism; a timeout would hide the cost and print a partial plan.
## Assumptions (confidence)
## Acceptance criteria
- [ ] A dry plan never runs the self-change replay: plan() leaves selfgate.gate uncalled, while pilot() and the land still call it — verify with `python3 -I plugin/tests/test_lanepilot.py DryPlanSkipsSelfChangeReplay`
- [ ] steer._task_events scans the ledger once for many tasks until the file changes, and sees an event appended after the first read — verify with `python3 -I plugin/tests/test_steer.py TaskEventsScanOnce`
- [ ] The full dry sweep over every returned lane finishes inside 90 s (it ran past 400 s before; exit 124 means too slow) — verify with `timeout 90 sampo lane pilot --all --dry`
- [ ] The existing pilot and steer suites stay green (the dry line, the settle line, the would-stop lines, the overlap test) — verify with `python3 -I plugin/tests/test_lanepilot.py && python3 -I plugin/tests/test_steer.py && python3 -I plugin/tests/test_selfgate.py`
## Non-goals
## Approach (options → choice → why)
Option 1: dry-only skip. plan() asks gate() for a dry read that leaves out the self-change replay (a new flag down to lanes.land_holds, which passes it to selfgate.gate to skip), and steer._task_events keeps one decoded ledger scan per (ledger path, size, mtime, kinds) and reads only appended bytes when the file grew; likely outcome: a full dry sweep in tens of seconds, and the real pilot, the land and the accept keep every hold. Option 2: use-what-exists: selfgate already keeps a verdict cache (_load/_save, key by base) and has a replay skip (T-9867); use only a cached verdict in dry and skip the replay on a miss, and reuse the _BORN style TTL memo that lanepilot already has for the ledger scan; likely outcome: the dry plan still reports a self-change hold when one is cached, but the cache is keyed by base and is cold after most trunk moves, so it skips the replay in nearly every dry run anyway and adds a lookup path to maintain. Option 3: do-less: only cache the steer scan (saves about 26 s of 107 s on one lane); fails if: the 68 s selfgate replay stays, so a sweep of N lanes still takes minutes. Option 4: make the dry plan not call gate() at all and only print lenses; fails if: the dry line stops saying 'would stop: <why>' for a lane the real run would refuse (a gone worktree, a reviewed tip, a not-awaiting lane), which tests already pin (test_the_dry_plan_of_a_high_parked_lane_says_it_would_stop). Choice 1 (75%): the two costs are measured and independent, the flag is local to the dry plan, and the real accept path is untouched; fold in Option 2's cached-verdict read only if it is one line.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write the two failing tests first: DryPlanSkipsSelfChangeReplay in plugin/tests/test_lanepilot.py (patch selfgate.gate to raise or count, run plan() on a returned lane, assert it is never called and the plan still names lenses and model; assert pilot() or land_holds without the flag still calls it) and TaskEventsScanOnce in plugin/tests/test_steer.py (count opens of ledger.jsonl across many task_steers calls, then append a note event and assert the next call sees it); run both red  <- CURRENT
2. [ ] Add the dry flag: lanepilot.gate(p, b, main, dry=False) passes it to lanes.land_holds(..., self_gate=True) which skips selfgate.gate when false; plan() calls gate with dry=True; leave every other caller on the default so the real pilot, the train, merge and serve hold as before
3. [ ] Memoize steer._task_events: key (ledger path, inode), keep (offset, {task: events by kind}) and extend from the old offset when the size grew, rescan when the inode changed or the file shrank; one lock for the pool threads; keep the return shape (oldest first, same filters) so task_steers and _inputs are unchanged
4. [ ] Run the new tests green, then timeout 90 sampo lane pilot --all --dry (record the seconds before and after in the task evidence), and the three existing suites; if the sweep is still slow, profile again with python3 -m cProfile -s cumulative and cut the next cost it names in this task
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 -I plugin/tests/test_lanepilot.py DryPlanSkipsSelfChangeReplay` → ✗ exit 1 · from test_audit_run import STUB, typed / ModuleNotFoundError: No module named 'test_audit_run' [ran] [world c30dcdb9a4] (2026-12-03T18:48:23Z)
- (ac 2) `python3 -I plugin/tests/test_steer.py TaskEventsScanOnce` → ✗ exit 1 · from helpers import ForemanTestCase, read_text / ModuleNotFoundError: No module named 'helpers' [ran] [world c30dcdb9a4] (2026-12-03T18:48:23Z)
- (ac 3) `timeout 90 sampo lane pilot --all --dry` → ✗ exit 2 · e.g.: sampo lane new / Next: sampo next [ran] [world c30dcdb9a4] (2026-12-03T18:48:23Z)
- (ac 4) `python3 -I plugin/tests/test_lanepilot.py && python3 -I plugin/tests/test_steer.py && python3 -I plugin/tests/test_selfgate.py` → ✗ exit 1 · from test_audit_run import STUB, typed / ModuleNotFoundError: No module named 'test_audit_run' [ran] [world c30dcdb9a4] (2026-12-03T18:48:23Z)
## Log
- 2026-12-01T19:46:27Z created
## Follow-ups captured
