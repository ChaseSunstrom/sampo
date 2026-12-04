---
id: T-5261
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/cli.py, plugin/tests/test_defer_conditions.py, plugin/tests/test_inbox_more.py, plugin/tests/test_planning.py, plugin/tests/test_genesis.py, plugin/tests/test_robustness.py, plugin/tests/test_task_ergonomics.py, plugin/tests/test_wake_deferred.py, plugin/tests/test_blocked_review.py]
depends_on: [T-5259, T-5255]
source: user
created: 2026-11-19T06:13:14Z
updated: 2026-11-26T01:51:19Z
parent: T-4326
big_key: far
big_sig: f5189d55
harness_plan: big
batched_in: T-6790
---
# task defer and task block refuse a far date and name the conditions
## Raw request
> Child far of T-4326 (Day-time rhythm): task defer and task block refuse a far date and name the conditions
## Interpretation
T-4326's Design, the interfaces this child touches:
- decision: relied on, done: T-2656 cli.py _near (cli.py:415), a capture that matches a deferred task wakes it (revisit set to today); T-0450, T-0958, T-1183, T-1802 core.deferral_due (core.py:7151) and until_condition (core.py:7140): date, local minute, when PATH changes, installed NAME, exists PATH; reset parsed in cli.py:1283
- interface: sampo deferred review|list|check [--dry-run] (registered in cli.py with a help tier, named in the fmdeferral MASTER.md bullet): check exits 1 naming each deferred task with a date past FAR_DAYS, a due condition the review has not revived, or no condition
- decision: file order, so no two children share a file in one wave: MASTER.md conditions, then idle, then review; deferral.py and docs/map/files-lib-5.md conditions, then review, then read; test_defer_conditions.py conditions, then far; cli.py far, then review; night.py idle, then review, then sweep; test_night_trigger.py sweep, then docs; docs/map/files-lib-3.md week, then docs
## Assumptions (confidence)
## Acceptance criteria
- [ ] sampo task defer ID --until a date 8 days ahead and sampo task block ID WHY --until the same date exit non-zero naming every condition kind and change nothing; a date 7 days ahead and closed T-X, usage under N and match are stored; the seven tests that deferred or blocked to a far date pass on a near date or a condition — verify with `python3 plugin/tests/run.py test_defer_conditions test_inbox_more test_planning test_genesis test_robustness test_task_ergonomics test_wake_deferred test_blocked_review`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] extend test_defer_conditions with the CLI cases, then route the task defer and task block --until parse in cli.py through deferral.parse and rewrite both --until help texts  <- CURRENT
2. [ ] move each far date in the seven tests (one line each: test_inbox_more:85, test_planning:31, test_genesis:1104 and 3218, test_robustness:109, test_task_ergonomics:124, test_wake_deferred:17, test_blocked_review:126) to a near date or a condition that keeps what the test checks
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:13:14Z created
- 2026-11-19T06:19:47Z set depends_on=['T-5259', 'T-5255']
- 2026-11-26T01:51:19Z batched into T-6790
## Follow-ups captured
