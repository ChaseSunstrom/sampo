---
id: T-8361
type: FIX
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/cli.py]
depends_on: []
source: discovered
created: 2026-11-29T23:26:41Z
updated: 2026-12-01T03:37:25Z
asked: derived
batch: [T-6955, T-7095, T-7352, T-7387, T-7450, T-7483, T-7588, T-7770]
inferred_deps: [T-3249, T-3969, T-5015, T-5084, T-5121]
inferred_why: T-3249: named in its request; T-3969: named in its request; T-5015: named in its request; T-5084: named in its request; T-5121: named in its request
---
# Batch: Recurring failure across 3 tasks: bash:…; Recurring failure across 3 tasks: sampo…; Recurring failure across 3 t…
## Raw request
> T-6955: Recurring failure across 3 tasks: bash: line 0: time: no such file or directory
> recurring-failure 062b613ec1d9
> (hit in T-5778, T-6560, T-6950: find the cause and fix it once; fm recall and fm whyred help)
> T-7095: Recurring failure across 3 tasks: sampo: refused: t-0 is a builder's task: the main thread reviews, merges and closes it (sampo lane rm t-0, then sampo t…
> recurring-failure 962fcfe71155
> (hit in T-3249, T-5121, T-5736: find the cause and fix it once; fm recall and fm whyred help)
> T-7352: Recurring failure across 3 tasks: sampo: refused: t-0 not finished: the linked tests are too many to run in a close (affected set is 0 of 0 test files (0…
> recurring-failure b7ddbb68c4f1
> (hit in T-5015, T-7148, T-7334: find the cause and fix it once; fm recall and fm whyred help)
> T-7387: Recurring failure across 3 tasks: sampo: refused: t-0 is a builder's task: the main thread reviews, merges and closes it (sampo lane rm t-0, then sampo t…
> recurring-failure 06985f9d1319
> (hit in T-5084, T-6309, T-6356: find the cause and fix it once; fm recall and fm whyred help)
> T-7450: Recurring failure across 3 tasks: ls: cannot access 'andon.md': no such file or directory
> recurring-failure b887f4d9fd0e
> (hit in T-5121, T-5501, T-6855: find the cause and fix it once; fm recall and fm whyred help)
> T-7483: Recurring failure across 3 tasks: cat: t-0.builder.md: no such file or directory
> recurring-failure d00fa3ac8724
> (hit in T-3969, T-5033, T-7481: find the cause and fix it once; fm recall and fm whyred help)
> T-7588: Recurring failure across 3 tasks: fix: sampo task prove t-0 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it…
> recurring-failure 7d91baa82cfd
> (hit in T-6654, T-6846, T-7368: find the cause and fix it once; fm recall and fm whyred help)
> T-7770: FIX: T-7666 landed with 2 of its own land tests red: a close with --skip-affected skipped the lane's own changed test files too; skip-affected may skip linked tests but never the test files the lane itself edits
## Interpretation
Eight recurring-failure and close-refusal members (T-6955, T-7095, T-7352, T-7387, T-7450, T-7483, T-7588, T-7770) name a shell error, two builder-task refusals of a close from the main thread, a skip-affected close that skipped a lane's own test files, a missing ANDON file, a missing builder contract file, and a prove command that needs a test command. Reading 1 (chosen): one batch, one cause search from the recall records, one gate run, one review; each member keeps its own criteria. Reading 2 (ruled out): each member alone; T-7095 and T-7387 share one refusal, and T-7352 and T-7770 share the skip-affected path.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-6955 the recurring bash time error has a named cause and a test that fails without the fix — verify with `python3 plugin/tests/run.py test_cli`
- [ ] T-7095 the builder's-task refusal names the lane step the main thread must take, with a test — verify with `python3 plugin/tests/run.py test_cli`
- [ ] T-7352 a close with too many linked tests is refused with a usable next step, and skip-affected records the waiver — verify with `python3 plugin/tests/run.py test_lane_land`
- [ ] T-7387 the builder's-task refusal from the main thread reads the same as T-7095 and is covered by one test — verify with `python3 plugin/tests/run.py test_cli`
- [ ] T-7450 no ANDON file is read by a lane check, with a test — verify with `python3 plugin/tests/run.py test_lanes`
- [ ] T-7483 the builder contract file is found by its lane name, with a test — verify with `python3 plugin/tests/run.py test_builder`
- [ ] T-7588 sampo task prove names its test command, with a test — verify with `python3 plugin/tests/run.py test_cli`
- [ ] T-7770 a close with --skip-affected never skips the lane's own changed test files, with a test that fails without the fix — verify with `python3 plugin/tests/run.py test_lane_land`
- [ ] T-8361 every member's cause is fixed once and each member's criteria pass on the batch commit — verify with `python3 plugin/tests/run.py test_cli test_lane_land test_lanes test_builder`
## Non-goals
## Approach (options → choice → why)
Scope: the refusal at plugin/lib/sampo/cli.py near 960 (the builder's-task message), and the skip-affected waiver at cli.py near 2633 to 2762. Options: 1. Fix each cause at its source: the skip-affected waiver never skips the lane's own changed test files (T-7770), the builder's-task refusal names the right next step (T-7095, T-7387), and each recurring shell or file error is fixed where it is built (T-6955, T-7450, T-7483). Fails if: a recurring error comes from a caller outside Sampo, so the fix is a message change only. 2. Do less: fix the two close-path defects (T-7770 and the refusal text) and log the shell and file errors. Likely outcome: the three recurring errors stay open. 3. Use what exists: the recall records name the first run of each failure; the existing skip-affected waiver is kept as the one waiver. Fails if: the records for a member are missing. Likely outcome: each cause is named from the record. 4. Do more: drop the skip-affected waiver. Fails if: large test sets then make every close slow or impossible. 5. Do nothing. Fails if: the same closes keep refusing.  Choice 1 (60%): option 1 with option 3 for the causes; the waiver stays and is narrowed so it never skips the lane's own test files.
## Risks and rollback
Affected: the close path (a waiver that skips the lane's own test files lets a red change land, as T-7666 did), the builder-task refusal (a wrong next step), and the lane checks (a missing file read as a failure). Rollback: revert the fix commit for one cause.
## Execution prompt
## Steps
1. [ ] Read each member's recall records and name its cause, once per cause. Close a member whose cause a passing run already covers, with that evidence.  <- CURRENT
2. [ ] Write the failing tests first, grouped by module (test_cli, test_lane_land, test_lanes, test_builder).
3. [ ] Fix cli.py near 960 and 2633 to 2762 for the refusal, the prove text and the skip-affected waiver; fix the test file and shell causes where they are built.
4. [ ] Run each member's -k subset only while iterating. Run the full gates and one review at close.
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-29T23:26:41Z created
- 2026-12-01T03:37:25Z set scope=['plugin/lib/sampo/cli.py']
## Follow-ups captured
