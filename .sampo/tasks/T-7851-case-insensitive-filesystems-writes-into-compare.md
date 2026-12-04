---
id: T-7851
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-29T03:43:14Z
updated: 2026-11-29T03:43:14Z
asked: derived
---
# Case-insensitive filesystems: _writes_into compares path strings to the plugin root, so…
## Raw request
> Case-insensitive filesystems: _writes_into compares path strings to the plugin root, so an output redirect spelled with other case (PLUGIN/lib/fmguard.py) on such a filesystem can skip the prefix test; fix by comparing (st_dev, st_ino) of ancestors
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
- 2026-11-29T03:43:14Z created
## Follow-ups captured
