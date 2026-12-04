---
id: T-3970
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-08T18:13:12Z
updated: 2026-11-08T20:53:20Z
base: 16fb5f3a3ce3c588094b6ce924932ca46014ba38
base_tree: 62202a2f16e4bd04fb71741f9597f0421c8407da
predict_minutes: 18
predict_attempts: 1
plan0_at: 2026-11-08T18:13:36Z
plan0_scope: []
lane_stop: merged 2026-11-08T19:25:19Z
lane_verified: b00551997348c834c5ff496d4dede5a47c0b9295
verified: strong
unproven: [meaning]
---
# FIX: the land closes tasks with its own in-memory code (train._sampo calls cli.main in…
## Raw request
> FIX: the land closes tasks with its own in-memory code (train._sampo calls cli.main in the land process), so after a train merges a new verb and its docs, every later close in that land run is refused by the self-docs check: on 2026-11-08 T-3936, T-3940, T-3932 and T-3890 were refused with '`fm do`/`fm shape` isn't an fm command' (both verbs exist; the land process predates them), and _refused_before then blocks their retry for 6 h. Run each close (task finish, ship) as a fresh sampo process on the current checkout
## Interpretation
Reading 1: train._sampo, used by the land for each close (task finish) and the ship, runs cli.main inside the long-lived land process, so its parser, checks and docs rules are the code from when the land started; after a train merges new verbs and docs, the self-docs check refuses every later close. Run _sampo as a fresh process (sys.executable plugin/bin/sampo) on the current checkout, same cwd and env. Reading 2 (ruled out): restart the land after each train (re-exec): heavier, and loses the in-run state (left, hand, first ids).
## Assumptions (confidence)
## Acceptance criteria
- [x] train._sampo runs the verb in a fresh process: it works with cli.main patched to fail in the caller — verify with `python3 plugin/tests/run.py test_lane_land`
## Non-goals
## Approach (options → choice → why)
1. Do less: reload sampo modules (importlib.reload) before each close. Fails if: module-level state and cross-imports make reloads partial. Likely outcome: flaky.
2. Use what exists: subprocess.run([sys.executable, PLUGIN_ROOT/bin/sampo, *argv]) with capture_output, keeping _sampo's (rc, out, err) contract. Fails if: a close needs in-process state (none: it was a command line). Likely outcome: each close runs the merged code; ~0.5 s more per close.
3. Full: re-exec the land at each train boundary with its state serialized. Fails if: more moving parts. Likely outcome: same fix, more code.
Choice 2 (90%).
## Risks and rollback
## Execution prompt
## Steps
1. [x] failing test in test_lane_land: with sampo.cli.main patched to raise, train._sampo(['--version']) still returns exit 0 and the version
2. [x] train._sampo: subprocess.run of sys.executable PLUGIN_ROOT/bin/sampo with argv, text, capture_output; same (rc, out, err)
3. [x] test_lane_land and test_lane_train green (their land closes go through the subprocess); scans green
## Resume here
## Docs impact
none: the land's internals (train.py)
## Verification evidence
- `python3 plugin/tests/run.py test_lane_land -k closes_run_the_checkouts` → ✗ exit 1 · Ran 1 tests in 2.0s (1 jobs, 16 at a time; slowest: FreshProcess 0s; cpu 1.9 s) / FAILED (1 classes: test_lane_land.FreshProcess) (start tree + this task's tests) [ran] [tree f7440d7753f8] [world 3c28630d6b] (2026-11-08T18:14:41Z)
- `python3 plugin/tests/run.py test_lane_land -k closes_run_the_checkouts` → exit 0 · Ran 1 tests in 0.6s (1 jobs, 16 at a time; slowest: FreshProcess 0s; cpu 0.5 s) / OK [ran] [tree f7440d7753f8] [world 3c28630d6b] (2026-11-08T18:14:41Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_land` → exit 0 · Ran 0 tests in 1.2s (0 jobs, 16 at a time; slowest: ; cpu 1.1 s); 23 more green in the cache / OK [ran] [tree f7440d7753f8] [world 3c28630d6b] (2026-11-08T18:14:49Z)
- (step 1) `python3 plugin/tests/run.py test_lane_land -k closes_run_the_checkouts` → exit 0 · Ran 1 tests in 0.5s (1 jobs, 16 at a time; slowest: FreshProcess 0s; cpu 0.4 s) / OK [ran] [tree f7440d7753f8] [world 3c28630d6b] (2026-11-08T18:14:50Z)
- (step 2) `python3 plugin/tests/run.py test_lane_land test_lane_train` → exit 0 · Ran 0 tests in 1.5s (0 jobs, 16 at a time; slowest: ; cpu 1.3 s); 64 more green in the cache / OK [ran] [tree f7440d7753f8] [world 3c28630d6b] (2026-11-08T18:14:51Z)
- (step 3) `python3 plugin/tests/run.py test_lane_land test_lane_train test_left_out test_rename_scan` → exit 0 · Ran 21 tests in 4.8s (18 jobs, 16 at a time; slowest: AffectedGate.test_a_lane_needing_a_left_out_lane_is_caught_by_the_confirm 2s, AffectedGate.test_a_gate_that_passed_before_the_red_one_reruns_in_th [ran] [tree f7440d7753f8] [world 3c28630d6b] (2026-11-08T18:14:56Z)
- (audit self) `re-read git show HEAD: _sampo now runs [sys.executable, c.PLUGIN_ROOT/bin/sampo, *argv] with capture_output and text, same (rc, out, err); its two callers (_close's task finish, the ship) parse rc and text as before; cwd and env inherited from the land (the main checkout, its FOREMAN_ vars); io import dropped as unused` → clean: the new test fails with cli.main patched to raise on the start tree and passes now; test_lane_land, test_lane_train, scans 82 OK (closes go through the subprocess in those tests) [tree f7440d7753f8] (2026-11-08T18:15:06Z)
- (audit adversary) `argv injection: the argv comes from the land (task ids from briefs, TITLE lines already through close_line: one printable line, no link), passed as a list with no shell; a title starting with '-' lands after --commit as its value` → held: no shell, no string building; argparse takes --commit's next token as its value [tree f7440d7753f8] (2026-11-08T18:15:06Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_land` → exit 0 · Ran 25 tests in 23.4s (2 jobs, 16 at a time; slowest: Land 21s, CloseFields 1s; cpu 23.9 s); 1 more green in the cache / OK [ran] [tree b058b47c5740] [world 3c28630d6b] (2026-11-08T20:53:05Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 569318bb7)` → as recorded before the merge, after lane tip 569318bb7 [tree b058b47c5740] (2026-11-08T20:53:05Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 569318bb7)` → as recorded before the merge, after lane tip 569318bb7 [tree b058b47c5740] (2026-11-08T20:53:05Z)
## Log
- 2026-11-08T18:13:12Z created
- 2026-11-08T18:13:29Z planned: it has criteria and steps
- 2026-11-08T18:13:30Z set status=planned
- 2026-11-08T18:13:30Z lane: ~/.claude/foreman.lanes/T-3970 on foreman/T-3970
- 2026-11-08T18:13:36Z focused
- 2026-11-08T18:13:36Z predicted from its closes: 18 min, 1 attempt(s)
- 2026-11-08T19:25:19Z merged foreman/T-3970 in merge train
- 2026-11-08T19:55:50Z verified: the full suite is green on 5498b806b, which contains b00551997
- 2026-11-08T20:53:12Z done
- 2026-11-08T20:53:15Z committed b9fd56321 (1 file)
- 2026-11-08T20:53:20Z lane removed: ~/.claude/foreman.lanes/T-3970
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3707 [FIX L, done, 5 steps] Finish T-2742's plugin rename: the marketplace and plugin ids become sampo (sampo@sampo, sampo-ui@sampo, sampo-design@sampo) with a one-ste…
- T-2766 [FEATURE M, done, 3 steps] sampo's verbs, SAMPO_* env and the Sampo-Task trailer (T-2742 step 2): smith, rune, moons, louhi, underworld and ward run silently as t…
- T-3968 [FIX M, planned, 3 steps] FIX: a merged lane's task closed from the main checkout is judged on the whole main diff…
- decision 2026-11-08: [costly] Parked T-3926 at a one-way, ambiguous step: implement sampo safe / safe off (cli verb reusing serve.panic_stop and c.set_panic; land/train …
- similar past tasks were L: consider --tier L
## Close fields
CHANGELOG: The land closes each merged task and ships with a fresh sampo process, so verbs and docs merged during a long land run no longer get its closes refused as unknown commands (T-3970)
TITLE: The land closes tasks with the checkout's current code, not its own (T-3970)
LESSON: A long-lived process that judges the code it is changing must re-read that code; calling into its own imports judges today's merges with yesterday's rules.
DOCS: none: the land's internals (train.py)
## Lessons
- A long-lived process that judges the code it is changing must re-read that code; calling into its own imports judges today's merges with yesterday's rules.
## Files touched
- README.md
- docs/map/ops-2.md
- plugin/lib/sampo/cost.py
- plugin/lib/sampo/outcomes.py
- plugin/lib/sampo/repeats.py
- plugin/lib/sampo/train.py
- plugin/tests/test_outcome_probes.py
- plugin/tests/test_repeats.py
