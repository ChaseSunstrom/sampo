# T-6681 review (one sampo:fm-reviewer pass, verified by the lane)

Verdict from the reviewer: changes needed.

## lens: intent
- MEDIUM train.py _fresh_shape: a class the base kept no test ids for is forgiven whole, so a new failing test there is not refused (T-5811 "still refused, naming the new test"). Disposition: decided, not changed (see sampo decide). Reason: the fallback names classes with no ids, so refusing would block every batch on such a repo while the base is red.
- T-5413 "not in the diff" (test_exam.py LeanKindGate): the criterion's verify (test_exam -k LeanKindGate) passes on the current tree (recorded evidence). Hook-latency and load-based busy checks are in doctor.py. Accepted.

## lens: adversary
- clean (long.py sinks cleared). Not checked by the reviewer: release.py, py.py, models/pilotsig kill sites.

## lens: edge
- LOW long.py run(): a BudgetError from sbudget.reserve() for a later goal after an earlier goal spent is treated as a refusal (no cooldown). Disposition: captured as a follow-up task.

## lens: operator
- clean (busy() now also counts the 5-minute load: wall-clock only).

## lens: maintainer
- LOW pictures.test.tsx: a test asserted only the frameBudget helper's arithmetic. Fixed: removed; the bound check at the merge-packets frame remains.
- LOW test_guard_script_scale.py hard_budget_best_of: the selected test checks crowding() only. Disposition: captured as a nit follow-up.
