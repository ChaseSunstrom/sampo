---
id: T-5248
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/louhi.py, plugin/lib/sampo/doctor.py, plugin/tests/test_placebench_live.py]
depends_on: [T-5247, T-5141, T-5241]
source: user
created: 2026-11-19T06:13:02Z
updated: 2026-11-26T01:51:12Z
parent: T-4324
big_key: bench-live
big_sig: 8dc75b5b
harness_plan: big
batched_in: T-6778
---
# Capture-place adopt runs in the exam, and the doctor names each live use with its exam run
## Raw request
> Child bench-live of T-4324 (Placed at capture): Capture-place adopt runs in the exam, and the doctor names each live use with its exam run
## Interpretation
T-4324's Design, the interfaces this child touches:
- note: bench-live edits only the exam models --loo --adopt branch of louhi.py and check_model_backends of doctor.py; T-3010 (in a lane) adds about 230 lines elsewhere in louhi.py, so a train may need a rebase there, not a redesign
## Assumptions (confidence)
## Acceptance criteria
- [ ] the exam models --loo --adopt path, run with stub contestants on planted rows, calls placebench.adopt with its own run id and capture-place turns live only through it; the doctor model backends line names every use whose newest decision row is model-live, capture-place and steward uses included, each with the exam run it cites, and none when none is — verify with `python3 plugin/tests/run.py test_placebench_live`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] plugin/lib/sampo/louhi.py: the exam models --loo --adopt branch calls placebench.adopt with the run id of the loo run, beside adopt_models  <- CURRENT
2. [ ] plugin/lib/sampo/doctor.py: check_model_backends lists the live uses from the decision rows (not only models.shadow_uses()), each with the run models.EXAM_RUN finds in its row
3. [ ] plugin/tests/test_placebench_live.py: the exam branch with stub contestants, the doctor line with none, one and two live uses
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:13:02Z created
- 2026-11-19T06:19:40Z set depends_on=['T-5247', 'T-5141', 'T-5241']
- 2026-11-26T01:51:12Z batched into T-6778
## Follow-ups captured
