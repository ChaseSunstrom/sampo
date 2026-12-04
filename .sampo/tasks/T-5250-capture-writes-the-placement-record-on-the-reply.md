---
id: T-5250
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/cli.py, plugin/tests/test_capture_placement.py]
depends_on: [T-5246, T-5249, T-5011, T-5021, T-4246]
source: user
created: 2026-11-19T06:13:02Z
updated: 2026-11-26T01:51:18Z
parent: T-4324
big_key: wire
big_sig: f77a2b7d
harness_plan: big
batched_in: T-6789
---
# Capture writes the placement record on the reply, the brief and the event; a child verdict folds into its big task
## Raw request
> Child wire of T-4324 (Placed at capture): Capture writes the placement record on the reply, the brief and the event; a child verdict folds into its big task
## Interpretation
T-4324's Design, the interfaces this child touches:
- none names its files: read T-4324's Design
## Assumptions (confidence)
## Acceptance criteria
- [ ] each capture reply (and its --json), one Placed line on the log of the new brief or target and data.placed on the capture event carry type, tier and where with backend, probability and reason; place_capture gets only the time the classifier left; a child verdict folds the capture into its big task and the reply names the big task and sampo big check; a refused fold files it as new with the refusal as reason; a merge or duplicate verdict keeps the capture as its own task and names the task it repeats — verify with `python3 plugin/tests/run.py test_capture_placement`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] plugin/lib/sampo/cli.py: one placement record from the classifier and the place_capture verdict of T-5021, written to the reply, the log and the capture event; a child verdict folds through big.task_fold after the capture lock is released, its printed output kept out of the reply  <- CURRENT
2. [ ] plugin/tests/test_capture_placement.py: record on reply, log, event and json; shared deadline; child fold; refused fold; merge and duplicate kept with the target named
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:13:02Z created
- 2026-11-19T06:19:41Z set depends_on=['T-5246', 'T-5249', 'T-5011', 'T-5021', 'T-4246']
- 2026-11-26T01:51:18Z batched into T-6789
## Follow-ups captured
