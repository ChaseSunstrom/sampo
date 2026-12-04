---
id: T-5004
type: FEATURE
tier: S
status: planned
priority: normal
scope: [plugin/lib/sampo/train.py, plugin/lib/sampo/ledger.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/cli.py]
depends_on: []
source: user
created: 2026-11-18T20:58:33Z
updated: 2026-12-03T06:11:50Z
lane_branch: foreman/T-5004
base: f5330ee305f3f85c15f3b97d96ed49db17d724db
base_tree: d8d5b27907272666f852f8c43b5dc21f99e4cf07
predict_minutes: 4
predict_attempts: 1
plan0_at: 2026-11-18T21:00:25Z
plan0_scope: []
reviewed_tip: f5330ee305f3f85c15f3b97d96ed49db17d724db
resume_why: the land parked the lane: merge_conflict
builder_model: haiku
review_tree: d8d5b2790727
ptier: risky
ptier_why: sensitive: design/sampo/tokens.json, install.sh, mods/sampo-ui/hooks/hooks.json, 7 left out; hook, guard, schema or migration path: mods/sampo-ui/hooks/board-palette.ts, mods/sampo-ui/hooks/canvas.ts, mods/sampo-ui/hooks/hooks.json, 20 left out
pilot_for: tip:9a85d7d7f0c6f03e6fa4b85b01d08f3c1d7244c7
verified: strong
unproven: [docs, infra, tui-unshot, ui-unshot]
pilot_done_for: tip:9a85d7d7f0c6f03e6fa4b85b01d08f3c1d7244c7
pilot_done_tip: 9a85d7d7f0c6f03e6fa4b85b01d08f3c1d7244c7
pilot_outcome: accepted
pilot_reason: 
pilot_done_at: 2026-11-27T06:21:27Z
pilot_exc_tip: 9a85d7d7f0c6f03e6fa4b85b01d08f3c1d7244c7
pilot_exc_tries: 1
deferred_to: T-7443
deferred_tree: d8d5b2790727
pilot_tip: 7578d1e7f29ef4e700bf75f60682041e3569b0a8
pilot_code: 0f596f0c36cc
pilot_ok: [maintainer:7578d1e7f29ef4e700bf75f60682041e3569b0a8]
changes_asked: aeb90001369572f40
changes_asked_at: 2026-11-27T18:59:27Z
changes_asked_tree: e2b9a6ad3994
accepted_tip: f5330ee305f3f85c15f3b97d96ed49db17d724db
accepted_at: 1795807128.0
plan_verify: [python3 plugin/tests/run.py test_serve -k MaxCapRaise, python3 -m unittest plugin.tests.test_lanepilot_trigger, sampo research show brainstorm-20261130-intelligence]
start_refused: your HEAD f5330ee305f3f85c15f3b97d96ed49db17d724db and the brief's base f7ed2c48978da708756b8ec9bebe9fa1134c80ed have diverged: stop and report both commits (nothing was focused)
parked_tip: f5330ee305f3f85c15f3b97d96ed49db17d724db
parked_for: T-10109
---
# land_train lines split live from pushed: lane_live ledger event and accept-to-pushed in sampo status (slice of T-4307)
## Raw request
> land_train lines split live from pushed: lane_live ledger event and accept-to-pushed in sampo status (slice of T-4307)
## Interpretation
Reading 1 (chosen): live means merged on the local build branch (land_train at), pushed means the first good ship_done after it; today last_land calls the ship end live. Reading 2 (ruled out): leave live as ship end; because the T-4232 design defines live as the local branch and pushed as origin.
## Assumptions (confidence)
## Acceptance criteria
- [x] last_land reports live (seconds from accept to its train's merge) and pushed (to the end of the first good ship after it) separately; each merged lane writes a lane_live event — verify with `python3 plugin/tests/run.py test_land_live_pushed`
## Non-goals
## Approach (options → choice → why)
1) use what exists: land_train and ship_done events in train._train_times/last_land (train.py:1850-1895); add lane_live events and a pushed list; likely outcome: small and safe. 2) do less: only rename in the status line; fails if: no ledger clock for measure. 3) new events from the ship side; fails if: ship does not know lane accept times. Choice 1 (90%): smallest change on the recorded data.
## Risks and rollback
## Execution prompt
## Steps
1. [x] in train.py add lane_live events in _train_times and a pushed list in last_land/land_line; test in plugin/tests/test_land_live_pushed.py
## Resume here
<!-- auto -->
- 2026-11-27T18:58:30Z steps 1/1 done
- git: worktree-wf_c3d9fea7-18b-7; 3 uncommitted: CHANGELOG.md, plugin/lib/sampo/train.py, plugin/tests/test_land_live_pushed.py
- touched since last checkpoint: plugin/lib/sampo/train.py, plugin/tests/test_land_live_pushed.py, CHANGELOG.md
- failures met: terminated timeout 0 python0 run.py test_measure test_train test_land_ship 0>&0 | tail -0
## Docs impact
none: the status line and events are in code and docs/map/files-lib-3.md already describes accept-to-live
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_land_live_pushed 2>&1 | tail -15` → ✗ exit 1 · Ran 1 tests in 16.1s (1 jobs, 8 at a time; slowest: LivePushed 0s; cpu 5.0 s) / FAILED (1 classes: test_land_live_pushed.LivePushed) [ran] [tree b029ea2351bb] [world c30dcdb9a4] (2026-11-18T21:02:03Z)
- (ac 1) `python3 plugin/tests/run.py test_land_live_pushed 2>&1 | tail -30` → ✗ exit 1 · Ran 10 tests in 12.0s (1 jobs, 8 at a time; slowest: LivePushed 0s; cpu 2.8 s) / FAILED (1 classes: test_land_live_pushed.LivePushed) [ran] [tree 2e84d2887bb3] [world c30dcdb9a4] (2026-11-18T21:02:20Z)
- (ac 1) `python3 plugin/tests/run.py test_land_live_pushed 2>&1 | tail -30` → exit 0 · Ran 10 tests in 14.4s (1 jobs, 8 at a time; slowest: LivePushed 0s; cpu 5.7 s) / OK [ran] [tree 3b90a5851d81] [world c30dcdb9a4] (2026-11-18T21:03:10Z)
- (step 1) `python3 plugin/tests/run.py test_land_live_pushed 2>&1 | tail -30` → exit 0 · Ran 10 tests in 14.4s (1 jobs, 8 at a time; slowest: LivePushed 0s; cpu 5.7 s) / OK [ran] [tree 3b90a5851d81] [world c30dcdb9a4] (2026-11-18T21:03:10Z)
- (step 1) `python3 plugin/tests/run.py test_land_live_pushed` → exit 0 · Ran 0 tests in 6.2s (0 jobs, 8 at a time; slowest: ; cpu 2.4 s); 10 more green in the cache / OK [ran] [tree 3b90a5851d81] [world c30dcdb9a4] (2026-11-18T21:03:21Z)
- (ac 1) `cd ~/.claude/foreman/.claude/worktrees/wf_c3d9fea7-18b-7 && python3 plugin/tests/run.py test_land_live_pushed 2>&1 | tail -8` → ✗ exit 1 · Ran 11 tests in 3.6s (1 jobs, 8 at a time; slowest: LivePushed 0s; cpu 2.3 s) / FAILED (1 classes: test_land_live_pushed.LivePushed) [ran] [tree b37d9d643809] [world c30dcdb9a4] (2026-11-18T21:23:09Z)
- (ac 1) `cd ~/.claude/foreman/.claude/worktrees/wf_c3d9fea7-18b-7 && timeout 500 python3 plugin/tests/run.py test_land_live_pushed 2>&1 | tail -3` → exit 0 · Ran 0 tests in 4.0s (0 jobs, 8 at a time; slowest: ; cpu 2.2 s); 11 more green in the cache / OK [ran] [tree c2149859826d] [world c30dcdb9a4] (2026-11-18T21:33:38Z)
- (step 1) `python3 plugin/tests/run.py test_land_live_pushed` → exit 0 · Ran 0 tests in 3.9s (0 jobs, 8 at a time; slowest: ; cpu 2.3 s); 11 more green in the cache / OK [ran] [tree c2149859826d] [world c30dcdb9a4] (2026-11-18T21:33:46Z)
- (audit adversary) `Tried missing or zero accept time, old ledger events without at, ship_done without end, failed ship, early ship, multi-train lands, ledger write failure` → Held: guards skip bad data, negatives clamped, failures swallowed and tested [tree 605c121e6108] (2026-11-18T21:34:04Z)
- (audit intent) `fm-reviewer 2026-11-19: Read the diff, train.py at 1287-1310, 1849-1910 and 2253 in the lane, and the new test file against the one criterion.` → Met: last_land returns live (accept to land_train `at`, now the fast-forward moment) and pushed (to the first good ship's end) separately, a lane_live event is written per merged lane with an accept time, and test_land_live_pushed has 11 tests that exercise this. [tree c2149859826d] (2026-11-19T12:54:09Z)
- (audit edge) `fm-reviewer 2026-11-19: Traced missing accepted_at, missing merged_at, ship_done without end, failed or earlier ships, multi-train lands, and a failing ledger write through the code.` → Guards hold (_accepted returns None, falsy `at` and `end` skipped, negatives clamped, the write is inside try/except and tested); the one gap is that test_land_ship's added pushed>=live check passes vacuously if pushed is empty. [tree c2149859826d] (2026-11-19T12:54:09Z)
- (audit adversary) `fm-reviewer 2026-11-19: Checked what the new events carry and whether any guard, shell or redaction path is touched.` → Nothing to abuse: lane_live holds only seconds, land id and train number, and goes through c.log_event, which redacts and caps the payload; no guard, hook or shell code is touched. [tree c2149859826d] (2026-11-19T12:54:09Z)
- (audit operator) `fm-reviewer 2026-11-19: Costed the added ledger writes and the ledger_tail read per land.` → One extra flocked append per accepted merged lane per train (a few per land, off the hot path) and no extra reads (ledger_tail still filters to land_train and ship_done); the multiplied cost is negligible. [tree c2149859826d] (2026-11-19T12:54:09Z)
- (audit adversary) `patch-id of the lane's own diff before and after merging trunk (git patch-id --stable)` → met: trunk merged clean and the lane's own patch is unchanged (d7aa5cbda447211d87bec0485ec920e9a7604c51); its earlier fm-reviewer lenses stand [tree 59560722136a] (2026-11-19T16:47:19Z)
- (ac 1) `timeout 500 python3 plugin/tests/run.py test_land_live_pushed 2>&1 | tail -30` → exit 0 · Ran 11 tests in 20.0s (1 jobs, 16 at a time; slowest: LivePushed 0s; cpu 19.2 s) / OK [ran] [tree d9acb25ea6be] [world c30dcdb9a4] (2026-11-27T05:49:06Z)
- (step 1) `sampo status | grep 'Last land'` → ✗ exit 1 · sampo: running the lane's own plugin at ~/.claude/foreman/.claude/worktrees/wf_c3d9fea7-18b-7 [ran] [tree ecba6f47ae65] [world c30dcdb9a4] (2026-11-27T06:07:45Z)
- (ac 1) `timeout 400 python3 plugin/tests/run.py test_land_live_pushed 2>&1 | tail -25` → exit 0 · Ran 12 tests in 20.7s (1 jobs, 16 at a time; slowest: LivePushed 0s; cpu 17.4 s) / OK [ran] [tree b21cba22186f] [world c30dcdb9a4] (2026-11-27T06:09:20Z)
- (step 1) `sampo status | grep 'Last land'` → exit 0 · sampo: running the lane's own plugin at ~/.claude/foreman/.claude/worktrees/wf_c3d9fea7-18b-7 / Last land: 8 lane(s) in 5 train(s); accept-to-live median 17.0 min [ran] [tree b21cba22186f] [world c30dcdb9a4] (2026-11-27T06:09:32Z)
- (step 1) `sampo status | grep -i 'last land'` → exit 0 · sampo: running the lane's own plugin at ~/.claude/foreman/.claude/worktrees/wf_c3d9fea7-18b-7 / Last land: 1 lane(s) in 1 train(s); accept-to-live median 14.4 min [ran] [tree 37af6a643a45] [world c30dcdb9a4] (2026-11-27T06:13:23Z)
- (ac 1) `python3 plugin/tests/run.py test_land_live_pushed` → exit 0 · Ran 0 tests in 13.1s (0 jobs, 16 at a time; slowest: ; cpu 10.9 s); 13 more green in the cache / OK [ran] [tree 37af6a643a45] [world c30dcdb9a4] (2026-11-27T06:14:35Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree 37af6a643a45] [world c30dcdb9a4] (2026-11-27T06:14:35Z)
- (audit adversary) `python3 plugin/tests/run.py test_land_live_pushed: 13 OK; test_land_ship.Times: 4 OK; sampo status shows the Last land line (CLI surface run recorded after the last edit; URL surface waived, see log)` → approve with nits; LOW non-dict land_train data fixed with an isinstance guard and a test; land_line escapes, at after fast-forward, train_accepts/finite_num, pushed_seconds earliest exit-0 ship, hist guards held [tree 37af6a643a45] (2026-11-27T06:14:35Z)
- (audit self) `python3 plugin/tests/run.py test_land_live_pushed: 13 OK; test_land_ship.Times: 4 OK; sampo status shows the Last land line (CLI surface run recorded after the last edit; URL surface waived, see log)` → no findings [tree 37af6a643a45] (2026-11-27T06:14:35Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree 37af6a643a45] [world c30dcdb9a4] (2026-11-27T06:15:58Z)
- (audit adversary) `python3 plugin/tests/run.py test_land_live_pushed: 13 OK; test_land_ship.Times: 4 OK; sampo status shows the Last land line (CLI surface run recorded after the last edit; URL surface waived, see log)` → approve with nits; LOW non-dict land_train data fixed with an isinstance guard and a test; land_line escapes, at after fast-forward, train_accepts/finite_num, pushed_seconds earliest exit-0 ship, hist guards held [tree 37af6a643a45] (2026-11-27T06:15:58Z)
- (audit self) `python3 plugin/tests/run.py test_land_live_pushed: 13 OK; test_land_ship.Times: 4 OK; sampo status shows the Last land line (CLI surface run recorded after the last edit; URL surface waived, see log)` → no findings [tree 37af6a643a45] (2026-11-27T06:15:58Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 076e810822de] (2026-11-27T08:06:07Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 076e810822de] (2026-11-27T08:06:07Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree e4d883b8ace2] (2026-11-27T08:10:32Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree e4d883b8ace2] (2026-11-27T08:10:32Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree e4d883b8ace2] (2026-11-27T08:10:32Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree e4d883b8ace2] (2026-11-27T08:10:32Z)
- (audit maintainer) `fm audit run (findings deferred to T-7241)` → ok [tree e4d883b8ace2] (2026-11-27T08:10:33Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree e4d883b8ace2] (2026-11-27T15:58:59Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree e4d883b8ace2] (2026-11-27T15:58:59Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree e4d883b8ace2] (2026-11-27T15:58:59Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree e4d883b8ace2] (2026-11-27T15:59:00Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 1e5747964024] (2026-11-27T16:03:20Z)
- (ac 1) `timeout 400 python3 plugin/tests/run.py test_land_live_pushed test_land_ship 2>&1 | tail -15` → exit 0 · Ran 65 tests in 180.8s (47 jobs, 8 at a time; slowest: Behind.test_behind_a_train_lands_while_the_previous_ships_push_is_held_and_trains_cost_one_more_ship 18s, Sha.test_sha_the_ship_pushes_the_head_it_read_while_later_trains_land 17s, Times.test_times_land_lines_carry_their_time_and_the_summary_names_each_trains_minutes 12s; cpu 81.0 s; waited 163 s of 181 s wall for a slot (90%), 1109 s summed over jobs; left free slots to others: a priority run 21 s of 181 s wall); 15 more green in the cache / OK [ran] [tree a4607aebafb0] [world c30dcdb9a4] (2026-11-27T19:02:58Z)
- `python3 plugin/tests/run.py test_land_live_pushed test_land_ship` → exit 0 · Ran 0 tests in 22.6s (0 jobs, 8 at a time; slowest: ; cpu 11.4 s); 80 more green in the cache / OK [ran] [tree a4607aebafb0] [world c30dcdb9a4] (2026-11-27T19:04:56Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree a4607aebafb0] [world c30dcdb9a4] (2026-11-27T19:04:56Z)
- (audit intent) `self: re-read the fix round's diff; sampo:fm-reviewer pass (intent, adversary, edge, operator, maintainer) before this round; its MEDIUM/LOW items fixed or decided: bool/NaN accept times rejected, per-lane lane_live writes, junk land_train numbers, widening capped at 30000 lines, the CHANGELOG line moved to --changelog, the _run test renamed as a source-order pin (T-7441 for the behaviour test)` → met for train lands; lane_live on the train path only (decision recorded) [tree a4607aebafb0] (2026-11-27T19:04:56Z)
- (audit adversary) `self: re-read the fix round's diff; sampo:fm-reviewer pass (intent, adversary, edge, operator, maintainer) before this round; its MEDIUM/LOW items fixed or decided: bool/NaN accept times rejected, per-lane lane_live writes, junk land_train numbers, widening capped at 30000 lines, the CHANGELOG line moved to --changelog, the _run test renamed as a source-order pin (T-7441 for the behaviour test)` → bool and non-finite accept times now no time; no shell, guard or redaction path touched [tree a4607aebafb0] (2026-11-27T19:04:56Z)
- (audit edge) `self: re-read the fix round's diff; sampo:fm-reviewer pass (intent, adversary, edge, operator, maintainer) before this round; its MEDIUM/LOW items fixed or decided: bool/NaN accept times rejected, per-lane lane_live writes, junk land_train numbers, widening capped at 30000 lines, the CHANGELOG line moved to --changelog, the _run test renamed as a source-order pin (T-7441 for the behaviour test)` → junk gate_s/lanes no longer raise; a failed lane_live write no longer drops later lanes; ledger window bounded at 30000 [tree a4607aebafb0] (2026-11-27T19:04:56Z)
- (audit operator) `self: re-read the fix round's diff; sampo:fm-reviewer pass (intent, adversary, edge, operator, maintainer) before this round; its MEDIUM/LOW items fixed or decided: bool/NaN accept times rejected, per-lane lane_live writes, junk land_train numbers, widening capped at 30000 lines, the CHANGELOG line moved to --changelog, the _run test renamed as a source-order pin (T-7441 for the behaviour test)` → status reads at most 30000 ledger lines per call (decision recorded) [tree a4607aebafb0] (2026-11-27T19:04:56Z)
- (audit maintainer) `self: re-read the fix round's diff; sampo:fm-reviewer pass (intent, adversary, edge, operator, maintainer) before this round; its MEDIUM/LOW items fixed or decided: bool/NaN accept times rejected, per-lane lane_live writes, junk land_train numbers, widening capped at 30000 lines, the CHANGELOG line moved to --changelog, the _run test renamed as a source-order pin (T-7441 for the behaviour test)` → test_run_source_orders pins source order, a behaviour test is T-7441; the blanket except in cli.py is T-7442 [tree a4607aebafb0] (2026-11-27T19:04:56Z)
- (audit self) `self: re-read the fix round's diff; sampo:fm-reviewer pass (intent, adversary, edge, operator, maintainer) before this round; its MEDIUM/LOW items fixed or decided: bool/NaN accept times rejected, per-lane lane_live writes, junk land_train numbers, widening capped at 30000 lines, the CHANGELOG line moved to --changelog, the _run test renamed as a source-order pin (T-7441 for the behaviour test)` → no findings [tree a4607aebafb0] (2026-11-27T19:04:56Z)
- `python3 plugin/tests/run.py test_land_live_pushed test_land_ship` → exit 0 · reused: the same command passed on this tree and world at 2026-11-27T19:04:56Z [ran] [tree a4607aebafb0] [world c30dcdb9a4] (2026-11-27T19:06:14Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree a4607aebafb0] [world c30dcdb9a4] (2026-11-27T19:06:14Z)
- (audit intent) `self: re-read the fix round's diff; sampo:fm-reviewer pass (intent, adversary, edge, operator, maintainer) before this round; its MEDIUM/LOW items fixed or decided: bool/NaN accept times rejected, per-lane lane_live writes, junk land_train numbers, widening capped at 30000 lines, the CHANGELOG line moved to --changelog, the _run test renamed as a source-order pin (T-7441 for the behaviour test)` → met for train lands; lane_live on the train path only (decision recorded) [tree a4607aebafb0] (2026-11-27T19:06:14Z)
- (audit adversary) `self: re-read the fix round's diff; sampo:fm-reviewer pass (intent, adversary, edge, operator, maintainer) before this round; its MEDIUM/LOW items fixed or decided: bool/NaN accept times rejected, per-lane lane_live writes, junk land_train numbers, widening capped at 30000 lines, the CHANGELOG line moved to --changelog, the _run test renamed as a source-order pin (T-7441 for the behaviour test)` → bool and non-finite accept times now no time; no shell, guard or redaction path touched [tree a4607aebafb0] (2026-11-27T19:06:14Z)
- (audit edge) `self: re-read the fix round's diff; sampo:fm-reviewer pass (intent, adversary, edge, operator, maintainer) before this round; its MEDIUM/LOW items fixed or decided: bool/NaN accept times rejected, per-lane lane_live writes, junk land_train numbers, widening capped at 30000 lines, the CHANGELOG line moved to --changelog, the _run test renamed as a source-order pin (T-7441 for the behaviour test)` → junk gate_s/lanes no longer raise; a failed lane_live write no longer drops later lanes; ledger window bounded at 30000 [tree a4607aebafb0] (2026-11-27T19:06:14Z)
- (audit operator) `self: re-read the fix round's diff; sampo:fm-reviewer pass (intent, adversary, edge, operator, maintainer) before this round; its MEDIUM/LOW items fixed or decided: bool/NaN accept times rejected, per-lane lane_live writes, junk land_train numbers, widening capped at 30000 lines, the CHANGELOG line moved to --changelog, the _run test renamed as a source-order pin (T-7441 for the behaviour test)` → status reads at most 30000 ledger lines per call (decision recorded) [tree a4607aebafb0] (2026-11-27T19:06:14Z)
- (audit maintainer) `self: re-read the fix round's diff; sampo:fm-reviewer pass (intent, adversary, edge, operator, maintainer) before this round; its MEDIUM/LOW items fixed or decided: bool/NaN accept times rejected, per-lane lane_live writes, junk land_train numbers, widening capped at 30000 lines, the CHANGELOG line moved to --changelog, the _run test renamed as a source-order pin (T-7441 for the behaviour test)` → test_run_source_orders pins source order, a behaviour test is T-7441; the blanket except in cli.py is T-7442 [tree a4607aebafb0] (2026-11-27T19:06:14Z)
- (audit self) `self: re-read the fix round's diff; sampo:fm-reviewer pass (intent, adversary, edge, operator, maintainer) before this round; its MEDIUM/LOW items fixed or decided: bool/NaN accept times rejected, per-lane lane_live writes, junk land_train numbers, widening capped at 30000 lines, the CHANGELOG line moved to --changelog, the _run test renamed as a source-order pin (T-7441 for the behaviour test)` → no findings [tree a4607aebafb0] (2026-11-27T19:06:14Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree af56bd46583e] (2026-11-27T19:14:03Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree af56bd46583e] (2026-11-27T19:14:03Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree af56bd46583e] (2026-11-27T19:14:04Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree d8d5b2790727] (2026-11-27T19:18:42Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree d8d5b2790727] (2026-11-27T19:18:42Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree d8d5b2790727] (2026-11-27T19:18:43Z)
- (audit operator) `fm audit run (findings deferred to T-7443)` → ok [tree d8d5b2790727] (2026-11-27T19:18:43Z)
- (audit maintainer) `fm audit run (findings deferred to T-7443)` → ok [tree d8d5b2790727] (2026-11-27T19:18:44Z)
## Log
- 2026-11-18T20:58:33Z created
- 2026-11-18T20:59:19Z criterion 1 verify: `placeholder` → `python3 plugin/tests/run.py test_land_live_pushed`
- 2026-11-18T21:00:25Z focused
- 2026-11-18T21:00:25Z predicted from its closes: 4 min, 1 attempt(s)
- 2026-11-18T21:22:05Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-19T03:25:40Z train tests verified in the lane: test_land_live_pushed, test_land_ship, test_train: 186 OK (35 s)
- 2026-11-19T12:54:08Z review nit (LOW) wf_c3d9fea7-18b-7/plugin/tests/test_land_ship.py:501: The added check `for lv, ps in zip(sorted(got["live"]), sorted(got["pushed"]))` asserts nothing when got["pushed"] is empty, so it would stay green if the integration path never produced a pushed value. Fix: Add `self.assertEqual(len(got["pushed"]), len(got["live"]))` before the loop, or assert that pushed is non-empty if a ship runs in this case.
- 2026-11-19T12:54:10Z check started on 0be6c5e2b (pid 1374680, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-5004.log)
- 2026-11-19T12:54:10Z shape queued: 3 lanes' repo-shape modules run at once in this project (T-4947); they start when one ends
- 2026-11-19T13:11:23Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-19T16:47:20Z check started on 0cff9d9b2 (pid 869954, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-5004.log)
- 2026-11-19T16:47:20Z shape queued: 3 lanes' repo-shape modules run at once in this project (T-4947); they start when one ends
- 2026-11-19T23:33:20Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-21T20:44:00Z check on 0be6c5e2b discarded: the lane tip moved; sampo lane accept T-5004 checks the new one
- 2026-11-21T21:22:29Z land: parked: conflicts with foreman/build: plugin/lib/sampo/train.py
- 2026-11-27T05:47:27Z focused
- 2026-11-27T06:13:56Z surface waived: the land line is printed only by the sampo status CLI (sampo status | grep 'Last land' run after the last edit, recorded as evidence step 1); plugin/lib/sampo/board.py and mods/sampo-ui reference neither land_line nor last_land, and no URL serves this line
- 2026-11-27T06:16:18Z affected tests waived: full sampo check is the merge gate (sampo run runs it once at lane land; a run worker never runs it, per the hook). Own tests run: test_land_live_pushed 13 OK, test_land_ship.Times 4 OK. Pre-existing 
- 2026-11-27T06:16:52Z done
- 2026-11-27T06:17:19Z committed c2e4738e0 (3 files)
- 2026-11-27T06:21:27Z lane pilot: the self-change gate holds it: guard: ps -eo pid,ppid,ni,etimes,args --forest | grep -A12 "[f]m evolve" | cut -c1-190 | head -24; echo; f…: base state-direct, branch allow
- 2026-11-27T19:06:24Z affected tests waived: the affected set is 48 files (~2194 s on 2 workers, over the 1500 s close limit); the train's full gate runs them on merge. Own run: test_land_live_pushed + test_land_ship OK (65). test_measure CpuPer
- 2026-11-27T19:06:53Z done
- 2026-11-27T19:07:17Z committed d739fac65 (3 files)
- 2026-11-27T19:07:47Z fm run: its session returned; the lane pilot reviews it
- 2026-11-27T19:20:56Z land: parked: conflicts with foreman/build: plugin/lib/sampo/train.py (not a pure insertion on both sides that compiles with no repeated name)
- 2026-11-27T22:47:43Z blocked: the land parked the lane: merge_conflict (resumed 2 times by the queue runner: no more resumes)
- 2026-12-01T18:02:57Z unblocked: conflicted with an older trunk: retry merges foreman/build first
- 2026-12-01T20:35:40Z lane removed: ~/.claude/foreman/.claude/worktrees/wf_c3d9fea7-18b-7 (branch worktree-wf_c3d9fea7-18b-7 kept: not merged)
- 2026-12-01T20:36:14Z lane: ~/.claude/foreman.lanes/T-5004 on foreman/T-5004
- 2026-12-01T20:36:54Z lane removed: ~/.claude/foreman.lanes/T-5004 (branch foreman/T-5004 kept: not merged)
- 2026-12-01T20:37:08Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5004.builder.md
- 2026-12-02T01:21:05Z planning pass: scope plugin/lib/sampo/train.py, plugin/lib/sampo/ledger.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/cli.py
- 2026-12-02T02:33:42Z lane: ~/.claude/foreman.lanes/T-5004 on foreman/T-5004
- 2026-12-02T02:33:48Z blocked: fm run: its lane start was refused: your HEAD f5330ee305f3f85c15f3b97d96ed49db17d724db and the brief's base f7ed2c48978da708756b8ec9bebe9fa1134c80ed have diverged: stop and report both commits (nothing was focused)
- 2026-12-03T06:10:51Z lane removed: ~/.claude/foreman.lanes/T-5004 (branch foreman/T-5004 kept: not merged)
- 2026-12-03T06:11:50Z unblocked
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5005 [FEATURE M, planned, 1 steps] sampo measure NAME [--max N|--min N] [--window DAYS]: accept-to-live and accept-to-pushed from the ledger (slice of T-4307)
- T-4239 [PERFORMANCE M, done, 4 steps] Fast path part 1: the land never waits for a ship; every land line carries its time — lesson: core.mirror_env renames SAMPO_X to FO…
- T-5023 [FEATURE M, planned, 2 steps] Express lane: a perf or safety lane trains alone ahead of the other queued lanes (slice of T-4310)
- decision 2026-11-02: [costly] Release 1.2.51: its push step conflicted because fm ship cherry-picks left foreman/build and main with diverged histories (merge base 2026-…
- similar past tasks were M: consider --tier M
## Close fields
CHANGELOG: `sampo status` now reports a land's accept-to-live as the train's merge on the build branch and accept-to-pushed as the first good ship's end, with a `lane_live` ledger event per lane (T-5004).
TITLE: Land: live means merged, pushed means shipped; lane_live events (T-5004)
LESSON: When one metric word covers two moments (merged locally vs pushed), split it into two named values the first time they can differ, or the number silently reports the later one.
NUMBERS: none: a metric-definition change, with no measured before or after.
DOCS: MASTER.md (the `lane land` ship line)
## Measurements
none: a metric-definition change, with no measured before or after.
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Lessons
- When one metric word covers two moments (merged locally vs pushed), split it into two named values the first time they can differ, or the number silently reports the later one.
- When one metric word covers two moments (merged locally vs pushed), split it into two named values the first time they can differ, or the number silently reports the later one.
## Plan gaps
- failed first: step 1 in train.py add lane_live events in _train_times and a pushed list in last_land/land_line; test in …
## Files touched
- .claude-plugin/marketplace.json
- .gitattributes
- .gitignore
- CHANGELOG.md
- INSTALL.md
- MASTER.md
- README.md
- demo/record_live.py
- design/sampo/tokens.json
- docs/board.md
- docs/map/files-1.md
- docs/map/files-lib-1.md
- docs/map/files-lib-2.md
- docs/map/files-lib-3.md
- docs/map/files-lib-4.md
- docs/map/files-lib-5.md
- docs/map/files-lib-6.md
- docs/map/files-lib-7.md
- docs/map/files-lib-8.md
- docs/map/guide-1.md
- docs/map/ops-1.md
- docs/map/ops-2.md
- docs/map/ops-3.md
- docs/map/ops-4.md
- docs/map/ops-5.md
- install.sh
- mods/sampo-ui/.claude-plugin/plugin.json
- mods/sampo-ui/README.md
- mods/sampo-ui/hooks/board-palette.ts
- mods/sampo-ui/hooks/canvas.ts
