---
id: T-5954
type: PERFORMANCE
tier: S
status: done
priority: normal
scope: []
depends_on: [T-5947]
source: discovered
created: 2026-11-22T19:40:42Z
updated: 2026-11-23T00:29:48Z
asked: derived
builder_model: haiku
base: fe97c50ed7f2e7d239d718ee1a85c0847c964268
base_tree: e3e08150aac9d5500ca31688d949968fb94f68ac
predict_minutes: 20
predict_attempts: 1
plan0_at: 2026-11-22T23:50:25Z
plan0_scope: []
pilot_for: 2026-11-23T00:07:32Z
review_tree: 6c002d20cc6d
pilot_done_for: 2026-11-23T00:07:32Z
pilot_done_tip: e7bb7a4ca9159c70085e7110f46ea13a08ad7ebd
pilot_outcome: changes
builder_returned: 2026-11-23T00:07:32Z
reviewed_tip: e7bb7a4ca9159c70085e7110f46ea13a08ad7ebd
ptier: normal
ptier_why: agent-driving prose: plugin/skills/intake/references/audit.md
accepted_tip: e7bb7a4ca9159c70085e7110f46ea13a08ad7ebd
accepted_at: 1795392525.5
pilot_tip: e7bb7a4ca9159c70085e7110f46ea13a08ad7ebd
lane_stop: merged 2026-11-23T00:22:14Z
verified: strong
unproven: [docs, perf-typed]
---
# sampo task audit T-X --from-review FILE: one call records every lens a reviewer's report states
## Raw request
> sampo task audit T-X --from-review FILE: one call records every lens a reviewer's report states
## Interpretation
Part of the shorthand task. fm-reviewer has no Bash, so after each review the lead re-types three audit commands (lens, how, result) from the report it just read; about 300 output tokens per lane round. Reading 1 (chosen): parse the report's '## lens: NAME' sections (verdict line, findings or clean, 'What I tried') into audit rows. Reading 2: give reviewers Bash; ruled out because reviewers stay read-only.
## Assumptions (confidence)
## Acceptance criteria
- [x] given a report with lens sections, --from-review records one audit per lens with the how from 'What I tried' and the result from its findings or 'clean', refuses a report with no lens section, and prints what it recorded — verify with `python3 plugin/tests/run.py test_audit -k FromReview`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first with two fixture reports (clean, with findings); implement in the audit verb
## Resume here
<!-- auto -->
- 2026-11-22T23:59:55Z steps 1/1 done
- git: worktree-agent-aa40ce8713a7b5512; 0 uncommitted
- touched since last checkpoint: plugin/lib/sampo/lanes.py, plugin/lib/sampo/cli.py, plugin/tests/test_audit.py, plugin/skills/intake/references/audit.md
## Docs impact
plugin/skills/intake/references/audit.md (step 6: the --from-review form)
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_audit -k FromReview` → ✗ exit 1 · Ran 7 tests in 8.0s (1 jobs, 16 at a time; slowest: FromReview 1s; cpu 5.4 s) / FAILED (1 classes: test_audit.FromReview) [ran] [tree 9848457b1b1e] [world c30dcdb9a4] (2026-11-22T23:52:16Z)
- (ac 1) `python3 plugin/tests/run.py test_audit -k FromReview` → exit 0 · Ran 11 tests in 3.9s (2 jobs, 16 at a time; slowest: FromReview 2s, FromReviewRows 0s; cpu 2.7 s) / OK [ran] [tree c09eca60a2e5] [world c30dcdb9a4] (2026-11-22T23:53:28Z)
- (step 1) `python3 plugin/tests/run.py test_audit -k FromReview` → exit 0 · Ran 11 tests in 3.9s (2 jobs, 16 at a time; slowest: FromReview 2s, FromReviewRows 0s; cpu 2.7 s) / OK [ran] [tree c09eca60a2e5] [world c30dcdb9a4] (2026-11-22T23:53:28Z)
- (step 1) `python3 plugin/tests/run.py test_audit -k FromReview` → exit 0 · Ran 11 tests in 4.1s (2 jobs, 16 at a time; slowest: FromReview 2s, FromReviewRows 0s; cpu 2.4 s) / OK [ran] [tree c09eca60a2e5] [world c30dcdb9a4] (2026-11-22T23:53:40Z)
- (ac 1) `python3 plugin/tests/run.py test_audit -k FromReview` → exit 0 · Ran 13 tests in 6.6s (2 jobs, 16 at a time; slowest: FromReview 2s, FromReviewRows 0s; cpu 2.7 s) / OK [ran] [tree 393e58ff3e42] [world c30dcdb9a4] (2026-11-22T23:57:19Z)
- (step 1) `python3 plugin/tests/run.py test_audit -k FromReview` → exit 0 · Ran 13 tests in 3.3s (2 jobs, 16 at a time; slowest: FromReview 2s, FromReviewRows 0s; cpu 2.4 s) / OK [ran] [tree cfe90a729cf5] [world c30dcdb9a4] (2026-11-22T23:58:37Z)
- (ac 1) `python3 plugin/tests/run.py test_audit -k FromReview` → exit 0 · Ran 13 tests in 3.9s (2 jobs, 16 at a time; slowest: FromReview 2s, FromReviewRows 0s; cpu 2.6 s) / OK [ran] [tree cfe90a729cf5] [world c30dcdb9a4] (2026-11-22T23:58:44Z)
- (audit self) `fm audit run (claude -p reviewer)` → ok [tree cfe90a729cf5] (2026-11-23T00:01:39Z)
- (ac 1) `python3 plugin/tests/run.py test_audit -k FromReview` → ✗ exit 1 · Ran 14 tests in 6.7s (2 jobs, 16 at a time; slowest: FromReview 2s, FromReviewRows 0s; cpu 2.5 s) / FAILED (2 classes: test_audit.FromReview, test_audit.FromReviewRows) [ran] [tree b3715178aa48] [world c30dcdb9a4] (2026-11-23T00:01:45Z)
- (ac 1) `python3 plugin/tests/run.py test_audit -k FromReview` → exit 0 · Ran 14 tests in 4.2s (2 jobs, 16 at a time; slowest: FromReview 2s, FromReviewRows 0s; cpu 2.8 s) / OK [ran] [tree 6c002d20cc6d] [world c30dcdb9a4] (2026-11-23T00:02:22Z)
- (ac 1) `python3 plugin/tests/run.py test_audit -k FromReview` → exit 0 · Ran 14 tests in 3.4s (2 jobs, 16 at a time; slowest: FromReview 2s, FromReviewRows 0s; cpu 2.5 s) / OK [ran] [tree 6c002d20cc6d] [world c30dcdb9a4] (2026-11-23T00:06:16Z)
- (step 1) `python3 plugin/tests/run.py test_audit` → exit 0 · Ran 23 tests in 40.1s (19 jobs, 16 at a time; slowest: ImportCards 3s, ReviewBeforeTrain 2s, AuditSurvives 2s; cpu 37.0 s; waited 7 s of 40 s wall for a slot (18%), 58 s summed over jobs); 186 more green in the cache / OK [ran] [tree 6c002d20cc6d] [world c30dcdb9a4] (2026-11-23T00:07:01Z)
- (step 1) `python3 plugin/tests/run.py test_cli -k audit` → exit 0 · Ran 6 tests in 11.3s (3 jobs, 16 at a time; slowest: TaskLifecycle 3s, RoundFiveWorkflow 1s, AuditPrep 1s; cpu 3.8 s; waited 9 s of 11 s wall for a slot (77%), 14 s summed over jobs) / OK [ran] [tree 6c002d20cc6d] [world c30dcdb9a4] (2026-11-23T00:07:16Z)
- (audit intent) `lead review of the gate semantics + builder tests (test_audit -k FromReview 14, test_audit 23, test_cli -k audit 6)` → one audit per clean/LOW-only lens; changes-needed lens refused with exit 1 so the gate keeps it missing [tree 6c002d20cc6d] (2026-11-23T00:08:44Z)
- (audit adversary) `lead review of the gate semantics + builder tests (test_audit -k FromReview 14, test_audit 23, test_cli -k audit 6)` → report text untrusted: 256 KB cap, FIFOs/dirs refused, redacted/defanged; a recorded row only for passed lenses so coverage can't be forged from a changes-needed report [tree 6c002d20cc6d] (2026-11-23T00:08:44Z)
- (ac 1) `python3 plugin/tests/run.py test_audit -k FromReview` → exit 0 · Ran 14 tests in 3.4s (2 jobs, 16 at a time; slowest: FromReview 2s, FromReviewRows 0s; cpu 2.4 s) / OK [ran] [tree cb23658e5946] [world c30dcdb9a4] (2026-11-23T00:22:37Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip e7bb7a4ca)` → as recorded before the merge, after lane tip e7bb7a4ca [tree cb23658e5946] (2026-11-23T00:22:37Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip e7bb7a4ca)` → as recorded before the merge, after lane tip e7bb7a4ca [tree cb23658e5946] (2026-11-23T00:22:37Z)
## Log
- 2026-11-22T19:40:42Z created
- 2026-11-22T23:49:41Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5954.builder.md
- 2026-11-22T23:50:25Z focused
- 2026-11-22T23:50:25Z predicted from its closes: 20 min, 1 attempt(s)
- 2026-11-22T23:59:13Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, lenses
- 2026-11-23T00:01:40Z lane pilot: tip moved during review (lane was at 1767b671116c, now 1767b671116c); nothing accepted, rerun the pilot
- 2026-11-23T00:07:32Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-23T00:22:14Z merged worktree-agent-aa40ce8713a7b5512 in merge train
- 2026-11-23T00:22:50Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-23T00:22:57Z done
- 2026-11-23T00:22:57Z land: close commit pending
- 2026-11-23T00:29:47Z committed 132df34c4 (1 file)
- 2026-11-23T00:29:48Z land: close committed
- 2026-11-23T00:29:48Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-aa40ce8713a7b5512
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5952 [PERFORMANCE L, planned, 1 steps] Shorthand that expands: the lead writes terse specs, templates or a cheap model expand them, checked by the same gates
- T-5501 [CLEAN M, planned, 2 steps] The agents lose the old Foreman prefix: sampo:builder, sampo:reviewer, sampo:recon,…
- T-5841 [FEATURE M, active, 3 steps] Review depth map: lenses and model from the process tier, protected-path floor, derived floor and SAMPO_REVIEW_DEPTH=full, printed by…
- decision 2026-10-31: [costly] Tower filing waits for the user's call on the cold-read rule: Missions 5-8's files and the Mission 3-4 critiques stay unfiled after 4-12 pu…
## Close fields
CHANGELOG: sampo task audit ID --from-review FILE records one audit per reviewer lens section, its How from What I tried and its Result from the findings or clean (T-5954)
TITLE: sampo task audit --from-review records a reviewer report's lens audits (T-5954)
LESSON: a verb that re-types what the lead just read costs a round of tokens per lane: let the verb read the report it names
NUMBERS: lead re-typed commands per lane round: 3 audit calls (about 300 output tokens) → 1 call (--from-review FILE) (counted from the verb's arguments; not timed)
DOCS: plugin/skills/intake/references/audit.md (step 6: the --from-review form)
LENSES: cost: one call per report, at most 7 brief load/saves; error: refused paths write nothing, fails closed; races: tree id read before the lock, as the hand verb does; test: `test_from_review_records_the_findings_as_the_result` fails without the change; input: report path and text, redacted, defanged, size-capped.
## Measurements
lead re-typed commands per lane round: 3 audit calls (about 300 output tokens) → 1 call (--from-review FILE) (counted from the verb's arguments; not timed)
## Lessons
- a verb that re-types what the lead just read costs a round of tokens per lane: let the verb read the report it names
## Files touched
- plugin/tests/test_audit.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/cli.py
- plugin/skills/intake/references/audit.md
