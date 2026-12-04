**Verdict:** changes needed. T-8170 is not implemented, and the T-8175 fix is not shown to cover the reported crash.

## lens: intent: changes needed
- HIGH — plugin/lib/sampo/lanes.py (no T-8170 hunk) — The close-field change is absent. The "no code change" log entry is untrusted and cannot waive it. AC1 and AC2 run test_close_fields_tail.py (the T-4599 tail parser) and test_hand_close_covered.py (the T-4705 cover), which pass on main regardless of this diff. Fix: implement lane-derived close fields and point the ACs at that, or have the user re-scope — confidence high — siblings: none found (grepped `close_fields(`)
- MEDIUM — plugin/tests/test_lanes.py:6973 — The T-8175 test never imports the lane's train.py. fm runs the repo's own lib (helpers.py:511-530), so pre-fix code probably passes too, and the real import site of the SyntaxError is unidentified. Fix: reproduce with the lane's own lib, or name the failing import — PLAUSIBLE (read, not run) — siblings: lanes.py:2329, lanes.py:2489, lanes.py:4197

## lens: adversary: ok
marked_lane (lanes.py:11375-11397) reads one file per lane and returns a bool. The gitdir it follows comes from the lane's own .git and can only change a label. The context file lists no Destructive sinks.

## lens: edge: changes needed
- MEDIUM — plugin/lib/sampo/lanes.py:11387 — Markers count only when a git conflict state file exists. Markers left by `git stash pop` or committed in a lane are not listed. Repro: in a lane, write `<<<<<<< HEAD` / `=======` / `>>>>>>> x` into plugin/lib/sampo/train.py, run `git commit -am m`, then `fm lane list`: no CONFLICTED. Fix: also flag markers when `git ls-files -u` lists train.py — PLAUSIBLE — siblings: lanes.py:8571, sync.py:71, recover.py:321
- LOW — plugin/lib/sampo/lanes.py:11405 — `except SyntaxError: return {}` drops every check note with no log. Fix: write one stderr line — siblings: none found (grepped `from sampo import train` in lanes.py)

## Acceptance criteria
- T-8170 AC1 (close fields derived in the lane): not met. No code in the diff; the named test checks a parser.
- T-8170 AC2 (hand close handles leftovers only): not met. The named test checks the T-4705 cover.
- T-8175 AC3 (conflicted row, other lanes listed): met in code (lanes.py:1231-1240). The test was not run and may pass before the fix.

## Implicit decisions
- Conflict means markers in plugin/lib/sampo/train.py plus a git conflict state file (lanes.py:11372, 11387).
- Only train.py is scanned.
- `--json` rows gain a `conflicted` key (lanes.py:1232).
- A SyntaxError on import silently yields no check notes.

## Not checked
- Tests were not run (read-only).
- No NUMBERS line, so cost is untested. Per `fm lane list`: one 4 KB read and a few stats per lane.
- The builder's lens pass is missing.
- The T-8170 cite train.py:5686-5711 is land sorting, not a hand close.
- `_save_drop` in the "Functions changed" list is a hunk-header artifact; its body is unchanged.

Noticed: lanes.py:1262-1263 rows lack `conflicted`; lanes.py:2329 imports train outside its try.
