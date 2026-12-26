---
id: T-6367
type: FIX
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-25T09:59:35Z
updated: 2026-11-30T04:57:50Z
asked: derived
inferred_deps: []
done_in: T-8309
---
# Trunk red:…
## Raw request
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-25T09:59:35Z created
- 2026-11-25T09:59:38Z set type=FIX, tier=S
- 2026-11-27T01:02:23Z 2026-11-26 19:2x: also red on trunk now: test_lanes.RecoverAfterStop.test_a_lane_touched_after_the_return_or_whose_stamp_a_resume_cleared_is_left_alone ('T-0001' unexpectedly found in {'T-0001': ('no_report', '')}); suspects the merges of T-6982 and T-6977 (last 30 min); bisect 3d179ea0b..HEAD, fix the cause
- 2026-11-27T01:05:33Z set priority=urgent
- 2026-11-27T18:33:08Z 2026-11-27 12:4x: also red on trunk: test_lane_train.AffectedGate.test_an_empty_claim_still_owes_the_post_merge_verify, NameError on the name lanes (test added by eaa4f843c, T-5365 review round 1): the test module never binds it
- 2026-11-29T03:06:17Z folded in from a discovered capture: Trunk red: test_guard_option_inventory.OptionInventory.test_every_option_that_runs_its_value_is_read_by_the_guard fails on foreman/build 1ae5ee9fa4: {'exam model': ['cmd_exam']} reaches a command position but fmguard._fm_stored does not re… (f-bece8b1c) — whole text: audits/T-6367.finding-bece8b1c.md
- 2026-11-29T23:25:41Z batched into T-8309
- 2026-11-30T04:57:50Z done in T-8309 (batch)
## Follow-ups captured
