---
id: T-5266
type: FEATURE
tier: S
status: planned
priority: normal
scope: [README.md, docs/map/ops-3.md, docs/map/ops-4.md, docs/map/files-lib-3.md, plugin/tests/test_night_trigger.py]
depends_on: [T-5260, T-5264, T-5265]
source: user
created: 2026-11-19T06:13:15Z
updated: 2026-11-26T01:51:19Z
parent: T-4326
big_key: docs
big_sig: 3c013bd7
harness_plan: big
batched_in: T-6790
---
# The docs say the night runs in the next idle stretch
## Raw request
> Child docs of T-4326 (Day-time rhythm): The docs say the night runs in the next idle stretch
## Interpretation
T-4326's Design, the interfaces this child touches:
- decision: file order, so no two children share a file in one wave: MASTER.md conditions, then idle, then review; deferral.py and docs/map/files-lib-5.md conditions, then review, then read; test_defer_conditions.py conditions, then far; cli.py far, then review; night.py idle, then review, then sweep; test_night_trigger.py sweep, then docs; docs/map/files-lib-3.md week, then docs
## Assumptions (confidence)
## Acceptance criteria
- [ ] README, docs/map/ops-3.md and the fmnight entry of docs/map/files-lib-3.md no longer say sampo night runs nightly or at 02:30 and name the idle trigger and its catch-up, and docs/map/ops-4.md names the new condition kinds, FAR_DAYS and sampo deferred — verify with `python3 plugin/tests/run.py test_night_trigger`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] extend test_night_trigger with the docs checks, then rewrite the README Runs unattended row and night timers line (README.md:330 and 645), the night lines of ops-3, the waiting-on-the-outside-world line of ops-4 (ops-4.md:72) and the fmnight entry  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:13:15Z created
- 2026-11-26T01:51:19Z batched into T-6790
## Follow-ups captured
