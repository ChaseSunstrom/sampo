Verdict: changes needed (before this round's fixes). Tests not run by the reviewer.

lens: intent
- MEDIUM ui_qa.py: T-3755 ships only check_layout; DOM/SVG extraction, design-lens pass, ui-design/fm-builder checklist not built. Captured T-8116.
- MEDIUM selfcheck.py:103-110: T-3637 ship-beside-train or every-N not built. Captured T-8117.
- MEDIUM cli.py E2E_EXERCISES: 1 of 4 e2e scripts mapped; uninstall.sh path wrong (plugin/uninstall.sh). FIXED in this round.
- MEDIUM doctor.py _repeated_keys: misses restated entries differing past 40 chars. Captured T-8118.
- LOW test_ship_waits_for_ship.py PID_ONLY T-7999 line: outside these ACs. Not changed; recover.py _alive is on trunk.

lens: adversary: ok (_union_map partial write restored by merge --abort at lanes.py)
lens: edge: MEDIUM lanes.py _map_merged discards _union_map's doubled list: a single-lane merge commits a line kept twice without a read. Kept per T-4390 test; captured T-8118.
lens: operator: ok (no install, hook or settings change)
lens: maintainer: LOW roundtrip.py has no test_ functions (pytest exit 5). Captured T-8118 sibling.

Not checked: train split (train.py ~1212-1310) by the reviewer; the Destructive sinks line by line.
