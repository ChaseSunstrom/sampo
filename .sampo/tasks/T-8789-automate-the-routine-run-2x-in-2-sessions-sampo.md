---
id: T-8789
type: FEATURE
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-30T10:49:59Z
updated: 2026-12-03T17:57:46Z
asked: derived
trigger: repeats
trigger_key: ba74c0690ebecfb2
---
# Automate the routine run 2x in 2 sessions: sampo task show … → sampo task show … → sampo…
## Raw request
> Automate the routine run 2x in 2 sessions: sampo task show … → sampo task show … → sampo task finish …
> 
> routine: sampo task show … > sampo task show … > sampo task finish …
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
- 2026-11-30T10:49:59Z created
- 2026-12-03T17:57:46Z dropped: done on trunk: sampo task show takes several ids in one call (cli.py task_show, T-5599) and sampo task finish is the one-call close
## Follow-ups captured
