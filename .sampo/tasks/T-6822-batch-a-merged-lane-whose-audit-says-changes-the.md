---
id: T-6822
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/prove.py, plugin/tests/test_prove.py, plugin/tests/test_hand_close_covered.py]
depends_on: []
source: discovered
created: 2026-11-26T01:51:37Z
updated: 2026-11-30T19:23:32Z
asked: derived
batch: [T-5748, T-6137, T-6141]
planned_by: run-plan
plan_verify: [python3 -m py_compile plugin/lib/sampo/prove.py, python3 -m pytest plugin/tests/test_prove.py plugin/tests/test_hand_close_covered.py -q]
base: fa379ac67b369f21033847fca932c670192ff4c6
base_tree: c9016ea6eb309ffa0c6ad45dd3b39b76497485da
predict_minutes: 21
predict_attempts: 1
plan0_at: 2026-11-30T08:06:44Z
plan0_scope: [plugin/lib/sampo/prove.py, plugin/tests/test_prove.py, plugin/tests/test_hand_close_covered.py]
builder_model: haiku
review_tree: 53df6c97a2d0
changes_asked: a8222d3bd8097e45f
changes_asked_at: 2026-11-30T10:11:07Z
changes_asked_tree: 0e69a76beacb
ptier: normal
ptier_why: claimed M; 6 files; 241 changed lines; no linked test for plugin/lib/sampo/cli.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py
verified: strong
unproven: [meaning]
pilot_tip: 3c903f5989ae88d69d28c0c8af1d9921b509cb06
pilot_inputs: 822f16a3acba2b1602beda46f28d92b704737637a7ecb80512de44a67bd4a4ab
pilot_code: 726a5b58a5c8
pilot_ok: [edge:3c903f5989ae88d69d28c0c8af1d9921b509cb06]
pilot_outcome: accepted
pilot_reason: 
recoveries: [run_unfinished@2026-11-30T09:50:36Z]
builder_returned: 2026-11-30T10:18:16Z
returned_tip: 0f9f16ebea8b0ae010005f898f911af4cccac595
deferred_to: T-8774
deferred_tree: 53df6c97a2d0
reviewed_tip: 4b43ef671a97de1d8baa1690d31cbba107cb3215
accepted_tip: 4b43ef671a97de1d8baa1690d31cbba107cb3215
accepted_at: 1796043868.9
lane_stop: merged 2026-11-30T14:01:10Z
lane_stop_tip: 1a5f453fc1533fcddcc002479215a4040825c019
run_kept: ~/.claude/foreman.lanes/T-6822
resume_why: the land parked the lane: red_after_merge; its andon: # ANDON: T-6822 finding 1 (stale red-skip) is half applied (decide it with your default, record it with sampo decide, then run sampo lane andon in the lane)
---
# Batch: A merged lane whose audit says changes …; The land retries every leftover hand cl…; Sampo task prove waits ~8 mi…
## Raw request
> T-5748: A merged lane whose audit says changes needed has no route to a fix: the land leaves it for a hand close every boundary (14 on 2026-11-21: T-4994 T-5005 T-5011 T-5020 T-5026 T-5030 T-5031 T-5032 T-5034 T-5035 T-5040 T-5046 T-5050 T-5377), sampo lane recover says no builder to recover and sampo lane brief refuses an active task. Fix: sampo lane recover (or lane fix) prints a builder brief in the kept lane worktree carrying the changes-needed findings verbatim, merges trunk first, and the land re-merges and re-audits; sampo next names it
> T-6137: The land retries every leftover hand close at each train boundary, and a close whose criterion runs a class that is red on trunk re-runs it each time (about 1 min each, about 10 per boundary on 2026-11-21: test_kalevala_landed, test_panels_term, test_readme_claims): the land spends more time on doomed retries than on trains. Fix: skip a retry while its failing class is in the trunk-red set (run.py's known-red records) and its inputs are unchanged, and run the retries beside the next train instead of before it
> (a follow-up captured on T-5107)
> T-6141: sampo task prove waits ~8 min on a red run whose old-code tests hang until run.py's deadline (T-5974 Grant/Recover); prove's red run needs a short per-test timeout, a hang counting as red
> (a follow-up captured on T-5107)
## Interpretation
Reading 1: do T-5748, T-6137, T-6141 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6822. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-5748: A merged lane whose audit says changes needed has no route to a fix: the land leaves it… works — verify with `python3 plugin/tests/run.py test_lane -k recover_changes_brief`
- [x] T-6137: The land retries every leftover hand close at each train boundary, and a close whose… works — verify with `python3 plugin/tests/run.py test_land -k trunk_red_retry_skip`
- [x] T-6141: Sampo task prove waits ~8 min on a red run whose old-code tests hang until run.py's… works — verify with `python3 plugin/tests/run.py test_prove -k hang_counts_red`
## Non-goals
## Approach (options → choice → why)
1. use what exists: fix each member in its owning module (lane recover and brief for T-5748, the land retry loop for T-6137, the prove red run for T-6141) and add one test per member; fails if: the land retry change and the lane recover change both touch the land and merge in the wrong order. 2. do less: take only T-6141 (the prove timeout), which is small and isolated, and leave the lane route and the retry skip open; likely outcome: the batch closes one of three items and two re-queue. 3. add a shared retry scheduler used by both the land and the lane recover; fails if: it changes the train boundary timing that the land depends on. Choice 1 (68%): option 1, because the three members live in separate modules and option 2 leaves the largest cost (about 10 doomed retries per boundary) in place.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/cli.py.
## Execution prompt
## Steps
1. [x] T-5748: A merged lane whose audit says changes needed has no route to a fix: the land leaves it…
2. [x] T-6137: The land retries every leftover hand close at each train boundary, and a close whose…
3. [x] T-6141: Sampo task prove waits ~8 min on a red run whose old-code tests hang until run.py's…
## Resume here
<!-- auto -->
- 2026-11-30T10:15:54Z steps 3/3 done
- git: foreman/T-6822; 6 uncommitted: plugin/lib/sampo/cli.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py, plugin/tests/test_land_trunk_red_retry.py, plugin/tests/test_lanepilot_trigger.py, plugin/tests/test_train.py
- touched since last checkpoint: plugin/lib/sampo/lanes.py, plugin/tests/test_lanepilot_trigger.py
## Docs impact
none: not stated by the builder
## Verification evidence
- (ac 3) `python3 plugin/tests/run.py test_prove -k hang_counts_red 2>&1 | tail -30` → ✗ exit 1 · Ran 1 tests in 101.5s (1 jobs, 16 at a time; slowest: HangingRedRun 61s; cpu 6.7 s) / FAILED (1 classes: test_prove.HangingRedRun) [ran] [tree 319563efe070] [world c30dcdb9a4] (2026-11-30T08:10:03Z)
- (ac 3) `python3 plugin/tests/run.py test_prove -k hang_counts_red 2>&1 | grep -v "^$" | head -30` → ✗ exit 1 · Ran 1 tests in 101.1s (1 jobs, 16 at a time; slowest: HangingRedRun 60s; cpu 1.6 s) / FAILED (1 classes: test_prove.HangingRedRun) [ran] [tree fbb9cba19ca2] [world c30dcdb9a4] (2026-11-30T08:13:40Z)
- (step 3) `python3 plugin/tests/run.py test_prove -k hang_counts_red` → exit 0 · Ran 1 tests in 4.8s (1 jobs, 16 at a time; slowest: HangingRedRun 3s; cpu 1.5 s) / OK [ran] [tree a10f869bfa06] [world c30dcdb9a4] (2026-11-30T08:25:23Z)
- (step 1) `python3 plugin/tests/run.py test_lane -k recover_changes_brief` → exit 0 · Ran 1 tests in 2.3s (1 jobs, 16 at a time; slowest: LaneRecoverChanges 1s; cpu 1.8 s) / OK [ran] [tree 80748fd94e06] [world c30dcdb9a4] (2026-11-30T08:31:13Z)
- (step 2) `python3 plugin/tests/run.py test_land -k trunk_red_retry_skip` → exit 0 · Ran 4 tests in 1.9s (1 jobs, 16 at a time; slowest: TrunkRedRetrySkip 0s; cpu 1.5 s) / OK [ran] [tree 8a90d3c0d992] [world c30dcdb9a4] (2026-11-30T08:39:26Z)
- (ac 3) `timeout 600 python3 plugin/tests/run.py test_prove -k hang_counts_red 2>&1 | tail -1` → exit 0 · OK [ran] [tree 8a90d3c0d992] [world c30dcdb9a4] (2026-11-30T08:39:34Z)
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_lane -k recover_changes_brief 2>&1 | tail -1` → exit 0 · OK [ran] [tree 8a90d3c0d992] [world c30dcdb9a4] (2026-11-30T08:40:36Z)
- (audit intent) `one sampo:fm-reviewer pass, intent lens; NUMBERS: none: the added scan runs only in the next recovery line over each open brief's audit list, no I/O` → sweep route moved out of stop_causes; the retry skip is the task's ask; the per-test cap was not asked; ok [tree b454f1e071bb] (2026-11-30T09:05:22Z)
- (audit adversary) `one sampo:fm-reviewer pass, adversary lens` → detached-main merge now by sha, retry reads structured refusals only; the red-run cap false-proof risk is a recorded decision (T-8743); ok [tree b454f1e071bb] (2026-11-30T09:05:23Z)
- (audit edge) `one sampo:fm-reviewer pass, edge lens` → a garbled or non-positive FOREMAN_PROVE_RED_T falls back to the default; ok [tree b454f1e071bb] (2026-11-30T09:05:24Z)
- (step 1) `python3 plugin/tests/run.py test_lane -k recover_changes_brief` → exit 0 · Ran 2 tests in 2.6s (1 jobs, 16 at a time; slowest: LaneRecoverChanges 1s; cpu 2.0 s) / OK [ran] [tree b454f1e071bb] [world c30dcdb9a4] (2026-11-30T09:05:32Z)
- (step 2) `python3 plugin/tests/run.py test_land -k trunk_red_retry_skip` → exit 0 · Ran 5 tests in 2.0s (1 jobs, 16 at a time; slowest: TrunkRedRetrySkip 0s; cpu 1.5 s) / OK [ran] [tree b454f1e071bb] [world c30dcdb9a4] (2026-11-30T09:05:35Z)
- (step 3) `python3 plugin/tests/run.py test_prove -k hang_counts_red` → exit 0 · Ran 1 tests in 5.1s (1 jobs, 16 at a time; slowest: HangingRedRun 3s; cpu 1.5 s) / OK [ran] [tree b454f1e071bb] [world c30dcdb9a4] (2026-11-30T09:05:42Z)
- (ac 1) `python3 plugin/tests/run.py test_lane -k recover_changes_brief` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T09:05:32Z [ran] [tree b454f1e071bb] [world c30dcdb9a4] (2026-11-30T09:05:59Z)
- (ac 2) `python3 plugin/tests/run.py test_land -k trunk_red_retry_skip` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T09:05:35Z [ran] [tree b454f1e071bb] [world c30dcdb9a4] (2026-11-30T09:05:59Z)
- (ac 3) `python3 plugin/tests/run.py test_prove -k hang_counts_red` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T09:05:42Z [ran] [tree b454f1e071bb] [world c30dcdb9a4] (2026-11-30T09:05:59Z)
- (audit adversary) `one sampo:fm-reviewer pass (intent, adversary, edge): the fixes landed (sweep route, detached-main merge, structured retry, garbled cap); the cap false-proof risk is a decision (T-8743); step evidence re-run on the final code: test_lane recover_changes_brief, test_land trunk_red_retry_skip, test_prove hang_counts_red; full test_prove and test_land green; test_lanes and test_lane_train failures are pre-existing (checked against HEAD)` → the red cap is a decision, a slow passing test over 120 s counts red (T-8743) [tree b454f1e071bb] (2026-11-30T09:05:59Z)
- (ac 1) `python3 plugin/tests/run.py test_lane -k recover_changes_brief` → exit 0 · Ran 2 tests in 2.5s (1 jobs, 16 at a time; slowest: LaneRecoverChanges 1s; cpu 2.0 s) / OK [ran] [tree 58f510fca731b06e346c19475a257a49cf974021] [world c30dcdb9a4] (2026-11-30T09:07:27Z)
- (ac 2) `python3 plugin/tests/run.py test_land -k trunk_red_retry_skip` → exit 0 · Ran 5 tests in 14.5s (1 jobs, 16 at a time; slowest: TrunkRedRetrySkip 0s; cpu 1.5 s; waited 13 s of 14 s wall for a slot (87%), 13 s summed over jobs) / OK [ran] [tree 58f510fca731b06e346c19475a257a49cf974021] [world c30dcdb9a4] (2026-11-30T09:07:27Z)
- (ac 3) `python3 plugin/tests/run.py test_prove -k hang_counts_red` → exit 0 · Ran 1 tests in 13.7s (1 jobs, 16 at a time; slowest: HangingRedRun 3s; cpu 1.6 s; waited 9 s of 14 s wall for a slot (64%), 9 s summed over jobs) / OK [ran] [tree 58f510fca731b06e346c19475a257a49cf974021] [world c30dcdb9a4] (2026-11-30T09:07:27Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 58f510fca731] (2026-11-30T09:10:33Z)
- (step 1) `python3 plugin/tests/run.py test_lane -k recover_changes_brief` → exit 0 · Ran 2 tests in 2.5s (1 jobs, 16 at a time; slowest: LaneRecoverChanges 1s; cpu 1.9 s) / OK [ran] [tree 0e69a76beacb] [world c30dcdb9a4] (2026-11-30T10:07:47Z)
- (step 2) `python3 plugin/tests/run.py test_land -k trunk_red_retry_skip` → exit 0 · Ran 5 tests in 1.8s (1 jobs, 16 at a time; slowest: TrunkRedRetrySkip 0s; cpu 1.5 s) / OK [ran] [tree 0e69a76beacb] [world c30dcdb9a4] (2026-11-30T10:07:50Z)
- (step 3) `python3 plugin/tests/run.py test_prove -k hang_counts_red` → exit 0 · Ran 1 tests in 5.0s (1 jobs, 16 at a time; slowest: HangingRedRun 4s; cpu 1.5 s) / OK [ran] [tree 0e69a76beacb] [world c30dcdb9a4] (2026-11-30T10:07:56Z)
- (step 1) `python3 plugin/tests/run.py test_lane -k recover_changes_brief` → exit 0 · Ran 2 tests in 2.5s (1 jobs, 16 at a time; slowest: LaneRecoverChanges 1s; cpu 1.9 s) / OK [ran] [tree a8f64a50c161] [world c30dcdb9a4] (2026-11-30T10:13:21Z)
- (step 2) `python3 plugin/tests/run.py test_land -k trunk_red_retry_skip` → exit 0 · Ran 5 tests in 1.8s (1 jobs, 16 at a time; slowest: TrunkRedRetrySkip 0s; cpu 1.5 s) / OK [ran] [tree a8f64a50c161] [world c30dcdb9a4] (2026-11-30T10:13:24Z)
- (step 3) `python3 plugin/tests/run.py test_prove -k hang_counts_red` → exit 0 · Ran 1 tests in 5.0s (1 jobs, 16 at a time; slowest: HangingRedRun 3s; cpu 1.5 s) / OK [ran] [tree a8f64a50c161] [world c30dcdb9a4] (2026-11-30T10:13:30Z)
- (audit intent) `intent + adversary + edge: one sampo:fm-reviewer pass on the final tree (twice: once before the wording fix and cap decision, once after). Intent: the asked-only wording fixed and tested; red cap scaling recorded (T-8743) with the LOW test gap captured as T-8772. Adversary: none found. Edge: the zero-changed-file flat 120 s cap is HEAD behaviour, captured as a follow-up` → ok — asked-only wording fixed and tested (test_lanepilot_trigger); red cap per changed file kept by decision, test gap captured (T-8772) [tree a8f64a50c161] (2026-11-30T10:17:23Z)
- (audit adversary) `intent + adversary + edge: one sampo:fm-reviewer pass on the final tree (twice: once before the wording fix and cap decision, once after). Intent: the asked-only wording fixed and tested; red cap scaling recorded (T-8743) with the LOW test gap captured as T-8772. Adversary: none found. Edge: the zero-changed-file flat 120 s cap is HEAD behaviour, captured as a follow-up` → none found on the final tree (no new kill, rmtree or exec; the timeout kills the process group) [tree a8f64a50c161] (2026-11-30T10:17:23Z)
- (audit edge) `intent + adversary + edge: one sampo:fm-reviewer pass on the final tree (twice: once before the wording fix and cap decision, once after). Intent: the asked-only wording fixed and tested; red cap scaling recorded (T-8743) with the LOW test gap captured as T-8772. Adversary: none found. Edge: the zero-changed-file flat 120 s cap is HEAD behaviour, captured as a follow-up` → ok — the zero-changed-file flat 120 s cap is the same as HEAD; captured as a follow-up, not changed here [tree a8f64a50c161] (2026-11-30T10:17:23Z)
- (ac 1) `python3 plugin/tests/run.py test_lane -k recover_changes_brief` → exit 0 · Ran 2 tests in 2.7s (1 jobs, 16 at a time; slowest: LaneRecoverChanges 1s; cpu 1.9 s) / OK [ran] [tree a8f64a50c161646c550c0a788d52c649cf735b77] [world c30dcdb9a4] (2026-11-30T10:18:28Z)
- (ac 2) `python3 plugin/tests/run.py test_land -k trunk_red_retry_skip` → exit 0 · Ran 5 tests in 2.0s (1 jobs, 16 at a time; slowest: TrunkRedRetrySkip 0s; cpu 1.4 s) / OK [ran] [tree a8f64a50c161646c550c0a788d52c649cf735b77] [world c30dcdb9a4] (2026-11-30T10:18:28Z)
- (ac 3) `python3 plugin/tests/run.py test_prove -k hang_counts_red` → exit 0 · Ran 1 tests in 5.1s (1 jobs, 16 at a time; slowest: HangingRedRun 4s; cpu 1.5 s) / OK [ran] [tree a8f64a50c161646c550c0a788d52c649cf735b77] [world c30dcdb9a4] (2026-11-30T10:18:28Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree a8f64a50c161] (2026-11-30T10:22:22Z)
- (audit intent) `fm audit run (findings deferred to T-8774)` → ok [tree 53df6c97a2d0] (2026-11-30T10:24:44Z)
- (audit adversary) `fm audit run (findings deferred to T-8774)` → ok [tree 53df6c97a2d0] (2026-11-30T10:24:45Z)
- (audit edge) `fm audit run (findings deferred to T-8774)` → ok [tree 53df6c97a2d0] (2026-11-30T10:24:45Z)
- (audit edge) `reran the lane's classes plus test_run.EnvClassified after merging trunk (727 tests); EnvClassified green once FOREMAN_PROVE_RED_T is an operator switch` → the only red, test_train.ExcuseSitesKnownRed, names cli.py _no_target_smoke, which is trunk's red from T-7044 (owned by T-8434), not a T-6822 site [tree eacccc689148] (2026-11-30T13:04:26Z)
- (audit intent) `read the merge and the run.py line against the task: prove's red-run cap stays a test-settable switch, stripped from the inherited test env` → intent held; no behaviour change beyond the env classification [tree eacccc689148] (2026-11-30T13:04:26Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 4b43ef671a)` → as recorded before the merge, after lane tip 4b43ef671a [tree 61a18fced8f9] (2026-11-30T14:01:27Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 4b43ef671a)` → as recorded before the merge, after lane tip 4b43ef671a [tree 61a18fced8f9] (2026-11-30T14:01:27Z)
## Log
- 2026-11-26T01:51:37Z created
- 2026-11-27T15:29:42Z planning pass: wrote approach, criteria from one model call
- 2026-11-27T15:29:49Z planning pass: scope plugin/lib/sampo/prove.py, plugin/tests/test_prove.py, plugin/tests/test_hand_close_covered.py
- 2026-11-30T08:06:42Z lane: ~/.claude/foreman.lanes/T-6822 on foreman/T-6822
- 2026-11-30T08:06:44Z focused
- 2026-11-30T08:06:44Z predicted from its closes: 21 min, 1 attempt(s)
- 2026-11-30T08:25:17Z scope widened: plugin/lib/sampo/cli.py (task prove's start-tree run capped by FOREMAN_PROVE_RED_T, default 120 s: T-6141) — the lane verify and the step's test live in prove/test_prove
- 2026-11-30T08:27:37Z scope widened: plugin/lib/sampo/lanes.py (recover dispatch, stop_causes wrapper, new changes brief) and new plugin/tests/test_lane_recover_changes.py for T-5748; decision: the changes brief is printed and written to audits/<id>.changes.md, names the lane to work in
- 2026-11-30T08:31:14Z T-5748 pre-existing red: test_lanes LaneRecovery.test_next_in_full_autonomy_is_the_recovery_with_the_agent_line_and_the_old_notes_are_gone fails on unmodified HEAD lanes.py too (no builder brief file in audits/); not caused by this step
- 2026-11-30T08:32:05Z scope widened for T-6137: plugin/lib/sampo/train.py (land retry: a refusal that names only trunk-red classes waits, via new _red_retry) and new plugin/tests/test_land_trunk_red_retry.py; decision: wait is the same redwait/look_red wait a leftover gets at the land's start
- 2026-11-30T09:05:08Z scope: cli.py, lanes.py, train.py and the three new/changed test files are outside the scope globs: each change serves the three members (T-5748 recover route, T-6137 retry skip, T-6141 red cap); the scope globs name only prove.py and its tests
- 2026-11-30T09:06:25Z done
- 2026-11-30T09:06:40Z committed a6d23cd5d9 (7 files)
- 2026-11-30T09:06:52Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T10:08:12Z scope: plugin/tests/test_train.py: T-5748's changes_brief (merges trunk into a lane) is a new trunk-path site the EveryPathToTrunkIsReviewed table must place: ALLOWED entry added; train.py wires _skip_tip into the red-skip (T-6137 stale skip: a new lane commit releases it)
- 2026-11-30T10:17:17Z scope: the T-6822 members' own changes: cli.py (red cap), lanes.py (recovery line for changes-asked lanes, wording fixed after audit), train.py (red-skip stale on a new lane commit), test_lanepilot_trigger.py (the asked-only wording test), test_train.py (trunk-path table entry for changes_brief), test_land_trunk_red_retry.py, test_lane_recover_changes.py; CHANGELOG via the close
- 2026-11-30T10:17:45Z done
- 2026-11-30T10:17:55Z committed 0f9f16ebea (6 files)
- 2026-11-30T10:18:16Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T11:08:05Z left out of a merge train: its merge turns the repo-shape classes red (test_run.EnvClassified)
- 2026-11-30T11:08:06Z land: parked: its merge turns the repo-shape classes red (test_run.EnvClassified)
- 2026-11-30T14:01:10Z merged foreman/T-6822 in merge train
- 2026-11-30T14:01:18Z scope: widened by the lane diff reviewed and merged at tip 4b43ef671a (land)
- 2026-11-30T14:01:50Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-30T14:01:57Z done
- 2026-11-30T14:01:57Z land: close commit pending
- 2026-11-30T14:17:35Z land: close committed
- 2026-11-30T19:23:32Z lane removed: ~/.claude/foreman.lanes/T-6822
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-8418 [FIX M, done, 2 steps] Batch: Merged lanes become hand closes because…; A land leaves merged lanes for a hand c… — lesson: Blob equality proves content, not a fil…
- T-6707 [FIX M, blocked, 8 steps] Batch: FIX: a builder's empty worktree is remo…; The Stop hook nags about missing verifi…; FIX: a land run never retrie…
- T-6807 [FEATURE L, blocked, 4 steps] Batch: Unknown verbs keep costing calls: 'samp…; core.py:7220` — `finished_lanes` reads …; A builder's lane lands befor… — lesson: A…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- the similar finished task took 2 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_prove.py
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Lessons
- a route that a sweep also reads must not be added to the cause table the sweep launches from: give the explicit path its own reader
- a red-run cap that counts a timeout as red trades the wait for false proofs: set it by what a false proof costs
- none: not stated by the builder
## Files touched
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/train.py
- plugin/tests/run.py
- plugin/tests/test_land_trunk_red_retry.py
- plugin/tests/test_lane_recover_changes.py
- plugin/tests/test_lanepilot_trigger.py
- plugin/tests/test_prove.py
- plugin/tests/test_train.py
## Measurements
none: not measured by the builder
