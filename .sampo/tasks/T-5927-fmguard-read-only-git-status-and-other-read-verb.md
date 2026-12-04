---
id: T-5927
type: SECURITY
tier: S
status: captured
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-22T18:31:04Z
updated: 2026-11-26T01:49:58Z
asked: derived
batched_in: T-6642
---
# Fmguard read_only: git status (and other read verbs) can run core.fsmonitor /…
## Raw request
> fmguard read_only: git status (and other read verbs) can run core.fsmonitor / core.hooksPath-free config programs from repo config; allow-list status only with -c core.fsmonitor=false impossible (git -c refused), so decide: refuse plain git status in untrusted repos or check .git/config for fsmonitor first (found by T-5916's builder)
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
- 2026-11-22T18:31:04Z created
- 2026-11-26T01:49:58Z batched into T-6642
## Follow-ups captured
