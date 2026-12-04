---
id: T-5090
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/train.py, plugin/tests/test_train_live.py]
depends_on: [T-5082, T-5084, T-5086, T-5087, T-5088, T-5040, T-5042, T-5007]
source: user
created: 2026-11-19T06:10:16Z
updated: 2026-11-26T01:51:10Z
parent: T-4308
big_key: c8
big_sig: db4147d6
harness_plan: big
batched_in: T-6773
---
# The train lands live in live mode
## Raw request
> Child c8 of T-4308 (Live at once, proved behind): The train lands live in live mode
## Interpretation
T-4308's Design, the interfaces this child touches:
- note: existing (code, review): train._unchecked (plugin/lib/sampo/train.py near 2925, T-4767) already holds a lane out of a train unless its check is green at its tip or its newest affected run is clean; livegate.own_green is the first half of that rule, and c8 makes _unchecked call it rather than keep a copy.
- note: existing (code, review): train._run already computes each lane reach, the tests its diff reaches on the merged scratch tree (reach(i), plugin/lib/sampo/train.py near 866); c8 records that set as the merge reach and never computes it again.
- note: external deps for expand: c8 waits on T-5040, T-5042 and T-5007 (T-5007 rewrites train._run, about 250 lines in flight); c10 also waits on T-5005 for the measure. T-4986, T-5075, T-5004, T-5005, T-5023 and T-5047 touch train.py lightly (rebase only); T-5046 touches release.py outside _verified.
## Assumptions (confidence)
## Acceptance criteria
- [ ] in live mode a two-lane train of check-green lanes runs only their interaction tests, the tests both lanes reach, the front checks and the hook smoke, never a behind check, fast-forwards, records each merge with behind and reach, and marks the green ref at the tip; a test both lanes reach and trunk does not is in the front run; gated mode marks the green ref too and otherwise runs as today; a lane not check-green runs its whole affected set — verify with `python3 plugin/tests/run.py test_train_live`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] in train._run read livegate.mode; in live mode narrow the suite names to the interaction union of check-green lanes plus the tests two or more lanes reach (reach(i)), and leave the behind checks out of gate and confirm  <- CURRENT
2. [ ] train._unchecked calls livegate.own_green for its check-green rule
3. [ ] pass behind and reach (the reach(i) set) to pm_record; after each fast-forward whose smoke passed call greenref.mark on the landed tip, in both modes
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:10:16Z created
- 2026-11-19T06:17:57Z set depends_on=['T-5082', 'T-5084', 'T-5086', 'T-5087', 'T-5088', 'T-5040', 'T-5042', 'T-5007']
- 2026-11-25T23:50:48Z note: from T-5084: livegate.mode defaults to gated (train.live_mode's rule, not the design's 'default live'); livegate.interaction wants p rooted at the merged tree, raises cli.UsageError when it can't answer (run the suite then), and calls cli.affected twice per lane (cost unmeasured on the real repo)
- 2026-11-26T01:51:10Z batched into T-6773
## Follow-ups captured
