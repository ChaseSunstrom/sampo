---
id: T-9554
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T15:47:01Z
updated: 2026-12-03T17:41:06Z
asked: derived
trigger: lane-stuck
trigger_key: a6aaec5f0b71db64
inferred_deps: [T-8359, T-8600]
inferred_why: T-8359: named in its request; T-8600: named in its request
---
# FIX: T-8600's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-8600's lane stopped for good, and the runner won't resume it
> lane stuck: T-8600
> CONTEXT: lane ~/.claude/foreman.lanes/T-8359 at e83bb6b44ce6 holds its work. Its last reasons: the lane pilot left it at 'changes needed: waiting for the builder's next commit'; open findings: (intent): LOW plugin/lib/fmguard.py:8361 The diff adds CLAUDE_CONFIG_DIR and CLAUDE_PLUGIN_DATA as watched state names, which the request's categories (glue, indirect, na / (intent): LOW plugin/tests/test_guard.py:6370 The acceptance criterion runs only plugin.tests.test_guard_sampo, but the glue fix…
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-8600: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-01T15:47:01Z created
- 2026-12-03T17:41:06Z dropped: stale: T-8600 lane removed and task unblocked (status planned, builder brief written) 2026-12-03
## Follow-ups captured
