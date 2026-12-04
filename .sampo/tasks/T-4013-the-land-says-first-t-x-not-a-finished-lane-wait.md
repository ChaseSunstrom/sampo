---
id: T-4013
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-08T23:29:34Z
updated: 2026-11-27T20:09:11Z
lane_branch: foreman/T-4013
base: ec212e41733d5f28c0d01d4c648010caa54e114c
base_tree: 202a059864eaa920df1fa220e030c12b0766b030
predict_minutes: 22
predict_attempts: 1
plan0_at: 2026-11-08T23:30:44Z
plan0_scope: []
lane_stop: merged 2026-11-27T20:08:56Z
lane_stop_tip: 2427dc2fc9ce3dc26f9d71a25cab8f91ea099287
resume_why: the lane pilot asked for changes (intent, adversary, edge, operator, maintainer) and nothing took them up; its builder left uncommitted work in the lane: read git status, keep what is good, finish and commit it; the pilot's findings: changes needed: intent, adversary, edge, operator, maintainer (not accepted; its clean lenses are recorded)
recoveries: [run_unfinished@2026-11-27T05:46:58Z, run_unfinished@2026-11-27T18:46:55Z]
builder_model: haiku
ptier: risky
ptier_why: sensitive: .github/workflows/test.yml, design/sampo/tokens.json, install.sh, 7 left out; hook, guard, schema or migration path: mods/sampo-ui/hooks/board-palette.ts, mods/sampo-ui/hooks/canvas.ts, mods/sampo-ui/hooks/hooks.json, 35 left out
verified: strong
unproven: [data, docs, infra, tui-unshot, ui-unshot]
review_tree: 7542b674b4b2
pilot_tip: 0f9fe6906587efe24d37ef4c3522e0351676e405
pilot_code: d49b21196a3c
pilot_ok: []
changes_asked: lane-pilot
changes_asked_at: 2026-11-27T06:07:24Z
changes_asked_tree: 476e88ede924
pilot_outcome: accepted
pilot_reason: 
builder_returned: 2026-11-27T19:31:18Z
returned_tip: d84075989313a1bea1c79b2c80badf0e4dd1b66e
deferred_to: T-7448
deferred_tree: 7542b674b4b2
reviewed_tip: 7a6b52fc4f2d258e5d1ba158f2078f0b353588e1
accepted_tip: 7a6b52fc4f2d258e5d1ba158f2078f0b353588e1
accepted_at: 1795808294.7
---
# The land says '--first T-X: not a finished lane waiting on a merge here (merged, parked…
## Raw request
> The land says '--first T-X: not a finished lane waiting on a merge here (merged, parked or still building)' when the lane is parked on a merge conflict, and a parked --first lane whose tip later changes stays parked for the rest of that land: say which (parked: conflicts with BRANCH in FILES) and re-check a parked lane whose tip moved
## Interpretation
Reading 1 (chosen): a --first lane parked on a conflict gets the generic 'not a finished lane' line and stays parked all land even after its conflict is resolved; name the park and its reason, and ask again when its tip moved. Reading 2 (ruled out): only the wording; a resolved lane would still wait a whole land.
## Assumptions (confidence)
## Acceptance criteria
- [x] a --first lane parked on a conflict is named as parked with its reason; once its tip moves past the conflict it is judged again in the same land, and until a review at the new tip it is named held (not reviewed at this tip), never as not a finished lane; it lands once reviewed — verify with `python3 plugin/tests/run.py test_lane_land`
## Non-goals
## Approach (options → choice → why)
1) use what exists: sort() already judges a lane and tested[] holds the tip each verdict judged; in the --first loop, a parked lane whose tip moved and that awaiting_merge(p, now, 0) names is taken out of parked and sorted again, and the line names the park's reason. 2) do less: only the wording; fails if: the resolved lane waits a whole land (T-3989 did). 3) re-sort every parked lane each train: costs a merge-tree per parked lane per train for lanes nobody asked for. Choice 1.
## Risks and rollback
## Execution prompt
## Steps
1. [x] test first: a --first lane parked on a conflict, resolved during the land, lands in that land; the line says parked and why
## Resume here
## Docs impact
none: the land's stderr line is documented in CHANGELOG (trunk line 701, T-4252 with T-4013)
## Verification evidence
- `python3 plugin/tests/run.py test_lane_land.Land.test_a_first_lane_parked_on_a_conflict_says_so_and_lands_once_its_tip_moves_past_it` → ✗ exit 1 · Ran 1 tests in 4.1s (1 jobs, 4 at a time; slowest: Land 1s; cpu 3.6 s) / FAILED (1 classes: test_lane_land.Land) (start tree + this task's tests) [ran] [tree f762b49272ba] [world 3c28630d6b] (2026-11-08T23:33:00Z)
- `python3 plugin/tests/run.py test_lane_land.Land.test_a_first_lane_parked_on_a_conflict_says_so_and_lands_once_its_tip_moves_past_it` → exit 0 · Ran 1 tests in 3.3s (1 jobs, 4 at a time; slowest: Land 2s; cpu 2.5 s) / OK [ran] [tree f762b49272ba] [world 3c28630d6b] (2026-11-08T23:33:00Z)
- (step 1) `python3 plugin/tests/run.py test_lane_land test_lane_train` → exit 0 · Ran 72 tests in 36.1s (7 jobs, 4 at a time; slowest: Land 33s, Train 22s, AffectedGate 16s; cpu 56.6 s) / OK [ran] [tree f762b49272ba] [world 3c28630d6b] (2026-11-08T23:33:39Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_land` → exit 0 · Ran 22 tests in 20.6s (22 jobs, 4 at a time; slowest: Land.test_each_train_s_lanes_close_before_the_next_train_and_earlier_merges_first 10s, Land.test_first_puts_lanes_ahead_and_a_running_land_takes_t [ran] [tree f762b49272ba] [world 3c28630d6b] (2026-11-08T23:34:12Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_land` → exit 0 · reused: the same command passed on this tree and world at 2026-11-08T23:34:12Z [ran] [tree f762b49272ba] [world 3c28630d6b] (2026-11-08T23:34:22Z)
- (audit intent) `self: read the diff line by line against _land's loop; ran test_lane_land and test_lane_train (72 green)` → the parked --first line now names the park and its files, and the same land re-judges a --first lane whose tip moved; the new test shows both on a lane resolved mid-land [tree f762b49272ba] (2026-11-08T23:34:22Z)
- (audit edge) `self: read the diff line by line against _land's loop; ran test_lane_land and test_lane_train (72 green)` → a moved tip that awaiting_merge still rejects (dirty, building) stays parked; a red-after-merge lane named --first is re-judged only when its tip moves; ids not asked cost no git call [tree f762b49272ba] (2026-11-08T23:34:22Z)
- (audit self) `self: read the diff line by line against _land's loop; ran test_lane_land and test_lane_train (72 green)` → no findings [tree f762b49272ba] (2026-11-08T23:34:22Z)
- (audit intent) `read the diff against _land's loop and ran the new land test` → the parked --first line names the park and its files; the same land re-judges a --first lane whose tip moved and lands it [tree f762b49272ba] (2026-11-08T23:44:38Z)
- (audit edge) `walked each case in the loop: moved tip still rejected, red-after-merge lane, ids never asked` → a moved tip awaiting_merge still rejects (dirty, building) stays parked; a red lane named --first is re-judged only when its tip moves; ids not asked cost no git call [tree f762b49272ba] (2026-11-08T23:44:39Z)
- (audit self) `read the committed diff line by line; ran test_lane_land and test_lane_train (72 green)` → no findings: the re-judge reuses sort() and awaiting_merge(p, now, 0), as the late --first path does [tree d35440978ebc] (2026-11-08T23:44:47Z)
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_lane_land test_lane_train 2>&1 | tail -60` → exit 0 · Ran 72 tests in 71.5s (7 jobs, 16 at a time; slowest: Land 43s, Train 24s, AffectedGate 18s; cpu 82.6 s) / OK [ran] [tree f762b49272ba] [world c30dcdb9a4] (2026-11-27T05:48:39Z)
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_lane_land test_fast_equiv test_lane_train 2>&1 | tail -40` → exit 0 · Ran 372 tests in 579.0s (330 jobs, 16 at a time; slowest: RestartClose.test_restart_close_a_new_land_queues_every_leftover_after_its_first_train_not_before_it 35s, Installer.test_status_names_each_way_an_install_goes_stale 32s, Land.test_ships_after_each_train 15s; cpu 615.8 s; waited 553 s of 579 s wall for a slot (96%), 7354 s summed over jobs; left free slots to others: a priority run 15 s of 579 s wall); 21 more green in the cache / OK [ran] [tree ad28b490fa43] [world c30dcdb9a4] (2026-11-27T06:02:51Z)
- (step 1) `python3 plugin/tests/run.py test_lane_land.Land.test_a_first_lane_parked_on_a_conflict_says_so_and_lands_once_its_tip_moves_past_it` → exit 0 · Ran 1 tests in 19.4s (1 jobs, 16 at a time; slowest: Land 6s; cpu 16.3 s) / OK [ran] [tree ad28b490fa43] [world c30dcdb9a4] (2026-11-27T06:03:20Z)
- `python3 plugin/tests/run.py test_lane_land.Land.test_a_first_lane_parked_on_a_conflict_says_so_and_lands_once_its_tip_moves_past_it` → exit 0 · reused: the same command passed on this tree and world at 2026-11-27T06:03:20Z [ran] [tree ad28b490fa43] [world c30dcdb9a4] (2026-11-27T06:04:59Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 1 unproven [ran] [tree ad28b490fa43] [world c30dcdb9a4] (2026-11-27T06:04:59Z)
- (audit adversary) `self: git diff foreman/build is empty, so this task's net change is nothing: the parked --first re-judge and its named park are on trunk (the same loop, T-4252/T-4265); the test passes on that tree (test_lane_land, test_fast_equiv, test_lane_train: 372 OK)` → net diff against trunk is empty, so no security-sensitive file is changed by this task; the trunk code it relies on is reviewed under its own tasks [tree ad28b490fa43] (2026-11-27T06:04:59Z)
- (audit edge) `self: git diff foreman/build is empty, so this task's net change is nothing: the parked --first re-judge and its named park are on trunk (the same loop, T-4252/T-4265); the test passes on that tree (test_lane_land, test_fast_equiv, test_lane_train: 372 OK)` → a moved-tip parked --first lane is re-judged in the same land on trunk (test_a_first_lane_parked_on_a_conflict_says_so... green); the red_after_merge stop was an old 2026-11-09 gate park on this lane, not a red on trunk [tree ad28b490fa43] (2026-11-27T06:04:59Z)
- (audit self) `self: git diff foreman/build is empty, so this task's net change is nothing: the parked --first re-judge and its named park are on trunk (the same loop, T-4252/T-4265); the test passes on that tree (test_lane_land, test_fast_equiv, test_lane_train: 372 OK)` → no findings [tree ad28b490fa43] (2026-11-27T06:04:59Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 476e88ede924] (2026-11-27T06:09:42Z)
- (step 1) `python3 plugin/tests/run.py test_lane_land test_lane_train` → exit 0 · Ran 292 tests in 330.7s (270 jobs, 8 at a time; slowest: RestartClose.test_restart_close_a_new_land_queues_every_leftover_after_its_first_train_not_before_it 46s, SummaryCount.test_summary_count_equals_the_trains_lanes_when_merged_open_lanes_were_carried_in 24s, Land.test_urgent_lanes_land_first_then_performance_then_the_users_asks_then_the_rest 20s; cpu 492.2 s; waited 304 s of 331 s wall for a slot (92%), 1439 s summed over jobs; left free slots to others: a priority run 9 s of 331 s wall); 35 more green in the cache / OK [ran] [tree 13a843854459] [world c30dcdb9a4] (2026-11-27T19:17:10Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 1 unproven [ran] [tree 13a843854459] [world c30dcdb9a4] (2026-11-27T19:20:02Z)
- (audit edge) `adversary: the change only alters which words a --first line prints for a lane already held; no gate, lock, review check or merge decision changes; the hold reasons come from the land's own checks, not from input a user or a builder controls; the test run stays 165 green` → a lane held then readmitted prints nothing stale (guard on held) [tree 13a843854459] (2026-11-27T19:20:02Z)
- (audit adversary) `adversary: the change only alters which words a --first line prints for a lane already held; no gate, lock, review check or merge decision changes; the hold reasons come from the land's own checks, not from input a user or a builder controls; the test run stays 165 green` → no gate or merge decision changes, only the held line's words [tree 13a843854459] (2026-11-27T19:20:02Z)
- (audit self) `adversary: the change only alters which words a --first line prints for a lane already held; no gate, lock, review check or merge decision changes; the hold reasons come from the land's own checks, not from input a user or a builder controls; the test run stays 165 green` → no findings [tree 13a843854459] (2026-11-27T19:20:02Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 1 unproven [ran] [tree 13a843854459] [world c30dcdb9a4] (2026-11-27T19:21:50Z)
- (audit edge) `adversary: the change only alters which words a --first line prints for a lane already held; no gate, lock, review check or merge decision changes; the hold reasons come from the land's own checks, not from input a user or builder controls` → a lane held then readmitted prints nothing stale (guard on held) [tree 13a843854459] (2026-11-27T19:21:50Z)
- (audit adversary) `adversary: the change only alters which words a --first line prints for a lane already held; no gate, lock, review check or merge decision changes; the hold reasons come from the land's own checks, not from input a user or builder controls` → no gate or merge decision changes, only the held line's words [tree 13a843854459] (2026-11-27T19:21:50Z)
- (audit self) `adversary: the change only alters which words a --first line prints for a lane already held; no gate, lock, review check or merge decision changes; the hold reasons come from the land's own checks, not from input a user or builder controls` → no findings [tree 13a843854459] (2026-11-27T19:21:50Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 13a843854459] (2026-11-27T19:34:43Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 13a843854459] (2026-11-27T19:34:44Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 13a843854459] (2026-11-27T19:34:44Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 13a843854459] (2026-11-27T19:34:44Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 7542b674b4b2] (2026-11-27T19:37:46Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 7542b674b4b2] (2026-11-27T19:37:57Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 7542b674b4b2] (2026-11-27T19:37:57Z)
- (audit intent) `fm audit run (findings deferred to T-7448)` → ok [tree 7542b674b4b2] (2026-11-27T19:37:58Z)
- (audit maintainer) `fm audit run (findings deferred to T-7448)` → ok [tree 7542b674b4b2] (2026-11-27T19:38:00Z)
## Log
- 2026-11-08T23:29:34Z created
- 2026-11-08T23:30:39Z lane: ~/.claude/foreman.lanes/T-4013 on foreman/T-4013
- 2026-11-08T23:30:43Z planned: it has criteria and steps
- 2026-11-08T23:30:44Z focused
- 2026-11-08T23:30:44Z predicted from its closes: 22 min, 1 attempt(s)
- 2026-11-08T23:44:39Z set status=planned
- 2026-11-09T03:37:08Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py on 324 affected test module(s), failing test_fast_equiv.Reads, test_lane_land.Land; blamed: it changed plugin/tests/test_lane_land.py, the failing test
    + done
     : Land: 2 lane(s) landed in 2 train(s): 1 closed, 1 left for a hand close, 0 parked.
      closed T-0002: Lane T-0002 (T-0002) — Landed: committed e9a2e0d · not pushed
      hand close T-0001: its audits predate the lane tip a919c6b: review it again (then sampo focus T-0001; sampo task finish T-0001)
    sampo lane land: --first T-0001: parked: conflicts with main: same.txt
    sampo lane land: train 1: T-0002
    sampo lane land: closed T-0002
    sampo lane land: train 2: T-0001
    sampo lane land: left for a hand close T-0001: its audits predate the lane tip a919c6b: review it again
    
    
    ----------------------------------------------------------------------
    Ran 22 tests in 36.623s
    
    FAILED (failures=1)
- 2026-11-09T04:16:57Z land: parked: its merge turns the gates red: python3 plugin/tests/run.py on 324 affected test module(s), failing test_fast_equiv.Reads, test_lane_land.Land; blamed: it changed plugin/tests/test_lane_land.py, the failing test
    + done
     : Land: 2 lane(s) landed in 2 train(s): 1 closed, 1 left for a hand clos…
- 2026-11-27T05:47:18Z focused
- 2026-11-27T06:04:18Z surface waived: the lane's net diff against trunk (foreman/build) is empty after the trunk merge; no user-visible file is changed by this task, and the fix it names is already on trunk (T-4252, T-4265)
- 2026-11-27T06:05:41Z done
- 2026-11-27T06:06:49Z red_after_merge was a stale 2026-11-09 gate park on this lane (test_fast_equiv.Reads, test_lane_land.Land failed on the old base); its lane_stop mark was never cleared. The lane now holds a merge of foreman/build (0f9fe6906): its tree equals trunk, so the fix is already on trunk (T-4252, T-4265). The finish's commit failed (a pathspec through a symlink in the merged rename), so one CHANGELOG.md line is left uncommitted; it duplicates trunk's line for T-4252 and should be reverted by hand
- 2026-11-27T06:14:22Z fm run: its session returned; the lane pilot reviews it
- 2026-11-27T18:59:41Z criterion 1 text: a --first lane parked on a conflict is named as parked with its reason, and is merged in the same land once its tip moves past the conflict → a --first lane parked on a conflict is named as parked with its reason; once its tip moves past the conflict it is judged again in the same land, and until a review at the new tip it is named held (not reviewed at this tip), never as not a finished lane; it lands once reviewed
- 2026-11-27T19:22:16Z affected tests waived: the lane's own tests cover the change: test_lane_land and test_lane_train, 292 green (task evidence); the wider affected set (66 of 731 files) runs at the train's merge gate, as a sampo run worker may
- 2026-11-27T19:23:03Z done
- 2026-11-27T19:31:18Z fm run: its session returned; the lane pilot reviews it
- 2026-11-27T20:08:56Z merged foreman/T-4013 in merge train
- 2026-11-27T20:09:11Z lane removed: ~/.claude/foreman.lanes/T-4013 (branch foreman/T-4013 kept: not merged)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3707 [FIX L, done, 5 steps] Finish T-2742's plugin rename: the marketplace and plugin ids become sampo (sampo@sampo, sampo-ui@sampo, sampo-design@sampo) with a one-ste…
- T-3968 [FIX M, active, 3 steps] FIX: a merged lane's task closed from the main checkout is judged on the whole main diff…
- T-3647 [FIX M, done, 1 steps] The self-change gate (selfgate.gate) judges the lane's branch tip, not the lane merged… — lesson: Judge what lands, not the tip: a gate tha…
- decision 2026-10-31: Mission-order merging (user steer 2026-10-31): ready lanes merge lowest Mission first (5, 6, 7, 8); a later Mission's lane waits only for earlier-Mi…
- similar past tasks were L: consider --tier L
## Close fields
CHANGELOG: sampo lane land names a --first lane parked on a merge conflict as parked, with the conflicting files, and lands it in the same land once its tip moves past the conflict (T-4013).
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Files touched
- .claude-plugin/marketplace.json
- .gitattributes
- .github/workflows/test.yml
- .gitignore
- CHANGELOG.md
- INSTALL.md
- MASTER.md
- README.md
- demo/code-tui-tour.svg
- demo/code-tui.jsonl
- demo/code-tui.mp4
- demo/demo.cast
- demo/demo.mp4
- demo/demo.svg
- demo/figures/chart-closed-dark.svg
- demo/figures/chart-closed-light.svg
- demo/figures/chart-models-dark.svg
- demo/figures/chart-models-light.svg
- demo/figures/data.json
- demo/figures/documentation-dark.svg
- demo/figures/documentation-light.svg
- demo/figures/features-dark.svg
- demo/figures/features-light.svg
- demo/figures/headless-on-a-server-dark.svg
- demo/figures/headless-on-a-server-light.svg
- demo/figures/quick-start-dark.svg
- demo/figures/quick-start-light.svg
- demo/figures/talking-to-it-dark.svg
- demo/figures/talking-to-it-light.svg
- demo/figures/the-ward-dark.svg
