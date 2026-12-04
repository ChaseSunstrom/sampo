---
id: T-5519
type: FIX
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-22T02:36:26Z
updated: 2026-11-22T09:04:52Z
builder_model: haiku
base: 91d6c91699e50cc4dc1a9b07e3f2feea4774b8a8
base_tree: 0ab6f6078ba0d104f4f3b22bacfc5291b4bbeabd
predict_minutes: 30
predict_attempts: 1
plan0_at: 2026-11-22T02:56:53Z
plan0_scope: []
builder_returned: 2026-11-22T03:01:06Z
reviewed_tip: c68ad97b8e04d623ef2f3f5dadc4b9db21fe1597
accepted_at: 1795316475.5
lane_stop: merged 2026-11-22T08:00:13Z
verified: strong
---
# FIX: a builder's whole-module lease (lanes.py::*, cli.py::*) blocks every other builder…
## Raw request
> FIX: a builder's whole-module lease (lanes.py::*, cli.py::*) blocks every other builder from any function in the same 10k-line file: T-5516's builder held both, T-5498's builder stopped on an ANDON instead of fixing its own helpers. sampo lease take refuses or warns on a module-wide claim and asks for symbols (the brief's named functions), and an overlap check compares symbols, not files
## Interpretation
1. The user wants builders never to stop on each other's claims to a whole 10,000-line module: T-5516's builder took lanes.py::*, train.py::*, cli.py::* with sampo lease take, and the builders of T-5498 and T-5513 stopped on an ANDON (bus.py claim_overlaps matches any symbol when either side is '*'). Edits already lease the function they land in (bus.py:475); a manual take of a whole file is the only module-wide claim. Holders show by session (_who, bus.py:500), and every builder of one lead shares its session id, so the refusal names the lead, not the task. Done when a manual take of a whole file over 1,500 lines is refused with a request for symbols (the file's functions to name), --whole REASON overrides, and a holder is named by its task.
2. A narrower reading, only rename holders: rejected, the module-wide claim is the cause.
## Assumptions (confidence)
## Acceptance criteria
- [x] a whole-file take on a file over 1,500 lines is refused naming symbols; --whole REASON takes it — verify with `python3 plugin/tests/run.py test_bus -k whole_file`
- [x] a lease holder is named by its task in refusals and warnings — verify with `python3 plugin/tests/run.py test_bus -k holder_task`
## Non-goals
## Approach (options → choice → why)
1) cmd_lease take: a target with no ::symbol on a file over LEASE_WHOLE_MAX (1,500) lines is refused, 'name the functions: FILE::name (sampo outline FILE lists them)', unless --whole 'reason' (logged); the brief's pre-claim (lane-<id>, advisory, T-3283) is untouched; _who names 'task T-XXXX (session …)' when the lease has a task. Fails if a builder really needs a whole file (it passes --whole with a reason).
2) make '*' advisory everywhere: fails, a real file-wide edit (a rename across the module) loses its guard.
3) a line in fm-builder.md only: fails, the T-5516 builder already had a symbols rule (T-1068) and took modules anyway.
Choice 1 (85%): a refusal at the one call that makes module-wide claims, with the override named.
## Risks and rollback
## Execution prompt
## Steps
1. [x] tests in test_bus.py: big-file whole take refused, small file allowed, --whole takes it, _who names the task; see them fail
2. [x] LEASE_WHOLE_MAX check and --whole in cmd_lease and its parser; _who with the task
3. [x] run the criteria and test_bus narrowly
## Resume here
## Docs impact
none: the `--whole` flag documents itself in the verb's help text
## Verification evidence
- (step 3) `nice -n 10 python3 plugin/tests/run.py test_bus` → exit 0 · Ran 6 tests in 20.5s (3 jobs, 16 at a time; slowest: Approvals 4s, FailingMark 2s, OpenAIShape 0s; cpu 10.6 s; waited 6 s of 20 s wall for a slot (29%), 10 s summed over jobs); 43 more green in the cache / OK [ran] [tree 1931f22e3ca2] [world c30dcdb9a4] (2026-11-22T02:59:10Z)
- `nice -n 10 python3 plugin/tests/run.py test_bus -k whole_file` → ✗ exit 1 · run.py: no test matches test_bus with -k whole_file (start tree + this task's tests) [ran] [tree 1931f22e3ca2] [world c30dcdb9a4] (2026-11-22T02:59:23Z)
- `nice -n 10 python3 plugin/tests/run.py test_bus -k whole_file` → exit 0 · Ran 2 tests in 2.5s (2 jobs, 16 at a time; slowest: Lease.test_a_whole_file_take_on_a_big_file_is_refused_naming_symbols_and_whole_takes_it 1s, Lease.test_a_whole_file_take_on_a_small_or_missing_file_is_allowed 1s; cpu 1.7 s) / OK [ran] [tree 1931f22e3ca2] [world c30dcdb9a4] (2026-11-22T02:59:23Z)
- (ac 1) `python3 plugin/tests/run.py test_bus -k whole_file` → exit 0 · Ran 2 tests in 2.8s (2 jobs, 16 at a time; slowest: Lease.test_a_whole_file_take_on_a_big_file_is_refused_naming_symbols_and_whole_takes_it 1s, Lease.test_a_whole_file_take_on_a_small_or_missing_file_is_allowed 1s; cpu 1.6 s) / OK [ran] [tree 1931f22e3ca2] [world c30dcdb9a4] (2026-11-22T02:59:30Z)
- (ac 2) `python3 plugin/tests/run.py test_bus -k holder_task` → ✗ exit 1 · run.py: no test matches test_bus with -k holder_task [ran] [tree 1931f22e3ca2] [world c30dcdb9a4] (2026-11-22T02:59:32Z)
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_bus -k holder_task` → ✗ exit 1 · run.py: no test matches test_bus with -k holder_task [ran] [tree 1931f22e3ca2] [world c30dcdb9a4] (2026-11-22T02:59:35Z)
- (step 2) `nice -n 10 python3 plugin/tests/run.py test_bus -k whole_file` → exit 0 · Ran 2 tests in 3.2s (2 jobs, 16 at a time; slowest: Lease.test_a_whole_file_take_on_a_big_file_is_refused_naming_symbols_and_whole_takes_it 1s, Lease.test_a_whole_file_take_on_a_small_or_missing_file_is_allowed 1s; cpu 1.7 s) / OK [ran] [tree 1931f22e3ca2] [world c30dcdb9a4] (2026-11-22T02:59:39Z)
- (ac 2) `python3 plugin/tests/run.py test_bus -k holder_task` → exit 0 · Ran 1 tests in 2.3s (1 jobs, 16 at a time; slowest: Lease 1s; cpu 1.3 s) / OK [ran] [tree 96a3a0d7c0ac] [world c30dcdb9a4] (2026-11-22T02:59:49Z)
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_bus -k holder_task` → exit 0 · Ran 1 tests in 2.3s (1 jobs, 16 at a time; slowest: Lease 1s; cpu 1.3 s) / OK [ran] [tree 96a3a0d7c0ac] [world c30dcdb9a4] (2026-11-22T02:59:52Z)
- (step 3) `nice -n 10 python3 plugin/tests/run.py test_bus` → exit 0 · Ran 5 tests in 11.6s (2 jobs, 16 at a time; slowest: Approvals 4s, OpenAIShape 0s; cpu 6.6 s); 45 more green in the cache / OK [ran] [tree 12015e564c4c] [world c30dcdb9a4] (2026-11-22T03:01:03Z)
- (audit adversary) `lead read the full diff of 5f43d80e4 and c68ad97b8` → one finding (an explicit FILE::* skipped the refusal) fixed in c68ad97b8 with a test; none left [tree 12015e564c4c] (2026-11-22T03:01:14Z)
- (audit edge) `lead traced missing, small, non-Python and ::* targets` → missing and small files take as before; ::* refused; --whole with an empty reason refused [tree 12015e564c4c] (2026-11-22T03:01:14Z)
- (ac 1) `python3 plugin/tests/run.py test_bus -k whole_file` → exit 0 · Ran 3 tests in 4.8s (3 jobs, 16 at a time; slowest: Lease.test_an_explicit_star_symbol_on_a_big_file_is_a_whole_file_take_too 1s, Lease.test_a_whole_file_take_on_a_big_file_is_refused_naming_symbols_and_whole_takes_it 1s, Lease.test_a_whole_file_take_on_a_small_or_missing_file_is_allowed 1s; cpu 2.1 s) / OK [ran] [tree 53c8a5a02287] [world c30dcdb9a4] (2026-11-22T09:04:21Z)
- (ac 2) `python3 plugin/tests/run.py test_bus -k holder_task` → exit 0 · Ran 1 tests in 2.8s (1 jobs, 16 at a time; slowest: Lease 1s; cpu 1.4 s) / OK [ran] [tree 53c8a5a02287] [world c30dcdb9a4] (2026-11-22T09:04:21Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c68ad97b8)` → as recorded before the merge, after lane tip c68ad97b8 [tree 53c8a5a02287] (2026-11-22T09:04:21Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c68ad97b8)` → as recorded before the merge, after lane tip c68ad97b8 [tree 53c8a5a02287] (2026-11-22T09:04:21Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c68ad97b8)` → as recorded before the merge, after lane tip c68ad97b8 [tree 53c8a5a02287] (2026-11-22T09:04:21Z)
## Log
- 2026-11-22T02:36:26Z created
- 2026-11-22T02:42:07Z seen twice in one hour: T-5516's builder held lanes.py::*, train.py::*, cli.py::* and both T-5498's and T-5513's builders stopped on an ANDON; also, leases are owned by session id, so every builder of one lead session shows as the same holder (key them by task)
- 2026-11-22T02:53:57Z set tier=S
- 2026-11-22T02:54:02Z planned: it has criteria and steps
- 2026-11-22T02:54:03Z plan: files it changes: plugin/lib/sampo/bus.py, plugin/lib/sampo/cli.py, plugin/tests/test_bus.py
- 2026-11-22T02:56:18Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5519.builder.md
- 2026-11-22T02:56:53Z focused
- 2026-11-22T02:56:53Z predicted from its closes: 30 min, 1 attempt(s)
- 2026-11-22T03:00:01Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-22T08:00:13Z merged worktree-agent-a3f00a59bdc511960 in merge train
- 2026-11-22T08:06:34Z land: close refused: T-5519 not finished, nothing ran: 1 thing missing; self docs: MASTER.md lacks fm pulse; MASTER.md doesn't name the module pulse; its lane is kept @ 60202c36bb07 c68ad97b8 eb8fbd5683e8
- 2026-11-22T09:04:31Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T09:04:38Z done
- 2026-11-22T09:04:38Z land: close commit pending
- 2026-11-22T09:04:50Z committed 189f8e34c (1 file)
- 2026-11-22T09:04:52Z land: close committed
- 2026-11-22T09:04:52Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a3f00a59bdc511960
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3283 [FIX S, done, 2 steps] A builder's lease take isn't refused by another lane's brief pre-claim (advisory since T-1138 for edits, still refusing in fm lease take) —…
- T-3948 [FIX S, done, 2 steps] Bare lease drop names the symbol the edit leased, not an inner helper — lesson: A claim key must name the unit a person would call the work…
- T-5506 [FIX M, planned, 3 steps] Trunk is red in five places, which makes every lane's run noisy and starts bisects:…
- decision 2026-11-17: JARVIS box synced from the T-4910 lane (trunk 47e01ca53 merged with T-4910's README rules) on the user's 'update sampo on the jarvis machine and hav…
- similar finished tasks took 2–2 steps
## Close fields
CHANGELOG: `sampo lease take` refuses a whole-file claim on a file over 1,500 lines and asks for FILE::function names (`--whole REASON` overrides, logged), and a lease holder is named by its task in refusals and warnings (T-5519).
TITLE: A whole-file lease on a big file names symbols; holders are named by task (T-5519)
LESSON: A guard against module-wide claims belongs at the call that makes them, with a named override, not in a rule line builders can ignore.
NUMBERS: none: a behaviour guard, no metric moved
DOCS: none: the `--whole` flag documents itself in the verb's help text
WHY-NOT-CAUGHT: none: the T-1068 symbols rule was advice only, and no test or hook compared a take's size against the file.
## Measurements
none: a behaviour guard, no metric moved
## Why not caught
none: the T-1068 symbols rule was advice only, and no test or hook compared a take's size against the file.
## Lessons
- A guard against module-wide claims belongs at the call that makes them, with a named override, not in a rule line builders can ignore.
## Plan gaps
- failed first: step 1 tests in test_bus.py: big-file whole take refused, small file allowed, --whole takes it, _who names…
## Files touched
- plugin/tests/test_bus.py
- plugin/lib/sampo/bus.py
- plugin/lib/sampo/cli.py
