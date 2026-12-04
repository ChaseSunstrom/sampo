---
id: T-10484
type: FEATURE
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T18:42:08Z
updated: 2026-12-03T18:42:31Z
asked: derived
---
# Quota-aware lane ceiling: sampo lane max auto narrows or widens the builder cap by the 5-hour and weekly usage pace
## Raw request
> Quota-aware lane ceiling: sampo lane max auto narrows or widens the builder cap by the 5-hour and weekly usage pace
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] budget.quota_ceiling(base, windows) maps usage pace to a lane cap (full when both windows project <=60% at reset, linear down to 1 as a window projects to 100%+, base when no reading stands); builders_cap follows it only under sampo lane max auto — verify with `python3 plugin/tests/run.py test_quota_ceiling`
- [ ] sampo lane max auto turns it on, sampo lane max N turns it off (fixed N again), and sampo lane max prints the effective cap and why — verify with `python3 plugin/tests/run.py test_quota_ceiling`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Add pure budget.quota_ceiling(base, windows) with the pace-to-cap rule and fail-open on unknown or stale readings, with unit tests first (red)  <- CURRENT
2. [ ] Wire lanes.builders_cap and sampo lane max auto|N so the effective cap follows quota only when auto is on; show cap, base and the narrowing window in sampo lane max output
3. [ ] Docs line in the lane max help and CHANGELOG; capture the ramp (4,8,16 gated on cost per lane, first-pass rate, p90) as a follow-up task
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T18:42:08Z created
- 2026-12-03T18:42:31Z dropped: duplicate of T-3343, filed by mistake before the existing capture was planned
## Follow-ups captured
