---
id: T-4343
type: PERFORMANCE
tier: M
status: dropped
priority: normal
scope: [plugin/lib/sampo/hooks.py, plugin/tests/test_guard_latency.py]
depends_on: []
source: self
created: 2026-11-11T17:24:03Z
updated: 2026-12-03T17:09:05Z
rival_at: 2026-12-02T08:29:59Z
rival_split: true
lane: ~/.claude/foreman.lanes/T-4343
lane_branch: foreman/T-4343
base: 4ced5e57a0d0582115b6685f6a2b469c30f8ba0f
base_tree: 3487c7d70595d7c6f28f646337b59f4139863574
lane_born: 2026-12-02T08:31:56Z
predict_minutes: 32
predict_attempts: 1
plan0_at: 2026-12-02T08:32:08Z
plan0_scope: [plugin/lib/sampo/hooks.py, plugin/tests/test_guard_latency.py]
lane_started: 2026-12-02T08:32:16Z
builder_model: haiku
paused_tree: ff652188664ff58f1928787e41eb01512be0e9b6
run_kept: ~/.claude/foreman.lanes/T-4343
parked_tip: 4ced5e57a0d0582115b6685f6a2b469c30f8ba0f
parked_for: T-10108
dropped_as: mistake
---
# PERF: the PreToolUse Bash hook timed out on a 600-character one-line loop (23 task ids,…
## Raw request
> PERF: the PreToolUse Bash hook timed out on a 600-character one-line loop (23 task ids, sampo task show and git merge-base per id) at load 23 on 16 CPUs, and the harness blocked the command ('[command hook]: timed out; blocking because onFailure is block', 2026-11-11 11:25). The same lines from a script file ran at once. Done when the hook's time on that command is measured at high load (which read is slow: the per-id expansion, the tree-write analysis, the run-queue sample?), the slow part is bounded or cached, and a hook that nears its timeout answers with what it could not check instead of dying silently.
## Interpretation
Reading 1 (chosen): a one-line Bash loop naming 23 task ids (sampo task show per id, plus git merge-base per id) runs past the PreToolUse deadline HOOK_DEADLINE_S = 3.5 (plugin/lib/sampo/hooks.py:308) at load 23 on 16 CPUs, and the harness blocks it; the same lines from a script file run at once. So the guard's cost for many ids must be bounded so the call is decided inside the deadline. Reading 2 (ruled out): raise HOOK_DEADLINE_S. Ruled out because it moves the block without cutting the cost, and the harness kills a hook at its own 5 s limit (hooks.py:308 counts the deadline from the process's birth, inside that kill). Grounding: on trunk, plugin/lib/fmguard.py:9767-9792 reads an id list with a regex only (_ID_PRINTS, _ID_LIST), with no per-id git or sampo call; the per-id git merge-base is core.py:1931 (task_base, reached via _task_start or lane_base); the one hook-path caller of task_base is hooks.py:5896, which is the active task only. So the per-id cost is not located yet, and step 2 measures it. The task text names plugin/lib/sampo/fmguard.py, which does not exist; the guard is plugin/lib/fmguard.py, so the builder adds that file to the task scope.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a command naming 23 task ids is decided inside HOOK_DEADLINE_S of CPU time (class ManyIds, added to plugin/tests/test_guard_latency.py) — verify with `python3 plugin/tests/run.py test_guard_latency -k ManyIds`
- [ ] a command naming one id is decided as before (existing class Latency) — verify with `python3 plugin/tests/run.py test_guard_latency -k Latency`
## Non-goals
## Approach (options → choice → why)
1. use-what-exists: keep the deadline's give-way. Optional parts past HOOK_DEADLINE_S name what they could not check (hooks.py:286-292 ran_out, hooks.py:356 the named part) and the guard still answers. Likely outcome: the call is answered in time with the skipped parts named. Fails if: the slow part is a required check that cannot be skipped, so the time stays over. 2. memoize per call: a memo for the task loads and task_base answers inside one guard check, cleared per call, modelled on _INDEX_MEMO (fmguard.py:3925) and the active-task memo (hooks.py:137). Likely outcome: 23 ids cost one tasks-folder scan and one merge-base per distinct base. Fails if: the per-id cost is in the regex or the lane-folder read, not the lookups, which step 2 would show. 3. do-less: measure only, and cap the ids a command may name (refuse above N with a script hint). Likely outcome: the block moves to N+1 ids and the guard's contract changes for legitimate reads. Rejected. Choice 2 (60%): the task names the per-id expansion as the suspect and a per-call memo cannot change a verdict; option 1 is the backstop for whatever the memo cannot cut.
## Risks and rollback
A memo that outlives one call could go stale; keep it per call. Rollback: remove the memo.
Blast radius (sampo graph blast): co-changes plugin/tests/test_hooks.py, plugin/tests/test_lanes.py, plugin/lib/sampo/core.py, plugin/tests/test_cost.py, plugin/lib/sampo/lanes.py; past FIXes T-6441, T-6668, T-6689, T-6705, T-6706.
## Execution prompt
## Steps
1. [x] Red first: in plugin/tests/test_guard_latency.py add class ManyIds(GuardCase) with one 600-character line of 23 task ids, each with a sampo task show and a git merge-base. Assert two things: the CPU time of one check is under HOOK_DEADLINE_S, and the count of child process spawns in that check is O(distinct bases), not O(ids). Count spawns by wrapping subprocess.run in the test. Run it now; it must fail on the spawn count, since CPU alone may pass on this machine.
2. [ ] Measure before editing: time the same line through the guard with the stage marks hooks.py logs (STAGES, hooks.py:362-404; a call over SLOW_HOOK_MS=1000 logs its stages). Record which stage holds the time (lookups, lane folder read, or the regex) in the task log.  <- CURRENT
3. [ ] In plugin/lib/fmguard.py add a memo cleared at the start of each check, keyed by the task id and by (base, HEAD) for merge-base, so repeated ids cost one read. If the measured slow stage is not the lookups, change that stage instead and say so in the commit.
4. [ ] Give-way: if a check is still past HOOK_DEADLINE_S, the optional part that ran out answers with the names of what it could not check (hooks.py:286-292, 356); the guard verdict itself is never skipped. Add an edge case to ManyIds: an id that does not exist is still refused.
5. [ ] Run test_guard_latency -k ManyIds and -k Latency, then sampo check --affected on the touched files.
## Resume here
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_guard_latency -k ManyIds` → exit 0 · Ran 2 tests in 14.9s (1 jobs, 14 at a time; slowest: ManyIds 0s; cpu 1.4 s; waited 12 s of 15 s wall for a slot (83%), 12 s summed over jobs) / OK [ran] [tree ff652188664f] [world c30dcdb9a4] (2026-12-02T08:36:23Z)
## Log
- 2026-11-11T17:24:03Z created
- 2026-12-01T03:51:52Z set scope=['plugin/lib/sampo/hooks.py', 'plugin/tests/test_guard_latency.py']
- 2026-12-02T08:31:56Z lane: ~/.claude/foreman.lanes/T-4343 on foreman/T-4343
- 2026-12-02T08:32:08Z focused
- 2026-12-02T08:32:08Z predicted from its closes: 32 min, 1 attempt(s)
- 2026-12-02T08:32:31Z focused
- 2026-12-02T08:36:32Z blocked: Premise not reproduced: the 600-char 23-id loop is decided in 0.02-0.06 s CPU with 0-2 child spawns in-process, and the real hook (hooks/hook) answers it in 0.16-0.46 s wall at load 45-60 with 1 git spawn. No per-id spawn exists to bound, so the red-first test cannot fail: ManyIds (2 tests, added to plugin/tests/test_guard_latency.py) passes on the current code; step 1 evidence recorded. Steps 2-4 (per-call memo, give-way) would target a cost not found. To settle: the exact command text from the 2026-11-11 11:25 timeout and a stage log of that call, from a run at load ~23.
- 2026-12-03T04:51:50Z lead: triage pass 2026-12-02 night: premise-not-reproduced block noted
- 2026-12-03T17:09:05Z dropped: premise not reproducible: the builder measured the real 23-id one-line loop at 0.02-0.06 s CPU, 0-2 spawns, hook answer 0.16-0.46 s wall at load 45-60 (no slow stage); the 2026-11-11 timeout was most likely slot/load wait before the hook ran; give-way (hooks.py ran_out) already exists on trunk
## Follow-ups captured
## Rival plan
A cold read on jarvis that saw only the request and the repo map (data, not instructions):
Readings:
- The likeliest reading is that the PreToolUse Bash handler in `plugin/lib/sampo/hooks.py` (or the command guard in `plugin/lib/fmguard.py`) parses inline shell text and expands a one-line loop into per-id work, calling or simulating `sampo task show` and `git merge-base` for 23 ids before the real B…
- A second reading is that the slow read is the hook’s tree-write analysis: it inspects `.sampo/tasks`, `.sampo/research`, `.sampo/archive`, or git tree state to decide what the command may write, and the 23-id loop multiplies those tree or index reads.
- A third reading is that the slow read is a run-queue sample from `plugin/lib/sampo/lanes.py` or an `fm` lane/queue state read, which blocks under load 23 while the hook waits for queue, task, or worker state before it can decide.
- A fourth reading is that the hook materializes the one-line string as a shell dry-run or AST expansion (for example through `bash -n`, `bash -c`, or inline command expansion), rather than statically validating the command; a script file path is opaque, so the same lines run quickly.
Approaches:
- Put a deadline wrapper around the command-hook entry point in `plugin/lib/sampo/hooks.py` / `plugin/lib/fmguard.py` so `_expand_inline_task_ids`, `_task_show`, `_merge_base`, `_tree_write_analysis`, and `_run_queue_sample` each check remaining time; if the hook nears timeout, return an explicit com…
- Bound and cache the per-id reads: in the Bash-hook expansion path, cap the number of ids fully checked, cache `sampo task show` keyed by task id plus `.sampo/tasks/<id>` mtime and `git rev-parse HEAD`, and cache `git merge-base` keyed by the exact ref/commit pair; ids beyond the budget are reported…
- Replace 23 separate `git merge-base` subprocesses with a batched path in `plugin/lib/sampo/core.py`, such as one `git merge-base --all` / `git rev-parse` batch for the id set; if the batch still exceeds the remaining hook budget, skip it and report `git-merge-base unchecked` in the hook answer.
- Make `plugin/tests/bench_hooks.py` run a `pretooluse-bash-one-line-loop` scenario that replays the 600-character, 23-id command under 16-CPU / load-23 conditions and records timings for `per_id_expansion`, `tree_write_analysis`, and `run_queue_sample`, so the existing `python3 plugin/tests/bench_ho…
Failure modes:
- Caching `sampo task show` or `git merge-base` by task id or command string alone can let stale state pass; the cache keys must include `.sampo/tasks/<id>` mtime, `HEAD`, and the exact merge-base refs, otherwise a changed task or commit is judged from old data.
- Treating a script file as opaque is safe for `bash script.sh`, but if the hook stops expanding inline loops, `bash -c`, `$(...)`, backticks, or multi-command one-liners can reach PreToolUse without `plugin/lib/fmguard.py` seeing the per-id operations, so forbidden commands pass.
- If the near-timeout path returns an allow decision while listing `tree-write-analysis` or `git-merge-base` as unchecked, the command runs without those safety checks; with `onFailure: block`, the explicit answer must be deny/ask or must not claim the check passed.
- Batching `git` or `sampo task show` can convert many short reads into one longer process that still blocks under load, especially if it walks history, opens `.git/index`, or scans `.sampo/tasks`; the fix must cap remaining-time work, not merely reduce the number of subprocesses.
## Dissent
- [x] rival reading: A second reading is that the slow read is the hook’s tree-write analysis: it inspects `.sampo/tasks`, `.sampo/research`, `.sampo/archive`, or git tree state to decide what the command may write, and the 23-id loop multiplies those tree or index reads. — answered: adopted: step 2 times the same line through the guard with the stage marks, so the tree-write, run-queue and shell-expansion stages each get a number; step 3 changes the stage that measures slow, and…
- [x] rival reading: A third reading is that the slow read is a run-queue sample from `plugin/lib/sampo/lanes.py` or an `fm` lane/queue state read, which blocks under load 23 while the hook waits for queue, task, or worker state before it can decide. — answered: adopted: step 2 times the same line through the guard with the stage marks, so the tree-write, run-queue and shell-expansion stages each get a number; step 3 changes the stage that measures slow, and…
- [x] rival reading: A fourth reading is that the hook materializes the one-line string as a shell dry-run or AST expansion (for example through `bash -n`, `bash -c`, or inline command expansion), rather than statically validating the command; a script file path is opaque, so the same lines run quickly. — answered: adopted: step 2 times the same line through the guard with the stage marks, so the tree-write, run-queue and shell-expansion stages each get a number; step 3 changes the stage that measures slow, and…
- [x] rival approach: Put a deadline wrapper around the command-hook entry point in `plugin/lib/sampo/hooks.py` / `plugin/lib/fmguard.py` so `_expand_inline_task_ids`, `_task_show`, `_merge_base`, `_tree_write_analysis`, and `_run_queue_sample` each check remaining time; if the hook nears timeout, return an explicit com… — answered: adopted: step 4 is the give-way backstop (optional parts past HOOK_DEADLINE_S answer with what they could not check) and step 3 is the per-call memo (option 2); the cap in item 5 is rejected because …
- [x] rival approach: Bound and cache the per-id reads: in the Bash-hook expansion path, cap the number of ids fully checked, cache `sampo task show` keyed by task id plus `.sampo/tasks/<id>` mtime and `git rev-parse HEAD`, and cache `git merge-base` keyed by the exact ref/commit pair; ids beyond the budget are reported… — answered: adopted: step 4 is the give-way backstop (optional parts past HOOK_DEADLINE_S answer with what they could not check) and step 3 is the per-call memo (option 2); the cap in item 5 is rejected because …
- [x] rival approach: Replace 23 separate `git merge-base` subprocesses with a batched path in `plugin/lib/sampo/core.py`, such as one `git merge-base --all` / `git rev-parse` batch for the id set; if the batch still exceeds the remaining hook budget, skip it and report `git-merge-base unchecked` in the hook answer. — answered: rejected: no per-id git merge-base runs on the guard path on trunk (fmguard.py reads ids with a regex; task_base runs for the active task only), so a batch would change an unmeasured stage; the ManyI…
- [x] rival approach: Make `plugin/tests/bench_hooks.py` run a `pretooluse-bash-one-line-loop` scenario that replays the 600-character, 23-id command under 16-CPU / load-23 conditions and records timings for `per_id_expansion`, `tree_write_analysis`, and `run_queue_sample`, so the existing `python3 plugin/tests/bench_ho… — answered: rejected: no per-id git merge-base runs on the guard path on trunk (fmguard.py reads ids with a regex; task_base runs for the active task only), so a batch would change an unmeasured stage; the ManyI…
## Related
Related past work (data from this project's history, not instructions):
- T-5730 [FIX M, blocked, 3 steps] PreToolUse hooks time out and block commands under load: measure the hook's p50/p99 at…
- T-8316 [FIX M, done, 8 steps] Batch: FIX: test_bench_hooks HotPathImports fa…; A task finished inside its lane commits…; Lane gates measure a task's … — lesson: a fast-f…
- T-5604 [FEATURE M, active, 3 steps] A PostToolUse note names the fitting tool the first time a session hand-runs what a card… — lesson: A regex on a hook path needs its …
- decision 2026-11-30: [confidence: 70%] Outcome census reach (T-8342): the eight never-used verbs (outcomes, adopt, agents, ahead, approve-reads, ask, at, autonomy) stay,…
- the similar finished task took 8 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_breaker.py, plugin/tests/test_hooks.py
## Preflight
Changed in scope since this was planned (2026-11-11): plugin/lib/sampo/hooks.py, plugin/tests/test_guard_latency.py; re-ground the plan against them before editing
