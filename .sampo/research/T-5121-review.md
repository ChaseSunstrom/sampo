Verdict: changes needed (one fm-reviewer pass, lenses intent, adversary, edge; tests not run by the reviewer).

lens intent: changes needed
- MEDIUM steward_labels.py:27,157: "not a duplicate of T-0101" matched the duplicate regex and gave a "same" row. Fixed: _NOT_DUP + _named_dup, test_a_not_a_duplicate_reason_is_no_dedupe_row.
- MEDIUM steward_labels.py:57-64: _tier returned the raw filed tier (XL/HUGE/GIANT or non-canonical). Fixed: canonical, XL/HUGE/GIANT read L, else none; test_a_filed_tier_beyond_l_is_labelled_l_never_xl.
- LOW steward_labels.py:208: cmd_labels not routed (cli.py dispatches steward to steward_dup only). Not fixed: folded into the round as a follow-up.

lens adversary: ok. No finding with a proof. Dedupe regex is the only text-to-label path. Terminal output of ledger text unescaped (no reachable reproducer; cmd_labels prints counts only).

lens edge: changes needed
- MEDIUM steward_labels.py:79: 50,000-line tail silently dropped old closes. Fixed: ledger_events (archive-aware); LEDGER_TAIL removed.
- LOW steward_labels.py:93: a close with no time gave an empty at. Fixed: rows without a time are dropped in rows(); test_a_close_with_no_time_at_all_is_no_row.
- LOW steward_labels.py:156-157: drop path lacked _last and a status check. Fixed: _last(task_drop), reason rows need status dropped; tests for repeated and reopened drops.
- LOW steward_labels.py:15: docstring said the module writes nothing (lead-triage caches reverts). Fixed.
- LOW steward_labels.py:10,130-135: docstring cited a nonexistent cost.is_hit; _hit copied cost's regexes. Fixed: cost.is_hit added and used by yields and steward labels.
