---
id: T-10441
type: FIX
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T16:57:34Z
updated: 2026-12-03T16:58:12Z
asked: derived
---
# Exception retries keyed on tip plus normalized reason, with legacy stamps backfilled to one try
## Raw request
> Exception retries keyed on tip plus normalized reason, with legacy stamps backfilled to one try
## Interpretation
Reading 1 (chosen): the exception retry budget (pilot_exc_tries) is counted per tip and per pilot code digest (pilotsig.exception_tries, lanepilot._note_exception/_stamped/_spend_retry), so every pilot code edit re-admits every exception lane at full tries and a legacy stamp with no count reads as 0 tries and is asked with no cap; key the budget on tip plus a normalized reason so only a changed reason spends a fresh retry, keep the code digest as a backstop once EXCEPTION_TRIES identical tries are spent, and read a legacy stamp as one try. Reading 2 (ruled out): narrow what _code_digest hashes (T-10415) or raise EXCEPTION_TRIES, because that still resets the count on any digest change that does matter and leaves legacy stamps uncapped.
## Assumptions (confidence)
## Acceptance criteria
- [ ] Changing pilot code does not re-admit an exception lane whose reason is unchanged; a changed reason does; a legacy stamp counts as one try — verify with `python3 plugin/tests/run.py test_pilotsig -k ExceptionRetryKey`
## Non-goals
## Approach (options → choice → why)
Option 1: store a normalized reason signature beside pilot_exc_tip/pilot_exc_tries (new pilot_exc_reason key in EXC_KEYS), make pilotsig.exception_tries take the current reason and ignore the code digest while the reason matches, keep the digest check as a backstop only after EXCEPTION_TRIES tries, and return 1 for a legacy stamp (pilot_exc_tip set, no count); likely outcome: a pilot edit no longer re-admits a lane whose reason is unchanged, a changed reason resets the count, legacy lanes are bounded. Option 2: use-what-exists: reuse the _gate_key/_note_gate keyed wait from T-9372 for exceptions; likely outcome: covers close-gate refusals only, not pilot-run exceptions with free-text reasons. Option 3: do-less: only backfill legacy stamps to one try; fails if a pilot code edit still re-spends every lane's tries, which is the main cost. Option 4: narrow _code_digest only (T-10415); fails if any decision-logic edit still resets all lanes whose reason is unchanged. Choice 1 (75%): it fixes both defects at the one counting function that train.py, serve.py and lanepilot all call, so every reader sees the same budget.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Tests first: ExceptionRetryKey in test_pilotsig (same tip and normalized reason under new pilot code is not re-admitted; a changed reason is; a legacy stamp reads as one try), red on trunk  <- CURRENT
2. [ ] Key exception_tries, _note_exception, _stamped and _spend_retry on tip plus normalized reason, add the reason key to EXC_KEYS, keep the code digest as a backstop after EXCEPTION_TRIES identical tries, backfill legacy stamps to one try; update train.py and serve.py callers
3. [ ] Run test_pilotsig, test_train and the lanepilot tests; record before/after retry counts
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_pilotsig -k ExceptionRetryKey` → ✗ exit 1 · run.py: no test matches test_pilotsig with -k ExceptionRetryKey [ran] [world c30dcdb9a4] (2026-12-03T16:58:12Z)
## Log
- 2026-12-03T16:57:34Z created
## Follow-ups captured
