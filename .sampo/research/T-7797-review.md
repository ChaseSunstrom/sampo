**Verdict:** changes needed. Two MEDIUM findings break acceptance criteria 3 and 4 as written; the LOW one is a message that the change makes false.

## lens: intent
- MEDIUM — plugin/lib/sampo/serve.py:1911-1926 — The in-place resume (a session that stopped in this run) calls `_mark_resume` and never `_resume_model`. At 2 recoveries it resumes on the route's model, and the count reaches 3, so `_kept_lanes` blocks the lane next pass. The sonnet resume never happens on this path, so AC4 is only partly met. — Call `_resume_model(p, after)` before the resume, or send in-place resumes through the same helper. — high — siblings: serve.py:1926 (only in-place site; grepped `_mark_resume`)

## lens: adversary
- MEDIUM — plugin/lib/sampo/serve.py:2638 with 1988 and 1487-1494; lanepilot.py:2215-2222 — A hollow dead end is resumed in the same pass without a pilot read. The first `_kept_lanes` call (2638) runs `rereview`, which clears the stamp and sets `hollow_head` at once, without the pilot reading the head. If any other lane is kept, the pool's second call (1988) sees `hollow_head == head` and resumes it with the audit line. Repro: lane A is a hollow dead end at H, lane B is kept with work, `--parallel 2`; A is resumed in pass 1. AC3 is not met, and HollowDeadEnd does not exercise the second call. — Write `hollow_head` only once the pilot records a verdict at H, or pass a set of lanes re-reviewed this pass and skip them at 1988. — high on path, medium on frequency — siblings: none found (grepped `hollow_head`, `rereview`)

## lens: edge
- LOW — plugin/lib/sampo/lanes.py:2244 — "recovered {n}x already, so it blocks the task instead" is appended at 2 recoveries, but the queue runner now resumes at 2 (serve.py:1473, on sonnet) and blocks at 3 (serve.py:1482). The text is false on the runner path. The cap of 2 at lanes.py:2244, 2249 and 2403 predates this diff (manual recover). The mismatch is introduced here: RESUME_CAP is 3 on the same counter. — Say the runner resumes once more on sonnet, or unify the caps. — high — siblings: lanes.py:2249, lanes.py:2403-2406

## lens: performance
- LOW — plugin/lib/sampo/serve.py:1487 — The hollow branch adds one `git rev-parse` process per hollow dead end per pass. The change has no NUMBERS line (empty in the pre-audit), so no before/after figure. — Record NUMBERS for lanepilot/lanes or state none with a reason. — high — siblings: none found

**Destructive sinks, cleared:** serve.py:1431, 1435 and 2184 call `c.kill_group`, which calls `killsafe.killpg` with a guard on int pid above 1 (core.py:2018). A Mock or None pid is refused, and the OSError fallback is `proc.kill()`. serve.py:1667 unlinks a fixed path, `p.dir/HANDOFF_NAME` (serve.py:1612), not an input. The diff adds none of these lines.

**Acceptance criteria:**
- FixesForOld: met per test body (test_serve.py:1374-1400, 4100 filler lines past the tail). Not run.
- DeadEndFindings: met per test body and `_finding_lines`. Not run.
- HollowDeadEnd: not met (MEDIUM above).
- ResumeEscalate: not met on the in-place path (MEDIUM above); met on `_kept_lanes` and `_routed`.

**Implicit decisions:** `RESUME_MODEL="sonnet"` is a bare alias; `RESUME_CAP` is `RECOVERIES_MAX+1`; `FINDING_TEXT_MAX` 160; `FIXES_SLACK_S` 600; `hollow_head` is stored on the brief; the audit line is appended to the dead-end reason; the blocked wording changes.

**Not checked:** no test runs and no git (no Bash); `killsafe.killpg` body; `fixes_for` and the `ledger_events` fallback end to end; checklists lines 251-335; OrphanResume tests (test_serve.py:1572+); timing.

**Noticed:**
- One constant for the manual and runner recovery caps.
- The in-place resume path could share `_kept_lanes`' resume logic.
