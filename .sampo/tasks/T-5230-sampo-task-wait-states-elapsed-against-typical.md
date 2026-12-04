---
id: T-5230
type: FEATURE
tier: S
status: planned
priority: normal
scope: [plugin/lib/sampo/cli.py, plugin/tests/test_task_wait_typical.py]
depends_on: [T-5228, T-5225]
source: user
created: 2026-11-19T06:12:41Z
updated: 2026-11-26T01:51:17Z
parent: T-4320
big_key: taskwait
big_sig: a662883f
harness_plan: big
batched_in: T-6786
---
# sampo task wait states elapsed against typical
## Raw request
> Child taskwait of T-4320 (Nothing sits): sampo task wait states elapsed against typical
## Interpretation
T-4320's Design, the interfaces this child touches:
- decision: a wait past 1.5 times typical is already said for two live jobs: selfcheck.slow_jobs (T-3482: the full gates and the ship test, SLOW_X 1.5, SLOW_OVER_S 60), and T-5034 (in flight) adds selfcheck.typical_s(p, event, now) and jobprog rows with elapsed against typical on the live page; missing: a typical for a waited command or the train, the timer waking on it, and sampo task wait saying it (cli.py:3975 prints seconds so far only)
## Assumptions (confidence)
## Acceptance criteria
- [ ] a still-running evidence run prints its elapsed and its command typical from selfcheck.typical_of; once over_typical it adds that it runs past its usual time, with its log and how to stop it; with no history it prints elapsed alone — verify with `python3 plugin/tests/run.py test_task_wait_typical`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] in cli.task_wait the still-running line reads selfcheck.typical_of and over_typical, tests first in plugin/tests/test_task_wait_typical.py  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:12:41Z created
- 2026-11-19T06:19:23Z set depends_on=['T-5228', 'T-5225']
- 2026-11-26T01:51:17Z batched into T-6786
## Follow-ups captured
