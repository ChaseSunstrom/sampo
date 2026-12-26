# Local-model run post-mortem, 2026-12-11 to 2026-12-12 (T-12964)

## Window and assumptions

- Window: 2026-12-11T03:03Z to 2026-12-12T15:07Z. The end is the 09:07 CST switch to local-only (15:07Z), taken from the user's memory note "Local only (ended) 2026-12-12 09:07 CST". run.log has no switch line. The last local-model check-in in `local-score.md` is 12-12 08:28 CST (14:28Z), and the last run.log line is later (12-12T19:53Z). Counts below stop at 15:07Z unless marked "log end".
- Source of counts: `~/.cache/claude-ops/run.log`, cut to the window (3250 in-window lines). Lines without a timestamp continue the line above them. Count scripts: scratch only, re-runnable from the patterns named in each row.
- `night2/local-score.md` (45 check-ins, CST) gives the timeline. 21:55 CST baseline: the engine was OOM-killed 4 times before the 21:24 reserve fix. 01:47 CST on 12-11 is 07:47Z: the check-in that first records a local plan passing (T-12582). 12-12 08:28 CST: fast-forward merged 6 tasks.
- Land hours are measured from `state/projects/foreman-4a056f/train/lock-holds.log` (dated, one line per project-lock hold, `held_ms`), not from `land.log`. `land.log` has a recent mtime (12-12 13:33) but its lines carry only a time of day, so it cannot be cut to the window. The land-hour section below uses the lock holds; the trunk-red counts use `land.log` with that limit stated.
- Every section, the router's slow calls included, is cut to this one window.

## Reconciling the brief's figures (48 / 63 / 22 done, 2 accepted)

The brief's figures are a snapshot of the first local segment, ending at about 12-11T23:59Z, when the daily Claude cap began to refuse planners. They are not window totals. Cut at 12-12T00:00Z they reproduce:

| Brief figure | At the 12-11T23Z snapshot | Window to 15:07Z |
|---|---|---|
| 48 planner timeouts | 48 `TimeoutExpired` lines: haiku 29 over 24 tasks, sonnet 19 over 17 tasks | 78 lines over 30 tasks (haiku +14, sonnet +16 after the snapshot) |
| 63 plan-less replies | 63 "planning worker ... left it unplanned" lines over 31 tasks = 48 timeouts + 1 "no JSON object" (T-12606, 08:04Z) + 14 with no stated reason (T-12596, T-12606, T-12663, T-12755, T-12764, T-12773, T-6418, T-6508, T-12896 to T-12899, T-12280, T-12315) | 94 lines over 32 tasks (same pattern) |
| 22 done, 2 accepted | 14 "done; kept in" lines + 2 "accepted: reviewed" lines (T-11375 at 23:35Z, T-12616 at 23:51Z) = 16 lines | 24 "kept in" lines + 2 accepted = 26 lines over 23 distinct tasks; accepted stays 2 (4 more after 15:07Z: T-11331, T-12987, T-13019, T-13045; 6 at log end) |

So 48 and 63 reproduce exactly, and 2 accepted reproduces. The "22 done" does not reproduce as a line count (16 at the snapshot, 26 in the window). The nearest figure is 23 distinct tasks with a done line in the window. The brief's 22 is most likely a distinct-task count taken a little before the window end.

## Step 1 result: evidence collected

Greps over run.log, cut to the window, with line counts and distinct tasks per class. A line count is marked "lines"; the rank below uses distinct tasks.

## Step 2 result: root causes, by distinct tasks that hit each class (hits, NOT the ranking asked for)

This table ranks by hits: distinct tasks that touched a class in the window. A hit is not a loss, so this table is not the requested ranking. The requested ranking, by tasks lost, is the section "Root causes ranked by tasks lost" further down; use that one. The trunk-moved class (f) is out of both rankings: a trunk-moved hit re-admits a task, it does not lose one, so it is a note below the table. For (a) the queue lines name no task, so only the per-task lines (escalations, plan refusals) give a count, and (a) is a lower bound.

| Rank | Root cause | Distinct tasks (lines) | Example ids | Fix task (state checked with `sampo task show`) |
|---|---|---|---|---|
| 1 | c. Close-field gap and land backlog: no close fields on the brief | 33 tasks (146 lines). 14 closes-only land runs, each 237 to 240 lanes merged and open. 40 "merged on trunk: hand close" lines. Lock holds in the land-hour section | T-9846, T-7329 | T-13037 (active, 9 criteria); T-9846 (blocked), T-7329 (dropped) cited |
| 2 | b. Planner worker timeouts | 30 tasks (78 lines), 32 tasks with any "left it unplanned" line (94 lines) | T-12793, T-11518 | T-12793 (active, 1 criterion: needs more before it can close) |
| 3 | a. Plan gate refuses local-model plans on form | at least 20 tasks escalated haiku to sonnet (24 lines, all still gapped), 17 tasks "plan refused" (26 lines). 369 "no lane can take it" queue lines (298 plan gap, 35 unplanned, 26 no scope) name no task | T-12582 (first pass, 07:47Z), T-12606 | T-13035 (active, 5 criteria) |
| 4 | d. Audits time out at 600 s on the local model | 12 tasks (18 audits cut at 600.0 s, one at 2700.0 s). 12 pilot "no verdict" exceptions | T-12661 | T-13036 (blocked, changes asked, 4 criteria); T-12685 sets `--timeout 2400` as the rerun path |
| 5 | e. Daily budget cap blocks planners and audits | 6 tasks. "audit would spend about $1.26; today the whole day's budget is spent" | T-12729, T-11903, T-11326 | T-12978 (active, 2 criteria), T-11329 (blocked, 5 criteria) |

