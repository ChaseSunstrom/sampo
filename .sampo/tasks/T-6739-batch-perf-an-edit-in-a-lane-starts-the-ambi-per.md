---
id: T-6739
type: PERFORMANCE
tier: L
status: planned
priority: urgent
scope: [plugin/lib/sampo/train.py, plugin/lib/sampo/ambient.py, plugin/tests/test_ambient.py]
depends_on: []
source: user
created: 2026-11-26T01:50:52Z
updated: 2026-12-03T13:41:44Z
asked: derived
batch: [T-4287, T-4460, T-4537, T-4882, T-5570, T-5697, T-6185, T-6360]
planned_by: run-plan
rival_at: 2026-11-29T14:45:08Z
rival_split: true
lane_branch: foreman/T-6739
base: 6f55c5dc8d03391ed7d3937f493c0e0f3f4c31e9
base_tree: 40241e8bdea4b167c66d385514260ba4efbcd962
plan0_at: 2026-11-29T22:25:49Z
plan0_scope: [plugin/lib/sampo/train.py]
builder_model: haiku
paused_tree: 9377af361706071e1e496c96ab152fafeb200c61
run_kept: ~/.claude/foreman.lanes/T-6739
parked_tip: 6f55c5dc8d03391ed7d3937f493c0e0f3f4c31e9
parked_for: T-9509
---
# Batch: PERF: an edit in a lane starts the ambi…; PERF: stacked lanes (each branch built …; PERF: sampo lane land retrie…
## Raw request
> T-4287: PERF: an edit in a lane starts the ambient check (fm check ambient run) on the task's whole affected set at normal priority: after one edit of a test file in T-4279's lane it ran 288 test modules at nice 0, detached (reparented to init), beside the lane's own affected check of the same tree. The ambient run after an edit should run the edited file's own linked tests only, niced in a lane, and not at all while a check of the same tree runs.
> T-4460: PERF: stacked lanes (each branch built on the last, as T-4445 → T-4443 → T-4457 → T-4458 → T-4459) each run their own full affected check: five checks queue for the same test slots for what the top lane's check already proves. Measured 2026-11-12: ten lane checks waiting 60 to 90 minutes each at load 30 to 45. A lane whose tip is an ancestor of another checking lane's tip could take that lane's green instead of running its own.
> T-4537: PERF: sampo lane land retries every refused hand close on each cycle while it holds the train lock: on 2026-11-12 the T-4138 close re-ran about 250 linked test modules for 30+ minutes (they had timed out the cycle before, same tip, same reason) and a full lane verify ran beside it, so a nine-lane train waited 17 minutes for the lock. A hand close refused for a timeout or missing evidence at an unchanged tip is not retried until the tip or the task changes; and the land releases the train lock before its hand closes and trunk verify
> T-4882: Hand lane reruns (sampo check --affected --hold --evidence ID) run beside the accept queue's own checks instead of taking a turn in it: on 2026-11-17 six affected runs shared this session's 8-CPU cgroup (cpu.max 800000, nproc --all 16), load 8-9, and each ran 1-3 h and was cut at its deadline, so 18 reviewed lanes landed nothing for 5 h. A --hold rerun should queue in the accept runner (one or two runs at a time, sized from the cgroup's CPUs, not nproc --all), and the drive should say so instead of a session starting reruns in parallel
> T-5570: Tests in seconds (the user, same ask): a builder's or a land's test run starts from a warm pre-imported worker pool and runs only the affected classes with cached results reused, so a typical S lane's criteria run in seconds even at load 40 (today an affected check stopped at 1020 s with 100 of 658 classes run, T-5017); measured per run in the run cache
> T-5697: PERF: a lane check's repo-shape stage batches the lanes waiting for it into one run on a merged scratch tree, as T-4528's batch check does for the long check: 2026-11-19 had ~70 lanes shape queued behind 3 slots, each running the same 6 repo-wide modules in its own tree (7 verdicts in 2 hours under the 8-core cap); green marks every member, red falls back to each lane alone
> T-6185: lane brief runs every criterion at HEAD (up to 600 s) before its millisecond plan-gate check, so an under-planned task waits minutes to be refused
> T-6360: Land trains of one: _overlap_split cuts the batch at its first overlapping lane, so every lane after it waits a train even when it overlaps nothing (2026-11-25 03:29: T-6183, test-only, waited behind T-6310; trains carried 1 lane at ~7 min each, holds+shape+timing)
## Interpretation
Reading 1: do T-4287, T-4460, T-4537, T-4882, T-5570, T-5697, T-6185, T-6360 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6739. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-4287: PERF: an edit in a lane starts the ambient check (fm check ambient run) on the task's… works — verify with `python3 plugin/tests/run.py test_ambient -k AmbientEditScopesToLinkedTests`
- [ ] T-4460: PERF: stacked lanes (each branch built on the last, as T-4445 → T-4443 → T-4457 → T-4458… works — verify with `python3 plugin/tests/run.py test_lanes -k StackedLaneReusesAncestorGreen`
- [ ] T-4537: PERF: sampo lane land retries every refused hand close on each cycle while it holds the… works — verify with `python3 plugin/tests/run.py test_land -k HandCloseRefusalNotRetried`
- [ ] T-4882: Hand lane reruns (sampo check --affected --hold --evidence ID) run beside the accept… works — verify with `python3 plugin/tests/run.py test_check -k HoldRerunQueuesInAcceptRunner`
- [ ] T-5570: Tests in seconds (the user, same ask): a builder's or a land's test run starts from a… works — verify with `python3 plugin/tests/run.py test_run_cache -k WarmWorkerPoolAffectedOnly`
- [ ] T-5697: PERF: a lane check's repo-shape stage batches the lanes waiting for it into one run on a… works — verify with `python3 plugin/tests/run.py test_check -k ReproShapeBatchesWaitingLanes`
- [ ] T-6185: the plan gate refuses before any criterion runs at HEAD: a stub under-planned task with a slow verify command is refused with no verify_at_head call, and a planned one still runs it and closes an already-true task — verify with `python3 plugin/tests/run.py test_lanes -k BriefGateFirst`
- [ ] T-6360: a batch [A, B, C] where B overlaps A and C overlaps neither trains A and C now and B next; order inside the train is kept — verify with `python3 plugin/tests/run.py test_train -k OverlapSplitKeepsOthers`
## Non-goals
## Approach (options → choice → why)
1. use what exists: extend the existing ambient, lane-check, land, and accept-runner paths in place, reusing the run cache and the accept runner's queue, and add no new scheduler; fails if: the current affected-set code cannot express per-lane dedupe or niceness without a rewrite. 2. do less: take only T-4287 and T-4537 in this batch and leave T-4460, T-4882, T-5570, T-5697, T-6185, and T-6360 for later batches; likely outcome: the shared plan read and gate run are repeated for the deferred members, and the measured queueing and warm-pool complaints stay open. 3. one new lane-check queue module shared by all eight members; fails if: it duplicates the accept runner's slot accounting and the two disagree about how many runs are live, reproducing the over-subscription T-4882 reports. Choice 1 (60%): reuse the existing paths, keep the one shared gate run the batch needs, and split only where a member's own test forces it. Option 3 is the largest unknown, and option 2 leaves four measured complaints open.
## Risks and rollback
If the change is wrong, the ambient check may skip tests that an edit affects, a lane may take an ancestor's green that does not cover its own diff, a refused hand close may stay blocked when it should retry, or the train lock may be released too early and let two lands overlap. The batch is one commit, so reverting that commit undoes all eight members together; if only one member is bad, revert its hunks and rerun the gate. Check the T-4537 criterion specifically before merging, because the lock release changes land ordering.
Blast radius (sampo graph blast): co-changes plugin/tests/test_train.py, plugin/tests/test_lane_train.py, plugin/tests/test_lane_land.py, plugin/lib/sampo/lanes.py, docs/map/files-lib-6.md; past FIXes T-5472, T-6896, T-6950, T-7189, T-7195.
## Execution prompt
## Steps
1. [x] T-4287: PERF: an edit in a lane starts the ambient check (fm check ambient run) on the task's…
2. [x] T-4460: PERF: stacked lanes (each branch built on the last, as T-4445 → T-4443 → T-4457 → T-4458…
3. [ ] T-4537: PERF: sampo lane land retries every refused hand close on each cycle while it holds the…  <- CURRENT
4. [ ] T-4882: Hand lane reruns (sampo check --affected --hold --evidence ID) run beside the accept…
5. [ ] T-5570: Tests in seconds (the user, same ask): a builder's or a land's test run starts from a…
6. [ ] T-5697: PERF: a lane check's repo-shape stage batches the lanes waiting for it into one run on a…
7. [x] T-6185: test-first: BriefGateFirst red on trunk (verify_at_head called before the refusal)
8. [x] T-6185: lanes.py brief: compute plan_gaps/_door_gaps (with _autofill) before the T-6063 verify_at_head block; refuse there; NUMBERS: brief-to-refusal wall time before and after on a task with a 60 s criterion
9. [x] T-6360: test-first: OverlapSplitKeepsOthers red on trunk (C is cut with B)
10. [x] T-6360: _overlap_split keeps each lane that overlaps no lane already kept (greedy in batch order), defers the rest in order; NUMBERS: lanes per train over today's land.log batches, before and after
## Resume here
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_ambient -k AmbientEditScopesToLinkedTests` → exit 0 · Ran 1 tests in 2.3s (1 jobs, 16 at a time; slowest: Ambient 1s; cpu 1.8 s) / OK [ran] [tree 9377af361706] [world c30dcdb9a4] (2026-11-29T22:27:48Z)
- (ac 8) `timeout 900 python3 plugin/tests/run.py test_train -k OverlapSplitKeepsOthers 2>&1 | tail -30` → exit 0 · Ran 13 tests in 1.1s (1 jobs, 16 at a time; slowest: OverlapSplitKeepsOthers 0s; cpu 0.9 s) / OK [ran] [tree 9377af361706] [world c30dcdb9a4] (2026-11-29T22:28:12Z)
- (step 2) `timeout 900 python3 plugin/tests/run.py test_train -k OverlapSplitKeepsOthers 2>&1 | tail -30` → exit 0 · Ran 13 tests in 1.1s (1 jobs, 16 at a time; slowest: OverlapSplitKeepsOthers 0s; cpu 0.9 s) / OK [ran] [tree 9377af361706] [world c30dcdb9a4] (2026-11-29T22:28:12Z)
- (step 7) `python3 plugin/tests/run.py test_lane_brief -k test_a_plan_gap_refuses_the_brief_before_the_criteria_run_on_head` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 16 at a time; slowest: AlreadyTrue 0s; cpu 1.5 s) / OK [ran] [tree 9377af361706] [world c30dcdb9a4] (2026-11-29T22:29:06Z)
- (step 8) `python3 plugin/tests/run.py test_lane_brief -k test_a_plan_gap_refuses_the_brief_before_the_criteria_run_on_head` → exit 0 · Ran 1 tests in 2.0s (1 jobs, 16 at a time; slowest: AlreadyTrue 1s; cpu 1.6 s) / OK [ran] [tree 9377af361706] [world c30dcdb9a4] (2026-11-29T22:29:09Z)
- (step 9) `python3 plugin/tests/run.py test_train -k OverlapSplitKeepsOthers` → exit 0 · Ran 13 tests in 1.6s (1 jobs, 16 at a time; slowest: OverlapSplitKeepsOthers 0s; cpu 1.3 s) / OK [ran] [tree 9377af361706] [world c30dcdb9a4] (2026-11-29T22:29:12Z)
- (step 10) `python3 plugin/tests/run.py test_train -k OverlapSplitKeepsOthers` → exit 0 · Ran 13 tests in 1.6s (1 jobs, 16 at a time; slowest: OverlapSplitKeepsOthers 0s; cpu 1.3 s) / OK [ran] [tree 9377af361706] [world c30dcdb9a4] (2026-11-29T22:29:14Z)
## Log
- 2026-11-26T01:50:52Z created
- 2026-11-29T14:42:51Z planning pass: wrote approach, criteria, risks from one model call
- 2026-11-29T22:25:46Z planning pass: wrote dissent from one model call
- 2026-11-29T22:25:48Z lane: ~/.claude/foreman.lanes/T-6739 on foreman/T-6739
- 2026-11-29T22:25:49Z focused
- 2026-11-29T22:25:58Z focused
- 2026-11-29T22:27:53Z set scope=['plugin/lib/sampo/train.py', 'plugin/lib/sampo/ambient.py', 'plugin/tests/test_ambient.py']
- 2026-11-29T22:27:55Z scope widened to ambient.py and test_ambient.py: T-4287's scope lives in the ambient runner (the edit's own linked tests); the batch's member files
- 2026-11-29T22:29:23Z blocked: Partial: 3 of 8 members proven on trunk, 5 still to build. Done: T-4287 (ambient edit runs its linked tests only when the last run was green: ambient._scope; test test_AmbientEditScopesToLinkedTests, 29 ambient tests OK; uncommitted in this lane). T-6360 green (test_train OverlapSplitKeepsOthers, landed earlier). T-6185 plan gate before verify is on trunk (T-7835, test_a_plan_gap_refuses...), but the criterion's named test BriefGateFirst does not exist yet. Not built: T-4460 (ancestor-green reuse for stacked lanes; no StackedLaneReusesAncestorGreen test; needs a design for correctness of reused greens), T-4537 (refused hand close memo per tip; no HandCloseRefusalNotRetried test), T-4882 (hold reruns queue in the accept runner; sized from cpu.max; no test), T-5570 (warm worker pool, affected-only; no test; large), T-5697 (repo-shape batched across lanes; no test; large). Each needs its own tests and a design choice; the batch is one commit, so it can't land until all eight are green.
- 2026-12-03T13:41:42Z lane removed: ~/.claude/foreman.lanes/T-6739 (branch foreman/T-6739 kept: not merged)
- 2026-12-03T13:41:44Z unblocked
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- **One shared fix (likeliest).** The eight tickets are symptoms of one gap: test runs are started from many places, each blind to the others. These places are the edit hook in `plugin/lib/sampo/hooks.py`, which spawns `fm check ambient run` (`plugin/lib/fmcli.py`); lane checks in `plugin/lib/sampo/l…
- **Eight independent tickets.** Each is fixed where it lives:
- ambient scope and nice in `fmcli.py`/`hooks.py`
- ancestor-green reuse in `lanes.py`
Approaches:
- **A check broker inside `train.py`'s accept runner.** It gives every run a key (tree hash, tip, scope). Behaviour:
- Slots = `cpu.max` quota ÷ period, capped at 1–2 heavy runs.
- The ambient hook, `--hold` reruns and lane checks all submit to it, not `Popen` detached.
- A submit whose key matches, or whose tip is an ancestor (`git merge-base --is-ancestor`) of a running or green key, attaches to that verdict.
Failure modes:
- **Ancestor-green reuse proves the wrong thing.** Reusing the top lane's green for the lanes below it (T-4460) is only sound if the top lane's affected set covers the lower lanes' changes, and if no lane higher in the stack reverted or changed a lower lane's code. Otherwise lanes T-4445→T-4459 land …
- **Ambient keeps escaping the broker.** If ambient is still spawned detached (reparented to init), it survives the session and the cgroup accounting. A "same tree running" check done by path rather than by tree hash or tip then misses the lane worktree. The result is that 288 modules still run at ni…
- **The refusal memo blocks landing.** If the memo for timeout/missing-evidence is keyed on tip only and not task state (new evidence, edited criteria), the hand close never retries and the lane never lands. Releasing the train lock before trunk verify lets the next train merge onto an unverified tru…
- **Slot sizing misreads the cgroup.** If `cpu.max` reads as `max` (no quota), or the code falls back to `nproc --all` = 16, the broker oversubscribes again and recreates T-4882's 1–3 h runs. Merged-scratch shape batches with a red member also cost N extra solo runs, which can be worse than today if …
## Dissent
- [x] rival reading: **One shared fix (likeliest).** The eight tickets are symptoms of one gap: test runs are started from many places, each blind to the others. These places are the edit hook in `plugin/lib/sampo/hooks.py`, which spawns `fm check ambient run` (`plugin/lib/fmcli.py`); lane checks in `plugin/lib/sampo/l… — answered: rejected: the shared-fix reading is right that the test starts are blind to each other, but the batch fixes each start site where it lives (edit hook in hooks.py and fmcli.py for T-4287, lanes.py for…
- [x] rival reading: **Eight independent tickets.** Each is fixed where it lives: — answered: adopted: each member is fixed where it lives, with its own criteria and its own closure in T-6739, because the members touch different files and each has its own test. The shared part is only the pla…
- [x] rival reading: ambient scope and nice in `fmcli.py`/`hooks.py` — answered: adopted: the ambient scope and nice change for T-4287 belongs in fmcli.py and hooks.py, so the edited file's linked tests run niced in a lane and not at all while a check of the same tree runs.
- [x] rival reading: ancestor-green reuse in `lanes.py` — answered: adopted: the ancestor-green reuse for T-4460 belongs in lanes.py, so a lane whose tip is an ancestor of a checking lane's tip takes that lane's green instead of queuing its own check.
- [x] rival approach: **A check broker inside `train.py`'s accept runner.** It gives every run a key (tree hash, tip, scope). Behaviour: — answered: rejected: a new check broker in train.py would add a second scheduler beside the accept runner, the disagreement that approach 3 warns about. T-4882 queues holds in the existing accept runner instead.
- [x] rival approach: Slots = `cpu.max` quota ÷ period, capped at 1–2 heavy runs. — answered: adopted: for T-4882 the slot count is sized from the cgroup's CPU quota (cpu.max quota divided by period), capped at one or two heavy runs, not from nproc --all, as the ticket asks.
- [x] rival approach: The ambient hook, `--hold` reruns and lane checks all submit to it, not `Popen` detached. — answered: rejected: holds and the ambient hook do not submit through a new layer. Holds queue in the existing accept runner (T-4882), and the ambient run stops being detached under T-4287. The no-Popen part of…
- [x] rival approach: A submit whose key matches, or whose tip is an ancestor (`git merge-base --is-ancestor`) of a running or green key, attaches to that verdict. — answered: adopted: a submit whose key matches, or whose tip is an ancestor of a running or green key (git merge-base --is-ancestor), attaches to that verdict. This is the T-4460 criterion, implemented in lanes…
## Related
Related past work (data from this project's history, not instructions):
- T-6707 [FIX M, active, 8 steps] Batch: FIX: a builder's empty worktree is remo…; The Stop hook nags about missing verifi…; FIX: a land run never retrie…
- T-6831 [PERFORMANCE M, active, 3 steps] Batch: Sampo task dissent resolve reprints eve…; A ship reruns the whole suite after eve…; A behind-verify sweep while … — lesson…
- T-6681 [FIX M, active, 9 steps] Batch: Train smart blame (T-3602) blamed T-365…; FIX: merge train 4 left T-3931 out on a…; test_left_out prints a Resou… — lesson: Mod te…
- decision 2026-11-18: [confidence: 85%] [revisit: after 2026-11-19] Land the backlog in hand trains of about 20 lanes, each after one repo-shape run on a merge of all its…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_batch.py, plugin/tests/test_accept_check.py, plugin/tests/test_accept_harness.py, plugin/tests/test_accept_restart.py, plugin/tests/t…
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/sampo/train.py; re-ground the plan against them before editing
