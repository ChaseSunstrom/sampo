---
id: T-4999
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: self
created: 2026-11-18T20:12:46Z
updated: 2026-11-22T05:27:48Z
base: 8fded3d67451ca865e5a15ec01160ec99efdbd4d
accepted_at: 1795059453.5
base_tree: 23493431466c05763f8a8d7b2bb99e98f0f68216
lane_stop: merged 2026-11-19T21:57:39Z
lane_verified: a5f7e20860166f4c389c4aa0aa2587adf3c69f8f
verified: strong
---
# Friction counts sampo task wait exit 124 (still running) and 1, and evidence --run exit…
## Raw request
> friction counts sampo task wait exit 124 (still running) and 1, and evidence --run exit 101 (cargo red) as failed tool calls: friction.py _a_no should treat them as answers (111x 124, 24x 1, 55x 101 in the 2026-11-18 digest)
## Interpretation
Reading 1 (chosen): _a_no in friction.py treats exit 124 and 1 of "task wait" and exit 101 of "task evidence --run" as answers, so they drop out of failed tool calls. Reading 2 (ruled out): change hooks.py to stop recording these as tool_fail, because the raw event log is used by other consumers (risk.py, watch.py) and the digest is the only overcount.
## Assumptions (confidence)
## Acceptance criteria
- [x] friction's failed-tool-calls list leaves out sampo/fm task wait exit 124 and 1 and evidence --run exit 101, still counting real failures — verify with `python3 plugin/tests/run.py test_friction`
## Non-goals
## Approach (options → choice → why)
1) use what exists: widen _a_no with a regex on the command (fm|sampo task wait / task evidence ... --run) plus exit code; likely outcome: small, 10 lines, test passes. 2) do less: only exit 124; fails if the 24x exit 1 and 55x exit 101 stay counted. 3) stop recording in hooks.py; fails if other readers of tool_fail lose real signal. Choice 1 (90%): smallest change at the one place that overcounts.
## Risks and rollback
## Execution prompt
## Steps
1. [x] 1) failing test in plugin/tests/test_friction.py: PostToolUseFailure Bash events for "sampo task wait T-1" with "Exit code 124" and "Exit code 1", and "sampo task evidence T-1 --step 1 --run cargo test" with "Exit code 101" are absent from the failed tool calls section, while "sampo task new" Exit code 1 and wait Exit code 2 still show. 2) extend _a_no in plugin/lib/sampo/friction.py. 3) run test_friction.
## Resume here
## Docs impact
none
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_friction` → exit 0 · Ran 2 tests in 6.4s (2 jobs, 8 at a time; slowest: UserPromptSubmit 1s, AllowCorpus 0s; cpu 4.4 s); 29 more green in the cache / OK [ran] [tree 91bf9512e2c4] [world c30dcdb9a4] (2026-11-19T03:31:38Z)
- (audit edge) `read the two patterns against the hook's 120-char target and wrapped commands` → a wait behind timeout or ';' still counts as a failure (safe side); --run sits well inside the cut in normal calls; grep's 124 no longer passes as a no-match [tree 91bf9512e2c4] (2026-11-19T03:31:46Z)
- (audit intent) `test covers each answer and the near-misses (exit 2, evidence exit 1, task waits, fm --typed 101)` → list, count and minutes now agree [tree 91bf9512e2c4] (2026-11-19T03:31:46Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_docs.PluginFiles test_left_out.LeftOut test_rename_aliases.RenameAliases test_run.EnvClassified` → exit 0 · Ran 0 tests in 5.9s (0 jobs, 8 at a time; slowest: ; cpu 5.1 s); 25 more green in the cache / OK [ran] [tree 91bf9512e2c4] [world c30dcdb9a4] (2026-11-19T03:37:33Z)
- (ac 1) `python3 plugin/tests/run.py test_friction` → exit 0 · covered by the train's gate run: 'python3 plugin/tests/run.py' ran test_friction on tree e7530345df3a [ran] [tree e7530345df3a] [world c30dcdb9a4] (2026-11-19T21:57:42Z)
- `python3 plugin/tests/run.py test_friction` → ✗ exit 1 · Ran 26 tests in 14.4s (5 jobs, 16 at a time; slowest: Friction 0s, Mining 0s, UserPromptSubmit 0s; cpu 10.6 s) / FAILED (5 classes: test_guard_cases.AllowCorpus, test_hooks.UserPromptSubmit, test_friction.Friction, test_ideas.BoardIdeas, test_outcomes.Mining) (start tree + this task's tests) [ran] [tree c24ff3b0c7e3] [world c30dcdb9a4] (2026-11-22T03:18:37Z)
- `python3 plugin/tests/run.py test_friction` → exit 0 · Ran 24 tests in 22.5s (3 jobs, 16 at a time; slowest: Friction 9s, UserPromptSubmit 1s, AllowCorpus 0s; cpu 17.5 s); 7 more green in the cache / OK [ran] [tree c24ff3b0c7e3] [world c30dcdb9a4] (2026-11-22T03:18:37Z)
- `python3 plugin/tests/run.py test_friction` → ✗ exit 1 · Ran 26 tests in 21.9s (26 jobs, 16 at a time; slowest: Friction.test_the_digest_names_each_kind_of_friction_and_a_pass_starts_the_next_after_it 0s, Fr … nder_either_spelling 0s, Friction.test_digest_labels_downstream_project_friction 0s; cpu 13.3 s) / FAILED (26 classes: test_guard_cases.AllowCorpus, test_hooks.UserPromptSubmit, test_friction.Friction.test_fm_next_calls_for_a_pass_every_n_closed_tasks_at_a_task_boundary, test_friction.Friction.test_a_pass_whose_brief_is_out_is_not_due_again, test_friction.Friction.test_a_pass_waits_two_hours_after_the_last_so_it_has_friction_to_read, +21 more) (start tree + this task's tests) [ran] [tree 8d6088ac117c] [world c30dcdb9a4] (2026-11-22T04:09:12Z)
- `python3 plugin/tests/run.py test_friction` → exit 0 · Ran 26 tests in 24.8s (5 jobs, 16 at a time; slowest: Friction 10s, UserPromptSubmit 1s, Mining 0s; cpu 18.8 s) / OK [ran] [tree 8d6088ac117c] [world c30dcdb9a4] (2026-11-22T04:09:12Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree e7ee37e61ee7] [world c30dcdb9a4] (2026-11-22T05:27:22Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip ed94803c4)` → as recorded before the merge, after lane tip ed94803c4 [tree e7ee37e61ee7] (2026-11-22T05:27:22Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip ed94803c4)` → as recorded before the merge, after lane tip ed94803c4 [tree e7ee37e61ee7] (2026-11-22T05:27:22Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip ed94803c4)` → as recorded before the merge, after lane tip ed94803c4 [tree e7ee37e61ee7] (2026-11-22T05:27:22Z)
## Log
- 2026-11-18T20:12:46Z created
- 2026-11-18T20:59:23Z criterion 1 verify: `placeholder` → `python3 plugin/tests/run.py test_friction`
- 2026-11-18T20:59:24Z planned: it has criteria and steps
- 2026-11-19T03:28:37Z lane: ~/.claude/foreman.lanes/T-4999 on foreman/T-4999
- 2026-11-19T03:31:38Z start point recorded late (no focus had kept one): its diff starts at fdf50b3
- 2026-11-19T03:31:47Z check started on ed94803c4 (pid 1042964, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-4999.log)
- 2026-11-19T03:37:22Z repo-shape modules green on ed94803c4: the check runs the rest without the classes
- 2026-11-19T03:37:33Z check green on ed94803c4
- 2026-11-19T21:57:39Z merged foreman/T-4999 in merge train
- 2026-11-19T21:58:05Z land: close refused: T-4999 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-4999 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-4999 --run "<test cmd>", both times), or say why there is none (sampo task set T-4999 --section "Regression test" --text "none: <why>"); its lane … @ 008ef9ab2a05 ed94803c4 4b96c957ba4d
- 2026-11-20T03:08:11Z verified: the full suite is green on a5f7e2086, which contains a5f7e2086
- 2026-11-20T19:57:16Z land --merged: left active: the trunk's gates are red, so no close rides on them: ✓ fm doctor → exit 0 · WARN core integrity protected core differs from the last commit: plugin/lib/sampo/louhi.py, plugin/lib/sampo/models.py — commit it through a task, or git checkout it back / fm doctor: OK (67 pass, 19 warn, 0 fail) (32.7 s)…
- 2026-11-20T20:19:25Z land: close refused: T-4999 not finished, nothing ran: 2 things missing; T-4999: the newest full sampo check on this tree failed (python3 plugin/tests/run.py: test_run.EnvClassified.test_every_env_name_sampo_reads_is_an_operator_switch_or_a_named_harness_name): fix it and run sampo check again before closing; no red→green proof: sampo task prove T-4999 --run "<test cmd>" (runs it on the start tree with this task's te… @ 008ef9ab2a05 ed94803c4 4b96c957ba4d
- 2026-11-22T00:37:00Z land --merged: left active: the trunk's gates are red, so no close rides on them: gate lock held by sampo check (pid 19982); waiting; sampo check: the load is sustained (39.2 over 5 minutes, 16 CPUs); going ahead, with a longer timeout
- 2026-11-22T02:01:05Z land: close refused: T-4999 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-4999 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-4999 --run "<test cmd>", both times), or say why there is none (sampo task set T-4999 --section "Regression test" --text "none: <why>"); its lane … @ 008ef9ab2a05 ed94803c4 c17377dad809
- 2026-11-22T02:43:42Z land: close refused: T-4999 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-4999 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-4999 --run "<test cmd>", both times), or say why there is none (sampo task set T-4999 --section "Regression test" --text "none: <why>"); its lane … @ 008ef9ab2a05 ed94803c4 022bffa543a5
- 2026-11-22T05:27:28Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T05:27:37Z done
- 2026-11-22T05:27:44Z committed 22d035959 (1 file)
- 2026-11-22T05:27:48Z lane removed: ~/.claude/foreman.lanes/T-4999
## Follow-ups captured
## Close fields
CHANGELOG: `sampo friction` no longer counts a `task wait` still running (exit 124) or ended unfinished (1), or a `task evidence --run` whose run reported a red test (101), as failed tool calls; the count and the minutes lost agree with the list (T-4999).
TITLE: Friction: a wait still running or a red evidence run is an answer, not a failed call (T-4999)
LESSON: An exit code is a failure only for the program that means it as one: read it with the command, as grep exit 1 already was.
NUMBERS: about 190 of the 2026-11-18 digest failed tool calls (111x 124, 24x 1, 55x 101) drop out.
DOCS: none
## Measurements
about 190 of the 2026-11-18 digest failed tool calls (111x 124, 24x 1, 55x 101) drop out.
## Lessons
- An exit code is a failure only for the program that means it as one: read it with the command, as grep exit 1 already was.
## Files touched
- plugin/tests/test_friction.py
