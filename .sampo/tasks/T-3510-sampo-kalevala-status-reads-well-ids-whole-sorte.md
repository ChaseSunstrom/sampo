---
id: T-3510
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-06T19:06:04Z
updated: 2026-11-22T12:09:15Z
base: a929a82e53dd7d70c8b7aa807c8df48117f3f8e0
base_tree: 595525860cea1fe974e97d130b9dc6a72712151a
predict_minutes: 4
predict_attempts: 1
plan0_at: 2026-11-06T19:09:19Z
plan0_scope: []
lane_stop: merged 2026-11-18T17:20:06Z
lane_verified: 1a72efc542908a8521fa23dbdb1ed2b1f87dbbfb
verified: strong
---
# sampo kalevala status reads well: ids whole, sorted by number, sealed shown once as a count
## Raw request
> sampo kalevala status reads well: ids whole, sorted by number, sealed shown once as a count
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] sampo kalevala status prints whole ids sorted numerically (1, 2, 10) and one sealed count instead of a '(sealed: True)' per row — verify with `python3 plugin/tests/run.py test_kalevala`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] status layout, test-first
## Resume here
## Docs impact
none: only kalevala.py and its test changed.
## Verification evidence
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_kalevala` → exit 0 · Ran 75 tests in 10.8s (9 jobs, 16 at a time; slowest: KalevalaStep 10s, KalevalaWatch 4s, Kalevala 2s) / OK [ran] [tree 5226c8fb81ff] [world 2f1906870a] (2026-11-06T19:10:13Z)
- (audit self) `read the rework diff (tower_lines with the last-step map, cmd_kalevala's call) and its test` → ids whole and in number order, one sealed count, T-3841's last-step suffix kept and never cut; test_kalevala 89 OK; the one shape red (Outward defer) passed alone in 13 s [tree 21b52b2073ae] (2026-11-18T06:29:23Z)
- `python3 plugin/tests/run.py test_kalevala -k test_status_text_sorts_by_number` → ✗ exit 1 · Ran 1 tests in 4.9s (1 jobs, 4 at a time; slowest: KalevalaStart 0s; cpu 3.3 s) / FAILED (1 classes: test_kalevala.KalevalaStart) (start tree + this task's tests) [ran] [tree 42a7d98b26f3] [world c30dcdb9a4] (2026-11-19T18:10:46Z)
- `python3 plugin/tests/run.py test_kalevala -k test_status_text_sorts_by_number` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 4 at a time; slowest: KalevalaStart 0s; cpu 1.0 s) / OK [ran] [tree 42a7d98b26f3] [world c30dcdb9a4] (2026-11-19T18:10:46Z)
- `python3 plugin/tests/run.py test_kalevala -k test_status_text_sorts_by_number` → ✗ exit 1 · Ran 1 tests in 11.7s (1 jobs, 4 at a time; slowest: KalevalaStart 1s; cpu 4.8 s) / FAILED (1 classes: test_kalevala.KalevalaStart) (start tree + this task's tests) [ran] [tree 42a7d98b26f3] [world c30dcdb9a4] (2026-11-19T18:12:51Z)
- `python3 plugin/tests/run.py test_kalevala -k test_status_text_sorts_by_number` → exit 0 · Ran 1 tests in 2.5s (1 jobs, 4 at a time; slowest: KalevalaStart 0s; cpu 1.3 s) / OK [ran] [tree 42a7d98b26f3] [world c30dcdb9a4] (2026-11-19T18:12:51Z)
- (ac 1) `python3 plugin/tests/run.py test_kalevala` → ✗ exit 1 · Ran 151 tests in 56.4s (17 jobs, 16 at a time; slowest: KalevalaStep 27s, KalevalaWatch 10s, KalevalaFleet 9s; cpu 38.9 s; waited 26 s of 56 s wall for a slot (46%), 152 s summed over jobs); 9 more green in the cache / FAILED (1 classes: test_kalevala_landed.Landed) [ran] [tree 4a867e710fac] [world c30dcdb9a4] (2026-11-22T01:43:49Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree 4a867e710fac] [world c30dcdb9a4] (2026-11-22T01:43:49Z)
- (ac 1) `python3 plugin/tests/run.py test_kalevala` → ✗ exit 1 · Ran 160 tests in 39.1s (19 jobs, 16 at a time; slowest: KalevalaStep 22s, KalevalaFleet 7s, KalevalaWatch 7s; cpu 37.3 s; waited 17 s of 39 s wall for a slot (44%), 200 s summed over jobs) / FAILED (1 classes: test_kalevala_landed.Landed) [ran] [tree fde86782024e] [world c30dcdb9a4] (2026-11-22T02:37:45Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree fde86782024e] [world c30dcdb9a4] (2026-11-22T02:37:45Z)
- (ac 1) `python3 plugin/tests/run.py test_kalevala` → ✗ exit 1 · Ran 160 tests in 28.7s (19 jobs, 16 at a time; slowest: KalevalaStep 19s, KalevalaFleet 6s, KalevalaWatch 5s; cpu 30.6 s) / FAILED (1 classes: test_kalevala_landed.Landed) [ran] [tree 7f18b1f144a7] [world c30dcdb9a4] (2026-11-22T03:53:53Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree 7f18b1f144a7] [world c30dcdb9a4] (2026-11-22T03:53:53Z)
- (ac 1) `python3 plugin/tests/run.py test_kalevala` → ✗ exit 1 · Ran 22 tests in 21.8s (3 jobs, 16 at a time; slowest: Landed 5s, KalevalaDepthRerun 3s, KalevalaNoRootGen0 1s; cpu 15.4 s); 138 more green in the cache / FAILED (1 classes: test_kalevala_landed.Landed) [ran] [tree e0d9dc26db2b] [world c30dcdb9a4] (2026-11-22T04:32:25Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree e0d9dc26db2b] [world c30dcdb9a4] (2026-11-22T04:32:25Z)
- (ac 1) `python3 plugin/tests/run.py test_kalevala` → ✗ exit 1 · Ran 21 tests in 16.6s (3 jobs, 16 at a time; slowest: Landed 4s, KalevalaGen 2s, CloseWithoutKalevala 1s; cpu 14.1 s); 139 more green in the cache / FAILED (1 classes: test_kalevala_landed.Landed) [ran] [tree e0d9dc26db2b] [world c30dcdb9a4] (2026-11-22T04:32:37Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree e0d9dc26db2b] [world c30dcdb9a4] (2026-11-22T04:32:37Z)
- (ac 1) `python3 plugin/tests/run.py test_kalevala` → ✗ exit 1 · Ran 29 tests in 17.8s (3 jobs, 16 at a time; slowest: Landed 5s, KalevalaCapabilities 2s, Select 0s; cpu 12.6 s); 131 more green in the cache / FAILED (1 classes: test_kalevala_landed.Landed) [ran] [tree e0d9dc26db2b] [world c30dcdb9a4] (2026-11-22T04:37:14Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree e0d9dc26db2b] [world c30dcdb9a4] (2026-11-22T04:37:14Z)
- (ac 1) `python3 plugin/tests/run.py test_kalevala` → ✗ exit 1 · Ran 21 tests in 27.0s (3 jobs, 16 at a time; slowest: Landed 3s, KalevalaGen 2s, CloseWithoutKalevala 1s; cpu 15.8 s; waited 7 s of 27 s wall for a slot (25%), 14 s summed over jobs); 139 more green in the cache / FAILED (1 classes: test_kalevala_landed.Landed) [ran] [tree 03d2b5868c24] [world c30dcdb9a4] (2026-11-22T06:34:47Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree 03d2b5868c24] [world c30dcdb9a4] (2026-11-22T06:34:47Z)
- (ac 1) `python3 plugin/tests/run.py test_kalevala` → ✗ exit 1 · Ran 12 tests in 14.0s (1 jobs, 16 at a time; slowest: Landed 3s; cpu 9.4 s); 148 more green in the cache / FAILED (1 classes: test_kalevala_landed.Landed) [ran] [tree 773485d595b8] [world c30dcdb9a4] (2026-11-22T07:19:44Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree 773485d595b8] [world c30dcdb9a4] (2026-11-22T07:19:44Z)
- (ac 1) `python3 plugin/tests/run.py test_kalevala` → ✗ exit 1 · Ran 47 tests in 42.1s (5 jobs, 16 at a time; slowest: Landed 5s, KalevalaGen 3s, Kalevala 3s; cpu 17.4 s; waited 11 s of 42 s wall for a slot (25%), 26 s summed over jobs); 113 more green in the cache / FAILED (1 classes: test_kalevala_landed.Landed) [ran] [tree 3f9b46204a98] [world c30dcdb9a4] (2026-11-22T07:40:49Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree 3f9b46204a98] [world c30dcdb9a4] (2026-11-22T07:40:49Z)
- (ac 1) `python3 plugin/tests/run.py test_kalevala` → exit 0 · Ran 164 tests in 42.1s (19 jobs, 16 at a time; slowest: KalevalaStep 25s, KalevalaFleet 8s, KalevalaWatch 7s; cpu 39.3 s; waited 9 s of 42 s wall for a slot (22%), 70 s summed over jobs) / OK [ran] [tree ec2cae67d869] [world c30dcdb9a4] (2026-11-22T08:30:04Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree ec2cae67d869] [world c30dcdb9a4] (2026-11-22T08:30:04Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 594878dc3)` → as recorded before the merge, after lane tip 594878dc3 [tree ec2cae67d869] (2026-11-22T08:30:04Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree 3d07ae8f0cd5] [world c30dcdb9a4] (2026-11-22T09:56:57Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 594878dc3)` → as recorded before the merge, after lane tip 594878dc3 [tree 3d07ae8f0cd5] (2026-11-22T09:56:57Z)
## Log
- 2026-11-06T19:06:04Z created
- 2026-11-06T19:06:20Z lane: ~/.claude/foreman.lanes/T-3510 on foreman/T-3510
- 2026-11-06T19:09:18Z focused
- 2026-11-06T19:09:19Z predicted from its closes: 4 min, 1 attempt(s)
- 2026-11-08T19:54:44Z land: parked: conflicts with foreman/build: plugin/lib/sampo/kalevala.py
- 2026-11-18T03:23:43Z lane triage 2026-11-17: REWORK on today's trunk: Adds tower_lines(): number order, whole ids, sealed counted once, in plugin/lib/sampo/kalevala.py. Not on trunk (trunk still prints 'name: aspect (sealed: x)' at kalevala.py:910). / One real conflict: trunk's T-3841 added a 'last step: stage status why' suffix on each row. Redo: fold that suffix into tower_lines; test_kalevala auto-merges. Keep task open.
- 2026-11-18T06:29:05Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-18T06:37:05Z from T-3265's rework: the status line 'halted: ... (fm kalevala resume)' should name resume --tower N or --all now that a bare resume asks for one; fold in when both are on trunk
- 2026-11-18T17:20:06Z merged foreman/T-3510 in merge train
- 2026-11-18T17:46:23Z verified: the full suite is green on 63e4ad8b3, which contains 1a72efc54
- 2026-11-18T18:18:30Z land: close refused: T-3510 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-3510 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-3510 --run "<test cmd>", both times), or say why there is none (sampo task set T-3510 --section "Regression test" --text "none: <why>"); its lane … @ 8f7cd114e925 594878dc3 ad5ea1920248
- 2026-11-18T18:27:43Z land --merged: left active: T-3510 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-3510 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-3510 --run "<test cmd>", both times), or say w…
- 2026-11-19T06:39:59Z land --merged: left active: the trunk's gates are red, so no close rides on them: the full sampo check is already running on this tree (pid 489976, started 2026-11-19T06:31:58Z); its output is in /tmp/claude-1000/-home-~--claude-foreman/e43fecc5-2e6f-4d14-965a-f698ee9bb28c/scratchpad/check5339.out: wait for it rather than…
- 2026-11-19T12:31:12Z land: close refused: T-3510 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-3510 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-3510 --run "<test cmd>", both times), or say why there is none (sampo task set T-3510 --section "Regression test" --text "none: <why>"); its lane … @ 8f7cd114e925 594878dc3 23d9d1270dda
- 2026-11-19T14:37:38Z land --merged: left active: T-3510 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-3510 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-3510 --run "<test cmd>", both times), or say w…
- 2026-11-19T16:38:35Z land: close refused: T-3510 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-3510 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-3510 --run "<test cmd>", both times), or say why there is none (sampo task set T-3510 --section "Regression test" --text "none: <why>"); its lane … @ 8f7cd114e925 594878dc3 74b9c0b6ba61
- 2026-11-19T17:41:03Z land --merged: left active: T-3510 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-3510 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-3510 --run "<test cmd>", both times), or say w…
- 2026-11-20T19:57:16Z land --merged: left active: the trunk's gates are red, so no close rides on them: ✓ fm doctor → exit 0 · WARN core integrity protected core differs from the last commit: plugin/lib/sampo/louhi.py, plugin/lib/sampo/models.py — commit it through a task, or git checkout it back / fm doctor: OK (67 pass, 19 warn, 0 fail) (32.7 s)…
- 2026-11-20T20:19:01Z land: close refused: T-3510 not finished, nothing ran: 1 thing missing; T-3510: the newest full sampo check on this tree failed (python3 plugin/tests/run.py: test_run.EnvClassified.test_every_env_name_sampo_reads_is_an_operator_switch_or_a_named_harness_name): fix it and run sampo check again before closing; its lane is kept @ 3745190622f0 594878dc3 4b96c957ba4d
- 2026-11-22T00:36:59Z land --merged: left active: the trunk's gates are red, so no close rides on them: gate lock held by sampo check (pid 19982); waiting; sampo check: the load is sustained (39.2 over 5 minutes, 16 CPUs); going ahead, with a longer timeout
- 2026-11-22T01:43:50Z land: close refused: T-3510 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_kalevala → ✗ exit 1 · Ran 151 tests in 56.4s (17 jobs, 16 at a time; slowest: KalevalaStep 27s, KalevalaWatch 10s, KalevalaFleet 9s; cpu 38.9 s; waited 26 s of 56 s wall for a slot (46%), 152 s summed over jobs); 9 more green in the cache / FAILED (1 classes: test_kalevala_landed.Landed); test_kalevala_landed.Landed;… @ 1bbcc0e5072a 594878dc3 7d1e738107c6
- 2026-11-22T02:16:55Z land: close refused: T-3510 not finished, nothing ran: 1 thing missing; T-3510: the newest full sampo check on this tree failed (python3 plugin/tests/bench_hooks.py --runs 20): fix it and run sampo check again before closing; its lane is kept @ 1bbcc0e5072a 594878dc3 c17377dad809
- 2026-11-22T02:37:45Z land: close refused: T-3510 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_kalevala → ✗ exit 1 · Ran 160 tests in 39.1s (19 jobs, 16 at a time; slowest: KalevalaStep 22s, KalevalaFleet 7s, KalevalaWatch 7s; cpu 37.3 s; waited 17 s of 39 s wall for a slot (44%), 200 s summed over jobs) / FAILED (1 classes: test_kalevala_landed.Landed); test_kalevala_landed.Landed; its lane is kept @ 478883df53a6 594878dc3 022bffa543a5
- 2026-11-22T03:53:53Z land: close refused: T-3510 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_kalevala → ✗ exit 1 · Ran 160 tests in 28.7s (19 jobs, 16 at a time; slowest: KalevalaStep 19s, KalevalaFleet 6s, KalevalaWatch 5s; cpu 30.6 s) / FAILED (1 classes: test_kalevala_landed.Landed); test_kalevala_landed.Landed; its lane is kept @ 93cdb4ef6889 594878dc3 7cda9e40ea18
- 2026-11-22T04:32:25Z land: close refused: T-3510 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_kalevala → ✗ exit 1 · Ran 22 tests in 21.8s (3 jobs, 16 at a time; slowest: Landed 5s, KalevalaDepthRerun 3s, KalevalaNoRootGen0 1s; cpu 15.4 s); 138 more green in the cache / FAILED (1 classes: test_kalevala_landed.Landed); test_kalevala_landed.Landed; its lane is kept @ c8d3a9211bac 594878dc3 21a0d53dc266
- 2026-11-22T04:37:14Z land: close refused: T-3510 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_kalevala → ✗ exit 1 · Ran 29 tests in 17.8s (3 jobs, 16 at a time; slowest: Landed 5s, KalevalaCapabilities 2s, Select 0s; cpu 12.6 s); 131 more green in the cache / FAILED (1 classes: test_kalevala_landed.Landed); test_kalevala_landed.Landed; its lane is kept @ d6598984fc81 594878dc3 21a0d53dc266
- 2026-11-22T06:34:48Z land: close refused: T-3510 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_kalevala → ✗ exit 1 · Ran 21 tests in 27.0s (3 jobs, 16 at a time; slowest: Landed 3s, KalevalaGen 2s, CloseWithoutKalevala 1s; cpu 15.8 s; waited 7 s of 27 s wall for a slot (25%), 14 s summed over jobs); 139 more green in the cache / FAILED (1 classes: test_kalevala_landed.Landed); test_kalevala_landed.Landed; its … @ aca34f5f8bea 594878dc3 32b796e78706
- 2026-11-22T07:19:44Z land: close refused: T-3510 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_kalevala → ✗ exit 1 · Ran 12 tests in 14.0s (1 jobs, 16 at a time; slowest: Landed 3s; cpu 9.4 s); 148 more green in the cache / FAILED (1 classes: test_kalevala_landed.Landed); test_kalevala_landed.Landed; its lane is kept @ 4b3fb697ffda 594878dc3 bb893929c128
- 2026-11-22T07:40:49Z land: close refused: T-3510 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_kalevala → ✗ exit 1 · Ran 47 tests in 42.1s (5 jobs, 16 at a time; slowest: Landed 5s, KalevalaGen 3s, Kalevala 3s; cpu 17.4 s; waited 11 s of 42 s wall for a slot (25%), 26 s summed over jobs); 113 more green in the cache / FAILED (1 classes: test_kalevala_landed.Landed); test_kalevala_landed.Landed; its lane is kept @ 645148142fae 594878dc3 41912d6c104d
- 2026-11-22T08:30:25Z land: close refused: lock busy: ~/.claude/foreman/state/projects/foreman-4a056f (last known holder: pid 1823944, took it 5.5 s ago: sampo lane brief T-5179 --model sonnet --why night wave 2026-11-22: cards and moons, as the user asked) (another sampo or hook is writing; retry); its lane is kept @ ad3a5839f3cc 594878dc3 ce39acb3012d
- 2026-11-22T09:57:12Z done
- 2026-11-22T09:57:12Z land: close commit pending
- 2026-11-22T12:09:08Z committed 040c27265 (1 file)
- 2026-11-22T12:09:15Z land: close committed
- 2026-11-22T12:09:15Z lane removed: ~/.claude/foreman.lanes/T-3510
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3081 [FEATURE M, done, 4 steps] Kalevala part 2: the towers per aspect, seeded and sealed, run at once as jobs; Kalevala's own generations and the capability registry …
- T-3266 [FEATURE M, done, 3 steps] Remake the Rune page (site/genesis) in the Sampo look with Kalevala: every tower, the meta-generations and Väinämöinen's acts — lesson:…
- T-3321 [FEATURE M, active, 3 steps] Fleet part 1: claims on git refs: take, renew, release and list claims under refs/sampo/<slug>/claim/<key> by atomic compare-and-swap…
- decision 2026-11-05: Kalevala (T-3050): namespaced Rune towers per aspect run at once, Väinämöinen oversees against the user's intent, Kalevala's own generations evolve …
## Close fields
CHANGELOG: sampo kalevala status now prints whole ids in number order (1, 2, 10) and shows the sealed towers once as a count instead of repeating "(sealed: True)" on every row, keeping each tower's last-step note (T-3510).
TITLE: kalevala status: whole ids, number order, sealed counted once (T-3510)
LESSON: When a lane reshapes output that trunk has since extended, pass the new data into the new formatter rather than re-appending it per row.
NUMBERS: none: a display-format change.
DOCS: none: only kalevala.py and its test changed.
## Measurements
none: a display-format change.
## Lessons
- When a lane reshapes output that trunk has since extended, pass the new data into the new formatter rather than re-appending it per row.
