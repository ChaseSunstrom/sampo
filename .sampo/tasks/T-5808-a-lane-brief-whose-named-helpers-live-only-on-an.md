---
id: T-5808
type: FIX
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-22T10:10:05Z
updated: 2026-11-22T20:30:17Z
builder_model: haiku
base: e43bde7865840d98cc78516faf7bb420f8064b6e
base_tree: fec5fd02c4f6fce23214f073c1a292c41371017c
predict_minutes: 62
predict_attempts: 1
plan0_at: 2026-11-22T10:16:41Z
plan0_scope: []
builder_returned: 2026-11-22T10:28:05Z
pilot_for: 2026-11-22T10:28:05Z
reviewed_tip: 700c169f49501ab0d2e37686b108cd73cb0bf3c2
accepted_at: 1795355245.0
lane_stop_tip: 575020758045be767b8ef7d424a97a8487757de4
recoveries: [merge_conflict@2026-11-22T13:36:38Z]
lane_stop: merged 2026-11-22T14:22:32Z
ptier: normal
ptier_why: claimed M; 6 files; 132 changed lines; no linked test for .fm-scratch/edit.json, plugin/lib/sampo/cli.py, plugin/lib/sampo/lanes.py, 1 left out
verified: strong
unproven: [docs]
---
# A lane brief whose named helpers live only on an unmerged lane waits for that lane
## Raw request
> A lane brief whose named helpers live only on an unmerged lane waits for that lane
## Interpretation
Reading 1: sampo lane brief never starts a builder on a task whose own text names a helper or file that the base lacks but an unmerged lane's branch has: it records that lane's task as a dependency and defers the brief, naming both, so tonight's T-5794 and T-5795 (both written against unmerged code) would have waited instead of costing two builder runs. Reading 2: only warn in the brief. Chosen: Reading 1, because a warning still spends the builder run and the lane slot; the user asked for no wasted turns.
## Assumptions (confidence)
## Acceptance criteria
- [x] lane brief of a task whose text names a symbol or file absent from the base but present on an unmerged lane branch sets depends_on to that lane's task and defers it, naming both — verify with `python3 plugin/tests/run.py test_lanes -k brief_missing_symbol`
- [x] a task that names a symbol present on the base, or absent everywhere (one it will create), is briefed as before — verify with `python3 plugin/tests/run.py test_lanes -k brief_symbol_present`
## Non-goals
## Approach (options → choice → why)
1) use what exists: the brief already loads the task text and lists the unmerged lanes (the backlog gate); add a symbol check: pull backticked identifiers and plugin/ paths from the task, test each on the base with git cat-file -e (paths) and git grep -q (identifiers), and for each missing one test the unmerged lanes' branches the same way; a hit sets depends_on and defers. Likely outcome: exact for the two cases tonight at a few git calls per brief. Fails if a task names a symbol it means to create; capped by checking only names the task says it uses (a name in its Approach or steps after 'uses', 'calls', 'reads', or a dotted module.name), and by deferring only when an unmerged lane has the name. 2) do less: defer any task captured from an unmerged lane's review (its source field). Fails when the dependency came from somewhere else (T-5794 named T-5769's code from a brainstorm). 3) have the builder merge the unmerged lane itself. Fails because the train would then merge the same commits twice from two lanes and park one on conflict. Choice 1 (80%): it catches tonight's two cases and needs no new state.
## Risks and rollback
## Execution prompt
## Steps
1. [x] Red tests: a task naming c.consent_allow defined only on an unmerged lane branch; a task naming a base symbol and one naming a symbol it creates
2. [x] In lane brief: extract the names, check the base, check unmerged lane branches for the missing ones, set depends_on and defer with both named
## Resume here
## Docs impact
docs/map/ops-1.md (Cited helpers at the base)
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lanes -k brief_missing_symbol -k brief_symbol_present` → exit 0 · Ran 3 tests in 3.9s (3 jobs, 16 at a time; slowest: Lanes.test_brief_symbol_present_on_the_base_or_created_by_the_task_is_briefed_as_before 1s, Lanes.test_brief_missing_symbol_waits_for_the_unmerged_lane_that_defines_it 1s, Lanes.test_brief_symbol_present_a_name_the_task_adds_is_not_a_dependency_even_when_a_lane_has_it 1s; cpu 2.6 s) / OK [ran] [tree d3182c8db3de] [world c30dcdb9a4] (2026-11-22T10:19:27Z)
- (step 2) `python3 plugin/tests/run.py test_lanes test_brief_cited_files --deadline 560` → ✗ exit 1 · Ran 373 tests in 101.7s (287 jobs, 16 at a time; slowest: Land 13s, LaneRecovery.test_a_returned_or_merged_lane_is_never_called_stalled 9s, LaneStart … a slot (65%), 677 s summed over jobs) / FAILED (17 classes: test_lanes.Lanes.test_brief_code_quotes_the_narrow_command_and_prints_only_a_python_runner, test_lanes.Lanes.test_brief_carries_code, test_lanes.Lanes.test_overlap_warn_names_the_unlanded_lane_that_changes_a_function_the_scope_names, test_lanes.Lanes.test_the_outline_and_callers_sections_stay_under_their_caps, test_lanes.Lanes.test_brief_code_redacts_a_key_before_it_is_cut, +12 more) [ran] [tree d3182c8db3de] [world c30dcdb9a4] (2026-11-22T10:21:12Z)
- (step 2) `python3 plugin/tests/run.py test_lanes test_brief_cited_files --deadline 560` → exit 0 · Ran 302 tests in 254.6s (251 jobs, 16 at a time; slowest: Land 13s, LaneRecovery.test_a_returned_or_merged_lane_is_never_called_stalled 9s, Lanes.test_two_lanes_keep_their_focus_through_each_others_focus_check_and_pause 7s; cpu 194.6 s; waited 219 s of 255 s wall for a slot (86%), 3008 s summed over jobs); 71 more green in the cache / OK [ran] [tree 0469f17cd2df] [world c30dcdb9a4] (2026-11-22T10:26:55Z)
- (audit intent) `read used_symbols, symbol_held and the builder_brief hook; both criteria green` → pass: a task naming a helper only an unlanded lane defines records depends_on and defers, naming both [tree 0469f17cd2df] (2026-11-22T10:28:32Z)
- (audit adversary) `checked a name the task creates, a base name, a closed owner and a dependency cycle` → pass: none defers; a cycle is refused with a reword hint [tree 0469f17cd2df] (2026-11-22T10:28:32Z)
- (audit edge) `checked cost and git failure` → pass: git grep only for names missing on base (max 12), log -G per missing name with timeouts; a git failure claims nothing [tree 0469f17cd2df] (2026-11-22T10:28:33Z)
- (audit operator) `read the refusal text` → pass: names the helper, its owner task and what to do next [tree 0469f17cd2df] (2026-11-22T10:28:33Z)
- (audit maintainer) `read the T-5682 unpack fix and the map bullet` → pass: lane_fn_overlap's 3-field unpack (a trunk crash on scope-file briefs) fixed with *_; docs/map Cited helpers bullet [tree 0469f17cd2df] (2026-11-22T10:28:33Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k brief_missing_symbol` → ✗ exit 1 · Ran 1 tests in 10.3s (1 jobs, 16 at a time; slowest: Lanes 1s; cpu 5.3 s) / FAILED (1 classes: test_lanes.Lanes) [ran] [tree b2c197103cd0] [world c30dcdb9a4] (2026-11-22T13:38:57Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k brief_symbol_present` → exit 0 · Ran 2 tests in 5.8s (2 jobs, 16 at a time; slowest: Lanes.test_brief_symbol_present_on_the_base_or_created_by_the_task_is_briefed_as_before 1s, Lanes.test_brief_symbol_present_a_name_the_task_adds_is_not_a_dependency_even_when_a_lane_has_it 1s; cpu 2.2 s) / OK [ran] [tree b2c197103cd0] [world c30dcdb9a4] (2026-11-22T13:39:04Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k brief_missing_symbol` → exit 0 · Ran 1 tests in 3.6s (1 jobs, 16 at a time; slowest: Lanes 1s; cpu 1.7 s) / OK [ran] [tree b3a76337ff69] [world c30dcdb9a4] (2026-11-22T13:39:34Z)
- (step 2) `python3 plugin/tests/run.py test_lanes test_brief_cited_files --deadline 560` → exit 0 · Ran 380 tests in 369.2s (304 jobs, 16 at a time; slowest: Land 22s, LaneRecovery.test_a_returned_or_merged_lane_is_never_called_stalled 9s, ProbeProvisional 7s; cpu 235.1 s; waited 320 s of 369 s wall for a slot (87%), 4350 s summed over jobs); 3 more green in the cache / OK [ran] [tree b3a76337ff69] [world c30dcdb9a4] (2026-11-22T13:45:44Z)
- `python3 plugin/tests/run.py test_lanes -k brief_missing_symbol` → ✗ exit 1 · Ran 1 tests in 8.1s (1 jobs, 16 at a time; slowest: Lanes 1s; cpu 5.6 s) / FAILED (1 classes: test_lanes.Lanes) (start tree + this task's tests) [ran] [tree b3a76337ff69] [world c30dcdb9a4] (2026-11-22T13:46:51Z)
- `python3 plugin/tests/run.py test_lanes -k brief_missing_symbol` → exit 0 · Ran 1 tests in 2.3s (1 jobs, 16 at a time; slowest: Lanes 1s; cpu 1.5 s) / OK [ran] [tree b3a76337ff69] [world c30dcdb9a4] (2026-11-22T13:46:51Z)
- (audit intent) `recovery after a trunk conflict in lanes.py lane_fn_overlap: kept trunk's T-5725 unpack fix and re-applied used_symbols, symbol_held, _commit_owner and the builder_brief hook; test_lanes -k brief_missing_symbol and -k brief_symbol_present OK, test_lanes test_brief_cited_files 380 OK (red first via task prove)` → pass: a brief naming a helper only an unmerged lane defines records that lane's task as a dependency and defers; base or created names brief as before [tree b3a76337ff69] (2026-11-22T13:47:22Z)
- (audit adversary) `checked the inputs and failure paths` → pass: task text and branch contents go to git grep as -F fixed strings; a git failure claims nothing; a dependency cycle is refused with a reword hint [tree b3a76337ff69] (2026-11-22T13:47:23Z)
- (audit edge) `checked the test adjusted for trunk's stopped-dependency refusal` → pass: _returned(owner) added before the second brief, matching trunk's T-5725 rule, not weakening the assertion [tree b3a76337ff69] (2026-11-22T13:47:23Z)
- (audit operator) `checked cost` → pass: at most 12 names per brief, git grep only for names missing from the base, with timeouts [tree b3a76337ff69] (2026-11-22T13:47:23Z)
- (audit maintainer) `read the resolution` → pass: trunk's function kept, feature re-applied on top; the creates-verb regex is the weakest link, its refusal says to reword [tree b3a76337ff69] (2026-11-22T13:47:23Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k brief_missing_symbol` → exit 0 · Ran 1 tests in 2.7s (1 jobs, 16 at a time; slowest: Lanes 1s; cpu 1.6 s) / OK [ran] [tree 126b103cc2cc] [world c30dcdb9a4] (2026-11-22T19:21:56Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k brief_symbol_present` → exit 0 · Ran 2 tests in 2.8s (2 jobs, 16 at a time; slowest: Lanes.test_brief_symbol_present_on_the_base_or_created_by_the_task_is_briefed_as_before 1s, Lanes.test_brief_symbol_present_a_name_the_task_adds_is_not_a_dependency_even_when_a_lane_has_it 1s; cpu 2.1 s) / OK [ran] [tree 126b103cc2cc] [world c30dcdb9a4] (2026-11-22T19:21:56Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 700c169f4)` → as recorded before the merge, after lane tip 700c169f4 [tree 126b103cc2cc] (2026-11-22T19:21:56Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 700c169f4)` → as recorded before the merge, after lane tip 700c169f4 [tree 126b103cc2cc] (2026-11-22T19:21:56Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 700c169f4)` → as recorded before the merge, after lane tip 700c169f4 [tree 126b103cc2cc] (2026-11-22T19:21:56Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 700c169f4)` → as recorded before the merge, after lane tip 700c169f4 [tree 126b103cc2cc] (2026-11-22T19:21:56Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 700c169f4)` → as recorded before the merge, after lane tip 700c169f4 [tree 126b103cc2cc] (2026-11-22T19:21:56Z)
## Log
- 2026-11-22T10:10:05Z created
- 2026-11-22T10:10:16Z set priority=urgent
- 2026-11-22T10:16:09Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5808.builder.md
- 2026-11-22T10:16:41Z focused
- 2026-11-22T10:16:41Z predicted from its closes: 62 min, 1 attempt(s)
- 2026-11-22T10:28:05Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-22T13:20:57Z land: parked: conflicts with foreman/build: plugin/lib/sampo/lanes.py
- 2026-11-22T13:36:38Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a099d8a9a4f7b2d8d removed, work kept on worktree-agent-a099d8a9a4f7b2d8d — recovery 1 of 2: merge conflict
- 2026-11-22T13:36:41Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5808.builder.md
- 2026-11-22T13:38:00Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a3cf9b722f4dee01b: its start point is now this checkout's (was a8dbf161c); work done in the other is not in this diff
- 2026-11-22T13:38:00Z focused
- 2026-11-22T13:47:04Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught, lenses)
- 2026-11-22T14:22:32Z merged worktree-agent-a3cf9b722f4dee01b in merge train
- 2026-11-22T19:22:05Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T19:22:16Z done
- 2026-11-22T19:22:16Z land: close commit pending
- 2026-11-22T20:30:16Z committed 598c08936 (1 file)
- 2026-11-22T20:30:17Z land: close committed
- 2026-11-22T20:30:17Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a3cf9b722f4dee01b
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4951 [FIX M, done, 3 steps] A Rust lane that sets CARGO_TARGET_DIR to its own worktree builds a second copy beside… — lesson: A setting written where git won't ignore …
- T-5725 [FIX M, active, 2 steps] Dependent lanes are built on a base that lacks their dependency (T-5710 read a key…
- T-4928 [FIX S, done, 3 steps] Sampo lane brief hands a builder a task whose cited files (wardhead.py for T-4861) exist… — lesson: A brief is a claim about the tree the b…
- decision 2026-11-04: Filed gen-4's Missions 2-8 past rune step's 'build: Mission 1, focus T-2910' line instead of stopping there; the main thread builds the eight tasks …
- similar finished tasks took 3–3 steps
## Close fields
CHANGELOG: sampo lane brief reads the helper names a task says it uses and, when the base lacks one that an open task's unlanded lane defines, records that task in depends_on and defers the brief naming both, instead of spending a builder run (T-5808).
TITLE: Lane brief waits for the unmerged lane that defines a helper it names (T-5808)
LESSON: A brief is a claim about the tree the builder starts from: check every name it uses against that tree, and send the task to the lane that has it, before a builder is spent finding out.
NUMBERS: none: a gate, no measurable rate yet; T-5794 and T-5795 each cost one builder run before it
DOCS: docs/map/ops-1.md (Cited helpers at the base)
WHY-NOT-CAUGHT: T-4928 checked only files; no test briefed a task naming a helper that only an unlanded lane defines
## Measurements
none: a gate, no measurable rate yet; T-5794 and T-5795 each cost one builder run before it
## Why not caught
T-4928 checked only files; no test briefed a task naming a helper that only an unlanded lane defines
## Lessons
- A brief is a claim about the tree the builder starts from: check every name it uses against that tree, and send the task to the lane that has it, before a builder is spent finding out.
## Plan gaps
- failed first: step 2 In lane brief: extract the names, check the base, check unmerged lane branches for the missing ones…
## Files touched
- plugin/tests/test_lanes.py
- plugin/lib/sampo/lanes.py
- .fm-scratch/edit.json
- docs/map/ops-1.md
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/lanes.py.rej
