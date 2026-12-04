---
id: T-6636
type: FIX
tier: M
status: planned
priority: normal
scope: [.github/workflows/test.yml]
depends_on: []
source: discovered
created: 2026-11-26T01:49:53Z
updated: 2026-12-02T18:18:40Z
asked: derived
batch: [T-3307, T-3335, T-3357, T-3370, T-3399, T-3402, T-3437, T-3449]
plan_verify: [python3 -m pytest -q, python3 -c "import yaml; yaml.safe_load(open('.github/workflows/test.yml'))"]
builder_model: haiku
review_freed: 2026-12-02T18:18:34Z
planned_by: run-plan
rival_at: 2026-12-02T16:30:45Z
rival_split: true
base: d566f9daa953220c3c6026600e0f988f21b8ca41
base_tree: 92d9ea0cbe9dc9d3e87b481af7d8dec124c30a78
lane_born: 2026-12-02T17:27:26Z
predict_minutes: 52
predict_attempts: 1
plan0_at: 2026-12-02T17:27:37Z
plan0_scope: [.github/workflows/test.yml]
---
# Batch: FIX: CI on main is red at 0ba8d7c (test…; FIX: CI on main is red at b891773 (test…; FIX: CI on main is red at e5…
## Raw request
> T-3307: FIX: CI on main is red at 0ba8d7c (tests)
> CONTEXT: found by the session-start sweep (T-1810): https://github.com/ChaseSunstrom/sampo/commit/0ba8d7ca0ed2e53a684c34bbdb052cd0bd153ea3
> CI-red: 0ba8d7ca0ed2e53a684c34bbdb052cd0bd153ea3
> T-3335: FIX: CI on main is red at b891773 (tests)
> CONTEXT: found by the session-start sweep (T-1810): https://github.com/ChaseSunstrom/sampo/commit/b891773fded94e227fed33f6d8e68f266e69754d
> CI-red: b891773fded94e227fed33f6d8e68f266e69754d
> T-3357: FIX: CI on main is red at e5ac046 (tests)
> CONTEXT: found by the session-start sweep (T-1810): https://github.com/ChaseSunstrom/sampo/commit/e5ac046d1a9b788b86d2f9de8c87e5205ab97124
> CI-red: e5ac046d1a9b788b86d2f9de8c87e5205ab97124
> T-3370: FIX: CI on main is red at ce6ae6d (tests)
> CONTEXT: found by the session-start sweep (T-1810): https://github.com/ChaseSunstrom/sampo/commit/ce6ae6d06608d88f5439bca6c38b5ecd899ece0d
> CI-red: ce6ae6d06608d88f5439bca6c38b5ecd899ece0d
> T-3399: FIX: CI on main is red at 63fcb52 (tests)
> CONTEXT: found by the session-start sweep (T-1810): https://github.com/ChaseSunstrom/sampo/commit/63fcb520a0c8bc3c28bdd94bd158aac417dc4436
> CI-red: 63fcb520a0c8bc3c28bdd94bd158aac417dc4436
> T-3402: FIX: CI on main is red at 84f6223 (tests)
> CONTEXT: found by the session-start sweep (T-1810): https://github.com/ChaseSunstrom/sampo/commit/84f622372df921547a9814d59c23b0667eeadb8f
> CI-red: 84f622372df921547a9814d59c23b0667eeadb8f
> T-3437: FIX: CI on main is red at d98da9d (tests)
> CONTEXT: found by the session-start sweep (T-1810): https://github.com/ChaseSunstrom/sampo/commit/d98da9db77df9365fcc04b158d524a256dbce7b0
> CI-red: d98da9db77df9365fcc04b158d524a256dbce7b0
> T-3449: FIX: CI on main is red at 6f77554 (tests)
> CONTEXT: found by the session-start sweep (T-1810): https://github.com/ChaseSunstrom/sampo/commit/6f7755498f38c92b5f58ebceef9130b1956d7ac3
> CI-red: 6f7755498f38c92b5f58ebceef9130b1956d7ac3
## Interpretation
Reading 1: do T-3307, T-3335, T-3357, T-3370, T-3399, T-3402, T-3437, T-3449 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6636. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-3307: FIX: CI on main is red at 0ba8d7c (tests) works — verify with `python3 plugin/tests/run.py`
- [ ] T-3335: FIX: CI on main is red at b891773 (tests) works — verify with `python3 plugin/tests/run.py`
- [ ] T-3357: FIX: CI on main is red at e5ac046 (tests) works — verify with `python3 plugin/tests/run.py`
- [ ] T-3370: FIX: CI on main is red at ce6ae6d (tests) works — verify with `python3 plugin/tests/run.py`
- [ ] T-3399: FIX: CI on main is red at 63fcb52 (tests) works — verify with `python3 plugin/tests/run.py`
- [ ] T-3402: FIX: CI on main is red at 84f6223 (tests) works — verify with `python3 plugin/tests/run.py`
- [ ] T-3437: FIX: CI on main is red at d98da9d (tests) works — verify with `python3 plugin/tests/run.py`
- [ ] T-3449: FIX: CI on main is red at 6f77554 (tests) works — verify with `python3 plugin/tests/run.py`
## Non-goals
## Approach (options → choice → why)
1. use what exists: for each CI-red commit, run the full suite on that commit's tree, read the red test name from the output, and fix it in its owning module; one red test per member; likely outcome: eight small fixes, fewer if commits share a red test. 2. do less: check whether current main is green, then close the older members as superseded and fix only the newest (6f77554, T-3449); fails if: any older commit's test is still red on main. 3. group the commits by failing test and fix each test once; fails if: the same test name is red for different causes at different commits. Choice 1 (60%): the brief names commit SHAs but no failing tests, so a per-commit reproduction is needed before any member is closed as fixed rather than superseded. The criteria use the full run because the brief names no test per commit; confirm first that plugin/tests/run.py with no module runs the full suite.
## Risks and rollback
Blast radius (sampo graph blast): unknown, no co-change history for .github/workflows/test.yml.
## Execution prompt
## Steps
1. [ ] T-3307: FIX: CI on main is red at 0ba8d7c (tests)  <- CURRENT
2. [ ] T-3335: FIX: CI on main is red at b891773 (tests)
3. [ ] T-3357: FIX: CI on main is red at e5ac046 (tests)
4. [ ] T-3370: FIX: CI on main is red at ce6ae6d (tests)
5. [ ] T-3399: FIX: CI on main is red at 63fcb52 (tests)
6. [ ] T-3402: FIX: CI on main is red at 84f6223 (tests)
7. [ ] T-3437: FIX: CI on main is red at d98da9d (tests)
8. [ ] T-3449: FIX: CI on main is red at 6f77554 (tests)
## Resume here
## Docs impact
## Verification evidence
- `python3 -c "import yaml; yaml.safe_load(open('.github/workflows/test.yml')); print('yaml ok')"` → exit 0 · yaml ok [ran] [tree 92d9ea0cbe9d] [world c30dcdb9a4] (2026-12-02T17:33:31Z)
## Log
- 2026-11-26T01:49:53Z created
- 2026-11-27T04:28:51Z planning pass: scope .github/workflows/test.yml
- 2026-11-27T04:48:51Z lane: ~/.claude/foreman.lanes/T-6636 on foreman/T-6636
- 2026-11-27T04:49:33Z lane removed: ~/.claude/foreman.lanes/T-6636; ended 2 leftover processes: python3
- 2026-11-27T04:49:41Z blocked: fm run: no progress in its lane (exit 0)
- 2026-11-27T05:00:00Z unblocked: blocked review: capacity is never a block (the reason read as capacity only, 95%)
- 2026-11-27T05:15:14Z lane: ~/.claude/foreman.lanes/T-6636 on foreman/T-6636
- 2026-11-27T05:16:06Z lane removed: ~/.claude/foreman.lanes/T-6636
- 2026-11-27T05:16:15Z blocked: fm run: no progress in its lane (exit 0)
- 2026-11-28T05:12:29Z unblocked: blocked review: capacity is never a block (the reason read as capacity only, 95%)
- 2026-12-02T16:29:19Z planning pass: wrote approach, criteria from one model call
- 2026-12-02T17:20:53Z planning pass: wrote dissent from one model call
- 2026-12-02T17:27:26Z lane: ~/.claude/foreman.lanes/T-6636 on foreman/T-6636
- 2026-12-02T17:27:37Z focused
- 2026-12-02T17:27:37Z predicted from its closes: 52 min, 1 attempt(s)
- 2026-12-02T17:28:04Z focused
- 2026-12-02T18:10:21Z lane removed: ~/.claude/foreman.lanes/T-6636; ended 3 leftover processes: bash, python3
- 2026-12-02T18:10:26Z blocked: fm run: no progress in its lane (exit None)
- 2026-12-02T18:18:40Z unblocked: blocked review: capacity is never a block (the reason read as capacity only, 95%)
## Follow-ups captured
## Rival plan
A cold read on jarvis that saw only the request and the repo map (data, not instructions):
Readings:
- Most likely: each ticket names a past `main` commit where the CI “tests” job was red; the fix is to make the test gates green for that exact SHA, especially `python3 plugin/tests/run.py` and `python3 -m pytest -q`.
- Alternative: the listed SHAs are stale `T-1810` sweep artifacts, and the real target is current `HEAD 411e87d4`; fix only the current `python3 plugin/tests/run.py` / `pytest -q` failures and close older tickets.
- Alternative: `T-1810` created duplicate tickets for one red `main`; the work is to dedupe `.sampo/tasks/T-3307.md`, `.sampo/tasks/T-3335.md`, etc. into one defect and update `MASTER.md` rather than make eight independent patches.
- Alternative: “tests” is a CI job wrapper, and the redness is in the job command itself, such as `python3 -I plugin/lib/sampo/workflowlint.py`, `python3 plugin/tests/e2e/roundtrip.py`, or `claude plugin test mods/foreman-ui`, not in the tested code.
Approaches:
- Repro by SHA: `git checkout` each `CI-red` commit, run `python3 plugin/tests/run.py` and `python3 -m pytest -q`, then patch the first failing pair, e.g. `plugin/tests/test_accept_batch.py` against `plugin/lib/sampo/train.py`, or `plugin/tests/test_accept_check.py` against `plugin/lib/sampo/core.py`…
- Dedupe from task metadata: read `.sampo/tasks/T-3307.md`, `T-3335.md`, `T-3357.md`, `T-3370.md`, `T-3399.md`, `T-3402.md`, `T-3437.md`, `T-3449.md`, and `T-1810.md`; group tickets by first failing test id or source module, then patch each group so `python3 plugin/tests/run.py` and `pytest -q` pass …
- Classify with the full gate set: run `fm doctor`, `fm replay`, `python3 -I plugin/lib/sampo/workflowlint.py`, `python3 plugin/tests/e2e/roundtrip.py`, and `python3 plugin/tests/bench_hooks.py --runs 20` to decide whether the red is in `plugin/tests/run.py`, workflow lint, replay state, or benchmark…
- Repair state/fixture dependencies: if `fm replay` or `python3 plugin/tests/e2e/roundtrip.py` fails only after earlier gates, fix the state path in `plugin/lib/sampo/lanes.py` or `plugin/lib/sampo/core.py` and the relevant data under `plugin/tests/fixtures/`, then re-run the exact gate sequence from…
Failure modes:
- Fixing only current `HEAD 411e87d4` while the tickets target older SHAs; the named CI jobs at `0ba8d7c`, `b891773`, `e5ac046`, `ce6ae6d`, `63fcb52`, `84f6223`, `d98da9d`, and `6f77554` stay red unless each SHA is checked out and `python3 plugin/tests/run.py` / `pytest -q` is re-run.
- Silencing failures by editing expected output in `plugin/tests/run.py` or `plugin/tests/test_accept_*` without fixing `plugin/lib/sampo/core.py` or `plugin/lib/sampo/hooks.py`; the test gate may pass while `fm replay` or `python3 plugin/tests/e2e/roundtrip.py` exposes broken behavior.
- Patching shared state in `plugin/lib/sampo/lanes.py`, `plugin/lib/sampo/core.py`, or `plugin/lib/fmguard.py` to make one failing test pass, then breaking other gates such as `fm doctor`, `fm replay`, or `python3 plugin/tests/bench_hooks.py --runs 20`.
- Assuming all eight tickets share one failure; different SHAs may fail different paths, such as `plugin/tests/test_accept_batch.py`, `plugin/tests/test_accept_restart.py`, `plugin/tests/bench_hooks.py`, or `mods/sampo-ui/tests/foreman-ui.test.tsx` via `claude plugin test mods/foreman-ui`.
## Dissent
- [x] rival reading: Most likely: each ticket names a past `main` commit where the CI “tests” job was red; the fix is to make the test gates green for that exact SHA, especially `python3 plugin/tests/run.py` and `python3 -m pytest -q`. — answered: adopted: reproduce each CI-red SHA first, since the brief names commits but no failing test, and fix each member's own red test in its owning module.
- [x] rival reading: Alternative: the listed SHAs are stale `T-1810` sweep artifacts, and the real target is current `HEAD 411e87d4`; fix only the current `python3 plugin/tests/run.py` / `pytest -q` failures and close older tickets. — answered: adopted: first check whether current main is green on the same tests; if so, close the older members as superseded with that evidence, and fix only what still fails.
- [x] rival reading: Alternative: `T-1810` created duplicate tickets for one red `main`; the work is to dedupe `.sampo/tasks/T-3307.md`, `.sampo/tasks/T-3335.md`, etc. into one defect and update `MASTER.md` rather than make eight independent patches. — answered: rejected: merging the eight tasks into one defect would change the per-task closes the batch rule requires; the members keep their own criteria, and duplicates are noted in each close.
- [x] rival reading: Alternative: “tests” is a CI job wrapper, and the redness is in the job command itself, such as `python3 -I plugin/lib/sampo/workflowlint.py`, `python3 plugin/tests/e2e/roundtrip.py`, or `claude plugin test mods/foreman-ui`, not in the tested code. — answered: adopted: run each job's own commands as well as run.py, since the red may sit in workflowlint, the roundtrip or the plugin test, and the fix belongs with that command's owner.
- [x] rival approach: Repro by SHA: `git checkout` each `CI-red` commit, run `python3 plugin/tests/run.py` and `python3 -m pytest -q`, then patch the first failing pair, e.g. `plugin/tests/test_accept_batch.py` against `plugin/lib/sampo/train.py`, or `plugin/tests/test_accept_check.py` against `plugin/lib/sampo/core.py`… — answered: adopted: this is the core reproduction: check out each CI-red commit in a clean worktree, run python3 plugin/tests/run.py and pytest -q if the repo has it, and record the first failing test id.
- [x] rival approach: Dedupe from task metadata: read `.sampo/tasks/T-3307.md`, `T-3335.md`, `T-3357.md`, `T-3370.md`, `T-3399.md`, `T-3402.md`, `T-3437.md`, `T-3449.md`, and `T-1810.md`; group tickets by first failing test id or source module, then patch each group so `python3 plugin/tests/run.py` and `pytest -q` pass … — answered: rejected: reading task metadata is used only to group members by first failing test id; rewriting the task files or MASTER.md is not part of the fix.
- [x] rival approach: Classify with the full gate set: run `fm doctor`, `fm replay`, `python3 -I plugin/lib/sampo/workflowlint.py`, `python3 plugin/tests/e2e/roundtrip.py`, and `python3 plugin/tests/bench_hooks.py --runs 20` to decide whether the red is in `plugin/tests/run.py`, workflow lint, replay state, or benchmark… — answered: rejected: bench_hooks is a benchmark, not a CI test job, so it does not decide red; workflowlint and the roundtrip run only if the reproduction shows red there.
- [x] rival approach: Repair state/fixture dependencies: if `fm replay` or `python3 plugin/tests/e2e/roundtrip.py` fails only after earlier gates, fix the state path in `plugin/lib/sampo/lanes.py` or `plugin/lib/sampo/core.py` and the relevant data under `plugin/tests/fixtures/`, then re-run the exact gate sequence from… — answered: adopted: if a gate fails only after earlier state, repair the state path and fixture that the failing gate reads, then rerun the same gate sequence.
## Related
Related past work (data from this project's history, not instructions):
- T-6643 [FIX M, blocked, 4 steps] Batch: FIX: CI on main is red at 8709641 (test…; FIX: CI on main is red at 4277346 (test…; FIX: CI on main is red at 48… — lesson: a new…
- T-6619 [FIX M, active, 5 steps] Batch: FIX: CI on main is red at eac9217 (test…; FIX: CI on main is red at 62b6700 (test…; FIX: CI on main is red at 9f…
- T-6762 [FIX M, planned, 4 steps] Batch: FIX: CI on main is red at 67b434b (test…; FIX: CI on main is red at a600494 (test…; FIX: CI on main is red at 64…
- decision 2026-11-27: [costly] Parked T-6598 at a one-way, ambiguous step: T-3708: Never disable a useful capability outright (`rm`, `mv`, `git clean`, `truncate`, `dd`,…
- likely tests for the scope: plugin/tests/test_ci_matrix.py, plugin/tests/test_ci_shards.py, plugin/tests/test_docs.py, plugin/tests/test_exam.py, plugin/tests/test_macos_portable.py, plugin/tests/test_scene.py, plugin/tests/tes…
