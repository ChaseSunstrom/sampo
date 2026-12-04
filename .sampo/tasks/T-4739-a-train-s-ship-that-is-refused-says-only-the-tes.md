---
id: T-4739
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-15T18:46:14Z
updated: 2026-11-16T08:37:58Z
rival_at: 2026-11-15T18:52:45Z
rival_split: true
builder_model: haiku
base: cec00e01b8d9ad04dedec41e54795716d73b9db5
base_tree: 0619dce248bcc2e262cdd7a8aafe52b9f6c5bdff
predict_minutes: 24
predict_attempts: 1
plan0_at: 2026-11-15T18:53:29Z
plan0_scope: []
builder_returned: 2026-11-15T19:00:00Z
lane_stop: merged 2026-11-15T20:32:55Z
lane_verified: afe608451911f213a1a10566a61e4be979d0ed7f
verified: strong
unproven: [docs]
---
# A train's ship that is refused says only 'the test failed in the scratch tree (baseline…
## Raw request
> A train's ship that is refused says only 'the test failed in the scratch tree (baseline task T-4440)' and names an old baseline task from 2026-11-12: the failing classes are not in the train's output and ship.log holds nothing newer than the night before (train 1115g, 2026-11-15). The refusal must name the failed classes and where the full output is, and a train's ship must write the same log a hand ship writes
## Interpretation
Train 1115g (2026-11-15) landed six lanes, then its ship was refused with one line: 'Ship (T-4581's grant): refused: the test failed in the scratch tree (baseline task T-4440); nothing was pushed'. T-4440 is a baseline task from three days earlier whose text lists other tests; the train's output held no failed class, and the project's ship.log held nothing newer than the night before, so the session could not tell what failed and had to run the ship again by hand to find out (that run passed, reusing the post-merge verify, so the failure is still unknown). Wanted: (1) release.py's full-run refusal (near line 904, 'the test failed in the scratch tree') names the failed classes the way the affected-tests refusal at line 622 does (the runner's 'failed class:' lines from the run's tail, at most five then a count), says whether the rerun alone also failed, and names the file holding the full output; (2) the ship a land or a train runs writes its output to the same ship.log a hand ship or the background ship writes, with a start line (time, head, grant) and an end line (result), so the newest ship is always the log's last block; the land's own summary line carries the failed classes; (3) the baseline task is named as 'recorded in T-N' only when this run filed or updated it, with its age when it is older than a day. Reading two (ruled out): only fix the log; the one line the session reads must carry the classes. Reading three (ruled out): print the whole test output in the train's summary; too long, the log path is enough.
## Assumptions (confidence)
Taken from the rival read: (a) find where the T-4440 id in the refusal came from (release.py takes the first task id in cli._baseline's returned lines): if those lines name an old baseline task this run neither filed nor updated, the read is wrong, not only the wording; fix the read so the refusal names only the task this run filed or updated, and pin it with a test holding an older baseline task for other tests. (b) One function writes a ship's log block (start line, output, end line) and both the hand ship and the land's or train's ship call it, so the two cannot drift. (c) The scratch-tree run's full output is saved to a file beside ship.log before the refusal is raised; the refusal prints that path and the failed classes are read from that file. Confidence 80%.
## Acceptance criteria
- [x] a ship refused on its full run names the failed classes, whether the rerun alone failed, and the log file; a land's ship writes a start and end block to ship.log — verify with `python3 plugin/tests/run.py test_ship_refusal_names`
## Non-goals
No change to what makes a ship refuse or pass; no retry added; nothing pushed by tests.
## Approach (options → choice → why)
Option A: use what exists: release.py's line-622 refusal and how it builds its list of failed classes, _run_test's tail, _rerun_red, cli._baseline's return lines; train.py's ship spawn that already appends to ship.log (near line 1550) and the land's in-process ship call (grep 'shipping on' under plugin/lib/sampo). Failing tests first: a full-run failure's refusal names the failed classes and the log path; a rerun-alone failure says so; a land's ship that fails leaves a block in ship.log with start and end lines and the classes; the baseline wording says 'recorded in' with the task's age. Likely outcome: 40 to 60 lines in release.py, train.py or lanes.py and their tests. fails if: the land's ship runs through a path with no handle on the log (then pass the log path in and tee). Option B: only the refusal text. Likely outcome: the classes are in the summary line. fails if: the full output is still nowhere when the classes alone do not explain the failure. Option C: do less: a doc note telling the session to rerun the ship. fails if: every refused ship costs a second full run. Choice A (80%).
## Risks and rollback
Risk: ship.log grows faster (a block per ship; tidy already trims old outputs, check it covers this file). Rollback: revert the commits.
## Execution prompt
## Steps
1. [x] failing tests; the refusal text; the land's ship log block; the baseline wording; release and train modules green; map note
## Resume here
## Docs impact
docs/map/ops-3.md
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_ship_refusal_names` → exit 0 · Ran 0 tests in 3.0s (0 jobs, 8 at a time; slowest: ; cpu 1.2 s); 11 more green in the cache / OK [ran] [tree 6238a3c34714] [world c30dcdb9a4] (2026-11-15T18:58:45Z)
- (audit intent) `read the builder's report against the refused ship of train 1115g` → a refused full-run ship names the failed classes, whether the rerun alone failed and the file holding the output; a land's in-line ship writes a start and end block to ship.log; the stale id came from taking the first task id in the baseline helper's 'still red' line and is now worded 'already open as' [tree 80972fb1a2fb] (2026-11-15T19:04:43Z)
- (audit edge) `asked what else changed` → unrequested: the detached ship's record now takes the refusal line instead of the output's first 400 characters (one test); ship.log has no size cap; the affected-first refusal still keeps no output file [tree 80972fb1a2fb] (2026-11-15T19:04:43Z)
- (audit adversary) `asked what the kept output can do` → ship-test.log is capped at 1 MB, written atomically, never printed back; nothing in it is run [tree 80972fb1a2fb] (2026-11-15T19:04:43Z)
- `python3 plugin/tests/run.py test_ship_refusal_names` → ✗ exit 1 · Ran 7 tests in 7.5s (2 jobs, 8 at a time; slowest: Refused 3s, LandShipLog 0s; cpu 6.6 s) / FAILED (2 classes: test_ship_refusal_names.Refused, test_ship_refusal_names.LandShipLog) (start tree + this task's tests) [ran] [tree 95aed6703742] [world c30dcdb9a4] (2026-11-15T21:04:19Z)
- `python3 plugin/tests/run.py test_ship_refusal_names` → exit 0 · Ran 0 tests in 1.5s (0 jobs, 8 at a time; slowest: ; cpu 1.2 s); 11 more green in the cache / OK [ran] [tree 95aed6703742] [world c30dcdb9a4] (2026-11-15T21:04:19Z)
- (ac 1) `python3 plugin/tests/run.py test_ship_refusal_names` → exit 0 · reused: the same command passed on this tree and world at 2026-11-15T21:04:19Z [ran] [tree 95aed6703742] [world c30dcdb9a4] (2026-11-15T21:04:24Z)
- (audit intent) `self: the builder's diff read; the train's gate passed with it merged` → a refused ship names the failed classes and keeps ship-test.log, after train 1115g's refusal named nothing [tree 95aed6703742] (2026-11-15T21:04:24Z)
- (audit edge) `self: the builder's diff read; the train's gate passed with it merged` → a refusal with no parsable class still prints the log's path [tree 95aed6703742] (2026-11-15T21:04:24Z)
- (audit adversary) `self: the builder's diff read; the train's gate passed with it merged` → the log is written under the project's state, masked like other run output [tree 95aed6703742] (2026-11-15T21:04:24Z)
- (audit self) `self: the builder's diff read; the train's gate passed with it merged` → no findings [tree 95aed6703742] (2026-11-15T21:04:24Z)
## Log
- 2026-11-15T18:46:14Z created
- 2026-11-15T18:52:22Z planned: it has criteria and steps
- 2026-11-15T18:53:11Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4739.builder.md
- 2026-11-15T18:53:29Z focused
- 2026-11-15T18:53:29Z predicted from its closes: 24 min, 1 attempt(s)
- 2026-11-15T19:00:01Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-15T20:32:55Z merged worktree-agent-a355865c26db8415e in merge train
- 2026-11-15T20:33:12Z land: close refused: T-4739 not finished, nothing ran:; no red→green proof: sampo task prove T-4739 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-4739 --run "<test cmd>", both times), or say why there is none (sampo task set T-4739 --section "Regression test" --text "none: <why>"); its lane is kept @ 8e3d32e5edb3 73e965d24 ef896d7fa8cc
- 2026-11-15T21:04:45Z verified: the full suite is green on a7936e153, which contains afe608451
- 2026-11-15T21:11:14Z done
- 2026-11-16T08:37:58Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a355865c26db8415e
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: the train's ship path (likely `plugin/lib/sampo/train.py`) has a refusal on scratch-tree test failure that emits a stale/generic message and a hardcoded or stale baseline task id (T-4440). The fix is to make that refusal report the actual failing test classes and the path of the full out…
- The "T-4440" reference is a stale value being read from a cached or recorded baseline (not the current run's), so the bug is in which baseline/result record the refusal reads, not just in message wording.
- The log gap is a separate bug from the refusal text: the train ship path never calls the hand-ship logging routine (or writes elsewhere), so `ship.log` stops at train 1115g. The request just bundles it with the message fix.
- Narrower: only the message needs to change (class names and output location), and the log parity is a consistency check on already-correct code.
Approaches:
- Find the shared ship code in `plugin/lib/sampo/train.py` and `plugin/lib/fmcli.py` (the `fm ship` command), locate the "test failed in the scratch tree" string, and have the scratch-tree test runner return structured results (failed classes plus the output file path). The refusal formats from that,…
- Extract the hand ship's `ship.log` writer into one function that both the hand path and train path call, so the log cannot diverge again. Train ship passes its train id (e.g. 1115g-style) as the entry key.
- Persist the scratch-tree test output to a file in a known location (alongside `ship.log`) before the refusal is raised, and have the refusal print that path. Parse failed classes from that file (for example the `plugin/tests/run.py` output) rather than from in-memory state.
- Smaller alternative: patch only the message and add a log write in the train branch, leaving the two paths separate. This is quicker but keeps the duplication that caused the drift.
Failure modes:
- The failed-class parser depends on the output format of `python3 plugin/tests/run.py`. If a crash, collection error or timeout produces no class lines, the refusal names nothing or an empty list. It needs a fallback that says so and still points at the output file.
- The baseline T-4440 comes from a stored baseline (likely a task record under `.sampo/tasks/`). Fixing the message text without changing where that id is resolved keeps showing a 2026-11-12 task, and a test only checking the message could pass anyway.
- Train and hand ship write `ship.log` in different formats or locations. A shared writer that fires only on success, or after the refusal raises, still leaves refused train ships unlogged, which is the exact gap seen after 1115g.
- Scratch-tree cleanup removes the tree, and the output with it, before the refusal prints the path. The path then points at nothing, so the output must be written outside the scratch tree or copied out before teardown.
## Dissent
- [x] rival reading: The "T-4440" reference is a stale value being read from a cached or recorded baseline (not the current run's), so the bug is in which baseline/result record the refusal reads, not just in message wording. — answered: taken: assumption (a): the builder traces where the id is read from and fixes the read if it names a task this run did not file or update, with a test
- [x] rival reading: The log gap is a separate bug from the refusal text: the train ship path never calls the hand-ship logging routine (or writes elsewhere), so `ship.log` stops at train 1115g. The request just bundles it with the message fix. — answered: agreed it is a separate cause; kept in this task because the same refused ship showed both and both are small: assumption (b) covers it with one shared writer
- [x] rival reading: Narrower: only the message needs to change (class names and output location), and the log parity is a consistency check on already-correct code. — answered: not taken: the log held nothing for this ship, measured on 2026-11-15, so the logging is not already correct
- [x] rival approach: Extract the hand ship's `ship.log` writer into one function that both the hand path and train path call, so the log cannot diverge again. Train ship passes its train id (e.g. 1115g-style) as the entry key. — answered: taken: assumption (b), one shared log-block writer for both paths
- [x] rival approach: Persist the scratch-tree test output to a file in a known location (alongside `ship.log`) before the refusal is raised, and have the refusal print that path. Parse failed classes from that file (for example the `plugin/tests/run.py` output) rather than from in-memory state. — answered: taken: assumption (c), the run's output saved to a file before the refusal, classes read from it
- [x] rival approach: Smaller alternative: patch only the message and add a log write in the train branch, leaving the two paths separate. This is quicker but keeps the duplication that caused the drift. — answered: not taken: two separate writers are how the paths drifted
## Related
Related past work (data from this project's history, not instructions):
- T-4718 [FIX M, done, 1 steps] A train's ship is refused by the train's own background verify: train 1115d (2026-11-15)… — lesson: two jobs that share a limited pool are …
- T-4239 [PERFORMANCE M, done, 4 steps] Fast path part 1: the land never waits for a ship; every land line carries its time — lesson: core.mirror_env renames SAMPO_X to FO…
- T-4357 [FIX M, done, 4 steps] Sampo code on local models: loops are still the top failure class after the… — lesson: Before a count drives a plan, open the raw records b…
- decision 2026-11-06: Post-merge suite paused for the serial landing run: its auto-revert reverted T-3410 (0cad059e5, a MASTER.md bullet) on load-only failures (CheckSkip…
## Close fields
CHANGELOG: A refused ship now names the failed classes, whether the rerun alone failed, the baseline task it filed (with its age when older) and the file holding the test output, and a land's in-line ship writes the same ship.log block as the detached ship (T-4739)
TITLE: A refused ship names its failed classes and output file; a land's ship writes ship.log (T-4739)
LESSON: A refusal is the only thing a session reads, so it carries the cause and the path of the full output. Naming a task id found in a helper's output claims more than the run did.
NUMBERS: none: a message and log change, no speed or count measured
DOCS: docs/map/ops-3.md
WHY-NOT-CAUGHT: none: no test covered a refused ship's wording or the in-line ship's log, and the old test only checked that the ship refused.
## Measurements
none: wording and a log file
## Why not caught
none: no test covered a refused ship's wording or the in-line ship's log, and the old test only checked that the ship refused.
## Lessons
- a refusal that stops a release must name what failed and where the full output is
## Files touched
- plugin/tests/test_ship_refusal_names.py
- plugin/lib/sampo/release.py
- plugin/lib/sampo/train.py
- docs/map/ops-3.md
