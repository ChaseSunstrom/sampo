---
id: T-4753
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-15T20:58:48Z
updated: 2026-11-15T21:03:43Z
base: a7936e153fc2081a529ef42c5e7817058d745c53
base_tree: 364a73e653a5482e24c95a3512766b85fe0b6d17
predict_minutes: 24
predict_attempts: 1
plan0_at: 2026-11-15T20:58:53Z
plan0_scope: []
verified: strong
---
# macOS: test_leftover_procs expects a lowercase process name (CI run 43754556419)
## Raw request
> macOS: test_leftover_procs expects a lowercase process name (CI run 43754556419)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] the two assertions compare the process name without case — verify with `python3 plugin/tests/run.py test_leftover_procs`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] edit lines 451, 700, 701; run the module
## Resume here
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_leftover_procs` → exit 0 · Ran 7 tests in 7.0s (2 jobs, 8 at a time; slowest: HeldFolders 2s, RunSweeps 1s; cpu 5.3 s); 42 more green in the cache / OK [ran] [tree 95aed6703742] [world c30dcdb9a4] (2026-11-15T20:59:40Z)
- (ac 1) `python3 plugin/tests/run.py test_leftover_procs` → exit 0 · reused: the same command passed on this tree and world at 2026-11-15T20:59:40Z [ran] [tree 95aed6703742] [world c30dcdb9a4] (2026-11-15T20:59:48Z)
- (audit intent) `self: four assertions in one test module, read against the CI log lines` → the two macOS failures of test_leftover_procs in run 43754556419 compared a capitalised process name with lowercase [tree 95aed6703742] (2026-11-15T20:59:48Z)
- (audit edge) `self: four assertions in one test module, read against the CI log lines` → only the name's case is loosened; pid, counts and wording still asserted [tree 95aed6703742] (2026-11-15T20:59:48Z)
- (audit self) `self: four assertions in one test module, read against the CI log lines` → no findings [tree 95aed6703742] (2026-11-15T20:59:48Z)
## Log
- 2026-11-15T20:58:48Z created
- 2026-11-15T20:58:53Z focused
- 2026-11-15T20:58:53Z predicted from its closes: 24 min, 1 attempt(s)
- 2026-11-15T21:03:36Z done
- 2026-11-15T21:03:43Z committed 27a437641 (2 files)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4672 [FIX M, done, 1 steps] CI failed on this branch: run 43626489292 — lesson: A reader with one source for a machine fact needs its fallback tested where the source …
- research T-4720-review: Verdict:** changes needed. One cheap fix (finding 1) should land before merge. The rest do not block.
- T-2512 [FIX S, done, 3 steps] macOS: a shebang script named claude counts as Claude Code (fmbus._comm), so the lanes drill records its builder — lesson: macOS ps names a…
- decision 2026-11-04: Gen-4's Mission 8 spikes M-02's slice (sampo regen on Sampo's own leaf modules, the local 27B first, Haiku second) rather than M-26's kill test
- similar finished tasks took 1–3 steps
## Regression test
none: the red is CI run 43754556419 on macOS (process name Python against the tests' lowercase python); it cannot go red on Linux, where the name is already lowercase
## Lessons
- a test that asserts a process name must not assume the platform's spelling of it
## Files touched
- plugin/tests/test_leftover_procs.py
- CHANGELOG.md
