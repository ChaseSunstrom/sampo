---
id: T-7936
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-29T08:30:54Z
updated: 2026-12-03T17:10:20Z
asked: derived
trigger: repeats
trigger_key: f3ebd9c01b32d03b
---
# Automate the routine run 2x in 2 sessions: python3 - <<'…' → python3 - <<'…' → python3 -…
## Raw request
> Automate the routine run 2x in 2 sessions: python3 - <<'…' → python3 - <<'…' → python3 - <<'…' → grep -n '…' … → python3 - <<'…'
> 
> routine: python3 - <<'…' > python3 - <<'…' > python3 - <<'…' > grep -n '…' … > python3 - <<'…'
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
- 2026-11-29T08:30:54Z created
- 2026-11-29T23:28:25Z batched into T-8447
- 2026-12-03T17:10:20Z unbatched: T-8447 was dropped
## Follow-ups captured
