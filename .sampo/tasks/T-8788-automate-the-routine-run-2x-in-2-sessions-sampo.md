---
id: T-8788
type: FEATURE
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-30T10:49:57Z
updated: 2026-12-03T17:57:43Z
asked: derived
trigger: repeats
trigger_key: da25fdf5d8386a4f
---
# Automate the routine run 2x in 2 sessions: sampo task show … → sampo task finish … →…
## Raw request
> Automate the routine run 2x in 2 sessions: sampo task show … → sampo task finish … → sampo task log …
> 
> routine: sampo task show … > sampo task finish … > sampo task log …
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
- 2026-11-30T10:49:57Z created
- 2026-12-03T17:57:43Z dropped: done on trunk: sampo task show takes several ids in one call (cli.py task_show, T-5599) and sampo task finish is the one-call close; the log line is free text, nothing left to fold
## Follow-ups captured
