---
id: T-5643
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
# A card generator that touches a path outside its jail fails with one plain line naming…
## Raw request
> FEATURE: A card generator that touches a path outside its jail fails with one plain line naming the path and what it may read
> CONTEXT: the user 2026-11-22: "read all of your past tool calls and turns and all of the other sessions too, and see how we can automate as much as possible with cards, hooks, etc. So you dont get fed unnecessary context and waste turns, same with builders" and "I want to hit the pedal to the metal". Mined in ~/.cache/claude-ops/automation-lead.md and automation-sessions.md (savings in input-equivalent tokens a day; the lead spends ~31M a day, kith ~166M).
> CONTEXT: callcards.py:738 _why returns the raw stderr tail so a Landlock EACCES reads as a PermissionError traceback; no watch loop or `card again` exists (canary _why, run_tests found); Landlock logs no denials to userspace so the line is derived from the error text. Lead effect: none; a clear line shortens writer retries, whose prompts quote _why.
> DONE-WHEN: a fixture generator that opens /etc/passwd returns generator_failed with an error naming /etc/passwd and the folders it may read :: python3 plugin/tests/run.py test_callcards -k denial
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
