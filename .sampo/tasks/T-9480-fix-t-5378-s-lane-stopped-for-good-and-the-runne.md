---
id: T-9480
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T15:43:46Z
updated: 2026-12-03T17:40:17Z
asked: derived
trigger: lane-stuck
trigger_key: 14de19e5e4ac8075
inferred_deps: [T-5378]
inferred_why: T-5378: named in its request
---
# FIX: T-5378's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-5378's lane stopped for good, and the runner won't resume it
> lane stuck: T-5378
> CONTEXT: lane ~/.claude/foreman.lanes/T-5378 at 3aec2eacc8ab holds its work. Its last reasons: - 2026-11-29T05:39:43Z speed note: 1 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/risk.py: subprocess.Popen([sys.executable, "-c", _TELL, libdir, p.root, *([line] if line… (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-5378: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-01T15:43:46Z created
- 2026-12-03T17:40:17Z dropped: stale: T-5378 is planned now (updated 2026-12-03), no longer stopped for good
## Follow-ups captured
