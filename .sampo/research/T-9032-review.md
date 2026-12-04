**Verdict:** changes needed. One MEDIUM in the merged resume bookkeeping. The rest is verified by reading only; I ran no tests and had no git diff against ab001533.

## lens: intent
- none found in the merged serve.py: the finish cap, rescan, draining gate and carry are each present once (serve.py:2512-2545, 2636).

## lens: adversary
- none new. Destructive sinks cleared:
  - lanepilot.py:2525, 2562: realpath and islink guards; `tid` cannot leave the pilot folder.
  - lanepilot.py:3335, 3340, 3357: pilotsig._kill_group → core.kill_group → killsafe.killpg refuses a non-int or ≤1 pid and any pid this process did not start, so a Mock pid never reaches killpg.
  - test_lanepilot_trigger.py:247-273: the reaped pid is not in the started registry, so it is refused.
  - lanepilot.py:1962: mkdtemp folder.
- Not cleared: louhi.py:3172, :3409, migrate.py:411, models.py:1431. These files are not in the diff's file list.

## lens: edge
- MEDIUM — serve.py:2509, 2532 — `resumed` is stamped when a lane is queued, not when it starts, and the carry at 2636 omits `resumes`. A lane queued but not started (finish cap full, or room 0) is carried as resumed; the new image holds it for PLAN_RETRY (2482, 2507) and its next queue calls `_mark_resume` again. Result: two run_unfinished recoveries for one session that never ran, and at RESUME_CAP the lane is blocked (1862, 1880-1882). Repro: n=2 with two resumes queued and a re-exec requested while the second waits. Fix: stamp `resumed` and `_mark_resume` after `start()` succeeds (after 2540). Confidence medium. Siblings: serve.py:2432, 2509, 2532.
- LOW — serve.py:2528-2532 and 1872: the 30 s rescan runs `_asked_fixer` (git read via finished_lanes) for every returned changes-asked lane even when finish_cap is full. Estimate, not measured: about 70 lanes × several git calls per scan. Fix: check `finish_live < finish_cap` before the rescan. Siblings: none found (grepped `_asked_fixer(`).

## Acceptance criteria
- AC3 finish first, cap n//2: met on reading; not run.
- AC2 fill ahead: FILL_AHEAD at serve.py:1025 and 2561; the _plan_group gap skip was not read, so not verifiable.
- AC4 and AC5 (kept, PLAN_RETRY, RESUME_CAP): code present (1862, 2265-2283, 2507). Partly met: the queue-stamp finding breaks the hold and cap.
- AC6-AC23: not verifiable from my reads. Test names exist once each (TipMovedWords, SameSha, SameShaMoved, ChangesAskedFixer).
- Conflict markers: none in the diff, serve.py or test_lanepilot.py.
- test_serve "+9 skips": no skipTest, expectedFailure or xfail in the diff, so the flag is false.

## Implicit decisions
- Finish cap counts only live lanes in `resumed`; merging lanes are not counted.
- The resume hold is keyed to queue time.
- A changes-asked lane's fixer is a full builder resume with shell under the guard, on FIX_MODEL, triggered by any changes_asked source, not only the pilot.

**Not checked:** test runs; the merge diff against ab001533; the dormant, ownerless, andon and FixRecheck bodies; the louhi, migrate and models sinks; the 14 removed asserts in test_lanepilot_fix (replacement not confirmed).

**Noticed:**
- Confirm the test_lanepilot_fix escalation asserts (T-7667) that the diff removed have replacements.
- Context-file sink line numbers are stale for louhi, migrate and models.
