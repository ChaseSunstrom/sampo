# T-8403 review (sampo:fm-reviewer, one pass, lenses: adversary, intent, edge, operator, maintainer)

Verdict: changes needed. Tests not run by the reviewer; findings read from code.

## adversary
- MEDIUM serve.py _run_lock: open "w" truncated the holder's pid before flock; a refused second --task run emptied the holder's lock and the holder skipped its own task. FIXED (open a+, truncate after the lock is taken; red test added).
- train.py destructive sink (~3886) cleared: fixed target under the land dir, symlink unlinked as a link, OSError suppressed.
- fmguard T-7587 candidate (export via a variable) dismissed: _state_computed asks.

## intent
- MEDIUM train.py ~7193: T-7766 asks pilot, run and check start in their own scope too; only land does. Captured as a follow-up (partial decision stands).
- MEDIUM pilotsig.py 603-612: T-7874 "no builder is live" uses "none on record or returned"; a launched builder that died without returning still deadlocks. Captured (liveness via bus.proc_state).
- LOW recover.py 464-466: T-7785 --dry argv. A journaled land with --dry still dry-runs; no test. Captured (open question).

## edge
- MEDIUM core.py scope_argv: systemd-run picked whenever the binary and bus exist; a failed scope start leaves spawn_land returning a pid with no land running. Captured (needs a start check and a fallback).
- MEDIUM train.py ~5798-5810: covers written when a lane is ready, before the land trains it; a later park leaves the second land exiting covered 0. Captured.
- LOW train.py ~3942-3960: covered check runs only after LockTimeout. Captured.

## operator
- LOW NUMBERS line empty on hot paths (lanes.py, train.py). Given in the finish line.

## maintainer
- LOW test_guard.py ExportedPath popped TMPDIR without restoring it. FIXED (mock.patch.dict, cleanup registered).
