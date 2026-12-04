**Verdict:** changes needed, on the intent lens. The adversary lens is clean: the only hunk is a test-only stub fix.

## lens: intent
- MEDIUM — docs/map/ops-1.md:22 — The T-6279 co-change is not addressed. The doc is unchanged, and `grep -q argv` already matches on the untouched doc, so the criterion says nothing about this diff. — Edit the doc or record why none is needed, and check the diff instead of the doc's text. — high — siblings: T-3368, T-4043 and T-6207 criteria also only run tests.
- MEDIUM — plugin/lib/sampo/night.py, plugin/lib/sampo/cli.py, plugin/lib/fmguard.py, plugin/tests/test_guard.py, plugin/lib/sampo/lanepilot.py, plugin/tests/test_lanepilot.py — T-3368, T-4043 and T-6207 have no hunk and no recorded decision. The diff is one file. — Address each pair (edit, or record no-edit) or split the task. — high — siblings: none found (the diff is one file).
- LOW — plugin/tests/test_lanepilot_fix.py:1844 — The EPIPE fix serves none of the four named items. — Say in the task why it is in this batch, or split it out. — medium — siblings: none.

## lens: adversary
Destructive sinks, all cleared (the changed test calls no kill or remove):
- lanepilot.py:2104 `os.remove`: tid must fullmatch `T-\d+` (2091) or it raises before any path is built. Symlinks are refused (2100), and OSError is suppressed.
- lanepilot.py:2666, 2671, 2688 and pilotsig.py:307, 310 `_kill_group`: these reach killsafe.py:80-86. It signals only a `type int` pid above 1 that this process started. None, 0, 1, -1, "" and a Mock pid are refused with nothing sent.
- LOW (lead, no reproducer, T-0651) — test_lanepilot_fix.py:1863 and test_playbook_machinery.py:313 — same exit-before-read fake as the fixed line. — Drain stdin in each. — siblings: test_find.py:955 (not read).

## Acceptance criteria
- T-3368, T-4043, T-6207: not verifiable (no shell). The diff touches none of their files, so the co-change is not addressed.
- T-6279: the test run is not verifiable. The grep passes on pre-existing text.

## Implicit decisions
- Drain stdin with `cat >/dev/null` only at line 1844, not in the other fakes.
- ops-1.md needs no edit, with no note recorded.

## Not checked
- Tests were not run, so the EPIPE claim is unverified.
- The builder's lens pass was missing.
- Popen stubs at test_lanepilot_fix.py:2083/2095/2113 (`return_value=1`) were not reviewed in depth.

Noticed: the batch mixes four unrelated co-change items; split it per item, and make each criterion check the co-change itself.
