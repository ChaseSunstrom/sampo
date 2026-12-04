---
id: T-8722
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-30T08:31:00Z
updated: 2026-12-03T17:57:41Z
asked: derived
trigger: repeats
trigger_key: 1544d781eef7bba6
done_in: T-7943
---
# Automate the routine run 2x in 2 sessions: sampo audit prep … → Agent sampo:fm-reviewer…
## Raw request
> Automate the routine run 2x in 2 sessions: sampo audit prep … → Agent sampo:fm-reviewer → git diff --stat
> 
> routine: sampo audit prep … > Agent sampo:fm-reviewer > git diff --stat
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
- 2026-11-30T08:31:00Z created
- 2026-12-03T17:57:41Z done in T-7943: done on trunk: sampo audit ready ID (auditrun.py:814) is audit prep + reviewer hand-off; sampo task show --diff (cli.py task_show, T-7937) prints git diff --stat
## Follow-ups captured
