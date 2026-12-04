---
id: T-6721
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/lanes.py, plugin/lib/sampo/localruns.py, plugin/lib/sampo/smith.py, plugin/lib/sampo/lanepilot.py, plugin/tests/test_lanepilot.py, plugin/tests/test_best_of_n.py, plugin/tests/test_smith_planned_tests.py]
depends_on: []
source: user
created: 2026-11-26T01:50:43Z
updated: 2026-12-01T03:45:51Z
asked: derived
batch: [T-4192, T-4480, T-6152]
inferred_deps: [T-6149]
inferred_why: T-6149: named in its request
---
# Batch: FEATURE: local best-of-N with a hard ve…; Sampo code cascade: a strong planner's …; Zero-review landing for diff…
## Raw request
> T-4192: FEATURE: local best-of-N with a hard verifier (brainstorm 2026-11-11, D; part of T-4168): an S/M task runs N times on local models in parallel lanes (this machine's GPU and the box), each attempt judged only by the task's criteria commands; the first green wins, the rest stop; frontier models only when all N fail, and the failure rows feed sampo code's scaffolds. Measure pass rate at N=1,3,5 on the same tasks
> T-4480: sampo code cascade: a strong planner's first step 'write the failing tests' takes the local model 30-38 of 45 minutes (exam cascade3: file-sharing step 1 took 38 min, scheduler 11, inventory 3+5). Idea to measure: the planner writes the failing tests itself as part of the plan (it already designs them as criteria), the local model only implements against them; compare hidden checks and planner cost against plan-only on the same six problems
> T-6152: FEATURE: Zero-review landing for diffs that are trivially safe. A diff that only adds or edits docs, comments or tests, or only regenerates a generated file from its source, with green checks, no protected path and no guard-relevant file, lands with no reviewer call. The pilot records why it qualified, and a 1-in-10 sample still gets a review for parity. Measure follow-ups filed on such diffs, and stop for a class whose follow-up rate rises above that of reviewed lanes.
> CONTEXT: the slate from the 2026-11-22 token brainstorm, run on the local model: research/brainstorm-20261122-213324, 54 ideas, four lenses. These are the ideas that go past T-6122..T-6128 and T-6149, grounded in the 48 h measurement in that pack. Haiku builders take 185 turns at 56k median context (88k p90), so cache reads grow with turns × context. One lane, T-6102's builder, used 150 tool calls in 22 minutes.
> DONE-WHEN: a docs-only and a test-only stub diff are accepted with zero reviewer calls and a recorded reason; a diff touching plugin/lib is not; the 1-in-10 sample and the follow-up readout work :: python3 plugin/tests/run.py test_lanepilot -k ZeroReview
## Interpretation
Reading 1 (chosen): three members of the 2026-11-22 token brainstorm, each a separate mechanism. T-4192: an S/M task runs N attempts on local models in parallel lanes and the first green wins; today lanes.py local_first (line 8205) and local_launch (line 8255) start one local attempt per task, and localruns.py scores pass rates only per arm. T-4480: the frontier planner's step 'write the failing tests' takes the local model 30-38 minutes; smith.py plans steps (plan_sections line 1301, check_plan line 1247, _plan line 9186) but never ships the tests as part of the plan. T-6152: lanepilot.py sends every lane to reviewers (review_escalated at line 2551), though docs-only and test-only diffs carry no logic risk. Reading 2 (ruled out): one task per member; ruled out because the three share one gate run and one review, and each member is small. Reading 3 (ruled out): build N-way best-of-N across all task classes; ruled out because T-4192 is scoped to S/M tasks and the brief asks for pass rates at N=1,3,5 first.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-4192 an S/M task runs N local attempts in parallel worktrees, the first green attempt wins and the others stop, and pass rates are recorded per N — verify with `python3 plugin/tests/run.py test_best_of_n`
- [ ] T-4480 the plan carries the failing tests as a step the local model does not write, and the local step implements only against them, with hidden checks recorded — verify with `python3 plugin/tests/run.py test_smith_planned_tests`
- [ ] a docs-only and a test-only stub diff are accepted with zero reviewer calls and a recorded reason, a diff touching plugin/lib is not, and the 1-in-10 sample and follow-up readout work — verify with `python3 plugin/tests/run.py test_lanepilot -k ZeroReview`
## Non-goals
## Approach (options → choice → why)
1. Use what exists: best-of-N as a fan-out over local_launch with the criteria commands as the only judge; the planner's tests in smith's plan reusing plan_sections; zero-review reusing c.DOC, c._TEST_DIR, the protected-path regex at lanes.py:4346 and c.sensitive; fails if: the planner-written tests are weaker than the criteria, so the local model passes them with a wrong implementation (hidden checks catch it). Likely outcome: three small, separate diffs with one test module each. 2. Do less: ship T-6152 only (no model cost, the clearest saving) and defer best-of-N and the planner tests; likely outcome: stops review tokens on docs and tests now, leaves the local-first speed gap open. 3. One new scheduler that owns N attempts, planner tests and review skipping in a single module; fails if: it duplicates local_first and the review gate, and one red attempt blocks the whole fan-out. Choice 1 (60%): each member is a change to one existing function with its own test module, and option 2 leaves the largest waste (T-4480's 30-38 minute step) untouched.
## Risks and rollback
Best-of-N must stop the losing attempts and must not write to the shared lane or trunk (each attempt gets its own worktree). The planner-written tests must be checked red on trunk before the local model starts. Zero-review must not skip the 1-in-10 sample or any diff whose name matches a protected path or c.sensitive; a generated file is only a qualifying regeneration when its first lines carry a generated marker. Rollback: each member is behind its own switch function, reverted alone. The six-problem measurement for T-4480 is a local-model shadow run recorded in the exam output, not a Claude benchmark run.
## Execution prompt
## Steps
1. [ ] Red first: create plugin/tests/test_best_of_n.py, plugin/tests/test_smith_planned_tests.py and a class ZeroReview in plugin/tests/test_lanepilot.py: a best-of-N fan-out where the second attempt is green, a plan whose failing-test step the local model must not write, and a docs-only stub that must skip reviewers. Run only these new names and confirm they fail.  <- CURRENT
2. [ ] Zero-review and planner tests: in plugin/lib/sampo/lanepilot.py add a zero_review_why(files, sensitive) helper that qualifies a lane whose files are all docs, comments or tests (c.DOC, c._TEST_DIR) or a generated file with a marker, and not protected (lanes.py _DEPTH_PROTECTED) or sensitive; in the review path near line 2551 skip review_escalated for a qualifying lane that is not sampled(p, whole), logging the reason as a pilot event. In plugin/lib/sampo/smith.py extend plan_sections (line 1301) and _plan (line 9186) so the planner can emit a tests section that is written and checked red before the local step runs.
3. [ ] Best-of-N: in plugin/lib/sampo/lanes.py add a fan-out beside local_first (line 8205) that starts N local_launch attempts in separate worktrees for an S/M task, judges each only by its criteria commands, keeps the first green and stops the rest; frontier models only when all N fail. In plugin/lib/sampo/localruns.py add the pass rate per N to the stats line so N=1, 3 and 5 can be compared on the same tasks. Make the step's own -k tests green.
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:50:43Z created
- 2026-12-01T03:45:51Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/localruns.py', 'plugin/lib/sampo/smith.py', 'plugin/lib/sampo/lanepilot.py', 'plugin/tests/test_lanepilot.py', 'plugin/tests/test_best_of_n.py', 'plugin/tests/test_smith_planned_tests.py']
## Follow-ups captured
