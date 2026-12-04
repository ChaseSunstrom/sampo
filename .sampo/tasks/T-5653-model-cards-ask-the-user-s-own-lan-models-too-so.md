---
id: T-5653
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-22T06:07:17Z
updated: 2026-11-26T01:51:34Z
batched_in: T-6816
---
# Model cards ask the user's own LAN models too, so locate-function and pick-function work…
## Raw request
> FEATURE: Model cards ask the user's own LAN models too, so locate-function and pick-function work while local models here are off
> CONTEXT: the user 2026-11-22: "read all of your past tool calls and turns and all of the other sessions too, and see how we can automate as much as possible with cards, hooks, etc. So you dont get fed unnecessary context and waste turns, same with builders" and "I want to hit the pedal to the metal". Mined in ~/.cache/claude-ops/automation-lead.md and automation-sessions.md (savings in input-equivalent tokens a day; the lead spends ~31M a day, kith ~166M).
> CONTEXT: callcards._ask takes only `b["local"]` (callcards.py:869) and models.profile_local is loopback only (models.py:1560-1568), so the jarvis profiles (own: true in models.json) are never asked: with `sampo models local off`, `sampo card call locate-function path=plugin/lib/sampo/artfill.py "description=fills art card slots from a brief"` returns "environment: no local model is configured here"; the accepted pattern is local or own and not sensitive (models.py:1579, :1802; moonscale._locals, moonscale.py:617); callcards.py has no sensitive handling; explicit degrade is built (callcards.py:955); tests.json model_reply (callcards.py:1773) is a hand-written cassette with no record side; no vote, no model identity in tests, no N-run floor for cards.
> CONTEXT: tier S
> NEVER: send a sensitive project's file text to a non-loopback profile
> DONE-WHEN: with one own non-loopback profile and a non-sensitive project `_ask` asks it, and with a sensitive project it answers environment as today :: python3 plugin/tests/run.py test_callcards -k own_backend
> DONE-WHEN: with local models here off and jarvis up, locate-function returns facts (live) :: sampo card call locate-function path=plugin/lib/sampo/artfill.py "description=fills art card slots from a brief" --json | grep -q '"ok": true'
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
- 2026-11-26T01:51:34Z batched into T-6816
## Follow-ups captured
