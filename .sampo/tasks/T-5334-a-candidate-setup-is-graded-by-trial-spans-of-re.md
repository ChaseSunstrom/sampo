---
id: T-5334
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/kalevala_trials.py, plugin/tests/test_kalevala_trials.py]
depends_on: [T-5331, T-5043]
source: user
created: 2026-11-19T06:14:02Z
updated: 2026-11-26T01:49:54Z
parent: T-4339
big_key: trials
big_sig: 6abff6ec
harness_plan: big
batched_in: T-6637
---
# A candidate setup is graded by trial spans of real rounds
## Raw request
> Child trials of T-4339 (Depth): A candidate setup is graded by trial spans of real rounds
## Interpretation
T-4339's Design, the interfaces this child touches:
- none names its files: read T-4339's Design
## Assumptions (confidence)
## Acceptance criteria
- [ ] on a fixture project with fake tower exam lines and two live spans, results gives each setup only the scenarios closed by runs graded inside its own spans (train split, a scenario counts when every graded line of its run closed it); a setup never live is pending; the runner through levelcache.run grades no setup and scenario pair twice across rounds or processes; next names an untried candidate first and none once all are graded — verify with `python3 plugin/tests/run.py test_kalevala_trials`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] tests first, then kalevala_trials.py: results, runner, next, on kalevala_setups.history and rune.exam_lines  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:14:02Z created
- 2026-11-19T06:20:23Z set depends_on=['T-5331', 'T-5043']
- 2026-11-26T01:49:54Z batched into T-6637
## Follow-ups captured
