---
id: T-9623
type: FIX
tier: S
status: planned
priority: normal
scope: [plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py]
depends_on: []
source: discovered
created: 2026-12-01T18:25:24Z
updated: 2026-12-01T18:27:00Z
asked: derived
builder: 2026-12-01T18:27:00Z
builder_model: local
builder_local: jarvis
inferred_deps: [T-9032]
inferred_why: T-9032: named in its request
---
# fm lane fixes drops a review's MEDIUM finding: T-9032's '- MEDIUM — serve.py:2509, 2532 — …' line was missing from its fixes list while the LOW one was kept (split at '2532 and 1872')
## Raw request
> fm lane fixes drops a review's MEDIUM finding: T-9032's '- MEDIUM — serve.py:2509, 2532 — …' line was missing from its fixes list while the LOW one was kept (split at '2532 and 1872')
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] a review with '- MEDIUM — f.py:10, 20 — text' lists that finding in fm lane fixes — verify with `python3 plugin/tests/run.py test_lanes -k FixesKeepsMedium`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Failing test FixesKeepsMedium from research T-9032-review's two findings; fix the finding parser so a comma-listed location keeps its line  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lanes -k FixesKeepsMedium` → ✗ exit 1 · run.py: no test matches test_lanes with -k FixesKeepsMedium [ran] [world c30dcdb9a4] (2026-12-01T18:26:42Z)
## Log
- 2026-12-01T18:25:24Z created
- 2026-12-01T18:27:00Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-9623.builder.md
## Follow-ups captured
