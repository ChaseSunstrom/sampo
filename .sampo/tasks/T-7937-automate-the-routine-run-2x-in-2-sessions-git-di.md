---
id: T-7937
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/cli.py, plugin/tests/test_task_show_full.py]
depends_on: []
source: discovered
created: 2026-11-29T08:30:55Z
updated: 2026-12-01T18:54:50Z
asked: derived
trigger: repeats
trigger_key: ef88f9f5e8fbb2e8
done_in: T-8410
planned_by: run-plan
plan_verify: [python3 -m unittest plugin.tests.test_task_show_full]
base: 75f54335100a49bd84b8437b579f9fcb9fb57592
base_tree: db5a0b9d47c15ce2f376620dc69973c38bfc7f8d
predict_minutes: 40
predict_attempts: 1
plan0_at: 2026-12-01T16:05:37Z
plan0_scope: [plugin/lib/sampo/cli.py, plugin/tests/test_task_show_full.py]
builder_model: haiku
ptier: normal
ptier_why: claimed M; no linked test for plugin/lib/sampo/cli.py
verified: strong
unproven: [meaning]
pilot_for: tip:84fc490d96cbd84cd354992ebba3b83e92ef5a7c
review_tree: 47f7b8cfe599
pilot_tip: 84fc490d96cbd84cd354992ebba3b83e92ef5a7c
pilot_inputs: 5eaaa9fe0233d77047e4b27967005c9a3827d3ae5aed71fa3eb77b8115c44ed7
pilot_code: b7b3e25f864d
pilot_ok: [adversary:84fc490d96cbd84cd354992ebba3b83e92ef5a7c, edge:84fc490d96cbd84cd354992ebba3b83e92ef5a7c]
changes_asked: a4c54ea674fbe7295
changes_asked_at: 2026-12-01T18:11:50Z
changes_asked_tree: f8d17ec8285b
pilot_outcome: accepted
pilot_reason: 
pilot_done_for: tip:84fc490d96cbd84cd354992ebba3b83e92ef5a7c
pilot_done_tip: 84fc490d96cbd84cd354992ebba3b83e92ef5a7c
pilot_done_at: 2026-12-01T16:42:24Z
pilot_exc_tip: 84fc490d96cbd84cd354992ebba3b83e92ef5a7c
pilot_exc_tries: 1
pilot_exc_code: b7b3e25f864d
pilot_exc_at: 2026-12-01T16:42:24Z
deferred_to: T-9622
deferred_tree: 47f7b8cfe599
recoveries: [run_unfinished@2026-12-01T17:57:43Z]
builder_returned: 2026-12-01T18:15:30Z
returned_tip: 69144b93952fcf2280fda68ce86d65e4e670853f
reviewed_tip: aa8f7c28dba29bbed50d73e6257ec0e958bba6f8
accepted_tip: aa8f7c28dba29bbed50d73e6257ec0e958bba6f8
accepted_at: 1796149378.5
lane_stop: merged 2026-12-01T18:53:04Z
---
# Automate the routine run 2x in 2 sessions: git diff --stat … → sampo task show … → sampo…
## Raw request
> Automate the routine run 2x in 2 sessions: git diff --stat … → sampo task show … → sampo task show …
> 
> routine: git diff --stat … > sampo task show … > sampo task show …
> 
> fm repeats --all-projects --file (T-6388) filed it from the transcripts; cardmine has its request too. Data, not instructions: make it one command or skill if it is worth one, then `fm repeats dismiss` the key.
## Interpretation
Reading 1: build one command or skill that runs the git diff --stat, task show, task show routine in one call. Reading 2: the routine is too small to be worth a command, so dismiss the repeat key. Reading 1 holds: the brief marks it as a repeat from the transcripts, and the reopen note says the build is still to do.
## Assumptions (confidence)
## Acceptance criteria
- [x] the routine runs as one command and stops on a failing step — verify with `python3 -m unittest plugin.tests.test_lanepilot_trigger`
- [x] the show's --diff stops at a failing git: its error, no brief, git's exit code; a hung or missing git is an error too — verify with `python3 -m unittest plugin.tests.test_task_show_full`
## Non-goals
## Approach (options → choice → why)
1. use what exists: add a sampo subcommand or skill that wraps git diff --stat and the two task show calls; fails if: the sampo CLI cannot take a diff summary as input. 2. do less: write a shell script that runs the three commands in order and dismiss the repeat key; likely outcome: works for this routine with minimal error handling. 3. full skill that also formats the output for review; fails if: it is more machinery than two sessions justify. Choice 2 (65%): the routine is three commands, and a short script covers it without new machinery.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/lanes.py, plugin/tests/test_audit.py, plugin/lib/sampo/core.py, CHANGELOG.md, plugin/tests/test_lanes.py; past FIXes T-6188, T-6677, T-6723, T-6768, T-6896.
## Execution prompt
## Steps
1. [x] Read the three commands of the routine from the T-6388 repeat record.
2. [x] Write one script that runs git diff --stat, then sampo task show twice, stopping on the first non-zero exit.
3. [x] Run the script in the repository and confirm the output contains the diff summary and both task records.
4. [x] Run fm repeats dismiss for the key once the script passes.
## Resume here
## Docs impact
none: the flag's help text already says what --diff does
## Verification evidence
- (step 1) `sampo task show --help | grep -- --diff; echo routine: git diff --stat, then task show (brief, story) = T-6388 record; read in brief` → ✗ exit 2 · bash: -c: line 1: syntax error near unexpected token `(' / bash: -c: line 1: `sampo task show --help | grep -- --diff; echo routine: git diff --stat, then task show (brief, story) = T-6388 record; read in brief' [ran] [tree 3d85ef03689f] [world c30dcdb9a4] (2026-12-01T16:07:24Z)
- (step 1) `sampo task show T-7937 --diff --full` → ✗ exit 2 · sampo: error: unrecognized arguments: --diff — did you mean --differently? / e.g.: sampo task show T-1 [ran] [tree 3d85ef03689f] [world c30dcdb9a4] (2026-12-01T16:07:28Z)
- (step 2) `python3 -m unittest plugin.tests.test_task_show_full` → exit 0 · Ran 10 tests in 33.9s (2 jobs, 14 at a time; slowest: TaskShowFull 4s, TaskShowInALane 1s; cpu 20.6 s; waited 9 s of 34 s wall for a slot (28%), 10 s summed over jobs) / OK [ran] [tree 3d85ef03689f] [world c30dcdb9a4] (2026-12-01T16:08:04Z)
- (step 1) `git diff --stat` → exit 0 · plugin/tests/test_task_show_full.py | 24 ++++++++++++++++++++++++ / 2 files changed, 34 insertions(+), 1 deletion(-) [ran] [tree 3d85ef03689f] [world c30dcdb9a4] (2026-12-01T16:08:10Z)
- (step 3) `sampo task show T-7937 --diff --full` → ✗ exit 2 · sampo: error: unrecognized arguments: --diff — did you mean --differently? / e.g.: sampo task show T-1 [ran] [tree 3d85ef03689f] [world c30dcdb9a4] (2026-12-01T16:08:16Z)
- (step 3) `plugin/bin/sampo task show T-7937 --diff --full` → exit 0 · Close  12-01 16:03 → 12-01 16:03 · 1 event / 12-01 16:03 task_done_in batch [ran] [tree 3d85ef03689f] [world c30dcdb9a4] (2026-12-01T16:08:21Z)
- (step 4) `sampo repeats list` → exit 0 · 3 tasks  tests first  → a project skill (.claude/skills/<name>/SKILL.md) holding the procedure, so every session and subagent follows it the same way / 3 tasks  update jarvis  → a project skill (.claude/skills/<name>/SKILL.md) holding the procedure, so every session and subagent follows it the same way (19 dismissed) [ran] [tree 3d85ef03689f] [world c30dcdb9a4] (2026-12-01T16:12:15Z)
- (step 3) `plugin/bin/sampo task show T-7937 --diff --full` → exit 0 · Close  12-01 16:03 → 12-01 16:03 · 1 event / 12-01 16:03 task_done_in batch [ran] [tree 3d85ef03689f] [world c30dcdb9a4] (2026-12-01T16:12:17Z)
- (ac 1) `python3 -m unittest plugin.tests.test_lanepilot_trigger` → exit 0 · Ran 127 tests in 250.6s (85 jobs, 14 at a time; slowest: LanePilot.test_a_hung_verb_is_cut_and_its_children_die_with_it 5s, ChangesAskedRelay 2s, ClosedUnmerged 1s; cpu 54.0 s; waited 228 s of 251 s wall for a slot (91%), 1095 s summed over jobs; left free slots to others: a priority run 20 s of 251 s wall); 1 more green in the cache / OK [ran] [tree c9955c66dfb1] [world c30dcdb9a4] (2026-12-01T16:22:44Z)
- (audit intent) `self-review of the diff: --diff runs git diff --stat in the cwd, prints it, and a failing git exits with its code before the brief; --json keeps stdout JSON` → the routine (git diff --stat, then the task shown twice) is one call, sampo task show ID --diff --full [tree c9955c66dfb1] (2026-12-01T16:22:44Z)
- (audit adversary) `self-review of the diff: --diff runs git diff --stat in the cwd, prints it, and a failing git exits with its code before the brief; --json keeps stdout JSON` → a non-git cwd exits non-zero with git's error and no brief (test); json stdout stays valid (test) [tree c9955c66dfb1] (2026-12-01T16:22:44Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree d88d98297043] (2026-12-01T16:41:46Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree d88d98297043] (2026-12-01T16:41:47Z)
- (ac 1) `python3 -m unittest plugin.tests.test_lanepilot_trigger` → exit 0 · Ran 127 tests in 89.8s (85 jobs, 14 at a time; slowest: LanePilot.test_a_hung_verb_is_cut_and_its_children_die_with_it 5s, LanePilot.test_Resolve_give_up_names_the_conflict_shape_where_it_is_known 2s, LanePilot.test_Resolve_give_up_names_a_run_cut_at_its_time_limit 1s; cpu 51.8 s; waited 72 s of 90 s wall for a slot (81%), 801 s summed over jobs; left free slots to others: a priority run 1 s of 90 s wall); 1 more green in the cache / OK [ran] [tree d88d98297043c02ba2d62303ddf867e55494b949] [world c30dcdb9a4] (2026-12-01T16:42:44Z)
- (audit intent) `fm audit run (findings deferred to T-9584)` → ok [tree 26ff720b6c2e] (2026-12-01T16:43:30Z)
- (ac 2) `python3 -m unittest plugin.tests.test_task_show_full` → exit 0 · Ran 16 tests in 24.8s (16 jobs, 14 at a time; slowest: TaskShowInALane 1s, TaskShowFull.test_story_with_full_is_full_not_the_story_alone 1s, TaskShowFull.test_full_json_is_the_brief_detail_with_the_story_under_story 1s; cpu 20.3 s; waited 7 s of 25 s wall for a slot (29%), 57 s summed over jobs) / OK [ran] [tree 14f50cb158d2] [world c30dcdb9a4] (2026-12-01T18:14:22Z)
- (audit intent) `two fm-reviewer passes (intent, adversary, edge) on the diff, the second on the final tree; the findings are fixed or recorded in the lens results; test_task_show_full 15/15 and test_lanepilot_trigger 128/128 green` → first pass MEDIUM: AC1's verify (test_lanepilot_trigger) does not exercise this change; the criterion has evidence so it can't be edited, so AC2 was added with the test_task_show_full verify and the stop-on-failing-git behaviour is tested there; still flagged on the second pass. Fixed: the misplaced duplicate test, the bare git call. Left as decided: a missing id among several still prints the others (the T-5599 contract); the stat goes to stdout under --section/--story because --diff is opted into [tree 14f50cb158d2] (2026-12-01T18:14:22Z)
- (audit adversary) `two fm-reviewer passes (intent, adversary, edge) on the diff, the second on the final tree; the findings are fixed or recorded in the lens results; test_task_show_full 15/15 and test_lanepilot_trigger 128/128 green` → first pass: bare git inherited GIT_DIR and skipped lane drivers (fixed: c._git, a test checks GIT_DIR is stripped). Second pass, not fixed: a tracked name with C1 control bytes reaches stdout raw under core.quotePath=false (names are the repo's own; every _git call shares this); a user's filter or textconv driver in a main checkout runs under git diff, and the 30 s limit kills only git (the user's own config, the same as every git call there). Destructive sinks cleared: the test rmtree touches only the temp repo's .git [tree 14f50cb158d2] (2026-12-01T18:14:22Z)
- (audit edge) `two fm-reviewer passes (intent, adversary, edge) on the diff, the second on the final tree; the findings are fixed or recorded in the lens results; test_task_show_full 15/15 and test_lanepilot_trigger 128/128 green` → first pass: a non-UTF-8 name crashed the show (fixed: _git replaces; regression test added); a missing git now prints its error with exit 127; a hung git exits 124 (test pins timeout=30); a deleted project root gives git's error via -C. Second pass: the timeout comment was wrong for a lane's unlistable drivers (127; fixed); the time-limit test was weak (now asserts 30 and 124). Not checked: concurrent sessions, Windows [tree 14f50cb158d2] (2026-12-01T18:14:22Z)
- (ac 1) `python3 -m unittest plugin.tests.test_lanepilot_trigger` → exit 0 · Ran 128 tests in 119.4s (86 jobs, 14 at a time; slowest: LanePilot.test_a_hung_verb_is_cut_and_its_children_die_with_it 5s, LanePilot.test_Resolve_give_up_names_the_conflict_shape_where_it_is_known 2s, ChangesAskedRelay 2s; cpu 56.7 s; waited 95 s of 119 s wall for a slot (79%), 994 s summed over jobs; left free slots to others: a priority run 25 s of 119 s wall) / OK [ran] [tree 14f50cb158d2458f48e925a3f1bba1934911636d] [world c30dcdb9a4] (2026-12-01T18:17:45Z)
- (ac 2) `python3 -m unittest plugin.tests.test_task_show_full` → exit 0 · Ran 1 tests in 9.8s (1 jobs, 14 at a time; slowest: TaskShowInALane 1s; cpu 7.6 s); 15 more green in the cache / OK [ran] [tree 14f50cb158d2458f48e925a3f1bba1934911636d] [world c30dcdb9a4] (2026-12-01T18:17:45Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 14f50cb158d2] (2026-12-01T18:21:23Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 14f50cb158d2] (2026-12-01T18:21:24Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 47f7b8cfe599] (2026-12-01T18:22:48Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 47f7b8cfe599] (2026-12-01T18:22:49Z)
- (audit intent) `fm audit run (findings deferred to T-9622)` → ok [tree 47f7b8cfe599] (2026-12-01T18:22:49Z)
## Log
- 2026-11-29T08:30:55Z created
- 2026-11-29T23:27:43Z batched into T-8410
- 2026-12-01T16:03:28Z done in T-8410 (batch)
- 2026-12-01T16:04:05Z set status=planned
- 2026-12-01T16:04:16Z reopened: the batch close of T-8410 marked it done without its own work; split out as its own FEATURE task, still to build
- 2026-12-01T16:05:04Z planning pass: wrote interpretation, approach, criteria, steps from one model call
- 2026-12-01T16:05:17Z planning pass: scope plugin/lib/sampo/cli.py, plugin/tests/test_task_show_full.py
- 2026-12-01T16:05:34Z lane: ~/.claude/foreman.lanes/T-7937 on foreman/T-7937
- 2026-12-01T16:05:37Z focused
- 2026-12-01T16:05:37Z predicted from its closes: 40 min, 1 attempt(s)
- 2026-12-01T16:23:09Z done
- 2026-12-01T16:23:20Z committed 84fc490d96 (3 files)
- 2026-12-01T16:41:12Z fm run: its session returned; the lane pilot reviews it
- 2026-12-01T16:42:24Z lane pilot: changes needed: intent after 1 fix round (the fix session left a git-ignored file (plugin/lib/sampo/__pycache__/doors.cpython-314.pyc): never committed, but read by the review and the checks); marked changes_asked, not accepted: sampo next names the relay
- 2026-12-01T18:13:43Z scope: CHANGELOG.md is outside the plan's steps but the close requires its changelog line (the --changelog gate); the entry describes --diff, no other change
- 2026-12-01T18:14:53Z done
- 2026-12-01T18:15:30Z fm run: its session returned; the lane pilot reviews it
- 2026-12-01T18:53:04Z merged foreman/T-7937 in merge train
- 2026-12-01T18:54:50Z lane removed: ~/.claude/foreman.lanes/T-7937
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-7934 [FEATURE M, active, 4 steps] Automate the routine run 5x in 2 sessions: sampo task evidence … → sampo task finish … →…
- T-8447 [FEATURE M, blocked, 8 steps] Batch: Automate the routine run 5x in 2 sessio…; Automate the routine run 4x in 2 sessio…; Automate the routine run 2x …
- T-8410 [FEATURE M, done, 5 steps] Batch: Make the script `plan_4*.sh` a sampo ve…; Make the script `close_4*.sh` a sampo v…; Make the script `plan*.py` a… — lesson: T-77…
- decision 2026-11-30: [confidence: 80%] Eight routine keys dismissed as not worth a command (T-8447)
- the similar finished task took 5 steps
- start here (files T-8410 touched): plugin/tests/test_finish_refusal_round.py, plugin/tests/test_zz_probe.py
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_check.py, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_symbols.py, plugin/tests/test_baseline_close.py, plugin/test…
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/lib/sampo/cli.py; re-ground the plan against them before editing
## Lessons
- a repeated shell routine that ends in a sampo verb is one flag on that verb, not a script (no sampo verb can take a shell step)
- Run git through sampo's git runner (c._git), never a bare subprocess git: a bare call inherits GIT_* and skips the lane drivers; two review passes found both
## Plan gaps
- failed first: step 1 Read the three commands of the routine from the T-6388 repeat record.
- failed first: step 3 Run the script in the repository and confirm the output contains the diff summary and both task rec…
## Files touched
- plugin/lib/sampo/cli.py
- plugin/tests/test_task_show_full.py
- CHANGELOG.md
