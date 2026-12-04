---
id: T-4601
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-14T02:15:59Z
updated: 2026-11-14T04:44:20Z
builder_model: haiku
base: 8b2baad0752ce84cce92dc432dc2ca5da1acd883
base_tree: d8da91d85ab7cecb69c748d7e30bac3ab8ecec2d
predict_minutes: 56
predict_attempts: 1
plan0_at: 2026-11-14T02:17:08Z
plan0_scope: []
builder_returned: 2026-11-14T02:39:08Z
lane_stop: merged 2026-11-14T03:29:40Z
verified: strong
unproven: [docs]
lane_verified: 783534922f93d1ca1655f05e18c5fc513055fad6
---
# FIX!: sampo pause off prints 'Pause lifted' while the project stays PAUSED: the user's…
## Raw request
> FIX!: sampo pause off prints 'Pause lifted' while the project stays PAUSED: the user's words 'can you pause this' set the project's own paused flag (meta paused, the PAUSE override in the prompt hook), which only a later message read as RESUME clears; the user typed sampo pause off twice on 2026-11-13 and said 'continue both sessions' and the state still read PAUSED with the drive off. sampo pause off must lift the project flag too (every project that has it, named in its output), sampo pause with no argument must report it, and the state line must say which pause it is
## Interpretation
Reading 1 (chosen): Sampo has two pauses a user cannot tell apart: the machine-wide flag (state/PANIC, sampo pause on/off) and a project's own flag (meta paused, set when a whole user message is a pause word, cleared only by a whole message 'resume'). sampo pause off lifts the first and says 'Pause lifted' while the second still stops the drive; sampo pause (status) says 'Not paused'. Wanted: sampo pause off also clears the project flag in every project that has it and names those projects; sampo pause on its own reports both flags (which projects are paused on their own, and how each is lifted); sampo state and the session-start line say which pause it is ('paused in this project' vs 'paused everywhere'). The guard's rule that an agent never lifts a user's pause is unchanged: this is what the user's own sampo pause off does. Reading 2 (ruled out): remove the project flag; a user's 'stop' in one project should not stop the others. Reading 3 (ruled out): only document that 'resume' lifts it; the user typed the documented verb twice.
## Assumptions (confidence)
## Acceptance criteria
- [x] sampo pause off clears the project's own paused flag in every project that has it and names them (with -p, only that project's), sampo pause with no argument reports projects paused on their own, and sampo state says whether the pause is the project's or everywhere — verify with `python3 plugin/tests/run.py test_pause_both`
## Non-goals
No change to the guard; no change to what sets either flag; no word list widened.
## Approach (options → choice → why)
1) use what exists: cmd_pause, core.set_panic, core.read_meta/write_meta under the project lock, the projects list (sampo projects); pause off walks the projects and clears meta paused, the status path lists them, state_data's line names the kind. Measure: a fixture with two projects, one with meta paused: before, pause off leaves it and status says not paused; after, both lifted and named. Likely outcome: one verb lifts every pause the user set; fails if: the guard's pause-off rule reads the project clear as an agent's act when an agent runs it (it already refuses an agent's sampo pause off before the verb runs, so nothing changes there; a test pins that the verb itself has no agent check added or removed). 2) a separate sampo resume verb. Likely outcome: explicit; fails if: the user still types pause off. 3) do less: status reports it. Likely outcome: visible; fails if: still not lifted. Choice 1 (85%).
## Risks and rollback
Risk: clearing a project flag the user set for one project when they meant to lift only the machine-wide one; the output names every project it lifted, and sampo pause off -p PROJECT lifts only that project's flag and leaves the others. Rollback: revert the commit.
## Execution prompt
## Steps
1. [x] read cmd_pause, set_panic, the prompt hook's PAUSE/RESUME override, state_data and the session-start line; failing tests in plugin/tests/test_pause_both.py on two fixture projects; the fix; help text; map note in a docs/map shard
## Resume here
## Docs impact
docs/map/ops-3.md (new two-pauses bullet), the `sampo pause` help text in cli.py
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_pause_both` → ✗ exit 1 · Ran 16 tests in 9.6s (16 jobs, 8 at a time; slowest: BothPauses.test_the_session_start_line_says_the_pause_is_this_project_s 1s, BothPauses.test_pause_off_lifts_the_machine_pause_and_the_project_pause_together 1s, BothPauses.test_a_session_s_own_pause_off_leaves_the_user_s_project_pause 1s; cpu 6.8 s; waited 26 s for a slot) / FAILED (1 classes: test_pause_both.BothPauses.test_bare_pause_reports_the_projects_paused_on_their_own_and_how_to_lift_them) [ran] [tree 3fb10fdd15bd] [world c30dcdb9a4] (2026-11-14T02:20:11Z)
- (ac 1) `python3 plugin/tests/run.py test_pause_both` → exit 0 · Ran 16 tests in 16.5s (16 jobs, 8 at a time; slowest: BothPauses.test_a_second_pause_off_changes_nothing 1s, BothPauses.test_the_session_start_line_says_the_pause_is_this_project_s 1s, BothPauses.test_a_session_s_own_pause_off_leaves_the_user_s_project_pause 1s; cpu 10.6 s; waited 28 s for a slot) / OK [ran] [tree a4ea297c9b44] [world c30dcdb9a4] (2026-11-14T02:20:34Z)
- (step 1) `python3 plugin/tests/run.py test_pause_both` → exit 0 · Ran 16 tests in 16.5s (16 jobs, 8 at a time; slowest: BothPauses.test_a_second_pause_off_changes_nothing 1s, BothPauses.test_the_session_start_line_says_the_pause_is_this_project_s 1s, BothPauses.test_a_session_s_own_pause_off_leaves_the_user_s_project_pause 1s; cpu 10.6 s; waited 28 s for a slot) / OK [ran] [tree a4ea297c9b44] [world c30dcdb9a4] (2026-11-14T02:20:34Z)
- (step 1) `python3 plugin/tests/run.py test_pause_both` → exit 0 · Ran 16 tests in 16.0s (16 jobs, 8 at a time; slowest: BothPauses.test_the_session_start_line_says_the_pause_is_this_project_s 1s, BothPauses.test_pause_off_lifts_the_machine_pause_and_the_project_pause_together 1s, BothPauses.test_pause_off_with_p_lifts_only_that_project_s_flag_and_leaves_the_machine_pause 1s; cpu 10.7 s; waited 25 s for a slot) / OK [ran] [tree 4c25ebc8c5b4] [world c30dcdb9a4] (2026-11-14T02:21:04Z)
- `python3 plugin/tests/run.py test_pause_both` → ✗ exit 1 · Ran 17 tests in 29.8s (17 jobs, 8 at a time; slowest: BothPauses.test_the_session_start_line_says_the_pause_is_this_project_s 1s, BothPauses.test_a_se … h.BothPauses.test_the_session_start_line_says_the_pause_is_this_project_s, test_pause_both.BothPauses.test_pause_off_json_lists_the_projects_it_lifted, test_pause_both.BothPauses.test_a_session_s_own_pause_off_with_p_leaves_that_project_s_pause_too, test_pause_both.BothPauses.test_pause_off_lifts_every_project_s_own_pause_and_names_them, test_pause_both.BothPauses.test_pause_off_lifts_the_machine_pause_and_the_project_pause_together, +10 more) (start tree + this task's tests) [ran] [tree 6081c297b9a5] [world c30dcdb9a4] (2026-11-14T02:55:07Z)
- `python3 plugin/tests/run.py test_pause_both` → exit 0 · Ran 17 tests in 16.2s (17 jobs, 8 at a time; slowest: BothPauses.test_the_session_start_line_says_the_pause_is_this_project_s 1s, BothPauses.test_pause_off_lifts_the_machine_pause_and_the_project_pause_together 1s, BothPauses.test_a_session_s_own_pause_off_leaves_the_user_s_project_pause 1s; cpu 11.2 s; waited 25 s for a slot) / OK [ran] [tree 6081c297b9a5] [world c30dcdb9a4] (2026-11-14T02:55:07Z)
- (audit intent) `read _pause_off, cmd_pause's status path and the builder's report at the lane tip against the user's two sampo pause off calls that left the project paused` → pass: pause off lifts the machine flag and each project's own, names them; status and state say which pause [tree d8da91d85ab7] (2026-11-14T03:01:11Z)
- (audit edge) `walked: -p, nothing paused, a busy project lock, a second pause off, a session's own stamped call with and without -p` → pass: -p lifts one; busy is reported; a stamped call lifts nothing of the user's [tree d8da91d85ab7] (2026-11-14T03:01:11Z)
- (audit adversary) `the commit security review flagged the -p branch hardcoding the caller as the user; fixed (the stamp is read in both branches), test added that the guard refuses the call and that a stamped call reaching the verb lifts nothing; test_pause_both test_panic test_pause_owner test_hooks` → pass: OK after the fix [tree d8da91d85ab7] (2026-11-14T03:01:11Z)
- (ac 1) `python3 plugin/tests/run.py test_pause_both` → exit 0 · Ran 17 tests in 7.4s (17 jobs, 8 at a time; slowest: BothPauses.test_the_session_start_line_says_the_pause_is_this_project_s 1s, BothPauses.test_state_says_the_pause_is_this_project_s 1s, BothPauses.test_a_session_s_own_pause_off_leaves_the_user_s_project_pause 1s; cpu 9.6 s) / OK [ran] [tree ccb749bbf87f] [world c30dcdb9a4] (2026-11-14T03:29:55Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 215113bfa)` → as recorded before the merge, after lane tip 215113bfa [tree ccb749bbf87f] (2026-11-14T03:29:55Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 215113bfa)` → as recorded before the merge, after lane tip 215113bfa [tree ccb749bbf87f] (2026-11-14T03:29:55Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 215113bfa)` → as recorded before the merge, after lane tip 215113bfa [tree ccb749bbf87f] (2026-11-14T03:29:55Z)
## Log
- 2026-11-14T02:15:59Z created
- 2026-11-14T02:16:35Z correction to the request's cause: the project flag (meta paused) is set by the prompt hook's PAUSE override, which fires only when a whole message is one of core._PAUSE's words; when it was set is not known. What is known (2026-11-13): sampo pause off printed 'Pause lifted' twice, sampo pause (status) printed 'Not paused', and sampo state still printed 'Drive: on · PAUSED' with the session start line 'Drive: on, paused'. Only a whole message 'resume' clears meta paused; no verb does.
- 2026-11-14T02:16:40Z planned: it has criteria and steps
- 2026-11-14T02:16:44Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4601.builder.md
- 2026-11-14T02:17:08Z focused
- 2026-11-14T02:17:08Z predicted from its closes: 56 min, 1 attempt(s)
- 2026-11-14T02:39:08Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-14T03:29:40Z merged worktree-agent-a68a2158376a78013 in merge train
- 2026-11-14T03:30:26Z done
- 2026-11-14T03:30:33Z committed f84abcb94 (1 file)
- 2026-11-14T03:30:37Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a68a2158376a78013
- 2026-11-14T04:44:20Z verified: the full suite is green on 3081d3516, which contains 783534922
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4190 [FEATURE M, done, 4 steps] FEATURE: pause knows who set it: a pause set by an agent's command (or by the bare-verb… — lesson: Tell who did something by structure …
- T-0436 [SECURITY M, done, 3 steps] fm pause: one flag stops everything Foreman runs unattended — lesson: a kill switch is one flag every launcher checks at its own entry…
- T-4132 [FIX S, done, 3 steps] FIX: a bare `sampo pause` (no on/off) pauses every project: run as a status check on the… — lesson: A verb typed to look at a state must ne…
- decision 2026-11-11: [outward] The machine-wide pause I set by mistake (bare sampo pause, 23:47 and again 00:49) was removed by my own new test's late cleanup (T-4196: a…
## Close fields
CHANGELOG: `sampo pause off` now also lifts each project's own pause (naming the projects, or only the `-p` project), bare `sampo pause` reports projects paused on their own, and `sampo state` and the session start say whether the pause is the project's or everywhere (T-4601)
TITLE: sampo pause off lifts the project's own pause too and says which pause it is (T-4601)
LESSON: when one state has two switches, the verb that lifts it must lift both or say which one is still on, and every status line must name the switch, not just the word "paused".
NUMBERS: none: a behaviour fix, not a measured gain
DOCS: docs/map/ops-3.md (new two-pauses bullet), the `sampo pause` help text in cli.py
WHY-NOT-CAUGHT: none: no test or gate modelled the project's own paused flag beside the machine-wide PANIC flag; the T-4190 tests covered only the machine flag, so pause off read as a full lift.
## Measurements
none: a behaviour fix, not a measured gain
## Why not caught
none: no test or gate modelled the project's own paused flag beside the machine-wide PANIC flag; the T-4190 tests covered only the machine flag, so pause off read as a full lift.
## Lessons
- when one state has two switches, the verb that lifts it must lift both or say which one is still on, and every status line must name the switch, not just the word "paused".
## Files touched
- plugin/tests/test_pause_both.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/hooks.py
- plugin/lib/sampo/cli.py
- docs/map/ops-3.md
