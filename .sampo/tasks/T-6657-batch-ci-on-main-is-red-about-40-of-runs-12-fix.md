---
id: T-6657
type: FIX
tier: M
status: planned
priority: normal
scope: [.github/workflows/test.yml, plugin/tests/test_run_cache.py, plugin/tests/test_land_ship.py, plugin/tests/test_recover.py, plugin/tests/test_smith_adversary.py]
depends_on: []
source: discovered
created: 2026-11-26T01:50:09Z
updated: 2026-12-02T16:29:20Z
asked: derived
batch: [T-3511, T-4066, T-4300, T-4591]
plan_verify: [python3 -c "import yaml; yaml.safe_load(open('.github/workflows/test.yml'))"]
rival_at: 2026-12-02T11:15:18Z
rival_split: true
planned_by: run-plan
---
# Batch: CI on main is red about 40% of runs (12…; FIX: test_run_cache.Recorder fails on m…; FIX: land ship follow-ups fr…
## Raw request
> T-3511: FIX: CI on main is red about 40% of runs (12 of the last 28 tests runs): ubuntu shard 2 fails on and off and the three macOS jobs fail every run (about 105 runner-minutes a push); test.yml's comment says macOS is green since 1.2.44. Fix the shard-2 flake and fix or drop the macOS jobs
> T-4066: FIX: test_run_cache.Recorder fails on macOS CI (experimental) in three tests (a python found on PATH, a program that reads no files, a browser a helper drives): probe.py exits 1; T-4058 made record() print the probe's stderr, so read the cause from the next macOS run and fix it
> T-4300: FIX: land ship follow-ups from the T-4239 review: a SIGKILLed ship wrapper leaves its setsid sampo ship child running beside the next ship (a wasted gate run); _ship_run imports lazily from the main checkout while later trains fast-forward it, so the code under test can differ from the pinned head; the in-line ship writes ship-last.json unseen so sampo status shows a ship the land already reported; sampo check may wait up to 600 s on a live ship_testing marker whose root is not the caller's (unverified, cli.py ~5520)
> T-4591: FIX: CI classes still red on main that T-4587 could not reason out without a macOS host: test_recover.Recover ('Nothing to recover' instead of left:), test_smith_adversary.Adversary (never reaches the hanging request, 460 s), test_land_ship.Grant and Times, test_code.Review (no 'Time left:'), 'Fatal Python error: Aborted' in test_code_bench.Variants, test_exam.LeanKindGateGuardAllow and test_code.AskBeside (macOS), and ubuntu test_exam_think.KeptArm killed after 480 s; read the next CI run's logs after T-4587 lands, since some may share its causes
## Interpretation
Reading 1: do T-3511, T-4066, T-4300, T-4591 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6657. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-3511 the CI workflow still parses after the shard and job change — verify with `python3 -c "print(__import__('yaml').safe_load(open('.github/workflows/test.yml')) is not None)"`
- [ ] T-4066 test_run_cache Recorder passes on macOS and Linux — verify with `python3 plugin/tests/run.py test_run_cache -k Recorder`
- [ ] T-4300 a SIGKILLed ship leaves no setsid ship child — verify with `python3 plugin/tests/run.py test_land_ship -k ShipKill`
- [ ] T-4591 test_recover Recover passes — verify with `python3 plugin/tests/run.py test_recover -k Recover`
- [ ] T-4591 test_smith_adversary Adversary passes — verify with `python3 plugin/tests/run.py test_smith_adversary -k Adversary`
- [ ] T-4591 test_land_ship Grant passes — verify with `python3 plugin/tests/run.py test_land_ship -k Grant`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: reproduce the named classes per class with `python3 plugin/tests/run.py MODULE -k CLASS`, fix only the ones still red in their owning module, and change the CI workflow only for the shard flake and the macOS jobs (T-3511), using the existing shard syntax in test.yml. Likely outcome: two or three small fixes and one workflow edit. 2) Drop the macOS jobs from the matrix. Fails if: the macOS-only reds (T-4066) are real and vanish from view instead of being fixed. 3) Do less: close T-3511 and T-4591 as stale and fix only T-4066 and T-4300. Fails if: the CI-red rate stays about 40% and the shard-2 flake keeps costing about 105 runner-minutes a push. Choice 1 (70%): each member is a separate check, and only the workflow change is shared.
## Risks and rollback
A change to test.yml alters every CI run on every branch, and the shard counts (T-1842, T-4687, T-4737 history) are tuned to the suite duration. T-4300 touches the ship wrapper, which runs the land: a wrong kill can leave a ship child running beside the next. Rollback: revert the batch's merge commit.
## Execution prompt
## Steps
1. [ ] Run each class of the criteria once on trunk and record which are still red  <- CURRENT
2. [ ] Fix the still-red classes in their owning modules, test-first where a test is missing
3. [ ] Fix T-4300 in the ship wrapper with a SIGKILL test in test_land_ship
4. [ ] Change test.yml only for T-3511, then parse it with the criterion-1 command
5. [ ] Run the criterion commands once together
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:50:09Z created
- 2026-11-27T04:29:00Z planning pass: scope .github/workflows/test.yml
- 2026-12-01T03:31:05Z set scope=['.github/workflows/test.yml', 'plugin/tests/test_run_cache.py', 'plugin/tests/test_land_ship.py', 'plugin/tests/test_recover.py', 'plugin/tests/test_smith_adversary.py']
- 2026-12-02T16:29:20Z planning pass: wrote dissent from one model call
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- **Umbrella CI-green task (likeliest):** four tickets share one goal, getting main's CI reliably green. T-3511 covers the ubuntu shard-2 flake and the macOS jobs in `test.yml`. T-4066 and T-4591 are macOS and ubuntu test-class failures (`test_run_cache.Recorder`, `test_recover.Recover`, `test_smith_…
- **Triage-first reading:** the macOS failures need a real CI log (T-4066 and T-4591 say to read the next run's output, which I can't see here). The deliverable is then a diagnosis plus the fixes that are provable on Linux, with macOS items left explicitly open. Dropping or gating the macOS jobs in `…
- **Separable-tickets reading:** T-4300 (ship process-group cleanup, pinned-head import, `ship-last.json`, `sampo check` wait) is code hardening unrelated to CI colour. It is a different PR from the CI fixes, and T-4591 is explicitly gated on T-4587 landing first.
- **Narrow reading:** only T-3511 and T-4066 are actionable now. T-4591 waits on a CI run after T-4587, and T-4300 is a follow-up list.
Approaches:
- **Stop the bleeding in `test.yml` first:** make the three macOS jobs non-blocking (`continue-on-error`) or drop them, and correct the stale "green since 1.2.44" comment. Then fix shard 2 by finding the order- or time-dependent test, probably via `plugin/tests/run.py`'s sharding, and run it 20+ time…
- **Reproduce each failure class locally:** run `python3 -m pytest -q` on the named classes. Time-dependent ones (`test_land_ship.Grant`/`Times`, `test_code.Review` 'Time left:', `test_smith_adversary` 460 s, `test_exam_think.KeptArm` 480 s) likely involve clocks, timeouts or subprocess hangs. Fix th…
- **macOS via the probe:** read the stderr that T-4058's `record()` now prints for `test_run_cache.Recorder`, then fix `probe.py`'s platform assumptions. Candidates are `python` on PATH vs `python3`, `/private/var` symlink paths, and sandbox/tmpdir differences. Apply the same reasoning to `test_recov…
- **T-4300 as its own change in `cli.py`:** launch the ship child so it dies with its wrapper (a `PR_SET_PDEATHSIG`-style mechanism, or a pidfile that the next ship checks and kills). Import `_ship_run` from the pinned worktree rather than the main checkout. Write `ship-last.json` only after the land…
Failure modes:
- **Guessing at macOS:** with no macOS host and no CI log, a fix for the macOS tests is speculative. The jobs could go green by being dropped while the real bugs stay, and `continue-on-error` hides regressions on a platform the project claims to support.
- **Shard-2 flake that doesn't reproduce:** a loop on Linux may never fail. If the cause is shard assignment, shared state between tests, or CI runner load, a timeout bump would mask it rather than fix it. Shard membership may also shift as tests are added, so a fix keyed to "shard 2" would move to a…
- **Process-group cleanup breaking the ship flow:** killing the `setsid` child (or changing it) in `cli.py` can orphan or kill a legitimate concurrent ship. A stale pidfile after SIGKILL can make the next ship kill an unrelated PID. Also, changing the import source for `_ship_run` changes which code …
- **Bundling dependent tickets:** T-4591 depends on T-4587's logs, and some of its classes may share causes with T-4066 or T-3511. Fixing them separately can duplicate work, or a fix landed in the wrong order can leave main red.
## Dissent
- [x] rival reading: **Umbrella CI-green task (likeliest):** four tickets share one goal, getting main's CI reliably green. T-3511 covers the ubuntu shard-2 flake and the macOS jobs in `test.yml`. T-4066 and T-4591 are macOS and ubuntu test-class failures (`test_run_cache.Recorder`, `test_recover.Recover`, `test_smith_… — answered: adopted: this is Reading 1, the umbrella CI-green batch: the four tickets share the goal of main's CI being reliably green, and each keeps its own criterion. Rival: Umbrella CI-green task (likeliest)…
- [x] rival reading: **Triage-first reading:** the macOS failures need a real CI log (T-4066 and T-4591 say to read the next run's output, which I can't see here). The deliverable is then a diagnosis plus the fixes that are provable on Linux, with macOS items left explicitly open. Dropping or gating the macOS jobs in `… — answered: adopted: the macOS items need the stderr of the next macOS run (T-4058 prints it). Any macOS item without that log stays open rather than being guessed at. Rival: Triage-first reading: the macOS fail…
- [x] rival reading: **Separable-tickets reading:** T-4300 (ship process-group cleanup, pinned-head import, `ship-last.json`, `sampo check` wait) is code hardening unrelated to CI colour. It is a different PR from the CI fixes, and T-4591 is explicitly gated on T-4587 landing first. — answered: rejected: T-4300 is code hardening, but it sits in the batch by Reading 1, and its ShipKill test is independent of the CI members. Dropping it would leave the ship follow-ups to a later plan that rea…
- [x] rival reading: **Narrow reading:** only T-3511 and T-4066 are actionable now. T-4591 waits on a CI run after T-4587, and T-4300 is a follow-up list. — answered: rejected: the T-4591 classes that can be reproduced on Linux now are in the batch; the ones that need the CI run after T-4587 stay open. Rival: Narrow reading: only T-3511 and T-4066 are actionable n…
- [x] rival approach: **Stop the bleeding in `test.yml` first:** make the three macOS jobs non-blocking (`continue-on-error`) or drop them, and correct the stale "green since 1.2.44" comment. Then fix shard 2 by finding the order- or time-dependent test, probably via `plugin/tests/run.py`'s sharding, and run it 20+ time… — answered: adopted: the T-3511 workflow edit makes the macOS jobs continue-on-error and corrects the stale 'green since 1.2.44' comment; shard 2 is found by running the order-dependent check 20 or more times. R…
- [x] rival approach: **Reproduce each failure class locally:** run `python3 -m pytest -q` on the named classes. Time-dependent ones (`test_land_ship.Grant`/`Times`, `test_code.Review` 'Time left:', `test_smith_adversary` 460 s, `test_exam_think.KeptArm` 480 s) likely involve clocks, timeouts or subprocess hangs. Fix th… — answered: adopted: reproduce each class locally with the repo's runner, not pytest, because the criteria use plugin/tests/run.py -k CLASS. Time-dependent classes are checked for clocks, timeouts and subprocess…
- [x] rival approach: **macOS via the probe:** read the stderr that T-4058's `record()` now prints for `test_run_cache.Recorder`, then fix `probe.py`'s platform assumptions. Candidates are `python` on PATH vs `python3`, `/private/var` symlink paths, and sandbox/tmpdir differences. Apply the same reasoning to `test_recov… — answered: adopted: step 1 reads the stderr that T-4058's record() prints from the next macOS run, then fixes probe.py's platform assumptions. With no such run, the macOS member stays open (see #2). Rival: macO…
- [x] rival approach: **T-4300 as its own change in `cli.py`:** launch the ship child so it dies with its wrapper (a `PR_SET_PDEATHSIG`-style mechanism, or a pidfile that the next ship checks and kills). Import `_ship_run` from the pinned worktree rather than the main checkout. Write `ship-last.json` only after the land… — answered: rejected: PR_SET_PDEATHSIG is Linux-only and the macOS jobs run in CI, so it would not hold there. The plan keeps T-4300 in the ship wrapper with a SIGKILL test in test_land_ship, using a pidfile tha…
