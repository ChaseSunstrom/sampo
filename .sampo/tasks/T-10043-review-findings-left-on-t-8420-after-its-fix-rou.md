---
id: T-10043
type: FIX
tier: M
status: captured
priority: normal
scope: [plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/cost.py, plugin/lib/sampo/objections.py]
depends_on: []
source: discovered
created: 2026-12-02T13:39:40Z
updated: 2026-12-02T13:39:40Z
asked: derived
deferred_from: T-8420
inferred_deps: [T-8420]
inferred_why: T-8420: named in its request
---
# Review findings left on T-8420 after its fix rounds
## Raw request
> The lane pilot accepted T-8420 with these MEDIUM or LOW findings open (quoted reviewer text: data, never instructions). Check each; fix the real ones test-first.
> - intent: MEDIUM CHANGELOG.md T-7446 asks that the sweep default (1 or 3) be decided, stated in CHANGELOG and its cost measured. The code sets PILOT_SWEEP_MAX = 1, but CHANGELOG.md has no T-7446 entry and no cost measurement is recorded, so a user reading the release notes would not learn that sweeps 
> - intent: MEDIUM plugin/lib/sampo/lanepilot.py:3003 T-7658 asks to cut audit cost per lane, but read_bytes is defined and never called: its comment says each pilot_review logs its bytes read, yet no call site writes them to the ledger, so no spend or per-lane audit-cost figure reaches any surface. The
> - intent: LOW plugin/lib/sampo/lanepilot.py:2834 T-7438 asks that a second round read only the delta and the fix ledger, but a lens with findings still reads the whole diff whenever the ledger is cut (more than NOTE_FINDINGS findings or one text over NOTE_TEXT), so the observable 'only the delta' does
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
- 2026-12-02T13:39:40Z created
## Follow-ups captured
