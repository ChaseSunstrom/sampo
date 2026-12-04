---
id: T-6990
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-26T23:11:32Z
updated: 2026-11-26T23:11:32Z
asked: derived
---
# lanes.py lists git names without -z in its remaining calls (diff --name-only sha^1 sha…
## Raw request
> lanes.py lists git names without -z in its remaining calls (diff --name-only sha^1 sha ~8423; ls-tree --name-only ~8440, ~8621): quoted names (a double quote, backslash, tab, newline) come back C-quoted and miss their files; sweep every git name listing in plugin/lib/sampo to -z. Found by T-5865's fix round.
> (a follow-up captured on T-6355)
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
- 2026-11-26T23:11:32Z created
## Follow-ups captured
