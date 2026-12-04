---
id: T-10015
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T11:18:29Z
updated: 2026-12-02T11:18:29Z
asked: derived
inferred_deps: [T-3111, T-3339, T-3516, T-3935, T-3971]
inferred_why: T-3111: named in its request; T-3339: named in its request; T-3516: named in its request; T-3935: named in its request; T-3971: named in its request
---
# Lane recover sweeps burn a strike on every stopped lane even when nobody launches the…
## Raw request
> FIX: lane recover sweeps burn a strike on every stopped lane even when nobody launches the printed fixer: attempts batched at 2026-12-01T18:28Z and 2026-12-02T00:30Z with '?' reasons left 22 lanes at three strikes (T-3111 T-3339 T-3516 T-3935 T-3971 T-4913 T-4978 T-5041 T-5083 T-5410 T-5604 T-5831 T-6161 T-6187 T-7026 T-8091 T-8123 T-8232 T-8600 T-9121 T-9177 T-9594), so recover --all now prints no launch lines. Done when: a strike counts only when a builder actually started on the printed brief (agent start or lane tip moved), unlaunched sweeps add none, and the 22 lanes regain their strikes; test in test_lanes.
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
- 2026-12-02T11:18:29Z created
## Follow-ups captured
