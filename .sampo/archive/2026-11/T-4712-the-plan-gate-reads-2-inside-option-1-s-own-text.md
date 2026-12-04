---
id: T-4712
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-15T12:55:38Z
updated: 2026-11-15T18:35:18Z
builder_model: haiku
base: efe3bb20014b66be59187c612b4e8593d28095bc
base_tree: f92c82f9a3b46cc2254a47df4f20a7bfa3184e87
predict_minutes: 24
predict_attempts: 1
plan0_at: 2026-11-15T15:37:37Z
plan0_scope: []
builder_returned: 2026-11-15T17:00:00Z
lane_stop: merged 2026-11-15T18:08:31Z
verified: strong
unproven: [docs]
lane_verified: aff7c17b575117b49d92f041c04d03aa8658f93d
---
# The plan gate reads '(2) …' inside option 1's own text as the start of option 2 and then…
## Raw request
> the plan gate reads '(2) …' inside option 1's own text as the start of option 2 and then refuses the plan for 'option 1 has no likely outcome or failure mode' (T-4692, 2026-11-15): options start only at a line or sentence start, and the refusal should quote what it took as each option's text
## Interpretation
Two misreads by the planning gate on 2026-11-15, one task because both are the gate reading a plan by surface marks. First (T-4692): an Approach whose option 1 contained an inner numbered list was refused as 'option 1 has no likely outcome or failure mode' because a parenthesised 2 inside option 1's own text was taken as the start of option 2. Second (T-4719, folded in from T-4723): a test-only S fix was held for a cold rival read as 'a one-way step (release)' because its title held the words push and ship; the rival read cost a model call and eight dissent lines to resolve for a change to one test file. Wanted: options start only where an option marker opens a line or a sentence (after a full stop or at the section's start), never mid-sentence, and a refusal about an option quotes the first words of what it took as each option's text so the author sees the split; the one-way read comes from what the plan's steps and commands do (a publish, a delete outside the project, a migration), and a task whose scope and changed files are tests only is never one-way by title words. Where the gate already asks a model to judge a plan, the one-way question goes to it with the steps; the word list is at most a pre-filter that can only send a plan to the model, never decide alone. Reading two (ruled out): loosen the gate generally; it catches real one-way steps. Reading three (ruled out): only document the option format; the misread cost a refusal on a correct plan.
## Assumptions (confidence)
## Acceptance criteria
- [x] an option whose own text holds an inner numbered list is one option, and a refusal about an option quotes each option's opening words — verify with `python3 plugin/tests/run.py test_plan_gate_reads`
- [x] a test-only fix is not held as one-way for words in its title; a plan with a publishing or outside-deleting step still is — verify with `python3 plugin/tests/run.py test_plan_gate_reads`
## Non-goals
No weakening for plans whose steps publish, delete outside the project or migrate data; no new word lists that decide meaning alone; no change to the rival read itself.
## Approach (options → choice → why)
Option A: use what exists: find the option splitter and the one-way detector (grep the gate's messages 'has no likely outcome' and 'one-way step' under plugin/lib/sampo), their tests, and any model-judged plan read already there. Failing tests first from the two real texts: T-4692's Approach as first written (in ~/.cache is not readable to you: rebuild it from the task's log in sampo task show T-4692, or write an equivalent with an inner numbered list in option 1) passes the option check; a refusal quotes each option's opening words; T-4719's title and plan (sampo task show T-4719) is not one-way; a plan with a step that runs sampo ship or deletes outside the project still is; then a replay: list the one-way verdicts over the last 200 tasks before and after, and report which changed. Likely outcome: 60 lines in the gate module and its tests. fails if: the one-way read has no access to steps at the time it runs (then read the steps' text it does have, and the scope globs). Option B: only the option splitter. Likely outcome: half the misreads gone. fails if: title-word one-way holds keep costing rival reads. Option C: do less: reword the messages. fails if: correct plans are still refused. Choice A (80%).
## Risks and rollback
Risk: a real one-way step named only in the title is no longer caught (the replay over 200 tasks lists every verdict that changes; each is read and reported). Rollback: revert the commits.
## Execution prompt
## Steps
1. [x] failing tests from the two real plans, the fixes, the 200-task replay with each changed verdict listed; modules green; map note
## Resume here
<!-- auto -->
- 2026-11-15T16:57:44Z steps 1/1 done
- git: worktree-agent-ad954104a0568053d; 5 uncommitted: docs/map/files-lib-4.md, plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/tests/test_close_one_view.py, plugin/tests/test_plan_gate_reads.py
- touched since last checkpoint: plugin/tests/test_close_one_view.py, plugin/lib/sampo/core.py, plugin/lib/sampo/cli.py, plugin/tests/test_plan_gate_reads.py, .fm-scratch/replay.py, docs/map/files-lib-4.md
## Docs impact
docs/map/files-lib-4.md (rival_gap line: the `_tests_only` rule and the option-start rule)
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_plan_gate_reads` → exit 0 · Ran 11 tests in 3.2s (2 jobs, 8 at a time; slowest: OptionSplit 0s, OneWayByStructure 0s; cpu 3.0 s) / OK [ran] [tree 9d1189f47308] [world c30dcdb9a4] (2026-11-15T15:40:43Z)
- (ac 2) `python3 plugin/tests/run.py test_plan_gate_reads` → exit 0 · Ran 11 tests in 3.2s (2 jobs, 8 at a time; slowest: OptionSplit 0s, OneWayByStructure 0s; cpu 3.0 s) / OK [ran] [tree 9d1189f47308] [world c30dcdb9a4] (2026-11-15T15:40:43Z)
- (step 1) `python3 plugin/tests/run.py test_plan_gate_reads` → exit 0 · Ran 11 tests in 3.2s (2 jobs, 8 at a time; slowest: OptionSplit 0s, OneWayByStructure 0s; cpu 3.0 s) / OK [ran] [tree 9d1189f47308] [world c30dcdb9a4] (2026-11-15T15:40:43Z)
- (ac 1) `python3 plugin/tests/run.py test_plan_gate_reads` → ✗ exit 1 · Ran 12 tests in 7.3s (2 jobs, 8 at a time; slowest: OptionSplit 0s, OneWayByStructure 0s; cpu 4.6 s) / FAILED (1 classes: test_plan_gate_reads.OneWayByStructure) [ran] [tree a140e2476b0f] [world c30dcdb9a4] (2026-11-15T15:44:57Z)
- (ac 2) `python3 plugin/tests/run.py test_plan_gate_reads` → ✗ exit 1 · Ran 12 tests in 7.3s (2 jobs, 8 at a time; slowest: OptionSplit 0s, OneWayByStructure 0s; cpu 4.6 s) / FAILED (1 classes: test_plan_gate_reads.OneWayByStructure) [ran] [tree a140e2476b0f] [world c30dcdb9a4] (2026-11-15T15:44:57Z)
- (ac 1) `python3 plugin/tests/run.py test_plan_gate_reads` → exit 0 · Ran 7 tests in 8.1s (1 jobs, 8 at a time; slowest: OneWayByStructure 0s; cpu 4.2 s); 5 more green in the cache / OK [ran] [tree e54f97d30dc1] [world c30dcdb9a4] (2026-11-15T15:45:11Z)
- (ac 2) `python3 plugin/tests/run.py test_plan_gate_reads` → exit 0 · Ran 7 tests in 8.1s (1 jobs, 8 at a time; slowest: OneWayByStructure 0s; cpu 4.2 s); 5 more green in the cache / OK [ran] [tree e54f97d30dc1] [world c30dcdb9a4] (2026-11-15T15:45:11Z)
- (step 1) `python3 plugin/tests/run.py test_plan_gate_reads` → exit 0 · Ran 0 tests in 1.5s (0 jobs, 8 at a time; slowest: ; cpu 1.2 s); 12 more green in the cache / OK [ran] [tree f0db788c43de] [world c30dcdb9a4] (2026-11-15T15:49:36Z)
- (step 1) `python3 plugin/tests/run.py test_close_one_view` → exit 0 · Ran 32 tests in 21.9s (8 jobs, 8 at a time; slowest: TestsOnlyClaim 4s, TheView 3s, Scaffolding 2s; cpu 15.7 s; waited 16 s of 22 s wall for a slot (74%), 70 s summed over jobs); 6 more green in the cache / OK [ran] [tree b61763eddb48] [world c30dcdb9a4] (2026-11-15T16:10:24Z)
- (audit intent) `read the builder's report and replay` → the ask was the two plan-gate misreads of today: an inner numbered list no longer splits an option and refusals quote each option's opening words; a test-only fix is not held one-way for a title or step word [tree fad6560d6949] (2026-11-15T16:26:50Z)
- (audit edge) `the replay over 4,727 briefs: 106 one-way verdicts to 103, each change read` → T-1290's shape (a non-test edit that reads test-only) is let through at plan time and refused at close when the change touches a non-test file; a step that runs a ship blocks the waiver [tree fad6560d6949] (2026-11-15T16:26:50Z)
- (audit adversary) `asked what still rests on words` → words can only keep a hold, never drop one; the waiver is decided from verify commands, scope and step paths and held to the real change at close [tree fad6560d6949] (2026-11-15T16:26:51Z)
- (step 1) `python3 plugin/tests/run.py test_plan_gate_reads test_close_one_view` → exit 0 · Ran 59 tests in 18.0s (11 jobs, 8 at a time; slowest: TestsOnlyClaim 2s, TheView 2s, Deleted 2s; cpu 16.2 s; waited 13 s of 18 s wall for a slot (71%), 56 s summed over jobs) / OK [ran] [tree ca28ad4d1ca1] [world c30dcdb9a4] (2026-11-15T16:56:21Z)
- (audit self) `one reviewer pass (return to builder), then the builder's round on six findings` → waiver needs positive evidence (stated tests-only scope or a test path in the step); every verify part must itself be a test run; re-focus keeps the record; done and finish both check and fail closed; replay 106 to 105 one-way holds over 4,730 briefs: T-4719's own shape is held again unless its plan names a test file or a tests-only scope [tree 3631704eaad2] (2026-11-15T17:01:31Z)
- (ac 1) `python3 plugin/tests/run.py test_plan_gate_reads` → exit 0 · Ran 0 tests in 2.3s (0 jobs, 8 at a time; slowest: ; cpu 1.7 s); 17 more green in the cache / OK [ran] [tree 472865d4a281] [world c30dcdb9a4] (2026-11-15T18:09:56Z)
- (ac 2) `python3 plugin/tests/run.py test_plan_gate_reads` → exit 0 · Ran 0 tests in 2.3s (0 jobs, 8 at a time; slowest: ; cpu 1.7 s); 17 more green in the cache / OK [ran] [tree 472865d4a281] [world c30dcdb9a4] (2026-11-15T18:09:56Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 9d2d66cd9)` → as recorded before the merge, after lane tip 9d2d66cd9 [tree 472865d4a281] (2026-11-15T18:09:56Z)
## Log
- 2026-11-15T12:55:38Z created
- 2026-11-15T15:37:15Z planned: it has criteria and steps
- 2026-11-15T15:37:17Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4712.builder.md
- 2026-11-15T15:37:37Z focused
- 2026-11-15T15:37:37Z predicted from its closes: 24 min, 1 attempt(s)
- 2026-11-15T16:02:31Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-15T16:03:29Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-15T16:04:50Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-15T16:24:19Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-15T17:00:00Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-15T18:08:31Z merged worktree-agent-ad954104a0568053d in merge train
- 2026-11-15T18:10:17Z done
- 2026-11-15T18:10:24Z committed 971e27792 (1 file)
- 2026-11-15T18:10:28Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ad954104a0568053d
- 2026-11-15T18:35:18Z verified: the full suite is green on 178fdfa34, which contains aff7c17b5
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4295 [FEATURE M, done, 3 steps] FEATURE: sampo code closes a request for an end state after part of it: in the three-arm… — lesson: A step that follows an already-file…
- T-4723 [FIX S, dropped, 0 steps] The planning gate asked T-4719 (a test-only fix to a test's hook) for a cold rival read…
- research orchestration-2026-11-08: Question: would it be good to have orchestrators managing orchestrators, agents messaging each other, small models and [stale: plugin/…
- decision 2026-11-01: [costly] [cites: user steer 2026-11-01: cross-cutting review, gap map redraw, lean substance, proof before presentation, sealed prediction and blind…
- similar past tasks were M: consider --tier M
## Close fields
CHANGELOG: The plan gate no longer reads an inner "(1) … (2) …" list as new options and quotes each option's opening words when it refuses, and a test-only fix is no longer held as one-way for a word like "release" in a step (T-4712)
TITLE: The plan gate reads options and one-way steps by structure, not marks or verbs (T-4712)
LESSON: A word hit is only a pre-filter; decide what a plan does from its structure (scope, paths, verify commands), and make a refusal quote what it read so the author can see a misread.
NUMBERS: one-way verdicts over 4,724 briefs: 106 → 103 (replay of old vs new `_one_way`; T-4719, T-1790 and T-1290 dropped)
DOCS: docs/map/files-lib-4.md (rival_gap line: the `_tests_only` rule and the option-start rule)
## Measurements
one-way verdicts over 4,724 briefs: 106 → 103 (replay of old vs new `_one_way`; T-4719, T-1790 and T-1290 dropped)
## Lessons
- A word hit is only a pre-filter; decide what a plan does from its structure (scope, paths, verify commands), and make a refusal quote what it read so the author can see a misread.
## Files touched
- plugin/tests/test_plan_gate_reads.py
- plugin/lib/sampo/core.py
- .fm-scratch/replay.py
- docs/map/files-lib-4.md
- plugin/lib/sampo/cli.py
- plugin/tests/test_close_one_view.py
