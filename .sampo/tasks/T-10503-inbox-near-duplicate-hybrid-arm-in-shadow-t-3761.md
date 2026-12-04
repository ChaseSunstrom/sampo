---
id: T-10503
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: [T-10499]
source: discovered
created: 2026-12-03T19:02:49Z
updated: 2026-12-03T19:03:22Z
asked: derived
---
# Inbox near-duplicate hybrid arm in shadow (T-3761 part 3)
## Raw request
> Inbox near-duplicate hybrid arm in shadow (T-3761 part 3)
## Interpretation
Reading 1 (chosen): part 3 of T-3761 is the first consumer the request names, the inbox near-duplicate check, with the hybrid arm run in shadow beside the lexical result and recorded, no decision changed. Reading 2 (ruled out): let the hybrid arm refuse duplicates now, because the replay gate (part 2) has produced no win yet and a wrong refusal drops a real capture.
## Assumptions (confidence)
## Acceptance criteria
- [ ] the inbox near-duplicate check (cli.py, T-1662) runs the hybrid retrieval arm in shadow beside the lexical one, records both, and changes no decision while shadowed — verify with `python3 plugin/tests/run.py test_retrieval -k InboxDedupe`
## Non-goals
## Approach (options → choice → why)
Option 1: call retrieval.lookup from the near-duplicate path in cli.py as a shadow arm and write both results to the existing shadow ledger; likely outcome: real duplicate-merge data accrues at no risk. Option 2: use-what-exists: reuse recall.near_tasks only and add an embedder there; likely outcome: touches the lexical path that gates refusals, so a bug changes decisions. Option 3: do-less: skip shadow and wait for the eval; fails if: the eval needs this shadow's logged pairs to measure duplicates later merged. Option 4: run the arm synchronously on every capture with no timeout; fails if: a slow embedder stalls capture on a hook-adjacent path. Choice 1 (80%): shadow arm with a short timeout and BM25 fallback.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Test-first: class InboxDedupe in plugin/tests/test_retrieval.py with a fake embedder, red  <- CURRENT
2. [ ] Call retrieval.lookup from the near-duplicate check as a shadow arm, record both results in the shadow ledger, decision unchanged
3. [ ] Run test_retrieval and the near-duplicate tests in test_cli; add a docs map line and CHANGELOG line
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T19:02:49Z created
- 2026-12-03T19:02:57Z set depends_on=['T-10499']
## Follow-ups captured
