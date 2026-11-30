# T-2983 ledger surprise with a person-only label (T-8221, step 2 of T-2983)

Script research/models/ledger_surprise.py with LABEL=person; label code research/models/person_label.py; output research/models/T-2983-ledger-person-label.txt. Library tests: plugin/tests/test_ledger_person_label.py (`-k person_only`). The earlier result (file-overlap label, precision 0.74 at 10% recall, lift 1.22x) is research/T-2983-ledger-surprise.md.

Criteria (T-8221): a label from human reverts only; precision at 10% recall at least 0.5 and at least the base rate + 0.2.

```
LEDGER SURPRISE (kill test): 1993 closed tasks (task_done); label=person (a person's reverts only). time split at 2026-11-22
  positives: all 17 (1%); train 1395; test 598 with 2 positive (base rate 0.00)
  revert-labelled tasks: 17
  precision at 10% recall on test: 0.00 (top 286 flagged, 2 positives); base 0.00; literal bar 0.50 -> NOT-YET; lift over base 1.05x
  person-only bar (precision >= max(0.5, base + 0.2), >= 10 test positives): NOT-YET (underpowered)
```

Verdict: NOT-YET (underpowered). The person-only label cannot be tested on this ledger.
- Label: a git revert commit counts as a person's only if no Sampo revert event (postmerge, lane reopened by revert, lane revert conflict) names its reverted sha. That leaves 17 tasks in the whole history (1993 closed tasks), against 1203 positives under the old label. Sampo's own automatic reverts are excluded; every commit is authored under the same git identity, so the sha check is the only way to separate them.
- Power: the split leaves 2 positives in the test set. Ten are needed before a precision reading means anything. The 0.00 above is one hit at rank 286, not a measured precision.
- What this does and does not show: the old label measured file overlap, not a person's re-fix, so its 0.74 cannot be read as a person-only signal. The person-only label is too rare on this ledger to test. This does not show the ledger has no signal; it shows the measurement cannot see one yet.
- What would settle it: more human reverts over time (about 10 test positives), or a label that is human-authored and not a revert, such as a person re-opening or re-fixing a task. Neither exists in the ledger today.

Decisions (recorded): the bar reads "at least 0.5 over base rate + 0.2" as precision >= 0.5 and >= base + 0.2 both; 10 test positives is the minimum for a verdict. Both chosen before the run.
