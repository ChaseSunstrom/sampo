---
id: T-5646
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
# At a usage limit past --wait, `sampo run --failover code` hands the task packet to Sampo…
## Raw request
> FEATURE: At a usage limit past --wait, `sampo run --failover code` hands the task packet to Sampo Code on the user's own local model and keeps working
> CONTEXT: the user 2026-11-22: "read all of your past tool calls and turns and all of the other sessions too, and see how we can automate as much as possible with cards, hooks, etc. So you dont get fed unnecessary context and waste turns, same with builders" and "I want to hit the pedal to the metal". Mined in ~/.cache/claude-ops/automation-lead.md and automation-sessions.md (savings in input-equivalent tokens a day; the lead spends ~31M a day, kith ~166M).
> CONTEXT: serve.py:358-372 `_failover` hands the packet only to session.AGENTS (session.py:28: claude, codex, gemini, opencode, agy, cursor) and serve.py:1171 stops when --wait is spent; `sampo run --fit` and budget.pace and degrade (budget.py:365-378) already know the weekly pace; lanes.route (lanes.py:2585) picks only Claude tiers; models.py:1579 and :1802 treat own and not sensitive as usable; a `big` card kind would break callcards.py:5-6 (never a paid API, no sockets) and Session.escalate (smith.py:4156 card_advice) already is the local-to-bigger path.
> CONTEXT: tier L; routing chores by task kind and by pace waits for the card bench to show a proven lift (research/callcards/slice.md Part 1c: not proven)
> DONE-WHEN: with a usage limit past --wait and `--failover code`, an S or M task's packet starts `sampo code` on the first own or local profile, the ledger gets run_failover with agent code, and the run stops naming the session :: python3 plugin/tests/run.py test_serve -k failover_code
> DONE-WHEN: a sensitive project, an L task or no own profile keeps today's stop and message :: python3 plugin/tests/run.py test_serve -k failover_code_refused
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
