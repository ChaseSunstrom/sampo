---
id: T-6129
type: FIX
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: baseline
created: 2026-11-23T03:33:37Z
updated: 2026-11-23T04:13:07Z
asked: derived
trigger: baseline
trigger_key: e7bf3bcd78310e0b
baseline: true
builder_model: haiku
base: 017486b794e4bd9fa85092ac316edddd6c94d6c1
base_tree: 2bc0b2a8df9d11e280b6960c767e510f984f3b58
predict_minutes: 42
predict_attempts: 1
plan0_at: 2026-11-23T03:37:56Z
plan0_scope: []
builder_returned: 2026-11-23T03:54:23Z
pilot_for: 2026-11-23T03:54:23Z
pilot_done_for: 2026-11-23T03:54:23Z
pilot_done_tip: 9635b4aba691401833c269e5bdeb0910c68b77e4
pilot_outcome: exception
reviewed_tip: 9635b4aba691401833c269e5bdeb0910c68b77e4
ptier: normal
ptier_why: claimed M; 8 files; no linked test for plugin/lib/sampo/cost.py, plugin/lib/sampo/recall.py
accepted_tip: 9635b4aba691401833c269e5bdeb0910c68b77e4
accepted_at: 1795406086.5
lane_stop: merged 2026-11-23T04:01:38Z
verified: strong
unproven: [meaning]
---
# Baseline red: `python3 plugin/tests/run.py -j 6` fails…
## Raw request
> Baseline red: `python3 plugin/tests/run.py -j 6` fails test_board_posture.BoardPosture.test_tripwire_reads_detached_when_background_is_allowed, test_board_posture.BoardPosture.test_tripwire_starts_at_most_four_readers_at_once, test_bookkeeping.FinishGaps.test_a_refused_field_naming_a_section_says_how_to_fill_it, test_clock_windows.ClockWindows.test_no_raw_datetime_now_in_the_windowed_readers, test_cloned_config.ClonedConfig.test_settings_commands_and_unread_files_come_first, test_design_lint.Site.test_foremans_own_site_is_clean …. Captured by sampo check: the gates are red, so fix this before new work (it may not be this task's doing).
## Interpretation
The ship's full suite (snapshot 37625d716) was red in 16 classes; re-run on trunk HEAD 5e4478142 at 21:40, 13 are still red (KalevalaStep and BoardPosture pass now). Verify-behind has not settled any merge since T-3739's revert, so these reds entered unverified. This part: test_clock_windows.ClockWindows (a raw datetime.now( in cost.py's windowed readers), test_state_write_inventory (a new real-home derivation not in the reviewed list), test_cloned_config.ClonedConfig, test_bookkeeping.FinishGaps, test_which.Which, test_misses_why.Why, test_learning2.Lesions. Reading 1 (chosen): for each class find the merge that turned it red (git log -S on the asserted string, or run the class on the merge's parents), decide which side is right from that merge's task brief, and fix the code (or update the test only when the merge's brief changed the behaviour on purpose, saying so in the commit). Reading 2: mark them known-red; ruled out, the ship and verify need a green trunk.
## Assumptions (confidence)
## Acceptance criteria
- [x] the seven classes pass on the lane tip merged with trunk, with no test's intent weakened (an updated assertion names the brief that changed the behaviour) — verify with `python3 plugin/tests/run.py test_clock_windows test_state_write_inventory test_cloned_config test_bookkeeping.FinishGaps test_which test_misses_why test_learning2.Lesions`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: run.py's run-cache records (which tree first failed each class), git log -S on the asserted string, and each culprit merge's brief. Bisect each class to its merge and fix the side that is wrong, one commit per class naming the culprit merge's task. fails if: two classes share one cause: the second fix becomes a no-op and the commit says so. 2) Revert the culprit merges. fails if: they carry wanted features; a revert is the last resort only for a class whose fix is not clear in 3 tries. 3) Do less: fix only the classes the ship names first. fails if: the ship refuses again on the rest. Choice 1 (80%).
## Risks and rollback
## Execution prompt
## Steps
1. [x] for each class: run it on trunk to see the failure, find the culprit merge (git log -S / parents), read its brief
2. [x] fix each class, one commit per class naming the culprit task; run the seven classes plus test_left_out test_docs
## Resume here
<!-- auto -->
- 2026-11-23T03:48:44Z steps 2/2 done
- git: worktree-agent-af439ea455bd2f36f; 1 uncommitted: plugin/lib/sampo/selfaware.py
- touched since last checkpoint: plugin/lib/sampo/recall.py, plugin/tests/test_bookkeeping.py, plugin/tests/test_state_write_inventory.py, plugin/tests/state_write_pins.json, plugin/lib/sampo/selfaware.py
## Docs impact
none: test-only changes plus two code fixes (cost.py native_series, recall.can), no doc states what they changed
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_clock_windows test_state_write_inventory test_cloned_config test_bookkeeping.FinishGaps test_which test_misses_why test_learning2.Lesions` → ✗ exit 1 · ... [19997 characters truncated] ... / {"cd", "set", "export"}\n_SHELL_ARG = re.compile(r"-\\S*|\\d+[smhd]?|[A-Za-z_]\\w*=\\S*")  # a wrapper\'s optio … ) for x in v)\n    if isinstance(v, dict):\n        for key in ("content", "text", "blockingError"):\n            if key in v:\n                return _field(v[key])\n        return len(json.dumps(v))\n    return 0\n\n\n# T-4830: the fields whose text a context holds, by attachment type; a type not here counts its non-metadata fields\n_MODEL_FIELDS = {\n    "skill_listing": ("content",),\n    "instructions": ("content", "files"),\n    "queued_ [ran] [tree 5c317a44a446] [world c30dcdb9a4] (2026-11-23T03:38:34Z)
- (step 1) `python3 plugin/tests/run.py test_which test_bookkeeping.FinishGaps` → ✗ exit 1 · Ran 28 tests in 12.1s (6 jobs, 16 at a time; slowest: Which 3s, FinishGaps 2s, ToolsTools 0s; cpu 14.5 s); 13 more green in the cache / FAILED (2 classes: test_which.Which, test_bookkeeping.FinishGaps) [ran] [tree 75492cc5334f] [world c30dcdb9a4] (2026-11-23T03:43:49Z)
- (step 1) `python3 plugin/tests/run.py test_which test_bookkeeping.FinishGaps` → exit 0 · Ran 28 tests in 37.2s (6 jobs, 16 at a time; slowest: Which 6s, FinishGaps 5s, ToolsTools 1s; cpu 26.8 s; waited 7 s of 37 s wall for a slot (20%), 28 s summed over jobs); 13 more green in the cache / OK [ran] [tree ad586d4b9eb6] [world c30dcdb9a4] (2026-11-23T03:45:40Z)
- (step 2) `python3 plugin/tests/run.py test_state_write_inventory` → exit 0 · Ran 7 tests in 9.5s (7 jobs, 16 at a time; slowest: StateWriteInventory.test_every_real_home_derivation_in_the_library_is_reviewed 5s, StateWriteInventory.test_the_walk_finds_a_nested_function_and_a_class_method_by_name 0s, StateWriteInventory.test_a_mention_of_the_env_name_that_does_not_read_it_is_not_routing 0s; cpu 9.4 s) / OK [ran] [tree 3523572ae5a4] [world c30dcdb9a4] (2026-11-23T03:47:08Z)
- (ac 1) `python3 plugin/tests/run.py test_clock_windows test_state_write_inventory test_cloned_config test_bookkeeping.FinishGaps test_which test_misses_why test_learning2.Lesions` → exit 0 · Ran 22 tests in 44.1s (7 jobs, 16 at a time; slowest: FinishGaps 6s, ClockWindows 5s, ClonedConfig 5s; cpu 40.3 s); 70 more green in the cache / OK [ran] [tree 9e7a3bac89e5] [world c30dcdb9a4] (2026-11-23T03:51:53Z)
- `python3 plugin/tests/run.py test_clock_windows test_state_write_inventory test_cloned_config test_bookkeeping.FinishGaps test_which test_misses_why test_learning2.Lesions` → ✗ exit 1 · Ran 77 tests in 55.1s (65 jobs, 16 at a time; slowest: StateWriteInventory 9s, ClonedConfig 4s, FinishGaps.test_a_red_step_is_re_run_at_close_and_closes_once_its_command_passes 1s; cpu 69.2 s); 15 more green in the cache / FAILED (3 classes: test_state_write_inventory.StateWriteInventory, test_clock_windows.ClockWindows.test_no_raw_datetime_now_in_the_windowed_readers, test_which.Which.test_an_action_choice_is_found_as_its_own_command) (start tree + this task's tests) [ran] [tree 9e7a3bac89e5] [world c30dcdb9a4] (2026-11-23T03:53:15Z)
- `python3 plugin/tests/run.py test_clock_windows test_state_write_inventory test_cloned_config test_bookkeeping.FinishGaps test_which test_misses_why test_learning2.Lesions` → exit 0 · Ran 3 tests in 19.7s (3 jobs, 16 at a time; slowest: Snapshots 0s, State 0s, Extract 0s; cpu 18.2 s); 89 more green in the cache / OK [ran] [tree 9e7a3bac89e5] [world c30dcdb9a4] (2026-11-23T03:53:15Z)
- (step 2) `python3 plugin/tests/run.py test_left_out test_docs` → exit 0 · Ran 130 tests in 21.6s (32 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 6s, DocsProof 3s, DocsImpactResolve 3s; cpu 33.2 s); 12 more green in the cache / OK [ran] [tree 9e7a3bac89e5] [world c30dcdb9a4] (2026-11-23T03:53:41Z)
- (step 2) `python3 plugin/tests/run.py test_run -k EnvClassified` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: EnvClassified 0s; cpu 1.2 s) / OK [ran] [tree 9e7a3bac89e5] [world c30dcdb9a4] (2026-11-23T03:53:44Z)
- (audit intent) `read the 8-file diff: two code fixes (cost.native_series uses c.clock, recall.can counts every name word) and test updates each naming its culprit merge` → each change follows its culprit's brief; no assertion weakened [tree 9e7a3bac89e5] (2026-11-23T03:54:45Z)
- (audit edge) `recall.can scoring: a multi-word command name now outranks its single-word parent; ties still go to the shorter name` → matches the which test's intent [tree 9e7a3bac89e5] (2026-11-23T03:54:45Z)
- (ac 1) `python3 plugin/tests/run.py test_clock_windows test_state_write_inventory test_cloned_config test_bookkeeping.FinishGaps test_which test_misses_why test_learning2.Lesions` → exit 0 · Ran 92 tests in 48.7s (61 jobs, 16 at a time; slowest: StateWriteInventory.test_every_real_home_derivation_in_the_library_is_reviewed 12s, Which 8s, FinishGaps 8s; cpu 70.8 s; waited 10 s of 49 s wall for a slot (21%), 85 s summed over jobs) / OK [ran] [tree 38623f1b7119] [world c30dcdb9a4] (2026-11-23T04:02:45Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 9635b4aba)` → as recorded before the merge, after lane tip 9635b4aba [tree 38623f1b7119] (2026-11-23T04:02:45Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 9635b4aba)` → as recorded before the merge, after lane tip 9635b4aba [tree 38623f1b7119] (2026-11-23T04:02:45Z)
## Log
- 2026-11-23T03:33:37Z created
- 2026-11-23T03:36:24Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6129.builder.md
- 2026-11-23T03:37:56Z focused
- 2026-11-23T03:37:56Z predicted from its closes: 42 min, 1 attempt(s)
- 2026-11-23T03:54:23Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught, lenses
- 2026-11-23T03:54:24Z lane pilot: a git attributes file names a driver: .gitattributes sets merge=sampo-map, which the git config defines (git would run it in the pilot's own calls)
- 2026-11-23T04:01:38Z merged worktree-agent-af439ea455bd2f36f in merge train
- 2026-11-23T04:02:55Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-23T04:03:02Z done
- 2026-11-23T04:03:02Z land: close commit pending
- 2026-11-23T04:13:06Z committed 3863086c8 (1 file)
- 2026-11-23T04:13:07Z land: close committed
- 2026-11-23T04:13:07Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-af439ea455bd2f36f
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6097 [FIX M, done, 2 steps] Ship from the verify records: the ship pushes the newest trunk commit whose full suite… — lesson: a ship's cost is the suite it reruns: rea…
- T-5518 [FIX M, done, 3 steps] FIX: one red behind-verify whose automatic revert conflicted stopped every land for… — lesson: A gate that blocks all work must be able to …
- T-5506 [FIX M, done, 3 steps] Trunk is red in five places, which makes every lane's run noisy and starts bisects:… — lesson: A red trunk class that every builder notices…
- decision 2026-11-19: T-5365: a train's confirm after a lane is left out reruns only the red names (and flaky ones) and the other gates whole, no longer every test the le…
## Close fields
CHANGELOG: The seven test classes red on trunk pass again: their stubs, pins and expectations now follow the commits that moved them (T-6129)
TITLE: Baseline green: seven red test classes follow their culprit commits (T-6129)
LESSON: A test that depends on a row's position or on a default switch breaks when a later commit adds a row or a gate: pick the row by its content and turn the user's switch on inside the test.
NUMBERS: none: pass or fail only, no metric measured
DOCS: none: test-only changes plus two code fixes (cost.py native_series, recall.can), no doc states what they changed
WHY-NOT-CAUGHT: none: each culprit landed on a lane that ran only its own affected classes, and no gate ran the seven classes on the merged tip after a later commit moved them
LENSES: cost: none at runtime; error: test-only, fails closed; races: none; test: test_misses_why false-abstain fails without f94fc5009; input: none new, the stub reads only the judge's own prompt rows.
## Measurements
none: pass or fail only, no metric measured
## Why not caught
none: each culprit landed on a lane that ran only its own affected classes, and no gate ran the seven classes on the merged tip after a later commit moved them
## Lessons
- A test that depends on a row's position or on a default switch breaks when a later commit adds a row or a gate: pick the row by its content and turn the user's switch on inside the test.
## Plan gaps
- failed first: step 1 for each class: run it on trunk to see the failure, find the culprit merge (git log -S / parents), …
## Files touched
- .fm-scratch/probe_which.py
- plugin/lib/sampo/cost.py
- plugin/tests/test_cloned_config.py
- plugin/lib/sampo/recall.py
- plugin/tests/test_bookkeeping.py
- plugin/tests/test_state_write_inventory.py
- plugin/tests/state_write_pins.json
- plugin/lib/sampo/selfaware.py
- plugin/tests/test_misses_why.py
- plugin/tests/test_learning2.py
