# T-2983 ledger surprise kill test

Script research/models/ledger_surprise.py; output research/models/T-2983-ledger-surprise.txt. Label: a closed task whose files a later FIX task re-touched within 14 days (file overlap, not a person's re-fix), or that a revert reopened. Features known at close: file touches count only up to the task's first done event. Time split 70/30. The ledger is live, so counts move between runs.

```
LEDGER SURPRISE (kill test): 1879 closed tasks (task_done); re-fix/revert label. time split at 2026-11-22
  positives: all 1203 (64%); train 1315; test 564 with 343 positive (base rate 0.61)
  revert-labelled tasks: 26; re-fix-labelled: 1177
  precision at 10% recall on test: 0.74 (top 47 flagged, 343 positives); base 0.61; literal bar 0.50 -> PASS; lift over base 1.22x
  caveat: the 0.5 bar sits below the base rate, so any ranker with the base rate passes it; lift over base is the real test
  weights (z-scored): log_files=1.03, log_planned=-0.60, audits=0.44, log_minutes=0.36, log_changed=-0.31, n_unproven=-0.30
```

Verdict (criterion 2): NOT-YET as written. The literal bar reads PASS (precision 0.74 at 10% recall, bar 0.5), but criterion 2 asks for events a person later reverted or re-fixed. The label here is any FIX task closed within 14 days touching a shared file, so it measures file overlap. Of 1203 positives only 26 are reverts. The lift over the base rate (0.61) is 1.22x, which a random ranking nearly clears, so the pass says little. Not a survivor until a person-only label is tested against a bar above the base rate. An earlier run (0.69) read touches from after close; that leak is fixed, and the change is not isolated because the ledger grew in between.
