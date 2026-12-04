---
id: T-9519
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T15:45:22Z
updated: 2026-12-03T17:40:30Z
asked: derived
trigger: lane-stuck
trigger_key: cada780cb7e417a2
inferred_deps: [T-6829]
inferred_why: T-6829: named in its request
---
# FIX: T-6829's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-6829's lane stopped for good, and the runner won't resume it
> lane stuck: T-6829
> CONTEXT: lane ~/.claude/foreman.lanes/T-6829 at 84d5d47c3815 holds its work. Its last reasons: - 2026-11-30T09:38:34Z blocked: Only T-6271 is met (step 2: bench_records_claude_code_version passes). T-5919, T-6284 and T-6528 ask for removal, and the plan's retire choice fails its own precondition: fm run --runner reaches fm code --worker (serve._session_cmd), fm new check loads user extensions through smithtui, louhi.py and scene.py read fm code bench results. Removing them needs design cal…
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-6829: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-01T15:45:22Z created
- 2026-12-03T17:40:30Z dropped: stale: T-6829 unblocked 2026-12-03T17:10 (planned again); the stuck condition is gone
## Follow-ups captured
