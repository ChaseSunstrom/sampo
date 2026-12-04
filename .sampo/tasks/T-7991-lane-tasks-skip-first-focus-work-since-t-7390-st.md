---
id: T-7991
type: FIX
tier: S
status: planned
priority: normal
scope: [plugin/lib/sampo/cli.py]
depends_on: []
source: discovered
created: 2026-11-29T10:26:43Z
updated: 2026-11-29T23:28:24Z
asked: derived
batched_in: T-8446
---
# Lane tasks skip first-focus work since T-7390 stamps base at lane new
## Raw request
> Lane tasks skip first-focus work since T-7390 stamps base at lane new
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] a lane-bound brief's first focus runs record_stated, base_note and _preflight — verify with `python3 plugin/tests/run.py test_focus test_lanes`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] red test: lane new then focus runs the first-focus work; key first_focus (cli.py ~5737) on plan0_at like T-7919's _started; review big.py:602/800/939 and core.py:7294 callers of _started for lane-stamped unfocused briefs  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-29T10:26:43Z created
- 2026-11-29T23:28:24Z batched into T-8446
## Follow-ups captured
## Context
Moved here from T-5290's follow-ups (f-d9528012), which only shared cli.py. T-7919's fix keys _started on plan0_at for lane-bound briefs; this is the same T-7390 cause at first_focus.
