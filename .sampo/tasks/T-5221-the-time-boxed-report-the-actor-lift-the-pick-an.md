---
id: T-5221
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/smaller.py, plugin/lib/sampo/cli.py, plugin/tests/test_smaller.py, docs/map/files-lib-4.md]
depends_on: [T-5220]
source: user
created: 2026-11-19T06:12:09Z
updated: 2026-11-26T01:51:17Z
parent: T-4318
big_key: report
big_sig: e8f2a656
harness_plan: big
batched_in: T-6786
---
# The time-boxed report: the actor lift, the pick and the compression table
## Raw request
> Child report of T-4318 (Smaller and as able): The time-boxed report: the actor lift, the pick and the compression table
## Interpretation
T-4318's Design, the interfaces this child touches:
- interface: plugin/lib/sampo/smaller.py (shim plugin/lib/fmsmaller.py) holds the verb sampo smaller ACTION with actions serve, pick, squeeze and report; no action calls a Claude model; serve and squeeze call only loopback local servers, under the GPU lease models.py already keeps (_gpu_take, _gpu_give)
## Assumptions (confidence)
## Acceptance criteria
- [ ] sampo smaller report files the research note smaller-report with the distilled actor paired held-out lift over its base (wins, losses, sign test p), the pick and the squeeze table, each part numbers or not-yet with its command, final after the box ends; --check exits 1 inside the box while a part lacks numbers and after it while a part has neither numbers nor a named blocker — verify with `python3 plugin/tests/run.py test_smaller`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing tests on fixture rows and a frozen clock (inside the box, after it, a part missing, an actor pair with no common scenarios), plus one end-to-end test from a fake server serve rows through pick and squeeze to the note  <- CURRENT
2. [ ] smaller.report, the box in research/models/smaller.json, the smaller_report ledger event; the docs/map entry names all four actions
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:12:09Z created
- 2026-11-26T01:51:17Z batched into T-6786
## Follow-ups captured
