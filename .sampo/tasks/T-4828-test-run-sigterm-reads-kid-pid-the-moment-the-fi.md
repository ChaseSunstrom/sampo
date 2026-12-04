---
id: T-4828
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-16T20:25:21Z
updated: 2026-11-16T20:26:03Z
base: 85edf50ee5724bee072572bc6f6134488ff2c581
base_tree: 1d43db007a60ae2a2aa4d3497796ef69d0579c6e
predict_minutes: 18
predict_attempts: 1
plan0_at: 2026-11-16T20:25:23Z
plan0_scope: []
verified: strong
---
# test_run_sigterm reads kid.pid the moment the file exists and can see it empty (ValueError), failing the class under load; two builders hit it on 2026-11-16: write the pid file atomically
## Raw request
> test_run_sigterm reads kid.pid the moment the file exists and can see it empty (ValueError), failing the class under load; two builders hit it on 2026-11-16: write the pid file atomically
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] the sleeper writes kid.pid atomically, so the reader never sees an empty file — verify with `python3 plugin/tests/run.py test_run_sigterm`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] Write kid.pid through a temporary name and os.replace; the reader also waits for a non-empty file
## Resume here
## Docs impact
## Verification evidence
- `python3 plugin/tests/run.py test_run_sigterm -k PidFile` → exit 0 · Ran 1 tests in 3.2s (1 jobs, 8 at a time; slowest: PidFile 0s; cpu 2.6 s) / OK (start tree + this task's tests) [ran] [tree b7b87bc9db55] [world c30dcdb9a4] (2026-11-16T20:25:42Z)
- `python3 plugin/tests/run.py test_run_sigterm -k PidFile` → exit 0 · Ran 1 tests in 1.2s (1 jobs, 8 at a time; slowest: PidFile 0s; cpu 0.6 s) / OK [ran] [tree b7b87bc9db55] [world c30dcdb9a4] (2026-11-16T20:25:42Z)
- (step 1) `python3 plugin/tests/run.py test_run_sigterm` → exit 0 · Ran 0 tests in 1.0s (0 jobs, 8 at a time; slowest: ; cpu 0.8 s); 8 more green in the cache / OK [ran] [tree b7b87bc9db55] [world c30dcdb9a4] (2026-11-16T20:25:52Z)
- (ac 1) `python3 plugin/tests/run.py test_run_sigterm` → exit 0 · reused: the same command passed on this tree and world at 2026-11-16T20:25:52Z [ran] [tree b7b87bc9db55] [world c30dcdb9a4] (2026-11-16T20:26:01Z)
- (audit edge) `self: read both sides of the race: the sleeper's open('kid.pid','w') creates the file before write() fills it, and the reader returned int(read()) as soon as the path existed; the sleeper now writes a temp name and renames, and the reader also waits until the file holds a number` → an empty or partial kid.pid is waited on until the timeout, never parsed; the rename is atomic on one filesystem (both names are in the run's own folder) [tree b7b87bc9db55] (2026-11-16T20:26:01Z)
- (audit self) `self: read both sides of the race: the sleeper's open('kid.pid','w') creates the file before write() fills it, and the reader returned int(read()) as soon as the path existed; the sleeper now writes a temp name and renames, and the reader also waits until the file holds a number` → no findings [tree b7b87bc9db55] (2026-11-16T20:26:01Z)
## Log
- 2026-11-16T20:25:21Z created
- 2026-11-16T20:25:23Z focused
- 2026-11-16T20:25:23Z predicted from its closes: 18 min, 1 attempt(s)
- 2026-11-16T20:26:03Z done
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-2630 [FEATURE M, done, 3 steps] An Edit or Write that adds a top-level def, class or assignment its Python module already defines gets a note at once, naming the name …
- T-3417 [PERFORMANCE M, done, 1 steps] test_cli.AffectedPairs takes ~70 s idle and 200-520 s under load (four builders tonight… — lesson: none: a reviewed builder lane; i…
- T-1397 [FEATURE M, done, 1 steps] Intake offer: fm code prints one line when an indexed skill matches the request (name, lic — lesson: Stack cards name tools (cargo) mor…
- decision 2026-11-16: [costly] Parked T-4820 at a one-way, ambiguous step: test_cargo_disk.TheOldSharedFolder.test_tidy_lists_it_and_apply_removes_it (test_cargo_disk.py:…
## Regression test
none: the fix lives in the test module itself (its _sleeping helper and its sleeper text), so sampo task prove cannot revert the fix while keeping the test; PidFile pins it: an empty kid.pid present before the number is waited on (the old helper's int('') raised ValueError on exactly that file)
## Lessons
- a file another process writes must be written under a temporary name and renamed, and a reader polling for it must wait for its content, not its existence
## Files touched
- plugin/tests/test_run_sigterm.py
