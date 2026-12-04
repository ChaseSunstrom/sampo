---
id: T-4593
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-13T20:36:48Z
updated: 2026-11-14T02:51:18Z
builder_model: haiku
base: e164c60ccf83d3df09445333bab17110e78d6586
base_tree: 726eeae55cb7b801a744b613f78db52c001742f8
predict_minutes: 45
predict_attempts: 1
plan0_at: 2026-11-13T20:37:43Z
plan0_scope: []
builder_returned: 2026-11-13T21:27:46Z
lane_stop: merged 2026-11-13T23:20:28Z
group: Smith task finish refusals
lane_verified: 02b15b3ca6bbade709a064cb5529a51aaa1cb948
verified: strong
unproven: [docs, meaning]
---
# FIX: a Smith run that did its work ends blocked at the close because fm task finish…
## Raw request
> FIX: a Smith run that did its work ends blocked at the close because fm task finish refuses on a capability miss for a tool the worker tried once and dropped (held-out gen-tariff-calendar: ran python3 -m pytest, not installed here; all criteria and the keep check green at 26 min; 'capability miss: pytest is unresolved'). A command that failed for want of a tool the worker then worked around is not unfinished work: Smith tells the worker at the failed command that the tool is not here and what the project's own runner is, and the close of a Smith task whose criteria are proven does not block on a miss the run never needed
## Interpretation
Reading 1 (chosen): Sampo records a 'capability miss' when a run command fails for want of a tool, and fm task finish refuses while one is unresolved. In a Smith run on a local model the worker tried a test runner that is not installed, went on with the project's own runner, proved every criterion and kept the project's tests green, and the close then blocked on the miss. Two parts: (a) when a worker's run command fails because the tool is not there, the worker is told so in the result in plain words together with the project's own test command when the run knows one (the keep check's), so it stops retrying; (b) at the close of a Smith task, a miss recorded during the run for a tool that no criterion's verify and no keep check uses does not block: it is noted in the reply as a tool the run tried and did not need. A miss that a criterion's verify itself needs still blocks. Reading 2 (ruled out): install the tool; a run never installs into the user's machine. Reading 3 (ruled out): drop the capability gate for all Smith runs; a verify that cannot run is a real gap.
## Assumptions (confidence)
## Acceptance criteria
- [x] a Smith run whose worker tried a tool that is not installed, then proved every criterion another way, closes done with the tool named in the reply as tried and not needed; a miss for a tool a criterion's verify invokes still blocks; the worker's failed command result says the tool is not here and names the project's own test command when known — verify with `python3 plugin/tests/run.py test_smith_tool_detour`
## Non-goals
No installing of tools; no change to the gate outside Smith's close; no list of tool names.
## Approach (options → choice → why)
1) use what exists: where the miss is recorded and how finish reads it (grep 'capability miss'), the verify commands on the task, the run's keep command; resolve at the close the misses whose tool no verify or keep command invokes, with the reason on record through the gate's own resolve path, and add the plain line to the worker's failed-run result. Likely outcome: the observed run closes done with a note; fails if: the gate offers no resolve entry an agent may call, in which case Smith's finish passes the reason through the same call a person would use and that is said in the report. 2) never record a miss inside a Smith run. Likely outcome: no block; fails if: a verify that needs a missing tool closes green-less with nothing said. 3) do less: only the worker's line. Likely outcome: fewer misses; fails if: one stray try still blocks the close. Choice 1 (80%): the gate keeps its meaning and stops charging the run for a detour.
## Risks and rollback
Risk: a miss that mattered is waved through; only misses whose tool no verify or keep command names are resolved, and each is named in the reply. Rollback: revert the commit.
## Execution prompt
## Steps
1. [x] read where a capability miss is recorded and how finish reads it; failing tests in plugin/tests/test_smith_tool_detour.py with a scripted model
2. [x] the close-time resolve and the worker's line; map note in a docs/map shard
## Resume here
## Docs impact
docs/map/files-lib-3.md (the fmmiss line)
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_smith_tool_detour` → exit 0 · (no output) [ran] [tree 28fb4610a7af] [world c30dcdb9a4] (2026-11-13T20:39:37Z)
- (step 1) `python3 plugin/tests/run.py test_smith_tool_detour` → exit 0 · (no output) [ran] [tree 28fb4610a7af] [world c30dcdb9a4] (2026-11-13T20:39:37Z)
- (ac 1) `python3 plugin/tests/run.py test_smith_tool_detour` → exit 0 · Ran 6 tests in 19.0s (6 jobs, 8 at a time; slowest: ToolDetour.test_a_second_run_of_the_close_logs_nothing_more 5s, ToolDetour.test_the_failed_command_says_the_tool_is_not_here_and_names_the_projects_own_test_command 5s, ToolDetour.test_a_miss_a_criterions_verify_invokes_still_blocks_the_close 5s; cpu 14.1 s; waited 17 s for a slot) / OK [ran] [tree cfd4f37dae18] [world c30dcdb9a4] (2026-11-13T20:40:36Z)
- (step 2) `python3 plugin/tests/run.py test_smith_tool_detour` → exit 0 · Ran 6 tests in 19.0s (6 jobs, 8 at a time; slowest: ToolDetour.test_a_second_run_of_the_close_logs_nothing_more 5s, ToolDetour.test_the_failed_command_says_the_tool_is_not_here_and_names_the_projects_own_test_command 5s, ToolDetour.test_a_miss_a_criterions_verify_invokes_still_blocks_the_close 5s; cpu 14.1 s; waited 17 s for a slot) / OK [ran] [tree cfd4f37dae18] [world c30dcdb9a4] (2026-11-13T20:40:36Z)
- (step 1) `python3 plugin/tests/run.py test_smith_tool_detour` → exit 0 · Ran 0 tests in 4.3s (0 jobs, 8 at a time; slowest: ; cpu 2.3 s); 6 more green in the cache / OK [ran] [tree 4a37b457910b] [world c30dcdb9a4] (2026-11-13T20:40:57Z)
- (step 2) `python3 plugin/tests/run.py test_smith_tool_detour` → exit 0 · Ran 0 tests in 4.9s (0 jobs, 8 at a time; slowest: ; cpu 2.4 s); 6 more green in the cache / OK [ran] [tree 4a37b457910b] [world c30dcdb9a4] (2026-11-13T20:41:18Z)
- (audit intent) `read the diff: the close resolves through the gate's own miss_resolved record only misses whose tool no criterion verify, stored check script or keep command names; the reply names each as tried and not needed; the worker's failed command says the tool is not here and names the keep command` → matches the criterion [tree 726eeae55cb7] (2026-11-13T22:53:58Z)
- (audit edge) `tool name as a whole token so a longer or hyphenated name is another tool; a second close logs nothing; a project's own module is not a missing tool` → follow-up: a verify calling a non-Smith script that uses the tool is not scanned [tree 726eeae55cb7] (2026-11-13T22:53:58Z)
- (audit adversary) `the name from output is bounded to a plain tool name; a miss a verify invokes still blocks; the gate itself is unchanged and the set-aside is on the ledger with its why` → no finding [tree 726eeae55cb7] (2026-11-13T22:53:59Z)
- `python3 plugin/tests/run.py test_smith_tool_detour` → ✗ exit 1 · Ran 6 tests in 11.9s (6 jobs, 8 at a time; slowest: ToolDetour.test_a_miss_a_criterions_verify_invokes_still_blocks_the_close 2s, ToolDetour.test_the_ … re, test_smith_tool_detour.ToolDetour.test_the_failed_command_says_the_tool_is_not_here_and_names_the_projects_own_test_command, test_smith_tool_detour.ToolDetour.test_a_tool_the_worker_tried_and_dropped_does_not_block_the_close_and_is_named, test_smith_tool_detour.ToolDetour.test_a_missing_tool_is_read_from_the_output_and_a_project_module_is_not_one, test_smith_tool_detour.ToolDetour.test_a_tool_counts_as_invoked_by_a_whole_word_of_a_command) (start tree + this task's tests) [ran] [tree 9053497bdd4c] [world c30dcdb9a4] (2026-11-14T01:11:46Z)
- `python3 plugin/tests/run.py test_smith_tool_detour` → exit 0 · Ran 0 tests in 1.8s (0 jobs, 8 at a time; slowest: ; cpu 1.6 s); 6 more green in the cache / OK [ran] [tree 9053497bdd4c] [world c30dcdb9a4] (2026-11-14T01:11:46Z)
- (ac 1) `python3 plugin/tests/run.py test_smith_tool_detour` → exit 0 · Ran 6 tests in 19.2s (6 jobs, 8 at a time; slowest: ToolDetour.test_a_second_run_of_the_close_logs_nothing_more 5s, ToolDetour.test_a_miss_a_criterions_verify_invokes_still_blocks_the_close 5s, ToolDetour.test_a_tool_the_worker_tried_and_dropped_does_not_block_the_close_and_is_named 5s; cpu 15.7 s; waited 21 s for a slot) / OK [ran] [tree 48800241592a] [world c30dcdb9a4] (2026-11-14T02:50:53Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 884ebd4af)` → as recorded before the merge, after lane tip 884ebd4af [tree 48800241592a] (2026-11-14T02:50:53Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 884ebd4af)` → as recorded before the merge, after lane tip 884ebd4af [tree 48800241592a] (2026-11-14T02:50:53Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 884ebd4af)` → as recorded before the merge, after lane tip 884ebd4af [tree 48800241592a] (2026-11-14T02:50:53Z)
## Log
- 2026-11-13T20:36:48Z created
- 2026-11-13T20:37:16Z planned: it has criteria and steps
- 2026-11-13T20:37:20Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4593.builder.md
- 2026-11-13T20:37:43Z focused
- 2026-11-13T20:37:43Z predicted from its closes: 45 min, 1 attempt(s)
- 2026-11-13T21:27:46Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-13T23:20:28Z merged worktree-agent-acf5a1f1e76f53933 in merge train
- 2026-11-14T00:24:39Z verified: the full suite is green on 02b15b3ca, which contains 02b15b3ca
- 2026-11-14T01:09:00Z land: close refused: T-4593 not finished, nothing ran:; no red→green proof: sampo task prove T-4593 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-4593 --run "<test cmd>", both times), or say why there is none (sampo task set T-4593 --section "Regression test" --text "none: <why>"); its lane is kept @ 0a66f7706fca 884ebd4af 335dc0c4c3b6
- 2026-11-14T01:09:36Z land --merged: left active: T-4593 not finished, nothing ran:; no red→green proof: sampo task prove T-4593 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-4593 --run "<test cmd>", both times), or say why there is none…
- 2026-11-14T02:51:09Z done
- 2026-11-14T02:51:16Z committed 5284dfd2b (1 file)
- 2026-11-14T02:51:18Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-acf5a1f1e76f53933
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4386 [FIX M, done, 3 steps] FIX: sampo code ends a run at the plan when one criterion's verify is still refused… — lesson: one unprovable criterion should cost that cr…
- T-4357 [FIX M, done, 4 steps] Sampo code on local models: loops are still the top failure class after the… — lesson: Before a count drives a plan, open the raw records b…
- T-4362 [FIX M, active, 4 steps] FIX: sampo code on a local model: a plan criterion whose verify command can never pass…
- decision 2026-11-11: T-4358: plan calls stay with thinking off for the local model. On the twelve seed-8 goal requests the two arms with plan thinking scored 16 (E, 83 m…
- similar finished tasks took 3–4 steps
## Close fields
CHANGELOG: A Smith run that tried a tool not installed here and went on no longer ends blocked at the close on its capability miss: the close sets aside a miss no criterion's verify or keep check invokes and names it as tried and not needed, and the worker's failed run says the tool is not here and names the project's own test command (T-4593)
TITLE: Smith close sets aside a capability miss for a tool the run dropped (T-4593)
LESSON: A gate that charges a run for a tool it tried once must be read against what the run's own proofs need: resolve only misses no proof invokes, say so in the reply, and keep blocking the ones a proof needs.
NUMBERS: none: a behaviour fix with no measured metric
DOCS: docs/map/files-lib-3.md (the fmmiss line)
WHY-NOT-CAUGHT: test_code.MissNote asserted the old block as intended, and no held-out run reached the close with a dropped tool until gen-tariff-calendar; test_smith_tool_detour now covers the dropped-tool close and the verify-invokes block.
## Measurements
none: a behaviour fix with no measured metric
## Why not caught
test_code.MissNote asserted the old block as intended, and no held-out run reached the close with a dropped tool until gen-tariff-calendar; test_smith_tool_detour now covers the dropped-tool close and the verify-invokes block.
## Lessons
- A gate that charges a run for a tool it tried once must be read against what the run's own proofs need: resolve only misses no proof invokes, say so in the reply, and keep blocking the ones a proof needs.
## Files touched
- plugin/tests/test_smith_tool_detour.py
- plugin/lib/sampo/miss.py
- plugin/lib/sampo/smith.py
- docs/map/files-lib-3.md
- plugin/tests/test_code.py
