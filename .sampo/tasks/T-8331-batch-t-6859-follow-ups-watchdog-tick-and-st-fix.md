---
id: T-8331
type: FIX
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/watchdog.py, plugin/lib/sampo/louhi.py, plugin/lib/sampo/train.py, plugin/tests/test_watchdog.py, plugin/tests/test_louhi_models.py, plugin/tests/test_train.py]
depends_on: []
source: discovered
created: 2026-11-29T23:26:07Z
updated: 2026-12-03T06:12:57Z
asked: derived
batch: [T-6882, T-7086, T-7132, T-7549, T-7550]
inferred_deps: [T-5247, T-6300]
inferred_why: T-5247: named in its request; T-6300: named in its request
lane_branch: foreman/T-8331
base: d566f9daa953220c3c6026600e0f988f21b8ca41
base_tree: 92d9ea0cbe9dc9d3e87b481af7d8dec124c30a78
lane_born: 2026-12-02T17:29:13Z
predict_minutes: 52
predict_attempts: 1
plan0_at: 2026-12-02T17:29:22Z
plan0_scope: [plugin/lib/sampo/watchdog.py, plugin/lib/sampo/louhi.py, plugin/lib/sampo/train.py, plugin/tests/test_watchdog.py, plugin/tests/test_louhi_models.py, plugin/tests/test_train.py]
builder_model: haiku
review_tree: a0be29289c83
changes_asked: ae1f95b3b3e1764f7
changes_asked_at: 2026-12-02T17:58:01Z
changes_asked_tree: a0be29289c83
paused_tree: a0be29289c83211b50e3ecfe789eff8b416ec621
run_kept: ~/.claude/foreman.lanes/T-8331
---
# Batch: T-6859 follow-ups: watchdog tick and St…; FIX: no test makes a real stage cut thr…; louhi.adopt_models (louhi.py…
## Raw request
> T-6882: T-6859 follow-ups: watchdog tick and Stop sweep read-modify-write watchdog.json with no lock (last write wins, drops advice); not_run advice never expires so a stuck stage goes silent; the 40-lane replay stubs _slots/builders_cap/awaiting_merge, add one census test on real lane fixtures
> T-7086: FIX: no test makes a real stage cut through a caller and checks that the caller moves on to its next item (the Deadline tests call stop() themselves). Add one per caller: land (_accept), replay (gate), verify (builder_brief), ship (release).
> T-7132: louhi.adopt_models (louhi.py ~1524) takes a caller-supplied result, the same class as the placebench adopt fix in T-5247; make it read its own rows
> (a follow-up captured on T-5247)
> T-7549: the land-restart test stubs the restart flag (train.land returns restart True) so the restart decision and Sampo-module change detection are never run; add a case where a real lane touches plugin/lib/sampo/*.py (T-7189 reviewer, intent LOW)
> (a follow-up captured on T-7189)
> T-7550: T-6168 class-wall fix still to make at train.py::_run: each named test takes the raw run wall, and class_load/class_wall are deleted (its andon: one edit blocked by T-6300's lease on _run). The review's edge and intent findings on train.py:2434 stay open until it lands.
> (a follow-up captured on T-7189)
## Interpretation
Reading 1: do T-6882, T-7086, T-7132, T-7549, T-7550 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8331. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-6882 the watchdog tick and the Stop sweep both write watchdog.json under the project lock, so a concurrent write is not lost — verify with `python3 plugin/tests/run.py test_watchdog`
- [ ] T-6882 a not_run advice expires, so a stage that stays stuck is announced again after the expiry — verify with `python3 plugin/tests/run.py test_watchdog`
- [ ] T-6882 the census test runs on real lane fixtures with _slots, builders_cap and awaiting_merge not stubbed — verify with `python3 plugin/tests/run.py test_watchdog`
- [ ] T-7086 the land stage cut runs through _accept and the test checks that land moves on to its next item — verify with `python3 plugin/tests/run.py test_lanes`
- [ ] T-7086 the replay gate stage cut runs through the gate and moves on to the next item — verify with `python3 plugin/tests/run.py test_lanes`
- [ ] T-7086 the verify stage cut runs through builder_brief and moves on to the next item — verify with `python3 plugin/tests/run.py test_lanes`
- [ ] T-7086 the ship stage cut runs through release and moves on to the next item — verify with `python3 plugin/tests/run.py test_lanes`
- [ ] T-7132 louhi.adopt_models reads its own exam rows and takes only the run id, so a caller-supplied result cannot authorise a model — verify with `python3 plugin/tests/run.py test_louhi_models`
- [ ] T-7132 a second adopt_models call with the same run writes nothing — verify with `python3 plugin/tests/run.py test_louhi_models`
- [ ] T-7549 the land-restart test runs a real lane that touches plugin/lib/sampo/*.py and checks that the restart decision is taken — verify with `python3 plugin/tests/run.py test_train`
- [ ] T-7549 the restart flag is not stubbed in that case, and the module change detection in train.py CodeWatch is exercised — verify with `python3 plugin/tests/run.py test_train`
- [ ] T-7550 each named test in train.py _run takes the raw run wall, and class_load and class_wall are gone from train.py — verify with `python3 plugin/tests/run.py test_train`
- [ ] T-7550 the review edge and intent findings on train.py:2434 are covered by a test that fails without the class-wall change — verify with `python3 plugin/tests/run.py test_train`
## Non-goals
## Approach (options → choice → why)
Scope: five follow-ups (T-6882, T-7086, T-7132, T-7549, T-7550). They touch plugin/lib/sampo/watchdog.py (_load, note, tick, advise, check_advice, the watchdog.json writes at _path near line 383), plugin/lib/sampo/louhi.py (adopt_models near line 1546, which takes a caller-supplied res), plugin/lib/sampo/placebench.py (adopt near line 120, the model the louhi fix should copy), plugin/lib/sampo/train.py (land near line 4901, the restart and CodeWatch code near lines 4266 to 4293, _run near line 2661 with class_load and class_wall), and the tests plugin/tests/test_watchdog.py, test_louhi_models.py, test_train.py, test_lanes.py (replay stubs and the Deadline tests for the stage cut callers).  Options: 1. Fix all five follow-ups in one pass, each test-first. Fails if: the train.py _run change and the land restart test interact, so one red class blocks four members. 2. Do less: fix only the defects with user-visible effect (the lost watchdog.json update and the silent stuck stage, the adopt_models caller-supplied result, the restart test that never detects a Sampo module change) and log the rest. Likely outcome: the T-7086 stage cut tests and the T-7550 class-wall edit are captured for a later pass, leaving the test gap open. 3. Reuse what exists: make watchdog writes go through the project lock (core.lock with the hook budget, as the other state writers do) and one atomic write; copy the adopt shape from placebench.adopt (read the rows, score here, take only the run id), so louhi.adopt_models reads its own exam rows; use the real lane fixtures the test_lanes replay already builds for the census test. Fails if: a read-modify-write under the lock runs in the Stop hook, which has a 30 s kill budget, so the hook must take the short budget and skip, not block. Likely outcome: small diffs that reuse helpers already in the code.  Choice 3 (65%): option 3 reuses the lock and the adopt pattern that already exist, so each fix is a few lines and its test copies a working shape. The Stop sweep takes the lock with the hook budget and records a skipped sweep instead of blocking. The not_run advice gets an expiry field, set in advise, so a stuck stage is re-announced after the expiry. T-7086 adds one stage-cut test per named caller (land, replay, verify, ship) that runs the real stage cut and checks the next item, instead of calling stop() itself. T-7550 follows the finding exactly: each named test takes the raw run wall and class_load and class_wall are deleted in train.py _run.
## Risks and rollback
Affected: the watchdog advice the lead reads (a wrong expiry re-announces an old stuck stage or hides a live one), the Stop hook (30 s kill budget, so the watchdog lock must use the short budget and never block), the louhi model adoption (a model goes live only through its own exam rows), and the land path (train._run timing). Rollback: revert the merge commit of this task; the watchdog, louhi and train changes are separate and can be reverted one at a time.
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/lanes.py, plugin/tests/test_lane_train.py, CHANGELOG.md, plugin/tests/test_lanes.py, plugin/lib/sampo/cli.py; past FIXes T-6725, T-6768, T-6853, T-6896, T-6950.
## Execution prompt
## Steps
1. [ ] Read each member. Write the failing tests for every member first: watchdog, lanes stage cut, louhi, train restart, train _run.
2. [x] T-6882: in plugin/lib/sampo/watchdog.py take the project lock around the tick and the Stop-sweep writes of watchdog.json (short budget; a busy lock skips the sweep and records it); add an expiry to not_run advice in advise and check_advice; replace the stubbed census replay in plugin/tests/test_watchdog.py with real lane fixtures.
3. [x] T-7132: in plugin/lib/sampo/louhi.py change adopt_models to take the run id and read its rows, following placebench.adopt; update plugin/tests/test_louhi_models.py.
4. [x] T-7086: add one stage-cut test per caller (land _accept, replay gate, verify builder_brief, ship release) in plugin/tests/test_lanes.py that runs the real cut and checks the next item.
5. [x] T-7549: in plugin/tests/test_train.py add the case where a real lane touches plugin/lib/sampo/*.py and check the restart decision in train.land (near line 4901) and CodeWatch (near lines 4266 to 4293).
6. [x] T-7550: in plugin/lib/sampo/train.py _run (near line 2661) take the raw run wall in each named test and delete class_load and class_wall; cover train.py:2434 with the test.
7. [ ] Run each member's new tests with -k only, then the full gates and one review at close.  <- CURRENT
## Resume here
<!-- auto -->
- 2026-12-02T17:56:16Z step 7/7: Run each member's new tests with -k only, then the full gates and one review at close.
- git: foreman/T-8331; 6 uncommitted: plugin/lib/sampo/louhi.py, plugin/lib/sampo/watchdog.py, plugin/tests/test_lanes.py, plugin/tests/test_louhi_models.py, plugin/tests/test_train.py, plugin/tests/test_watchdog.py
- touched since last checkpoint: plugin/tests/test_lanes.py, plugin/tests/test_train.py
## Docs impact
## Verification evidence
- (ac 1) `cd ~/.claude/foreman.lanes/T-8331 && timeout 110 python3 plugin/tests/run.py test_watchdog 2>&1 | tail -4` → exit 0 · Ran 17 tests in 89.5s (1 jobs, 14 at a time; slowest: Ticks 5s; cpu 20.2 s; waited 10 s of 90 s wall for a slot (11%), 10 s summed over jobs); 65 more green in the cache / OK [ran] [tree e6a05da8919a] [world c30dcdb9a4] (2026-12-02T17:45:41Z)
- (ac 2) `cd ~/.claude/foreman.lanes/T-8331 && timeout 110 python3 plugin/tests/run.py test_watchdog 2>&1 | tail -4` → exit 0 · Ran 17 tests in 89.5s (1 jobs, 14 at a time; slowest: Ticks 5s; cpu 20.2 s; waited 10 s of 90 s wall for a slot (11%), 10 s summed over jobs); 65 more green in the cache / OK [ran] [tree e6a05da8919a] [world c30dcdb9a4] (2026-12-02T17:45:41Z)
- (ac 3) `cd ~/.claude/foreman.lanes/T-8331 && timeout 110 python3 plugin/tests/run.py test_watchdog 2>&1 | tail -4` → exit 0 · Ran 17 tests in 89.5s (1 jobs, 14 at a time; slowest: Ticks 5s; cpu 20.2 s; waited 10 s of 90 s wall for a slot (11%), 10 s summed over jobs); 65 more green in the cache / OK [ran] [tree e6a05da8919a] [world c30dcdb9a4] (2026-12-02T17:45:41Z)
- (step 2) `cd ~/.claude/foreman.lanes/T-8331 && timeout 110 python3 plugin/tests/run.py test_watchdog 2>&1 | tail -4` → exit 0 · Ran 17 tests in 89.5s (1 jobs, 14 at a time; slowest: Ticks 5s; cpu 20.2 s; waited 10 s of 90 s wall for a slot (11%), 10 s summed over jobs); 65 more green in the cache / OK [ran] [tree e6a05da8919a] [world c30dcdb9a4] (2026-12-02T17:45:41Z)
- (step 2) `python3 plugin/tests/run.py test_watchdog` → exit 0 · Ran 0 tests in 61.1s (0 jobs, 14 at a time; slowest: ; cpu 13.7 s); 82 more green in the cache / OK [ran] [tree a0be29289c83] [world c30dcdb9a4] (2026-12-02T17:51:20Z)
- (step 3) `python3 plugin/tests/run.py test_louhi_models -k AdoptReadsOwnRows` → exit 0 · Ran 5 tests in 31.7s (1 jobs, 14 at a time; slowest: AdoptReadsOwnRows 2s; cpu 2.0 s; waited 20 s of 32 s wall for a slot (64%), 20 s summed over jobs) / OK [ran] [tree a0be29289c83] [world c30dcdb9a4] (2026-12-02T17:51:57Z)
- (step 4) `python3 plugin/tests/run.py test_lanes -k StageCuts` → exit 0 · Ran 4 tests in 15.5s (1 jobs, 14 at a time; slowest: StageCuts 6s; cpu 2.1 s) / OK [ran] [tree a0be29289c83] [world c30dcdb9a4] (2026-12-02T17:52:17Z)
- (step 5) `python3 plugin/tests/run.py test_train -k no_stub` → exit 0 · Ran 1 tests in 33.2s (1 jobs, 14 at a time; slowest: PipelineLanesTrainFirst 12s; cpu 3.3 s; waited 14 s of 33 s wall for a slot (41%), 14 s summed over jobs) / OK [ran] [tree a0be29289c83] [world c30dcdb9a4] (2026-12-02T17:52:56Z)
- (step 6) `python3 plugin/tests/run.py test_train -k class_load_and_class_wall` → exit 0 · Ran 1 tests in 8.7s (1 jobs, 14 at a time; slowest: PipelineLanesTrainFirst 2s; cpu 1.7 s) / OK [ran] [tree a0be29289c83] [world c30dcdb9a4] (2026-12-02T17:53:10Z)
## Log
- 2026-11-29T23:26:07Z created
- 2026-12-01T03:25:30Z set scope=['plugin/lib/sampo/watchdog.py', 'plugin/lib/sampo/louhi.py', 'plugin/lib/sampo/train.py', 'plugin/tests/test_watchdog.py', 'plugin/tests/test_louhi_models.py', 'plugin/tests/test_train.py']
- 2026-12-02T17:29:13Z lane: ~/.claude/foreman.lanes/T-8331 on foreman/T-8331
- 2026-12-02T17:29:22Z focused
- 2026-12-02T17:29:22Z predicted from its closes: 52 min, 1 attempt(s)
- 2026-12-02T17:58:18Z blocked: Partly done, not closed. Passing with -k runs: T-6882 criteria 1-3 (watchdog tick and Stop sweep write under the project lock; busy lock skips and notes the write; not_run advice expires after 2*WAIT_S; census test passes on current code); T-7132 criteria 8-9 (adopt_models takes only a run id, raises ValueError otherwise; second adopt writes nothing); T-7086 criteria 4-7 (four cut tests pass on current code, but they check the cut's return, not that the caller moves on). Open: (a) T-7086 'moves on' not pinned at the callers (review intent MEDIUM); (b) T-7549 criterion 10: the module change is written inside a patched CodeWatch.__init__, so no lane's merge is the trigger; (c) T-7550 criteria 12-13: the raw wall is on base already, so no regression test is shown to fail without it, and no raw-wall test through _run exists (named-class gate run not reachable in the harness); (d) watchdog.tick read-modify-write is unlocked: _load runs before the project-lock write, lost updates are blocked only by night's tick.lock. Review (one fm-reviewer pass): changes needed. Also LOW: census test stubs recover.held and unshipped_read; busy-skipped write drops this tick's advice. Nothing committed; lane branch foreman/T-8331 holds the edits.
- 2026-12-03T06:11:52Z lane removed: ~/.claude/foreman.lanes/T-8331 (branch foreman/T-8331 kept: not merged)
- 2026-12-03T06:12:57Z unblocked
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6659 [FIX L, blocked, 9 steps] Batch: An active task's focus dropped without …; Merge train probes run each lane on the…; T-4487 follow-ups: a securit… — lesson: a fix…
- T-6831 [PERFORMANCE M, blocked, 3 steps] Batch: Sampo task dissent resolve reprints eve…; A ship reruns the whole suite after eve…; A behind-verify sweep while … — lesso…
- T-6620 [FIX M, done, 8 steps] Batch: A builder edited a file whose lease ano…; A lane's edits are credited to the sess…; A whole-file lease on cli.py… — lesson: A state …
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_batch.py, plugin/tests/test_accept_check.py, plugin/tests/test_accept_harness.py, plugin/tests/test_accept_restart.py, plugin/tests/t…
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/lib/sampo/louhi.py, plugin/lib/sampo/train.py, plugin/lib/sampo/watchdog.py, plugin/tests/test_louhi_models.py, plugin/tests/test_train.py, plugin/tests/test_watchdog.py; re-ground the plan against them before editing
