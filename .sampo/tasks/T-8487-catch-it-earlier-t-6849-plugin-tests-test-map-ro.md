---
id: T-8487
type: FEATURE
tier: S
status: dropped
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-30T01:06:59Z
updated: 2026-12-03T17:56:45Z
asked: derived
inferred_deps: [T-6849]
inferred_why: T-6849: named in its request
---
# Catch it earlier (T-6849): plugin/tests/test_map_room.py (room floor and 160-char index…
## Raw request
> T-6849 (Batch: Trunk red: test_cli.HelpRegistrations, …; Trunk red: test_cli.HelpRegistrations, …; Trunk red: test_cli.HelpRegi…) wasn't caught before it shipped: plugin/tests/test_map_room.py (room floor and 160-char index test) would catch it; it was red on trunk because index lines grew past the limit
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
- 2026-11-30T01:06:59Z created
- 2026-12-03T17:56:45Z dropped: done on trunk: plugin/tests/test_map_room.py test_every_index_line_in_the_file_map_is_160_characters_or_fewer exists (line 52) and MapRoom is green (8 tests OK)
## Follow-ups captured
