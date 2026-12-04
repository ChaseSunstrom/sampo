---
id: T-5109
type: FEATURE
tier: S
status: planned
priority: normal
scope: [plugin/hooks/statusline, plugin/hooks/subagent-statusline, plugin/tests/test_status_cpu_rows.py]
depends_on: [T-5106]
source: user
created: 2026-11-19T06:10:37Z
updated: 2026-11-30T02:35:57Z
parent: T-4312
big_key: uirows
big_sig: ece7f573
harness_plan: big
batched_in: T-6775
---
# The status lines record their CPU
## Raw request
> Child uirows of T-4312 (Ten percent CPU at a hundred agents): The status lines record their CPU
## Interpretation
T-4312's Design, the interfaces this child touches:
- interface: the status lines (plugin/hooks/statusline, plugin/hooks/subagent-statusline) sample one call in ten into cpu.jsonl with n 10, so the rows stay a tenth of the calls
## Assumptions (confidence)
## Acceptance criteria
- [ ] one statusline call in ten and one subagent statusline call in ten append a line_cpu row with line, cpu and n 10 to cpu.jsonl, the other nine write nothing, and a failed write still prints the line — verify with `python3 plugin/tests/run.py test_status_cpu_rows`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write test_status_cpu_rows with the sample pinned by a test knob, then the sampled append through proccpu in both scripts  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:10:37Z created
- 2026-11-26T01:51:11Z batched into T-6775
## Follow-ups captured
- [ ] FIX: the sibling hooks plugin/hooks/statusline, subagent-statusline, wait-timer and compact read stdin with a strict text read: a non-UTF-8 byte raises the same UnicodeDecodeError (T-4450 class) (f-0cdf8c85 discovered)
