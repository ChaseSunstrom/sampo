---
id: T-10471
type: SECURITY
tier: S
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T16:59:28Z
updated: 2026-12-03T16:59:50Z
asked: derived
---
# Redaction proof: a known token fed through eval_case and the shadow writer never reaches the output files
## Raw request
> Redaction proof: a known token fed through eval_case and the shadow writer never reaches the output files
## Interpretation
Reading 1 (chosen): add a test class EvalCaseRedaction in test_economics.py that feeds a fake token of each core._SECRET_RES shape through fm evals add (cost.eval_case) and models.shadow, then asserts the token is in no written file content nor file or folder name; fix any surviving path (the case folder name is kebab of the task title and may keep a token). Reading 2 (ruled out): route the --out writers through redact_local (T-5290, T-6793) because that is a separate planned change about strictness for out paths, not a proof of the default path.
## Assumptions (confidence)
## Acceptance criteria
- [ ] A fake token of each known shape in a blocked task's title, raw request and block reason is absent from every file and path eval_case and models.shadow write — verify with `python3 plugin/tests/run.py test_economics -k EvalCaseRedaction`
## Non-goals
## Approach (options → choice → why)
Option 1: one test class driving the real CLI for eval_case and calling models.shadow directly, walking all output files and names; likely outcome: finds the folder-name leak or proves none. Option 2: use-what-exists: extend test_unattended.test_blocked_task_becomes_an_eval_case with a token; likely outcome: wrong file, verify name does not match and the shadow writer stays unproven. Option 3: do-less: only unit-test core.redact; fails if the writers skip redact on a field (title in the folder name, shadow path or task fields). Option 4: static scan of writers for a redact call; fails if a field is written outside the scanned call. Choice 1 (85%): it proves the end state, the files on disk, for both writers.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write class EvalCaseRedaction in plugin/tests/test_economics.py: a fake token per core._SECRET_RES shape in a blocked task's title, raw request and block reason, run fm evals add, walk every file and folder name under the case; same for models.shadow and its shadow.jsonl row  <- CURRENT
2. [ ] Run it red and fix any surviving path in cost.eval_case or models.shadow in plugin/lib/sampo/cost.py and models.py
3. [ ] Run the test green, then fm check --affected
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_economics -k EvalCaseRedaction` → ✗ exit 1 · run.py: no test matches test_economics with -k EvalCaseRedaction [ran] [world c30dcdb9a4] (2026-12-03T16:59:50Z)
## Log
- 2026-12-03T16:59:28Z created
## Follow-ups captured
