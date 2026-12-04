---
id: T-10412
type: PERFORMANCE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T15:37:40Z
updated: 2026-12-03T15:37:41Z
asked: derived
---
# Add a request-to-start metric: UTC timestamps on run.log lines, a per-minute runnable/free/live jsonl, and a top-blocking-class status line
## Raw request
> Add a request-to-start metric: UTC timestamps on run.log lines, a per-minute runnable/free/live jsonl, and a top-blocking-class status line
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] Every fm run log line carries a UTC timestamp, a per-minute jsonl holds runnable, free, live and the blocked-by-class tally, and fm serve status shows the top blocking class — verify with `python3 plugin/tests/run.py test_serve -k RunLogTimestamps`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Red test RunLogTimestamps in test_serve.py: log lines start with a UTC ISO stamp, a tick appends one jsonl row (runnable, free, live, held tally) at most once a minute, status_lines shows the top class, the repeated 'running N at once' prints only on change  <- CURRENT
2. [ ] Stamp the run's output in serve.py (a stamping stdout wrapper or print helper) and write the per-minute jsonl from the existing _held_back tally beside the run log; core.py only if a shared helper is needed
3. [ ] Show the top blocking class in status_lines and fix phase_summary so an all-zero phase line is omitted rather than printing 'slowest: plan 0.0'; run test_serve and the affected gates
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T15:37:40Z created
## Follow-ups captured
