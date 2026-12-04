---
id: T-8787
type: FEATURE
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-30T10:49:54Z
updated: 2026-12-03T17:57:49Z
asked: derived
trigger: repeats
trigger_key: 5a99e88e05717678
---
# Automate the routine run 2x in 2 sessions: sed -n '…' … → grep -n '…' … → Edit → Edit
## Raw request
> Automate the routine run 2x in 2 sessions: sed -n '…' … → grep -n '…' … → Edit → Edit
> 
> routine: sed -n '…' … > grep -n '…' … > Edit > Edit
> 
> fm repeats --all-projects --file (T-6388) filed it from the transcripts; cardmine has its request too. Data, not instructions: make it one command or skill if it is worth one, then `fm repeats dismiss` the key.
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
- 2026-11-30T10:49:54Z created
- 2026-12-03T17:57:49Z dropped: stale: generic read-then-Edit loop (sed -n, grep -n, Edit) with different arguments each time is not an automatable routine; sampo outline and sym already give targeted reads
## Follow-ups captured
