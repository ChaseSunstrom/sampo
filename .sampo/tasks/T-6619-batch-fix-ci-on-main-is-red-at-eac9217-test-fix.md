---
id: T-6619
type: FIX
tier: M
status: planned
priority: normal
scope: [.github/workflows/test.yml, MASTER.md, docs/map/files-lib-3.md, plugin/tests/test_guard.py, plugin/tests/test_discovered_fold.py, plugin/lib/sampo/triggers.py, plugin/tests/test_lanepilot_trigger.py]
depends_on: []
source: discovered
created: 2026-11-26T01:49:40Z
updated: 2026-12-03T06:03:13Z
asked: derived
batch: [T-3169, T-3211, T-3214, T-3217, T-3225, T-3239, T-3250, T-3264]
plan_verify: [python3 -m pytest -q, python3 -c "import yaml; yaml.safe_load(open('.github/workflows/test.yml'))"]
builder_model: haiku
review_freed: 2026-11-28T05:12:19Z
lane_branch: foreman/T-6619
base: 3844b4de3d34b38ef7420fa710c8b8602740703b
base_tree: dabc5ef59526afc4ac6971e4a9e9dd8886688a16
lane_born: 2026-12-02T09:49:01Z
predict_minutes: 44
predict_attempts: 1
plan0_at: 2026-12-02T09:49:06Z
plan0_scope: [.github/workflows/test.yml]
recoveries: [run_unfinished@2026-12-02T10:49:24Z, run_unfinished@2026-12-02T17:14:36Z]
run_kept: ~/.claude/foreman.lanes/T-6619
resume_model: sonnet
---
# Batch: FIX: CI on main is red at eac9217 (test…; FIX: CI on main is red at 62b6700 (test…; FIX: CI on main is red at 9f…
## Raw request
> T-3169: FIX: CI on main is red at eac9217 (tests)
> CONTEXT: found by the session-start sweep (T-1810): https://github.com/ChaseSunstrom/sampo/commit/eac9217ac8eccedf7d17e2ff93af7b50381a5308
> CI-red: eac9217ac8eccedf7d17e2ff93af7b50381a5308
> T-3211: FIX: CI on main is red at 62b6700 (tests)
> CONTEXT: found by the session-start sweep (T-1810): https://github.com/ChaseSunstrom/sampo/commit/62b670013d3d3c9d2004649ed7ef149d1ab452f9
> CI-red: 62b670013d3d3c9d2004649ed7ef149d1ab452f9
> T-3214: FIX: CI on main is red at 9f9808e (tests)
> CONTEXT: found by the session-start sweep (T-1810): https://github.com/ChaseSunstrom/sampo/commit/9f9808e9c620928b697de7a21e7b7fe06c40fa6a
> CI-red: 9f9808e9c620928b697de7a21e7b7fe06c40fa6a
> T-3217: FIX: CI on main is red at 946ea7e (tests)
> CONTEXT: found by the session-start sweep (T-1810): https://github.com/ChaseSunstrom/sampo/commit/946ea7e7a64f51dbedf091baabad274b4e8d0f1b
> CI-red: 946ea7e7a64f51dbedf091baabad274b4e8d0f1b
> T-3225: FIX: CI on main is red at 264c4b0 (tests)
> CONTEXT: found by the session-start sweep (T-1810): https://github.com/ChaseSunstrom/sampo/commit/264c4b024a95906630c226329066e4ff1cc5ec7e
> CI-red: 264c4b024a95906630c226329066e4ff1cc5ec7e
> T-3239: FIX: CI on main is red at da0207d (tests)
> CONTEXT: found by the session-start sweep (T-1810): https://github.com/ChaseSunstrom/sampo/commit/da0207d52d95ffeb156910031c0c6c1f332ccdf7
> CI-red: da0207d52d95ffeb156910031c0c6c1f332ccdf7
> T-3250: FIX: CI on main is red at a7def5f (tests)
> CONTEXT: found by the session-start sweep (T-1810): https://github.com/ChaseSunstrom/sampo/commit/a7def5f8eb7688f7691e584d5dbea37328952789
> CI-red: a7def5f8eb7688f7691e584d5dbea37328952789
> T-3264: FIX: CI on main is red at 10f14d7 (tests)
> CONTEXT: found by the session-start sweep (T-1810): https://github.com/ChaseSunstrom/sampo/commit/10f14d7ab4ec1b35c637334abfda2b32257f13f2
> CI-red: 10f14d7ab4ec1b35c637334abfda2b32257f13f2
## Interpretation
Reading 1 (chosen): one FIX batch of eight stale CI-red reports on main: T-3169 (eac9217), T-3211 (62b6700), T-3214 (9f9808e), T-3217 (946ea7e), T-3225 (264c4b0), T-3239 (da0207d), T-3250 (a7def5f), T-3264 (10f14d7). Each report names only a commit and 'tests', no failing test. Reproduce at HEAD with the three CI shards from .github/workflows/test.yml; fix each red class that still reproduces, in its own test; for each member record the HEAD result and the commit where its red went green, then close it. Reading 2: fix each named commit's red; ruled out because the commits are old and the sweep's own record shows the classes green at HEAD. Reading 3: close all eight as stale without running; ruled out because the shards are the cheapest real check. Scope is .github/workflows/test.yml as declared; a fix in a test module widens scope with a logged reason.
## Assumptions (confidence)
## Acceptance criteria
- [ ] shard 1 of 3 is green at HEAD, or each red class it names is fixed in its own test — verify with `python3 plugin/tests/run.py --shard 1/3 --deadline 1380 --timeout 480`
- [ ] shard 2 of 3 is green at HEAD, or each red class it names is fixed in its own test — verify with `python3 plugin/tests/run.py --shard 2/3 --deadline 1380 --timeout 480`
- [ ] shard 3 of 3 is green at HEAD, or each red class it names is fixed in its own test — verify with `python3 plugin/tests/run.py --shard 3/3 --deadline 1380 --timeout 480`
- [ ] all eight member reports carry a HEAD result and a green commit in research/T-6619-ci-sweep.md — verify with `test $(grep -c '^- T-' research/T-6619-ci-sweep.md) -eq 8`
## Non-goals
## Approach (options → choice → why)
1. use what exists: the sharded run (python3 plugin/tests/run.py --shard N/3) that CI runs, and the failing class names it prints; fix only the classes that reproduce at HEAD. fails if a shard is red only from timing, so a fix hides a deadline problem. 2. do less: rerun the shards and close the reports as stale if all green; likely outcome: green, with no code change. 3. raise the shard deadline; fails if it raises the CI limit without a red class to justify it. Choice 1 (80%): it checks each report against HEAD with the real runner, and only a class that still fails gets a fix.
## Risks and rollback
Blast radius (sampo graph blast): unknown, no co-change history for .github/workflows/test.yml.
## Execution prompt
## Steps
1. [x] Reproduce: run the three CI shards at HEAD and record each red class by name
2. [x] For each red class still failing: a red test first, then the fix in its owner module
3. [ ] Stale reports: write research/T-6619-ci-sweep.md with one line per member: the HEAD result and the commit where its red went green  <- CURRENT
4. [ ] Re-run the three shards after the fixes
5. [ ] Close: sampo task finish T-6619 with the lens edge: a red that only appears under the shard deadline is reported, not hidden
## Resume here
<!-- auto -->
- 2026-12-02T10:40:36Z step 2/5: For each red class still failing: a red test first, then the fix in its owner module
- git: foreman/T-6619; 2 uncommitted: MASTER.md, plugin/tests/test_guard.py
- touched since last checkpoint: MASTER.md, ~/.cache/claude-ops/T-6619/probe_interp.py, ~/.cache/claude-ops/T-6619/probe_units.py, ~/.cache/claude-ops/T-6619/probe_case.py, ~/.cache/claude-ops/T-6619/probe_draft.py, plugin/tests/test_guard.py
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py --shard 1/3 --deadline 1380 --timeout 480 (also 2/3, 3/3; logs ~/.cache/claude-ops/T-6619/shard{1,2,3}.log)` → HEAD 3844b4de3d, loaded box (load ~40): all 3 shards hit the 1380s deadline (ran 637/993/816 tests, ~1200 classes not run each). Red at HEAD: test_discovered_fold.Fold (9 tests, shard 1); test_lanepilot_trigger.LanePilot (8 failures + 1 error, shard 2); test_guard.KnownVars.test_every_sampo_option_that_takes_a_command_is_refused_or_exempt (shard 2; 'sampo bench hooks --hook rm -rf' unguarded); test_map_room.MapRoom.test_every_index_line_in_the_file_map_is_160_characters_or_fewer (shard 3; MASTER.md line 82 is 257 chars). Also seen in a small rerun: test_guard.InterpreterWrites.test_an_uppercase_variable_or_and_chain_before_a_heredoc (not in shard logs; flaky?). Deadline kills (timing, not red): test_lanes.Lanes, test_lane_train.Train, test_fast_equiv.Installer, test_smith_unprovable.Unprovable, test_proof.Proof, test_train_worktree_gone.SideTrees [tree dabc5ef59526] (2026-12-02T10:35:15Z)
- (step 2) `python3 -m pytest -q plugin/tests/test_guard.py plugin/tests/test_discovered_fold.py plugin/tests/test_lanepilot_trigger.py plugin/tests/test_map_room.py` → exit 0 · ................................................................  [100%] / 556 passed, 8155 subtests passed in 94.11s (0:01:34) [ran] [tree 4ef88b57709f] [world c30dcdb9a4] (2026-12-02T10:49:45Z)
- (step 2) `python3 -c "import yaml; yaml.safe_load(open('.github/workflows/test.yml'))"` → ✗ exit 1 (never ran: no yaml) · ^^^^^^^^^^^ / ModuleNotFoundError: No module named 'yaml' [ran] [tree 4ef88b57709f] [world c30dcdb9a4] (2026-12-02T10:51:31Z)
- (step 2) `uv run --quiet --with pyyaml python3 -c "import yaml; yaml.safe_load(open('.github/workflows/test.yml'))"` → exit 0 · (no output) [ran] [tree 4ef88b57709f] [world c30dcdb9a4] (2026-12-02T11:13:28Z)
- (step 2) `python3 -m pytest -q -p no:cacheprovider plugin/tests/test_discovered_fold.py plugin/tests/test_lanepilot_trigger.py plugin/tests/test_guard.py plugin/tests/test_map_room.py` → exit 0 · ..............................  [100%] / 556 passed, 8155 subtests passed in 91.70s (0:01:31) [ran] [tree 4ef88b57709f] [world c30dcdb9a4] (2026-12-02T11:15:01Z)
## Log
- 2026-11-26T01:49:40Z created
- 2026-11-27T04:28:51Z planning pass: scope .github/workflows/test.yml
- 2026-11-27T04:46:38Z lane: ~/.claude/foreman.lanes/T-6619 on foreman/T-6619
- 2026-11-27T04:48:39Z lane removed: ~/.claude/foreman.lanes/T-6619
- 2026-11-27T04:48:48Z blocked: fm run: no progress in its lane (exit 0)
- 2026-11-27T04:59:56Z unblocked: blocked review: capacity is never a block (the reason read as capacity only, 95%)
- 2026-11-27T05:14:07Z lane: ~/.claude/foreman.lanes/T-6619 on foreman/T-6619
- 2026-11-27T05:14:59Z lane removed: ~/.claude/foreman.lanes/T-6619
- 2026-11-27T05:15:08Z blocked: fm run: no progress in its lane (exit 0)
- 2026-11-28T05:12:25Z unblocked: blocked review: capacity is never a block (the reason read as capacity only, 98%)
- 2026-12-02T09:49:01Z lane: ~/.claude/foreman.lanes/T-6619 on foreman/T-6619
- 2026-12-02T09:49:06Z focused
- 2026-12-02T09:49:06Z predicted from its closes: 44 min, 1 attempt(s)
- 2026-12-02T09:59:46Z step 1: 3 shards queued on the machine suite lock behind a ship suite (pid 118972, 90 min, 6 children progressing, load ~40); waiting, not killing it
- 2026-12-02T10:35:29Z set scope=['.github/workflows/test.yml', 'MASTER.md', 'docs/map/files-lib-3.md']
- 2026-12-02T10:35:33Z scope widened to MASTER.md (+ docs/map shard): the map-room red is a 257-char index line in MASTER.md, cut to its first words and shard link; full text stays in docs/map/files-lib-3.md (the lib's shard)
- 2026-12-02T10:36:54Z set scope=['.github/workflows/test.yml', 'MASTER.md', 'docs/map/files-lib-3.md', 'plugin/tests/test_guard.py']
- 2026-12-02T10:36:55Z scope widened to plugin/tests/test_guard.py: KnownVars red is 'bench hooks --hook' (a hook name, its help says PreToolUse:Bash), added to _CMD_EXEMPT with its reason
- 2026-12-02T10:43:05Z set scope=['.github/workflows/test.yml', 'MASTER.md', 'docs/map/files-lib-3.md', 'plugin/tests/test_guard.py', 'plugin/tests/test_discovered_fold.py']
- 2026-12-02T10:43:06Z set scope=['.github/workflows/test.yml', 'MASTER.md', 'docs/map/files-lib-3.md', 'plugin/tests/test_guard.py', 'plugin/tests/test_discovered_fold.py', 'plugin/lib/sampo/triggers.py']
- 2026-12-02T10:43:07Z scope widened: test_discovered_fold.py and triggers.py: the Fold reds are T-6991's topic-word rule (_place) that no fold test was updated for; the fix is in triggers._place (a named file's stem counts as a topic word), the test is the owner's
- 2026-12-02T10:44:17Z set scope=['.github/workflows/test.yml', 'MASTER.md', 'docs/map/files-lib-3.md', 'plugin/tests/test_guard.py', 'plugin/tests/test_discovered_fold.py', 'plugin/lib/sampo/triggers.py', 'plugin/tests/test_lanepilot_trigger.py']
- 2026-12-02T10:44:18Z scope widened: test_lanepilot_trigger.py: LanePilot's 9 reds are T-6966's fail-closed tip read (run returns unreadable with no pinned lane tip); setUp pins the tip, the owner's test
- 2026-12-03T06:03:13Z lane removed: ~/.claude/foreman.lanes/T-6619 (branch foreman/T-6619 kept: not merged); ended 2 leftover processes: bash, sleep
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6643 [FIX M, blocked, 4 steps] Batch: FIX: CI on main is red at 8709641 (test…; FIX: CI on main is red at 4277346 (test…; FIX: CI on main is red at 48… — lesson: a new…
- T-8356 [FIX M, blocked, 5 steps] Batch: FIX: CI on main is red at c6f78e5 (test…; FIX: CI on main is red at bb250ca (test…; FIX: CI on main is red at 4a…
- T-6716 [FIX M, done, 3 steps] Batch: 'fixed' is reported without checking th…; The friction digest reports a swallowed…; Friction's 'notes repeated 3… — lesson: A lane s…
- decision 2026-11-30: T-8339: the hooks.py base and my change both fail the same test_hooks classes (PluginPins, StopOnlyWaits) and test_lanes (BaseTree, LaneRecovery, Ta…
- the similar finished task took 3 steps
- likely tests for the scope: plugin/tests/test_ci_matrix.py, plugin/tests/test_ci_shards.py, plugin/tests/test_docs.py, plugin/tests/test_exam.py, plugin/tests/test_macos_portable.py, plugin/tests/test_scene.py, plugin/tests/tes…
