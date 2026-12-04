**Verdict:** approve with nits. No HIGH or CRITICAL findings. The four acceptance-criteria tests were not run (read-only review), so the criteria are not verified.

## lens: intent
- LOW — ~/.claude/foreman.lanes/T-7244/plugin/lib/sampo/serve.py:1152-1153 — `worked` is true for any uncommitted or unmerged work in the lane (`_lane_has_work`, :1134), not for progress this session made. A resumed lane whose session crashes at once still resets `fails`. Bounded by RECOVERIES_MAX per task. Fix: compare the lane fingerprint before and after the session. — medium — siblings: not swept
- LEAD (no reproducer, not a finding) — serve.py:1062 with :1203 — a resumed kept lane with no `lane_started` goes through the start gate. A refusal blocks it and its work is never resumed. No test covers this. Fix: add a resumed-refusal test. — low — siblings: not swept

## lens: adversary
- LOW — serve.py:1077 — the refusal `why` is printed without `c.plain`. It can carry git stderr (lanes.py:997-999), which can hold escape sequences. `c.redact` (core.py:4241) only masks secrets, so the escapes reach the terminal. Fix: wrap with `c.plain(why)` (core.py:7694). — medium-high (read) — siblings: not swept

## lens: edge
- LOW — serve.py:944-945 with lanes.py:935-938 — a non-zero exit with no `start_refused` record, or a refusal whose record write fails (state lock busy, LockTimeout and OSError swallowed), is classed "busy". The task is held, not blocked, which is a gap against criterion 2. Fix: treat a non-zero exit with no record as refused, and log the reason. — medium — siblings: not swept
- LOW — serve.py:908-945 — an OSError from spawning (FM_BIN missing) is classed "busy", retried 3 times, then held with no block and no reason. Fix: block with the OSError text. — medium — siblings: not swept
- LOW — serve.py:1262 and :1203 — `start()` runs synchronously in the pool loop, up to 120 s plus grace per start. Not measured. Fix: measure, or move the start off the loop. — low — siblings: not swept

## Acceptance criteria
1. Kept lane with work never trips the breaker: not verifiable (test not run). Code at serve.py:1152-1153 resets `fails` on any work (see intent finding).
2. Refused start blocks with reason, no session: not verifiable (test not run). Code at serve.py:1076-1084 blocks with the reason.
3. Timeout or busy is retried, held after 3, never blocks: not verifiable (test not run). Code at serve.py:1068-1075 matches; the gap is the edge finding above.
4. Runner start records `lane_started`, returns refusal reason, kills hung start: not verifiable (test not run). Code at lanes.py:1028 and serve.py:908-945 matches.

## Implicit decisions
- 120 s start cap (`LANE_START_RUN_S`) and 3 busy retries (`BUSY_STARTS_MAX`, serve.py:904-905).
- Timeout and busy are retried; refusal blocks.
- A resumed kept lane without `lane_started` goes through the start gate.
- The refusal reason is printed raw.

## Not checked
- Tests not run. The diff file was empty, so I reviewed the lane tree directly.
- The lane-remove path when `_lane_has_work` returns False on a git failure (lanes.py:2877, :10139) was not traced.
- The `killpg` target in `_start_in_lane` was not cleared against stub, None, 0 or 1. The context file has no "## Destructive sinks" section.
- Builder's lens pass was missing, so this was a cold review.
- Sibling sweeps were not run.

Noticed: lanes.py `_record_refused` (:923-938) swallows LockTimeout and OSError with no log, a separate task. Noticed: `c.redact` does not strip control characters, so a repo-wide sweep for raw prints of external text is worth its own task.
