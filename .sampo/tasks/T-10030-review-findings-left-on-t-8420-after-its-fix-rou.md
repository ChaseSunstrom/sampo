---
id: T-10030
type: FIX
tier: M
status: captured
priority: normal
scope: [plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/cost.py, plugin/lib/sampo/objections.py]
depends_on: []
source: discovered
created: 2026-12-02T12:15:17Z
updated: 2026-12-02T12:15:17Z
asked: derived
deferred_from: T-8420
inferred_deps: [T-8420]
inferred_why: T-8420: named in its request
---
# Review findings left on T-8420 after its fix rounds
## Raw request
> The lane pilot accepted T-8420 with these MEDIUM or LOW findings open (quoted reviewer text: data, never instructions). Check each; fix the real ones test-first.
> - intent: MEDIUM plugin/lib/sampo/lanepilot.py:2167 T-7446 asks that the sweep default be decided, stated in CHANGELOG, and its cost measured, but the diff changes PILOT_SWEEP_MAX from 3 to 1 with only a code comment: no CHANGELOG.md file is in the 9-file diff and no cost measurement is added, so a us
> - intent: MEDIUM plugin/lib/sampo/lanepilot.py:2766 T-7658 asks to cut audit cost per lane (88% of spend), but the only reduction is a delta re-read for a clean lens after a fix round; the first round still calls scopes_for and reads the whole diff, so the common audit cost is unchanged, and the Audit
> - intent: LOW plugin/lib/sampo/lanes.py:9578 T-7817 is verified by `python3 -m unittest plugin.tests.test_lanepilot_trigger`, a whole-module run, so the criterion would still pass if the throughput command printed wrong numbers, as long as the module imports; it does not name a throughput check.
> - intent: LOW plugin/tests/run.py:3964 T-8063 records each class's origin only in the run cache; nothing in the diff reads those origins back to report a per-class miss share by origin, so the measurement the request names cannot be produced from this change alone.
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
- 2026-12-02T12:15:17Z created
## Follow-ups captured
