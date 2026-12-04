---
id: T-9606
type: CLEAN
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T17:33:01Z
updated: 2026-12-01T17:33:01Z
asked: derived
inferred_deps: [T-3339]
inferred_why: T-3339: named in its request
---
# T-3339 audit leftovers (LOW): (1) outside.cc_watch files adapt for minors[:20] but…
## Raw request
> CLEAN: T-3339 audit leftovers (LOW): (1) outside.cc_watch files adapt for minors[:20] but returns newer[:20]: derive both from one list; (2) outside._get returns a body cut at the limit as success: say truncated; (3) scout._save_cache is an unlocked read-modify-write shared with the night probe: lock it; (4) under FOREMAN_CC_CHANGELOG_URL the adapt bullets come from the old cache, not the override text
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
- 2026-12-01T17:33:01Z created
## Follow-ups captured
