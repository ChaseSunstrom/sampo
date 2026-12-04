**Verdict:** changes needed. No CRITICAL or HIGH findings. Two MEDIUM findings contradict the written T-8696 Fix or risk a wrong recovery.

## lens: intent
- MEDIUM — plugin/lib/sampo/watchdog.py:132-135 — The T-8696 Fix says "the old median_h key stays for readers until they move". No `median_h` or `p90_h` key remains anywhere under plugin/, so a reader of watchdog.json gets nothing. Fix: emit `median_h`/`p90_h` as aliases, or record the deviation. Confidence high. Siblings: docs/map/files-lib-4.md:12
- MEDIUM — plugin/lib/sampo/lanes.py:2353 and lanes.py:2017 — turn_limit, api_error and killed relaunch through `_headless_spawn`, whose argv (lanes.py:3150) has no larger budget or split, so the next run hits the same limit. Bounded only by RECOVERIES_MAX (lanes.py:71), and each relaunch is a full paid run. Fix: raise the budget on relaunch, or stop it as a cause and route it to T-8841. Confidence high. Siblings: plugin/lib/sampo/pilotsig.py:572

## lens: adversary
- none. The LockTimeout `killpg` (lanes.py:3176) only ever receives a real Popen pid. The running-run case is blocked by the guard at lanes.py:2023 and by `_occupied` at lanes.py:2026.

## lens: edge
- MEDIUM — plugin/lib/sampo/lanes.py:3056 — The exit line has no leading newline. If claude's JSON result lacks a trailing newline, the two lines merge, `rc` stays None, and `run_stop_of` (lanes.py:3134) reports "killed" for a run that ended on its own. `resume_cause` then takes the lane back. Fix: `printf '\n{"type":"sampo_exit",...}\n'`. Confidence low-medium, since claude's newline behaviour is unverified. Siblings: none found (grepped `sampo_exit`; lanes.py:3165 is preceded by its start line, so it is safe)
- LOW — plugin/lib/sampo/lanes.py:3052 — Stdout and stderr both land in the builder log (lanes.py:3163, pilotsig.py:732). More than 8 MiB after the start hides the cause, returning None. Fix: count only the result and exit lines. Confidence medium. Siblings: none found (grepped RUN_LOG_CAP)

## lens: operator
- LOW — plugin/lib/sampo/lanes.py:3109-3135 — `run_stop_of` reads up to 8 MiB backward per stopped brief on each `stop_causes` pass (called from hooks.py:9774 and triggers.py:169). Whether the 60 s cache bounds this was not verified. Fix: cache by log size and mtime. Confidence low. Siblings: none found

## lens: maintainer
- LOW — plugin/lib/sampo/session.py:414-416 — The `exit` event is emitted after the result event, and the fallback result (line 416) comes after `exit`. A consumer that reads the last event as the turn's result would see `exit`. Fix: fix the ordering or document it. Confidence low, since no lib consumer was found and UI renderers were not checked. Siblings: none found

## Acceptance criteria
- T-8695: met. Cause mapping is at session.py:163-170, the exit event with returncode and cause at session.py:414, and the subtype plus rc read at lanes.py:3109-3135.
- T-8696: partly met. The landed_* and open_* keys and per-half verdict are at watchdog.py:132-135. The median_h key was dropped against the Fix text.
- Test suite: not verifiable from the code; not run.

## Implicit decisions
- No timeout cause. A forged `sampo_exit` line is an accepted risk. Killed means a start marker with no exit line. Exit 127 on OSError (lanes.py:3165). The 8 MiB cap. Turn_limit relaunches with the same argv. median_h dropped.

## Not checked
- Test runs. The test_recover kill and rm sinks, beyond the adversary clearance. UI consumers of the `exit` event. The claude output newline. The docs/map line.

**Noticed:** A missing rc (`killed` fallback) could be its own cause, "unknown exit", rather than being labelled killed. The stderr-into-log growth also deserves its own task.
