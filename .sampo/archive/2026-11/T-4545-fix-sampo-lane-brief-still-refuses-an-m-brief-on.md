---
id: T-4545
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-13T07:09:24Z
updated: 2026-11-14T01:05:55Z
builder_model: haiku
base: 686e4ba10f014c1da615a4067daac65f4da396a0
base_tree: 36184d2a89950d0cbb7089590cee37a5f49ea14c
predict_minutes: 35
predict_attempts: 1
plan0_at: 2026-11-13T15:17:27Z
plan0_scope: []
builder_returned: 2026-11-13T15:24:07Z
lane_stop: merged 2026-11-13T16:26:44Z
lane_verified: d596692bd7ea3f4f569224a6df5cfbcf23fc78f9
inferred_deps: [T-4492, T-4536]
inferred_why: T-4492: named in its request; T-4536: named in its request
group: lane brief refused one piece at a time
verified: strong
unproven: [meaning]
---
# FIX: sampo lane brief still refuses an M brief one missing piece at a time after T-4492:…
## Raw request
> FIX: sampo lane brief still refuses an M brief one missing piece at a time after T-4492: T-4536 on 2026-11-13 took four rounds (Interpretation; then 'Approach names 0 options' because the section name was written with its bracket; then 'no likely outcome' plus use-what-exists; then do-less plus the rival read). Name every missing piece of the whole brief in the first refusal, and accept the section by its heading as the brief prints it
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] sampo lane brief on an M brief missing several pieces names every missing piece in its first refusal (interpretation readings, each approach rule: 3+ options, outcome per option, use-what-exists, do-less, confidence or rival read, criterion, step), and the Approach section is accepted when set by the heading as the brief prints it ('Approach (options → choice → why)') as well as by 'Approach' — verify with `python3 plugin/tests/run.py test_brief_refusal_whole`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] failing tests in plugin/tests/test_brief_refusal_whole.py (an empty M brief: one refusal lists all pieces; a brief fixed for all listed pieces passes on the next try; the long heading sets the same section), then the fix where lane brief collects its gaps; T-4492 landed a first part, read it first
## Resume here
<!-- auto -->
- 2026-11-13T15:20:32Z step 1/1: failing tests in plugin/tests/test_brief_refusal_whole.py (an empty M brief: one refusal lists all pieces; a brief fixed for all listed pieces passes on the next try; the long heading sets the same section), then the fix where lane brief collects its gaps; T-4492 landed a first part, read it first
- git: worktree-agent-aec0dc0f3d6324494; 2 uncommitted: plugin/lib/sampo/core.py, plugin/tests/test_brief_refusal_whole.py
- touched since last checkpoint: plugin/tests/test_brief_refusal_whole.py, plugin/lib/sampo/core.py
## Docs impact
none: the change is in gap text and section lookup; no user-facing doc names those rules.
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_brief_refusal_whole` → ✗ exit 1 · Ran 4 tests in 3.2s (1 jobs, 8 at a time; slowest: WholeRefusal 1s; cpu 3.0 s) / FAILED (1 classes: test_brief_refusal_whole.WholeRefusal) [ran] [tree 56d2dcea8523] [world c30dcdb9a4] (2026-11-13T15:19:13Z)
- (ac 1) `python3 plugin/tests/run.py test_brief_refusal_whole` → ✗ exit 1 · Ran 4 tests in 1.6s (1 jobs, 8 at a time; slowest: WholeRefusal 1s; cpu 1.4 s) / FAILED (1 classes: test_brief_refusal_whole.WholeRefusal) [ran] [tree 8e9752c5eff6] [world c30dcdb9a4] (2026-11-13T15:19:34Z)
- (ac 1) `python3 plugin/tests/run.py test_brief_refusal_whole` → ✗ exit 1 · Ran 5 tests in 1.8s (1 jobs, 8 at a time; slowest: WholeRefusal 1s; cpu 1.5 s) / FAILED (1 classes: test_brief_refusal_whole.WholeRefusal) [ran] [tree 51f0c06259f7] [world c30dcdb9a4] (2026-11-13T15:20:17Z)
- (step 1) `python3 plugin/tests/run.py test_brief_refusal_whole` → ✗ exit 1 · Ran 5 tests in 2.0s (1 jobs, 8 at a time; slowest: WholeRefusal 1s; cpu 1.7 s) / FAILED (1 classes: test_brief_refusal_whole.WholeRefusal) [ran] [tree 51f0c06259f7] [world c30dcdb9a4] (2026-11-13T15:20:23Z)
- (ac 1) `python3 plugin/tests/run.py test_brief_refusal_whole` → exit 0 · Ran 5 tests in 6.7s (1 jobs, 8 at a time; slowest: WholeRefusal 2s; cpu 4.1 s) / OK [ran] [tree ec9521915242] [world c30dcdb9a4] (2026-11-13T15:21:16Z)
- (step 1) `python3 plugin/tests/run.py test_brief_refusal_whole` → exit 0 · Ran 0 tests in 1.3s (0 jobs, 8 at a time; slowest: ; cpu 1.0 s); 5 more green in the cache / OK [ran] [tree ec9521915242] [world c30dcdb9a4] (2026-11-13T15:21:20Z)
- (audit intent) `read the builder's report for commit 18976f7f0 against the four rounds T-4536's brief took on 2026-11-13` → the use-what-exists and do-less gaps were keyed on the parsed options, which are empty exactly when the Approach has none, so they waited for a later refusal; they now key on the section text, and a section is found and set by its short heading as well as the long one [tree d8b8c0e40e7f] (2026-11-13T15:27:32Z)
- (audit edge) `asked about two headings with the same short form and an Approach with prose but no numbered options` → the first heading wins and no brief template has such a pair; a prose Approach now gets all its gaps in one refusal [tree d8b8c0e40e7f] (2026-11-13T15:27:32Z)
- (audit adversary) `asked whether the wider rule refuses briefs that passed before` → it applies the two gaps to any non-empty Approach; test_planning, test_core, test_big_plan and test_builder (274 tests) and test_brief_refusal_whole, test_lanes, test_suite_hygiene, test_selfcheck with the shape modules (687 tests) are green at the commit, run by the builder; step 1's evidence was partly from the test cache [tree d8b8c0e40e7f] (2026-11-13T15:27:33Z)
- (ac 1) `python3 plugin/tests/run.py test_brief_refusal_whole` → exit 0 · Ran 5 tests in 3.9s (1 jobs, 8 at a time; slowest: WholeRefusal 1s; cpu 3.6 s) / OK [ran] [tree 8a9bed62930a] [world c30dcdb9a4] (2026-11-14T01:05:35Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 18976f7f0)` → as recorded before the merge, after lane tip 18976f7f0 [tree 8a9bed62930a] (2026-11-14T01:05:35Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 18976f7f0)` → as recorded before the merge, after lane tip 18976f7f0 [tree 8a9bed62930a] (2026-11-14T01:05:35Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 18976f7f0)` → as recorded before the merge, after lane tip 18976f7f0 [tree 8a9bed62930a] (2026-11-14T01:05:35Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 18976f7f0)` → as recorded before the merge, after lane tip 18976f7f0 [tree 8a9bed62930a] (2026-11-14T01:05:35Z)
## Log
- 2026-11-13T07:09:24Z created
- 2026-11-13T15:17:12Z planned: it has criteria and steps
- 2026-11-13T15:17:15Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4545.builder.md
- 2026-11-13T15:17:27Z focused
- 2026-11-13T15:17:27Z predicted from its closes: 35 min, 1 attempt(s)
- 2026-11-13T15:24:08Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-13T16:26:44Z merged worktree-agent-aec0dc0f3d6324494 in merge train
- 2026-11-13T16:54:57Z verified: the full suite is green on b6484e4de, which contains d596692bd
- 2026-11-14T01:05:45Z done
- 2026-11-14T01:05:48Z committed 0b3034b0b (1 file)
- 2026-11-14T01:05:55Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-aec0dc0f3d6324494
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4492 [FIX S, active, 1 steps] Sampo lane brief refuses an M brief one missing piece at a time (Approach options, then…
- T-4084 [FIX S, dropped, 0 steps] FIX: sampo focus's planning gate names one missing piece per refusal (T-3485 took 5…
- research T-2335-review: Changes needed, but only for the MEDIUM items. I read the code and could not run it; no shell was available. The 9 PlanContent tests are green in…
- decision 2026-11-09: Recommendation: build on the substrate Sampo already runs (bus, second/rival, Kalevala towers, leases) rather than a new orchestration layer, cheape…
## Close fields
CHANGELOG: `sampo lane brief` names every missing piece of an M brief in its first refusal, and accepts the Approach section by its short heading as well as the long one (T-4545).
TITLE: FIX: sampo lane brief names every missing M-brief piece at once (T-4545)
LESSON: a gap rule guarded by a collection that is empty exactly when the rule applies hides the rule; guard on the source text instead.
NUMBERS: M-brief refusals to fix an empty Approach: 3 → 1 (the new test's refusal count, measured by the empty-brief test).
DOCS: none: the change is in gap text and section lookup; no user-facing doc names those rules.
## Measurements
M-brief refusals to fix an empty Approach: 3 → 1 (the new test's refusal count, measured by the empty-brief test).
## Lessons
- a gap rule guarded by a collection that is empty exactly when the rule applies hides the rule; guard on the source text instead.
## Plan gaps
- failed first: step 1 failing tests in plugin/tests/test_brief_refusal_whole.py (an empty M brief: one refusal lists all …
## Files touched
- plugin/tests/test_brief_refusal_whole.py
- plugin/lib/sampo/core.py
