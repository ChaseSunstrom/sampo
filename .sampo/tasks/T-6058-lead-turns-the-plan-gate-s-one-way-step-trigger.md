---
id: T-6058
type: PERFORMANCE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-23T00:42:12Z
updated: 2026-11-23T01:36:55Z
asked: derived
builder_model: sonnet
base: a44f319dd2b3a62d788b45e8f1e56ed03ec7bb73
base_tree: 18d3b07c2cef4c2f97143c7edd3bf12f24309b96
predict_minutes: 22
predict_attempts: 1
plan0_at: 2026-11-23T00:45:20Z
plan0_scope: []
base_note: Calibration: this plan states Choice 75% where PERFORMANCE S closes (87) held on the first finish 100% of the time: 25 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
pilot_for: 2026-11-23T01:22:32Z
review_tree: 99c7560986a4
pilot_tip: a7eece10257b072bba9958c4e5c22d9827e9126c
pilot_done_for: 2026-11-23T01:22:32Z
pilot_done_tip: a7eece10257b072bba9958c4e5c22d9827e9126c
pilot_outcome: changes
builder_returned: 2026-11-23T01:22:32Z
reviewed_tip: a7eece10257b072bba9958c4e5c22d9827e9126c
ptier: small
ptier_why: claimed S
accepted_tip: a7eece10257b072bba9958c4e5c22d9827e9126c
accepted_at: 1795397009.4
lane_stop: merged 2026-11-23T01:30:40Z
verified: strong
unproven: [docs, perf-typed]
---
# Lead turns: the plan gate's one-way-step trigger fires on prose words ('merge',…
## Raw request
> Lead turns: the plan gate's one-way-step trigger fires on prose words ('merge', 'publish') in steps and criteria and demands a cold rival read (T-6036 replanned twice for wording); trigger on real one-way actions only (ship/release/push verbs in verify commands, release scope globs), never on prose
## Interpretation
The plan gate's one-way-step trigger reads prose words ('merge', 'publish') in steps and criteria and demands a cold rival read; T-6036 (a brainstorm) was replanned twice for wording. T-4723 was folded into T-4712 for the same misread, so the class is still open. Reading 1 (chosen): a step is one-way only when it carries a real one-way action: a verify or step command running ship/release/push/tag/publish verbs, a release-scoped glob, or a task type that ships; prose mentions never count. Reading 2: drop the one-way trigger; ruled out, a real release still needs a cold read.
## Assumptions (confidence)
## Acceptance criteria
- [x] the plan gate flags a one-way step only for a real one-way action (ship/release/push/tag/publish verbs inside a command, a release scope glob, or a step that starts with an explicit release imperative); prose mentions of merge/publish/push elsewhere in steps or criteria do not trigger a rival read — verify with `python3 plugin/tests/run.py test_planning -k OneWayAction`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: the trigger in core.py (find the 'one-way step' text and its word list) and the plan's parsed commands (criteria 'text :: cmd'); match verbs only inside commands and scope globs. fails if: a real one-way step is written only in prose ('push the release'): keep a short list of explicit imperative forms at step start ('ship', 'release', 'push to'), not anywhere in the sentence. 2) Ask the model whether a step is one-way. fails if: a model call per plan. 3) Do less: drop 'merge' and 'publish' from the list. fails if: the next word misfires. Choice 1 (75%).
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first: prose mentions pass, real command/scope one-way steps flagged; find the module testing the one-way trigger (grep plugin/tests for 'one-way step') and fix the verify with sampo task ac ID edit 1 --verify if not test_planning
2. [x] core: one-way detection from commands, scope and leading imperatives only
## Resume here
<!-- auto -->
- 2026-11-23T01:17:12Z steps 2/2 done
- git: worktree-agent-af7d52bb807f60a15; 1 uncommitted: plugin/tests/test_planning.py
- touched since last checkpoint: plugin/tests/test_planning.py
## Docs impact
docs/map/files-lib-4.md (the one-way step line)
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_planning -k OneWayAction` → exit 0 · Ran 6 tests in 2.0s (1 jobs, 16 at a time; slowest: OneWayAction 0s; cpu 1.2 s) / OK [ran] [tree 3974a9827f68] [world c30dcdb9a4] (2026-11-23T00:53:34Z)
- (step 2) `python3 plugin/tests/run.py test_plan_gate_reads test_second test_close_one_view` → exit 0 · Ran 70 tests in 151.7s (28 jobs, 16 at a time; slowest: TestsOnlyClaim 5s, Reviewed 5s, TheView 4s; cpu 57.3 s; waited 123 s of 152 s wall for a slot (81%), 1179 s summed over jobs); 47 more green in the cache / OK [ran] [tree 3974a9827f68] [world c30dcdb9a4] (2026-11-23T00:56:06Z)
- (step 2) `python3 plugin/tests/run.py test_planning -k OneWayAction` → exit 0 · Ran 8 tests in 1.6s (1 jobs, 16 at a time; slowest: OneWayAction 0s; cpu 1.1 s) / OK [ran] [tree 6dcd6c089f9b] [world c30dcdb9a4] (2026-11-23T01:08:31Z)
- (ac 1) `python3 plugin/tests/run.py test_planning -k OneWayAction 2>&1 | grep -E "^(FAIL|ERROR|Ran|OK)|Assertion"` → ✗ exit 1 · Ran 11 tests in 1.5s (1 jobs, 16 at a time; slowest: OneWayAction 0s; cpu 1.3 s) / FAILED (1 classes: test_planning.OneWayAction) [ran] [tree 667bac20d85d] [world c30dcdb9a4] (2026-11-23T01:18:30Z)
- (ac 1) `python3 plugin/tests/run.py test_planning -k OneWayAction 2>&1 | grep -E "^(FAIL|ERROR|Ran|OK)|Assertion"` → ✗ exit 1 · Ran 11 tests in 1.6s (1 jobs, 16 at a time; slowest: OneWayAction 0s; cpu 1.2 s) / FAILED (1 classes: test_planning.OneWayAction) [ran] [tree 3d751ae1b718] [world c30dcdb9a4] (2026-11-23T01:18:42Z)
- (ac 1) `python3 plugin/tests/run.py test_planning -k OneWayAction 2>&1 | grep -E "^(FAIL|ERROR|Ran|OK)|Assertion"` → exit 0 · Ran 11 tests in 1.5s (1 jobs, 16 at a time; slowest: OneWayAction 0s; cpu 1.2 s) / OK [ran] [tree 99c7560986a4] [world c30dcdb9a4] (2026-11-23T01:18:49Z)
- (step 1) `python3 plugin/tests/run.py test_planning -k OneWayAction` → exit 0 · Ran 11 tests in 7.9s (1 jobs, 16 at a time; slowest: OneWayAction 0s; cpu 1.2 s; waited 6 s of 8 s wall for a slot (77%), 6 s summed over jobs) / OK [ran] [tree 99c7560986a4] [world c30dcdb9a4] (2026-11-23T01:22:20Z)
- (audit intent) `pilot 5-lens review, round-2 HIGH fixed by the builder (code-like backtick exemption only, fail toward holding)` → ok [tree 99c7560986a4] (2026-11-23T01:23:26Z)
- (audit edge) `force-push spellings, lead-ins and data-path drops covered by 3 new red-first tests; 492 related tests green` → ok [tree 99c7560986a4] (2026-11-23T01:23:26Z)
- (audit maintainer) `one shared _LEAD_IN, bounded regexes, no I/O` → ok [tree 99c7560986a4] (2026-11-23T01:23:27Z)
- (ac 1) `python3 plugin/tests/run.py test_planning -k OneWayAction` → exit 0 · Ran 11 tests in 1.5s (1 jobs, 16 at a time; slowest: OneWayAction 0s; cpu 1.1 s) / OK [ran] [tree ea413cae415e] [world c30dcdb9a4] (2026-11-23T01:30:52Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a7eece102)` → as recorded before the merge, after lane tip a7eece102 [tree ea413cae415e] (2026-11-23T01:30:52Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a7eece102)` → as recorded before the merge, after lane tip a7eece102 [tree ea413cae415e] (2026-11-23T01:30:52Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a7eece102)` → as recorded before the merge, after lane tip a7eece102 [tree ea413cae415e] (2026-11-23T01:30:52Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a7eece102)` → as recorded before the merge, after lane tip a7eece102 [tree ea413cae415e] (2026-11-23T01:30:52Z)
## Log
- 2026-11-23T00:42:12Z created
- 2026-11-23T00:43:52Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6058.builder.md
- 2026-11-23T00:45:20Z focused
- 2026-11-23T00:45:20Z predicted from its closes: 22 min, 1 attempt(s)
- 2026-11-23T00:56:22Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, lenses
- 2026-11-23T01:08:40Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-23T01:20:28Z lane pilot: its builder has not returned
- 2026-11-23T01:22:32Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-23T01:30:40Z merged worktree-agent-af7d52bb807f60a15 in merge train
- 2026-11-23T01:31:04Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-23T01:31:08Z done
- 2026-11-23T01:31:08Z land: close commit pending
- 2026-11-23T01:36:53Z committed 02d405f0b (1 file)
- 2026-11-23T01:36:55Z land: close committed
- 2026-11-23T01:36:55Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-af7d52bb807f60a15
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4712 [FIX S, done, 1 steps] The plan gate reads '(2) …' inside option 1's own text as the start of option 2 and then… — lesson: A word hit is only a pre-filter; decide…
- research T-4712-review: Verdict: return to builder.** I read the code only and ran no tests. Findings 1–4 are should-fix and 5–9 are nits. I found no blocker, because th…
- T-4723 [FIX S, dropped, 0 steps] The planning gate asked T-4719 (a test-only fix to a test's hook) for a cold rival read…
- decision 2026-11-01: [costly] [cites: user steer 2026-11-01: cross-cutting review, gap map redraw, lean substance, proof before presentation, sealed prediction and blind…
- the similar finished task took 1 steps
## Close fields
CHANGELOG: The plan gate holds a step for a cold rival read only for a real one-way action (a ship, tag, publish or push command in a step or verify, a step opening with a release imperative, a dist or releases scope), no longer for 'merge' or 'publish' in prose (T-6058).
TITLE: Plan gate: a step is one-way by its action, never by a prose word (T-6058)
LESSON: A trigger that reads a word anywhere in prose misfires on every description of the action; read the command or the leading imperative, and keep prose out of the signal.
NUMBERS: none: a gate-rule change, no measured metric
DOCS: docs/map/files-lib-4.md (the one-way step line)
LENSES: cost: one regex pass per step and verify, no model call, ~100 agents negligible; error: stub briefs without `acceptance` or `meta` are guarded, and an unmatched step reads two-way (fails open, as before); races: none; test: `test_planning.OneWayAction.test_a_prose_word_in_a_step_or_a_criterion_holds_nothing`; input: step and verify text are matched by anchored regexes, nothing is executed.
## Measurements
none: a gate-rule change, no measured metric
## Lessons
- A trigger that reads a word anywhere in prose misfires on every description of the action; read the command or the leading imperative, and keep prose out of the signal.
## Files touched
- plugin/lib/sampo/core.py
- plugin/tests/test_planning.py
- plugin/tests/test_close_one_view.py
- plugin/tests/test_plan_gate_reads.py
- plugin/tests/test_second.py
- docs/map/files-lib-4.md
