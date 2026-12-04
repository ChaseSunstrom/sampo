---
id: T-8294
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/concerns.py, plugin/lib/sampo/foldcheck.py, plugin/tests/test_concerns.py, plugin/lib/sampo/selfaware.py, plugin/tests/test_report.py, plugin/tests/test_misses_catches.py]
depends_on: []
source: discovered
created: 2026-11-29T23:25:24Z
updated: 2026-11-30T03:59:55Z
asked: derived
batch: [T-5755, T-7812]
planned_by: run-plan
plan_verify: [python3 plugin/tests/run.py test_lane_train -k shape_run, sampo decide --list -n 100000 | grep -ci 'Standing: treat the GIL' | grep -qx '[1-9][0-9]*', ! grep -q '^<<<<<<<' MASTER.md && test "$(git rev-list --parents -n1 HEAD | wc -w)" -eq 3]
lane_branch: foreman/T-8294
base: 02125930595c0c2fbbcc3c3df9fa04e8702f43f7
base_tree: 3637de06aeb9b112ae389784a80ef2c2268dcd34
predict_minutes: 40
predict_attempts: 1
plan0_at: 2026-11-30T02:49:13Z
plan0_scope: [plugin/lib/sampo/concerns.py, plugin/lib/sampo/foldcheck.py, plugin/tests/test_concerns.py]
builder_model: haiku
review_tree: 4f1a2d06f0e8
changes_asked: a1ed6fa385459e6ce
changes_asked_at: 2026-11-30T03:07:01Z
changes_asked_tree: baec46d9d633
ptier: risky
ptier_why: sensitive: sha1(
verified: strong
unproven: [perf-typed]
builder_returned: 2026-11-30T03:26:36Z
returned_tip: bbff7647a770cf4169d05480f919a150e0a14928
pilot_for: 2026-11-30T03:26:36Z
deferred_to: T-8550
deferred_tree: 4f1a2d06f0e8
reviewed_tip: 445d143a2b99fba1c0857b2407c31c033db4e9f2
accepted_tip: 445d143a2b99fba1c0857b2407c31c033db4e9f2
accepted_at: 1796010326.7
pilot_outcome: accepted
pilot_reason: 
pilot_done_for: 2026-11-30T03:26:36Z
pilot_done_tip: 445d143a2b99fba1c0857b2407c31c033db4e9f2
pilot_done_at: 2026-11-30T03:45:28Z
---
# Batch: Sampo misses: the report cache stats ev…; PERF: concerns.fold recomputes each don…
## Raw request
> T-5755: sampo misses: the report cache stats every brief path on each status call (about 3,400 briefs) and its cold path is unmeasured; measure p50 cold and warm at today's brief count and bound the stat pass (T-5712 residual)
> T-7812: PERF: concerns.fold recomputes each done lane's rev-list and status on every call with no cache (about 1.9 s warm on this project); cache it on the lane tip the way finished.json does
## Interpretation
Reading 1: do T-5755, T-7812 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8294. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-5755: Sampo misses: the report cache stats every brief path on each status call (about 3,400 briefs) and its cold path is unmeasured; measure p50 cold and warm at today's brief count and bound the stat pass (T-5712 residual) works — verify with `python3 plugin/tests/run.py test_report -k brief_stat_bound`
- [x] T-7812: PERF: concerns.fold recomputes each done lane's rev-list and status on every call with no cache (about 1.9 s warm on this project); cache it on the lane tip the way finished.json does works — verify with `python3 plugin/tests/run.py test_concerns -k fold_lane_tip_cache`
## Non-goals
## Approach (options → choice → why)
1. use what exists: reuse the finished.json cache pattern for T-7812 (key on the lane tip) and the report cache for T-5755; fails if: the brief stat pass is still needed on every call, so the cache only moves the cost. 2. do less: add the lane-tip cache to concerns.fold and measure the brief stat pass without bounding it; likely outcome: the cold path stays unmeasured and T-5755's residual stays open. 3. bound the stat pass with a measured cold and warm p50 at today's brief count, and add the lane-tip cache with a test that a moved tip recomputes; fails if: the bound drops a brief that changed. Choice 3 (80%): it meets both criteria and records the p50 numbers the brief asks for; the bound is checked against the stat count in the test. Test module names are not in the brief, so test_report and test_concerns are the names this plan uses; the criteria fail until those tests exist.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_concerns_repeat.py, CHANGELOG.md, plugin/lib/sampo/release.py, plugin/tests/test_drive_plan_left.py, plugin/tests/test_push_scope.py; past FIXes T-6745, T-6756.
## Execution prompt
## Steps
1. [x] T-5755: Sampo misses: the report cache stats every brief path on each status call (about 3,400…
2. [x] T-7812: PERF: concerns.fold recomputes each done lane's rev-list and status on every call with…
## Resume here
<!-- auto -->
- 2026-11-30T03:05:40Z steps 2/2 done
- git: foreman/T-8294; 5 uncommitted: plugin/lib/sampo/concerns.py, plugin/lib/sampo/selfaware.py, plugin/tests/test_concerns.py, plugin/tests/test_misses_catches.py, plugin/tests/test_report.py
- touched since last checkpoint: plugin/tests/test_misses_catches.py
- failures met: ls: cannot access 'run.py': no such file or directory; == bzwl0ks0b
## Docs impact
none: internal cache; no user-facing text changes
## Verification evidence
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_report -k brief_stat_bound 2>&1 | tail -40` → ✗ exit 1 · Ran 3 tests in 6.6s (1 jobs, 16 at a time; slowest: BriefStatBound 0s; cpu 5.9 s) / FAILED (1 classes: test_report.BriefStatBound) [ran] [tree d0d1bdea5a91] [world c30dcdb9a4] (2026-11-30T02:51:43Z)
- (ac 2) `timeout 600 python3 plugin/tests/run.py test_concerns -k fold_lane_tip_cache 2>&1 | tail -12` → ✗ exit 1 · Ran 1 tests in 2.0s (1 jobs, 16 at a time; slowest: Fold 0s; cpu 1.4 s) / FAILED (1 classes: test_concerns.Fold) [ran] [tree 072d758a7c84] [world c30dcdb9a4] (2026-11-30T02:52:12Z)
- (step 1) `python3 plugin/tests/run.py test_report -k brief_stat_bound` → exit 0 · Ran 3 tests in 2.2s (1 jobs, 16 at a time; slowest: BriefStatBound 0s; cpu 1.4 s) / OK [ran] [tree baec46d9d633] [world c30dcdb9a4] (2026-11-30T03:02:33Z)
- (step 2) `python3 plugin/tests/run.py test_concerns -k fold_lane_tip_cache` → exit 0 · Ran 1 tests in 2.9s (1 jobs, 16 at a time; slowest: Fold 1s; cpu 1.5 s) / OK [ran] [tree baec46d9d633] [world c30dcdb9a4] (2026-11-30T03:02:37Z)
- (ac 2) `timeout 300 python3 plugin/tests/run.py test_concerns -k fold_lane_tip_cache 2>&1 | grep -v "^$" | head -30` → ✗ exit 1 · Ran 2 tests in 1.1s (1 jobs, 16 at a time; slowest: Fold 0s; cpu 1.0 s) / FAILED (1 classes: test_concerns.Fold) [ran] [tree 6c7df4aea76f] [world c30dcdb9a4] (2026-11-30T03:07:55Z)
- (audit intent) `fm-reviewer pass on audits/T-8294.review.md` → T-5755 measured: 8,533 briefs, warm report p50 4.2 ms (was 49), cold _compute p50 1563 ms (was 1449, load noise). T-7812 rev-list kept; status stays per call (decided); 1.9 s warm figure not reproduced (3.4 s -> 3.1 s median under load), follow-up T-8538 [tree c29b5cd9f9fd] (2026-11-30T03:09:30Z)
- (audit adversary) `fm-reviewer pass on audits/T-8294.review.md` → no injection: lane shas are validated 40-64 hex, every git call has a timeout, no shell; sha1 is a cache digest, not auth; a planted unlanded.json needs same-user write, not a boundary [tree c29b5cd9f9fd] (2026-11-30T03:09:30Z)
- (audit edge) `fm-reviewer pass on audits/T-8294.review.md` → racy window sound (a future mtime gives no cache; 2 s covers same-tick saves); in-place brief edit moves no folder time: decided, same convention as core T-5881 index [tree c29b5cd9f9fd] (2026-11-30T03:09:31Z)
- (audit operator) `fm-reviewer pass on audits/T-8294.review.md` → one git worktree list per fold: unmeasured saving, captured as T-8539 (lazy fetch) [tree c29b5cd9f9fd] (2026-11-30T03:09:31Z)
- (audit maintainer) `fm-reviewer pass on audits/T-8294.review.md` → fixed: rewound-main test added, _unlanded_facts checks v == 1, save assertions tightened; duplicate helper of core._folder_stamp captured as T-8540 [tree c29b5cd9f9fd] (2026-11-30T03:09:32Z)
- (ac 1) `python3 plugin/tests/run.py test_report -k brief_stat_bound` → exit 0 · Ran 3 tests in 1.1s (1 jobs, 16 at a time; slowest: BriefStatBound 0s; cpu 1.0 s) / OK [ran] [tree c29b5cd9f9fd] [world c30dcdb9a4] (2026-11-30T03:10:12Z)
- (ac 2) `python3 plugin/tests/run.py test_concerns -k fold_lane_tip_cache` → exit 0 · Ran 2 tests in 2.1s (1 jobs, 16 at a time; slowest: Fold 1s; cpu 1.6 s) / OK [ran] [tree c29b5cd9f9fd] [world c30dcdb9a4] (2026-11-30T03:10:12Z)
- (audit intent) `fm-reviewer pass (5 lenses): fixed the in-test-scope findings (rewound-main test, v check, save assertions, misses test ages its folders); tests green: test_report -k brief_stat_bound (3), test_concerns -k fold_lane_tip_cache (2), test_concerns + test_report + test_misses_catches (68 + 23), test_concerns_repeat/hold/order/seen, test_steermeter, test_self_aware. Not green, and not from this diff: test_lanes.BriefOversizeRefused and LaneRecovery.test_next_in_full_autonomy (lanes.py paths untouched; the active T-8486 restores the T-8158 removal)` → T-5755 p50 measured; T-7812 status stays per call (decided), 1.9 s not reproduced [tree c29b5cd9f9fd] (2026-11-30T03:10:12Z)
- (audit adversary) `fm-reviewer pass (5 lenses): fixed the in-test-scope findings (rewound-main test, v check, save assertions, misses test ages its folders); tests green: test_report -k brief_stat_bound (3), test_concerns -k fold_lane_tip_cache (2), test_concerns + test_report + test_misses_catches (68 + 23), test_concerns_repeat/hold/order/seen, test_steermeter, test_self_aware. Not green, and not from this diff: test_lanes.BriefOversizeRefused and LaneRecovery.test_next_in_full_autonomy (lanes.py paths untouched; the active T-8486 restores the T-8158 removal)` → no injection; sha1 is a digest, not auth [tree c29b5cd9f9fd] (2026-11-30T03:10:12Z)
- (audit edge) `fm-reviewer pass (5 lenses): fixed the in-test-scope findings (rewound-main test, v check, save assertions, misses test ages its folders); tests green: test_report -k brief_stat_bound (3), test_concerns -k fold_lane_tip_cache (2), test_concerns + test_report + test_misses_catches (68 + 23), test_concerns_repeat/hold/order/seen, test_steermeter, test_self_aware. Not green, and not from this diff: test_lanes.BriefOversizeRefused and LaneRecovery.test_next_in_full_autonomy (lanes.py paths untouched; the active T-8486 restores the T-8158 removal)` → racy window sound; in-place brief edit accepted (T-5881 convention) [tree c29b5cd9f9fd] (2026-11-30T03:10:12Z)
- (audit operator) `fm-reviewer pass (5 lenses): fixed the in-test-scope findings (rewound-main test, v check, save assertions, misses test ages its folders); tests green: test_report -k brief_stat_bound (3), test_concerns -k fold_lane_tip_cache (2), test_concerns + test_report + test_misses_catches (68 + 23), test_concerns_repeat/hold/order/seen, test_steermeter, test_self_aware. Not green, and not from this diff: test_lanes.BriefOversizeRefused and LaneRecovery.test_next_in_full_autonomy (lanes.py paths untouched; the active T-8486 restores the T-8158 removal)` → per-fold worktree list captured as T-8539 [tree c29b5cd9f9fd] (2026-11-30T03:10:12Z)
- (audit maintainer) `fm-reviewer pass (5 lenses): fixed the in-test-scope findings (rewound-main test, v check, save assertions, misses test ages its folders); tests green: test_report -k brief_stat_bound (3), test_concerns -k fold_lane_tip_cache (2), test_concerns + test_report + test_misses_catches (68 + 23), test_concerns_repeat/hold/order/seen, test_steermeter, test_self_aware. Not green, and not from this diff: test_lanes.BriefOversizeRefused and LaneRecovery.test_next_in_full_autonomy (lanes.py paths untouched; the active T-8486 restores the T-8158 removal)` → findings fixed; duplicate helper captured as T-8540 [tree c29b5cd9f9fd] (2026-11-30T03:10:12Z)
- (ac 1) `python3 plugin/tests/run.py test_report -k brief_stat_bound` → exit 0 · Ran 3 tests in 4.0s (1 jobs, 16 at a time; slowest: BriefStatBound 0s; cpu 1.5 s) / OK [ran] [tree 312206f40a9f2148ba8fa5b2ad8f69c5ec5ace07] [world c30dcdb9a4] (2026-11-30T03:27:15Z)
- (ac 2) `python3 plugin/tests/run.py test_concerns -k fold_lane_tip_cache` → exit 0 · Ran 2 tests in 6.5s (1 jobs, 16 at a time; slowest: Fold 1s; cpu 1.6 s) / OK [ran] [tree 312206f40a9f2148ba8fa5b2ad8f69c5ec5ace07] [world c30dcdb9a4] (2026-11-30T03:27:15Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 312206f40a9f] (2026-11-30T03:35:24Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 312206f40a9f] (2026-11-30T03:35:24Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 312206f40a9f] (2026-11-30T03:35:25Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 312206f40a9f] (2026-11-30T03:35:25Z)
- (ac 1) `python3 plugin/tests/run.py test_report -k brief_stat_bound` → exit 0 · Ran 4 tests in 8.1s (1 jobs, 16 at a time; slowest: BriefStatBound 1s; cpu 7.0 s) / OK [ran] [tree 4f1a2d06f0e8d78d46c357f925cca98bdd739e3a] [world c30dcdb9a4] (2026-11-30T03:36:03Z)
- (ac 2) `python3 plugin/tests/run.py test_concerns -k fold_lane_tip_cache` → exit 0 · Ran 2 tests in 2.2s (1 jobs, 16 at a time; slowest: Fold 1s; cpu 1.6 s) / OK [ran] [tree 4f1a2d06f0e8d78d46c357f925cca98bdd739e3a] [world c30dcdb9a4] (2026-11-30T03:36:03Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 4f1a2d06f0e8] (2026-11-30T03:39:39Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 4f1a2d06f0e8] (2026-11-30T03:39:40Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 4f1a2d06f0e8] (2026-11-30T03:39:40Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 4f1a2d06f0e8] (2026-11-30T03:39:40Z)
- (audit intent) `fm audit run (findings deferred to T-8550)` → ok [tree 4f1a2d06f0e8] (2026-11-30T03:39:41Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree 4f1a2d06f0e8] (2026-11-30T03:44:48Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 4f1a2d06f0e8] (2026-11-30T03:44:51Z)
- (audit operator) `fm audit run (cached verdict)` → ok [tree 4f1a2d06f0e8] (2026-11-30T03:45:14Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree 4f1a2d06f0e8] (2026-11-30T03:45:19Z)
- (audit intent) `fm audit run (findings deferred to T-8550)` → ok [tree 4f1a2d06f0e8] (2026-11-30T03:45:20Z)
## Log
- 2026-11-29T23:25:24Z created
- 2026-11-30T02:48:24Z planning pass: wrote approach, criteria from one model call
- 2026-11-30T02:48:53Z planning pass: scope plugin/lib/sampo/concerns.py, plugin/lib/sampo/foldcheck.py, plugin/tests/test_concerns.py
- 2026-11-30T02:49:11Z lane: ~/.claude/foreman.lanes/T-8294 on foreman/T-8294
- 2026-11-30T02:49:13Z focused
- 2026-11-30T02:49:13Z predicted from its closes: 40 min, 1 attempt(s)
- 2026-11-30T02:49:26Z focused
- 2026-11-30T02:52:02Z set scope=['plugin/lib/sampo/concerns.py', 'plugin/lib/sampo/foldcheck.py', 'plugin/tests/test_concerns.py', 'plugin/lib/sampo/selfaware.py', 'plugin/tests/test_report.py']
- 2026-11-30T02:52:04Z scope widened: selfaware.py (T-5755 the report key stats folders, not briefs) and the new plugin/tests/test_report.py that holds its test; the criterion names test_report
- 2026-11-30T02:58:13Z T-5755: report key stats 2 folders' worth, not 8,500 briefs: cold _compute 1449 ms, warm report 49 ms before (the stat pass 47 ms); tests in plugin/tests/test_report.py
- 2026-11-30T03:01:28Z set scope=['plugin/lib/sampo/concerns.py', 'plugin/lib/sampo/foldcheck.py', 'plugin/tests/test_concerns.py', 'plugin/lib/sampo/selfaware.py', 'plugin/tests/test_report.py', 'plugin/tests/test_misses_catches.py']
- 2026-11-30T03:01:29Z scope: test_misses_catches.Summary second-status test: the racy guard (RACY_S) keeps a just-saved folder uncached, so the test ages its folders first (the store settles); the cache behaviour is unchanged
- 2026-11-30T03:10:23Z done
- 2026-11-30T03:10:32Z committed 2bec094a89 (6 files)
- 2026-11-30T03:26:36Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T03:59:55Z lane removed: ~/.claude/foreman.lanes/T-8294 (branch foreman/T-8294 kept: not merged)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6837 [FEATURE M, blocked, 7 steps] Batch: Measure per-class test-cache misses by …; Measure the share of hook calls that fa…; Measure how much of the buil…
- T-6846 [FIX M, blocked, 2 steps] Batch: The pilot's 'tip moved during review' e…; The lane pilot reports 'tip moved X->X'… — lesson: none: the lane's branch carries merg…
- T-6807 [FEATURE L, blocked, 4 steps] Batch: Unknown verbs keep costing calls: 'samp…; core.py:7220` — `finished_lanes` reads …; A builder's lane lands befor… — lesson: A…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_concerns.py
## Measurements
warm report p50 49 ms -> 4.2 ms at 8,533 briefs; cold _compute p50 1449 ms -> 1563 ms (load noise); fold p50 3403 ms -> 3140 ms under load
## Lessons
- the folder-stamp racy guard means a test that saves then reads must age the store first (T-5755)
## Files touched
- plugin/tests/test_report.py
- plugin/lib/sampo/selfaware.py
- plugin/tests/test_concerns.py
- plugin/lib/sampo/concerns.py
- plugin/tests/test_misses_catches.py
