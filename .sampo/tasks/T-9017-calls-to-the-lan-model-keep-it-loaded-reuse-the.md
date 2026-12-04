---
id: T-9017
type: FEATURE
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-30T19:16:27Z
updated: 2026-11-30T19:21:45Z
asked: verbatim
---
# Calls to the LAN model keep it loaded, reuse the prompt prefix, constrain JSON output…
## Raw request
> FEATURE: Calls to the LAN model keep it loaded, reuse the prompt prefix, constrain JSON output and pause cleanly when the box is down
> CONTEXT: The user, 2026-11-30: "super research/brainstorm how we can super improve the intelligence/quality of sampo, without increasing cost or reducing efficiency/performance, etc. to be way smarter than frontier models like opus and fable, with local models like [a 27B model on the LAN box], for example". Brainstorm T-8878 (research note brainstorm-20261130-intelligence): 444 ideas in 26 clusters, every cluster grounded in the code. A 27B model beats a frontier model only on narrow, checkable work, through verifiers, selection among samples, test-time compute spent where candidates disagree, and learning from the ledger; these tasks build those levers. Every task holds cost flat or lower and adds nothing to a train's or lane's critical path. Local models stay on shadow lanes and idle work under T-8197's duty cap until shadow parity and speed match.
> CONTEXT: Grounding: models.py (about line 1556) calls local servers with no keep-alive and no JSON format; smith.py slot() (1718) repairs malformed output after the fact; budget.degrade only paces; an unreachable LAN box makes each call wait out its timeout. Missing: (1) a keep-alive on every call so the 27B is not reloaded between shadow runs; (2) prompts built stable part first so the server's prefix cache hits (the shape T-6127 asks for); (3) JSON-schema-constrained output where the server supports it, falling back to today's repair path; (4) one reachability probe a minute, and while the box is down shadow work waits instead of timing out call by call. Local models stay off the critical path (T-8197's duty cap; the local flag stays off until it lands). Related: T-6735, T-6120, T-6127.
> MUST: no host names, addresses or secrets in code, tests or commits; tests use a fake server on loopback.
> DONE-WHEN: every local call sends a keep-alive and a stable prompt prefix :: python3 plugin/tests/run.py test_models -k keep_alive
> DONE-WHEN: a schema-bearing call sends the JSON schema and still repairs a server that ignores it :: python3 plugin/tests/run.py test_models -k json_schema
> DONE-WHEN: with the box unreachable, shadow work waits on one probe instead of timing out per call :: python3 plugin/tests/run.py test_models -k lan_down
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
- 2026-11-30T19:16:27Z created
- 2026-11-30T19:21:45Z dropped: duplicate of the same slate filed at 18:41 as T-8991..T-8999 (which the decision log cites); this intake pass repeated it
## Follow-ups captured
