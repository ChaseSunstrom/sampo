---
id: T-8636
type: FIX
tier: L
status: captured
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-30T06:04:50Z
updated: 2026-11-30T06:41:00Z
asked: verbatim
batched_in: T-8672
---
# Fix rounds sweep the class: each round lists the sibling and caller sites it checked, so…
## Raw request
> FIX: Fix rounds sweep the class: each round lists the sibling and caller sites it checked, so round 2 does not find the same kind of defect next door
>   17,344 findings in round 2 or later over 280 tasks: edge 3,301, docs/CHANGELOG 2,964, security 1,343, unswept siblings or callers 921, untested claims 740, re-implemented helpers 443; 723 of 955 fix rounds were followed by another changes_asked.
>   Cause: the fixer brief (lanepilot.py fix prompt) lists the findings only; nothing asks for the callers (sampo graph blast / sampo sym) or same-shape sites, nor checks the report names them.
>   Fix: the fix brief carries the blast set of each finding's file and the grep of the finding's pattern; the fixer's report must list each site checked with keep or fix; the pilot refuses a fix report with no sweep list; docs/CHANGELOG lines are drafted mechanically before round 1.
>   Overlaps: T-6843 T-8379 T-8420 T-7544 T-8427.
> CONTEXT: The user asked on 2026-11-29: "And not just failures, but everything, why things took so long, weren't caught, or done quicker, and for cheaper, etc." Mined: the ledger since 2026-11-22 for time (where task hours go), cost (every recorded USD row), escapes (defects a later task found) and rework (repeat rounds, refusals, edits after start). Classes already covered by open tasks got data notes there; the items below are the classes no open task covers. Fix the class, not the instance.
> DONE-WHEN: a fix brief names the callers and same-shape sites, and a fix report without a sweep list is sent back without a paid re-review :: python3 plugin/tests/run.py test_lanepilot_fix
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
- 2026-11-30T06:04:50Z created
- 2026-11-30T06:40:26Z batched into T-8672
- 2026-11-30T06:41:00Z data: 2,964 of 17,344 round-2+ findings are docs/CHANGELOG; the class sweep should draft those lines at the builder, not leave them to round 2 (brainstorm T-8623)
## Follow-ups captured
