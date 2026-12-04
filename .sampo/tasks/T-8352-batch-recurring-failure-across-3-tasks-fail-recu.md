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
inferred_deps: [T-5247, T-5378, T-5715, T-6300, T-6670]
inferred_why: T-5247: named in its request; T-5378: named in its request; T-5715: named in its request; T-6300: named in its request; T-6670: named in its request
builder: 2026-12-03T04:32:57Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
---
# Batch: Recurring failure across 3 tasks: fail …; Recurring failure across 3 tasks: faile…; Recurring failure across 3 t…
## Raw request
> T-6931: Recurring failure across 3 tasks: fail steer checks 0-0-0 no claude-model benchmark or exam runs (sonnet, opus, fable, plain claude code …: no check (sam…
> recurring-failure 20cc114fda4d
> (hit in T-5070, T-5715, T-6896: find the cause and fix it once; fm recall and fm whyred help)
> T-7101: Recurring failure across 3 tasks: failed class: test_hooks.pretooluse
> recurring-failure 43ecef15721e
> (hit in T-5378, T-6300, T-6308: find the cause and fix it once; fm recall and fm whyred help)
> T-7117: Recurring failure across 3 tasks: run.py: error: unrecognized arguments: -v
> recurring-failure 8a3f23a5aa84
> (hit in T-5197, T-5247, T-6859: find the cause and fix it once; fm recall and fm whyred help)
> T-7172: Sampo failing in 3 runs: fm doctor fail steer checks: 0-0-0 supersedes the parallel missions 0-0 rows: an l no longer stays in the main thr…: no…
> self-failure ec156b27c5a4
> (hit in 5cf7aede-2ebe-489b-94a9-0242acee2414, 671db14d-1d7d-404f-b893-babe3cc8a490, 7830bf1e-316f-40d7-a899-0971659af0dc: find the cause and fix it once; fm recall and fm whyred help)
> T-7593: Recurring failure across 3 tasks: automatic merge failed; fix conflicts and then commit the result.
> recurring-failure 7c121ecfe698
> (hit in T-5513, T-5736, T-5807: find the cause and fix it once; fm recall and fm whyred help)
> T-8224: Recurring failure across 3 tasks: fail steer checks 0-0-0 supersedes the parallel missions 0-0 rows: an l no longer stays in the main thr…: no check (sam…
> recurring-failure a5b0cd004a6f
> (hit in T-6681, T-7334, T-7592: find the cause and fix it once; fm recall and fm whyred help)
> T-8245: Recurring failure across 3 tasks: sed: -e expression #0, char 0: unknown command: '
> recurring-failure 817b61e200fd
> (hit in T-6632, T-6670, T-6745: find the cause and fix it once; fm recall and fm whyred help)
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
