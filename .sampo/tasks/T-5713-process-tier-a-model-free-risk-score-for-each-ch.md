---
id: T-5713
type: PERFORMANCE
tier: M
status: done
priority: urgent
scope: [plugin/lib/sampo/core.py, plugin/tests/test_ptier_score.py]
depends_on: []
source: self
created: 2026-11-22T06:35:00Z
updated: 2026-11-22T08:03:11Z
builder_model: haiku
base: 91d6c91699e50cc4dc1a9b07e3f2feea4774b8a8
base_tree: 0ab6f6078ba0d104f4f3b22bacfc5291b4bbeabd
predict_minutes: 44
predict_attempts: 1
plan0_at: 2026-11-22T06:43:38Z
plan0_scope: [plugin/lib/sampo/core.py, plugin/tests/test_ptier_score.py]
builder_returned: 2026-11-22T06:51:32Z
review_tree: bce2e7484281
reviewed_tip: f60cf1ac16a95c75bbef92220f5d282a60ca26c6
accepted_at: 1795331088.3
lane_stop: merged 2026-11-22T08:00:12Z
verified: strong
unproven: [meaning, perf-typed]
---
# Process tier: a model-free risk score for each change
## Raw request
> T-5704 part a: the risk score the other parts read. A pure process_tier(tier, type_, files, diff, tests_linked) in core.py returns one of trivial, small, normal, risky and the reasons; ptier_of(brief, files, diff) reads a brief. Floors: claimed L or bigger, SECURITY, any c.sensitive hit, hooks/guard/schema paths. Escalate-only; FOREMAN_PROCESS_TIER=off gives today's S/M/L.
## Interpretation
Reading 1 (chosen): a pure function process_tier(tier, type_, files, diff, tests_linked) returning (ptier, why), where ptier is trivial, small, normal or risky, placed beside c.sensitive in core.py, with a thin ptier_of(brief, files, diff) that reads a brief's scope, tier and type. Reading 2: a method on Brief that scores itself from the repo. Ruled out: it would read git and the map on every stage() and queue view (plan_gaps runs for every task on every refresh), and a pure function is the only form the ledger and tests can call with no project.
## Assumptions (confidence)
## Acceptance criteria
- [x] Every process tier is reached by a named case (docs-only, comment-only and test-only trivial; S and a linked-test M small; a wide M normal; L, SECURITY, sensitive, guard and hook paths risky), a stored tier is only ever raised, and the off switch gives S small, M normal, L risky — verify with `python3 plugin/tests/run.py test_ptier_score`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: one function in core.py beside sensitive() (core.py:9296) that composes c.sensitive (it already covers auth, crypto, secrets, exec, manifests, CI and hooks/hooks.json through _MANIFEST and _RUNS_ELSEWHERE, core.py:9287-9291), TESTISH and DOC (core.py:7117-7118), and the thresholds map._risk already uses (more than 50 changed lines, a code file with no test changed, more than 20 test lines removed: map.py:825-860); the caller passes tests_linked (from map.tests_for, map.py:304) so core.py imports nothing new. Floors that cannot be lowered: claimed tier L or bigger (at_least, core.py:4328), type SECURITY, any c.sensitive hit, and a small extra path list (hooks, fmguard, schema, migration, sql, protocols.json, settings json). Trivial: every file is docs or tests (no net test removal over 20 lines) or the diff is comments and blanks only, under 60 lines. Small: claimed S, or claimed M with at most 3 files, at most 80 lines and a linked test for each code file. Else normal. Unknown input (no scope, no diff on an M) never lowers: it stays at the claimed tier's own level. ptier_of treats a stored meta ptier as a floor, so the tier only moves up. FOREMAN_PROCESS_TIER=off returns S small, M normal, L risky, today's behaviour. Fails if: scope globs ("docs/**") have no extension and read as unknown code; they then stay at the claimed tier, which is safe and tested.
2) Extend map._risk (map.py:825) to roll its per-file rows into a task tier. Fails if: it needs a loaded map (I/O), and core.plan_gaps would import map on every stage() call, so the cost is multiplied by every task on every refresh.
3) Do less: classify by file class only (docs or tests to trivial, all else the claimed tier). Fails if: a 3-line code fix with a linked test still pays M's two reviewers, which is half of the user's complaint.
Choice 1 (85%): it is pure and cheap to call in a loop, every input already exists, and the floors make a wrong score cost review time, never skip it.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/hooks.py, plugin/lib/sampo/cli.py, docs/map/files-lib-4.md, plugin/lib/sampo/train.py, plugin/lib/sampo/lanes.py; past FIXes T-3707.
## Execution prompt
## Steps
1. [x] Write plugin/tests/test_ptier_score.py first: a table of (claimed tier, type, files, diff, linked tests) cases per tier, the raise-only rule and the off switch; run it red
2. [x] Add PTIERS, the extra risky path list and process_tier(tier, type_, files, diff, tests_linked) beside sensitive() in core.py: pure, no I/O, returns (ptier, why)
3. [x] Add ptier_of(b, files=None, diff='') reading scope, tier, type and a stored meta ptier as a floor; run the test green
## Resume here
## Docs impact
none: no reader calls the score yet; its docs come with the readers in T-5714
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_ptier_score` → ✗ exit 1 (never ran: the test module test_ptier_score couldn't import) · Ran 2 tests in 8.7s (2 jobs, 16 at a time; slowest: BriefScore 0s, ProcessTierTable 0s; cpu 5.4 s) / FAILED (2 classes: test_ptier_score.BriefScore, test_ptier_score.ProcessTierTable) [ran] [tree 8abdcc9bbd6c] [world c30dcdb9a4] (2026-11-22T06:46:11Z)
- (step 1) `python3 plugin/tests/run.py test_ptier_score` → ✗ exit 1 · Ran 11 tests in 4.3s (2 jobs, 16 at a time; slowest: ProcessTierTable 0s, BriefScore 0s; cpu 2.5 s) / FAILED (2 classes: test_ptier_score.BriefScore, test_ptier_score.ProcessTierTable) [ran] [tree 0aa4dab28f91] [world c30dcdb9a4] (2026-11-22T06:46:30Z)
- (step 2) `python3 plugin/tests/run.py test_ptier_score -k ProcessTierTable` → ✗ exit 1 · Ran 5 tests in 14.7s (1 jobs, 16 at a time; slowest: ProcessTierTable 0s; cpu 1.2 s; waited 12 s of 15 s wall for a slot (83%), 12 s summed over jobs) / FAILED (1 classes: test_ptier_score.ProcessTierTable) [ran] [tree eb4127cd258e] [world c30dcdb9a4] (2026-11-22T06:47:23Z)
- (step 2) `python3 plugin/tests/run.py test_ptier_score -k ProcessTierTable` → exit 0 · Ran 5 tests in 1.9s (1 jobs, 16 at a time; slowest: ProcessTierTable 0s; cpu 1.1 s) / OK [ran] [tree 30bb561e07bb] [world c30dcdb9a4] (2026-11-22T06:47:46Z)
- (step 3) `python3 plugin/tests/run.py test_ptier_score` → exit 0 · Ran 11 tests in 8.8s (2 jobs, 16 at a time; slowest: ProcessTierTable 0s, BriefScore 0s; cpu 6.4 s) / OK [ran] [tree 98f5f04cbd5c] [world c30dcdb9a4] (2026-11-22T06:48:11Z)
- (step 3) `python3 plugin/tests/run.py test_ptier_score` → exit 0 · Ran 11 tests in 14.1s (2 jobs, 16 at a time; slowest: ProcessTierTable 0s, BriefScore 0s; cpu 6.6 s; waited 6 s of 14 s wall for a slot (42%), 7 s summed over jobs) / OK [ran] [tree 7da68c8b5a82] [world c30dcdb9a4] (2026-11-22T06:49:16Z)
- (ac 1) `python3 plugin/tests/run.py test_ptier_score` → exit 0 · Ran 0 tests in 2.9s (0 jobs, 16 at a time; slowest: ; cpu 2.2 s); 11 more green in the cache / OK [ran] [tree 7da68c8b5a82] [world c30dcdb9a4] (2026-11-22T06:49:24Z)
- (step 3) `python3 plugin/tests/run.py test_pass5 test_ptier_score` → exit 0 · Ran 2 tests in 21.4s (2 jobs, 16 at a time; slowest: Probe 0s, Patterns 0s; cpu 8.3 s; waited 8 s of 21 s wall for a slot (36%), 10 s summed over jobs); 11 more green in the cache / OK [ran] [tree 7da68c8b5a82] [world c30dcdb9a4] (2026-11-22T06:49:50Z)
- (step 3) `python3 plugin/tests/run.py test_core -k tier` → exit 0 · Ran 4 tests in 19.6s (3 jobs, 16 at a time; slowest: Intake 0s, Briefs 0s, Stages 0s; cpu 1.3 s; waited 18 s of 20 s wall for a slot (93%), 38 s summed over jobs) / OK [ran] [tree 7da68c8b5a82] [world c30dcdb9a4] (2026-11-22T06:50:13Z)
- (step 3) `python3 plugin/tests/run.py test_ptier_score` → exit 0 · Ran 11 tests in 28.0s (2 jobs, 16 at a time; slowest: BriefScore 0s, ProcessTierTable 0s; cpu 6.6 s; waited 20 s of 28 s wall for a slot (72%), 24 s summed over jobs) / OK [ran] [tree bce2e7484281] [world c30dcdb9a4] (2026-11-22T06:51:06Z)
- (audit intent) `read the tier table against the brief` → every tier reached by a named case; stored tier only raises [tree bce2e7484281] (2026-11-22T07:04:46Z)
- (audit adversary) `checked the floors` → residual for T-5714: union files with diff paths before the path floor; off should keep the sensitive floor [tree bce2e7484281] (2026-11-22T07:04:46Z)
- (audit edge) `walked trivial rules` → test-dir by directory, empty files never trivial; residual: whitespace-only and stored-tier case [tree bce2e7484281] (2026-11-22T07:04:47Z)
- (audit operator) `checked cost` → pure O(diff), no callers yet; re-measure when T-5714 wires it [tree bce2e7484281] (2026-11-22T07:04:47Z)
- (audit maintainer) `read process_tier and ptier_of` → beside sensitive(), one table [tree bce2e7484281] (2026-11-22T07:04:47Z)
- (ac 1) `python3 plugin/tests/run.py test_ptier_score` → exit 0 · Ran 11 tests in 14.6s (2 jobs, 16 at a time; slowest: BriefScore 0s, ProcessTierTable 0s; cpu 6.5 s; waited 7 s of 15 s wall for a slot (48%), 8 s summed over jobs) / OK [ran] [tree 4c245a1ab818] [world c30dcdb9a4] (2026-11-22T08:02:48Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip f60cf1ac1)` → as recorded before the merge, after lane tip f60cf1ac1 [tree 4c245a1ab818] (2026-11-22T08:02:48Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip f60cf1ac1)` → as recorded before the merge, after lane tip f60cf1ac1 [tree 4c245a1ab818] (2026-11-22T08:02:48Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip f60cf1ac1)` → as recorded before the merge, after lane tip f60cf1ac1 [tree 4c245a1ab818] (2026-11-22T08:02:48Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip f60cf1ac1)` → as recorded before the merge, after lane tip f60cf1ac1 [tree 4c245a1ab818] (2026-11-22T08:02:48Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip f60cf1ac1)` → as recorded before the merge, after lane tip f60cf1ac1 [tree 4c245a1ab818] (2026-11-22T08:02:48Z)
## Log
- 2026-11-22T06:35:00Z created
- 2026-11-22T06:35:15Z set priority=urgent
- 2026-11-22T06:39:51Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5713.builder.md
- 2026-11-22T06:43:38Z focused
- 2026-11-22T06:43:38Z predicted from its closes: 44 min, 1 attempt(s)
- 2026-11-22T06:51:32Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T08:00:12Z merged worktree-agent-a3bf93ef11f36aa36 in merge train
- 2026-11-22T08:02:56Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T08:03:01Z done
- 2026-11-22T08:03:01Z land: close commit pending
- 2026-11-22T08:03:10Z committed 4fd4d6145 (1 file)
- 2026-11-22T08:03:10Z land: close committed
- 2026-11-22T08:03:11Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a3bf93ef11f36aa36
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5714 [PERFORMANCE M, planned, 3 steps] Plan gate, rival bar and builder model read the process tier
- T-5704 [PERFORMANCE L, planned, 1 steps] Process cost scales with risk (the user 2026-11-22: 'For things like this that genuinely…
- T-5715 [PERFORMANCE M, planned, 3 steps] Close and accept audits read the process tier
- decision 2026-11-01: [costly] [cites: user steer 2026-11-01: cross-cutting review, gap map redraw, lean substance, proof before presentation, sealed prediction and blind…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_builder_wide_check.py, plugin/tests/test_close_one_view.py, plugin/tests/test_close_own_change.py, plugin/tests/test_core.py, plugin/tests/t…
## Close fields
CHANGELOG: A change now gets a model-free process tier (trivial, small, normal or risky) from its claimed tier, files, diff and linked tests, with sensitive, hook and guard changes always at risky (T-5713).
TITLE: Process tier: a model-free risk score for each change (T-5713)
LESSON: Classify by the path and the diff, never by a name: a production file named test_runner.py is code, and an unknown input (no files) must not lower a tier, so every trivial rule needs the facts it relies on.
NUMBERS: none: a pure function with no runtime metric yet; its readers (T-5714, T-5715) carry the cost numbers
DOCS: none: no reader calls the score yet; its docs come with the readers in T-5714
## Measurements
none: a pure function with no runtime metric yet; its readers (T-5714, T-5715) carry the cost numbers
## Lessons
- Classify by the path and the diff, never by a name: a production file named test_runner.py is code, and an unknown input (no files) must not lower a tier, so every trivial rule needs the facts it relies on.
## Plan gaps
- failed first: step 1 Write plugin/tests/test_ptier_score.py first: a table of (claimed tier, type, files, diff, linked t…
- failed first: step 2 Add PTIERS, the extra risky path list and process_tier(tier, type_, files, diff, tests_linked) besi…
## Files touched
- plugin/tests/test_ptier_score.py
- plugin/lib/sampo/core.py
