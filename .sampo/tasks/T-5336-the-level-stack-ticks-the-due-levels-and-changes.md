---
id: T-5336
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/kalevala_stack.py, plugin/tests/test_kalevala_stack.py]
depends_on: [T-5331, T-5332, T-5333, T-5334, T-5041, T-5043]
source: user
created: 2026-11-19T06:14:02Z
updated: 2026-11-26T01:49:54Z
parent: T-4339
big_key: stack
big_sig: 1650c762
harness_plan: big
batched_in: T-6637
---
# The level stack ticks the due levels and changes the process below
## Raw request
> Child stack of T-4339 (Depth): The level stack ticks the due levels and changes the process below
## Interpretation
T-4339's Design, the interfaces this child touches:
- none names its files: read T-4339's Design
## Assumptions (confidence)
## Acceptance criteria
- [ ] on a fixture project at depth 3 with a fake runner, tick runs level 3 only on its due rounds; its units are one-knob variants of the live setup, screened by halving before full spans and chosen by levels.select behind the floor; the chosen setup is adopted as an act with an undo, below the floor or on a tie the parent stays live and the journal row says not enough signal; a tick stops at its budget share or deadline and records its spend, wall and local seconds and cache hits; a new process between rounds resumes from the journal and repeats no tick and no graded pair; dry_run returns per-level projection rows and writes nothing — verify with `python3 plugin/tests/run.py test_kalevala_stack`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] tests first, then kalevala_stack.tick(p, rnd, runner, dry_run, deadline) with the per-level wall-clock cap and budget share  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:14:02Z created
- 2026-11-19T06:20:24Z set depends_on=['T-5331', 'T-5332', 'T-5333', 'T-5334', 'T-5041', 'T-5043']
- 2026-11-26T01:49:54Z batched into T-6637
## Follow-ups captured
