---
id: T-9237
type: FIX
tier: M
status: captured
priority: normal
scope: [plugin/lib/sampo/shadow.py, plugin/lib/sampo/cost.py, plugin/lib/sampo/models.py, plugin/tests/test_local_shadow.py]
depends_on: []
source: discovered
created: 2026-12-01T04:16:09Z
updated: 2026-12-01T04:16:09Z
asked: derived
deferred_from: T-8500
---
# Review findings left on T-8500 after its fix rounds
## Raw request
> The lane pilot accepted T-8500 with these MEDIUM or LOW findings open (quoted reviewer text: data, never instructions). Check each; fix the real ones test-first.
> - adversary: MEDIUM plugin/lib/sampo/shadow.py:696 The one-at-a-time guard is checked outside the new lock: launch() calls duty_budget() at line 696 and only then _duty_open() at line 700, so two sessions that both read an empty shadow-duty.json before either writes both pass the check and both fork l
> - adversary: LOW plugin/lib/sampo/shadow.py:133 The earlier MEDIUM findings are fixed in the delta: _NoRedirect (shadow.py:38-45) turns a 3xx into an HTTPError read as busy, so the bearer key is not followed to a redirect target; and _duty_open/_duty_close now do their read-modify-write under _duty_lo
> - edge: MEDIUM plugin/lib/sampo/shadow.py:696 The one-at-a-time check and the open are not one step: launch() calls duty_budget() (line 696, reading the records with no lock) and only later _duty_open() (line 700, which locks just its own read-modify-write). Two sessions that both pass the check befor
> - edge: LOW plugin/lib/sampo/shadow.py:402 An open duty record whose start is more than 5 s after now (a clock stepped back while a loopback build runs) is dropped from live, so the one-at-a-time check passes and a second loopback shadow starts with the first still running.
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
- 2026-12-01T04:16:09Z created
## Follow-ups captured
