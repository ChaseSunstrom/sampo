---
id: T-5661
type: FEATURE
tier: M
status: captured
priority: normal
scope: [plugin/lib/sampo/release.py]
depends_on: []
source: user
created: 2026-11-22T06:08:45Z
updated: 2026-11-26T01:51:20Z
batched_in: T-6792
---
# `sampo ship --bg` starts the ship detached with its log in state and `sampo ship…
## Raw request
> FEATURE: `sampo ship --bg` starts the ship detached with its log in state and `sampo ship --status` prints one line: phase, elapsed against typical, result @plugin/lib/sampo/release.py
> CONTEXT: (C44, saving 3) sampo ship (release.py:1429) runs in the foreground for its whole gate run, so it is backgrounded by hand: 18 ship*.out files in ~/.cache/claude-ops and a solved-before row that polls `pgrep -f "[s]ampo ship"` and tails ship-1115l.out; sampo lane land --bg does it already (lanes.py:3359). Release and CI exist as verbs (release.py:215, ci.py:1, workflowlint.py:1) and a card cannot ship (callcards.py:9-14: no socket). Tier hint: M.
> DONE-WHEN: --bg returns at once with the log path and registers a job, and --status reads it :: python3 plugin/tests/run.py test_ship -k bg_status
> DONE-WHEN: the help lists both flags :: sampo ship --help | grep -q -- --bg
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
- 2026-11-22T06:08:45Z created
- 2026-11-26T01:51:20Z batched into T-6792
## Follow-ups captured
