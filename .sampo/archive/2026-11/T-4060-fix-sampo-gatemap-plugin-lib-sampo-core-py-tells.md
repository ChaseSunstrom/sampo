---
id: T-4060
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/gatemap.py, plugin/tests/test_gatemap.py, CHANGELOG.md]
depends_on: []
source: discovered
created: 2026-11-09T09:38:23Z
updated: 2026-11-11T08:56:34Z
base: c57f7287162d3cdc245e100d33b4f88115e76cd2
base_tree: 0769777e2bdb15f25ab4e1bfd5c2385821e55893
predict_minutes: 20
predict_attempts: 1
plan0_at: 2026-11-09T09:50:46Z
plan0_scope: [plugin/lib/sampo/gatemap.py, plugin/tests/test_gatemap.py, CHANGELOG.md]
verified: strong
---
# FIX: sampo gatemap plugin/lib/sampo/core.py tells an edit to an existing module to 'add…
## Raw request
> FIX: sampo gatemap plugin/lib/sampo/core.py tells an edit to an existing module to 'add the fm shim, a MASTER.md bullet and a docs/map line for plugin/lib/sampo/core.py' at 100%: the new-module companions fix is offered for a module that already has all three (found auditing T-3278)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] sampo gatemap on an existing module names no docs gate; a module added since the fork from the main checkout's branch still does — verify with `python3 plugin/tests/run.py test_gatemap`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] red: test_gatemap: with a stale local main, an existing module is not new
2. [x] fix: gatemap._base is the merge-base with the main checkout's HEAD
## Resume here
## Docs impact
none: the gate rules are unchanged, only the base they read
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_gatemap` → exit 0 · Ran 0 tests in 2.2s (0 jobs, 16 at a time; slowest: ; cpu 2.0 s); 11 more green in the cache / OK [ran] [tree 82ac9d2e48cd] [world 3c28630d6b] (2026-11-09T09:55:27Z)
- (step 2) `python3 plugin/tests/run.py test_gatemap` → exit 0 · Ran 0 tests in 2.2s (0 jobs, 16 at a time; slowest: ; cpu 1.9 s); 11 more green in the cache / OK [ran] [tree 82ac9d2e48cd] [world 3c28630d6b] (2026-11-09T09:55:30Z)
- (ac 1) `python3 plugin/tests/run.py test_gatemap` → exit 0 · Ran 0 tests in 2.1s (0 jobs, 16 at a time; slowest: ; cpu 1.9 s); 11 more green in the cache / OK [ran] [tree 82ac9d2e48cd] [world 3c28630d6b] (2026-11-09T09:55:33Z)
- `python3 plugin/tests/run.py test_gatemap` → ✗ exit 1 · Ran 11 tests in 14.6s (1 jobs, 16 at a time; slowest: Gatemap 1s; cpu 5.2 s) / FAILED (1 classes: test_gatemap.Gatemap) (start tree + this task's tests) [ran] [tree 82ac9d2e48cd] [world 3c28630d6b] (2026-11-09T09:55:51Z)
- `python3 plugin/tests/run.py test_gatemap` → exit 0 · Ran 0 tests in 2.2s (0 jobs, 16 at a time; slowest: ; cpu 1.9 s); 11 more green in the cache / OK [ran] [tree 82ac9d2e48cd] [world 3c28630d6b] (2026-11-09T09:55:51Z)
- (ac 1) `python3 plugin/tests/run.py test_gatemap` → exit 0 · reused: the same command passed on this tree and world at 2026-11-09T09:55:51Z [ran] [tree 82ac9d2e48cd] [world 3c28630d6b] (2026-11-09T09:55:55Z)
- (audit edge) `self: read the diff: gatemap._base takes every merge-base of HEAD with origin/main, main, origin/master, master and (from a lane) the main checkout's HEAD, and keeps the closest (fewest commits to HEAD); _new_since gets a 10 s timeout and reads a timed-out (124) or missing git (127) as not new; ran sampo gatemap plugin/lib/sampo/core.py from the lane: changelog, tests, timing, no docs` → no main of any kind and no lane: HEAD as before; a lane that merged build: the main checkout's HEAD is the closest base, so build's new modules aren't the lane's; a module committed on a work branch past the fork still owes its docs (test_a_module_committed_on_the_branch_still_owes_its_docs and the new test) [tree 82ac9d2e48cd] (2026-11-09T09:55:55Z)
- (audit self) `self: read the diff: gatemap._base takes every merge-base of HEAD with origin/main, main, origin/master, master and (from a lane) the main checkout's HEAD, and keeps the closest (fewest commits to HEAD); _new_since gets a 10 s timeout and reads a timed-out (124) or missing git (127) as not new; ran sampo gatemap plugin/lib/sampo/core.py from the lane: changelog, tests, timing, no docs` → no findings [tree 82ac9d2e48cd] (2026-11-09T09:55:55Z)
## Log
- 2026-11-09T09:38:23Z created
- 2026-11-09T09:46:26Z diagnosis: gatemap._base takes merge-base(HEAD, main) and this checkout's local main is stale (e7451a5e, before plugin/lib/sampo/ existed; ship pushes build to origin/main without moving it), so every module under plugin/lib/sampo/ reads as new; the base should be the fork point from the main checkout's HEAD (the integration branch), as c.lane_base does for tests
- 2026-11-09T09:46:27Z planned: it has criteria and steps
- 2026-11-09T09:46:28Z set status=planned, scope=['plugin/lib/sampo/gatemap.py', 'plugin/tests/test_gatemap.py', 'CHANGELOG.md']
- 2026-11-09T09:47:35Z lane: ~/.claude/foreman.lanes/T-4060 on foreman/T-4060
- 2026-11-09T09:50:46Z focused
- 2026-11-09T09:50:46Z predicted from its closes: 20 min, 1 attempt(s)
- 2026-11-09T10:01:57Z done
- 2026-11-09T10:02:01Z committed a9cb2e170 (1 file)
- 2026-11-11T08:56:34Z lane removed: ~/.claude/foreman.lanes/T-4060
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-2915 [FEATURE M, done, 4 steps] MASTER.md opens whole in one Read: each over-long section moves to docs/map shards, MASTER.md keeps a one-line-per-entry index with lin…
- T-2748 [CLEAN M, done, 4 steps] Internals become Sampo (T-2742 step 4): plugin/lib/fmX.py moves to the package plugin/lib/sampo/ under the decided map, each old fmX.py s…
- T-3278 [FEATURE M, done, 3 steps] Moon C-010008: sampo gatemap FILES predicts which gates a self-change will hit, from past refusals, with the smallest fix — lesson: ref…
- decision 2026-11-05: [cites: research T-2879-probe] T-2879: rename the plugins inside the existing 'foreman' marketplace with a renames map (foreman→sampo, foreman-ui→sa…
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx, plugin/tests/test_gatemap.py
## Close fields
CHANGELOG: `sampo gatemap` measures a change from its closest fork point (local or remote main, or the main checkout's branch), so an edit to an existing module no longer owes a new module's shim, MASTER bullet and map line when the local main is stale (T-4060)
TITLE: gatemap's new-module rule reads the right base (T-4060)
LESSON: a local main is not the integration branch where the work branch ships straight to the remote
NUMBERS: the local main here sat at e7451a5e, before plugin/lib/sampo/ existed: every one of its modules read as new; after, sampo gatemap plugin/lib/sampo/core.py names no docs gate
DOCS: none: the gate rules are unchanged, only the base they read
## Measurements
the local main here sat at e7451a5e, before plugin/lib/sampo/ existed: every one of its modules read as new; after, sampo gatemap plugin/lib/sampo/core.py names no docs gate
## Why not caught
test_gatemap's base was always a fresh local main; nothing modelled a clone whose main stays put while ship pushes the work branch; the new test does
## Lessons
- a local main is not the integration branch where the work branch ships straight to the remote
## Files touched
- plugin/lib/sampo/gatemap.py
- plugin/tests/test_gatemap.py
