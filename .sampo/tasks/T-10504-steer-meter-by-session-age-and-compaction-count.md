---
id: T-10504
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T19:02:54Z
updated: 2026-12-03T19:03:36Z
asked: derived
---
# Steer meter by session age and compaction count, failing when the rate rises (T-4131 part 4)
## Raw request
> Steer meter by session age and compaction count, failing when the rate rises (T-4131 part 4)
## Interpretation
Reading 1 (chosen): steermeter.py groups the already-read messages by session age band and by the session's compaction count and reports steers per 100 messages for each, and a scorecard or doctor line fails when the rate rises with age beyond the noise floor. Reading 2 (ruled out): a new meter with its own model reads: the book already holds every read message, so a second reader would double the model cost.
## Assumptions (confidence)
## Acceptance criteria
- [ ] sampo steers reports steers per message by session age band and compaction count from the existing book, and a scorecard or doctor line fails when the rate rises with age beyond MIN_TREND — verify with `python3 plugin/tests/run.py test_steermeter_age`
## Non-goals
## Approach (options → choice → why)
Option 1: add buckets to the existing rates and a trend test using MIN_TREND; likely outcome: the metric the user asked for at no model cost. Option 2: use-what-exists: only sampo steers by root; likely outcome: no age or compaction view. Option 3: do-less: report the buckets without a failing line; fails if a rising rate goes unnoticed. Option 4: read transcripts for compaction counts at each report; fails if slow, so the count is stamped from the ledger or the transcript once per tick. Choice 1 (70%).
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Test first (red today): bands and the failing line on a fixture book  <- CURRENT
2. [ ] Add the age and compaction buckets to steermeter.py and the failing line to scorecard or doctor
3. [ ] Run test_steermeter and test_steermeter_age, then sampo check
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T19:02:54Z created
## Follow-ups captured
