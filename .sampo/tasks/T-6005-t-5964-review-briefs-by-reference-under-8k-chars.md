---
id: T-6005
type: FEATURE
tier: M
status: done
priority: urgent
scope: [plugin/lib/sampo/audit.py, plugin/tests/test_audit.py, plugin/lib/sampo/auditrun.py, plugin/tests/test_audit_run.py, plugin/agents/fm-reviewer.md, plugin/lib/sampo/cli.py]
depends_on: []
source: discovered
created: 2026-11-22T22:17:15Z
updated: 2026-11-22T23:11:27Z
asked: derived
base_note: Calibration: this plan states Choice 75% where FEATURE M closes (848) held on the first finish 96% of the time: 21 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
builder_model: sonnet
base: a266edbeae93291393db526ba82bb9f3a1edc249
base_tree: 3bef92c2ac097444df37ad791641d452a4cc9f14
predict_minutes: 42
predict_attempts: 1
plan0_at: 2026-11-22T22:18:05Z
plan0_scope: [plugin/lib/sampo/audit.py, plugin/tests/test_audit.py]
pilot_for: 2026-11-22T23:05:40Z
review_tree: 58e453a96ed3
pilot_done_for: 2026-11-22T23:05:40Z
reviewed_tip: 90341769bba2e4f721b600fa258b60a06ad89db5
accepted_tip: 90341769bba2e4f721b600fa258b60a06ad89db5
ptier: risky
ptier_why: sensitive: sha1(
accepted_at: 1795388751.9
lane_stop: merged 2026-11-22T23:10:19Z
lane_stop_tip: b3b11af7baa20fc8b7185034df87bfb1c385e71e
resolves: [merge_conflict@2026-11-22T23:04:02Z]
builder_returned: 2026-11-22T23:05:40Z
verified: strong
unproven: [tui-unshot]
---
# T-5964 (review briefs by reference, under 8k chars) landed but real review briefs today…
## Raw request
> T-5964 (review briefs by reference, under 8k chars) landed but real review briefs today run 14-16k chars (T-5980 16,462, T-5982 15,461, T-5985 14,567): the fixture passes and real lanes don't; size real briefs from today's audits/*.review.md in the test, find what grew past 8k (lens checklists, objections, scope) and cut it at the source
## Interpretation
Reading 1 (chosen): T-5964's size rule holds for its fixture only; real briefs carry more lenses, checklists, objections and scope, so size real briefs (today's audits/*.review.md copied as fixtures) and cut each section at its source to a reference. Reading 2: raise the 8k limit; ruled out, the brief is re-read on every reviewer turn.
## Assumptions (confidence)
## Acceptance criteria
- [x] the review brief for each of three real lanes from today (T-5980, T-5982, T-5985 copied as fixtures) is under 8,000 chars and still names every lens's instructions and the checklist paths — verify with `python3 plugin/tests/run.py test_audit -k BriefSizeReal`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: measure each section's share in real briefs, replace the largest with path references read on demand. fails if: reviewers then skip the checklists (check findings per lane before/after). 2) Per-lens briefs. fails if: one reviewer covers all lenses. 3) Do less: drop past objections. fails if: they carry repeat findings. Choice 1 (75%).
## Risks and rollback
## Execution prompt
## Steps
1. [x] copy three real briefs' inputs as fixtures, measure each section, cut the largest to references, test
## Resume here
<!-- auto -->
- 2026-11-22T22:51:10Z steps 1/1 done
- git: worktree-agent-a01910d9a8974002c; 2 uncommitted: plugin/lib/sampo/cli.py, plugin/tests/test_audit.py
- touched since last checkpoint: .fm-scratch/measure.py, plugin/lib/sampo/cli.py, plugin/tests/test_audit.py
## Docs impact
none: the brief's format is internal; no doc names the review brief's sections
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_audit -k BriefSizeReal` → exit 0 · Ran 4 tests in 12.9s (4 jobs, 16 at a time; slowest: BriefSizeReal.test_a_lane_with_twelve_files_nine_sinks_and_eleven_pre_audit_lines_is_under_8000 7s, BriefSizeReal.test_a_lane_with_a_self_block_and_the_reviewers_is_under_8000 5s, BriefSizeReal.test_a_security_lane_with_five_lenses_and_six_past_findings_each_is_under_8000 4s; cpu 16.1 s; waited 10 s of 13 s wall for a slot (78%), 24 s summed over jobs) / OK [ran] [tree b1101a16db3b] [world c30dcdb9a4] (2026-11-22T22:39:10Z)
- (ac 1) `python3 plugin/tests/run.py test_audit -k BriefSizeReal 2>&1 | tail -60` → ✗ exit 1 · Ran 9 tests in 44.2s (9 jobs, 16 at a time; slowest: BriefSizeReal.test_a_later_prep_never_removes_the_context_file_an_earlier_brief_names 15s, BriefS … s wall for a slot (26%), 56 s summed over jobs) / FAILED (4 classes: test_audit.BriefSizeReal.test_a_lane_with_a_self_block_and_the_reviewers_is_under_8000, test_audit.BriefSizeReal.test_a_security_lane_with_five_lenses_and_six_past_findings_each_is_under_8000, test_audit.BriefSizeReal.test_a_self_only_lane_with_spills_names_the_context_file_in_its_one_block, test_audit.BriefSizeReal.test_the_sinks_and_the_pre_audit_stay_inline_while_they_fit) [ran] [tree b7297de5357b] [world c30dcdb9a4] (2026-11-22T22:48:09Z)
- (ac 1) `python3 plugin/tests/run.py test_audit -k BriefSizeReal 2>&1 | grep -v "^$" | tail -50` → ✗ exit 1 · Ran 9 tests in 53.1s (9 jobs, 16 at a time; slowest: BriefSizeReal.test_a_later_prep_never_removes_the_context_file_an_earlier_brief_names 15s, BriefS … twelve_files_nine_sinks_and_eleven_pre_audit_lines_is_under_8000 8s; cpu 47.1 s; waited 20 s of 53 s wall for a slot (38%), 132 s summed over jobs) / FAILED (3 classes: test_audit.BriefSizeReal.test_the_sinks_and_the_pre_audit_stay_inline_while_they_fit, test_audit.BriefSizeReal.test_a_lane_with_a_self_block_and_the_reviewers_is_under_8000, test_audit.BriefSizeReal.test_a_security_lane_with_five_lenses_and_six_past_findings_each_is_under_8000) [ran] [tree f71b46e5f84d] [world c30dcdb9a4] (2026-11-22T22:49:19Z)
- (ac 1) `python3 plugin/tests/run.py test_audit -k BriefSizeReal 2>&1 | grep "AssertionError\|^OK\|FAILED\|Ran"` → ✗ exit 1 · Ran 9 tests in 18.7s (9 jobs, 16 at a time; slowest: BriefSizeReal.test_a_later_prep_never_removes_the_context_file_an_earlier_brief_names 16s, BriefSizeReal.test_a_failed_sink_scan_still_reaches_every_brief 9s, BriefSizeReal.test_a_lane_with_twelve_files_nine_sinks_and_eleven_pre_audit_lines_is_under_8000 9s; cpu 47.4 s; waited 13 s of 19 s wall for a slot (68%), 55 s summed over jobs) / FAILED (1 classes: test_audit.BriefSizeReal.test_a_security_lane_with_five_lenses_and_six_past_findings_each_is_under_8000) [ran] [tree 438758a6def1] [world c30dcdb9a4] (2026-11-22T22:52:33Z)
- (ac 1) `python3 plugin/tests/run.py test_audit -k BriefSizeReal 2>&1 | grep "AssertionError\|^OK\|FAILED\|Ran"` → ✗ exit 1 · Ran 9 tests in 19.4s (9 jobs, 16 at a time; slowest: BriefSizeReal.test_a_later_prep_never_removes_the_context_file_an_earlier_brief_names 15s, BriefSizeReal.test_a_failed_sink_scan_still_reaches_every_brief 9s, BriefSizeReal.test_a_lane_with_twelve_files_nine_sinks_and_eleven_pre_audit_lines_is_under_8000 9s; cpu 45.5 s) / FAILED (1 classes: test_audit.BriefSizeReal.test_a_security_lane_with_five_lenses_and_six_past_findings_each_is_under_8000) [ran] [tree 64a163b095fc] [world c30dcdb9a4] (2026-11-22T22:53:08Z)
- (ac 1) `python3 plugin/tests/run.py test_audit -k BriefSizeReal 2>&1 | grep "AssertionError\|^OK\|FAILED\|Ran"` → exit 0 · Ran 9 tests in 14.0s (9 jobs, 16 at a time; slowest: BriefSizeReal.test_a_later_prep_never_removes_the_context_file_an_earlier_brief_names 13s, BriefSizeReal.test_a_failed_sink_scan_still_reaches_every_brief 8s, BriefSizeReal.test_a_lane_with_twelve_files_nine_sinks_and_eleven_pre_audit_lines_is_under_8000 8s; cpu 46.4 s) / OK [ran] [tree 7f1bb003413b] [world c30dcdb9a4] (2026-11-22T22:53:29Z)
- (ac 1) `python3 plugin/tests/run.py test_audit -k BriefSizeReal` → exit 0 · Ran 9 tests in 20.2s (9 jobs, 16 at a time; slowest: BriefSizeReal.test_a_later_prep_never_removes_the_context_file_an_earlier_brief_names 14s, BriefSizeReal.test_a_failed_sink_scan_still_reaches_every_brief 8s, BriefSizeReal.test_a_lane_with_twelve_files_nine_sinks_and_eleven_pre_audit_lines_is_under_8000 7s; cpu 45.0 s; waited 15 s of 20 s wall for a slot (73%), 69 s summed over jobs; left free slots to others: a priority run 1 s of 20 s wall) / OK [ran] [tree 58e453a96ed3] [world c30dcdb9a4] (2026-11-22T22:58:17Z)
- (step 1) `python3 plugin/tests/run.py test_audit_run -k spilled` → exit 0 · Ran 1 tests in 2.5s (1 jobs, 16 at a time; slowest: AuditRun 1s; cpu 2.1 s) / OK [ran] [tree 58e453a96ed3] [world c30dcdb9a4] (2026-11-22T22:58:28Z)
- (audit intent) `fm-reviewer round 1 (sonnet) + one 8-item fix round` → briefs under 8k on real-shaped section sizes (BriefSizeReal 9 OK); history spills first, sinks/pre-audit inline while they fit; over-limit warns [tree 58e453a96ed3] (2026-11-22T22:58:50Z)
- (audit adversary) `fm-reviewer round 1 adversary + fix` → sink-scan-failed notice kept (brief-level test); auditrun inlines this task's regular non-link audits/ files (context, checklists, diff, threat) bounded and framed as data, --add-dir unchanged (test_audit_run -k spilled); hash-named ctx never unlinked [tree 58e453a96ed3] (2026-11-22T22:58:51Z)
- (audit edge) `fm-reviewer round 1 edge + fix` → self-only brief names the ctx path; fm-reviewer.md step 2a reads ctx parts before the lens; 13 related test modules green [tree 58e453a96ed3] (2026-11-22T22:58:51Z)
- (audit intent) `fm-reviewer round 1 + 8-item fix round; re-accept after merging foreman/build (auditrun.py conflict with T-6011 resolved: named_files + _clean/_reason kept, CLOSING last)` → BriefSizeReal 9 OK; test_audit_run+test_lanepilot 143 OK [tree b5f84135044b] (2026-11-22T23:05:50Z)
- (audit adversary) `fm-reviewer round 1 adversary + fix` → sink notice kept; only this task's regular non-link audits/ files inlined, bounded, framed as data; --add-dir unchanged [tree b5f84135044b] (2026-11-22T23:05:51Z)
- (audit edge) `fm-reviewer round 1 edge + fix` → self-only brief names ctx; hash-named ctx never unlinked; over-limit warns [tree b5f84135044b] (2026-11-22T23:05:51Z)
- (ac 1) `python3 plugin/tests/run.py test_audit -k BriefSizeReal` → exit 0 · Ran 9 tests in 16.8s (9 jobs, 16 at a time; slowest: BriefSizeReal.test_a_later_prep_never_removes_the_context_file_an_earlier_brief_names 14s, BriefSizeReal.test_a_failed_sink_scan_still_reaches_every_brief 8s, BriefSizeReal.test_a_lane_with_twelve_files_nine_sinks_and_eleven_pre_audit_lines_is_under_8000 8s; cpu 45.4 s; waited 10 s of 17 s wall for a slot (60%), 49 s summed over jobs) / OK [ran] [tree 30f98e82e3d6] [world c30dcdb9a4] (2026-11-22T23:10:57Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 90341769b)` → as recorded before the merge, after lane tip 90341769b [tree 30f98e82e3d6] (2026-11-22T23:10:57Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 90341769b)` → as recorded before the merge, after lane tip 90341769b [tree 30f98e82e3d6] (2026-11-22T23:10:57Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 90341769b)` → as recorded before the merge, after lane tip 90341769b [tree 30f98e82e3d6] (2026-11-22T23:10:57Z)
## Log
- 2026-11-22T22:17:15Z created
- 2026-11-22T22:17:38Z planned: it has criteria and steps
- 2026-11-22T22:17:43Z set scope=['plugin/lib/sampo/audit.py', 'plugin/tests/test_audit.py']
- 2026-11-22T22:17:43Z set priority=urgent
- 2026-11-22T22:17:50Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6005.builder.md
- 2026-11-22T22:18:05Z focused
- 2026-11-22T22:18:05Z predicted from its closes: 42 min, 1 attempt(s)
- 2026-11-22T22:40:04Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, lenses
- 2026-11-22T22:40:59Z lane pilot: pilot could not run: exit 1: sampo: T-6005: exception: fm audit run: no verdict for intent, adversary, edge, operator, maintainer
- 2026-11-22T22:58:44Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-22T23:00:12Z lane pilot: pilot could not run: exit 1: sampo: T-6005: exception: fm audit run: no verdict for intent, adversary, edge, operator, maintainer
- 2026-11-22T23:04:02Z land: parked: conflicts with foreman/build: plugin/lib/sampo/auditrun.py (not a pure insertion on both sides that compiles with no repeated name)
- 2026-11-22T23:05:41Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-22T23:05:41Z lane pilot: not awaiting a merge (still running, parked, or its last merge failed)
- 2026-11-22T23:05:50Z set scope=['plugin/lib/sampo/audit.py', 'plugin/tests/test_audit.py', 'plugin/lib/sampo/auditrun.py', 'plugin/tests/test_audit_run.py', 'plugin/agents/fm-reviewer.md', 'plugin/lib/sampo/cli.py']
- 2026-11-22T23:10:19Z merged worktree-agent-a01910d9a8974002c in merge train
- 2026-11-22T23:10:25Z scope: widened by the lane diff reviewed and merged at tip 90341769b (land)
- 2026-11-22T23:11:05Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T23:11:12Z done
- 2026-11-22T23:11:12Z land: close commit pending
- 2026-11-22T23:11:25Z committed 4bc2f601c (1 file)
- 2026-11-22T23:11:27Z land: close committed
- 2026-11-22T23:11:27Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a01910d9a8974002c
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5715 [PERFORMANCE M, active, 3 steps] Close and accept audits read the process tier
- T-5964 [PERFORMANCE S, done, 1 steps] Review briefs by reference: under 8k chars, the diff and tests read on demand — lesson: Large review payloads belong in named files…
- T-5841 [FEATURE M, active, 3 steps] Review depth map: lenses and model from the process tier, protected-path floor, derived floor and SAMPO_REVIEW_DEPTH=full, printed by…
- decision 2026-11-01: [revisited: optional work dropped] [cites: user steer 2026-10-31: (3) Don't stop or skip work for budget, pace or "optional work dropped": wait out …
- the similar finished task took 1 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx
## Close fields
CHANGELOG: A review brief for a real lane is under 8,000 characters: the past findings, nits, pre-audit, sinks, files-vs-steps, changed functions and the builder's lens pass move to ID.context.md, named by path, once the brief passes 7,800, and the lens instructions and checklist paths stay (T-6005).
TITLE: Review briefs stay under 8,000 characters by spilling to a context file (T-6005)
LESSON: A size cap tested on one fixture holds only for that fixture: measure real-shaped inputs section by section, and let the growing parts spill on a threshold rather than trimming the fixed ones.
NUMBERS: review brief of a 5-lens lane with 12 files, 6 sinks, 12 nits, 6 past findings per lens: 14,000-19,000 chars (T-5980/5982/5985 at the time) → 7,661 chars (fixture, sampo audit prep, measured by BriefSizeReal)
DOCS: none: the brief's format is internal; no doc names the review brief's sections
LENSES: cost: one extra file write per prep, a brief re-read per reviewer turn is about 8k chars instead of 15-19k, x ~100 agents; error: a failed ctx write raises as any prep write does, and the unlink tolerates a missing file; races: two preps at once both write or unlink the ctx atomically, and a late one wins whole; test: test_audit.BriefSizeReal.test_a_lane_with_a_self_block_and_the_reviewers_is_under_8000, red on the start tree; input: spilled text is the same repo text the brief carried inline, written to a fixed path under the project's audits dir.
## Measurements
review brief of a 5-lens lane with 12 files, 6 sinks, 12 nits, 6 past findings per lens: 14,000-19,000 chars (T-5980/5982/5985 at the time) → 7,661 chars (fixture, sampo audit prep, measured by BriefSizeReal)
## Lessons
- A size cap tested on one fixture holds only for that fixture: measure real-shaped inputs section by section, and let the growing parts spill on a threshold rather than trimming the fixed ones.
## Files touched
- plugin/lib/sampo/cli.py
- plugin/tests/test_audit.py
- .fm-scratch/keep
- plugin/tests/test_builder.py
- .fm-scratch/measure.py
- plugin/tests/test_audit_run.py
- plugin/lib/sampo/auditrun.py
- plugin/agents/fm-reviewer.md
- CHANGELOG.md
- docs/map/files-lib-3.md
- docs/map/files-lib-6.md
- docs/map/ops-2.md
- docs/map/ops-5.md
- plugin/hooks/hooks.json
- plugin/lib/fmguard.py
- plugin/lib/sampo/ambient.py
- plugin/lib/sampo/big.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/cost.py
- plugin/lib/sampo/doctor.py
- plugin/lib/sampo/hooks.py
- plugin/lib/sampo/landlock.py
- plugin/lib/sampo/lanepilot.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/moonscale.py
- plugin/lib/sampo/pilotsig.py
- plugin/lib/sampo/pr.py
- plugin/lib/sampo/release.py
- plugin/lib/sampo/rune.py
- plugin/lib/sampo/serve.py
