---
id: T-3909
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-08T12:35:52Z
updated: 2026-11-26T01:50:31Z
batched_in: T-6697
---
# A sampo ask in a session nobody is watching blocks it for hours: the JARVIS session sat…
## Raw request
> A sampo ask in a session nobody is watching blocks it for hours: the JARVIS session sat at a credentials-grant prompt from ~10:30 to 12:35 UTC on 2026-11-08 (its risk budget had stepped autonomy down to standard), doing nothing; under full autonomy or a 'never ask' profile, record the ask for the owner's next look (sampo ask --defer), refuse the one command without a prompt, and let the session move to other work; and the profile never reached the box (machine-local), so its 'never ask' line was missing there: the sync carries the seed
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
- 2026-11-08T12:35:52Z created
- 2026-11-08T12:36:22Z the box's profile seed was copied by hand 2026-11-08 12:50 UTC (scp + sampo profile rebuild there); a copy step inside the ops sync script made the Ward refuse the whole script (a write into Sampo's state, even remote), so carrying the seed belongs in Sampo's own peer sync (T-3882)
- 2026-11-26T01:50:31Z batched into T-6697
## Follow-ups captured
