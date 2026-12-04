---
id: T-8423
type: SECURITY
tier: L
status: active
priority: urgent
scope: [plugin/lib/sampo/landlock.py, plugin/lib/sampo/louhi.py, plugin/lib/fmguard.py, plugin/lib/sampo/core.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/budget.py, plugin/tests/test_louhi.py, plugin/tests/test_guard_sampo.py, plugin/tests/test_landlock.py, plugin/tests/run.py]
depends_on: []
source: discovered
created: 2026-11-29T23:27:58Z
updated: 2026-12-03T19:28:19Z
asked: derived
batch: [T-7463, T-7527, T-7674, T-7705, T-7978, T-7979, T-8052, T-8055]
inferred_deps: [T-5860, T-5909, T-7678]
inferred_why: T-5860: named in its request; T-5909: named in its request; T-7678: named in its request
rival_at: 2026-12-01T19:43:09Z
rival_split: true
planned_by: run-plan
lane: ~/.claude/foreman.lanes/T-8423
lane_branch: foreman/T-8423
base: e6dead9ee54c05e134ab992639251080655773b3
base_tree: fce5fd5747e6e3dfa42b8ca4fac8c87dc3b28111
plan0_at: 2026-12-02T02:19:09Z
plan0_scope: [plugin/lib/sampo/landlock.py, plugin/lib/sampo/louhi.py, plugin/lib/fmguard.py, plugin/tests/test_louhi.py, plugin/tests/test_guard_sampo.py, plugin/tests/test_landlock.py]
lane_started: 2026-12-02T02:19:15Z
builder_model: haiku
run_kept: ~/.claude/foreman.lanes/T-8423
review_tree: d14466576e1e
changes_asked: lane-pilot
changes_asked_at: 2026-12-03T16:34:04Z
changes_asked_tree: d14466576e1e
recoveries: [run_unfinished@2026-12-02T17:15:15Z]
pilot_for: tip:10da144646c6988714f7bde8f0d2ab1827d5e8bc
pilot_tip: 10da144646c6988714f7bde8f0d2ab1827d5e8bc
pilot_inputs: cdce79e5e9323224181f352600f4bcc334478e559099cdf61f21fead9ee52ceb
pilot_code: 689ba8f5e534
pilot_ok: []
pilot_relayed: 2026-12-03T16:42:18Z
pilot_reason: reviewed at 10da144646c6, changes needed: waiting for the builder's next commit
pilot_done_at: 2026-12-03T19:28:19Z
pilot_exc_tip: 10da144646c6988714f7bde8f0d2ab1827d5e8bc
pilot_exc_tries: 3
pilot_exc_code: 689ba8f5e534
pilot_exc_at: 2026-12-03T19:28:19Z
pilot_done_for: tip:10da144646c6988714f7bde8f0d2ab1827d5e8bc
pilot_done_tip: 10da144646c6988714f7bde8f0d2ab1827d5e8bc
pilot_outcome: exception
---
# Batch: Louhi _authored rmtree could delete the…; SECURITY: the runner exemption trusts a…; louhi.py destructive path si…
## Raw request
> T-7463: SECURITY: louhi _authored rmtree could delete the run folder when a scenario id is empty or '..' (plugin/lib/sampo/louhi.py:2856-2863: base = root/run/s[id], then shutil.rmtree(base) on a failed check)
> T-7527: SECURITY: the runner exemption trusts any git worktree of the repo at any path, so an agent can git worktree add, write its own plugin/tests/run.py there and run it with FOREMAN_STATE set unasked (fmguard.py _plugin_runner; pinned by test_guard_sampo.py worktree test). Decide the worktree trust policy (lanes home and main checkout only, or a content check). Also: a relative gitdir (worktree.useRelativePaths) is realpath'd against the guard's cwd, fmguard.py _git_common, pre-existing.
> T-7674: SECURITY: louhi.py destructive path sinks (2863, 5027) remove a path built from s["id"]; an empty id would remove the run folder. Verify louhi.py:522 rejects empty ids; guard if not.
> T-7705: SECURITY: the guard passes a state-name prefix on the test runner (FOREMAN_HOME=PATH python3 plugin/tests/run.py, test_guard_sampo.py:329-331, predates T-7678): pin that run.py overrides it for every class, or ask when PATH is not a temp folder (T-7678 final lens review, adversary)
> T-7978: SECURITY: a confined worker in a plain checkout can move trunk: its tree grant covers .git/refs (no kernel ref guard), and refs_undo only reports a forged commit that HEAD does not reach. Fix: confine a worker from a plain checkout only in a lane worktree (kernel-guarded refs), or refuse it with a migration. Found by T-5909's review (adversary HIGH)
> T-7979: SECURITY: confined workers can still append forged lines to events.jsonl and spend.jsonl (shared logs granted by state_grants); route the quiet hook's appends to the worker's own folder or sign them. T-5909 narrowed the state to these two logs; the criterion 'its own task's files' is not met for them (review intent MEDIUM)
> T-8052: SECURITY: the guard refuses a plain git push for a confined caller (bypass mode lets git -c k=v push, /usr/bin/git push or env git push through the literal deny list) (review of T-5860)
> T-8055: SECURITY: verify the guard's spawn scan catches a test file a Write created and then run through plugin/tests/run.py (test_zz spawning git push); the runner pattern is allowed by T-5860's decision (review of T-5860)
## Interpretation
Reading 1: one lane for the eight SECURITY members (T-7463, T-7527, T-7674, T-7705, T-7978, T-7979, T-8052, T-8055), one plan read, one gate run, one review and one commit, each member keeping its own criteria and closed done in T-8423; the chosen reading, because the guard members (T-7527, T-7705, T-8052, T-8055) share plugin/lib/fmguard.py and the louhi members (T-7463, T-7674) share plugin/lib/sampo/louhi.py. Reading 2: eight separate lanes; ruled out because each pays its own gate run and adversary review on the same guard code.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-7463: _authored never removes the run folder when a scenario id is empty or .. — verify with `python3 plugin/tests/run.py test_louhi -k authored_empty_id`
- [ ] T-7527: the runner exemption trusts only the lanes home and the main checkout — verify with `python3 plugin/tests/run.py test_guard_sampo -k worktree_trust`
- [ ] T-7674: louhi destructive sinks reject an empty scenario id before removing a path — verify with `python3 plugin/tests/run.py test_louhi -k destructive_empty_id`
- [ ] T-7705: FOREMAN_HOME=PATH on the test runner is overridden by run.py for every class — verify with `python3 plugin/tests/run.py test_guard_sampo -k runner_state_prefix`
- [ ] T-7978: a confined worker in a plain checkout gets no grant on .git/refs — verify with `python3 plugin/tests/run.py test_landlock -k plain_checkout_refs`
- [ ] T-7979: confined workers append to their own events.jsonl and spend.jsonl only — verify with `python3 plugin/tests/run.py test_landlock -k shared_logs_own_folder`
- [ ] T-8052: the guard refuses git push for a confined caller through git -c, /usr/bin/git and env git — verify with `python3 plugin/tests/run.py test_guard_sampo -k confined_push_variants`
- [ ] T-8055: the spawn scan catches a Write-created test file run through run.py — verify with `python3 plugin/tests/run.py test_guard_sampo -k spawn_scan_written_test`
## Non-goals
## Approach (options → choice → why)
1. Reuse what exists: fix each sink where it is built, with the existing guards. For louhi, reject an empty or '..' scenario id in _authored (plugin/lib/sampo/louhi.py:2885, its rmtree at 2895) and check the id before the other destructive sink, and add the cases to plugin/tests/test_louhi.py; fails if: the id check runs after the rmtree on the failed-check path, so the run folder is still removed. 2. Do less: fix only the louhi rmtree members (T-7463, T-7674) and defer the guard members, which change the runner trust policy and need a decision on the worktree policy (T-7527); likely outcome: the run-folder deletion closes, but the guard still trusts any worktree and a confined worker can still move trunk through a plain checkout (T-7978). 3. One reader and one policy per guard member, sharing the existing tests: the runner exemption in fmguard.py (_plugin_runner at line 9450, _git_common at 9392) limits trust to the lanes home and the main checkout (T-7527), the state-name prefix on the test runner is pinned to run.py for every class (T-7705), the push deny covers git -c, /usr/bin/git and env git (T-8052), and the spawn scan covers a test file a Write created (T-8055); the worker's tree grant in landlock.py drops .git/refs unless the worker is in a lane worktree (T-7978) and the shared logs events.jsonl and spend.jsonl (STATE_FILES, landlock.py:331) are routed to the worker's own folder (T-7979); fails if: narrowing the worker grant breaks a lane session that appends to a shared log, so the lane stops with a permission error. Choice 3 (55%): it closes every named hole in code that already has a test file, and the shared guard reader is changed once; option 2 is the fallback if the landlock narrowing breaks the lane sessions in the first step.
## Risks and rollback
Confinement and guard changes can block legitimate sessions across every lane; each change needs the existing guard and landlock tests (plugin/tests/test_guard_sampo.py, plugin/tests/test_landlock.py) green. Narrowing the worker grant (T-7978, T-7979) can stop lane sessions from writing logs they need. The louhi id check guards a delete, so a missed case removes a run folder. Rollback: revert the lane's merge commit; each member is a separate commit inside the batch so one member can be reverted alone.
Blast radius (sampo graph blast): co-changes plugin/tests/test_guard.py, CHANGELOG.md, plugin/lib/sampo/hooks.py, plugin/tests/test_guard_overrefusal.py, plugin/tests/test_guard_option_inventory.py; past FIXes T-3538, T-6668, T-6689, T-6853, T-8282.
## Execution prompt
## Steps
1. [x] T-7463: Louhi _authored rmtree could delete the run folder when a scenario id is empty or '..'…
2. [x] T-7527: SECURITY: the runner exemption trusts any git worktree of the repo at any path, so an…
3. [x] T-7674: louhi.py destructive path sinks (2863, 5027) remove a path built from s["id"]; an empty…
4. [x] T-7705: The guard passes a state-name prefix on the test runner (FOREMAN_HOME=PATH python3…
5. [x] T-7978: SECURITY: a confined worker in a plain checkout can move trunk: its tree grant covers…
6. [x] T-7979: SECURITY: confined workers can still append forged lines to events.jsonl and spend.jsonl…
7. [x] T-8052: The guard refuses a plain git push for a confined caller (bypass mode lets git -c k=v…
8. [x] T-8055: Verify the guard's spawn scan catches a test file a Write created and then run through…
## Resume here
<!-- auto -->
- 2026-12-02T04:06:55Z steps 8/8 done
- git: foreman/T-8423; 10 uncommitted: plugin/lib/fmguard.py, plugin/lib/sampo/budget.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/landlock.py, plugin/lib/sampo/louhi.py, plugin/tests/test_guard_sampo.py, plugin/tests/test_landlock.py, plugin/tests/test_louhi.py
## Docs impact
## Verification evidence
- (ac 3) `timeout 110 python3 plugin/tests/run.py test_louhi -k destructive_empty_id 2>&1 | tail -4` → exit 0 · Ran 1 tests in 4.1s (1 jobs, 14 at a time; slowest: UnsafeScenarioId 0s; cpu 1.4 s) / OK [ran] [tree 45730dc9f88a] [world c30dcdb9a4] (2026-12-02T02:23:56Z)
- (step 3) `timeout 110 python3 plugin/tests/run.py test_louhi -k destructive_empty_id 2>&1 | tail -4` → exit 0 · Ran 1 tests in 4.1s (1 jobs, 14 at a time; slowest: UnsafeScenarioId 0s; cpu 1.4 s) / OK [ran] [tree 45730dc9f88a] [world c30dcdb9a4] (2026-12-02T02:23:56Z)
- (step 1) `python3 plugin/tests/run.py test_louhi -k authored_empty_id` → exit 0 · Ran 1 tests in 7.4s (1 jobs, 14 at a time; slowest: UnsafeScenarioId 0s; cpu 1.4 s; waited 5 s of 7 s wall for a slot (70%), 5 s summed over jobs) / OK [ran] [tree 45730dc9f88a] [world c30dcdb9a4] (2026-12-02T02:24:08Z)
- (step 3) `python3 plugin/tests/run.py test_louhi -k destructive_empty_id` → exit 0 · Ran 1 tests in 7.2s (1 jobs, 14 at a time; slowest: UnsafeScenarioId 0s; cpu 1.3 s; waited 5 s of 7 s wall for a slot (71%), 5 s summed over jobs) / OK [ran] [tree 45730dc9f88a] [world c30dcdb9a4] (2026-12-02T02:24:18Z)
- (step 2) `python3 plugin/tests/run.py test_guard_sampo -k worktree` → exit 0 · Ran 7 tests in 6.2s (7 jobs, 14 at a time; slowest: StateEnvAsk.test_trunks_own_runner_passes_as_a_worktree_runner 0s, StateEnvAsk.test_T7527_a_worktree_runner_is_trusted_only_at_a_lane_home_or_the_main_checkout 0s, StateEnvAsk.test_a_worktree_runner_with_an_ordinary_edit_is_the_runner 0s; cpu 2.4 s) / OK [ran] [tree 45730dc9f88a] [world c30dcdb9a4] (2026-12-02T02:24:26Z)
- (step 2) `python3 plugin/tests/run.py test_guard_sampo -k worktree_trust` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 14 at a time; slowest: StateEnvAsk 0s; cpu 1.3 s) / OK [ran] [tree 84393fb620af] [world c30dcdb9a4] (2026-12-02T02:24:31Z)
- (ac 4) `timeout 110 python3 plugin/tests/run.py test_guard_sampo -k runner_state_prefix 2>&1 | tail -25` → exit 0 · Ran 1 tests in 7.5s (1 jobs, 14 at a time; slowest: RunnerStatePrefix 1s; cpu 1.8 s) / OK [ran] [tree 76d8ecea2fc7] [world c30dcdb9a4] (2026-12-02T02:26:06Z)
- (step 4) `timeout 110 python3 plugin/tests/run.py test_guard_sampo -k runner_state_prefix 2>&1 | tail -25` → exit 0 · Ran 1 tests in 7.5s (1 jobs, 14 at a time; slowest: RunnerStatePrefix 1s; cpu 1.8 s) / OK [ran] [tree 76d8ecea2fc7] [world c30dcdb9a4] (2026-12-02T02:26:06Z)
- (step 4) `python3 plugin/tests/run.py test_guard_sampo -k runner_state_prefix` → exit 0 · Ran 1 tests in 3.7s (1 jobs, 14 at a time; slowest: RunnerStatePrefix 1s; cpu 1.7 s) / OK [ran] [tree 76d8ecea2fc7] [world c30dcdb9a4] (2026-12-02T02:26:14Z)
- (ac 5) `timeout 600 python3 plugin/tests/run.py test_landlock -k plain_checkout_refs 2>&1 | tail -25` → ✗ exit 1 · Ran 1 tests in 4.9s (1 jobs, 14 at a time; slowest: LaneGrantRecover 0s; cpu 1.4 s) / FAILED (1 classes: test_landlock.LaneGrantRecover) [ran] [tree e74954d1f267] [world c30dcdb9a4] (2026-12-02T02:27:22Z)
- (step 5) `python3 plugin/tests/run.py test_landlock -k plain_checkout_refs` → exit 0 · Ran 1 tests in 12.2s (1 jobs, 14 at a time; slowest: LaneGrantRecover 0s; cpu 1.4 s; waited 10 s of 12 s wall for a slot (80%), 10 s summed over jobs) / OK [ran] [tree bfb9d7b5606d] [world c30dcdb9a4] (2026-12-02T02:29:48Z)
- (ac 6) `timeout 900 python3 plugin/tests/run.py test_landlock -k shared_logs_own_folder 2>&1 | grep -E "^(FAIL|ERROR):|Error|^Ran|^OK|^FAILED|assert" | head -20` → ✗ exit 1 · Ran 1 tests in 3.6s (1 jobs, 14 at a time; slowest: StateNarrow 1s; cpu 1.5 s) / FAILED (1 classes: test_landlock.StateNarrow) [ran] [tree 221e08d531e5] [world c30dcdb9a4] (2026-12-02T02:31:21Z)
- (step 6) `python3 plugin/tests/run.py test_landlock -k shared_logs_own_folder` → exit 0 · Ran 1 tests in 17.6s (1 jobs, 14 at a time; slowest: StateNarrow 1s; cpu 1.5 s; waited 15 s of 18 s wall for a slot (86%), 15 s summed over jobs) / OK [ran] [tree f458cda18d25] [world c30dcdb9a4] (2026-12-02T02:46:28Z)
- (ac 7) `timeout 300 python3 plugin/tests/run.py test_guard_sampo -k confined_push_variants 2>&1 | tail -6` → exit 0 · Ran 1 tests in 16.8s (1 jobs, 14 at a time; slowest: ConfinedPushVariants 0s; cpu 1.5 s; waited 14 s of 17 s wall for a slot (84%), 14 s summed over jobs) / OK [ran] [tree 6967169116e4] [world c30dcdb9a4] (2026-12-02T02:49:41Z)
- (step 7) `timeout 300 python3 plugin/tests/run.py test_guard_sampo -k confined_push_variants 2>&1 | tail -6` → exit 0 · Ran 1 tests in 16.8s (1 jobs, 14 at a time; slowest: ConfinedPushVariants 0s; cpu 1.5 s; waited 14 s of 17 s wall for a slot (84%), 14 s summed over jobs) / OK [ran] [tree 6967169116e4] [world c30dcdb9a4] (2026-12-02T02:49:41Z)
- (step 7) `python3 plugin/tests/run.py test_guard_sampo -k confined_push_variants` → exit 0 · Ran 1 tests in 22.2s (1 jobs, 14 at a time; slowest: ConfinedPushVariants 0s; cpu 1.5 s; waited 20 s of 22 s wall for a slot (90%), 20 s summed over jobs) / OK [ran] [tree 6967169116e4] [world c30dcdb9a4] (2026-12-02T02:50:07Z)
- (ac 8) `timeout 600 python3 plugin/tests/run.py test_guard_sampo -k spawn_scan_written_test 2>&1 | tail -40` → ✗ exit 1 · Ran 2 tests in 16.8s (1 jobs, 14 at a time; slowest: SpawnScanWrittenTest 0s; cpu 1.4 s; waited 14 s of 17 s wall for a slot (85%), 14 s summed over jobs) / FAILED (1 classes: test_guard_sampo.SpawnScanWrittenTest) [ran] [tree 4dd5661ce315] [world c30dcdb9a4] (2026-12-02T02:54:15Z)
- (ac 8) `timeout 600 python3 plugin/tests/run.py test_guard_sampo -k spawn_scan_written_test 2>&1 | tail -25` → exit 0 · Ran 2 tests in 3.1s (1 jobs, 14 at a time; slowest: SpawnScanWrittenTest 0s; cpu 1.4 s) / OK [ran] [tree 3fa351b484e1] [world c30dcdb9a4] (2026-12-02T02:54:42Z)
- (step 8) `timeout 600 python3 plugin/tests/run.py test_guard_sampo -k spawn_scan_written_test 2>&1 | tail -25` → exit 0 · Ran 2 tests in 3.1s (1 jobs, 14 at a time; slowest: SpawnScanWrittenTest 0s; cpu 1.4 s) / OK [ran] [tree 3fa351b484e1] [world c30dcdb9a4] (2026-12-02T02:54:42Z)
- (step 8) `python3 plugin/tests/run.py test_guard_sampo -k spawn_scan_written_test` → exit 0 · Ran 2 tests in 16.4s (1 jobs, 14 at a time; slowest: SpawnScanWrittenTest 0s; cpu 1.4 s; waited 14 s of 16 s wall for a slot (86%), 14 s summed over jobs) / OK [ran] [tree 3fa351b484e1] [world c30dcdb9a4] (2026-12-02T02:55:05Z)
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_louhi -k authored_empty_id 2>&1 | tail -30` → exit 0 · Ran 1 tests in 8.9s (1 jobs, 14 at a time; slowest: UnsafeScenarioId 0s; cpu 1.4 s; waited 7 s of 9 s wall for a slot (74%), 7 s summed over jobs) / OK [ran] [tree 3fa351b484e1] [world c30dcdb9a4] (2026-12-02T03:20:31Z)
- (step 1) `python3 plugin/tests/run.py test_louhi -k authored_empty_id` → exit 0 · Ran 1 tests in 2.2s (1 jobs, 14 at a time; slowest: UnsafeScenarioId 0s; cpu 1.3 s) / OK [ran] [tree 3fa351b484e1] [world c30dcdb9a4] (2026-12-02T03:24:35Z)
- (step 2) `python3 plugin/tests/run.py test_guard_sampo -k worktree_trust` → exit 0 · Ran 1 tests in 22.4s (1 jobs, 14 at a time; slowest: StateEnvAsk 0s; cpu 1.4 s; waited 20 s of 22 s wall for a slot (90%), 20 s summed over jobs) / OK [ran] [tree 3fa351b484e1] [world c30dcdb9a4] (2026-12-02T03:25:01Z)
- (step 3) `python3 plugin/tests/run.py test_louhi -k destructive_empty_id` → exit 0 · Ran 1 tests in 2.3s (1 jobs, 14 at a time; slowest: UnsafeScenarioId 0s; cpu 1.3 s) / OK [ran] [tree 3fa351b484e1] [world c30dcdb9a4] (2026-12-02T03:25:05Z)
- (step 4) `python3 plugin/tests/run.py test_guard_sampo -k runner_state_prefix` → exit 0 · Ran 1 tests in 4.9s (1 jobs, 14 at a time; slowest: RunnerStatePrefix 1s; cpu 1.7 s) / OK [ran] [tree 3fa351b484e1] [world c30dcdb9a4] (2026-12-02T03:25:11Z)
- (step 5) `python3 plugin/tests/run.py test_landlock -k plain_checkout_refs` → exit 0 · Ran 1 tests in 4.2s (1 jobs, 14 at a time; slowest: LaneGrantRecover 0s; cpu 1.4 s) / OK [ran] [tree 3fa351b484e1] [world c30dcdb9a4] (2026-12-02T03:25:17Z)
- (step 6) `python3 plugin/tests/run.py test_landlock -k shared_logs_own_folder` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 14 at a time; slowest: StateNarrow 0s; cpu 1.4 s) / OK [ran] [tree 3fa351b484e1] [world c30dcdb9a4] (2026-12-02T03:25:20Z)
- (step 7) `python3 plugin/tests/run.py test_guard_sampo -k confined_push_variants` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 14 at a time; slowest: ConfinedPushVariants 0s; cpu 1.3 s) / OK [ran] [tree 3fa351b484e1] [world c30dcdb9a4] (2026-12-02T03:25:22Z)
- (step 8) `python3 plugin/tests/run.py test_guard_sampo -k spawn_scan_written_test` → exit 0 · Ran 2 tests in 21.7s (1 jobs, 14 at a time; slowest: SpawnScanWrittenTest 0s; cpu 1.3 s; waited 20 s of 22 s wall for a slot (93%), 20 s summed over jobs) / OK [ran] [tree 3fa351b484e1] [world c30dcdb9a4] (2026-12-02T03:25:45Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 8717187bd393] (2026-12-03T16:30:15Z)
## Log
- 2026-11-29T23:27:58Z created
- 2026-12-01T03:22:37Z set scope=['plugin/lib/sampo/landlock.py', 'plugin/lib/sampo/louhi.py', 'plugin/lib/fmguard.py', 'plugin/tests/test_louhi.py', 'plugin/tests/test_guard_sampo.py', 'plugin/tests/test_landlock.py']
- 2026-12-02T02:19:01Z planning pass: wrote dissent from one model call
- 2026-12-02T02:19:05Z lane: ~/.claude/foreman.lanes/T-8423 on foreman/T-8423
- 2026-12-02T02:19:09Z focused
- 2026-12-02T02:19:28Z focused
- 2026-12-02T02:24:57Z set scope=['plugin/lib/sampo/landlock.py', 'plugin/lib/sampo/louhi.py', 'plugin/lib/fmguard.py', 'plugin/tests/test_louhi.py', 'plugin/tests/test_guard_sampo.py', 'plugin/tests/test_landlock.py', 'plugin/tests/run.py']
- 2026-12-02T02:25:00Z scope widened: plugin/tests/run.py (T-7705: the class child env overrides FOREMAN_HOME/SAMPO_HOME, which the step names)
- 2026-12-02T02:26:15Z T-7705 decision: run.py keeps the caller's FOREMAN_HOME; overriding it in run.py's own text makes the guard judge every run of run.py as a state move (asks), so the command-level ask (FOREMAN_HOME=PATH ... run.py) is the control, pinned by the test
- 2026-12-02T02:29:50Z T-7978: plain checkout refused in writable_for (its .git/refs sit inside the granted tree); tests updated (anchor still recorded; git-init none->plain now refused)
- 2026-12-02T02:35:56Z set scope=['plugin/lib/sampo/landlock.py', 'plugin/lib/sampo/louhi.py', 'plugin/lib/fmguard.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/budget.py', 'plugin/tests/test_louhi.py', 'plugin/tests/test_guard_sampo.py', 'plugin/tests/test_landlock.py', 'plugin/tests/run.py']
- 2026-12-02T02:35:58Z scope widened for T-7979: core.shared_log (the one place a confined worker's log rows go), hooks._event and budget._record use it; the shared logs are no longer granted (landlock STATE_FILES empty)
- 2026-12-02T02:46:29Z T-7979: confined worker's shared-log grants dropped (STATE_FILES empty); rows go to its worker-sessions folder via core.shared_log; tests: test_landlock 90 OK
- 2026-12-02T03:39:21Z hypothesis: word() and known() took any .executable attribute as sys.executable (python3), so a computed object's executable passed as the interpreter; fix: special-case only plain 'import sys' with sys never rebound (sys_executable). Tests to show: x.executable refused; sys rebound refused; sys.executable still allowed
- 2026-12-02T03:40:00Z fixed: sys.executable special case tightened (sys_executable: plain import sys, never rebound; other .executable is computed). Tests: test_zz9 (x.executable refused), test_zz10 (rebound sys refused); spawn_scan_written 9 OK. Full module run restarted on this code (bky6h6fal).
- 2026-12-02T03:43:32Z scope widened to plugin/lib/sampo/cli.py: two worker-side events.jsonl writers (unknown_word, help_call) now use c.shared_log like hooks.py: after STATE_FILES=() a confined worker cannot write state_dir()/events.jsonl and the OSError was swallowed, so those rows were lost silently. Same T-7979 change, no other cli.py edit.
- 2026-12-02T03:43:32Z fixed: reviewer HIGH token-filter (run.py discover imports every test*.py; scan now reads all test*.py, _runner_module_findings loses args); MEDIUM __import__/import_module aliases (dyn_import; s = __import__(name); computed module refused when a spawn function is named). Tests: test_zz11, test_zz12, unnamed-module test; spawn_scan_written 11 OK.
- 2026-12-02T03:55:22Z hypothesis: neutral mode (T-8423 module scan) reads every computed word as x, so a computed program/subcommand/runner word (x.executable, rebound sys.executable) is never refused; T-8055 bypass. Fix: neutral mode keeps the _computed_takes_over refusal and reads other computed words as x. Test: spawn_scan_written test_zz9/zz10 + time_scan findings=[] on the real repo.
- 2026-12-02T03:56:41Z hypothesis: computed git subcommand (git(cwd,*a) helper in trunk test_landlock.py) must stay refused (trusting trunk spawn texts reopens the push bypass via a trunk helper). Narrow instead: neutral read only when the module never spells push/send-pack (raw source or joined string constants); otherwise refused. Test: spawn_scan_written 11 OK; locate_computed shows no finding on test_landlock; a module naming push refused.
- 2026-12-02T04:08:12Z hypothesis: strict refusal of computed git subcommands (publish narrowing reverted, ls-files without --exclude-standard) refuses the trunk test_landlock helper git(cwd,*a) in the confined scan; rules out nothing else yet. Test: spawn_scan_written + test_louhi -k authored_empty_id
- 2026-12-02T04:09:14Z blocked: Cannot finish safely in this lane. The sound strict scan (computed git subcommands refused in every test module) now refuses the confined runner on trunk's plugin/tests/test_landlock.py helper git(cwd,*a) (captured as T-9892: rewrite its git calls with literal subcommands). The earlier publish narrowing was bypassable (chr-built push, computed remote, -c alias) and is reverted. The static scan remains unsound against computed remotes and -c aliases; the real boundary is Landlock ref grants plus network/push authority. Criterion 1 (test_louhi -k authored_empty_id) passes unconfined; spawn-scan class 13/13 passes; scan on the real repo 0.36 s. Full module run was stopped as stale (pre-revert).
- 2026-12-02T04:19:58Z unblocked
- 2026-12-02T04:20:00Z focused
- 2026-12-03T16:43:40Z lane pilot: changes needed: intent, adversary, edge, operator, maintainer after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-12-03T17:12:55Z lane pilot: reviewed at 10da144646c6, changes needed: waiting for the builder's next commit
- 2026-12-03T18:17:52Z lane pilot: reviewed at 10da144646c6, changes needed: waiting for the builder's next commit
- 2026-12-03T19:28:19Z lane pilot: reviewed at 10da144646c6, changes needed: waiting for the builder's next commit
## Follow-ups captured
## Rival plan
A cold read on jarvis that saw only the request and the repo map (data, not instructions):
Readings:
- Implement all listed SECURITY fixes: `plugin/lib/sampo/louhi.py` empty/`..` scenario-id `rmtree`, `fmguard.py` worktree trust/`_git_common` realpath, `plugin/tests/run.py` `FOREMAN_HOME` override, `lanes.py`/`fmguard.py` plain-checkout confinement, `hooks.py` events/spend isolation, `fmguard.py` gi…
- Audit/verify the claimed defects before changing code: check `louhi.py:522` rejects empty ids, `fmguard.py` spawn scan catches a Write-created `test_zz`, and decide whether worktree trust and `FOREMAN_HOME` prefix need code changes.
- Make only the open policy decisions: choose lanes-home/main-checkout vs content check for `_plugin_runner`, choose ask-vs-override for `FOREMAN_HOME` when `PATH` is not temp, and choose refuse-vs-migration for plain-checkout confined workers.
- Produce a threat model/plan across `fmguard.py`, `plugin/tests/run.py`, `plugin/lib/sampo/louhi.py`, and `plugin/lib/sampo/hooks.py`, without implementing fixes.
Approaches:
- Fail-closed patches in existing files: add `plugin/lib/sampo/louhi.py::_safe_scenario_path`, call it before `shutil.rmtree` at 2856-2863/5027, make `louhi.py:522` reject bad ids, allowlist `_plugin_runner` worktrees, override `FOREMAN_HOME` per class in `plugin/tests/run.py`, and normalize argv in …
- Rewrite `fmguard.py` around one `TrustContext`: compute git common dir, worktree top, lanes home, and confined flag, then derive runner trust, `.git/refs`/`state_grants`, and push denial from it, refusing plain-checkout confined workers and non-main/lane worktrees.
- Use content-pinned trust instead of broad path trust: `_plugin_runner` accepts a worktree only if `plugin/tests/run.py` and relevant test files match pinned hashes/markers, and spawn scan verifies file content at execution for `test_zz`-style files.
- Force per-worker lane isolation: `lanes.py` gives each confined worker a lane worktree and its own state dir; `hooks.py` writes `events.jsonl`/`spend.jsonl` into that worker dir, and `state_grants` no longer shares logs or `.git/refs`.
Failure modes:
- `louhi.py::_safe_scenario_path` only string-filters `s["id"]` but does not resolve symlinks or absolute paths, so `shutil.rmtree` at 2863/5027 can still escape `root/run` and delete the run folder.
- `fmguard.py::_git_common` resolves a relative worktree gitdir against the guard cwd, or `_plugin_runner` trusts any git common dir, so an agent can `git worktree add` outside lanes home and run its own `plugin/tests/run.py`; if `lanes.py` still grants `.git/refs`, a plain-checkout worker can also m…
- `plugin/tests/run.py` sets `FOREMAN_HOME` after the guard's env is applied or only for one class, and `plugin/lib/sampo/hooks.py` quiet hook still appends shared `events.jsonl`/`spend.jsonl`, leaving T-7705/T-7979 exploitable.
- `fmguard.py` deny list matches only the literal token `git push`, or spawn scan reads the test file before a Write, so it misses `env git push`, `git -c k=v push`, `/usr/bin/git push`, or a newly created `test_zz` run through `plugin/tests/run.py`.
## Dissent
- [x] rival reading: Produce a threat model/plan across `fmguard.py`, `plugin/tests/run.py`, `plugin/lib/sampo/louhi.py`, and `plugin/lib/sampo/hooks.py`, without implementing fixes. — answered: adopted: no. The rival reading asks for a threat model with no fixes. The brief asks for the eight SECURITY members to be closed, each with its own criterion, so a model alone would leave every named…
- [x] rival approach: Fail-closed patches in existing files: add `plugin/lib/sampo/louhi.py::_safe_scenario_path`, call it before `shutil.rmtree` at 2856-2863/5027, make `louhi.py:522` reject bad ids, allowlist `_plugin_runner` worktrees, override `FOREMAN_HOME` per class in `plugin/tests/run.py`, and normalize argv in … — answered: adopted: this is the approach chosen here, applied in the existing files. A _safe_scenario_path check goes in front of the rmtree at louhi.py:2856-2863 and :5027, louhi.py:522 rejects empty ids, the …
- [x] rival approach: Rewrite `fmguard.py` around one `TrustContext`: compute git common dir, worktree top, lanes home, and confined flag, then derive runner trust, `.git/refs`/`state_grants`, and push denial from it, refusing plain-checkout confined workers and non-main/lane worktrees. — answered: rejected: rewriting fmguard.py around one TrustContext would change every guard path at once, and the guard tests pin many of those paths. The blast radius is too large for one lane. The plan instead…
- [x] rival approach: Use content-pinned trust instead of broad path trust: `_plugin_runner` accepts a worktree only if `plugin/tests/run.py` and relevant test files match pinned hashes/markers, and spawn scan verifies file content at execution for `test_zz`-style files. — answered: rejected: for the primary policy: pinning file hashes would break every time run.py or a test file is edited, and it does not decide which worktrees are trusted at all. It stays as the fallback. If t…
## Related
Related past work (data from this project's history, not instructions):
- T-6675 [FIX M, active, 9 steps] Batch: The Ward resolves a relative path writt…; Ward: a builder in another project's la…; FIX: the coordinator can't m…
- T-6670 [SECURITY L, blocked, 9 steps] Batch: SECURITY: guard gaps found in T-3600 be…; Ward's pipe-shell check doesn't see a p…; SECURITY: fmguard._fm_sandbo… — lesson: …
- T-8288 [FIX M, active, 7 steps] Batch: T-3536 follow-up: FOREMAN_EVIDENCE_TREE…; Lane brief --why passes the land-backlo…; Sampo control promote|rollba…
- decision 2026-11-29: [costly] [confidence: 80%] T-5909 blocked: the shared refs and state narrowing hold for linked lanes; plain checkouts and objects/ stay open
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_core.py, plugin/tests/test_guard.py, plugin/tests/test_guard_writer_index.py, plugin/tests/test_landlock.py, plugin/tests/test_louhi.py, plu…
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/lib/fmguard.py, plugin/lib/sampo/budget.py, plugin/lib/sampo/core.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/louhi.py, plugin/tests/run.py, plugin/tests/test_guard_sampo.py, plugin/tests/…; re-ground the plan against them before editing
