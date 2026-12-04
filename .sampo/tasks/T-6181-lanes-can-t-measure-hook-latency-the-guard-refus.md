---
id: T-6181
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-23T04:44:47Z
updated: 2026-12-02T06:51:50Z
asked: derived
done_in: T-6845
---
# Lanes can't measure hook latency: the guard refuses plugin/tests/bench_hooks.py from a lane (it sets FOREMAN_HOME), so every brief that asks for PreToolUse p95 before and after gets no number
## Raw request
> Lanes can't measure hook latency: the guard refuses plugin/tests/bench_hooks.py from a lane (it sets FOREMAN_HOME), so every brief that asks for PreToolUse p95 before and after gets no number
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] a builder lane runs one sanctioned hook bench form (sampo bench hooks --json [--hook NAME] [--runs N], scratch state under the lane's own temp dir) that the guard admits, and its output names p50/p95 per hook; the guard still refuses a FOREMAN_HOME pointing at real state — verify with `python3 plugin/tests/run.py test_perf_bench -k LaneHookBench`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] test-first: LaneHookBench red on trunk  <- CURRENT
2. [ ] a sampo bench hooks verb wrapping bench_hooks with a lane-scoped scratch home; the guard's FOREMAN_HOME rule admits that verb; builder_brief's speed line names it
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-23T04:44:47Z created
- 2026-11-26T01:51:49Z batched into T-6845
- 2026-12-02T06:51:50Z done in T-6845 (batch)
## Follow-ups captured
