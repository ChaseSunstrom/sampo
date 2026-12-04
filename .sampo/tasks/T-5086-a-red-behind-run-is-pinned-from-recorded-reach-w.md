---
id: T-5086
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/lanes.py, plugin/tests/test_pm_trace_reach.py]
depends_on: [T-5083]
source: user
created: 2026-11-19T06:10:16Z
updated: 2026-12-02T01:07:42Z
parent: T-4308
big_key: c6
big_sig: f0c87b65
harness_plan: big
batched_in: T-6772
---
# A red behind run is pinned from recorded reach, with no bisection
## Raw request
> Child c6 of T-4308 (Live at once, proved behind): A red behind run is pinned from recorded reach, with no bisection
## Interpretation
T-4308's Design, the interfaces this child touches:
- none names its files: read T-4308's Design
## Assumptions (confidence)
## Acceptance criteria
- [ ] three pending merges with recorded reach and a red HEAD run whose red class only the second reaches: the second is marked red and reverted with zero bisection runs and its revert note says it was pinned from recorded reach; a class two merges reach, or none, goes to _pm_first_red as today — verify with `python3 plugin/tests/run.py test_pm_trace_reach`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] pm_record stores reach; pm_run, once the flake rerun at HEAD stays red, maps each red class to the pending merges whose reach holds it before it calls _pm_first_red  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:10:16Z created
- 2026-11-26T01:51:09Z batched into T-6772
## Follow-ups captured
- [ ] FEATURE: One predicate for test and prose across triggers.py:1211 (prose = DOC or _TEST_DIR), lanes.py:3280 and :3361 (protected-path and security-surface skips use _TEST_DIR): a production file in spec/ or tests/ skips the checks. Use core._is_tes… (f-0669d414 discovered) — whole text: audits/T-5086.finding-0669d414.md
- [ ] FEATURE: an L task no longer waits on the lead: sampo lane brief on an L plans it (cheap planner agent, Approach + criteria), runs sampo task split into M/S children over the work graph and briefs them as one batch of builder lanes, keeping the adv… (f-a1e581d2 discovered) — whole text: audits/T-5086.finding-a1e581d2.md
- [ ] FEATURE: - EXEMPT_CAUSES never reaches the ledger in practice (lanes.py raises before guard). Harmless (f-0546db90 discovered)
- [ ] FEATURE: T-7047 follow-up: the lane breaker (TRIP_N=5 lane_recover events in 6 h) is unreachable on the automatic recover path: recover refuses the third recovery at its own RECOVERIES_MAX=2 cap (lanes.py, near recover's guard) before the ledger co… (f-b271ed02 discovered) — whole text: audits/T-5086.finding-b271ed02.md
- [ ] CLEAN: Verify the 3 test_lanes failures (AlreadyTrueNeedsOwnTest keyword filter with equals, RecoverAfterStop touched-after-return, a lane without edit not bound to an unread task) against a clean HEAD before the T-7047 lane lands; if T-7047's la… (f-ce3615ce discovered) — whole text: audits/T-5086.finding-ce3615ce.md
- [ ] FEATURE: lanes.py `_record_refused` (:923-938) swallows LockTimeout and OSError with no log, a separate task. Noticed: `c.redact` does not strip control characters, so a repo-wide sweep for raw prints of exte… (f-b04830f0 discovered)
- [ ] FEATURE: post-merge: a timed-out PARENT rerun still reverts the merge (lanes.py _pm_judge parent branch); T-6039 gives a timed-out alone rerun no verdict, the parent run should be the same (f-46493d86 discovered)
- [ ] FEATURE: lane_stop kind 'refused' with empty arg is mapped to red_after_merge (lanes.py _STOP_KINDS) even when the land parked for a CHANGELOG.md lease (T-6342 at 2026-11-30T19:15Z); the runner then reworks a lane that was never red. Record a disti… (f-96cc2bf4 discovered) — whole text: audits/T-5086.finding-96cc2bf4.md
- [ ] FEATURE: lanes.py:1262-1263 rows lack `conflicted`; lanes.py:2329 imports train outside its try (f-6512f037 discovered)
- [ ] FEATURE: Per-launch heartbeat or agent id for a stale brief stamp (T-7008 residual): a builder with no builder_proc that runs past FM_BRIEF_STALE_H without focusing can be re-briefed; lanes.py _stale_stamp (f-a94b4556 followup)
