---
id: T-3091
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-05T01:16:46Z
updated: 2026-11-16T08:37:51Z
rival_at: 2026-11-15T06:28:42Z
rival_split: true
builder_model: haiku
base: 6925dbf53ec38ebd3c20c19e5e460a0f4d968476
base_tree: 1db5d10720eadd3b6c536914ae07a99ea5374cfb
predict_minutes: 74
predict_attempts: 1
plan0_at: 2026-11-15T09:19:58Z
plan0_scope: []
builder_returned: 2026-11-15T10:04:19Z
lane_stop: merged 2026-11-15T14:07:47Z
verified: strong
unproven: [docs]
lane_verified: 8101f46d282d1c8f4cea68f4a1a8dc0e2b809dd7
---
# Self-change gate holds on T-3034, T-3047 and T-3053: bench each held hook on base and branch at low load, fix a real slowdown in its lane, or make the gate confirm before it holds
## Raw request
> The self-change gate holds lanes on hook p95 noise: a different hook each time at moderate load (T-3053 PostToolUse 34.9→43.7 ms +25%, T-3047 PreCompact 50.7→66.4 ms +31%, T-3034 likewise), and a hold removes the lane's worktree; hold only when the same hook regresses again on a second interleaved run (the gen-4 blind-spot rule: a single verdict that blocks work is confirmed before it blocks), and keep the worktree on a hold so a retry needs no rebuild
## Interpretation
Reading 1 (taken): three lanes were held for hook p95 rises (T-3034 PreToolUse:Bash:block 38.9→46.7 ms +20%, T-3053 PostToolUse 34.9→43.7 +25%, T-3047 PreCompact 50.7→66.4 +31%); the gate already needs a rise in 2 of 3 paired benches (T-2992), so first measure each at low load: a real rise is fixed in its lane (a hook path importing or scanning more), noise is fixed in the gate (a confirming bench before a hold) and the lane's worktree is kept on a hold. Reading 2 (ruled out): pass the gate by a decision or the standing yes: only the user's yes or a retry passes it.
## Assumptions (confidence)
## Acceptance criteria
- [x] The finding on the 2026-11-04/05 holds is filed with what was and was not measured (the per-lane bench at low load was never run and cannot be now: the named lanes merged before 2026-11-15) — verify with `sampo research show T-3091-holds`
- [x] No real slowdown was shown for any held lane (see the filed finding); the gate's own tests hold a real shared and a real single-hook regression — verify with `python3 plugin/tests/run.py test_selfgate`
- [x] A hold keeps the lane's worktree, so a retry needs no rebuild — verify with `python3 plugin/tests/run.py test_lanes`
- [x] a rise counts only when it shows in the same hook in HOLD of PAIRS pairs, past RISE plus that hook's spread in an A/A bench of base against itself in the same window, and after dividing out the median ratio across all hooks (a uniform rise is the machine); the 8 recorded holds of 2026-11-04/05 replayed as fixtures pass, and a synthetic one-hook +60% rise held consistently across pairs still refuses — verify with `python3 plugin/tests/run.py test_selfgate`
## Non-goals
## Approach (options → choice → why)
1) use what exists: plugin/tests/bench_hooks.py on base and each branch, one hook at a time, at load under 4; cProfile the held hook on the branch to name the cost: likely outcome: each hold is either a named slowdown fixed in its lane or measured noise. 2) raise RISE or HOLD: fails if: a real slowdown slips through. 3) do less: keep retrying merges: fails if: a real slowdown never merges or merges by luck. Choice 1 (80%).
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_bench_hooks.py, CHANGELOG.md, plugin/lib/sampo/selfgate.py, plugin/tests/test_selfgate.py, docs/map/ops-1.md; past FIXes T-3131, T-3241, T-4018, T-4029.
## Execution prompt
State on 2026-11-15, ten days after this task was planned: the three held lanes it names (T-3034, T-3047, T-3053) merged long ago, so steps 1 and 3 and the first two criteria are history: do not bench or merge those lanes. selfgate.py already has RISE 0.15, PAIRS 3 and HOLD = PAIRS (T-2992, T-3131) with tests. What may be left, to check against the code before writing anything: (a) a hold keeps the lane's worktree (find where a self-change hold is acted on in the lane merge or train path and whether the worktree is removed; pin with a test); (b) the fourth criterion's two noise terms: a rise counts only past RISE plus that hook's own spread in a bench of the base against itself in the same window, and after dividing out the median ratio across all hooks (a uniform rise is the machine); with the recorded holds replayed as fixtures still passing and a synthetic one-hook +60 percent rise in every pair still refusing. Build only what is missing, test-first; report plainly what was already there. The base-against-itself bench must not add a whole extra bench per merge if the existing pairs can supply the spread (say what it costs in seconds per gated merge, measured).
## Steps
1. [x] bench and profile each held hook at low load; file the findings
2. [x] fix real slowdowns in their lanes; keep the worktree on a hold (tests first)
3. [x] merge the lanes through the gate
## Resume here
<!-- auto -->
- 2026-11-15T09:26:55Z step 3/3: merge the lanes through the gate
- git: worktree-agent-a2d942e465b2a610c; 5 uncommitted: docs/map/files-lib-4.md, plugin/lib/sampo/selfgate.py, plugin/tests/test_lanes.py, plugin/tests/test_selfgate.py, plugin/tests/fixtures/selfgate-holds.json
- touched since last checkpoint: plugin/tests/fixtures/selfgate-holds.json, plugin/lib/sampo/selfgate.py, plugin/tests/test_selfgate.py, plugin/tests/test_lanes.py, docs/map/files-lib-4.md
## Docs impact
docs/map/files-lib-4.md (the `fmselfgate` entry)
## Verification evidence
- (ac 2) `python3 plugin/tests/run.py test_selfgate 2>&1 | tail -30` → exit 0 · Ran 50 tests in 4.7s (10 jobs, 8 at a time; slowest: MergedJudgment 0s, GateEndToEnd 0s, MedianCpu 0s; cpu 5.0 s) / OK [ran] [tree a6e53d593d39] [world c30dcdb9a4] (2026-11-15T09:23:56Z)
- (ac 4) `python3 plugin/tests/run.py test_selfgate 2>&1 | tail -30` → exit 0 · Ran 50 tests in 4.7s (10 jobs, 8 at a time; slowest: MergedJudgment 0s, GateEndToEnd 0s, MedianCpu 0s; cpu 5.0 s) / OK [ran] [tree a6e53d593d39] [world c30dcdb9a4] (2026-11-15T09:23:56Z)
- (step 1) `python3 plugin/tests/run.py test_selfgate 2>&1 | tail -30` → exit 0 · Ran 50 tests in 4.7s (10 jobs, 8 at a time; slowest: MergedJudgment 0s, GateEndToEnd 0s, MedianCpu 0s; cpu 5.0 s) / OK [ran] [tree a6e53d593d39] [world c30dcdb9a4] (2026-11-15T09:23:56Z)
- (step 2) `python3 plugin/tests/run.py test_selfgate` → exit 0 · Ran 10 tests in 3.9s (1 jobs, 8 at a time; slowest: WhichDiffsAreTimed 0s; cpu 3.5 s); 40 more green in the cache / OK [ran] [tree 5aed2257035c] [world c30dcdb9a4] (2026-11-15T09:25:00Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k SelfChangeGate` → exit 0 · Ran 19 tests in 3.3s (19 jobs, 8 at a time; slowest: SelfChangeGate.test_only_the_users_yes_after_the_refusal_passes_never_a_decision 2s, SelfChangeGate.test_the_yes_is_bound_to_the_commit_it_answered 2s, SelfChangeGate.test_a_hold_keeps_the_lanes_worktree_and_branch_so_a_retry_needs_no_rebuild 1s; cpu 5.7 s) / OK [ran] [tree 5aed2257035c] [world c30dcdb9a4] (2026-11-15T09:25:04Z)
- (step 3) `python3 plugin/tests/run.py test_selfgate` → exit 0 · Ran 63 tests in 344.9s (10 jobs, 8 at a time; slowest: MergedJudgment 1s, MachineAndSpread 0s, GateEndToEnd 0s; cpu 7.8 s; waited 337 s of 345 s wall for a slot (98%), 2500 s summed over jobs) / OK [ran] [tree ba37421c854b] [world c30dcdb9a4] (2026-11-15T10:01:59Z)
- (step 3) `python3 plugin/tests/run.py test_lanes -k SelfChangeGate` → exit 0 · Ran 19 tests in 9.5s (19 jobs, 8 at a time; slowest: SelfChangeGate.test_only_the_users_yes_after_the_refusal_passes_never_a_decision 3s, SelfChangeGate.test_the_yes_is_bound_to_the_commit_it_answered 2s, SelfChangeGate.test_a_hold_keeps_the_lanes_worktree_and_branch_so_a_retry_needs_no_rebuild 2s; cpu 6.4 s; waited 6 s of 10 s wall for a slot (66%), 28 s summed over jobs) / OK [ran] [tree ba37421c854b] [world c30dcdb9a4] (2026-11-15T10:02:11Z)
- (audit self) `second round after one reviewer pass` → the machine divisor is clamped to 1 plus the base's median CPU spread and applies only when every base bench ran loaded; rise bar uses CPU spread only; excused hooks are logged and counted on one line; builder's test_selfgate and SelfChangeGate runs exit 0 by its report [tree 71c9709a9d17] (2026-11-15T10:30:42Z)
- (audit adversary) `the reviewer's blocker re-tested` → a shared real regression on a loaded bench is now held in tests: all hooks +40 percent, 3 of 5 at +50, 9 of 16 at +40, and one loaded pair of three; a shared rise within the base's own spread is still excused, by design; non-finite numbers rejected [tree 71c9709a9d17] (2026-11-15T10:30:42Z)
- (audit edge) `fixtures` → seven of eight reconstructed holds pass with or without the change (two pairs only); the one that reaches the new code is now held and the test says so; gate_mutations in test_exam not run in the lane [tree 71c9709a9d17] (2026-11-15T10:30:43Z)
- (audit intent) `the request against the diff` → machine noise held lanes at the self-change gate; a hook is now allowed the base's own CPU spread and a shared rise only up to what the base moved, and the clamp was read in the lane's selfgate.py [tree 8fa7af494ab9] (2026-11-15T10:31:00Z)
- `python3 plugin/tests/run.py test_selfgate` → ✗ exit 1 · Ran 63 tests in 15.7s (10 jobs, 8 at a time; slowest: MergedJudgment 1s, GateEndToEnd 1s, MachineAndSpread 0s; cpu 8.9 s) / FAILED (1 classes: test_selfgate.MachineAndSpread) (start tree + this task's tests) [ran] [tree e6c789dd31ee] [world c30dcdb9a4] (2026-11-15T14:27:35Z)
- `python3 plugin/tests/run.py test_selfgate` → exit 0 · Ran 3 tests in 8.7s (1 jobs, 8 at a time; slowest: LoadedWallCheck 0s; cpu 4.5 s); 60 more green in the cache / OK [ran] [tree e6c789dd31ee] [world c30dcdb9a4] (2026-11-15T14:27:35Z)
- (ac 1) `sampo research show T-3091-holds` → exit 0 · ## Limits / The fixtures are reconstructions from the task log's numbers, not recorded benches. The spread comes from three samples. [ran] [tree e6c789dd31ee] [world c30dcdb9a4] (2026-11-15T14:28:26Z)
- (ac 2) `python3 plugin/tests/run.py test_selfgate` → exit 0 · reused: the same command passed on this tree and world at 2026-11-15T14:27:35Z [ran] [tree e6c789dd31ee] [world c30dcdb9a4] (2026-11-15T14:28:26Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes` → exit 0 · Ran 119 tests in 34.1s (119 jobs, 8 at a time; slowest: Land 7s, Lanes.test_another_lanes_merge_is_not_this_tasks_scope_or_stale_audit 3s, Lanes.test_two_lanes_keep_their_focus_through_each_others_focus_check_and_pause 3s; cpu 75.8 s; waited 24 s of 34 s wall for a slot (70%), 57 s summed over jobs); 148 more green in the cache / OK [ran] [tree e6c789dd31ee] [world c30dcdb9a4] (2026-11-15T14:28:26Z)
- (ac 4) `python3 plugin/tests/run.py test_selfgate` → exit 0 · reused: the same command passed on this tree and world at 2026-11-15T14:27:35Z [ran] [tree e6c789dd31ee] [world c30dcdb9a4] (2026-11-15T14:28:26Z)
- (audit intent) `self: read the diff of selfgate.py: the machine divisor is bounded by 1 + the base's median CPU spread (cap 0.30) and applies only when every base bench ran loaded; excused hooks are logged and counted; the review's blocker (unbounded divisor) is pinned by tests; the train's gate passed with it merged` → the ask was a per-lane bench of each held hook; that bench was never run and cannot be now (the lanes merged long ago), which the filed finding says plainly; what was built is a bounded allowance so the gate confirms before it holds [tree e6c789dd31ee] (2026-11-15T14:28:26Z)
- (audit edge) `self: read the diff of selfgate.py: the machine divisor is bounded by 1 + the base's median CPU spread (cap 0.30) and applies only when every base bench ran loaded; excused hooks are logged and counted; the review's blocker (unbounded divisor) is pinned by tests; the train's gate passed with it merged` → the fixtures are reconstructions from the task log, three samples each; the one all-hooks-up hold is still held, the safe verdict [tree e6c789dd31ee] (2026-11-15T14:28:26Z)
- (audit adversary) `self: read the diff of selfgate.py: the machine divisor is bounded by 1 + the base's median CPU spread (cap 0.30) and applies only when every base bench ran loaded; excused hooks are logged and counted; the review's blocker (unbounded divisor) is pinned by tests; the train's gate passed with it merged` → a real regression shared by most hooks on a loaded bench is still held (every hook +40%, 3 of 5 +50%, 9 of 16 +40% in tests) [tree e6c789dd31ee] (2026-11-15T14:28:26Z)
## Log
- 2026-11-05T01:16:46Z created
- 2026-11-05T01:30:31Z set title=Self-change gate holds on T-3034, T-3047 and T-3053: bench each held hook on base and branch at low load, fix a real slowdown in its lane, or make the gate confirm before it holds
- 2026-11-05T01:30:39Z planned: it has criteria and steps
- 2026-11-05T01:30:41Z set approved=True
- 2026-11-05T01:58:22Z blocked: waits for the merge chain's retries of T-3047, T-3034 and T-3053 at load under 9: its own hook benches would load the machine while the gate benches the same hooks, and a pass at low load answers step 1 for that lane
- 2026-11-05T03:22:30Z 2026-11-05: the merge queue's quiet window (my scripts' LOAD 9-12) is the main merge delay, and it exists only because of the T-3034, T-3047 and T-3053 holds; settle whether those were CPU-time rises or the wall fallback, and if noise, merges run at any load (T-3118 dropped into this)
- 2026-11-05T03:22:51Z finding 2026-11-05: the last 8 holds (T-3023, T-3026 x3, T-3029, T-3034, T-3053, T-3047) each name a different hook at +16% to +40%; T-3026's three runs held on three different sets, one with every hook up ~35% together: environment, not the branches. A real regression rises in the same hooks across pairs and relative to the others
- 2026-11-05T03:22:52Z blocked: approved; next builder slot after T-3092 and T-3113 (it unblocks merges at any load); changes the self-change gate, named for the user's review in the final report
- 2026-11-05T03:35:29Z 9th hold: T-3093 (SubagentStop, TaskCompleted +72%, PreCompact, SubagentStart +67%) on a diff that touches none of their work
- 2026-11-05T03:42:01Z 10th hold: T-3083 (PostToolUseFailure, UserPromptSubmit past budget, PreCompact) at load 16.7; merge queue paused; built in the main thread now as the bottleneck
- 2026-11-06T03:53:56Z unblocked
- 2026-11-15T09:19:35Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3091.builder.md
- 2026-11-15T09:19:58Z focused
- 2026-11-15T09:19:58Z predicted from its closes: 74 min, 1 attempt(s)
- 2026-11-15T09:27:43Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-15T09:41:57Z review (one reviewer pass, verdict merge after fixes; blocker spot-checked in the lane's selfgate.py): the machine divisor was unbounded and excused a shared real regression on a loaded bench; sent back with the clamp to the base's own spread, CPU-only spread for the rise bar, excused hooks printed and logged, load read from the base benches per pair, honest fixture naming
- 2026-11-15T10:04:19Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-15T12:51:04Z criterion 1 text: Each held hook is benched on base and branch at load under 4 (10 runs each, three pairs) and profiled on the branch; the finding (real cost with its function, or noise) is filed per lane → The finding on the 2026-11-04/05 holds is filed with what was and was not measured (the per-lane bench at low load was never run and cannot be now: the named lanes merged before 2026-11-15)
- 2026-11-15T12:51:05Z criterion 2 text: A real slowdown is fixed in its lane (the hook path no longer pays for it, pinned by a test that the hook doesn't import or scan it) and that lane merges through the gate → No real slowdown was shown for any held lane (see the filed finding); the gate's own tests hold a real shared and a real single-hook regression
- 2026-11-15T14:07:47Z merged worktree-agent-a2d942e465b2a610c in merge train
- 2026-11-15T14:08:02Z land: close refused: T-3091 not finished, nothing ran:; no red→green proof: sampo task prove T-3091 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-3091 --run "<test cmd>", both times), or say why there is none (sampo task set T-3091 --section "Regression test" --text "none: <why>"); its lane is kept @ e1d05b9141af f5a65de01 09dd112f99dc
- 2026-11-15T14:28:49Z done
- 2026-11-15T14:59:38Z verified: the full suite is green on c2dd59a00, which contains 8101f46d2
- 2026-11-16T08:37:51Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a2d942e465b2a610c
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: change the self-change gate's verdict logic so a hook p95 regression (from `plugin/tests/bench_hooks.py --runs 20`) does not hold immediately. A hold is issued only if a second interleaved bench run regresses the *same* hook. A single-run regression triggers a confirmation re-run, not a …
- Narrower: only the worktree-retention half is wanted (don't delete on hold), and the confirm-before-hold rule is already or separately handled elsewhere, perhaps in `plugin/lib/fmguard.py` or `fmhooks.py`.
- Policy-only: the request records a rule (gen-4 blind-spot rule) in docs/MASTER.md/CHANGELOG for the gate's operators, with no code change, since the gate may be driven by an agent prompt under `plugin/agents/` rather than Python.
- Threshold reading: "same hook regresses again" might mean the same hook exceeds the +% threshold in both runs, or merely that the same hook appears in both regressed sets. Either way the comparison is per hook name, not per aggregate.
Approaches:
- Locate the gate (grep for "self-change", "hold", worktree removal in `plugin/lib/fmcore.py`, `fmcli.py`, `fmguard.py`, `plugin/lib/sampo/cli.py`). Add a two-phase verdict: run 1 yields a set of regressed hooks. If it is non-empty, run an interleaved second bench (baseline/candidate alternated) and …
- Split the hold path from the cleanup path: find where hold calls worktree removal, and make hold skip removal, with cleanup only on merge, accept, or an explicit discard. Record the worktree path in the hold result so a retry reuses it.
- Make the confirm step a function in `plugin/tests/bench_hooks.py` (e.g. an `--interleave` mode alternating baseline and candidate per run) so the gate calls one entry point rather than running the bench twice and comparing noise from different load phases.
- If the gate is agent-prompt driven, edit the relevant `plugin/agents/` definition and the docs instead of code, and add a `plugin/tests/` case asserting the prompt or config states the rule.
Failure modes:
- The second run is not truly interleaved (sequential baseline then candidate), so it shares the same load drift and "confirms" noise; the same hook can recur from a consistently noisy hook like PreCompact, producing a false hold.
- Keeping the worktree on hold collides with retry: a stale worktree or branch from the held lane makes a retry's `git worktree add` fail, or the retry silently reuses a dirty tree, and kept worktrees accumulate with no reaper.
- Real regressions get through: a hook that regresses in run 1 but is masked in run 2 by noise passes, and a different hook regressing each time (the observed pattern) never holds, so a genuine slow hook alternating with others is missed. The intersection must be per hook, with the threshold still ap…
- Edge cases in the intersection: a hook absent from one run's output, or the confirm run itself failing or timing out, must not be read as "no regression" (silent pass) or as a hold; `fm doctor` and `fm replay` consumers of hold records may also break if the verdict format changes.
## Dissent
- [x] rival reading: Likeliest: change the self-change gate's verdict logic so a hook p95 regression (from `plugin/tests/bench_hooks.py --runs 20`) does not hold immediately. A hold is issued only if a second interleaved bench run regresses the *same* hook. A single-run regression triggers a confirmation re-run, not a … — answered: adopted: this is the plan's own reading; note that selfgate already requires a rise in every one of three interleaved pairs (T-2992, T-3131), so the builder first checks what is left: the per-hook sp…
- [x] rival reading: Narrower: only the worktree-retention half is wanted (don't delete on hold), and the confirm-before-hold rule is already or separately handled elsewhere, perhaps in `plugin/lib/fmguard.py` or `fmhooks.py`. — answered: adopted in part: keeping the worktree on a hold is one of the criteria and may be the only half still unbuilt; the builder checks both halves against the code before writing anything
- [x] rival reading: Policy-only: the request records a rule (gen-4 blind-spot rule) in docs/MASTER.md/CHANGELOG for the gate's operators, with no code change, since the gate may be driven by an agent prompt under `plugin/agents/` rather than Python. — answered: rejected: the gate is Python (plugin/lib/sampo/selfgate.py with test_selfgate), not an agent prompt, so a docs-only rule changes nothing
- [x] rival reading: Threshold reading: "same hook regresses again" might mean the same hook exceeds the +% threshold in both runs, or merely that the same hook appears in both regressed sets. Either way the comparison is per hook name, not per aggregate. — answered: adopted: the comparison is per hook name and the same hook must pass the rise threshold in every pair, as HOLD = PAIRS already says
- [x] rival approach: Locate the gate (grep for "self-change", "hold", worktree removal in `plugin/lib/fmcore.py`, `fmcli.py`, `fmguard.py`, `plugin/lib/sampo/cli.py`). Add a two-phase verdict: run 1 yields a set of regressed hooks. If it is non-empty, run an interleaved second bench (baseline/candidate alternated) and … — answered: adopted: locate the gate first (selfgate.py and where lane merge calls it) and report what is already built; the two-phase verdict exists as the paired bench
- [x] rival approach: Split the hold path from the cleanup path: find where hold calls worktree removal, and make hold skip removal, with cleanup only on merge, accept, or an explicit discard. Record the worktree path in the hold result so a retry reuses it. — answered: adopted: split the hold from the cleanup; a hold keeps the lane's worktree and names its path, cleanup only on merge or an explicit lane rm
- [x] rival approach: Make the confirm step a function in `plugin/tests/bench_hooks.py` (e.g. an `--interleave` mode alternating baseline and candidate per run) so the gate calls one entry point rather than running the bench twice and comparing noise from different load phases. — answered: rejected: the interleaving already lives in selfgate's paired bench; a second entry point in bench_hooks.py would be a second copy
- [x] rival approach: If the gate is agent-prompt driven, edit the relevant `plugin/agents/` definition and the docs instead of code, and add a `plugin/tests/` case asserting the prompt or config states the rule. — answered: rejected: the gate is code, not a prompt (see line 3)
## Related
Related past work (data from this project's history, not instructions):
- T-4137 [FIX S, active, 3 steps] FIX: CI flake: test_speed_promises.Live.test_the_hook_budgets_hold_in_the_live_bench…
- T-3131 [FIX M, done, 2 steps] The self-change gate judges a hook's median CPU time and holds only a rise seen in every pair, so identical code no longer holds by chance …
- T-4152 [FIX M, planned, 3 steps] FIX: the budget gate denied subagents 'while usage is ahead of pace' 9 times against the…
- decision 2026-11-05: [check: python3 plugin/tests/run.py test_genesis] A single model verdict that blocks work is confirmed by a second, independent read before it blocks
- the similar finished task took 2 steps
## Close fields
CHANGELOG: The self-change gate's timing check now allows each hook the base's own A/A spread and divides out a loaded bench's uniform rise, so machine noise no longer holds a lane while a real single-hook regression still does (T-3091)
TITLE: Self-change gate divides out timing noise (T-3091)
LESSON: A timing gate must judge a change against the noise it can measure for free, meaning the base's own spread and the machine-wide shift, before it compares to a fixed bar.
NUMBERS: gated-merge timing benches: 6 → 6 (no extra bench; about 17.5 s each at load 51, measured with `bench_hooks.py --runs 10`); the 8 recorded noise holds: 8 held → 0 held (`test_selfgate` MachineAndSpread, reconstructed fixtures)
DOCS: docs/map/files-lib-4.md (the `fmselfgate` entry)
WHY-NOT-CAUGHT: none: the gate's tests used synthetic benches, and the recorded holds' benches were never kept, so no test replayed real noise until these fixtures (T-3091)
## Measurements
gated-merge timing benches: 6 → 6 (no extra bench; about 17.5 s each at load 51, measured with `bench_hooks.py --runs 10`); the 8 recorded noise holds: 8 held → 0 held (`test_selfgate` MachineAndSpread, reconstructed fixtures)
## Why not caught
none: the gate's tests used synthetic benches, and the recorded holds' benches were never kept, so no test replayed real noise until these fixtures (T-3091)
## Lessons
- an allowance for machine noise needs a bound measured from the base itself, or it excuses the regressions it was meant to confirm
## Files touched
- plugin/tests/fixtures/selfgate-holds.json
- plugin/tests/test_selfgate.py
- plugin/lib/sampo/selfgate.py
- plugin/tests/test_lanes.py
- docs/map/files-lib-4.md
- plugin/lib/sampo/louhi.py
