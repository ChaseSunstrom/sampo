---
id: T-5640
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-22T06:07:17Z
updated: 2026-12-01T04:24:08Z
done_in: T-6817
---
# A card can be one file NAME.card.py that `sampo card build` expands into the four-file…
## Raw request
> FEATURE: A card can be one file NAME.card.py that `sampo card build` expands into the four-file folder
> CONTEXT: the user 2026-11-22: "read all of your past tool calls and turns and all of the other sessions too, and see how we can automate as much as possible with cards, hooks, etc. So you dont get fed unnecessary context and waste turns, same with builders" and "I want to hit the pedal to the metal". Mined in ~/.cache/claude-ops/automation-lead.md and automation-sessions.md (savings in input-equivalent tokens a day; the lead spends ~31M a day, kith ~166M).
> CONTEXT: callcards.py:169 _load needs card.json + check.py (+ gen.py) and cardauthor.py:36 SYSTEM asks a writer for four files in one reply; nothing builds a card from one script (canary _load, cmd_card found); chain is already a list of card names so only the one-file part is new. Lead effect: indirect: shorter writer replies and fewer rejected drafts (6 on disk).
> DONE-WHEN: `sampo card build NAME.card.py` yields a folder that `sampo card test NAME` passes, and a rebuild leaves card.json byte-identical :: python3 plugin/tests/run.py test_callcards -k onefile
> DONE-WHEN: the writer prompt asks for the one file and an authored one-file card is admitted by _gate :: python3 plugin/tests/run.py test_cardauthor -k onefile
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
- 2026-11-22T06:07:17Z created
- 2026-11-26T01:51:34Z batched into T-6817
- 2026-12-01T04:24:08Z done in T-6817 (batch)
## Follow-ups captured
