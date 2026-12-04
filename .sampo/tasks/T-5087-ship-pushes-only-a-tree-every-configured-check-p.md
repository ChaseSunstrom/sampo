---
id: T-5087
type: FEATURE
tier: S
status: planned
priority: normal
scope: [plugin/lib/sampo/release.py, plugin/tests/test_ship_behind_pass.py]
depends_on: [T-5083]
source: user
created: 2026-11-19T06:10:16Z
updated: 2026-12-02T18:54:11Z
parent: T-4308
big_key: c9
big_sig: ed369709
harness_plan: big
batched_in: T-6773
---
# Ship pushes only a tree every configured check passed
## Raw request
> Child c9 of T-4308 (Live at once, proved behind): Ship pushes only a tree every configured check passed
## Interpretation
T-4308's Design, the interfaces this child touches:
- note: external deps for expand: c8 waits on T-5040, T-5042 and T-5007 (T-5007 rewrites train._run, about 250 lines in flight); c10 also waits on T-5005 for the measure. T-4986, T-5075, T-5004, T-5005, T-5023 and T-5047 touch train.py lightly (rebase only); T-5046 touches release.py outside _verified.
## Assumptions (confidence)
## Acceptance criteria
- [ ] release._verified takes a pm_full_pass row that names every configured check, refuses one that lacks any (the ship then runs its own gate), and takes a suite-only row only when the train recorded pass covers the other checks on that tree — verify with `python3 plugin/tests/run.py test_ship_behind_pass`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] in _verified compare the row checks with the configured checks, reading the train pass through cli._cached_pass for a suite-only row  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:10:16Z created
- 2026-11-26T01:51:10Z batched into T-6773
## Follow-ups captured
- [ ] FIX: REVIEWED_UNROUTED and REVIEWED_CARRY_ON exemptions are keyed by (file, function), so a new repo write added to an exempt function passes silently; key each to its sink label or line (reviewer MEDIUM, release.py _commit example) (f-40ce3664 discovered)
- [ ] FIX: FIX: ship --check counts a merge only through its lacking second-parent commits: a merge whose own hand-resolved change origin lacks, with its lane commits already on main by patch, checks 0 while ship's picks include the merge (release.py… (f-48ca16a2 discovered) — whole text: audits/T-5087.finding-48ca16a2.md
