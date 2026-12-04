---
id: T-5125
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/steward_retrain.py, plugin/lib/fmsteward_retrain.py, plugin/lib/sampo/steward.py, plugin/lib/sampo/cli.py, plugin/tests/test_steward_retrain.py]
depends_on: [T-5123, T-5124, T-5012]
source: user
created: 2026-11-19T06:10:47Z
updated: 2026-11-26T01:51:12Z
parent: T-4315
big_key: retrain
big_sig: 31060fbc
harness_plan: big
batched_in: T-6777
---
# Steward trains itself at the close: every head after K new finished tasks, no clock
## Raw request
> Child retrain of T-4315 (The steward): Steward trains itself at the close: every head after K new finished tasks, no clock
## Interpretation
T-4315's Design, the interfaces this child touches:
- relies on: T-5012 (in flight, lane) steward core: plugin/lib/sampo/steward.py classify and train for type and tier, features(title, raw) over 4096 crc32 buckets, _bayes, subs() and the sampo steward verb that runs steward_SUB.run(p, args) for any other sub, weights in the project state research/models/steward.json
- reuses, not rebuilt: T-2970 (done) plugin/lib/sampo/jeffexport.py tier_of maps a file count to S, M or L and _rows_of labels intake-type from the user tag; steward_labels.py applies tier_of to the changed count task_done logs (cli.py task done: changed and planned), the scope count when no close row has it, the tag last
- interface: steward_gate.pick(p, brief, files, diff) -> lenses to add, with the why; audit prep in cli.py calls it
- boundary: T-4105 (captured, urgent) wires capture type, tier and placement through models.decide; no capture calls decide for intake-type or intake-tier today (cli.py _shadow_intake only writes shadow rows), so a live steward head reaches captures through T-4105, while this milestone proves the decide step itself in test_steward_decide
## Assumptions (confidence)
## Acceptance criteria
- [ ] closing the Kth task (default 20) since the last train starts one detached train of every registered head at nice 19 under a time bound and logs a steward_train ledger event; a close below K costs only a count; sampo steward train trains every head, not only type and tier; a second close during a running train starts none — verify with `python3 plugin/tests/run.py test_steward_retrain`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] plugin/lib/sampo/steward_retrain.py: train_all(p) over steward.train and each HEADS head, due(p) from the last steward_train event, a lock so one train runs at a time, maybe(p) at the close, run(p, args) shows the count since the last train  <- CURRENT
2. [ ] plugin/lib/sampo/cli.py: the task done path calls steward_retrain.maybe(p) after the close is recorded, never failing the close; plugin/lib/sampo/steward.py cmd_train calls train_all
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:10:47Z created
- 2026-11-19T06:18:18Z set depends_on=['T-5123', 'T-5124', 'T-5012']
- 2026-11-26T01:51:12Z batched into T-6777
## Follow-ups captured
