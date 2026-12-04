---
id: T-5822
type: FIX
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-22T11:28:39Z
updated: 2026-11-22T20:30:26Z
asked: derived
builder_model: sonnet
base: 1ce75892a9b9d77405c96702792a1b08b0813156
base_tree: 61dcd1fdca7758ec0f790ac7efbca80060bb5351
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-22T11:32:10Z
plan0_scope: []
builder_returned: 2026-11-22T11:36:18Z
pilot_for: 2026-11-22T11:36:18Z
reviewed_tip: 1d8639396c9c4c8862faeb920fa8969a0504695a
accepted_at: 1795347390.4
lane_stop: merged 2026-11-22T12:46:15Z
ptier: trivial
ptier_why: docs only
verified: strong
unproven: [docs, meaning]
---
# Trunk red: test_board_verbs release check fails: doctor's file map reports 'listed but…
## Raw request
> Trunk red: test_board_verbs release check fails: doctor's file map reports 'listed but missing: fm-resolver.md' because docs/map/files-1.md:55 names it as a bare shorthand next to plugin/agents/fm-fixer.md. Write the full path plugin/agents/fm-resolver.md in that cell
## Interpretation
Reading 1: the file-map check reads each backticked name in a row's first cell as a path from the repo root, so the shorthand `fm-resolver.md` is missing; write the full path. Reading 2: teach the check shorthand. Chosen: Reading 1, because every other row uses full paths and the check is right to want them.
## Assumptions (confidence)
## Acceptance criteria
- [x] The release check's file map finds every listed file — verify with `python3 plugin/tests/run.py test_board_verbs test_docs`
## Non-goals
## Approach (options → choice → why)
1) write `plugin/agents/fm-resolver.md` in docs/map/files-1.md:55. Outcome: check passes. Fails if other rows have the same shorthand (grep the map for bare names the check reports). 2) teach doctor's file-map check to resolve a bare name against the previous path's folder. Outcome: tolerant. Fails: a looser check hides real missing files. 3) drop fm-resolver from the row. Outcome: green. Fails: the map loses a file. Choice 1 (95%): one-word doc fix.
## Risks and rollback
## Execution prompt
## Steps
1. [x] Write the full path in docs/map/files-1.md:55 and grep the map for any other bare shorthand the check would flag
2. [x] Run test_board_verbs and test_docs
## Resume here
## Docs impact
docs/map/files-1.md (the fm-fixer and fm-resolver row names both paths)
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_board_verbs test_docs` → ✗ exit 1 · Ran 80 tests in 16.2s (62 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 5s, BoardVerbs.test_release_check_runs_doctor_and_demo_in_a_temporary_home 5s, Fences.test_the_documented_runnable_fences_run_green_in_a_temp_home 2s; cpu 37.7 s); 52 more green in the cache / FAILED (1 classes: test_board_verbs.BoardVerbs.test_release_check_runs_doctor_and_demo_in_a_temporary_home) [ran] [tree a236601c7ebe] [world c30dcdb9a4] (2026-11-22T11:32:39Z)
- (step 1) `python3 plugin/tests/run.py test_board_verbs -k release_check_runs_doctor` → exit 0 · Ran 1 tests in 6.5s (1 jobs, 16 at a time; slowest: BoardVerbs 5s; cpu 5.3 s) / OK [ran] [tree 55409f5b09bd] [world c30dcdb9a4] (2026-11-22T11:33:15Z)
- `python3 plugin/tests/run.py test_board_verbs test_docs` → ✗ exit 1 · Ran 87 tests in 32.7s (27 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 7s, BoardVerbs.test_release_check_runs_doctor_and_demo_in_a_temporary_home 6s, DocsProof 3s; cpu 44.0 s; waited 8 s of 33 s wall for a slot (25%), 64 s summed over jobs); 45 more green in the cache / FAILED (1 classes: test_board_verbs.BoardVerbs.test_release_check_runs_doctor_and_demo_in_a_temporary_home) (start tree + this task's tests) [ran] [tree 55409f5b09bd] [world c30dcdb9a4] (2026-11-22T11:34:27Z)
- `python3 plugin/tests/run.py test_board_verbs test_docs` → exit 0 · Ran 91 tests in 34.5s (31 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 6s, BoardVerbs.test_release_check_runs_doctor_and_demo_in_a_temporary_home 5s, DocsProof 2s; cpu 49.3 s); 41 more green in the cache / OK [ran] [tree 55409f5b09bd] [world c30dcdb9a4] (2026-11-22T11:34:27Z)
- (step 2) `python3 plugin/tests/run.py test_board_verbs test_docs` → exit 0 · Ran 25 tests in 23.6s (6 jobs, 16 at a time; slowest: DocsProof 2s, TaskLifecycle 1s, BoardClose 1s; cpu 23.3 s); 107 more green in the cache / OK [ran] [tree 55409f5b09bd] [world c30dcdb9a4] (2026-11-22T11:34:53Z)
- (ac 1) `python3 plugin/tests/run.py test_board_verbs test_docs` → exit 0 · Ran 41 tests in 21.9s (8 jobs, 16 at a time; slowest: DocsProof 3s, TaskLifecycle 1s, BoardClose 1s; cpu 21.7 s); 91 more green in the cache / OK [ran] [tree 55409f5b09bd] [world c30dcdb9a4] (2026-11-22T11:35:16Z)
- (audit intent) `read the one-line map diff; prove red then green` → pass: files-1.md:55 names plugin/agents/fm-resolver.md in full [tree 55409f5b09bd] (2026-11-22T11:36:29Z)
- (audit adversary) `checked for other bare names` → pass: the red run listed only this one; skipped rows grepped too [tree 55409f5b09bd] (2026-11-22T11:36:29Z)
- (audit edge) `checked the map limits` → pass: test_docs green (bytes and line lengths) [tree 55409f5b09bd] (2026-11-22T11:36:29Z)
- (audit operator) `ran test_board_verbs and test_docs` → pass: release check green [tree 55409f5b09bd] (2026-11-22T11:36:29Z)
- (audit maintainer) `read the row` → pass: both agent files named by path [tree 55409f5b09bd] (2026-11-22T11:36:29Z)
- (ac 1) `python3 plugin/tests/run.py test_board_verbs test_docs` → exit 0 · Ran 81 tests in 33.1s (23 jobs, 16 at a time; slowest: BoardVerbs 10s, Fences.test_a_panel_that_quits_or_hangs_never_passes 8s, DocsProof 2s; cpu 41.8 s); 54 more green in the cache / OK [ran] [tree 126b103cc2cc] [world c30dcdb9a4] (2026-11-22T19:25:32Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 1d8639396)` → as recorded before the merge, after lane tip 1d8639396 [tree 126b103cc2cc] (2026-11-22T19:25:32Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 1d8639396)` → as recorded before the merge, after lane tip 1d8639396 [tree 126b103cc2cc] (2026-11-22T19:25:32Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 1d8639396)` → as recorded before the merge, after lane tip 1d8639396 [tree 126b103cc2cc] (2026-11-22T19:25:32Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 1d8639396)` → as recorded before the merge, after lane tip 1d8639396 [tree 126b103cc2cc] (2026-11-22T19:25:32Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 1d8639396)` → as recorded before the merge, after lane tip 1d8639396 [tree 126b103cc2cc] (2026-11-22T19:25:32Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 1d8639396)` → as recorded before the merge, after lane tip 1d8639396 [tree 126b103cc2cc] (2026-11-22T19:25:32Z)
## Log
- 2026-11-22T11:28:39Z created
- 2026-11-22T11:28:52Z set priority=urgent
- 2026-11-22T11:31:59Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5822.builder.md
- 2026-11-22T11:32:10Z focused
- 2026-11-22T11:32:10Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-22T11:36:18Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T12:46:15Z merged worktree-agent-a95edf7716f2d957c in merge train
- 2026-11-22T19:25:34Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T19:25:40Z done
- 2026-11-22T19:25:40Z land: close commit pending
- 2026-11-22T20:30:25Z committed 795e20463 (1 file)
- 2026-11-22T20:30:26Z land: close committed
- 2026-11-22T20:30:26Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a95edf7716f2d957c
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5506 [FIX M, done, 3 steps] Trunk is red in five places, which makes every lane's run noisy and starts bisects:… — lesson: A red trunk class that every builder notices…
- T-2808 [CLEAN M, done, 3 steps] Agents, plugin and marketplace descriptions, install.sh's messages and the last skill, command and README lines say Sampo (T-2742 step 5)…
- T-5681 [PERFORMANCE M, active, 4 steps] Lean fixer and resolver agent types (sampo:fm-fixer, sampo:fm-resolver) replace the…
- decision 2026-10-30: [revisited: coverage by grid] [cites: user steer 2026-10-29: COVERAGE BY GRID, NOT BY LUCK] [check: python3 plugin/tests/run.py test_genesis.Genesis…
- similar past tasks were M: consider --tier M
## Close fields
CHANGELOG: The file map names plugin/agents/fm-resolver.md by its full path, so the release check's doctor finds every listed file again (T-5822)
TITLE: File map names fm-resolver.md by its full path (T-5822)
LESSON: A file map cell names every file by its repo-relative path; a bare shorthand reads as a missing file to the doctor check.
NUMBERS: none: a one-word doc path fix; the release check's file map goes from 1 missing name to 0 (test_board_verbs red→green)
DOCS: docs/map/files-1.md (the fm-fixer and fm-resolver row names both paths)
## Measurements
none: a one-word doc path fix; the release check's file map goes from 1 missing name to 0 (test_board_verbs red→green)
## Lessons
- A file map cell names every file by its repo-relative path; a bare shorthand reads as a missing file to the doctor check.
## Files touched
- docs/map/files-1.md
