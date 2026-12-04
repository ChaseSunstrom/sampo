---
id: T-7908
type: FIX
tier: M
status: active
priority: urgent
scope: [plugin/lib/sampo/kalevala_landed.py, plugin/lib/sampo/docs.py, plugin/tests/test_kalevala_landed.py, plugin/lib/sampo/train.py, plugin/tests/test_close_fields_trailer.py, plugin/tests/test_lanes.py]
depends_on: [T-7957]
source: discovered
created: 2026-11-29T07:44:55Z
updated: 2026-12-04T00:40:11Z
asked: derived
plan_verify: [python3 -m pytest plugin/tests/test_kalevala_landed.py -q, python3 -m pytest plugin/tests/test_hand_close_covered.py -q, python3 -m pytest plugin/tests/test_docs.py -q]
base: edfdf46c8314fb0fd09d10b4fb57d0263822e213
base_tree: e7c9c1531afd618580bcf1a82cb45749b7ac1752
lane_branch: worktree-wf_ac946b66-dcf-76
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-29T11:59:44Z
plan0_scope: [plugin/lib/sampo/kalevala_landed.py, plugin/lib/sampo/docs.py, plugin/tests/test_kalevala_landed.py]
builder_model: haiku
review_tree: d63cf5b58d90
changes_asked: a2a5c0f2dddbd5938
changes_asked_at: 2026-11-29T12:38:26Z
changes_asked_tree: 1f75816322d6
run_kept: ~/.claude/foreman.lanes/T-7908
pilot_for: tip:4171d274575ffca551375ba3001276148b379af0
deferred_to: T-9113
deferred_tree: d63cf5b58d90
reviewed_tip: 37b4418297aae69d4c87d81e4c0f2a79e0127481
ptier: risky
ptier_why: sensitive: plugin/lib/fmguard.py, plugin/tests/fixtures/harness_guard.py, plugin/tests/test_guard.py, 4 left out; hook, guard, schema or migration path: plugin/lib/fmguard.py, plugin/tests/fixtures/harness_guard.py, plugin/tests/test_guard.py, 2 left out
accepted_tip: 37b4418297aae69d4c87d81e4c0f2a79e0127481
accepted_at: 1796311243.5
pilot_outcome: accepted
pilot_reason: 
pilot_done_for: tip:4171d274575ffca551375ba3001276148b379af0
pilot_done_tip: 4171d274575ffca551375ba3001276148b379af0
pilot_done_at: 2026-11-30T22:32:02Z
parked_tip: 8dd1276fcfb74843b0ffc9f004263727aef19cc4
parked_for: T-9768
lane_born: 2026-12-03T05:35:10Z
builder: 2026-12-04T00:27:44Z
builder_proc: archbox-hardened|pid:[4026531836]|4374|1448734
lane: ~/.claude/foreman/.claude/worktrees/wf_ac946b66-dcf-76
lane_started: 2026-12-04T00:28:22Z
---
# Every land leaves 10+ hand closes for missing --docs/--lesson/--why-not-caught (19 at…
## Raw request
> FIX: every land leaves 10+ hand closes for missing --docs/--lesson/--why-not-caught (19 at 01:38 2026-11-29): the land should draft those close fields from the lane's diff and builder report with the reused Haiku card writer, through the same close gates, instead of leaving them for the lead
## Interpretation
Reading 1: the land's close step should fill a merged lane's missing close fields (--docs, --lesson, --why-not-caught) itself, drafted from the lane's merged diff and its builder report, so the 10+ hand closes each land leaves (19 at 01:38 2026-11-29: T-7502, T-7667, T-7835, T-7857, T-7643, T-7833, T-7797 ...) stop reaching the lead. Reading 2: builders should always write those fields in their report, and the fix belongs in the builder brief only. Both hold: the brief already asks, yet reports still arrive without them, so the land needs the fallback; the brief gets a stronger line too.
## Assumptions (confidence)
## Acceptance criteria
- [x] a merged lane whose report lacks --docs/--lesson/--why-not-caught closes inside the land with drafted fields that pass the close gates — verify with `python3 plugin/tests/run.py test_lanes -k hand_close`
- [x] a draft the gates refuse still leaves the same hand close line as before — verify with `python3 plugin/tests/run.py test_lanes -k hand_close`
- [ ] the land's other tests stay green — verify with `python3 plugin/tests/run.py test_lanes test_train`
## Non-goals
## Approach (options → choice → why)
1) do less: keep leaving them as hand closes. Likely outcome: the lead spends a turn per land and closes lag by hours; fails because the lead sleeps overnight. 2) use what exists: the reused Haiku card writer (the one that writes cards and close prep) drafts the three fields from the lane's diff, commit messages and report, and the land passes them to the same task finish call, so the same close gates judge them; a draft the gates refuse leaves the hand close as today. Likely outcome: most field-only hand closes close inside the land; fails if the drafted text is generic, so the gates' existing filler check must judge it. 3) a deterministic template from the commit trailers only. Likely outcome: no model cost; fails when commits carry no trailers, which is the common case here. Choice 2 (75%): it reuses the existing writer and gates, and keeps the hand close as the fallback.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_docsdrift.py, docs/map/ops-5.md, plugin/lib/sampo/cli.py, plugin/lib/sampo/panelterm.py, plugin/tests/test_panels_term.py.
## Execution prompt
## Steps
1. [x] Find where the land's close builds the task finish call and records 'left for a hand close' for missing close fields
2. [x] Write failing tests: field-only gap closes with drafted fields; a refused draft keeps the hand close
3. [x] Draft the missing fields with the reused Haiku card writer from the diff, commits and report; pass them to task finish
4. [ ] Run test_lanes and test_train green  <- CURRENT
## Resume here
<!-- auto -->
- 2026-11-29T12:36:13Z step 4/4: Run test_lanes and test_train green
- git: foreman/T-7908; 3 uncommitted: plugin/lib/sampo/train.py, plugin/tests/test_close_fields_trailer.py, plugin/tests/test_lanes.py
- touched since last checkpoint: plugin/tests/test_close_fields_trailer.py, plugin/lib/sampo/train.py, plugin/tests/test_lanes.py
## Docs impact
## Verification evidence
- (step 4) `python3 plugin/tests/run.py test_lanes` → exit 0 · Ran 8 tests in 26.5s (7 jobs, 16 at a time; slowest: Land 5s, SelfCheck 1s, LaneList 1s; cpu 29.0 s); 904 more green in the cache / OK [ran] [tree 515b7aae3c00] [world c30dcdb9a4] (2026-11-29T12:13:12Z)
- (step 4) `python3 plugin/tests/run.py test_train` → ✗ exit 1 · Ran 20 tests in 23.0s (10 jobs, 16 at a time; slowest: EveryPathToTrunkIsReviewed.test_the_paths_that_reach_no_trunk_stay_that_way 10s, EveryPathToTrunkIsReviewed.test_the_gated_roots_really_reach_the_review_hold 10s, EveryPathToTrunkIsReviewed.test_every_call_site_is_placed 10s; cpu 53.2 s); 388 more green in the cache / FAILED (2 classes: test_train.EveryPathToTrunkIsReviewed.test_every_call_site_is_placed, test_train.ExcuseSitesKnownRed) [ran] [tree 515b7aae3c00] [world c30dcdb9a4] (2026-11-29T12:13:36Z)
- (step 3) `python3 plugin/tests/run.py test_close_fields_trailer test_lane_land` → exit 0 · Ran 167 tests in 203.3s (135 jobs, 16 at a time; slowest: RestartClose.test_restart_close_a_new_land_queues_every_leftover_after_its_first_train_not_before_it 46s, SummaryCount.test_summary_count_equals_the_trains_lanes_when_merged_open_lanes_were_carried_in 32s, Land.test_ships_after_each_train 28s; cpu 354.9 s; waited 182 s of 203 s wall for a slot (90%), 1925 s summed over jobs; left free slots to others: a priority run 6 s of 203 s wall) / OK [ran] [tree 515b7aae3c00] [world c30dcdb9a4] (2026-11-29T12:17:03Z)
- (step 1) `grep -n 'finish' plugin/lib/sampo/train.py | head -5` → exit 0 · 2200:CLOSE_WAIT_S = 900.0  # T-4540: a hand close holds trunk across its finish (gates can run minutes): a train waits this long / 3612:    lanes to land (default: the finished ones waiting on a merge). 2026-11-14 (T-4681): a focus made during a land left [ran] [tree 515b7aae3c00] [world c30dcdb9a4] (2026-11-29T12:17:07Z)
- (step 2) `python3 plugin/tests/run.py test_close_fields_trailer -k HaikuDraftedLines` → exit 0 · Ran 12 tests in 4.0s (1 jobs, 16 at a time; slowest: HaikuDraftedLines 1s; cpu 1.5 s) / OK [ran] [tree 515b7aae3c00] [world c30dcdb9a4] (2026-11-29T12:17:12Z)
- (step 2) `python3 plugin/tests/run.py test_close_fields_trailer -k Haiku` → exit 0 · Ran 14 tests in 1.3s (1 jobs, 16 at a time; slowest: HaikuDraftedLines 0s; cpu 1.1 s) / OK [ran] [tree 22419bbf1f2b] [world c30dcdb9a4] (2026-11-29T12:51:46Z)
- (step 3) `python3 plugin/tests/run.py test_close_fields_trailer test_lane_land` → exit 0 · Ran 5 tests in 9.3s (5 jobs, 16 at a time; slowest: ShipDirectCommits.test_lane_landed_not_rejudged_a_lane_commit_under_a_merge_is_covered_too 1s, ShipDirectCommits.test_lane_landed_not_rejudged_but_pushed 1s, ShipDirectCommits.test_lane_landed_not_rejudged_but_a_direct_commit_touching_no_judged_file_runs_no_gate 1s; cpu 10.6 s); 164 more green in the cache / OK [ran] [tree 22419bbf1f2b] [world c30dcdb9a4] (2026-11-29T12:51:56Z)
- (step 4) `python3 plugin/tests/run.py test_lanes -k hand_close` → exit 0 · Ran 3 tests in 1.1s (1 jobs, 16 at a time; slowest: HandCloseDraft 0s; cpu 0.9 s) / OK [ran] [tree 22419bbf1f2b] [world c30dcdb9a4] (2026-11-29T12:51:58Z)
- (step 4) `python3 plugin/tests/run.py test_lanes` → exit 0 · Ran 7 tests in 26.3s (6 jobs, 16 at a time; slowest: SelfCheck 1s, LaneList 1s, Collect 0s; cpu 27.2 s); 937 more green in the cache / OK [ran] [tree 22419bbf1f2b] [world c30dcdb9a4] (2026-11-29T12:52:25Z)
- (step 4) `python3 plugin/tests/run.py test_train` → ✗ exit 1 · Ran 20 tests in 19.5s (14 jobs, 16 at a time; slowest: EveryPathToTrunkIsReviewed.test_every_call_site_is_placed 9s, EveryPathToTrunkIsReviewed.test_the_paths_that_reach_no_trunk_stay_that_way 9s, EveryPathToTrunkIsReviewed.test_the_gated_roots_really_reach_the_review_hold 9s; cpu 48.3 s); 388 more green in the cache / FAILED (2 classes: test_train.EveryPathToTrunkIsReviewed.test_every_call_site_is_placed, test_train.ExcuseSitesKnownRed.test_every_function_that_excuses_a_red_consults_the_lanes_own_tests_or_says_why_not) [ran] [tree 22419bbf1f2b] [world c30dcdb9a4] (2026-11-29T12:52:45Z)
- (audit intent) `fm-reviewer pass 2 read the brief against the diff` → fixed: test selector now matches (test_lanes -k hand_close, 3 tests); the AC1 path is the M-lane land test (drafted lesson and docs close inside the land); AC2 is _redrafted's refused-draft test. Open: no NUMBERS measured (see NUMBERS line). [tree 22419bbf1f2b] (2026-11-29T12:52:50Z)
- (audit adversary) `fm-reviewer pass 2, read the diff as an attacker` → fixed: lane text redacted and control characters stripped before filing; the diff is fenced as data; the git calls are guarded like the docs branch; a 60 s timeout caps one draft; prose openings (none/new/n-a/no/nothing) are refused. Decided, not changed: a drafted lesson is shared like a builder's lesson (cross-project sharing is the existing path; length capped at 300; marked drafted). [tree 22419bbf1f2b] (2026-11-29T12:52:50Z)
- (audit edge) `fm-reviewer pass 2, edge cases` → fixed: a refused draft keeps the first refusal's hand close line (_redrafted); a non-refusal result of the redraft is the run's own (a gate failure is reported, not hidden). Decided: the redraft's second gate_refused record is kept as the record of that run (no change to the ledger). [tree 22419bbf1f2b] (2026-11-29T12:52:50Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k hand_close` → exit 0 · reused: the same command passed on this tree and world at 2026-11-29T12:51:58Z [ran] [tree 22419bbf1f2b] [world c30dcdb9a4] (2026-11-29T12:54:36Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k hand_close` → exit 0 · reused: the same command passed on this tree and world at 2026-11-29T12:51:58Z [ran] [tree 22419bbf1f2b] [world c30dcdb9a4] (2026-11-29T12:54:36Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes test_train` → ✗ exit 1 · Ran 27 tests in 55.1s (15 jobs, 16 at a time; slowest: EveryPathToTrunkIsReviewed.test_the_gated_roots_really_reach_the_review_hold 9s, EveryPathToTrunkIsReviewed.test_the_paths_that_reach_no_trunk_stay_that_way 9s, EveryPathToTrunkIsReviewed.test_every_call_site_is_placed 9s; cpu 67.0 s; waited 26 s of 55 s wall for a slot (47%), 146 s summed over jobs; left free slots to others: a priority run 2 s of 55 s wall); 1325 more green in the cache / FAILED (2 classes: test_train.EveryPathToTrunkIsReviewed.test_every_call_site_is_placed, test_train.ExcuseSitesKnownRed) [ran] [tree 22419bbf1f2b] [world c30dcdb9a4] (2026-11-29T12:54:36Z)
- (step 4) `python3 plugin/tests/run.py test_train` → ✗ exit 1 · Ran 20 tests in 20.1s (10 jobs, 16 at a time; slowest: EveryPathToTrunkIsReviewed.test_the_gated_roots_really_reach_the_review_hold 7s, EveryPathToTrunkIsReviewed.test_every_call_site_is_placed 7s, EveryPathToTrunkIsReviewed.test_the_paths_that_reach_no_trunk_stay_that_way 7s; cpu 46.4 s); 388 more green in the cache / FAILED (2 classes: test_train.EveryPathToTrunkIsReviewed.test_every_call_site_is_placed, test_train.ExcuseSitesKnownRed) [ran] [tree 22419bbf1f2b] [world c30dcdb9a4] (2026-11-29T12:54:36Z)
- `python3 plugin/tests/run.py test_lanes.HandCloseDraft test_close_fields_trailer.HaikuDraftedLines` → ✗ exit 1 · Ran 14 tests in 55.9s (2 jobs, 16 at a time; slowest: HaikuDraftedLines 1s, HandCloseDraft 0s; cpu 9.2 s; waited 23 s of 56 s wall for a slot (42%), 36 s summed over jobs) / FAILED (2 classes: test_close_fields_trailer.HaikuDraftedLines, test_lanes.HandCloseDraft) (start tree + this task's tests) [ran] [tree c735338693e1] [world c30dcdb9a4] (2026-11-30T21:47:21Z)
- `python3 plugin/tests/run.py test_lanes.HandCloseDraft test_close_fields_trailer.HaikuDraftedLines` → exit 0 · Ran 14 tests in 43.6s (2 jobs, 16 at a time; slowest: HaikuDraftedLines 1s, HandCloseDraft 0s; cpu 22.2 s; waited 12 s of 44 s wall for a slot (28%), 21 s summed over jobs) / OK [ran] [tree c735338693e1] [world c30dcdb9a4] (2026-11-30T21:47:21Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree c735338693e1] (2026-11-30T22:29:34Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree c735338693e1] (2026-11-30T22:29:35Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree d63cf5b58d90] (2026-11-30T22:31:52Z)
- (audit intent) `fm audit run (findings deferred to T-9113)` → ok [tree d63cf5b58d90] (2026-11-30T22:31:52Z)
- (audit adversary) `fm audit run (findings deferred to T-9113)` → ok [tree d63cf5b58d90] (2026-11-30T22:31:53Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes test_train` → ✗ exit 124 · not run class: test_train_scratch.SampoTrainRemover / run.py: stopped at its deadline [ran] [world c30dcdb9a4] (2026-12-03T05:44:45Z)
- (ac 1) `cd ~/.claude/foreman.lanes/T-7908 && nice -n 15 python3 plugin/tests/run.py test_lanes -k hand_close 2>&1 | tail -15` → exit 0 · Ran 3 tests in 11.0s (1 jobs, 16 at a time; slowest: HandCloseDraft 0s; cpu 2.6 s; waited 5 s of 11 s wall for a slot (49%), 5 s summed over jobs) / OK [ran] [tree 2471f3943793] [world c30dcdb9a4] (2026-12-03T14:15:14Z)
- (ac 2) `cd ~/.claude/foreman.lanes/T-7908 && nice -n 15 python3 plugin/tests/run.py test_lanes -k hand_close 2>&1 | tail -15` → exit 0 · Ran 3 tests in 11.0s (1 jobs, 16 at a time; slowest: HandCloseDraft 0s; cpu 2.6 s; waited 5 s of 11 s wall for a slot (49%), 5 s summed over jobs) / OK [ran] [tree 2471f3943793] [world c30dcdb9a4] (2026-12-03T14:15:14Z)
- (audit intent) `builder self-review at tip 37b4418297; lead check: trunk merged, criteria re-run in the lane` → test_lanes -k hand_close 3 ok; HandCloseDraft 4 ok; test_close_fields_trailer 28 ok; test_lanes+test_train 1589 run, only ExcuseSitesKnownRed red, also red on trunk (lanes.py _pm_semantic, not in the diff) [tree 2471f3943793] (2026-12-03T15:20:37Z)
- (audit adversary) `builder self-review at tip 37b4418297; lead check: trunk merged, criteria re-run in the lane` → read train.py diff: lane text redacted before the model, reply redacted and plain, one argv element (no shell), diff marked as data, bounded sizes; no guard code touched; no secfindings section [tree 2471f3943793] (2026-12-03T15:20:37Z)
- (audit edge) `builder self-review at tip 37b4418297; lead check: trunk merged, criteria re-run in the lane` → NONE/short/error reply gives the placeholder; unreadable lane no draft; refused redraft keeps first refusal (HandCloseDraft 4 ok) [tree 2471f3943793] (2026-12-03T15:20:38Z)
- (ac 1) `cd ~/.claude/foreman.lanes/T-7908 && nice -n 15 python3 plugin/tests/run.py test_lanes -k hand_close 2>&1 | tail -15` → exit 0 · Ran 3 tests in 22.5s (1 jobs, 16 at a time; slowest: HandCloseDraft 1s; cpu 1.7 s; waited 15 s of 23 s wall for a slot (67%), 15 s summed over jobs) / OK [ran] [tree 2471f3943793] [world c30dcdb9a4] (2026-12-03T22:39:36Z)
- (ac 2) `cd ~/.claude/foreman.lanes/T-7908 && nice -n 15 python3 plugin/tests/run.py test_lanes -k hand_close 2>&1 | tail -15` → exit 0 · Ran 3 tests in 22.5s (1 jobs, 16 at a time; slowest: HandCloseDraft 1s; cpu 1.7 s; waited 15 s of 23 s wall for a slot (67%), 15 s summed over jobs) / OK [ran] [tree 2471f3943793] [world c30dcdb9a4] (2026-12-03T22:39:36Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes test_train` → ✗ exit 1 · not run class: test_train.OwnTestsKnownRed / not run class: test_train_map_cap.Reported [ran] [world c30dcdb9a4] (2026-12-04T00:27:31Z)
- (ac 1) `nice -n 15 python3 plugin/tests/run.py test_lanes -k hand_close 2>&1 | tail -30` → ✗ exit 1 · Ran 7 tests in 9.3s (1 jobs, 16 at a time; slowest: HandCloseDraft 2s; cpu 2.0 s) / FAILED (1 classes: test_lanes.HandCloseDraft) [ran] [tree 85f1bf9fbd51] [world c30dcdb9a4] (2026-12-04T00:40:11Z)
- (ac 2) `nice -n 15 python3 plugin/tests/run.py test_lanes -k hand_close 2>&1 | tail -30` → ✗ exit 1 · Ran 7 tests in 9.3s (1 jobs, 16 at a time; slowest: HandCloseDraft 2s; cpu 2.0 s) / FAILED (1 classes: test_lanes.HandCloseDraft) [ran] [tree 85f1bf9fbd51] [world c30dcdb9a4] (2026-12-04T00:40:11Z)
## Log
- 2026-11-29T07:44:55Z created
- 2026-11-29T07:45:32Z set priority=urgent
- 2026-11-29T08:04:16Z set depends_on=['T-7329']
- 2026-11-29T08:04:16Z steer: T-7329 (accepted lane, tip 18679eb8e4, unblocked 02:10) already drafts the missing docs/lesson/why-not-caught deterministically in train._close; build only the Haiku writer on top of it, replacing its 'none: drafted by the land' placeholders, after T-7329 lands
- 2026-11-29T08:43:21Z set depends_on=['T-7957']
- 2026-11-29T11:59:40Z planning pass: scope plugin/lib/sampo/kalevala_landed.py, plugin/lib/sampo/docs.py, plugin/tests/test_kalevala_landed.py
- 2026-11-29T11:59:42Z lane: ~/.claude/foreman.lanes/T-7908 on foreman/T-7908
- 2026-11-29T11:59:44Z focused
- 2026-11-29T11:59:44Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-29T12:03:01Z set scope=['plugin/lib/sampo/kalevala_landed.py', 'plugin/lib/sampo/docs.py', 'plugin/tests/test_kalevala_landed.py', 'plugin/lib/sampo/train.py', 'plugin/tests/test_close_fields_trailer.py']
- 2026-11-29T12:03:02Z scope widened: the land's close draft (train._drafts/_close) and its test file; the steer says train._close is where the drafting lives (T-7329, T-7957)
- 2026-11-29T12:21:26Z set scope=['plugin/lib/sampo/kalevala_landed.py', 'plugin/lib/sampo/docs.py', 'plugin/tests/test_kalevala_landed.py', 'plugin/lib/sampo/train.py', 'plugin/tests/test_close_fields_trailer.py', 'plugin/tests/test_lanes.py']
- 2026-11-29T12:21:27Z scope: test_lanes.py gets the hand_close test the brief's verify command (test_lanes -k hand_close) selects; it selected nothing before
- 2026-11-29T12:38:51Z hypothesis: redaction, a 60 s timeout and the wider none/no/nothing opening reject leave the writer contract and the close tests unchanged; checking with test_close_fields_trailer
- 2026-11-29T12:39:10Z hypothesis: the reviewer's fixes (redaction, timeout, reject openings, bounded diff test) keep the whole close-field and land path green; ruled out: a regression in the T-7329 close-drafts path
- 2026-11-29T12:54:47Z blocked: Blocked on AC3: test_train has 2 red classes that predate this change: EveryPathToTrunkIsReviewed.test_every_call_site_is_placed flags lanes.py _pm_revert (base lanes.py:10043, not touched here) and ExcuseSitesKnownRed flags cli.py _baseline_forgiven, _baseline_red, _baseline_scope, _task_finish (not touched here). Placing them needs a GATED/ALLOWED decision on trunk. The change itself is done: test_lanes OK (912 + 3 hand-close tests), test_close_fields_trailer + test_lane_land OK (143, incl. 14 writer tests). Uncommitted in the lane worktree; to finish, decide the two placements, then sampo task finish T-7908.
- 2026-11-30T04:00:37Z reopened: its dependencies are closed
- 2026-11-30T21:22:08Z focused
- 2026-11-30T21:45:31Z scope: merged foreman/build (trunk 525 ahead) to pick up its fixes for test_train EveryPathToTrunkIsReviewed/ExcuseSitesKnownRed (red on the old base, sites in lanes.py/cli.py this lane never touched); the merge's other files are trunk's, not this lane's edits
- 2026-12-01T02:17:10Z left out of a merge train: its merge turns the repo-shape classes red (test_left_out.LeftOut)
- 2026-12-01T02:19:20Z land: parked: its merge turns the repo-shape classes red (test_left_out.LeftOut)
- 2026-12-02T00:29:24Z blocked: the land parked the lane: red_after_merge (resumed 3 times by the queue runner, the last on sonnet: no more resumes)
- 2026-12-03T05:32:13Z lane removed: ~/.claude/foreman.lanes/T-7908 (branch foreman/T-7908 kept: not merged)
- 2026-12-03T05:33:51Z unblocked
- 2026-12-03T05:35:10Z lane: ~/.claude/foreman.lanes/T-7908 on foreman/T-7908
- 2026-12-03T05:35:14Z focused
- 2026-12-03T05:37:33Z focused
- 2026-12-03T05:46:20Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-7908.builder.md
- 2026-12-03T15:20:25Z scope: test_context_tax.py, test_parallel.py and test_standing_steers.py came in only through the trunk merges into the lane; the lane's own diff against foreman/build is train.py and test_lanes.py
- 2026-12-03T15:20:39Z speed note: 21 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/bus.py: out = subprocess.run(["git", "-C", root, "-c", "core.quotePath=false", "show", …; plugin/lib/sampo/bus.py: has = subprocess.run(["git", "-C", root, "rev-parse", "--verify", "-q", f"{bran…; plugin/lib/sampo/bus.py: return subprocess.run(["git", "-C", root, "merge-base", "--is-ancestor", branch… (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
- 2026-12-04T00:23:59Z lane removed: ~/.claude/foreman.lanes/T-7908 (branch foreman/T-7908 kept: not merged)
- 2026-12-04T00:27:44Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-7908.builder.md
- 2026-12-04T00:28:06Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/wf_ac946b66-dcf-76: its start point is now this checkout's (was 8dd1276fc); work done in the other is not in this diff
- 2026-12-04T00:28:06Z focused
- 2026-12-04T00:28:17Z focused
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6187 [FEATURE M, blocked, 2 steps] Hand closes are done by Sampo: a lane the land merged but could not close gets its missing parts filled without the lead (64 of the …
- T-6524 [FEATURE M, done, 3 steps] The land writes its own close paperwork: a reused Haiku writer drafts the CHANGELOG line… — lesson: derive an automated paperwork field…
- T-7957 [FIX M, done, 2 steps] Lands draft missing close lines instead of leaving hand closes (redo of T-7329) — lesson: A close gate that only refuses leaves the same ch…
- decision 2026-11-29: T-7608 step 6: a rival read's open lines are answered by a fill reply's dissent field, numbered as open_dissent numbers them
- similar finished tasks took 2–3 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_docs.py, plugin/tests/test_kalevala_landed.py
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/lib/sampo/docs.py, plugin/lib/sampo/kalevala_landed.py, plugin/lib/sampo/train.py, plugin/tests/test_close_fields_trailer.py, plugin/tests/test_lanes.py; re-ground the plan against them before editing
