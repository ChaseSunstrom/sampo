**Verdict:** approve with nits, provisional. Two items are unverified (the `_run_ids` concurrency and the 10 louhi.py sinks), and neither the tests nor a timing measurement were run.

## lens: intent
- MEDIUM — plugin/tests/test_warm.py (T-6096 criterion) — The criterion checks that a warm-up is launched or skipped (internal state), not the first-call latency the user asked to hide. — Add an observable check: the warm request completes before the lane's first real call, or record first-call wall with and without warm. — confidence medium — siblings: none found (grepped the T-6096 criterion text)

## lens: adversary
- LOW — plugin/lib/sampo/localruns.py (`_last_call`, WARM_TAIL=64<<10) — A busy calls.jsonl over 64 KB can drop the last profile call, so warm_due reports due and warms again. Wasted call, safe direction. — Read by profile name, or widen the tail when none is found. — confidence medium — siblings: not swept

## lens: edge
- LOW — plugin/lib/sampo/models.py:77-92 (note_call) — The `from` label is taken from argv words matching `[a-z][a-z-]*`, so the calls log can attribute a call to the wrong lane or verb. — Pass the caller's name explicitly. — confidence medium — siblings: not swept
- LOW — plugin/tests/test_lane_brief.py (WorkingSet tests, about 537 onward) — These tests do not mock warm_at_brief, so each run starts a real detached warm child. Only the test at 600-605 is mocked. — Patch warm_at_brief in the WorkingSet tests. — confidence high — siblings: none found beyond the 600-605 mock

## lens: performance
- LOW — plugin/lib/sampo/lanes.py (builder_brief, about 7327-7329) — The NUMBERS line is empty: the claimed first-call saving (168-235 s) has no before/after measurement. — Record first-call wall for one local lane with and without the warm. — confidence high — siblings: none

## Acceptance criteria
- T-6096 (`test_warm`): not verifiable here (tests not run). Code: warm only for LOCAL at brief time; warm_due skips inside 300 s.
- T-6587 (`test_lanepilot`): not verifiable here (tests not run). Tests cover width 3 and 1, interrupt, SIGTERM, several ids, and all-held with the sweep lock (test_lanepilot.py about 2956-3113).

## Implicit decisions
- Warm only at brief time, not when a local lane is queued.
- Constants: 300 s idle, 400 s wait.
- The warm child runs under `python -I`, detached.
- `--all-held` is an alias for `--all` and takes the sweep lock.
- note_call logs before the request is sent.
- Sweep width defaults to PILOT_SWEEP_MAX=3.

## Not checked
- The 10 louhi.py destructive sinks: not in this diff, not read, not cleared.
- Whether `_run_ids` can run one lane twice alongside an `--all` sweep (lanepilot.py `_busy`, `pilot()`).
- Test runs, the Files-vs-steps mapping, and the screenshot-free design lens (not applicable).
- Test_warm Popen stubs (test_warm.py:71, 83, 89): cleared. Mock pids reach no os.kill or killpg.

Noticed: louhi.py has 10 pre-existing rmtree, unlink and kill_group sinks reached from test_lane_brief.py that nobody has cleared; a task to audit them is worth opening.
