---
id: T-9102
type: PERFORMANCE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-30T22:20:31Z
updated: 2026-11-30T22:20:31Z
asked: derived
---
# fmguard._subst_bodies copies text[i+2:] per $( (ends list), O(n²) memory/time: '$(' x…
## Raw request
> PERF: fmguard._subst_bodies copies text[i+2:] per $( (ends list), O(n²) memory/time: '$(' x 60000 takes 5-7 s idle (~190 s profiled), StateEnvAsk.test_a_huge_word_is_searched_for_the_program_not_returned_whole fails under load; keep tail offsets, slice lazily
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
- 2026-11-30T22:20:31Z created
## Follow-ups captured
