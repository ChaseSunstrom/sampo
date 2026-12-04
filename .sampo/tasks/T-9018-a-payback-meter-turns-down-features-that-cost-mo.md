---
id: T-9018
type: FEATURE
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-30T19:16:27Z
updated: 2026-11-30T19:21:48Z
asked: verbatim
---
# A payback meter turns down features that cost more than they save; an exact cache…
## Raw request
> FEATURE: A payback meter turns down features that cost more than they save; an exact cache answers repeated model calls
> CONTEXT: The user, 2026-11-30: "super research/brainstorm how we can super improve the intelligence/quality of sampo, without increasing cost or reducing efficiency/performance, etc. to be way smarter than frontier models like opus and fable, with local models like [a 27B model on the LAN box], for example". Brainstorm T-8878 (research note brainstorm-20261130-intelligence): 444 ideas in 26 clusters, every cluster grounded in the code. A 27B model beats a frontier model only on narrow, checkable work, through verifiers, selection among samples, test-time compute spent where candidates disagree, and learning from the ledger; these tasks build those levers. Every task holds cost flat or lower and adds nothing to a train's or lane's critical path. Local models stay on shadow lanes and idle work under T-8197's duty cap until shadow parity and speed match.
> CONTEXT: Grounding: budget.py (about lines 26 and 368), targets.py (575) and bench.py (1052) measure spend, but nothing weighs a feature's cost against what it saved (fix rounds avoided, reviews skipped, first passes gained); callcards.py (746-754) caches cards only; T-6044's verdict cache has the key gap T-6094 names. Missing: (1) per feature (each review lens, shadow lanes, cards, pre-review, the distinguishing step), its USD and minutes against the outcomes it changed, from the ledger; a feature whose 14-day payback is negative drops to its cheapest setting and the report says so; (2) an exact cache for Sampo-made model calls that are deterministic (same model, prompt hash, input files' blob hashes), with a size cap and an expiry; (3) fold in T-6094's verdict cache key fix and close T-6094 with this task. The provider batch API is out: Sampo's model calls are Claude Code sessions, and every feature must work in both harnesses.
> DONE-WHEN: a feature with negative payback is turned down and reported :: python3 plugin/tests/run.py test_budget -k payback
> DONE-WHEN: a repeated deterministic call is answered from the cache, and a changed input file misses it :: python3 plugin/tests/run.py test_callcards -k response_cache
> DONE-WHEN: the verdict cache key includes the review context T-6094 names :: python3 plugin/tests/run.py test_lanepilot -k verdict_key_context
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
- 2026-11-30T19:21:48Z dropped: duplicate of the same slate filed at 18:41 as T-8991..T-8999 (which the decision log cites); this intake pass repeated it
## Follow-ups captured
