---
id: T-8352
type: FIX
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-29T23:26:31Z
updated: 2026-12-03T04:32:57Z
asked: derived
batch: [T-6931, T-7101, T-7117, T-7172, T-7593, T-8224, T-8245]
inferred_deps: [T-5247, T-5715]
builder: 2026-12-03T04:32:57Z
builder_model: haiku
---
# Batch: Recurring failure across 3 tasks: fail …; Recurring failure across 3 tasks: faile…; Recurring failure across 3 t…
## Raw request
## Interpretation
Seven recurring-failure members (T-6931, T-7101, T-7117, T-7172, T-7593, T-8224, T-8245) each name a failure seen in three past runs: a steer check that wrongly blocks benchmark runs, a failed hooks.PreToolUse class, a run.py -v argument error, a merge conflict that needs a commit, a sed expression with an empty command, and the same steer-check text as T-8224. Reading 1 (chosen): one batch, one cause search from the recall records, one gate run, one review. Reading 2 (ruled out): each member alone; the steer-check members T-6931, T-7172 and T-8224 share one cause.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-6931 the steer check no longer blocks a run that names no claude-model benchmark or exam — verify with `python3 plugin/tests/run.py test_standing_steers`
- [ ] T-7101 test_hooks.PreToolUse passes — verify with `python3 plugin/tests/run.py test_hooks -k PreToolUse`
- [ ] T-7117 run.py accepts the -v argument, or the caller stops sending it, with a test — verify with `python3 plugin/tests/run.py test_cli`
- [ ] T-7172 the steer check for the parallel missions 0-0 rows is superseded as its rule says — verify with `python3 plugin/tests/run.py test_standing_steers`
- [ ] T-7593 a merge conflict is resolved and committed by the lane's resolver path, with a test — verify with `python3 plugin/tests/run.py test_lane_land`
- [ ] T-8224 the superseded steer check passes with the same rule text as T-7172 — verify with `python3 plugin/tests/run.py test_standing_steers`
- [ ] T-8245 no sed expression is built with an empty command, with a test — verify with `python3 plugin/tests/run.py test_cli`
- [ ] T-8352 every member's recurring cause is fixed once, and no member's check was edited to pass — verify with `python3 plugin/tests/run.py test_hooks test_cli test_standing_steers test_lane_land`
## Non-goals
## Approach (options → choice → why)
Scope: each recurring failure is read from its recall records (fm recall, fm whyred) and matched to one cause before any edit. Options: 1. Fix each recurring cause once, at its source, and test it. Fails if: the three runs of a member had different causes, so each needs its own fix. 2. Do less: fix the two failures that name a code path (test_hooks.PreToolUse, run.py -v) and log the rest. Likely outcome: the merge-conflict and sed failures recur. 3. Use what exists: the recall and whyred records name the first run of each failure, so the cause is read from them and not re-run. Fails if: the records for a member are missing. Likely outcome: each cause is named from the record. 4. Do more: rewrite the steer checks for T-6931, T-7172 and T-8224 to match current behaviour. Fails if: each check is a user steer, so changing it reverses the steer. 5. Do nothing: leave the recurring failures open. Fails if: each new run hits the same three causes again.  Choice 3 (60%): option 3 names the causes from the records, then option 1 fixes each one. Option 4 is ruled out because it reverses user steers.
## Risks and rollback
Affected: the hook path (PreToolUse blocks or passes every tool call), the merge path (a resolver that commits a wrong conflict), and the steer checks (a loosened check hides a real steer break). Rollback: revert the fix commit for one cause.
## Execution prompt
## Steps
1. [ ] Read each member's recall records and name its cause, once per cause. Close a member whose cause a passing run already covers, with that evidence.  <- CURRENT
2. [ ] Fix each cause at its source (the hook, run.py argument handling, the lane resolver, the sed builder) test-first where the test is new.
3. [ ] Run each member's -k subset only while iterating.
4. [ ] Run the full gates and one review at close.
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-29T23:26:31Z created
- 2026-12-03T04:32:57Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8352.builder.md
## Follow-ups captured
