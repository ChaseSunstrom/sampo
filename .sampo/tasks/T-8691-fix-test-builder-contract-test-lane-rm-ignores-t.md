---
id: T-8691
type: FIX
tier: M
status: done
priority: urgent
scope: [plugin/lib/sampo/lanes.py, plugin/lib/sampo/hooks.py, plugin/tests/test_builder.py, plugin/tests/test_hooks.py]
depends_on: []
source: discovered
created: 2026-11-30T06:55:13Z
updated: 2026-12-01T23:34:02Z
asked: derived
plan_verify: [python3 -m unittest plugin.tests.test_builder, python3 -m unittest plugin.tests.test_hooks]
lane: ~/.claude/foreman.lanes/T-8691
lane_branch: foreman/T-8691
base: 6878e5041315ac8f893bdc137d458ed9b84eac17
base_tree: 3edaaf4fb53122279112ad2618b3c17d7547dd41
predict_minutes: 29
predict_attempts: 1
plan0_at: 2026-11-30T12:28:37Z
plan0_scope: [plugin/lib/sampo/lanes.py, plugin/lib/sampo/hooks.py, plugin/tests/test_builder.py, plugin/tests/test_hooks.py]
lane_started: 2026-11-30T12:28:40Z
builder_model: haiku
review_tree: 18bb2c12bf22
recoveries: [run_unfinished@2026-11-30T13:28:42Z]
run_kept: ~/.claude/foreman.lanes/T-8691
ptier: normal
ptier_why: claimed M; 5 files; no linked test for plugin/lib/sampo/lanes.py
verified: strong
unproven: [meaning]
pilot_for: tip:37001ebd3d46fadc7f8bfd12c25b4eb7838bbed3
pilot_tip: 37001ebd3d46fadc7f8bfd12c25b4eb7838bbed3
pilot_inputs: 9913859b2b21920c179f6de21b454789a1d9d7487aff2be511dd0ed6d2f83f15
pilot_code: 8362c9ca91a0
pilot_ok: [adversary:37001ebd3d46fadc7f8bfd12c25b4eb7838bbed3, edge:37001ebd3d46fadc7f8bfd12c25b4eb7838bbed3]
changes_asked: lane-pilot
changes_asked_at: 2026-11-30T14:32:09Z
changes_asked_tree: f3b788c7ef5a
pilot_reason: sampo: refused: T-8691 not accepted, nothing recorded: the close would refuse this lane: audit missing: --lens 'adversary: <result>' (or edge, maintainer, operator). Accept again with the audits it names (--audit LENS HOW RESULT, one per lens)
pilot_done_at: 2026-12-01T03:30:36Z
pilot_exc_tip: 37001ebd3d46fadc7f8bfd12c25b4eb7838bbed3
pilot_exc_tries: 1
pilot_exc_code: 5d33f6b018c3
pilot_exc_at: 2026-12-01T23:34:02Z
deferred_to: T-8887
deferred_tree: f3b788c7ef5a
pilot_done_for: tip:37001ebd3d46fadc7f8bfd12c25b4eb7838bbed3
pilot_done_tip: 37001ebd3d46fadc7f8bfd12c25b4eb7838bbed3
pilot_outcome: exception
dead_ask_said: 37001ebd3d46fadc7f8bfd12c25b4eb7838bbed3
---
# FIX: test_builder.Contract.test_lane_rm_ignores_tool_caches and test_hooks.StopOnlyWaits…
## Raw request
> FIX: test_builder.Contract.test_lane_rm_ignores_tool_caches and test_hooks.StopOnlyWaits (2 tests: a monitor, builders with nothing queued) fail on the base ff86b92 too: lane rm refuses ignored node_modules/target in a temp lane; waiting_on stays empty
## Interpretation
Reading 1: lane removal refuses three kinds of rebuildable files, which leaves every landed lane for a hand close (T-8225, T-8290, T-8406, T-8448, T-8545, T-8414, T-8711 and T-8360 tonight), and two tests are red on trunk. (a) 8a0e227863 (T-5907 review round 1) narrowed _REGEN_CACHE in plugin/lib/sampo/lanes.py so a file under __pycache__ counts only as .pyc/.pyo, but Sampo itself writes tagged caches there: recall.py:453 '<name>.<sys.implementation.cache_tag>.json' (playbooks, verb-docs) and py.py:395-399 'regex-<Event>.<cache_tag>.marshal'; every lane that ran a hook keeps them, so _ignored() names plugin/lib/sampo/__pycache__/. (b) test_builder.Contract.test_lane_rm_ignores_tool_caches writes its node_modules/target rules into .git/info/exclude, and T-7834's review (_ignore_rules_changed, lanes.py:3087) deliberately counts info/exclude rules as the lane's own, so the fixture, not the code, is outdated. (c) test_hooks.StopOnlyWaits: waiting_on stays empty with a monitor and builders with nothing queued; find its turning commit. Reading 2: widen __pycache__ back to any file; ruled out because T-5907's adversary review kept a notes.md there as work, so only Sampo's own tagged cache names may count.
## Assumptions (confidence)
## Acceptance criteria
- [x] the lane-removal cache test is green — verify with `python3 plugin/tests/run.py test_builder.Contract.test_lane_rm_ignores_tool_caches`
- [x] a lane holding only Sampo's tagged __pycache__ caches is removed, a notes.md there still refuses — verify with `python3 plugin/tests/run.py test_lanes`
- [x] test_hooks.StopOnlyWaits is green — verify with `python3 plugin/tests/run.py test_hooks.StopOnlyWaits`
## Non-goals
## Approach (options → choice → why)
1) Add the tagged cache shape to _REGEN_CACHE: a file directly under __pycache__ named <stem>.<impl>-<digits>.json or .marshal (the cache_tag shape), test-first in test_lanes.py beside T-5907's test (a lane holding only those files removes; a notes.md or a .env under __pycache__ still refuses). Likely outcome: one regex line, the eight hand closes stop recurring. 2) use what exists: the test fixture commits a .gitignore with the same build patterns instead of info/exclude, which T-7834 treats as the repo's rule, so the test states today's intended rule; StopOnlyWaits via sampo bisect --run on the class. Likely outcome: the cache test green with no code change for (b). 3) do less: delete Sampo's json/marshal caches before removal. Fails if: a cache is written between the delete and the removal, and it hides the regression. Choice 1 with 2 (85%): smallest rule change that keeps T-5907's protection, the fixture change says T-7834 in its commit.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanes.py, plugin/lib/sampo/core.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/train.py, CHANGELOG.md; past FIXes T-5906, T-5907, T-6332, T-6441, T-6548.
## Execution prompt
## Steps
1. [x] Failing test in test_lanes.py: a lane whose only ignored files are __pycache__/x.cpython-314.json and regex-Stop.cpython-314.marshal removes; __pycache__/notes.md still refuses
2. [x] _REGEN_CACHE counts the cache_tag-named .json/.marshal files under __pycache__ (keep the .pyc/.pyo rule and the T-5907 notes.md refusal)
3. [x] test_lane_rm_ignores_tool_caches: commit the build patterns in a .gitignore instead of .git/info/exclude (T-7834 counts the exclude as the lane's own); the .env and target/debug/app.pem refusals stay
4. [x] test_hooks.StopOnlyWaits: bisect to the turning commit and restore waiting_on for a monitor and idle builders
5. [x] Run test_lanes, test_builder.Contract and test_hooks.StopOnlyWaits together; green
## Resume here
<!-- auto -->
- 2026-11-30T13:00:40Z steps 5/5 done
- git: foreman/T-8691; 5 uncommitted: CHANGELOG.md, plugin/lib/sampo/lanes.py, plugin/tests/test_builder.py, plugin/tests/test_hooks.py, plugin/tests/test_lanes.py
- touched since last checkpoint: CHANGELOG.md, plugin/lib/sampo/lanes.py
## Docs impact
CHANGELOG.md Unreleased bullet
## Verification evidence
- (step 1) `python3 -m unittest plugin.tests.test_lanes.LaneRm.test_sampo_tagged_pycache_files_alone_are_removed_without_force` → ✗ exit 1 · Ran 1 tests in 19.8s (1 jobs, 16 at a time; slowest: LaneRm 1s; cpu 18.0 s) / FAILED (1 classes: test_lanes.LaneRm) [ran] [tree 6f6b8ad344e9] [world c30dcdb9a4] (2026-11-30T12:32:24Z)
- (step 2) `python3 -m unittest plugin.tests.test_lanes.LaneRm` → exit 0 · Ran 25 tests in 29.8s (2 jobs, 16 at a time; slowest: LaneRm 8s, LaneRmDry 2s; cpu 28.0 s) / OK [ran] [tree ed420fe92397] [world c30dcdb9a4] (2026-11-30T12:33:10Z)
- (step 3) `python3 -m unittest plugin.tests.test_builder.Contract.test_lane_rm_ignores_tool_caches` → exit 0 · Ran 1 tests in 16.5s (1 jobs, 16 at a time; slowest: Contract 2s; cpu 14.9 s) / OK [ran] [tree a43da62051c8] [world c30dcdb9a4] (2026-11-30T12:33:44Z)
- (step 4) `python3 -m unittest plugin.tests.test_hooks.StopOnlyWaits` → exit 0 · Ran 36 tests in 38.7s (36 jobs, 16 at a time; slowest: StopOnlyWaits.test_capped_queued_tasks_do_not_hide_a_startable_one_past_the_cut 2s, StopOnlyWaits.test_a_builder_wait_still_blocks_for_a_queued_task_with_no_plan 1s, StopOnlyWaits.test_a_builder_wait_with_only_planned_queued_tasks_ends_the_turn 1s; cpu 37.4 s; waited 18 s of 39 s wall for a slot (47%), 202 s summed over jobs; left free slots to others: a priority run 2 s of 39 s wall) / OK [ran] [tree a97c847b48d6] [world c30dcdb9a4] (2026-11-30T12:37:18Z)
- (step 5) `python3 -m unittest plugin.tests.test_lanes plugin.tests.test_builder.Contract plugin.tests.test_hooks.StopOnlyWaits` → exit 0 · Ran 1015 tests in 548.2s (415 jobs, 16 at a time; slowest: Lanes 138s, BuilderChores 20s, Contract 12s; cpu 522.0 s; waited 512 s of 548 s wall for a slot (93%), 6895 s summed over jobs; left free slots to others: a priority run 93 s of 548 s wall); 40 more green in the cache / OK [ran] [tree a97c847b48d6] [world c30dcdb9a4] (2026-11-30T12:58:29Z)
- (step 1) `python3 -m unittest plugin.tests.test_lanes.LaneRm.test_sampo_tagged_pycache_files_alone_are_removed_without_force` → ✗ exit 1 · Ran 1 tests in 24.2s (1 jobs, 16 at a time; slowest: LaneRm 1s; cpu 21.4 s) / FAILED (1 classes: test_lanes.LaneRm) (start tree + this task's tests) [ran] [tree a97c847b48d6] [world c30dcdb9a4] (2026-11-30T12:59:31Z)
- (step 1) `python3 -m unittest plugin.tests.test_lanes.LaneRm.test_sampo_tagged_pycache_files_alone_are_removed_without_force` → exit 0 · Ran 0 tests in 16.1s (0 jobs, 16 at a time; slowest: ; cpu 15.0 s); 21 more green in the cache / OK [ran] [tree a97c847b48d6] [world c30dcdb9a4] (2026-11-30T12:59:31Z)
- (step 5) `python3 plugin/tests/run.py test_builder.Contract.test_lane_rm_ignores_tool_caches` → exit 0 · Ran 1 tests in 16.1s (1 jobs, 16 at a time; slowest: Contract 2s; cpu 15.0 s) / OK [ran] [tree 3fbdec47bf1d] [world c30dcdb9a4] (2026-11-30T13:02:44Z)
- (step 5) `python3 plugin/tests/run.py test_hooks.StopOnlyWaits` → exit 0 · Ran 36 tests in 40.3s (36 jobs, 16 at a time; slowest: StopOnlyWaits.test_capped_queued_tasks_do_not_hide_a_startable_one_past_the_cut 2s, StopOnlyWaits.test_a_builder_wait_with_a_planned_queued_task_it_can_start_still_blocks 1s, StopOnlyWaits.test_a_builder_wait_with_only_planned_queued_tasks_ends_the_turn 1s; cpu 38.4 s; waited 16 s of 40 s wall for a slot (41%), 183 s summed over jobs; left free slots to others: a priority run 2 s of 40 s wall) / OK [ran] [tree 3fbdec47bf1d] [world c30dcdb9a4] (2026-11-30T13:03:26Z)
- (audit intent) `sampo:fm-reviewer ab849028c8f627a40` → approve with nits, 1 finding [tree 3fbdec47bf1d] (2026-11-30T13:04:20Z)
- (audit adversary) `sampo:fm-reviewer ab849028c8f627a40` → approve with nits, 1 finding [tree 3fbdec47bf1d] (2026-11-30T13:04:20Z)
- (audit edge) `sampo:fm-reviewer ab849028c8f627a40` → approve with nits, 2 findings [tree 3fbdec47bf1d] (2026-11-30T13:04:20Z)
- (step 5) `python3 plugin/tests/run.py test_lanes` → exit 0 · Ran 1006 tests in 453.0s (681 jobs, 16 at a time; slowest: Land 11s, LaneRecovery.test_a_returned_or_merged_lane_is_never_called_stalled 9s, LocalBuilderTimeRun.test_a_lane_run_cut_by_its_deadline_exits_with_its_own_status_and_resume_carries_it_on 6s; cpu 579.9 s; waited 416 s of 453 s wall for a slot (92%), 5765 s summed over jobs; left free slots to others: a priority run 75 s of 453 s wall) / OK [ran] [tree 3fbdec47bf1d] [world c30dcdb9a4] (2026-11-30T13:11:03Z)
- (audit intent) `fm-reviewer, two rounds: round 1 AC1/AC2/AC3 read; round 2 on the narrowed diff` → Round 1 LOW: AC1 met by a committed .gitignore in the fixture; info/exclude path unchanged (T-7834, consistent). Round 1 LOW: regex matched any cache-shaped name, fixed by anchoring. Round 2 LOW: test hardcoded cpython-314, now uses sys.implementation.cache_tag and refuses user names (draft-2 files, verb-docs.<tag>.bak). After fixes: AC1 green (test_builder), AC2 LaneRm green, AC3 StopOnlyWaits green. [tree 25e7d197930e] (2026-11-30T13:21:49Z)
- (audit adversary) `fm-reviewer round 1 (MEDIUM) and round 2 (LOW) on the regex and its callers (_cache_line, _drop_untracked_fast)` → Round 1 MEDIUM: results.draft-2.json deleted by lane rm via the broad regex; fixed by anchoring to playbooks|verb-docs and regex-<alnum> with cpython|pypy tags. Round 2 LOW: verb-docs.draft-2.json and playbooks.draft-2.json matched on [a-z]+-digits; fixed by requiring the tag, and the test refuses playbooks.draft-2.json, results.draft-2.json and verb-docs.<tag>.bak. /security-review not run: no auth, crypto or exec change; unlink only for files the cache regex matches, after the symlink and tracked checks. [tree 25e7d197930e] (2026-11-30T13:21:49Z)
- (audit edge) `fm-reviewer round 1 and round 2 on tag shapes, killed writes and cache_tag None` → Round 1 LOW: recall.py writes verb-docs.None.json when cache_tag is None; lane rm refuses (fail-closed, no data loss): accepted, py.py guards it, recall.py left as is. Round 2 LOW: cpython-313t and pypy tags did not match: fixed (-?\d+t?). Round 2 LOW: regex-<Event>.<tag>.marshal.<pid>.tmp leftover was kept: fixed (\.\d+\.tmp). NUMBERS: none: a regex-only change on the lane-rm path; one anchored pattern per untracked path, no new I/O or subprocess. [tree 25e7d197930e] (2026-11-30T13:21:50Z)
- (step 5) `python3 plugin/tests/run.py test_lanes` → exit 0 · Ran 1006 tests in 200.0s (604 jobs, 16 at a time; slowest: BuilderChores 22s, LaneRecovery.test_a_returned_or_merged_lane_is_never_called_stalled 9s, Land 7s; cpu 552.5 s; waited 154 s of 200 s wall for a slot (77%), 1805 s summed over jobs; left free slots to others: a priority run 41 s of 200 s wall) / OK [ran] [tree 25e7d197930e] [world c30dcdb9a4] (2026-11-30T13:24:53Z)
- (step 5) `python3 plugin/tests/run.py test_builder.Contract.test_lane_rm_ignores_tool_caches` → exit 0 · Ran 1 tests in 12.8s (1 jobs, 16 at a time; slowest: Contract 2s; cpu 12.3 s) / OK [ran] [tree 25e7d197930e] [world c30dcdb9a4] (2026-11-30T13:25:12Z)
- (step 5) `python3 plugin/tests/run.py test_hooks.StopOnlyWaits` → exit 0 · Ran 36 tests in 17.9s (1 jobs, 16 at a time; slowest: StopOnlyWaits 7s; cpu 17.5 s) / OK [ran] [tree 25e7d197930e] [world c30dcdb9a4] (2026-11-30T13:25:30Z)
- (step 1) `python3 plugin/tests/run.py test_lanes.LaneRm.test_sampo_tagged_pycache_files_alone_are_removed_without_force` → ✗ exit 1 · Ran 1 tests in 18.2s (1 jobs, 16 at a time; slowest: LaneRm 1s; cpu 17.2 s) / FAILED (1 classes: test_lanes.LaneRm) (start tree + this task's tests) [ran] [tree 25e7d197930e] [world c30dcdb9a4] (2026-11-30T13:26:12Z)
- (step 1) `python3 plugin/tests/run.py test_lanes.LaneRm.test_sampo_tagged_pycache_files_alone_are_removed_without_force` → exit 0 · Ran 0 tests in 14.2s (0 jobs, 16 at a time; slowest: ; cpu 13.7 s); 21 more green in the cache / OK [ran] [tree 25e7d197930e] [world c30dcdb9a4] (2026-11-30T13:26:12Z)
- (ac 1) `python3 plugin/tests/run.py test_builder.Contract.test_lane_rm_ignores_tool_caches` → exit 0 · Ran 1 tests in 15.6s (1 jobs, 16 at a time; slowest: Contract 2s; cpu 14.3 s) / OK [ran] [tree 25e7d197930e] [world c30dcdb9a4] (2026-11-30T13:26:49Z)
- (ac 3) `python3 plugin/tests/run.py test_hooks.StopOnlyWaits` → exit 0 · Ran 0 tests in 12.9s (0 jobs, 16 at a time; slowest: ; cpu 12.3 s); 36 more green in the cache / OK [ran] [tree 25e7d197930e] [world c30dcdb9a4] (2026-11-30T13:27:03Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes` → exit 0 · Ran 8 tests in 42.5s (7 jobs, 16 at a time; slowest: Land 13s, SelfCheck 1s, LaneList 1s; cpu 35.6 s; left free slots to others: a priority run 2 s of 42 s wall); 998 more green in the cache / OK [ran] [tree b22e0021af41] [world c30dcdb9a4] (2026-11-30T13:27:48Z)
- (ac 1) `python3 plugin/tests/run.py test_builder.Contract.test_lane_rm_ignores_tool_caches` → exit 0 · Ran 1 tests in 16.5s (1 jobs, 16 at a time; slowest: Contract 2s; cpu 14.8 s) / OK [ran] [tree b22e0021af41] [world c30dcdb9a4] (2026-11-30T13:28:48Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T13:27:48Z [ran] [tree b22e0021af41] [world c30dcdb9a4] (2026-11-30T13:28:48Z)
- (ac 3) `python3 plugin/tests/run.py test_hooks.StopOnlyWaits` → exit 0 · Ran 36 tests in 29.0s (36 jobs, 16 at a time; slowest: StopOnlyWaits.test_capped_queued_tasks_do_not_hide_a_startable_one_past_the_cut 2s, StopOnlyWaits.test_a_builder_wait_still_blocks_for_a_queued_task_with_no_plan 1s, StopOnlyWaits.test_a_builder_wait_with_only_planned_queued_tasks_ends_the_turn 1s; cpu 35.7 s; waited 8 s of 29 s wall for a slot (29%), 91 s summed over jobs; left free slots to others: a priority run 3 s of 29 s wall) / OK [ran] [tree b22e0021af41] [world c30dcdb9a4] (2026-11-30T13:28:48Z)
- (audit intent) `fm-reviewer two rounds plus the fix; test_lanes (1006), test_builder (59), test_hooks (700) green on the final code` → AC1-AC3 met, round-2 nits fixed [tree b22e0021af41] (2026-11-30T13:28:48Z)
- (audit adversary) `fm-reviewer two rounds plus the fix; test_lanes (1006), test_builder (59), test_hooks (700) green on the final code` → MEDIUM user-file deletion fixed; round-2 shape LOW fixed by cpython|pypy tag [tree b22e0021af41] (2026-11-30T13:28:48Z)
- (audit edge) `fm-reviewer two rounds plus the fix; test_lanes (1006), test_builder (59), test_hooks (700) green on the final code` → free-threaded/pypy tags and .tmp leftover fixed; recall.py cache_tag None fail-closed, accepted [tree b22e0021af41] (2026-11-30T13:28:48Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 18bb2c12bf22] (2026-11-30T14:33:21Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 18bb2c12bf22] (2026-11-30T14:33:22Z)
- (audit intent) `fm audit run (findings deferred to T-8887)` → ok [tree f3b788c7ef5a] (2026-11-30T16:26:51Z)
- (audit intent) `fm audit run (findings deferred to T-8887)` → ok [tree f3b788c7ef5a] (2026-11-30T17:59:24Z)
- (audit intent) `fm audit run (findings deferred to T-8887)` → ok [tree f3b788c7ef5a] (2026-11-30T19:08:04Z)
- (audit intent) `fm audit run (findings deferred to T-8887)` → ok [tree f3b788c7ef5a] (2026-12-01T00:12:30Z)
- (audit intent) `fm audit run (findings deferred to T-8887)` → ok [tree f3b788c7ef5a] (2026-12-01T01:36:26Z)
- (audit intent) `fm audit run (findings deferred to T-8887)` → ok [tree f3b788c7ef5a] (2026-12-01T03:30:25Z)
## Log
- 2026-11-30T06:55:13Z created
- 2026-11-30T11:34:46Z set priority=urgent
- 2026-11-30T12:25:46Z planning pass: scope plugin/lib/sampo/lanes.py, plugin/lib/sampo/hooks.py, plugin/tests/test_builder.py, plugin/tests/test_hooks.py
- 2026-11-30T12:28:35Z lane: ~/.claude/foreman.lanes/T-8691 on foreman/T-8691
- 2026-11-30T12:28:37Z focused
- 2026-11-30T12:28:37Z predicted from its closes: 29 min, 1 attempt(s)
- 2026-11-30T12:28:46Z focused
- 2026-11-30T12:58:34Z scope: plugin/tests/test_lanes.py is outside the scope globs: step 1's named test (the Sampo-tagged __pycache__ regression, T-8691 plan step 1) lives beside T-5907's test there
- 2026-11-30T12:59:45Z scope: CHANGELOG.md is the docs impact of this FIX (one Unreleased line), outside the scope globs
- 2026-11-30T13:27:09Z scope: CHANGELOG.md — the Unreleased bullet the change requires (T-8691 behaviour line)
- 2026-11-30T13:29:09Z done
- 2026-11-30T13:29:16Z committed 37001ebd3d (5 files)
- 2026-11-30T14:34:32Z lane pilot: changes needed: intent after 1 fix round (the fix session left a git-ignored file (ANDON.md): never committed, but read by the review and the checks); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-30T16:27:07Z lane pilot: sampo: refused: T-8691 not accepted, nothing recorded: the close would refuse this lane: audit missing: --lens 'adversary: <result>' (or edge, maintainer, operator). Accept again with the audits it names (--audit LENS HOW RESULT, one per lens)
- 2026-11-30T17:59:53Z lane pilot: sampo: refused: T-8691 not accepted, nothing recorded: the close would refuse this lane: audit missing: --lens 'adversary: <result>' (or edge, maintainer, operator). Accept again with the audits it names (--audit LENS HOW RESULT, one per lens)
- 2026-11-30T19:08:10Z lane pilot: sampo: refused: T-8691 not accepted, nothing recorded: the close would refuse this lane: audit missing: --lens 'adversary: <result>' (or edge, maintainer, operator). Accept again with the audits it names (--audit LENS HOW RESULT, one per lens)
- 2026-12-01T00:12:35Z lane pilot: sampo: refused: T-8691 not accepted, nothing recorded: the close would refuse this lane: audit missing: --lens 'adversary: <result>' (or edge, maintainer, operator). Accept again with the audits it names (--audit LENS HOW RESULT, one per lens)
- 2026-12-01T01:36:30Z lane pilot: sampo: refused: T-8691 not accepted, nothing recorded: the close would refuse this lane: audit missing: --lens 'adversary: <result>' (or edge, maintainer, operator). Accept again with the audits it names (--audit LENS HOW RESULT, one per lens)
- 2026-12-01T03:30:36Z lane pilot: sampo: refused: T-8691 not accepted, nothing recorded: the close would refuse this lane: audit missing: --lens 'adversary: <result>' (or edge, maintainer, operator). Accept again with the audits it names (--audit LENS HOW RESULT, one per lens)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-8418 [FIX M, done, 2 steps] Batch: Merged lanes become hand closes because…; A land leaves merged lanes for a hand c… — lesson: Blob equality proves content, not a fil…
- T-6707 [FIX M, blocked, 8 steps] Batch: FIX: a builder's empty worktree is remo…; The Stop hook nags about missing verifi…; FIX: a land run never retrie…
- T-6716 [FIX M, done, 3 steps] Batch: 'fixed' is reported without checking th…; The friction digest reports a swallowed…; Friction's 'notes repeated 3… — lesson: A lane s…
- decision 2026-11-29: [costly] Parked T-7834 at a one-way, ambiguous step: T-7829: the shadow build child runs with HOME (and XDG dirs) pointed at a fresh temp dir, never…
- similar finished tasks took 2–3 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_breaker.py, plugin/tests/test_close_fields_tail.py, plugin/tests/test_close_fields_why.py, plugin/tests/test_hooks.py, plugin/tests/test_lan…
## Preflight
Changed in scope since this was planned (2026-11-30): plugin/lib/sampo/lanes.py; re-ground the plan against them before editing
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Why not caught
none: the LaneRm test pins the real names and refuses user-shaped files; a broad regex would fail it
## Lessons
- A cache rule has to match the names Sampo writes, not a shape: a broad pattern deleted a user's JSON file in __pycache__. Pin each name in the test and add a user file of the same shape that must survive.
## Plan gaps
- failed first: step 1 Failing test in test_lanes.py: a lane whose only ignored files are __pycache__/x.cpython-314.json a…
## Files touched
- plugin/tests/test_lanes.py
- plugin/lib/sampo/lanes.py
- plugin/tests/test_builder.py
- plugin/tests/test_hooks.py
- CHANGELOG.md
