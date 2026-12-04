---
id: T-9666
type: FIX
tier: L
status: captured
priority: urgent
scope: [plugin/lib/sampo/bus.py]
depends_on: []
source: discovered
created: 2026-12-01T20:32:26Z
updated: 2026-12-02T18:52:49Z
asked: derived
---
# SECURITY: fm conductor remote rm skips the name check that add applies: bus.py ~1263…
## Raw request
> SECURITY: fm conductor remote rm skips the name check that add applies: bus.py ~1263 unlinks _dir()/remote-NAME.json for a name like x/../../y; it deletes a *.json outside the bus dir when a remote-x directory exists. Add the same re.fullmatch(r'[\w.-]{1,40}') check before building the path, with a test.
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
- 2026-12-01T20:32:26Z created
## Follow-ups captured
- [ ] FIX: bus.py unlinks remote-<name>.json from a user-given name with no check (bus.py:1266) (f-a9b70e95 discovered)
