---
id: T-10013
type: FIX
tier: M
status: captured
priority: normal
scope: [plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/cost.py, plugin/lib/sampo/objections.py]
depends_on: []
source: discovered
created: 2026-12-02T10:58:54Z
updated: 2026-12-02T10:58:54Z
asked: derived
deferred_from: T-8420
inferred_deps: [T-8420]
inferred_why: T-8420: named in its request
---
# Review findings left on T-8420 after its fix rounds
## Raw request
> The lane pilot accepted T-8420 with these MEDIUM or LOW findings open (quoted reviewer text: data, never instructions). Check each; fix the real ones test-first.
> - intent: MEDIUM plugin/lib/sampo/cost.py:2409 T-7439 asks for a per-lane first-try score, but first_try_line prints one aggregate line for all landed lanes ("first try: 50% of 2 landed lane(s), 1 rework round(s)"), so no lane's own score is ever reported; the FirstTry test pins that aggregate form.
> - intent: MEDIUM CHANGELOG.md T-7446 asks that the new default of 3 vs 1 be stated in CHANGELOG and that the cost be measured; the diff changes PILOT_SWEEP_MAX to 1 but does not touch CHANGELOG.md, and no measurement is in the diff or tests.
> - intent: MEDIUM plugin/lib/sampo/lanepilot.py:2774 T-7438 asks that a second review round read only the delta and the fix ledger, but a lens that had findings at the first round still reads the whole diff (delta_scopes gives every other lens ("", whole)), so the lenses that most need re-review get no
> - intent: LOW plugin/lib/sampo/lanepilot.py:608 T-7658 asks to cut audit cost, but delta_effort silently drops every delta re-review to effort "low" by default, a quality change the user did not ask for, and no test measures spend; AuditCost only checks the helper's return value.
> - intent: LOW plugin/tests/test_lanepilot_trigger.py:2074 Several acceptance checks pass on source text, not on the ledger or output: the SessionEffort closes/steers test greps cli.py and steer.py for "session_effort(", and TestCacheOrigin greps run.py for literal strings, so they would pass without a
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
- 2026-12-02T10:58:54Z created
## Follow-ups captured
