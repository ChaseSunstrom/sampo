---
id: T-10440
type: FEATURE
tier: S
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T16:57:34Z
updated: 2026-12-03T16:57:36Z
asked: derived
---
# Mined facts file pre-registered trials: cardmine's offered candidates call trials.add, top three per run
## Raw request
> Mined facts file pre-registered trials: cardmine's offered candidates call trials.add, top three per run
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] A cardmine.mine pass over a fixture offers candidates and files at most three trials, each with a metric and due date and tagged mined (unverified); a rerun files no duplicates — verify with `python3 plugin/tests/run.py test_trials -k MinedFactTrials`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Red test MinedFactTrials in plugin/tests/test_trials.py: a fixture mining pass with more than three candidates files exactly three trials (what, moves, by, kind mined); a second pass files none  <- CURRENT
2. [ ] trials.add_mined(p, cand) in trials.py: records kind mined, key from the candidate, skips a key already in trials.json; metric is a ledger event kind per candidate source, due in a fixed number of days
3. [ ] cardmine.mine calls it for the top three added requests when write is on (never when write=False), then run test_trials and test_cardmine
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T16:57:34Z created
## Follow-ups captured
