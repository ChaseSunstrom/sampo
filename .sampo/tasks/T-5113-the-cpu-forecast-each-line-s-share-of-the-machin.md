---
id: T-5113
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/cpuforecast.py, plugin/tests/test_cpu_forecast.py]
depends_on: [T-5105, T-5107, T-5108, T-5109]
source: user
created: 2026-11-19T06:10:37Z
updated: 2026-11-26T01:51:11Z
parent: T-4312
big_key: forecast
big_sig: 9a5fe845
harness_plan: big
batched_in: T-6775
---
# The CPU forecast: each line's share of the machine at N agents
## Raw request
> Child forecast of T-4312 (Ten percent CPU at a hundred agents): The CPU forecast: each line's share of the machine at N agents
## Interpretation
T-4312's Design, the interfaces this child touches:
- none names its files: read T-4312's Design
## Assumptions (confidence)
## Acceptance criteria
- [ ] from fixture hook_ms, subagent and tool rows in events.jsonl, hook_cpu, verb_cpu and line_cpu rows in cpu.jsonl and costs.jsonl rows, forecast gives each line's calls per agent-hour, CPU per call and % of the machine at 100 agents beside its allowance, ranked; a fast hook_ms row with no cpu takes the budget's estimate, marked; a test run under a verb's id counts once, to tests; a window longer than the rows is clipped and said — verify with `python3 plugin/tests/run.py test_cpu_forecast`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write test_cpu_forecast on a temp state dir, then cpuforecast.rows, agent_hours and forecast  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:10:37Z created
- 2026-11-26T01:51:11Z batched into T-6775
## Follow-ups captured
