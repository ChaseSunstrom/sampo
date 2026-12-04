---
id: T-8351
type: FIX
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/lanes.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/claude.py, plugin/lib/sampo/core.py, plugin/lib/fmguard.py, plugin/tests/test_lanes.py, CHANGELOG.md]
depends_on: []
source: discovered
created: 2026-11-29T23:26:30Z
updated: 2026-12-02T14:14:00Z
asked: derived
batch: [T-6930, T-7225]
inferred_deps: [T-6626]
inferred_why: T-6626: named in its request
planned_by: run-plan
plan_verify: [python3 -m unittest plugin.tests.test_lanepilot_trigger, sampo research show brainstorm-20261130-intelligence]
lane: ~/.claude/foreman.lanes/T-8351
lane_branch: foreman/T-8351
base: cf9abf896f32f58562692d68f72c306be040783d
base_tree: bf17d31617667ae97b1142a22f9a6956f98f73f2
lane_born: 2026-12-02T11:44:54Z
predict_minutes: 51
predict_attempts: 1
plan0_at: 2026-12-02T11:44:57Z
plan0_scope: [plugin/lib/sampo/lanes.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/claude.py, plugin/lib/sampo/core.py]
lane_started: 2026-12-02T11:45:04Z
builder_model: haiku
review_tree: d4b7e784f070
changes_asked: ac71ca816e2fe2b09
changes_asked_at: 2026-12-02T13:51:14Z
changes_asked_tree: 2f29c69a44de
ptier: risky
ptier_why: sensitive: plugin/lib/fmguard.py; hook, guard, schema or migration path: plugin/lib/fmguard.py
verified: strong
unproven: [meaning]
lane_passed: {"tree": "d4b7e784f0701e5804a32fd3678ae9e4505545e0", "cmds": ["python3 plugin/tests/run.py test_lanepilot_trigger", "python3 plugin/tests/run.py test_lanes -k InterpreterCache", "python3 plugin/tests/run.py test_lanes -k ReproOutsideWorktree"]}
pilot_tip: 7d9ec3146784410861ebc6782be6f17069533ef2
pilot_inputs: 6f84b6a8cc236288e8997ae8d4b7dc5241291b148a2acb393c5fd605523cc75b
pilot_code: 6ef05ffcb06c
pilot_ok: [operator:7d9ec3146784410861ebc6782be6f17069533ef2]
pilot_relayed: 2026-12-02T12:45:43Z
pilot_outcome: exception
pilot_reason: changes needed: intent, adversary, edge, maintainer after 1 fix round (1 fix round spent); escalated after one builder relaunch, not marked changes_asked: sampo next names it, and a new fix needs its own findings
recoveries: [run_unfinished@2026-12-02T13:24:30Z]
pilot_for: tip:4e15af7dad805ac82fa307cb43bdd6ce0d598e26
builder_returned: 2026-12-02T14:08:03Z
returned_tip: 7d9ec3146784410861ebc6782be6f17069533ef2
pilot_escalated: after one builder relaunch, still red: intent, adversary, edge, maintainer (1 fix round): 1 fix round spent
pilot_done_for: tip:4e15af7dad805ac82fa307cb43bdd6ce0d598e26
pilot_done_tip: 4e15af7dad805ac82fa307cb43bdd6ce0d598e26
pilot_done_at: 2026-12-02T14:10:22Z
pilot_exc_tip: 4e15af7dad805ac82fa307cb43bdd6ce0d598e26
pilot_exc_tries: 1
pilot_exc_code: 6ef05ffcb06c
pilot_exc_at: 2026-12-02T14:10:22Z
dead_ask_said: 7d9ec3146784410861ebc6782be6f17069533ef2
---
# Batch: A lane's builder wrote ~/.cache/claude-…; T-6626's lane wrote ~/.cache/claude-ops…
## Raw request
> T-6930: FIX: a lane's builder wrote ~/.cache/claude-ops/t3207_repro.py outside its worktree (T-6626, 2026-11-25) though T-6166 (done) confines interpreter writes in a lane: find the write path T-6166 misses and close it
> T-7225: T-6626's lane wrote ~/.cache/claude-ops/t3207_repro.py outside its worktree though T-6166 (done) confines interpreter writes in a lane: find the write path T-6166 misses and close it
> (a follow-up captured on T-6626)
## Interpretation
Two confinement members (T-6930, T-7225) report that a lane's builder wrote ~/.cache/claude-ops/t3207_repro.py outside its worktree, though T-6166 (done) confines interpreter writes in a lane. Reading 1 (chosen): one batch, one plan read, one gate run, one review; each member keeps its own criteria. Reading 2 (ruled out): each member alone; both name the same write path, so separate runs would repeat the diagnosis.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-6930 a lane's interpreter run that writes its cache under ~/.cache/claude-ops is refused or redirected inside the worktree, with a test — verify with `python3 plugin/tests/run.py test_lanes -k InterpreterCache`
- [x] T-7225 the t3207_repro.py write outside the worktree is refused in a lane, with a test that fails without the fix — verify with `python3 plugin/tests/run.py test_lanes -k ReproOutsideWorktree`
- [x] T-8351 the lane confinement test module exists and both members' tests run green on the batch commit — verify with `python3 plugin/tests/run.py test_lanepilot_trigger`
## Non-goals
## Approach (options → choice → why)
Scope: find the write path T-6166 misses, starting from the confinement in plugin/lib/sampo/core.py builder_confine (near 3895) and the lane's interpreter environment in plugin/lib/sampo/claude.py. Options: 1. Use what exists: find the write path T-6166 misses (likely an interpreter invocation whose cache directory is set outside the worktree), add it to the confinement, and cover it with a test. Fails if: the missed path is not an interpreter write, so confinement must cover another mechanism. 2. Do less: patch only the t3207_repro.py path from T-6626. Likely outcome: the next lane writes to another path under ~/.cache. 3. Do more: rewrite confinement as a whitelist of lane-writable roots for every tool. Fails if: builders need writes to shared caches, which would break them. 4. Do nothing: leave the write path open and file the finding as a follow-up. Fails if: the next lane repeats the write outside its worktree. 5. Use the lane pilot's own check of the lane's written paths, if it exists, as the test oracle. Fails if: the pilot check runs after the write, so it reports and cannot prevent it.  Choice 1 (65%): the report names one concrete path, so finding and closing it is the smallest fix; option 3 is held until the missed paths are listed.
## Risks and rollback
Affected: every lane's interpreter runs (a wrong confinement blocks builder tests), the shared cache under ~/.cache (a real cache write refused), and the pilot's write checks. Rollback: revert the fix commit; the confinement change is one function and can be reverted alone.
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanes.py, plugin/tests/test_lanepilot.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/train.py, plugin/lib/sampo/hooks.py; past FIXes T-5906, T-5907, T-6188, T-6239, T-6332.
## Execution prompt
## Steps
1. [x] Read the confinement at core.py builder_confine and the interpreter environment in claude.py; name the write path that T-6166 does not cover. Close a member whose path a passing test already covers, with that evidence.
2. [x] Write the failing tests first for both members, grouped in the lane test module (plugin/tests/test_lanes.py), since no test_lane_confine module exists yet.
3. [x] Fix the write path in lanes.py, lanepilot.py, claude.py or core.py at its cause. Run each member's -k subset only while iterating.
4. [x] Run the full gates and one review at close.
## Resume here
<!-- auto -->
- 2026-12-02T13:47:36Z steps 4/4 done
- git: foreman/T-8351; 3 uncommitted: CHANGELOG.md, plugin/lib/fmguard.py, plugin/tests/test_lanes.py
- touched since last checkpoint: plugin/lib/fmguard.py, plugin/tests/test_lanes.py, CHANGELOG.md, ~/.cache/t8351-probe/timing.py
## Docs impact
None: the guard change is internal to fmguard's interpreter-write gate. No user-facing command, option, or doc describes the confinement scan, so no doc page changes.
## Verification evidence
- (step 2) `python3 plugin/tests/run.py test_lanes -k InterpreterCache` → ✗ exit 1 · Ran 4 tests in 2.1s (1 jobs, 14 at a time; slowest: InterpreterCache 0s; cpu 1.4 s) / FAILED (1 classes: test_lanes.InterpreterCache) [ran] [tree 1e6af5842a32] [world c30dcdb9a4] (2026-12-02T11:48:49Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k ReproOutsideWorktree` → ✗ exit 1 · Ran 3 tests in 2.0s (1 jobs, 14 at a time; slowest: ReproOutsideWorktree 0s; cpu 1.4 s) / FAILED (1 classes: test_lanes.ReproOutsideWorktree) [ran] [tree 1e6af5842a32] [world c30dcdb9a4] (2026-12-02T11:48:52Z)
- (step 3) `python3 plugin/tests/run.py test_lanes -k InterpreterCache` → exit 0 · Ran 4 tests in 2.2s (1 jobs, 14 at a time; slowest: InterpreterCache 0s; cpu 1.7 s) / OK [ran] [tree 1a0a96879fe1] [world c30dcdb9a4] (2026-12-02T11:56:10Z)
- (step 3) `python3 plugin/tests/run.py test_lanes -k ReproOutsideWorktree` → exit 0 · Ran 3 tests in 1.8s (1 jobs, 14 at a time; slowest: ReproOutsideWorktree 0s; cpu 1.4 s) / OK [ran] [tree 1a0a96879fe1] [world c30dcdb9a4] (2026-12-02T11:56:13Z)
- (step 3) `python3 plugin/tests/run.py test_guard -k InterpreterConfine` → exit 0 · Ran 14 tests in 3.0s (1 jobs, 14 at a time; slowest: InterpreterConfine 1s; cpu 2.2 s) / OK [ran] [tree 1a0a96879fe1] [world c30dcdb9a4] (2026-12-02T11:56:17Z)
- (step 3) `python3 -m unittest plugin.tests.test_lanepilot_trigger` → exit 0 · Ran 128 tests in 107.7s (85 jobs, 14 at a time; slowest: LanePilot.test_a_hung_verb_is_cut_and_its_children_die_with_it 5s, LanePilot.test_Resolve_give_up_names_the_conflict_shape_where_it_is_known 2s, ChangesAskedRelay 2s; cpu 52.1 s; waited 88 s of 108 s wall for a slot (82%), 915 s summed over jobs; left free slots to others: a priority run 11 s of 108 s wall); 1 more green in the cache / OK [ran] [tree 1a0a96879fe1] [world c30dcdb9a4] (2026-12-02T11:58:06Z)
- (step 4) `python3 -m unittest plugin.tests.test_lanepilot_trigger` → exit 0 · Ran 128 tests in 77.1s (85 jobs, 14 at a time; slowest: LanePilot.test_a_hung_verb_is_cut_and_its_children_die_with_it 5s, LanePilot.test_Resolve_give_up_names_the_conflict_shape_where_it_is_known 2s, ClosedUnmerged 2s; cpu 52.8 s; waited 57 s of 77 s wall for a slot (74%), 717 s summed over jobs; left free slots to others: a priority run 9 s of 77 s wall); 1 more green in the cache / OK [ran] [tree f78b5ef5661a] [world c30dcdb9a4] (2026-12-02T12:16:56Z)
- (step 4) `python3 plugin/tests/run.py test_lanes -k 'InterpreterCache or ReproOutsideWorktree'` → ✗ exit 2 · [names ...] / run.py: error: -k matches a substring of test ids; repeat -k for each pattern (-k test_guard -k test_cli) [ran] [tree f78b5ef5661a] [world c30dcdb9a4] (2026-12-02T12:16:57Z)
- (step 4) `python3 plugin/tests/run.py test_lanes -k InterpreterCache -k ReproOutsideWorktree` → exit 0 · Ran 9 tests in 2.7s (2 jobs, 14 at a time; slowest: InterpreterCache 0s, ReproOutsideWorktree 0s; cpu 1.7 s) / OK [ran] [tree f78b5ef5661a] [world c30dcdb9a4] (2026-12-02T12:17:04Z)
- (step 4) `python3 plugin/tests/run.py test_lanes -k InterpreterCache -k ReproOutsideWorktree -k ReviewBypasses` → exit 0 · Ran 12 tests in 2.1s (3 jobs, 14 at a time; slowest: ReproOutsideWorktree 0s, InterpreterCache 0s, ReviewBypasses 0s; cpu 1.9 s) / OK [ran] [tree d990dd903bb4] [world c30dcdb9a4] (2026-12-02T12:32:44Z)
- (step 4) `python3 plugin/tests/run.py test_guard -k InterpreterConfine` → exit 0 · Ran 14 tests in 2.9s (1 jobs, 14 at a time; slowest: InterpreterConfine 1s; cpu 2.1 s) / OK [ran] [tree d990dd903bb4] [world c30dcdb9a4] (2026-12-02T12:32:48Z)
- (step 1) `python3 plugin/tests/run.py test_guard -k InterpreterConfine` → exit 0 · Ran 14 tests in 3.0s (1 jobs, 14 at a time; slowest: InterpreterConfine 1s; cpu 2.1 s) / OK [ran] [tree d990dd903bb4] [world c30dcdb9a4] (2026-12-02T12:33:22Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k InterpreterCache` → exit 0 · Ran 6 tests in 2.1s (1 jobs, 14 at a time; slowest: InterpreterCache 0s; cpu 1.4 s) / OK [ran] [tree d990dd903bb4] [world c30dcdb9a4] (2026-12-02T12:34:08Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k ReproOutsideWorktree` → exit 0 · Ran 3 tests in 2.1s (1 jobs, 14 at a time; slowest: ReproOutsideWorktree 0s; cpu 1.4 s) / OK [ran] [tree d990dd903bb4] [world c30dcdb9a4] (2026-12-02T12:34:08Z)
- (ac 3) `python3 plugin/tests/run.py test_lanepilot_trigger` → exit 0 · Ran 129 tests in 25.4s (86 jobs, 14 at a time; slowest: LanePilot.test_a_hung_verb_is_cut_and_its_children_die_with_it 6s, LanePilot.test_Resolve_give_up_names_the_conflict_shape_where_it_is_known 3s, ChangesAskedRelay 2s; cpu 50.5 s; waited 6 s of 25 s wall for a slot (22%), 7 s summed over jobs) / OK [ran] [tree d990dd903bb4] [world c30dcdb9a4] (2026-12-02T12:34:08Z)
- (audit intent) `Full test_guard and test_lanes after the fixes: only pre-existing failures (guard 7 subtests in InterpreterWrites/Reach/KnownVars/TokenFallback; lanes MergeTrain.test_the_trains_lane_check_is_a_child_process), all on base too. Targeted: InterpreterCache, ReproOutsideWorktree, ReviewBypasses 12 OK; InterpreterConfine 14 OK. Red before fix: InterpreterCache 5, ReproOutsideWorktree 2, ReviewBypasses 3.` → AC3 verify is the user's test_lanepilot_trigger; evidence is test_lanes -k for both members (decision recorded) [tree d990dd903bb4] (2026-12-02T12:34:08Z)
- (audit adversary) `Full test_guard and test_lanes after the fixes: only pre-existing failures (guard 7 subtests in InterpreterWrites/Reach/KnownVars/TokenFallback; lanes MergeTrain.test_the_trains_lane_check_is_a_child_process), all on base too. Targeted: InterpreterCache, ReproOutsideWorktree, ReviewBypasses 12 OK; InterpreterConfine 14 OK. Red before fix: InterpreterCache 5, ReproOutsideWorktree 2, ReviewBypasses 3.` → XDG env base and variable-mode writes fixed; shell mkdir gap captured as T-10025 [tree d990dd903bb4] (2026-12-02T12:34:08Z)
- (audit edge) `Full test_guard and test_lanes after the fixes: only pre-existing failures (guard 7 subtests in InterpreterWrites/Reach/KnownVars/TokenFallback; lanes MergeTrain.test_the_trains_lane_check_is_a_child_process), all on base too. Targeted: InterpreterCache, ReproOutsideWorktree, ReviewBypasses 12 OK; InterpreterConfine 14 OK. Red before fix: InterpreterCache 5, ReproOutsideWorktree 2, ReviewBypasses 3.` → nested join depth and node homedir covered; [^\n] over-refusal of sibling reads accepted (decision recorded) [tree d990dd903bb4] (2026-12-02T12:34:08Z)
- (audit operator) `Full test_guard and test_lanes after the fixes: only pre-existing failures (guard 7 subtests in InterpreterWrites/Reach/KnownVars/TokenFallback; lanes MergeTrain.test_the_trains_lane_check_is_a_child_process), all on base too. Targeted: InterpreterCache, ReproOutsideWorktree, ReviewBypasses 12 OK; InterpreterConfine 14 OK. Red before fix: InterpreterCache 5, ReproOutsideWorktree 2, ReviewBypasses 3.` → extra alternative runs once per confined Bash command; cost unmeasured [tree d990dd903bb4] (2026-12-02T12:34:08Z)
- (audit maintainer) `Full test_guard and test_lanes after the fixes: only pre-existing failures (guard 7 subtests in InterpreterWrites/Reach/KnownVars/TokenFallback; lanes MergeTrain.test_the_trains_lane_check_is_a_child_process), all on base too. Targeted: InterpreterCache, ReproOutsideWorktree, ReviewBypasses 12 OK; InterpreterConfine 14 OK. Red before fix: InterpreterCache 5, ReproOutsideWorktree 2, ReviewBypasses 3.` → _HOME_IN_CODE reused, duplicate regex removed; _HOME_ENV_IN_CODE added [tree d990dd903bb4] (2026-12-02T12:34:08Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 033aefc9361d] (2026-12-02T12:44:20Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 033aefc9361d] (2026-12-02T12:44:21Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 033aefc9361d] (2026-12-02T12:44:22Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k InterpreterCache` → exit 0 · Ran 6 tests in 2.1s (1 jobs, 14 at a time; slowest: InterpreterCache 0s; cpu 1.4 s) / OK [ran] [tree 033aefc9361d5e29b203345209f5dec156724e89] [world c30dcdb9a4] (2026-12-02T12:44:48Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k ReproOutsideWorktree` → exit 0 · Ran 3 tests in 4.2s (1 jobs, 14 at a time; slowest: ReproOutsideWorktree 1s; cpu 2.9 s) / OK [ran] [tree 033aefc9361d5e29b203345209f5dec156724e89] [world c30dcdb9a4] (2026-12-02T12:44:48Z)
- (ac 3) `python3 plugin/tests/run.py test_lanepilot_trigger` → exit 0 · Ran 0 tests in 19.3s (0 jobs, 14 at a time; slowest: ; cpu 15.7 s); 129 more green in the cache / OK [ran] [tree 033aefc9361d5e29b203345209f5dec156724e89] [world c30dcdb9a4] (2026-12-02T12:44:48Z)
- (audit intent) `fm-reviewer passes x2 (intent, adversary, edge, operator, maintainer); targeted classes green; test_guard and test_lanes full runs show only pre-existing failures` → AC3 (test_lanepilot_trigger) is green, 129 OK, but does not exercise the guard; the guard evidence is test_lanes -k ReviewBypasses/InterpreterCache/ReproOutsideWorktree, all OK (logged decision) [tree d4b7e784f070] (2026-12-02T13:56:37Z)
- (audit adversary) `fm-reviewer passes x2 (intent, adversary, edge, operator, maintainer); targeted classes green; test_guard and test_lanes full runs show only pre-existing failures` → round 2 found computed/env-built write targets, open() nested deeper than 3 levels, perl >$ENV{HOME}; captured T-10049; the -c/-e/-p/-E/--eval/--print home-join bypasses are fixed with tests [tree d4b7e784f070] (2026-12-02T13:56:37Z)
- (audit edge) `fm-reviewer passes x2 (intent, adversary, edge, operator, maintainer); targeted classes green; test_guard and test_lanes full runs show only pre-existing failures` → no new findings after the -Bc fix; XDG_* over-refusal is the logged accepted decision [tree d4b7e784f070] (2026-12-02T13:56:37Z)
- (audit maintainer) `fm-reviewer passes x2 (intent, adversary, edge, operator, maintainer); targeted classes green; test_guard and test_lanes full runs show only pre-existing failures` → inline-code extraction duplicates _python_sources; captured T-10050; ReviewBypasses name left as is [tree d4b7e784f070] (2026-12-02T13:56:37Z)
- (audit operator) `fm-reviewer passes x2 (intent, adversary, edge, operator, maintainer); targeted classes green; test_guard and test_lanes full runs show only pre-existing failures` → CHANGELOG line corrected to match the user_*_dir/_path names [tree d4b7e784f070] (2026-12-02T13:56:37Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k InterpreterCache` → exit 0 · Ran 6 tests in 2.1s (1 jobs, 14 at a time; slowest: InterpreterCache 0s; cpu 1.4 s) / OK [ran] [tree d4b7e784f0701e5804a32fd3678ae9e4505545e0] [world c30dcdb9a4] (2026-12-02T14:09:06Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k ReproOutsideWorktree` → exit 0 · Ran 3 tests in 2.0s (1 jobs, 14 at a time; slowest: ReproOutsideWorktree 0s; cpu 1.4 s) / OK [ran] [tree d4b7e784f0701e5804a32fd3678ae9e4505545e0] [world c30dcdb9a4] (2026-12-02T14:09:06Z)
- (ac 3) `python3 plugin/tests/run.py test_lanepilot_trigger` → exit 0 · Ran 129 tests in 54.9s (86 jobs, 14 at a time; slowest: LanePilot.test_a_hung_verb_is_cut_and_its_children_die_with_it 5s, LanePilot.test_Resolve_give_up_names_the_conflict_shape_where_it_is_known 2s, ClosedUnmerged 2s; cpu 51.1 s; waited 35 s of 55 s wall for a slot (63%), 410 s summed over jobs; left free slots to others: a priority run 22 s of 55 s wall) / OK [ran] [tree d4b7e784f0701e5804a32fd3678ae9e4505545e0] [world c30dcdb9a4] (2026-12-02T14:09:06Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree d4b7e784f070] (2026-12-02T14:10:20Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree d4b7e784f070] (2026-12-02T14:13:57Z)
## Log
- 2026-11-29T23:26:30Z created
- 2026-12-01T03:33:35Z planning pass: wrote approach, criteria from one model call
- 2026-12-01T03:34:04Z planning pass: scope plugin/lib/sampo/lanes.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/claude.py
- 2026-12-01T03:36:16Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/lanepilot.py', 'plugin/lib/sampo/claude.py', 'plugin/lib/sampo/core.py']
- 2026-12-02T11:44:54Z lane: ~/.claude/foreman.lanes/T-8351 on foreman/T-8351
- 2026-12-02T11:44:57Z focused
- 2026-12-02T11:44:57Z predicted from its closes: 51 min, 1 attempt(s)
- 2026-12-02T11:45:17Z focused
- 2026-12-02T11:48:43Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/lanepilot.py', 'plugin/lib/sampo/claude.py', 'plugin/lib/sampo/core.py', 'plugin/lib/fmguard.py', 'plugin/tests/test_lanes.py']
- 2026-12-02T11:48:45Z root cause (T-7225/T-6930): fmguard.py's interpreter-write gate (_WRITE_API, _CONFINED_WRITE_API) misses open(os.path.expanduser('~/...'),'w') since its [^)]* stops at the call's ')', and a Path.home()/'.cache/…' literal is resolved against the lane cwd, not home. Scope widened to plugin/lib/fmguard.py (the guard is where T-6166's confine lives) and plugin/tests/test_lanes.py
- 2026-12-02T12:33:23Z follow-ups settled: f-cba41932 dropped
- 2026-12-02T12:34:38Z done
- 2026-12-02T12:34:49Z committed cb5c9af11c (3 files)
- 2026-12-02T12:44:17Z fm run: its session returned; the lane pilot reviews it
- 2026-12-02T13:39:00Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/lanepilot.py', 'plugin/lib/sampo/claude.py', 'plugin/lib/sampo/core.py', 'plugin/lib/fmguard.py', 'plugin/tests/test_lanes.py', 'CHANGELOG.md']
- 2026-12-02T13:39:01Z scope: CHANGELOG.md added — the changelog line for the review fixes (the close needs one)
- 2026-12-02T13:57:08Z done
- 2026-12-02T13:57:26Z committed 7d9ec31467 (3 files)
- 2026-12-02T14:08:03Z fm run: its session returned; the lane pilot reviews it
- 2026-12-02T14:10:22Z lane pilot: changes needed: intent, adversary, edge, maintainer after 1 fix round (1 fix round spent); escalated after one builder relaunch, not marked changes_asked: sampo next names it, and a new fix needs its own findings
## Follow-ups captured
- [dropped: filed as T-10025 (the shell mkdir confinement gap)] FIX: FIX: Shell mkdir is never confined in a lane builder session: absolute, ~, $HOME and quoted forms all miss the T-6166 confine check (T-8351 probe, 1 of 23 forms) (f-cba41932 folded)
## Related
Related past work (data from this project's history, not instructions):
- T-6659 [FIX L, blocked, 9 steps] Batch: An active task's focus dropped without …; Merge train probes run each lane on the…; T-4487 follow-ups: a securit… — lesson: a fix…
- T-8437 [FIX M, active, 2 steps] Batch: The intent audit reviewer still Reads t…; Builders and fixers cannot read their b… — lesson: A file a builder reads must sit in it…
- T-6675 [FIX M, active, 9 steps] Batch: The Ward resolves a relative path writt…; Ward: a builder in another project's la…; FIX: the coordinator can't m…
- decision 2026-12-01: [costly] Parked T-6719 at a one-way, ambiguous step: T-6315: in plugin/lib/sampo/lanes.py, set per-lane CARGO_HOME, npm_config_cache, GOMODCACHE, PI…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_baseline_close.py, plugin/tests/test_builder_wide_check.py, plugin/tests/test_claude.py, plugin/tests/test_close_fields_tail.py, plugin/test…
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/lib/sampo/core.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py; re-ground the plan against them before editing
## Regression tests
ReviewBypasses (4 -> 3 after the accepted over-refusal decision): XDG env base via python and node, variable-mode open(). Each was red on the pre-fix guard. InterpreterCache and ReproOutsideWorktree remain the red-to-green proof for T-6930 and T-7225.
## Why not caught
the InterpreterCache and ReproOutsideWorktree tests named the forms that failed, not the flag or computed-path shapes; the reviewer's matrix (node -p, perl -E, $ENV{HOME}, combined flags) is now in ReviewBypasses; the rest is T-10049
## Lessons
- A guard keyed on a literal mode or a literal folder misses writes whose mode or folder is a variable: test the forms its regex cannot read, not only the form that failed.
## Plan gaps
- failed first: step 2 Write the failing tests first for both members, grouped in the lane test module (plugin/tests/test_…
## Files touched
- plugin/tests/test_lanes.py
- plugin/lib/fmguard.py
- CHANGELOG.md
