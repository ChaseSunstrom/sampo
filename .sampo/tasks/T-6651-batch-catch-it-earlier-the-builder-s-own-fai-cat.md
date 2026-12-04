---
id: T-6651
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/agents/fm-builder.md, plugin/lib/sampo/hooks.py, plugin/lib/sampo/release.py, plugin/lib/sampo/docs.py, plugin/tests/test_builder.py, plugin/tests/test_builder_wide_check.py, plugin/tests/test_builder_mark.py]
depends_on: []
source: followup
created: 2026-11-26T01:50:05Z
updated: 2026-12-01T08:37:59Z
asked: derived
batch: [T-3459, T-3461, T-3552, T-3561, T-3652, T-3653, T-3655, T-3657]
planned_by: run-plan
plan_verify: [python3 -m pytest plugin/tests/test_builder.py -q, python3 -m pytest plugin/tests/test_builder_wide_check.py -q]
---
# Batch: Catch it earlier: the builder's own fai…; Catch it earlier: the builder's own fai…; Catch it earlier: the builde…
## Raw request
> T-3459: T-3452 (A doc named in passing in a task's Docs impact is claimed as the task's own once the…) wasn't caught before it shipped: the builder's own failing test before the fix, then the lane review; no earlier gate covered this path (see the brief's Regression test)
> T-3461: T-3446 (The post-merge suite reverts a merge whose red classes are red at its parent too…) wasn't caught before it shipped: the builder's own failing test before the fix, then the lane review; no earlier gate covered this path (see the brief's Regression test)
> T-3552: T-3519 (Builders hit the brief guard 140 times today, 113 on files inside lane worktrees with no…) wasn't caught before it shipped: the builder's own failing test before the fix, then the lane review; no earlier gate covered this path (see the brief's Regression test)
> T-3561: T-3468 (Sampo ship reruns the whole suite (20 min at -j 6) on a tree that differs from the…) wasn't caught before it shipped: the builder's own failing test before the fix, then the lane review; no earlier gate covered this path (see the brief's Regression test)
> T-3652: T-3537 (The Ward refused merging the build branch into a lane from inside that lane 5 times…) wasn't caught before it shipped: the builder's own failing test before the fix, then the lane review; no earlier gate covered this path (see the brief's Regression test)
> T-3653: T-3534 (The brief guard's refusal (96+10 fires of brief:path-py/md today, 14 on worktree paths)…) wasn't caught before it shipped: the builder's own failing test before the fix, then the lane review; no earlier gate covered this path (see the brief's Regression test)
> T-3655: T-3535 (139 hook errors swallowed in 24 h (122 in builders), the latest a LockTimeout on the…) wasn't caught before it shipped: the builder's own failing test before the fix, then the lane review; no earlier gate covered this path (see the brief's Regression test)
> T-3657: T-3609 (_mark_builder (hooks.py ~4854) loses the builder-return mark when the project lock is…) wasn't caught before it shipped: the builder's own failing test before the fix, then the lane review; no earlier gate covered this path (see the brief's Regression test)
## Interpretation
Reading 1 (chosen): five batch members get one named failing test each, then its fix: T-3459 (a doc named in passing in a task's Docs impact is taken as the task's own; plugin/lib/sampo/docs.py check_docs at :455), T-3461 and T-3561 (the post-merge verify and the ship rerun; plugin/lib/sampo/release.py _verify_on_tree at :959 and the settle at :980-996, with _rerun_timeout at :1075; T-6012 already makes the ship's own suite settle the post-merge records, so each red test must hit the case that still reverts a merge or reruns the wrong tree), T-3655 and T-3657 (busy-lock handling in plugin/lib/sampo/hooks.py _mark_builder at :10509, which already retries once through _lock_retry at :1638 and notes a second busy lock through _lock_busy at :624). The three refusal members T-3552, T-3652 and T-3653 sit in plugin/lib/fmguard.py, outside this scope, and get their own plan. Reading 2 (ruled out): treat the batch as one process change, with a red-first line for every builder. Ruled out as the whole answer: the rule already lives in plugin/agents/fm-builder.md:39 and test_builder.py:29 pins its text, so the text alone would not have caught any of the five code-path defects.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-3459: a doc named in passing in a task's Docs impact is not taken as that task's own — verify with `python3 plugin/tests/run.py test_builder.Brief`
- [ ] T-3461 and T-3561: the post-merge verify does not revert a merge whose red classes were red at its parent, and sampo ship reruns only the tree it tested — verify with `python3 plugin/tests/run.py test_builder_wide_check.BuilderHook`
- [ ] T-3655 and T-3657: hook errors are noted and not swallowed, and the builder-return mark lands while another process holds the project lock — verify with `python3 plugin/tests/run.py test_builder_mark.BuilderMark`
## Non-goals
## Approach (options → choice → why)
Option 1: use what exists: add one named test per member to the test classes that already cover those paths (test_builder.py Brief, test_builder_mark.py BuilderMark, test_builder_wide_check.py BuilderHook), run each class to see every new test red, then fix the code path each red test names; likely outcome: five members close in one gate run, each test named after its id. Option 2: do less: fix only the two hook members (T-3655, T-3657) and the builder contract line, and capture T-3459, T-3461 and T-3561 as follow-up tasks with their own criteria; likely outcome: two members close and three become captured tasks. Option 3: one new regression module for the five members: fails if: it repeats the fixtures of test_builder and test_builder_wide_check and sits outside plugin/tests/run.py, so the gate would not select it. Choice 1 (60%): the five members each have a test module that runs their path, and I checked that: test_builder_mark.py:24 holds BuilderMark, test_builder.py:45 holds Brief, test_builder_wide_check.py:55 holds BuilderHook, docs.py:455 is the Docs impact check, and hooks.py:10509 is _mark_builder. A member whose new test passes on arrival is closed with that run as evidence, and one whose red test fails for a reason outside its module drops to a captured task.
## Risks and rollback
T-3655 and T-3657 already have tests (test_builder_mark.py:58 and :68) that may pass before any change, so their red test must hit a case they miss, or the member closes as covered with that run as evidence. The release.py change alters what sampo ship verifies: its test must show the rerun covers the tree that was tested and nothing else. The hooks.py lock path runs on every builder return, so it keeps its single retry and its one-line note. The three guard members are deferred, so the batch closes partially until their plan runs. Undo: revert the commit.
## Execution prompt
## Steps
1. [ ] Red first: add one named test per member to the class that covers its path (test_builder.py Brief, test_builder_mark.py BuilderMark, test_builder_wide_check.py BuilderHook); run each class and confirm every new test fails. A member whose test passes on arrival is closed with that run as evidence, not fixed.  <- CURRENT
2. [ ] Fix the builder contract and the hook path: the red-first line in plugin/agents/fm-builder.md:39 only if its contract test pins it; the _mark_builder change in plugin/lib/sampo/hooks.py (:10509) only where a red test shows it; run python3 plugin/tests/run.py test_builder_mark.BuilderMark until it passes.
3. [ ] Fix the post-merge rerun in plugin/lib/sampo/release.py (:959-1010 and :1075-1119) and the bare-name docs claim in plugin/lib/sampo/docs.py check_docs (:455); run python3 plugin/tests/run.py test_builder.Brief and python3 plugin/tests/run.py test_builder_wide_check.BuilderHook until they pass.
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:50:05Z created
- 2026-11-29T14:31:36Z planning pass: wrote approach, criteria from one model call
- 2026-11-29T14:31:43Z planning pass: scope plugin/agents/fm-builder.md, plugin/lib/sampo/hooks.py, plugin/tests/test_builder.py, plugin/tests/test_builder_wide_check.py
- 2026-12-01T05:44:59Z set scope=['plugin/agents/fm-builder.md', 'plugin/lib/sampo/hooks.py', 'plugin/tests/test_builder.py', 'plugin/tests/test_builder_wide_check.py', 'plugin/tests/test_builder_mark.py', 'plugin/lib/sampo/release.py']
- 2026-12-01T08:37:59Z set scope=['plugin/agents/fm-builder.md', 'plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/release.py', 'plugin/lib/sampo/docs.py', 'plugin/tests/test_builder.py', 'plugin/tests/test_builder_wide_check.py', 'plugin/tests/test_builder_mark.py']
## Follow-ups captured
