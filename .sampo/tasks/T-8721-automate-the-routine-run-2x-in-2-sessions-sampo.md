---
id: T-8721
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-30T08:30:57Z
updated: 2026-12-03T17:57:39Z
asked: derived
trigger: repeats
trigger_key: dc78512bc7db25b9
done_in: T-7943
---
# Automate the routine run 2x in 2 sessions: sampo task evidence … → sampo gates T-ID … →…
## Raw request
> Automate the routine run 2x in 2 sessions: sampo task evidence … → sampo gates T-ID … → sampo audit prep … → Agent sampo:fm-reviewer
> 
> routine: sampo task evidence … > sampo gates T-ID … > sampo audit prep … > Agent sampo:fm-reviewer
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
- 2026-11-30T08:30:57Z created
- 2026-12-03T17:57:39Z done in T-7943: done on trunk: sampo audit ready ID (auditrun.py:814) runs gates + audit prep and prints the reviewer hand-off line; sampo task auto (auto_evidence, T-7934) does evidence
## Follow-ups captured
