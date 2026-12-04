---
id: T-10018
type: FIX
tier: M
status: captured
priority: normal
scope: [plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/pilotsig.py, plugin/tests/test_lanepilot_trigger.py, plugin/tests/test_lanepilot_fix.py]
depends_on: []
source: discovered
created: 2026-12-02T11:40:29Z
updated: 2026-12-02T11:40:29Z
asked: derived
deferred_from: T-8321
---
# Review findings left on T-8321 after its fix rounds
## Raw request
> The lane pilot accepted T-8321 with these MEDIUM or LOW findings open (quoted reviewer text: data, never instructions). Check each; fix the real ones test-first.
> - intent: MEDIUM plugin/lib/sampo/lanepilot.py:2892 The diff adds a judge-path rule that withholds a judge-upheld ok audit whenever a pilot_lens verdict of the round is unlogged, which T-6860 did not ask for: T-6860 asked that the two named tests stop failing with accept succeeding, and the logged ste
> - intent: MEDIUM plugin/tests/test_lanepilot_trigger.py AC1 runs the whole test_lanepilot_trigger module, but the two T-6860 tests the user named (test_a_busy_ledger_on_the_escalation_or_the_lens_log_still_runs_the_sonnet_run and test_a_busy_lock_costs_no_wait_between_two_paid_runs) live in plugin/tes
> - intent: LOW CHANGELOG.md:13 Two new 'Everything else' entries describe the same change (T-6863 one lock take, and the judge ok audit wait), so release-note readers see the same fix twice with different wording.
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
- 2026-12-02T11:40:29Z created
## Follow-ups captured
