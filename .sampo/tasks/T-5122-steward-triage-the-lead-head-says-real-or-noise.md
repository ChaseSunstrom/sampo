---
id: T-5122
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/steward_triage.py, plugin/lib/fmsteward_triage.py, plugin/lib/sampo/find.py, plugin/tests/test_steward_triage.py]
depends_on: [T-5120, T-5121, T-5012]
source: user
created: 2026-11-19T06:10:47Z
updated: 2026-11-26T01:51:09Z
parent: T-4315
big_key: triage
big_sig: cc23632f
harness_plan: big
batched_in: T-6771
---
# Steward triage: the lead head says real or noise for each ranked find lead
## Raw request
> Child triage of T-4315 (The steward): Steward triage: the lead head says real or noise for each ranked find lead
## Interpretation
T-4315's Design, the interfaces this child touches:
- reuses, not rebuilt: plugin/lib/sampo/cost.py yields (the _HIT, _FP and _CLEAN reading of audit ledger events) labels audit-LENS, and plugin/lib/sampo/find.py precision (done and not reverted is real, dropped is noise) labels lead-triage, so a label never disagrees with the report beside it
## Assumptions (confidence)
## Acceptance criteria
- [ ] trained on planted finder outcomes the triage head separates real leads from noise better than the finder-precision rule on held-out rows, and sampo find --rank records its answer in the lead-triage shadow row without dropping or hiding any lead while in shadow; live (steward-lead-triage), a noise call over the bar holds the lead back and lists it last as a muted finder's, never drops it — verify with `python3 plugin/tests/run.py test_steward_triage`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] plugin/lib/sampo/steward_triage.py: the lead-triage head over the lead text (kind, file, symbol, says), trained from steward_labels; judge(p, lead) -> real or noise with p; run(p, args) judges one lead text  <- CURRENT
2. [ ] plugin/lib/sampo/find.py: the rank pass beside models.shadow lead-triage asks steward_triage.judge; holds a lead only when models.live(p, steward-lead-triage)
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:10:47Z created
- 2026-11-19T06:18:17Z set depends_on=['T-5120', 'T-5121', 'T-5012']
- 2026-11-26T01:51:09Z batched into T-6771
## Follow-ups captured
- [ ] FIX: find.py precision and settled read a failed git revert scan as nothing reverted (find.py:644-649, 670-671): the same fail-open that steward labels just fixed via outcomes.outcomes(strict=True) (f-b749c341 discovered)
