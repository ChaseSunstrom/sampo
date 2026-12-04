---
id: T-3419
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-06T09:57:37Z
updated: 2026-11-21T00:52:18Z
base: fdf50b3b0d21fdb1db6d19c8e42cf4a5f22654ba
base_tree: 5594a56bf9146ca87688e933fa36dfbf583832d4
predict_minutes: 2
predict_attempts: 1
plan0_at: 2026-11-06T09:58:11Z
plan0_scope: []
builder_returned: 2026-11-06T10:03:17Z
lane_stop: merged 2026-11-19T12:23:35Z
lane_verified: 3aa90bfa3665832576beaffce45478ea9545029b
verified: strong
unproven: [meaning]
---
# rune._train crashes (TypeError) on an unhashable train id in a tower's exam.jsonl;…
## Raw request
> FIX: rune._train crashes (TypeError) on an unhashable train id in a tower's exam.jsonl; T-3376 only contains it per tower in kalevala watch, so make _train skip or stringify a bad id and log it
## Interpretation
_train skips non-scalar train ids, stringifies scalars, logs one note per call.
## Assumptions (confidence)
## Acceptance criteria
- [x] _train survives a list/dict id among good rows — verify with `python3 plugin/tests/run.py test_genesis.GenesisDraft.test_train_skips_unhashable_ids`
## Non-goals
kalevala watch containment (T-3376).
## Approach (options → choice → why)
Guard inside _train (the single caller path); one hooks.log_error per call.
## Risks and rollback
## Execution prompt
## Steps
1. [x] guard _train, test with a bad row
## Resume here
## Docs impact
none: the diff changed only rune.py and its test.
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_genesis.GenesisRead` → exit 0 · Ran 29 tests in 56.4s (2 jobs, 16 at a time; slowest: GenesisRead 9s, GenesisReadRecord 1s) / OK [ran] [tree 18d1f45d9b77] [world 2f1906870a] (2026-11-06T09:59:18Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_doctor test_genesis test_left_out test_models test_moons_scale test_rename_scan && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → exit 0 · 0 fail / Ran 174 tests across 6 files. [16.78s] [ran] [tree 18d1f45d9b77] [world 2f1906870a] (2026-11-06T10:02:05Z)
- (audit intent) `reviewer read rune._train and its genesis test` → unhashable ids skipped, scalars stringified, skips counted [tree 2342ac393fa0] (2026-11-18T03:52:32Z)
- (audit adversary) `reviewer walked unhashable, empty and mixed-type ids` → no crash, empty list safe [tree 2342ac393fa0] (2026-11-18T03:52:33Z)
- (audit maintainer) `reviewer checked the test feeds the crash input` → ok [tree 2342ac393fa0] (2026-11-18T03:52:33Z)
- (audit intent) `the task's criteria, unchanged by the repair` → met: the repair touches only what train 5's gate named; the lane's own change is as accepted before [tree 3d66ec11eb5d] (2026-11-19T07:36:19Z)
- (audit edge) `train 5 left-out repair: trunk merged, the train's failing classes rerun in the lane` → ok: KalevalaWatch red came from T-3376's fixture using the crash this task fixes; fixture now a mode-0 gen folder (root skips), test_kalevala and test_genesis green; Land's red was a lock race in its tmp repo, green on rerun [tree 3d66ec11eb5d] (2026-11-19T07:36:19Z)
- (audit adversary) `read the lane's own diff against trunk (git diff foreman/build...lane), not the trunk merge` → ok: the lane's own diff is rune._train (scalars stringified, lists and dicts skipped with one logged note) and two test files; no input reaches a shell, a path or the network [tree 3d66ec11eb5d] (2026-11-19T07:36:19Z)
- `python3 plugin/tests/run.py test_genesis.GenesisDraft.test_train_skips_unhashable_ids` → ✗ exit 1 · Ran 1 tests in 19.1s (1 jobs, 8 at a time; slowest: GenesisDraft 1s; cpu 8.2 s) / FAILED (1 classes: test_genesis.GenesisDraft) (start tree + this task's tests) [ran] [tree 42a7d98b26f3] [world c30dcdb9a4] (2026-11-19T18:02:36Z)
- `python3 plugin/tests/run.py test_genesis.GenesisDraft.test_train_skips_unhashable_ids` → exit 0 · Ran 0 tests in 4.6s (0 jobs, 8 at a time; slowest: ; cpu 3.0 s); 29 more green in the cache / OK [ran] [tree 42a7d98b26f3] [world c30dcdb9a4] (2026-11-19T18:02:36Z)
- `python3 plugin/tests/run.py test_genesis.GenesisDraft.test_train_skips_unhashable_ids` → ✗ exit 1 · Ran 1 tests in 10.6s (1 jobs, 4 at a time; slowest: GenesisDraft 0s; cpu 7.2 s) / FAILED (1 classes: test_genesis.GenesisDraft) (start tree + this task's tests) [ran] [tree 42a7d98b26f3] [world c30dcdb9a4] (2026-11-19T18:10:14Z)
- `python3 plugin/tests/run.py test_genesis.GenesisDraft.test_train_skips_unhashable_ids` → exit 0 · Ran 0 tests in 5.1s (0 jobs, 4 at a time; slowest: ; cpu 3.2 s); 29 more green in the cache / OK [ran] [tree 42a7d98b26f3] [world c30dcdb9a4] (2026-11-19T18:10:14Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_docs.PluginFiles test_left_out.LeftOut test_rename_aliases.RenameAliases test_run.EnvClassified` → self docs: MASTER.md lacks fm headroom · ✗ exit 1 · Ran 15 tests in 15.0s (3 jobs, 4 at a time; slowest: RenameAliases 6s, LeftOut 0s, EnvClassified 0s; cpu 12.9 s; waited 7 s of 15 s wall for a slot (44%), 13 s summed over jobs); 10 more green in the cache / OK [ran] [tree 3d66ec11eb5d] [world c30dcdb9a4] (2026-11-20T09:27:49Z)
- (ac 1) `python3 plugin/tests/run.py test_genesis.GenesisDraft.test_train_skips_unhashable_ids` → exit 0 · Ran 0 tests in 3.1s (0 jobs, 4 at a time; slowest: ; cpu 2.4 s); 29 more green in the cache / OK [ran] [tree 651d581de735] [world c30dcdb9a4] (2026-11-21T00:51:56Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 8e709c079)` → as recorded before the merge, after lane tip 8e709c079 [tree 651d581de735] (2026-11-21T00:51:56Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 8e709c079)` → as recorded before the merge, after lane tip 8e709c079 [tree 651d581de735] (2026-11-21T00:51:56Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 8e709c079)` → as recorded before the merge, after lane tip 8e709c079 [tree 651d581de735] (2026-11-21T00:51:56Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 8e709c079)` → as recorded before the merge, after lane tip 8e709c079 [tree 651d581de735] (2026-11-21T00:51:56Z)
## Log
- 2026-11-06T09:57:37Z created
- 2026-11-06T09:57:53Z set tier=S
- 2026-11-06T09:58:09Z planned: it has criteria and steps
- 2026-11-06T09:58:10Z focused
- 2026-11-06T09:58:11Z predicted from its closes: 2 min, 1 attempt(s)
- 2026-11-07T16:56:46Z criterion 1 verify: `python3 plugin/tests/run.py test_genesis.GenesisRead.test_train_skips_unhashable_ids` → `python3 plugin/tests/run.py test_genesis.GenesisDraft.test_train_skips_unhashable_ids`
- 2026-11-08T22:55:59Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py on 292 affected test module(s), failing test_kalevala.KalevalaStep, test_kalevala.KalevalaWatch, test_moons_scale.StoreLock; blamed: bisection, 2 probe(s) of only test_kalevala.KalevalaStep, test_kalevala.KalevalaWatch, test_moons_scale.StoreLock
    AssertionError: 75 != 1 : another funnel holds the moons store (pid 2943777)
    
    
    ----------------------------------------------------------------------
    Ran 4 tests in 0.356s
    
    FAILED (failures=1)
    
      failed class: test_kalevala.KalevalaStep
      failed class: test_kalevala.KalevalaWatch
      failed class: test_moons_scale.StoreLock
    
    Ran 5011 tests in 263.8s (1190 jobs, 16 at a time; slowest: Rendered 49s, Page.test_sparks_travel_from_caller_to_model_at_desktop_and_phone 43s, Ship 42s; cpu 2839.9 s); 1829 more green in the cache
    
    FAILED (3 classes: test_kalevala.KalevalaStep, test_kalevala.KalevalaWatch, test_moons_scale.StoreLock)
- 2026-11-08T23:35:17Z land: parked: its merge turns the gates red: python3 plugin/tests/run.py on 292 affected test module(s), failing test_kalevala.KalevalaStep, test_kalevala.KalevalaWatch, test_moons_scale.StoreLock; blamed: bisection, 2 probe(s) of only test_kalevala.KalevalaStep, test_kalevala.KalevalaWatch, test_moons_scale.Sto…
- 2026-11-18T03:28:56Z focused
- 2026-11-18T03:52:33Z check started on 052470d3a (pid 858699, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-3419.log)
- 2026-11-18T04:07:36Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-18T08:58:55Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py on 553 affected test module(s), failing test_evolve.Evolve, test_genesis.GenesisFrontier, test_kalevala.KalevalaWatch, test_resilience.ViewsRepair; blamed: it changed plugin/tests/test_genesis.py, the failing test
    TypeError: category(): argument must be a unicode character, not a string of length 23
    
    ----------------------------------------------------------------------
    Ran 1 test in 0.061s
    
    FAILED (errors=1)
    
      failed class: test_resilience.ViewsRepair
      failed class: test_kalevala.KalevalaWatch
      failed class: test_evolve.Evolve.test_a_worse_candidate_is_dropped_without_a_trace
      failed class: test_genesis.GenesisFrontier
    
    Ran 11869 tests in 2421.8s (4828 jobs, 8 at a time; slowest: Compare 108s, KeptArmPairs 85s, Rendered 81s; cpu 6508.0 s; waited 2385 s of 2422 s wall for a slot (98%), 11082 s summed over jobs; left free slots to others: fair share 21 s of 2422 s wall)
    
    FAILED (4 classes: test_resilience.ViewsRepair, test_kalevala.KalevalaWatch, test_evolve.Evolve.test_a_worse_candidate_is_dropped_without_a_trace, test_genesis.GenesisFrontier)
- 2026-11-19T03:01:50Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py on 598 affected test module(s), failing test_core.LazyPatterns, test_exam.LanesKind, test_hooks.StageClock, test_kalevala.KalevalaWatch, test_map_room.MapRoom, test_night.KalevalaNight, test_playbook_check.Repo, test_run.EnvClassified; blamed: bisection, 5 probe(s) of only test_core.LazyPatterns, test_exam.LanesKind, test_hooks.StageClock, test_kalevala.KalevalaWatch, 4 left out
    
    FAILED (failures=1)
    
      failed class: test_exam.LanesKind.test_kind_lanes_the_drill_recovers_every_stop_by_its_cause_with_the_stub_s_work_kept
      failed class: test_hooks.StageClock
      failed class: test_kalevala.KalevalaWatch
      failed class: test_playbook_check.Repo
      failed class: test_night.KalevalaNight
      failed class: test_map_room.MapRoom
      failed class: test_core.LazyPatterns
      failed class: test_run.EnvClassified
    
    Ran 10336 tests in 1185.0s (4253 jobs, 8 at a time; slowest: Compare 106s, KeptArmPairs 81s, KeptArmSameArm 64s; cpu 5930.2 s; waited 1163 s of 1185 s wall for a slot (98%), 2329 s summed over jobs); 2174 more green in the cache
    
    FAILED (8 classes: test_exam.LanesKind.test_kind_lanes_the_drill_recovers_every_stop_by_its_cause_with_the_stub_s_work_kept, test_hooks.StageClock, test_kalevala.KalevalaWatch, test_playbook_check.Repo, test_night.KalevalaNight, +3 more)
- 2026-11-19T07:36:05Z train 5 left it out; repaired 2026-11-19: trunk merged in, KalevalaWatch was red because T-3376's fixture used the very crash this task fixes ([['x']] as a train id); the fixture is now a mode-0 gen folder (skipped for root), test_kalevala and test_genesis green; test_lane_land.Land's red was a lock write race in its tmp repo, green on rerun
- 2026-11-19T07:36:19Z check started on 8e709c079 (pid 2737151, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-3419.log)
- 2026-11-19T07:50:57Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-19T12:23:35Z merged worktree-agent-ac220293cfd9ccf1c in merge train
- 2026-11-19T12:30:51Z land: close refused: T-3419 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-3419 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-3419 --run "<test cmd>", both times), or say why there is none (sampo task set T-3419 --section "Regression test" --text "none: <why>"); its lane … @ b9e51ba3280d 8e709c079 23d9d1270dda
- 2026-11-19T14:37:38Z land --merged: left active: T-3419 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-3419 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-3419 --run "<test cmd>", both times), or say w…
- 2026-11-19T16:29:25Z verified: the full suite is green on 787233b4a, which contains 3aa90bfa3
- 2026-11-19T16:38:01Z land: close refused: T-3419 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-3419 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-3419 --run "<test cmd>", both times), or say why there is none (sampo task set T-3419 --section "Regression test" --text "none: <why>"); its lane … @ b9e51ba3280d 8e709c079 74b9c0b6ba61
- 2026-11-19T17:41:03Z land --merged: left active: T-3419 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-3419 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-3419 --run "<test cmd>", both times), or say w…
- 2026-11-19T17:44:46Z land: close refused: T-3419 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-3419 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-3419 --run "<test cmd>", both times), or say why there is none (sampo task set T-3419 --section "Regression test" --text "none: <why>"); its lane … @ e250b6eb8133 8e709c079 74b9c0b6ba61
- 2026-11-19T18:00:13Z land --merged: left active: T-3419 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-3419 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-3419 --run "<test cmd>", both times), or say w…
- 2026-11-20T09:27:49Z its lane's check is red: no failing class recorded (tip 8e709c079; no retry until the tip moves)
- 2026-11-20T19:57:16Z land --merged: left active: the trunk's gates are red, so no close rides on them: ✓ fm doctor → exit 0 · WARN core integrity protected core differs from the last commit: plugin/lib/sampo/louhi.py, plugin/lib/sampo/models.py — commit it through a task, or git checkout it back / fm doctor: OK (67 pass, 19 warn, 0 fail) (32.7 s)…
- 2026-11-20T20:18:46Z land: close refused: T-3419 not finished, nothing ran: 1 thing missing; T-3419: the newest full sampo check on this tree failed (python3 plugin/tests/run.py: test_run.EnvClassified.test_every_env_name_sampo_reads_is_an_operator_switch_or_a_named_harness_name): fix it and run sampo check again before closing; its lane is kept @ 656a998d4299 8e709c079 4b96c957ba4d
- 2026-11-21T00:52:11Z done
- 2026-11-21T00:52:15Z committed 0f9f55962 (1 file)
- 2026-11-21T00:52:18Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ac220293cfd9ccf1c
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3376 [FIX M, active, 1 steps] Kalevala watch(): one unreadable tower file blanks the whole Kalevala block instead of…
- T-3333 [FEATURE M, planned, 3 steps] Fleet: Kalevala across machines: towers are claims (tower:<name>), only the holder steps and watches a tower, exam.jsonl and acts me…
- T-2779 [CLEAN M, done, 5 steps] Hook notes and library messages say Sampo (T-2742 step 5a): every user-visible 'Foreman' string in plugin/lib/sampo/*.py, plugin/hooks/co…
- decision 2026-11-05: Kalevala (T-3050): namespaced Rune towers per aspect run at once, Väinämöinen oversees against the user's intent, Kalevala's own generations evolve …
- similar past tasks were M: consider --tier M
## Close fields
CHANGELOG: The live tower no longer crashes when a tower's exam.jsonl holds a train id that is a list or object; such rows are skipped with one note and number ids are read as text. (T-3419)
TITLE: rune._train skips non-scalar train ids (T-3419)
DOCS: none: the diff changed only rune.py and its test.
LESSON: A reader of a log other runs write must type-check every field it keys on: one list-valued id took down the live tower; skip the row with a note and read numbers as text.
## Lessons
- A reader of a log other runs write must type-check every field it keys on: one list-valued id took down the live tower; skip the row with a note and read numbers as text.
## Files touched
- plugin/tests/test_kalevala.py
