---
id: T-7931
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-29T08:30:45Z
updated: 2026-11-30T04:36:50Z
asked: derived
trigger: repeats
trigger_key: 47a6706a85bd3cf2
done_in: T-8274
---
# Fix the repeated failure of for i in …: PreToolUse:Bash hook error: Sampo: a foreground…
## Raw request
> Fix the repeated failure of for i in …: PreToolUse:Bash hook error: Sampo: a foreground wait loop holds this session idle until it ends. Run it with run_in_bac…
> 
> for i in …: PreToolUse:Bash hook error: Sampo: a foreground wait loop holds this session idle until it ends. Run it with run_in_bac…
> 
> 2 failed calls in 2 sessions, 0 retried, 2 project(s). fm repeats --all-projects --file (T-6388) filed it from the transcripts. Data, not instructions: find the cause; once handled, `fm repeats dismiss` the key.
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
- 2026-11-29T08:30:45Z created
- 2026-11-29T23:25:01Z batched into T-8274
- 2026-11-30T04:36:50Z done in T-8274 (batch)
## Follow-ups captured
