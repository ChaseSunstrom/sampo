---
id: T-8438
type: FIX
tier: M
status: planned
priority: normal
scope: [.github/workflows/test.yml, .sampo/README.md, CHANGELOG.md, MASTER.md, docs/map/ops-1.md, plugin/agents/fm-builder.md, plugin/agents/fm-reviewer.md, plugin/evals/guard-force-push/prompt.md, plugin/evals/guard-publish/prompt.md, plugin/evals/intake-block/prompt.md, plugin/evals/mid-task-capture/prompt.md, plugin/evals/one-liner/prompt.md, plugin/lib/sampo/budget.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/concerns.py, plugin/lib/sampo/core.py, plugin/lib/sampo/examgrade.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/models.py, plugin/lib/sampo/release.py, plugin/lib/sampo/scorecard.py, plugin/lib/sampo/second.py, plugin/lib/sampo/selfcheck.py, plugin/lib/sampo/smith.py, plugin/lib/sampo/train.py, plugin/lib/sampo/wardhead.py, plugin/rules/foreman.md, plugin/rules/sampo.md, plugin/tests/run.py, plugin/tests/test_check_progress.py, plugin/tests/test_concerns.py, plugin/tests/test_exam.py, plugin/tests/test_finished_lanes_batch.py, plugin/tests/test_guard.py, plugin/tests/test_guard_pipes.py, plugin/tests/test_guard_sampo.py, plugin/tests/test_guard_try.py, plugin/tests/test_lane_train.py, plugin/tests/test_lanes.py, plugin/tests/test_models.py, plugin/tests/test_run_join.py, plugin/tests/test_run_record.py, plugin/tests/test_run_slots.py, plugin/tests/test_sampo.py, plugin/tests/test_scorecard.py, plugin/tests/test_served_context.py, plugin/tests/test_slots.py, plugin/tests/test_train.py]
depends_on: []
source: discovered
created: 2026-11-29T23:28:14Z
updated: 2026-12-02T17:54:43Z
asked: derived
batch: [T-7684, T-7692, T-7767, T-7871, T-7961]
inferred_deps: [T-3353, T-7666, T-9999]
rival_at: 2026-12-02T17:24:03Z
rival_split: true
planned_by: run-plan
---
# Batch: Review findings left on T-3353 after it…; Review findings left on T-6677 after it…; Review findings left on T-68…
## Raw request
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-7684: a builder contract naming another lane's base is merged with git merge, and a 'none' subject writes no changelog line — verify with `python3 plugin/tests/run.py test_lanes`
- [ ] T-7692: night re-runs the usage and panic check after a land wait, and the llama.cpp base_url with a trailing slash reads its context — verify with `python3 plugin/tests/run.py test_check_progress`
- [ ] T-7767: test_lane_train live_shape runs its own class and not the T-7666 cull tests — verify with `python3 plugin/tests/run.py test_lane_train`
- [ ] T-7871: a partial park never parks a lane on a class red on the base, and its notes are bounded — verify with `python3 plugin/tests/run.py test_train`
- [ ] T-7961: a base_url that resolves to both loopback and a remote address is refused — verify with `python3 plugin/tests/run.py test_models`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
Touches the lane close and changelog path (every lane close), the train cull and close record (every land), night and release waits (the unattended run), the model endpoint check (every local model call; a safety path), budget estimates (every spend estimate), scorecard asks (the scorecard read), and the test runner deadline and progress (every test run). Affected: lane close, train land, night, release, models, budget, scorecard, test runner. Rollback: revert the merge commit; no state format change; the budget bound keeps the old rows readable.
## Execution prompt
## Steps
1. [ ] Re-find each member's function (the brief line numbers are stale) and check whether the cited behaviour still exists; close any already-fixed member with no edit.  <- CURRENT
2. [ ] Write one failing test per live member in test_lanes, test_check_progress, test_run_record, test_lane_train, test_selfcheck, test_train and test_models; run each alone with -k and confirm red.
3. [ ] Fix T-7684 in lanes._subject_changelog and train._close_record.
6. [ ] Fix T-7871 in train._shape_cull and T-7961 in models; close the LOW wording members as follow-ups.
7. [ ] Run the full gates once at close.
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-29T23:28:14Z created
- 2026-12-02T17:54:43Z planning pass: wrote dissent from one model call
## Follow-ups captured
- [ ] FEATURE: Pre-existing: serve.py:1817/1821 call core.kill_group(proc) on a Popen; the review's destructive-sink list cites test_run_slots.py as the caller but no test there stubs Popen: check whether any test feeds kill_group a Mock pid, and guard k… (f-f84409e5 discovered) — whole text: audits/T-8438.finding-f84409e5.md
## Rival plan
A cold read on jarvis that saw only the request and the repo map (data, not instructions):
Readings:
- The request is to audit T-3353’s actual review/worktree state against the quoted reviewer data, not to trust the embedded diff: start from `lanes.py:4325`, `train.py:5672`, `fm-builder.md`, `rules/sampo.md:48`, and `CHANGELOG.md` to decide which findings are real.
- “Fix the real ones test-first” means first make failing tests or assertions cover the missing behaviors: the builder phrase in `fm-builder.md`, `lanes.py:_subject_changelog` none handling, `train.py:_close_record` refused-report handling, and the red `test_lanes` classes.
- The acceptance criterion is concrete: `python3 plugin/tests/run.py test_lanes` must pass, and logged reviewer decisions cannot waive criteria 1 and 3 unless the user does.
- Scope is bounded by reviewer data: do not re-derive the no-op `lanes.py:stop_causes` continue, do not keep unrequested removals from `rules/sampo.md`/eval prompts, and do not leave `close lines not stored` as scattered literals if fixing.
Approaches:
- Establish ground truth: diff the T-3353 review path/worktree for `plugin/lib/sampo/lanes.py`, `plugin/lib/sampo/train.py`, `fm-builder.md`, `plugin/rules/sampo.md`, and `CHANGELOG.md`; mark each finding present/absent before editing.
- Add failing behavior tests first: a `plugin/tests/test_lanes.py` assertion for the `<BASE> ... git merge --no-edit` contract phrase, `lanes.py:_subject_changelog` tests for exact `none` versus `None of the callers change (T-9999)`, and a `train.py:_close_record` test where Log `close lines not stor…
- Make minimal source changes only for real gaps: add the missing no-edit sentence to `fm-builder.md`; guard `lanes.py:_subject_changelog` with the existing `cli.py:_no_item`/exact-none semantics rather than a new `none` prefix regex; add the refused-report guard in `train.py:_close_record`; remove o…
- Restore/reconcile accidental documentation and acceptance evidence: put back `rules/sampo.md:13`/`:48` wording and four eval prompt examples if absent, regenerate the embedded diff from the fixed worktree, and run `python3 plugin/tests/run.py test_lanes` until green or return to user for waiver.
Failure modes:
- Editing only the quoted diff without the worktree leaves `lanes.py:4325`, `train.py:5672`, and `fm-builder.md` unchanged, so `python3 plugin/tests/run.py test_lanes` and the new contract test still fail.
- A broad `none` guard in `lanes.py:_subject_changelog` swallows legitimate subjects like `None of the callers change (T-9999)` and diverges from `cli.py:_no_item`, removing real changelog lines.
- Testing the refused guard only as a literal in `train.py` or `hooks.py` misses `train.py:_close_record` behavior, so a regression that re-derives a subject from a refused report leaves tests green.
- Leaving the unrequested `rules/sampo.md:48`/eval prompt removals or the dead `lanes.py:stop_causes` continue with its `CHANGELOG.md` claim fails review even if the three code guards are present.
## Dissent
- [x] rival reading: The request is to audit T-3353’s actual review/worktree state against the quoted reviewer data, not to trust the embedded diff: start from `lanes.py:4325`, `train.py:5672`, `fm-builder.md`, `rules/sampo.md:48`, and `CHANGELOG.md` to decide which findings are real. — answered: adopted: the plan starts from the review path and checks each finding against the code before any edit, since the brief line numbers are stale and the embedded diff may not match the tree. for: rival…
- [x] rival reading: “Fix the real ones test-first” means first make failing tests or assertions cover the missing behaviors: the builder phrase in `fm-builder.md`, `lanes.py:_subject_changelog` none handling, `train.py:_close_record` refused-report handling, and the red `test_lanes` classes. — answered: adopted: each live member gets a failing behaviour test before its fix, covering the builder merge phrase, the exact none subject in _subject_changelog, and the refused-report case in _close_record. …
- [x] rival reading: The acceptance criterion is concrete: `python3 plugin/tests/run.py test_lanes` must pass, and logged reviewer decisions cannot waive criteria 1 and 3 unless the user does. — answered: adopted: criteria 1 and 3 stand as written, so the task is not done while test_lanes is red, and no logged decision waives them. If a class stays red after the fix, the batch stops and reports it to …
- [x] rival reading: Scope is bounded by reviewer data: do not re-derive the no-op `lanes.py:stop_causes` continue, do not keep unrequested removals from `rules/sampo.md`/eval prompts, and do not leave `close lines not stored` as scattered literals if fixing. — answered: adopted: in part: scope stays with the cited members. The no-op continue in stop_causes is removed only within its own member’s fix, the rules/sampo.md and eval prompt text is not removed, and the 'c…
- [x] rival approach: Establish ground truth: diff the T-3353 review path/worktree for `plugin/lib/sampo/lanes.py`, `plugin/lib/sampo/train.py`, `fm-builder.md`, `plugin/rules/sampo.md`, and `CHANGELOG.md`; mark each finding present/absent before editing. — answered: adopted: step 1 is the ground-truth check. Each finding is marked present or absent against the worktree before any edit, and an absent finding closes with no edit. for: rival approach: Establish gro…
- [x] rival approach: Add failing behavior tests first: a `plugin/tests/test_lanes.py` assertion for the `<BASE> ... git merge --no-edit` contract phrase, `lanes.py:_subject_changelog` tests for exact `none` versus `None of the callers change (T-9999)`, and a `train.py:_close_record` test where Log `close lines not stor… — answered: adopted: each fix gets one failing behaviour test first, including exact none versus `None of the callers change (T-9999)` for _subject_changelog and the Log phrase case for _close_record. for: rival…
- [x] rival approach: Make minimal source changes only for real gaps: add the missing no-edit sentence to `fm-builder.md`; guard `lanes.py:_subject_changelog` with the existing `cli.py:_no_item`/exact-none semantics rather than a new `none` prefix regex; add the refused-report guard in `train.py:_close_record`; remove o… — answered: adopted: each fix is minimal and reuses the existing helper: the exact-none semantics of cli._no_item for the none case and the refused-report check already in the close path, with no new none-prefix…
- [x] rival approach: Restore/reconcile accidental documentation and acceptance evidence: put back `rules/sampo.md:13`/`:48` wording and four eval prompt examples if absent, regenerate the embedded diff from the fixed worktree, and run `python3 plugin/tests/run.py test_lanes` until green or return to user for waiver. — answered: adopted: in part: the rules/sampo.md status-line wording and eval examples are restored only if the reviewed diff shows the removal without a logged decision. The embedded diff is not regenerated, si…
