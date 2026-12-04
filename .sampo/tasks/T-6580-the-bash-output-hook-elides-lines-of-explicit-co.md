---
id: T-6580
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-26T01:17:08Z
updated: 2026-11-29T18:10:56Z
asked: verbatim
done_in: T-6689
---
# The Bash output hook elides lines of explicit code reads (sed -n or cat of a source…
## Raw request
> FIX: The Bash output hook elides lines of explicit code reads (sed -n or cat of a source range) as "N lines omitted", forcing a re-read; never elide an explicit read of a source range under ~400 lines
> CONTEXT: user 2026-11-25: "how can we make it so you and builders dont need to take that long to get stuff done, dont need to constantly use help commands on sampo, dont need to write a bunch of replace and cat commands and such manually, and dont need to take as many turns". Seen on T-6576: 2 turns lost to a false TMPDIR guard refusal, 3 re-reads after the output hook elided code, 6 orientation reads before the first edit, and an intake heredoc refused as module-driving code.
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
- 2026-11-26T01:17:08Z created
- 2026-11-26T01:50:27Z batched into T-6689
- 2026-11-29T18:10:56Z done in T-6689 (batch)
## Follow-ups captured
