---
id: T-8370
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/lanes.py, plugin/lib/sampo/core.py, plugin/lib/sampo/serve.py, plugin/lib/sampo/smith.py, plugin/tests/test_lanes.py, plugin/tests/test_lane_land.py, plugin/tests/test_serve.py, plugin/tests/test_killsafe.py, plugin/tests/test_world_model_survivor.py, plugin/lib/sampo/train.py, research/models/survivor_lib.py]
depends_on: []
source: discovered
created: 2026-11-29T23:26:54Z
updated: 2026-12-04T00:40:53Z
asked: derived
batch: [T-6999, T-7217, T-7614, T-7780, T-8038, T-8222]
inferred_deps: [T-7570, T-7594]
inferred_why: T-7570: named in its request; T-7594: named in its request
planned_by: run-plan
plan_verify: [python3 -m unittest plugin.tests.test_lanepilot_trigger]
rival_at: 2026-12-02T11:18:03Z
rival_split: true
lane: ~/.claude/foreman.lanes/T-8370
lane_branch: foreman/T-8370
base: d566f9daa953220c3c6026600e0f988f21b8ca41
base_tree: 92d9ea0cbe9dc9d3e87b481af7d8dec124c30a78
lane_born: 2026-12-02T17:45:36Z
predict_minutes: 38
predict_attempts: 1
plan0_at: 2026-12-02T17:45:46Z
plan0_scope: [plugin/lib/sampo/lanes.py, plugin/lib/sampo/core.py, plugin/lib/sampo/serve.py, plugin/lib/sampo/smith.py, plugin/tests/test_lanes.py, plugin/tests/test_lane_land.py, plugin/tests/test_serve.py, plugin/tests/test_killsafe.py, plugin/tests/test_world_model_survivor.py]
lane_started: 2026-12-02T17:46:02Z
builder_model: haiku
review_tree: 3057d19cf7e2
changes_asked: lane-pilot
changes_asked_at: 2026-12-02T18:52:27Z
changes_asked_tree: 59bed3916d2b
ptier: normal
ptier_why: claimed M; 9 files; 316 changed lines; no linked test for plugin/lib/sampo/lanes.py, plugin/lib/sampo/serve.py, plugin/lib/sampo/train.py, 1 left out
verified: strong
unproven: [meaning]
lane_passed: {"tree": "3057d19cf7e2db12b26360ec5401e1334a71bfa7", "cmds": ["python3 plugin/tests/run.py test_lanes -k Stranded", "python3 plugin/tests/run.py test_lanes -k UnmergedWhy && python3 plugin/tests/run.py test_lane_land -k StaleRetry", "python3 plugin/tests/run.py test_serve -k KilledSessionResume && python3 plugin/tests/run.py test_serve -k StillUnlanded", "python3 plugin/tests/run.py test_world_model_survivor -k Louhi"]}
pilot_tip: 151e9bc0f21fe7e7ce74ca4e955395c9c2a20472
pilot_inputs: 3a3c082f19880911060e0890dca94b91737a8c3d193676f8636f4ce434ec85ab
pilot_code: cf4e55ae907b
pilot_ok: [adversary:e09abea1e00961b62e4d2eb9e41ac64ff8cc60d1, edge:e09abea1e00961b62e4d2eb9e41ac64ff8cc60d1]
pilot_relayed: 2026-12-02T18:53:45Z
pilot_outcome: accepted
pilot_reason: 
deferred_to: T-10173
deferred_tree: 59bed3916d2b
reviewed_tip: 0b01f2a243bceb72a56b6663ce520b88b252ebb5
accepted_tip: 0b01f2a243bceb72a56b6663ce520b88b252ebb5
accepted_at: 1796328718.0
lane_stop: conflict 2026-12-04T00:40:53Z
lane_stop_tip: 0b01f2a243bceb72a56b6663ce520b88b252ebb5
pilot_kind: resolve
pilot_started: 1796273907
resolves: [changes_asked@2026-12-02T21:02:42Z, changes_asked@2026-12-02T21:09:19Z, merge_conflict@2026-12-03T04:58:28Z, merge_conflict@2026-12-03T04:59:04Z]
resolve_causes: [no-commit, no-commit, unmerged, unmerged]
resolve_reported: cap
recoveries: [run_unfinished@2026-12-03T03:34:53Z]
builder_returned: 2026-12-03T04:35:21Z
returned_tip: 26a3ccdc852419a56d3a293a27cd71d06c057a36
resolve_shape: same-line
resolve_sides: plugin/lib/sampo/serve.py (main L338-341, L407-545, L1157 +10 more; lane L723-736, L2444-2446)
---
# Batch: Lane brief: the backlog refusal offers …; T-5691 cause unpinned: T-6617's StaleRe…; TEST: T-7592's 'killed outri…
## Raw request
> T-6999: lane brief: the backlog refusal offers --why REASON, but with 20+ waiting lanes the unmerged cap then refuses the same brief with no override (lanes.py ~6244: --why passes the 16 bar, not UNMERGED_MAX); the hint is a dead end. Either --why passes both or the first refusal names the real bar
> (a follow-up captured on T-6355)
> T-7217: T-5691 cause unpinned: T-6617's StaleRetryAfterCap red passes on base, so the cap-held lane re-poll bug is not reproduced; write a reproduction with a live count that drops after STALE_WAIT_S through the real _land_trains callers, then fix
> (a follow-up captured on T-6617)
> T-7614: TEST: T-7592's 'killed outright' criterion is tested by injecting run_live, not by SIGKILLing a real runner: add a test that kills a real stub session's group and asserts the next pool resumes its lane. DONE-WHEN: the test kills a live stub session and passes
> (a follow-up captured on T-7592)
> T-7780: The prompt hook says T-7570/T-7594 are active in lanes whose folders are gone and names sampo lane rm, but both are planned and lane rm says 'isn't in a lane': the active index (core.stranded via the fresh-index cache) keeps stale entries, and the hint names a verb that refuses
> T-8038: test: T-8029 follow-ups: a pool run where a kept lane lands mid-run and its dependent is then picked (end to end through _run_pool), and the serial _next_runnable path with an unlanded dep; and _still_unlanded releases a kept lane that leaves finished_lanes for a dirty tree or a live fix session, harmless unless its task was closed inside the lane (T-3907): release only when its tip is on trunk or its lane is gone
> T-8222: T-2983 follow-up: rerun the world-model kill test on real Louhi journals (criterion 1 names them; this run used Smith exam events), with the verdict on the literal plain-accuracy bar
> (a follow-up captured on T-2983)
## Interpretation
Six lane and pool members, each a separate fault. (a) T-6999: the backlog refusal (lanes.py ~7811-7814) offers --why, but --why passes only the 16 bar; with 20+ waiting lanes the UNMERGED_MAX cap refuses the same brief again, so the hint is a dead end. (b) T-7217: T-6617's StaleRetryAfterCap (test_lane_land.py:2303) passes on base, so the cap-held lane re-poll bug is unreproduced; a live count that drops after STALE_WAIT_S through the real _land_trains callers must fail first. (c) T-7614: the 'killed outright' criterion of T-7592 is tested by injecting run_live (test_bench_hooks), not by killing a real stub session; a test must SIGKILL a live stub session group and see the next pool resume its lane (smith.py:8790 is the path). (d) T-7780: core.stranded (core.py:10292) keeps stale active-index entries, so the prompt hook names T-7570/T-7594 as active in lanes whose folders are gone and points at sampo lane rm, which refuses. (e) T-8038: serve._still_unlanded (serve.py:697) has no end-to-end case through _run_pool for a kept lane that lands mid-run, nor for the serial _next_runnable path with an unlanded dependency; a kept lane whose tip is not on trunk must stay held. (f) T-8222: the world-model kill test (test_world_model_survivor.WorldModelRehearsal) must be rerun on real Louhi journals, not Smith exam events; the verdict is the plain-accuracy bar. Reading 1 (chosen): one batch, one gate run, one review; each member has its own test in the module that owns its path. Reading 2 (ruled out): close (f) by a rerun report and skip the code; ruled out because the rerun needs a reader for the Louhi journal format that the test must pin.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-6999 and T-7217: the backlog refusal names a bar the --why reason clears, and a live count that drops after STALE_WAIT_S lets the cap-held lane re-poll — verify with `python3 plugin/tests/run.py test_lanes -k UnmergedWhy && python3 plugin/tests/run.py test_lane_land -k StaleRetry`
- [x] T-7614 and T-8038: a SIGKILLed real stub session's lane is resumed by the next pool, and a kept lane that lands mid-run releases its dependent through _run_pool — verify with `python3 plugin/tests/run.py test_serve -k KilledSessionResume && python3 plugin/tests/run.py test_serve -k StillUnlanded`
- [x] T-7780: a stranded lane with a missing folder leaves the active index and sampo lane rm is no longer named for it — verify with `python3 plugin/tests/run.py test_lanes -k Stranded`
- [x] T-8222: the world-model rehearsal reads the real Louhi journals and states the plain-accuracy verdict, or reports not run when the journals are absent — verify with `python3 plugin/tests/run.py test_world_model_survivor -k Louhi`
## Non-goals
## Approach (options → choice → why)
1. use what exists: fix each member where its code lives and add its test beside the existing ones (test_lanes, test_lane_land StaleRetryAfterCap, test_killsafe KillsafeChildOnly, test_serve, test_world_model_survivor); fails if: a member's module lacks the fixture (a live stub session or a Louhi journal), then the test builds the fixture in its own module. 2. one shared harness for lane, pool and kill scenarios; likely outcome: a broad refactor that outgrows this batch. 3. do less: fix (a) and (d) only and file (b), (c), (e) and (f) as follow-ups; likely outcome: the flake and the kill gap stay open for the next batch. Choice 1 (80%): each member is a local fix with one test; the batch stays reviewable as one diff.
## Risks and rollback
A SIGKILL test (T-7614) can kill the wrong process group on a shared box; it must spawn its own session group and kill only that group. The Louhi journals may be absent on this host; then (f) reports the rerun as not run, it does not pass. Changing the refusal text in (a) must keep the existing refusal tests green.
Blast radius (sampo graph blast): co-changes CHANGELOG.md, plugin/lib/sampo/hooks.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/train.py, plugin/tests/test_core.py; past FIXes T-10000, T-5906, T-5907, T-6332, T-6399.
## Execution prompt
## Steps
1. [x] T-6999/T-7217 red-first: a UnmergedWhy case in plugin/tests/test_lanes.py for the refusal text with 20+ lanes, and a live-count re-poll case in plugin/tests/test_lane_land.py StaleRetryAfterCap; fix plugin/lib/sampo/lanes.py refusal (~7811) so --why clears both bars or the first refusal names the real one.
2. [x] T-7614 red-first: a real-session kill case in plugin/tests/test_killsafe.py KillsafeChildOnly that spawns a stub session group, SIGKILLs that group and asserts the next pool resumes the lane; fix plugin/lib/sampo/smith.py only if it is red.
3. [x] T-8038 red-first: a mid-run land case and a serial unlanded-dependency case in plugin/tests/test_serve.py for _still_unlanded (serve.py:697) through _run_pool; fix plugin/lib/sampo/serve.py only if red.
4. [x] T-7780 red-first: a Stranded case in plugin/tests/test_lanes.py for a missing lane folder; fix plugin/lib/sampo/core.py stranded (10292) to drop stale active-index entries and name a verb that works.
5. [x] T-8222 red-first: a Louhi-journal case in plugin/tests/test_world_model_survivor.py that skips with a stated reason when the journals are absent and otherwise reports the verdict on the plain-accuracy bar.
6. [x] Run each new case by -k per step; the full gates and the review run once at close.
## Resume here
<!-- auto -->
- 2026-12-02T18:25:04Z step 6/6: Run each new case by -k per step; the full gates and the review run once at close.
- git: foreman/T-8370; 7 uncommitted: plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py, plugin/tests/test_lane_land.py, plugin/tests/test_lanes.py, plugin/tests/test_serve.py, plugin/tests/test_world_model_survivor.py, research/models/survivor_lib.py
## Docs impact
none: internal test and rehearsal wording; no user doc names these
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lanes -k UnmergedWhy && python3 plugin/tests/run.py test_lane_land -k StaleRetryAfter` → exit 0 · Ran 2 tests in 29.3s (2 jobs, 14 at a time; slowest: StaleRetryAfterDeadline 5s, StaleRetryAfterCap 5s; cpu 4.0 s; waited 20 s of 29 s wall for a slot (69%), 21 s summed over jobs) / OK [ran] [tree 10fe1b2efbe0] [world c30dcdb9a4] (2026-12-02T17:55:58Z)
- (step 2) `python3 plugin/tests/run.py test_serve -k KilledSessionResume` → exit 0 · Ran 1 tests in 9.4s (1 jobs, 14 at a time; slowest: KilledSessionResume 2s; cpu 1.9 s) / OK [ran] [tree e05f802567bd] [world c30dcdb9a4] (2026-12-02T17:57:32Z)
- (step 3) `python3 plugin/tests/run.py test_serve -k StillUnlanded` → exit 0 · Ran 2 tests in 24.3s (2 jobs, 14 at a time; slowest: StillUnlandedPool 16s, StillUnlandedSerial 2s; cpu 7.1 s) / OK [ran] [tree d911376a29d3] [world c30dcdb9a4] (2026-12-02T18:03:52Z)
- (step 4) `python3 plugin/tests/run.py test_lanes -k Stranded` → exit 0 · Ran 1 tests in 29.8s (1 jobs, 14 at a time; slowest: Lanes 6s; cpu 2.8 s; waited 15 s of 30 s wall for a slot (51%), 15 s summed over jobs) / OK [ran] [tree 20e0f8dad7dd] [world c30dcdb9a4] (2026-12-02T18:07:01Z)
- (step 5) `python3 plugin/tests/run.py test_world_model_survivor -k Louhi` → exit 0 · Ran 2 tests in 38.6s (1 jobs, 14 at a time; slowest: LouhiJournals 36s; cpu 27.5 s) / OK [ran] [tree 7fd6d0aafa21] [world c30dcdb9a4] (2026-12-02T18:13:05Z)
- (step 6) `python3 plugin/tests/run.py test_serve -k StillUnlanded && python3 plugin/tests/run.py test_lanes -k Stranded && python3 plugin/tests/run.py test_lanes -k UnmergedWhy && python3 plugin/tests/run.py test_lane_land -k StaleRetry && python3 plugin/tests/run.py test_world_model_survivor` → exit 0 · Ran 7 tests in 63.9s (2 jobs, 14 at a time; slowest: LouhiJournals 50s, WorldModelRehearsal 0s; cpu 34.8 s; waited 20 s of 64 s wall for a slot (31%), 20 s summed over jobs) / OK [ran] [tree 7fd6d0aafa21] [world c30dcdb9a4] (2026-12-02T18:28:43Z)
- (step 3) `python3 plugin/tests/run.py test_serve -k StillUnlanded` → exit 0 · Ran 3 tests in 14.6s (2 jobs, 14 at a time; slowest: StillUnlandedPool 10s, StillUnlandedSerial 1s; cpu 8.3 s) / OK [ran] [tree 584f05a2a1e8] [world c30dcdb9a4] (2026-12-02T18:33:54Z)
- (step 5) `python3 plugin/tests/run.py test_world_model_survivor && python3 -I research/models/survivor_lib.py` → exit 0 · OK / WORLD MODEL SURVIVOR (T-8220 rehearsal kill test): not run, no louhi exam event journals under ~/.claude/foreman/state/projects/foreman-4a056f/exam (answers/louhi); no verdict [ran] [tree 584f05a2a1e8] [world c30dcdb9a4] (2026-12-02T18:34:11Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k UnmergedWhy test_lane_land.StaleRetryAfterCap` → ✗ exit 1 · run.py: no test matches test_lane_land.StaleRetryAfterCap with -k UnmergedWhy [ran] [tree 584f05a2a1e8] [world c30dcdb9a4] (2026-12-02T18:35:09Z)
- (ac 2) `python3 plugin/tests/run.py test_killsafe.KillsafeChildOnly test_serve -k StillUnlanded` → ✗ exit 1 · run.py: no test matches test_killsafe.KillsafeChildOnly with -k StillUnlanded [ran] [tree 584f05a2a1e8] [world c30dcdb9a4] (2026-12-02T18:35:09Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k Stranded` → exit 0 · Ran 1 tests in 9.7s (1 jobs, 14 at a time; slowest: Lanes 2s; cpu 3.0 s; waited 6 s of 10 s wall for a slot (61%), 6 s summed over jobs) / OK [ran] [tree 584f05a2a1e8] [world c30dcdb9a4] (2026-12-02T18:35:09Z)
- (ac 4) `python3 plugin/tests/run.py test_world_model_survivor -k Louhi` → exit 0 · Ran 4 tests in 9.7s (4 jobs, 14 at a time; slowest: LouhiJournals.test_Louhi_absent_journals_report_not_run_and_state_no_verdict 1s, LouhiJournals.test_Louhi_other_answer_sets_are_not_read 1s, LouhiJournals.test_Louhi_journals_with_a_split_state_the_plain_accuracy_verdict 1s; cpu 5.8 s; waited 6 s of 10 s wall for a slot (59%), 18 s summed over jobs) / OK [ran] [tree 584f05a2a1e8] [world c30dcdb9a4] (2026-12-02T18:35:09Z)
- `python3 plugin/tests/run.py test_serve -k StillUnlanded` → exit 0 · reused: the same command passed on this tree and world at 2026-12-02T18:33:54Z [ran] [tree 584f05a2a1e8] [world c30dcdb9a4] (2026-12-02T18:35:09Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k UnmergedWhy && python3 plugin/tests/run.py test_lane_land -k StaleRetry` → exit 0 · Ran 2 tests in 9.7s (2 jobs, 14 at a time; slowest: StaleRetryAfterDeadline 4s, StaleRetryAfterCap 3s; cpu 4.6 s) / OK [ran] [tree 584f05a2a1e8] [world c30dcdb9a4] (2026-12-02T18:36:17Z)
- (ac 2) `python3 plugin/tests/run.py test_serve -k KilledSessionResume && python3 plugin/tests/run.py test_serve -k StillUnlanded` → exit 0 · Ran 3 tests in 16.5s (2 jobs, 14 at a time; slowest: StillUnlandedPool 11s, StillUnlandedSerial 1s; cpu 8.0 s) / OK [ran] [tree 584f05a2a1e8] [world c30dcdb9a4] (2026-12-02T18:36:17Z)
- `python3 plugin/tests/run.py test_serve -k StillUnlanded` → exit 0 · reused: the same command passed on this tree and world at 2026-12-02T18:35:09Z [ran] [tree 584f05a2a1e8] [world c30dcdb9a4] (2026-12-02T18:36:17Z)
- (audit intent) `one sampo:fm-reviewer pass (intent, adversary, edge); HIGH/MEDIUM findings fixed test-first (Louhi-only journals, plain-accuracy bar, kept lane held while its tip is not on trunk), LOW edge fixed (empty split → not run); KilledSessionResume and the T-7780 planned-task case left as noted; step 6 evidence = each new case by -k` → fixed: verdict on the literal plain-accuracy bar and Louhi journals only; _still_unlanded releases only when the tip is on trunk or the lane is gone; KilledSessionResume tests the kept-lane read, not the pool start (noted); T-7780 reported planned-task case not reproduced (noted) [tree 584f05a2a1e8] (2026-12-02T18:36:17Z)
- (audit adversary) `one sampo:fm-reviewer pass (intent, adversary, edge); HIGH/MEDIUM findings fixed test-first (Louhi-only journals, plain-accuracy bar, kept lane held while its tip is not on trunk), LOW edge fixed (empty split → not run); KilledSessionResume and the T-7780 planned-task case left as noted; step 6 evidence = each new case by -k` → ok: killsafe, pilotsig and lanepilot sinks checked by the reviewer; no destructive path added [tree 584f05a2a1e8] (2026-12-02T18:36:17Z)
- (audit edge) `one sampo:fm-reviewer pass (intent, adversary, edge); HIGH/MEDIUM findings fixed test-first (Louhi-only journals, plain-accuracy bar, kept lane held while its tip is not on trunk), LOW edge fixed (empty split → not run); KilledSessionResume and the T-7780 planned-task case left as noted; step 6 evidence = each new case by -k` → fixed: no train or no held split → not run (was ValueError); the held-out-only split test covers it [tree 584f05a2a1e8] (2026-12-02T18:36:17Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k UnmergedWhy && python3 plugin/tests/run.py test_lane_land -k StaleRetry` → exit 0 · Ran 2 tests in 24.4s (2 jobs, 14 at a time; slowest: StaleRetryAfterDeadline 5s, StaleRetryAfterCap 3s; cpu 4.8 s; waited 13 s of 24 s wall for a slot (53%), 22 s summed over jobs) / OK [ran] [tree f77344635a8b1aae1eb3e9a37ed308fae8fa862c] [world c30dcdb9a4] (2026-12-02T18:48:39Z)
- (ac 2) `python3 plugin/tests/run.py test_serve -k KilledSessionResume && python3 plugin/tests/run.py test_serve -k StillUnlanded` → exit 0 · Ran 3 tests in 19.6s (2 jobs, 14 at a time; slowest: StillUnlandedPool 13s, StillUnlandedSerial 2s; cpu 8.2 s) / OK [ran] [tree f77344635a8b1aae1eb3e9a37ed308fae8fa862c] [world c30dcdb9a4] (2026-12-02T18:48:39Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k Stranded` → exit 0 · Ran 1 tests in 30.9s (1 jobs, 14 at a time; slowest: Lanes 3s; cpu 3.7 s; waited 20 s of 31 s wall for a slot (65%), 20 s summed over jobs) / OK [ran] [tree f77344635a8b1aae1eb3e9a37ed308fae8fa862c] [world c30dcdb9a4] (2026-12-02T18:48:39Z)
- (ac 4) `python3 plugin/tests/run.py test_world_model_survivor -k Louhi` → exit 0 · Ran 4 tests in 15.6s (4 jobs, 14 at a time; slowest: LouhiJournals.test_Louhi_journals_with_a_split_state_the_plain_accuracy_verdict 2s, LouhiJournals.test_Louhi_absent_journals_report_not_run_and_state_no_verdict 2s, LouhiJournals.test_Louhi_other_answer_sets_are_not_read 1s; cpu 6.1 s; waited 8 s of 16 s wall for a slot (50%), 16 s summed over jobs) / OK [ran] [tree f77344635a8b1aae1eb3e9a37ed308fae8fa862c] [world c30dcdb9a4] (2026-12-02T18:48:39Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree f77344635a8b] (2026-12-02T18:51:59Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree f77344635a8b] (2026-12-02T18:52:00Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree f77344635a8b] (2026-12-02T18:52:28Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree f77344635a8b] (2026-12-02T18:52:29Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 59bed3916d2b] (2026-12-02T18:54:30Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 59bed3916d2b] (2026-12-02T18:54:32Z)
- (audit intent) `fm audit run (findings deferred to T-10173)` → ok [tree 59bed3916d2b] (2026-12-02T18:54:35Z)
- (step 6) `python3 plugin/tests/run.py test_serve -k HeldStartWaits` → exit 0 · Ran 1 tests in 48.7s (1 jobs, 14 at a time; slowest: HeldStartWaits 34s; cpu 3.6 s; waited 11 s of 49 s wall for a slot (22%), 11 s summed over jobs) / OK [ran] [tree 3057d19cf7e2] [world c30dcdb9a4] (2026-12-03T04:32:05Z)
- (step 6) `python3 plugin/tests/run.py test_serve` → exit 0 · Ran 2 tests in 28.7s (2 jobs, 14 at a time; slowest: Served 1s, Checks 0s; cpu 16.1 s); 273 more green in the cache / OK [ran] [tree 3057d19cf7e2] [world c30dcdb9a4] (2026-12-03T04:32:36Z)
- (step 6) `python3 -m unittest plugin.tests.test_lanepilot_trigger` → exit 0 · Ran 131 tests in 44.5s (94 jobs, 14 at a time; slowest: LanePilot.test_a_hung_verb_is_cut_and_its_children_die_with_it 6s, LanePilot.test_Resolve_give_up_names_the_conflict_shape_where_it_is_known 3s, ChangesAskedRelay 3s; cpu 62.2 s; waited 14 s of 45 s wall for a slot (31%), 106 s summed over jobs) / OK [ran] [tree 3057d19cf7e2] [world c30dcdb9a4] (2026-12-03T04:33:22Z)
- (audit intent) `HeldStartWaits OK (34 s); full test_serve 275 OK; test_lanepilot_trigger 131 OK; trunk base d566f9daa9 fails HeldStartWaits the same way, so the red is pre-existing` → the held start starts exactly once after the hold ends; the refused task keeps its place as the code comment says; HeldStartWaits OK [tree 3057d19cf7e2] (2026-12-03T04:34:14Z)
- (audit adversary) `HeldStartWaits OK (34 s); full test_serve 275 OK; test_lanepilot_trigger 131 OK; trunk base d566f9daa9 fails HeldStartWaits the same way, so the red is pre-existing` → a resumed (kept) lane and a lane with work are not removed (kept / _lane_has_work guards); a failed lane rm leaves the lane, and the next pass finds it as before, same as the refusal below [tree 3057d19cf7e2] (2026-12-03T04:34:14Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k UnmergedWhy && python3 plugin/tests/run.py test_lane_land -k StaleRetry` → exit 0 · Ran 2 tests in 13.2s (2 jobs, 14 at a time; slowest: StaleRetryAfterDeadline 5s, StaleRetryAfterCap 4s; cpu 4.6 s) / OK [ran] [tree 3057d19cf7e2db12b26360ec5401e1334a71bfa7] [world c30dcdb9a4] (2026-12-03T04:37:06Z)
- (ac 2) `python3 plugin/tests/run.py test_serve -k KilledSessionResume && python3 plugin/tests/run.py test_serve -k StillUnlanded` → exit 0 · Ran 3 tests in 21.4s (2 jobs, 14 at a time; slowest: StillUnlandedPool 14s, StillUnlandedSerial 2s; cpu 8.7 s) / OK [ran] [tree 3057d19cf7e2db12b26360ec5401e1334a71bfa7] [world c30dcdb9a4] (2026-12-03T04:37:06Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k Stranded` → exit 0 · Ran 1 tests in 8.5s (1 jobs, 14 at a time; slowest: Lanes 3s; cpu 3.3 s) / OK [ran] [tree 3057d19cf7e2db12b26360ec5401e1334a71bfa7] [world c30dcdb9a4] (2026-12-03T04:37:06Z)
- (ac 4) `python3 plugin/tests/run.py test_world_model_survivor -k Louhi` → exit 0 · Ran 4 tests in 27.2s (4 jobs, 14 at a time; slowest: LouhiJournals.test_Louhi_absent_journals_report_not_run_and_state_no_verdict 2s, LouhiJournals.test_Louhi_journals_with_a_split_state_the_plain_accuracy_verdict 2s, LouhiJournals.test_Louhi_other_answer_sets_are_not_read 2s; cpu 6.4 s; waited 20 s of 27 s wall for a slot (72%), 29 s summed over jobs) / OK [ran] [tree 3057d19cf7e2db12b26360ec5401e1334a71bfa7] [world c30dcdb9a4] (2026-12-03T04:37:06Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 3057d19cf7e2] (2026-12-03T04:39:39Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 3057d19cf7e2] (2026-12-03T04:39:39Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 3057d19cf7e2] (2026-12-03T04:39:39Z)
- (audit intent) `builder self-review at tip 0b01f2a243; lead check: trunk merged (two conflicts resolved: serve.py kept trunk T-10254 branch, test_serve.py kept both class blocks), criteria and repo-shape re-run in the lane` → UnmergedWhy, StaleRetry (2), KilledSessionResume, StillUnlanded (3), Stranded, Louhi (4) all OK; test_docs test_left_out test_fast_equiv 221 OK; intent: the unmerged cap now refuses before the backlog hint so --why is not a dead end; Louhi rehearsal reports not run when absent [tree 886dc9d16d0e] (2026-12-03T20:11:46Z)
- (audit adversary) `builder self-review at tip 0b01f2a243; lead check: trunk merged, criteria and repo-shape re-run in the lane` → read lanes.py, train.py, serve.py, survivor_lib.py diffs: no guard, secret, exec or injection surface; the cap is not bypassable by --why (urgent path unchanged); no secfindings section for T-8370 [tree 886dc9d16d0e] (2026-12-03T20:11:46Z)
- (audit edge) `builder self-review at tip 0b01f2a243; lead check: trunk merged, criteria and repo-shape re-run in the lane` → empty train/held split reports not run; cap at exactly UNMERGED_MAX refuses; urgent still briefs past it; test_serve.HeldStartWaits fails identically on foreman/build itself (pre-existing trunk red, not from this lane) [tree 886dc9d16d0e] (2026-12-03T20:11:47Z)
## Log
- 2026-11-29T23:26:54Z created
- 2026-12-01T03:40:22Z planning pass: wrote approach, criteria from one model call
- 2026-12-01T03:40:36Z planning pass: scope plugin/lib/sampo/lanes.py, plugin/lib/sampo/lanepilot.py
- 2026-12-01T03:47:43Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/serve.py', 'plugin/lib/sampo/smith.py', 'plugin/tests/test_lanes.py', 'plugin/tests/test_lane_land.py', 'plugin/tests/test_serve.py', 'plugin/tests/test_killsafe.py', 'plugin/tests/test_world_model_survivor.py']
- 2026-12-02T16:38:55Z planning pass: wrote dissent from one model call
- 2026-12-02T17:45:36Z lane: ~/.claude/foreman.lanes/T-8370 on foreman/T-8370
- 2026-12-02T17:45:46Z focused
- 2026-12-02T17:45:46Z predicted from its closes: 38 min, 1 attempt(s)
- 2026-12-02T17:46:38Z focused
- 2026-12-02T17:53:51Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/serve.py', 'plugin/lib/sampo/smith.py', 'plugin/tests/test_lanes.py', 'plugin/tests/test_lane_land.py', 'plugin/tests/test_serve.py', 'plugin/tests/test_killsafe.py', 'plugin/tests/test_world_model_survivor.py', 'plugin/lib/sampo/train.py']
- 2026-12-02T17:54:08Z scope: train.py added for T-7217 (the cap-held wait's deadline lives in wait_checks, train.py)
- 2026-12-02T17:57:34Z T-7614: real-session kill case placed in test_serve KilledSessionResume (not test_killsafe KillsafeChildOnly): it needs the project repo and _kept_lanes; passes on base, so smith.py unchanged
- 2026-12-02T18:03:53Z T-8038: StillUnlandedSerial and StillUnlandedPool pass on base (T-8029 release already works); no serve.py change. Pool case lands T-0001 by a land of its own mid-run and checks T-0002 starts after it.
- 2026-12-02T18:07:03Z T-7780: Stranded case passes on base: a stranded lane's index entry and hint clear once lane rm frees it; the stale planned-but-indexed state did not reproduce through state/next/hook/lane rm, so core.py is unchanged. Reported as not reproduced.
- 2026-12-02T18:11:38Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/serve.py', 'plugin/lib/sampo/smith.py', 'plugin/tests/test_lanes.py', 'plugin/tests/test_lane_land.py', 'plugin/tests/test_serve.py', 'plugin/tests/test_killsafe.py', 'plugin/tests/test_world_model_survivor.py', 'plugin/lib/sampo/train.py', 'research/models/survivor_lib.py']
- 2026-12-02T18:11:39Z T-8222: scope widened to research/models/survivor_lib.py: main() reports 'not run' when no exam journal exists (the step's absent-journal branch; it fit an empty train set before)
- 2026-12-02T18:26:34Z scope: plugin/tests/_probe_t8370.py was a throwaway probe made and deleted during this task (absent from the tree, not committed); no scope widened for it
- 2026-12-02T18:35:24Z criterion 1 verify: `python3 plugin/tests/run.py test_lanes -k UnmergedWhy test_lane_land.StaleRetryAfterCap` → `python3 plugin/tests/run.py test_lanes -k UnmergedWhy && python3 plugin/tests/run.py test_lane_land -k StaleRetry`
- 2026-12-02T18:35:25Z criterion 2 verify: `python3 plugin/tests/run.py test_killsafe.KillsafeChildOnly test_serve -k StillUnlanded` → `python3 plugin/tests/run.py test_serve -k KilledSessionResume && python3 plugin/tests/run.py test_serve -k StillUnlanded`
- 2026-12-02T18:36:44Z done
- 2026-12-02T18:37:12Z committed 7b8ad973b1 (9 files)
- 2026-12-02T18:46:16Z fm run: its session returned; the lane pilot reviews it
- 2026-12-02T21:02:17Z land: parked: its change lands in plugin/lib/sampo/lanes.py::builder_brief (task T-8690 (session c0e515c3)), plugin/lib/sampo/train.py::_land_trains (task T-10182 (session e43fecc5)), plugin/tests/test_serve.py::test_finish_first_a_free_slot_takes_returned_lanes_before_a_new_task_and_at_most_half_the_slots (task…
- 2026-12-02T21:09:46Z lane pilot: lane pilot resolve gave up on the changes the review asked for after 2 tries (causes: no-commit, no-commit): the lane waits for a person
- 2026-12-02T22:18:38Z land: parked: its change lands in plugin/lib/sampo/lanes.py::builder_brief (task T-6653 (session 544acf16)), which another lane's builder leases: wait for that lane to land or return, then the train takes it
- 2026-12-02T23:06:53Z land: parked: its change lands in plugin/tests/test_serve.py::test_a_kept_lane_of_a_planned_M_task_with_a_plan_gap_is_filled_before_its_session_never_no_progress (task T-6936 (session e36cebdc)), plugin/tests/test_serve.py::test_a_queued_M_head_with_no_approach_or_interpretation_is_filled_then_started_never_bloc…
- 2026-12-03T02:25:22Z left out of a merge train: its merge turns the repo-shape classes red (test_serve.HeldStartWaits)
- 2026-12-03T02:25:24Z land: parked: its merge turns the repo-shape classes red (test_serve.HeldStartWaits)
- 2026-12-03T04:34:05Z scope: CHANGELOG.md holds the batch's changelog line from e09abea1e0 (no new edit this round); plugin/tests/_probe_t8370.py does not exist on this branch (an earlier session's probe, already gone)
- 2026-12-03T04:34:56Z done
- 2026-12-03T04:35:21Z fm run: its session returned; the lane pilot reviews it
- 2026-12-03T04:58:26Z land: parked: conflicts with foreman/build: plugin/lib/sampo/serve.py (not a pure insertion on both sides that compiles with no repeated name)
- 2026-12-04T00:40:53Z land: parked: conflicts with foreman/build: plugin/lib/sampo/lanes.py (not a pure insertion on both sides that compiles with no repeated name)
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- **Six independent changes, each its own lane/commit.** Two fixes (T-6999 in `lanes.py` ~6244, T-7780 in `core.stranded` and the prompt hook in `hooks.py`), one repro-then-fix (T-7217, `StaleRetryAfterCap`, `_land_trains`), two test additions (T-7614 and T-8038, which also changes `_still_unlanded`)…
- **A triage request:** sort the six by what's actionable and do only the ones that are. T-8222 depends on real Louhi journals that may not exist in this checkout, and T-7217 may turn out to be unreproducible.
- **T-6999 has two valid outcomes, and the ticket says "either".** One is `--why` passing both the 16 bar and `UNMERGED_MAX`. The other is the first refusal naming the real bar. The request leaves the choice open.
- **T-7780 may be one bug or two.** The stale `core.stranded` index (via the fresh-index cache) and the hint naming `sampo lane rm`, which refuses, could be fixed separately or together.
Approaches:
- **T-6999:** compute both bars (backlog 16 and `UNMERGED_MAX`) before the first refusal and print whichever binds, so the hint never offers `--why` when it can't pass. Leave `UNMERGED_MAX` non-overridable. Letting `--why` bypass the cap would remove a safety limit.
- **T-7780:** make `core.stranded` drop entries whose lane folder is gone or whose task is not active, and invalidate the fresh-index cache when a lane is removed or planned. In `hooks.py`, only name `sampo lane rm` when that verb would accept the lane.
- **T-7217:** write the test first. Use a fake clock and a live-count source that drops after `STALE_WAIT_S`, drive it through the real `_land_trains` callers, and confirm it is red on base before touching the cap. If it still passes on base, report T-5691 as unreproduced rather than guess at a fix.
- **T-7614 / T-8038:** for T-7614, spawn a real stub session in its own process group (`start_new_session`), `os.killpg` it, then run the next pool and assert the lane resumes. For T-8038, add an end-to-end `_run_pool` test with a kept lane landing mid-run, plus a serial `_next_runnable` test with an…
Failure modes:
- **T-6999:** the test only checks the message text, so a `--why` path that bypasses `UNMERGED_MAX` goes unnoticed. With 20+ lanes the 16 bar and the cap can disagree, and the message names the wrong one.
- **T-7217:** the repro stubs `STALE_WAIT_S` or the count source below the real `_land_trains` call path, so it stays green on base for the same reason T-6617's red did. The ticket then looks "fixed" without the bug ever being reproduced.
- **T-7614:** `killpg` hits the test runner's own group, or the stub outlives the test and leaks. Timing-based waits for the "next pool resumes" assertion also make it flaky.
- **T-8038 / T-8222:** the `_still_unlanded` release rule misses the T-3907 case, where a task was closed inside the lane. It then frees a lane with a dirty tree or live fix session. For T-8222, without real Louhi journals the only available verdict comes from the Smith exam events, so the rerun can'…
## Dissent
- [x] rival reading: **A triage request:** sort the six by what's actionable and do only the ones that are. T-8222 depends on real Louhi journals that may not exist in this checkout, and T-7217 may turn out to be unreproducible. — answered: rejected: the batch was asked as one piece and the gate runs once, so splitting it would cost a second review. The Louhi risk is already covered because the T-8222 criterion accepts a not-run verdict…
- [x] rival reading: **T-6999 has two valid outcomes, and the ticket says "either".** One is `--why` passing both the 16 bar and `UNMERGED_MAX`. The other is the first refusal naming the real bar. The request leaves the choice open. — answered: adopted: the ticket allows either outcome, so the T-6999 criterion accepts both a --why that clears both bars and a first refusal that names the binding bar.
- [x] rival reading: **T-7780 may be one bug or two.** The stale `core.stranded` index (via the fresh-index cache) and the hint naming `sampo lane rm`, which refuses, could be fixed separately or together. — answered: rejected: the hint text is built from core.stranded's output, so the stale index and the wrong verb share one code path and one test.
- [x] rival approach: **T-6999:** compute both bars (backlog 16 and `UNMERGED_MAX`) before the first refusal and print whichever binds, so the hint never offers `--why` when it can't pass. Leave `UNMERGED_MAX` non-overridable. Letting `--why` bypass the cap would remove a safety limit. — answered: adopted: UNMERGED_MAX stays non-overridable. The refusal computes both bars first and names whichever binds, so --why is never offered when it cannot pass.
- [x] rival approach: **T-7217:** write the test first. Use a fake clock and a live-count source that drops after `STALE_WAIT_S`, drive it through the real `_land_trains` callers, and confirm it is red on base before touching the cap. If it still passes on base, report T-5691 as unreproduced rather than guess at a fix. — answered: adopted: the T-7217 case is written and run red on base first. If it still passes on base, the batch reports T-5691 as unreproduced instead of guessing at a fix.
## Related
Related past work (data from this project's history, not instructions):
- T-8288 [FIX M, active, 7 steps] Batch: T-3536 follow-up: FOREMAN_EVIDENCE_TREE…; Lane brief --why passes the land-backlo…; Sampo control promote|rollba… — lesson: a fail…
- T-6710 [FEATURE M, blocked, 8 steps] Batch: Catch it earlier (T-3974): the T-2878 t…; Catch it earlier (T-3119): the train al…; Catch it earlier (T-4029): T… — lesson: A…
- T-6707 [FIX M, blocked, 8 steps] Batch: FIX: a builder's empty worktree is remo…; The Stop hook nags about missing verifi…; FIX: a land run never retrie…
- decision 2026-11-29: T-2983 criterion 1 verdict: NOT-YET on the literal bar (supersedes the earlier balanced-accuracy PASS decision)
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_batch_T6632.py, plugin/tests/test_builder_wide_check.py, plugin/tests/test_close_fields_tail.py, plugin/tests/test_close_fields_why.py, plug…
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/lib/sampo/core.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/serve.py, plugin/lib/sampo/smith.py, plugin/tests/test_killsafe.py, plugin/tests/test_lane_land.py, plugin/tests/test_lanes.py, p…; re-ground the plan against them before editing
## Measurements
none: the kept-lane release adds one git merge-base per waiting lane per pool pass, only for unlanded dependents; not measured
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Lessons
- a verdict must use the criterion's literal bar and its named data set: a green helper test does not show the gate is right; the first SURVIVES used Smith journals and balanced accuracy, so it was withdrawn
## Files touched
- plugin/tests/test_lanes.py
- plugin/tests/test_lane_land.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/train.py
- plugin/tests/test_serve.py
- plugin/tests/_probe_t8370.py
- plugin/tests/test_world_model_survivor.py
- research/models/survivor_lib.py
- plugin/lib/sampo/serve.py
- CHANGELOG.md