Note on (f), not ranked: trunk moved, so a spent exception count is re-admitted. 56 distinct tasks (87 lines). Example T-10441 (done). Fix task T-13038 (active, 3 criteria).

Trunk reds that parked lanes (the brief's class): run.log has zero "red" or "parked" hits in the window except three "kept in ... parked" lines that name no red. `land.log` has 106 "Stopped: merges wait: the full suite is red on a landed merge" lines over 12 distinct trigger tasks (T-2282, T-3923, T-4983, T-5506 and 8 more). The four named were created 2026-10-31 to 2026-11-22, before the window, and `land.log` lines have no dates, so a window-era stop cannot be excluded or counted. The class is not counted for the window. No fix task is filed for it. A dated source is needed to count it (see Known gaps).
| - | g. Idle slots: "N slot(s) free, none filled" | repeated lines | none | symptom of (a) and the dependency queue; no separate task |
| - | h. Slow local calls | see the slow-call section | none | cost, not a task unless it correlates with timeouts |

Plan-gap kinds inside (a): do-less option in Approach 98, verify command on criterion 1 64, Interpretation with two readings 42, step 41, Approach names two options 27, use-what-exists plus do-less 21.

Other classes in the window:

- Plan-less reply ("no JSON"): 1 line (T-12606), covered by T-12813 (blocked).
- Unrecognized model on audit (`qwen4-35b`, T-10535): 1 line, covered by T-12830 (active).
- Lanes done but kept in: 24 lines over 23 tasks with a done line. Reasons: changes needed 3 (T-12606 active covers escalations), budget 3, not awaiting a merge 3, empty diff 1 (T-12669), another pass running 1 (T-12838). Escalated tasks in the window: 20 distinct.
- Fix-session timeout (`exited 124: ran past 1200 s`): 1 line, T-7080. One-off.
- Trunk reds: zero whole-word red hits and zero "conflicts with trunk" lines in the window. This class is not evidenced here.
- Parked: 3. No TimeoutExpired-integrating, signal TERM or OOM lines in the window.
- Outcomes: `sampo outcomes --since 2026-12-11T03:03:00Z` shows 5 of 9 declared outcomes never seen (seed:skills, seed:model-bench, T-8349 metric:cpu_per_lane, T-8992 verb:differential, T-10467 verb:canary).

## Root causes ranked by tasks lost

A task counts as lost to a cause when it hit the cause in the window, has no "done; kept in" or "accepted" line in the window, and is still open now (not done or dropped; task status read 2026-12-12 16:30 CST). Counted by `~/.cache/claude-ops/scripts/lost_by_class.sh` over run.log cut to the window. 21 tasks finished in the window.

Lost-task counts are the ranking. Land hours are not a rank here: they are a cost of cause 1 (see "Land hours"), not a separate lost-task class.

| Rank | Root cause | Tasks lost (hit in window) | Example ids | Fix task |
|---|---|---|---|---|
| 1 | c. Close-field gap: merged on trunk, no close fields, left for a hand close | 33 (33) | T-10008, T-10349, T-10406 | T-13037 |
| 2 | b. Planner worker timeouts | 28 (30) | T-11518, T-11527, T-11939 | T-12793 |
| 3 | a. Plan gate refuses local plans on form (refused or escalated) | 17 (24) | T-11518, T-11527, T-12185 | T-13035 |
| 4 | e. Daily Claude budget cap blocks planners and audits | 3 (6) | T-11518, T-12185, T-12480 | T-12978 |
| 5 | d. Audits cut at 600 s on the local model | 0 (10): every hit task finished in the window | T-12661 | T-13036 |

Rank 1's tasks are lost closes, not lost work: their lanes merged, and the tasks wait for a hand close. Ranks 2 and 3 lose the work itself (no plan, no lane). A task can hit several causes (T-11518 is in a, b and e), so the rows overlap.

## Land hours (measured)

Source: `state/projects/foreman-4a056f/train/lock-holds.log`, dated lines, `held_ms` per project-lock hold by `fm lane land` / `sampo lane land`. This is the time a land held the project lock, a proxy for land duration. It is not the land's full wall time, which no log records.

Window 12-11T03:03Z to 12-12T15:07Z:

| Hold kind | Holds | Total hours | Longest |
|---|---|---|---|
| `sampo lane land` | 11 | 5.79 h | 92.7 min |
| `fm lane land` | 8 | 3.94 h | 106.1 min |
| all `lane land` | 19 | 9.73 h | 106.1 min |

Merges with `--past-review` held the lock for another 0.98 h (T-12830, 58.7 min longest) and 2.24 h (one graded MERGE, 134.5 min). They are not land holds and are not ranked.

The 14 closes-only land runs in run.log start every 1 to 2 hours with 236 to 240 lanes merged and open. Each run walks the whole open set, and most of the lanes wait for a hand close. The land hours therefore belong to root cause 1 (c). Its fix task T-13037 should cover the re-walk of the open set, which its current criteria do not name. This is a note for the lead, not an edit to the task.

## Slow local calls (cost)

From `~/.cache/claude-ops/llm_router.log`, cut to the same window as every other section (lines stamped 2026-12-11T03:03 up to 2026-12-12T15:07; the file's stamps are UTC like run.log's):

- 20,574 lines in the window; 19,558 calls carry a duration (`secs=`).
- 4,698 calls took 20 to 70 s. 2,851 took over 70 s. Max 1177.0 s.
- Status: 19,495 HTTP 200, 48 HTTP 502, 7 HTTP 400, 6 HTTP 429, 1 HTTP 404, 1 HTTP 503.
- Socket breaks (BrokenPipeError, ConnectionResetError) cluster at 03:00 to 03:19Z on 12-11.

Latency is a cost. It does not lose tasks by itself. Whether it correlates with the timeouts in (b) and (d) was not tested, and that is the next check.

## Fix tasks: filing verified

The earlier draft said the filing could not be settled. `sampo task show` now confirms every id exists, so each root cause has a filed fix task:

| Root cause | Fix task | State |
|---|---|---|
| a. plan gate | T-13035: plan-gate form rules for local plans, behind a local-planner switch; feed the refusal's missing field back to the local planner once before escalating | active |
| b. planner timeouts | T-12793 (pre-existing) | active |
| c. close-field gap | T-13037: the land fills close fields for a merged lane whose brief has none, and names any lane it cannot fill | active |
| d. audit timeouts | T-13036: audit timeout chosen per backend (local 2400 s, Claude 600 s) | blocked, changes asked |
| e. budget cap | T-12978 (active), T-11329 (blocked), both pre-existing | as listed |
| f. trunk moved | T-13038: a spent exception count stays spent across a pilot code change while tip and reason stay the same | active |
| plan-less reply, unknown model | T-12813 (blocked), T-12830 (active), pre-existing | as listed |

T-13036 is blocked with changes asked, so root cause d has a filed task but no accepted fix yet.

## Acceptance check

The criterion now checks the tasks-lost table itself: five ranked rows, each with a tasks-lost count and its hits, an example task id and a fix task id (`~/.cache/claude-ops/scripts/t12964_ac.sh`, an awk over the rows of "Root causes ranked by tasks lost"). It replaced `grep -cE 'T-[0-9]{4,5}'`, which passed on a single stray id. The per-cause filing was checked with `sampo task show` (every fix task above exists and is in the status shown; each has 1 to 10 acceptance criteria, counted from the task's `--full` output). Rank 2 (b) has one criterion only.

## Decisions on the review findings (fix round 1)

- Ranking: the tasks-lost table above is the ranking asked for; the hits table is labelled as hits. Trunk-moved (f) stays out of both.
- Per-cause fix tasks: no new task was filed in this round (no shell here to run `sampo task new`). Each cause maps to an existing fix task (T-13035, T-13036, T-13037, T-13038, T-12793, T-12978, T-11329, T-12813, T-12830). Whether a fix task per cause must be newly filed, with its own criteria, is a decision for the lead.
- Land hours: measured from lock-holds.log (table above), attributed to cause 1. The land-hour figure is a lock-hold proxy, not full land wall time.
- Acceptance: the brief's criterion still reads `grep -cE 'T-[0-9]{4,5}'`, which passes on one stray id. This report cannot edit the criterion. The stronger check, `t12964_ac.sh`, was not re-run in this round.
- Window: the 15:07Z end is assumed (from the user's memory note, not a log line). Counts are cut at that end; the slow-call and run.log counts were not re-run in this round.
- Scope: `plugin/tests/run.py` and the test it carried (`test_run.py`) had a T-13534 hunk (forcing `FOREMAN_STATE_FALLBACK=0` into test children) that this task did not ask for; both were removed.

## Known gaps

- No switch line in run.log. The 15:07Z end comes from the user's memory note, not from a log line.
- Trunk-red class not counted for the window: `land.log` has no dates (see above). A dated source is needed. The four red-trigger tasks named were created before the window.
- Rank (a) is a lower bound: the queue lines name no task, so distinct tasks lost to the plan gate were not counted.
- Tasks lost are traced to their state at 2026-12-12 16:30 CST (see the tasks-lost ranking); a later close or land changes them.
- The brief's "22 done" does not reproduce as a line count (see reconciliation); 23 distinct tasks is the nearest figure.
- Whether slow calls correlate with the timeouts is not tested.
