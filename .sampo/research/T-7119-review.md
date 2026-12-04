**Verdict:** changes needed. One MEDIUM ordering regression (a new task can start ahead of a deferred resume); the rest are LOW.

## lens: intent: changes needed
- MEDIUM — plugin/lib/sampo/serve.py:2088 — The backlog trigger ignores `deferred`. When a resumed lane's start is busy (2026-2029), `head` is withheld (2040), but `_plan_backlog` still runs and `start(b)` (2089-2104) launches a new task into the slot, against the "before any new task" rule at 2023 and the wait-for-next-wakeup at 2106. — fix: `if room > 0 and not batch and not deferred:` — confidence: PLAUSIBLE (read, not run; reproducer: stub start() busy for the resumed task, one unscoped planned S task queued, room 1, assert no start that tick) — siblings: serve.py:2093 (same guard, log only, harmless)
- LOW — plugin/lib/sampo/serve.py:1183-1184 — docstring says "S or M", but LANE_TIERS is S/M/L (serve.py:816) and the backlog takes L — fix: say "S, M or L" — confidence: high — siblings: none found (grepped "S or M")
- LOW — plugin/tests/test_serve.py (two new PlanHeadsBacklog tests) — AC1 and AC2 are checked on `_plan_backlog` alone. Nothing asserts the observable (a free slot with a file-blocked or absent head starts a task in one pass), the deferred path, the open-deps or waits-on-user exclusions, or the room below PLAN_MANY_MAX cap. — fix: add a _run_pool-level test with stubbed planner and start, plus tests for those exclusions — confidence: high — siblings: none
- LOW — steer and request scope — steer item (1), re-exec onto merged code, is absent from the diff and the ACs; base already re-execs at serve.py:2127-2133 (T-7360), so it may be done, unverified. The request's "split an L head into S/M children" is not in the diff; L runs whole (serve.py:816). — fix: state in the ACs which is delivered, or file the L split separately — confidence: medium — siblings: none

## lens: adversary: changes needed
- LOW — plugin/lib/sampo/serve.py:1169-1170 — plan_heads' exception path names only the first head. `_plan_backlog` then counts every untried member as scoped (1220-1221, false "scoped N of M") and leaves the rest unplanned, so each tick makes one failing planning call for the next queued task until all are tried. — fix: name every todo head in that path and count only `gaps.get(b.id) == ""` — confidence: high (read) — siblings: serve.py:2061-2062

Destructive sinks cleared: serve.py:1456, 1460 and 2214 all reach killsafe.killpg, which signals only when `type(pid) is int and pid > 1` and the pid is ours (killsafe.py:25, 80-86). Mock, None, 0, 1, -1 and "" send nothing. serve.py:1692 unlinks the fixed name `p.dir/HANDOFF_NAME` (1637-1638); reads are O_NOFOLLOW (1650), and state counts only if its pid is ours (1661). None of the four sits in the diff's hunks.

Trigger: bounded by the `planned` set (1214) and PLAN_RETRY (2033-2036), except the case in the LOW finding. Starts come only from `_batch`'s output, and `free()` re-checks deps, waits-on-user, `_lane_gaps` and skip (839-843).

Tests flagged WEAKENED?: "skips +7" is the local `skip` set name; no test is removed or skipped.

Acceptance criteria:
- AC1: met at helper level (1187, 1202-1221; test at room 16). Pool pass not verified.
- AC2: planned-once met (1207, 1214); XL excluded by LANE_TIERS; deps and waits-on-user excluded (1195-1197) but untested.
- AC3: not verifiable; I could not run tests.

Implicit decisions:
- Backlog plans only status "planned" tasks (1195), so a captured task is never scoped by the run.
- L runs whole, not split.
- Each backlog call sends the full `git ls-files` list (1164-1166).
- A failed gap waits PLAN_RETRY (1800 s).

Cost: calls per run are about N/8 for N unscoped tasks, plus K/8 every 30 min for K gapped ones. Unmeasured; no NUMBERS line.

## Not checked
Tests not run (read-only, no shell). Git hotspot history. Checklists beyond the code-reviewer section. Bodies of `_fill_plans`, `_written_plan`, `start()`, `_next_runnable`.

**Noticed:** a captured (unplanned) queued task is never scoped by a run (status gate at 1195 and `_unplannable` at 953); confirm that is intended.
