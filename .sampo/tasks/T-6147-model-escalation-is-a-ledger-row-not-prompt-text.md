---
id: T-6147
type: FIX
tier: S
status: planned
priority: normal
scope: [plugin/lib/sampo/modelup.py, plugin/lib/sampo/ledger.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/models.py, plugin/tests/test_modelup.py, plugin/tests/test_ledger_kinds.py]
depends_on: []
source: discovered
created: 2026-11-23T03:39:22Z
updated: 2026-12-02T16:22:19Z
asked: derived
planned_by: run-plan
plan_verify: [python3 -m pytest plugin/tests/test_modelup.py -q, python3 -m pytest plugin/tests/test_ledger_kinds.py -q, python3 -m pytest plugin/tests/test_models.py -q]
batched_in: T-8301
---
# Model escalation is a ledger row, not prompt text: the T-6101 'escalated: sonnet' and purpose stamps are scanned from the prompt, so task text that contains them keeps sonnet or opus (a cost leak); record the escalation (task, step, reason, model) in the ledger and have the Agent hook read that
## Raw request
> Model escalation is a ledger row, not prompt text: the T-6101 'escalated: sonnet' and purpose stamps are scanned from the prompt, so task text that contains them keeps sonnet or opus (a cost leak); record the escalation (task, step, reason, model) in the ledger and have the Agent hook read that
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] a prompt containing 'escalated: sonnet' with no ledger row is rewritten to haiku; a ledger escalation row keeps sonnet — verify with `python3 plugin/tests/run.py test_hooks -k EscalationLedger`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write a failing test in test_hooks named EscalationLedger: a prompt containing 'escalated: sonnet' with no ledger row must be rewritten to haiku.  <- CURRENT
2. [ ] Write a second failing test in test_hooks: a ledger escalation row keeps sonnet.
3. [ ] Add a ledger row type recording task, step, reason and model for each escalation.
4. [ ] Write the escalation row when the escalation is decided, before the Agent hook runs.
5. [ ] Change the Agent hook to read the escalation from the ledger instead of scanning the prompt text.
6. [ ] Remove the prompt scan for the 'escalated:' and purpose stamps.
7. [ ] Run python3 plugin/tests/run.py test_hooks -k EscalationLedger and confirm both tests pass.
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-23T03:39:22Z created
- 2026-11-27T14:03:19Z planning pass: wrote steps from one model call
- 2026-11-27T14:03:23Z planning pass: scope plugin/lib/sampo/modelup.py, plugin/lib/sampo/ledger.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/models.py, plugin/tests/test_modelup.py, plugin/tests/test_ledger_kinds.py
- 2026-11-29T23:25:32Z batched into T-8301
## Follow-ups captured
- [ ] FIX: FIX: check the pid-1 behaviour changes in T-6827: bus.py record_pid drops pid-1 chain entries, doctor.py reports a pid-1 run.pid as gone, hooks.py counts 1.json/0.json markers as killed hooks (review T-6827 note) (f-f96d2539 discovered)
- [ ] FIX: test_ship_waits_for_ship.Liveness.test_no_pid_only_check_is_left_outside_the_listed_ones fails on trunk: hooks.py _pid_alive (os.kill(pid, 0)) is outside the PID_ONLY list (found while closing T-6630; not in its diff) (f-b81ce70f discovered)
- [ ] FIX: FIX: three test_hooks tests red in the full run, not from T-6757's change: StopOnlyWaits test_builders_running_with_nothing_queued_end_the_turn and test_a_monitor_armed_with_nothing_queued_ends_the_turn (both marked red on trunk in their s… (f-d19f4e32 discovered) — whole text: audits/T-6147.finding-d19f4e32.md
- [ ] FIX: FIX: test_core.LazyPatterns fails on base ff86b92: hooks.py, core.py and fmguard.py compile module-level patterns the lazy-import test flags (8 sites) (f-86f6d9e3 discovered)
- [ ] FIX: Foresight flags the 2026-12-11 GPT-5.6 retirement rows in plugin/lib/sampo/models.py (lines 172-174) as passing soon; they are vendor data like the Sonnet row, so the scan needs to tell policy data from fixtures (f-4f6b37a2 discovered)
- [ ] FIX: SessionStart profile digest dropped whole when the repo-config and routines short forms take about 256 bytes (hooks.py ~1304-1308: prof_short cut under 3 bytes, full digest cannot place); the Cards line has no short form so it counts in fu… (f-3957838a discovered) — whole text: audits/T-6147.finding-3957838a.md
- [ ] FIX: SessionStart appends the healed-checkout note and the reboot note after the core is sized (hooks.py ~1238-1244 in the base), never clamped, so the injection can exceed the 1500-byte CTX_BUDGET with no addons left; count both notes in the b… (f-1b371e76 discovered) — whole text: audits/T-6147.finding-1b371e76.md
- [ ] FIX: Approvals.test_a_broad_typed_request_still_takes_the_pasted_build_hint fails alone: the 'Broad request' note comes from the is_broad branch (hooks.py ~3727), which ignores pasted build words; the think-note fallback (T-9039) never gets to … (f-4794964f discovered) — whole text: audits/T-6147.finding-4794964f.md
- [ ] FIX: Headless and lane prompts still get the open-ended, broad, repo-wide cleanup and which-skill nudges (hooks.py ~3741-3762, ~3850); gate them with _not_intake like the work-request nudge (T-6828 review) (f-5c5faddc discovered)
