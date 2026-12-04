---
id: T-6357
type: FIX
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/core.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/smith.py, plugin/lib/sampo/sync.py, plugin/tests/test_lanepilot_fix.py]
depends_on: []
source: discovered
created: 2026-11-25T09:33:44Z
updated: 2026-12-03T05:31:34Z
asked: derived
builder_model: haiku
predict_minutes: 22
predict_attempts: 1
plan0_at: 2026-11-25T09:50:35Z
plan0_scope: [plugin/lib/sampo/lanepilot.py]
local_escalated: 2026-11-25T09:50:38Z
base: f97fe0b015b65da696266c9d02b412be54f0039a
base_tree: 40dbbca00c5c45970b87b212d822531f9d002467
review_tree: f71e56e79e5c
run_kept: ~/.claude/foreman/.claude/worktrees/agent-a5be60bd5083a9c44
resume_why: the land parked the lane: red_after_merge
pilot_tip: 7ba00312ca589f09c3a9c7df8e7b431394183136
pilot_code: c6726b054b63
pilot_ok: []
pilot_reason: 
pilot_for: 2026-11-29T17:22:45Z
pilot_done_at: 2026-11-29T17:32:03Z
pilot_exc_tip: 7ba00312ca589f09c3a9c7df8e7b431394183136
pilot_exc_tries: 3
changes_asked: lane-pilot
changes_asked_tree: b15c5d06fe00
pilot_done_for: 2026-11-29T17:22:45Z
pilot_done_tip: c5ff361f0480747adcdd5e873518d3725ef9dba5
pilot_outcome: accepted
ptier: normal
ptier_why: claimed M; 6 files; 298 changed lines; no linked test for plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/lanepilot.py, 2 left out
lane_branch: worktree-agent-a5be60bd5083a9c44
deferred_to: T-8114
deferred_tree: f71e56e79e5c
reviewed_tip: 6744a8f765cc2496af637d44c0fe23365738756b
accepted_tip: 6744a8f765cc2496af637d44c0fe23365738756b
accepted_at: 1795973519.9
lane_stop_tip: 6744a8f765cc2496af637d44c0fe23365738756b
parked_tip: 1817910a20aeb09fcf226dbec1696d6950e45862
parked_for: T-9728
builder: 2026-12-03T05:31:34Z
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
---
# Pilot git guard trips on Sampo's own writes to the shared .git/info/exclude: T-6335's fix round was spent (2026-11-25 03:30) because a lead-side sampo lane brief appended /.fm-scratch/ (T-6297's once-only line) while the fix session ran
## Raw request
> Pilot git guard trips on Sampo's own writes to the shared .git/info/exclude: T-6335's fix round was spent (2026-11-25 03:30) because a lead-side sampo lane brief appended /.fm-scratch/ (T-6297's once-only line) while the fix session ran
## Interpretation
Reading 1 (chosen, ANDON option 1, decided 2026-11-27): the pilot holds a guard lock over each fix session; every Sampo writer of the shared info/exclude takes it non-blocking, and a line that finds it held is queued in Sampo state and appended by the pilot after the session guard check; the guard hashes info/exclude raw. Reading 2 (ruled out): keep the ledger outside the session reach behind a secret the session cannot read; it needs a secret and still trusts whoever can write .git.
## Assumptions (confidence)
## Acceptance criteria
- [ ] an append to the shared info/exclude of a line Sampo itself writes (T-6297's /.fm-scratch/, cli._git_exclude's, smith's) during a fix session is not a guard change, while any other exclude, config, attributes or hook change still is — verify with `python3 plugin/tests/run.py test_lanepilot_fix -k GuardOwnExcludeLine`
## Non-goals
## Approach (options → choice → why)
Ledger, not a constant: core.git_exclude_add is the one writer for every Sampo line in info/exclude; it records each line in the shared git dir's sampo-excludes first. _git_guard hashes info/exclude minus the ledgered lines. Rejected: (a) a constant list of lines (smith writes per-folder lines), (b) writers take the pilot lock (blocks lead commits for a whole fix session). Any other exclude line still trips the guard.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanepilot.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/train.py, plugin/tests/test_lanes.py; past FIXes T-5444, T-6496, T-6570, T-6756, T-6896.
## Execution prompt
## Steps
1. [x] test-first: GuardOwnExcludeLine red on trunk
2. [x] _git_guard hashes info/exclude minus the lines Sampo's own writers add (one shared constant they all use); or the writers take the pilot's guard lock; NUMBERS: none
3. [x] ANDON answered (decision 2026-11-27, option 1): the pilot's guard lock. core.git_exclude_add takes the guard lock non-blocking; while a fix session holds it, queue the line in Sampo's state and have the pilot append queued lines after the session's guard check; _git_guard hashes info/exclude raw (drop the ledger exemption and .git/sampo-excludes). Rewrite GuardOwnExcludeLine to assert: a mid-session Sampo write is queued not written, a session's own exclude/ledger write is a change, queued lines land after the check. Merge foreman/build first (core.py conflicts).
## Resume here
<!-- auto -->
- 2026-11-27T22:51:54Z step 3/3: ANDON answered (decision 2026-11-27, option 1): the pilot's guard lock. core.git_exclude_add takes the guard lock non-blocking; while a fix session holds it, queue the line in Sampo's state and have the pilot append queued lines after the session's guard check; _git_guard hashes info/exclude raw (drop the ledger exemption and .git/sampo-excludes). Rewrite GuardOwnExcludeLine to assert: a mid-session Sampo write is queued not written, a session's own exclude/ledger write is a change, queued lines land after the check. Merge foreman/build first (core.py conflicts).
- git: foreman/T-6357; 300 uncommitted: CHANGELOG.md, MASTER.md, README.md, docs/board.md, docs/map/files-1.md, docs/map/files-lib-1.md, docs/map/files-lib-2.md, docs/map/files-lib-3.md, docs/map/files-lib-4.md, docs/map/files-lib-5.md
- touched since last checkpoint: plugin/lib/sampo/core.py, plugin/lib/sampo/lanepilot.py
- ruled out: ledger path (same in writer and guard), snapshot values in the common dir (correct: DBG2 shows owned={S}).
- ruled out: ledger path mismatch, common-dir snapshot values. Result: test_lanepilot_fix 155 OK, GuardOwnExcludeLine 14 OK after removing test_zz_debug_snapshot.
## Docs impact
## Verification evidence
- (ac 1) `timeout 300 python3 plugin/tests/run.py test_lanepilot_fix -k GuardOwnExcludeLine 2>&1 | tail -40` → ✗ exit 1 · Ran 4 tests in 9.5s (1 jobs, 16 at a time; slowest: GuardOwnExcludeLine 1s; cpu 5.7 s) / FAILED (1 classes: test_lanepilot_fix.GuardOwnExcludeLine) [ran] [tree 4d7d4e757124] [world c30dcdb9a4] (2026-11-25T17:38:21Z)
- (step 2) `python3 plugin/tests/run.py test_lanepilot_fix -k GuardOwnExcludeLine` → exit 0 · Ran 4 tests in 2.6s (1 jobs, 16 at a time; slowest: GuardOwnExcludeLine 1s; cpu 2.1 s) / OK [ran] [tree 7567574708cb] [world c30dcdb9a4] (2026-11-25T17:51:28Z)
- (step 2) `python3 plugin/tests/run.py test_sync test_scratch_root test_smith_commit_scope test_core test_targets test_lane_train` → exit 0 · Ran 18 tests in 37.0s (15 jobs, 16 at a time; slowest: Migrate 3s, Branch 2s, ReviewBeforeTrain 1s; cpu 34.3 s; waited 7 s of 37 s wall for a slot (19%), 47 s summed over jobs); 511 more green in the cache / OK [ran] [tree 7567574708cb] [world c30dcdb9a4] (2026-11-25T17:52:06Z)
- `python3 plugin/tests/run.py test_lanepilot_fix -k GuardOwnExcludeLine` → ✗ exit 1 · Ran 4 tests in 11.2s (1 jobs, 16 at a time; slowest: GuardOwnExcludeLine 2s; cpu 6.9 s) / FAILED (1 classes: test_lanepilot_fix.GuardOwnExcludeLine) (start tree + this task's tests) [ran] [tree 7567574708cb] [world c30dcdb9a4] (2026-11-25T17:52:32Z)
- `python3 plugin/tests/run.py test_lanepilot_fix -k GuardOwnExcludeLine` → exit 0 · Ran 4 tests in 3.3s (1 jobs, 16 at a time; slowest: GuardOwnExcludeLine 2s; cpu 2.1 s) / OK [ran] [tree 7567574708cb] [world c30dcdb9a4] (2026-11-25T17:52:32Z)
- (step 1) `python3 plugin/tests/run.py test_lanepilot_fix -k GuardOwnExcludeLine` → exit 0 · Ran 5 tests in 2.6s (1 jobs, 16 at a time; slowest: GuardOwnExcludeLine 1s; cpu 2.1 s) / OK [ran] [tree 30468906357a] [world c30dcdb9a4] (2026-11-25T18:02:22Z)
- (step 2) `python3 plugin/tests/run.py test_lanepilot_fix -k GuardOwnExcludeLine` → exit 0 · Ran 5 tests in 2.8s (1 jobs, 16 at a time; slowest: GuardOwnExcludeLine 2s; cpu 2.1 s) / OK [ran] [tree 30468906357a] [world c30dcdb9a4] (2026-11-25T18:02:25Z)
- `python3 plugin/tests/run.py test_lanepilot_fix -k GuardOwnExcludeLine` → ✗ exit 1 · Ran 5 tests in 9.2s (1 jobs, 16 at a time; slowest: GuardOwnExcludeLine 2s; cpu 6.7 s) / FAILED (1 classes: test_lanepilot_fix.GuardOwnExcludeLine) (start tree + this task's tests) [ran] [tree 30468906357a] [world c30dcdb9a4] (2026-11-25T18:02:47Z)
- `python3 plugin/tests/run.py test_lanepilot_fix -k GuardOwnExcludeLine` → exit 0 · Ran 5 tests in 2.9s (1 jobs, 16 at a time; slowest: GuardOwnExcludeLine 2s; cpu 2.2 s) / OK [ran] [tree 30468906357a] [world c30dcdb9a4] (2026-11-25T18:02:47Z)
- (ac 1) `timeout 300 python3 plugin/tests/run.py test_lanepilot_fix -k GuardOwnExcludeLine 2>&1 | grep -E "^(FAIL|ERROR|OK|FAILED|Ran)" | head -6` → ✗ exit 1 · Ran 7 tests in 5.3s (1 jobs, 16 at a time; slowest: GuardOwnExcludeLine 2s; cpu 2.6 s) / FAILED (1 classes: test_lanepilot_fix.GuardOwnExcludeLine) [ran] [tree 28696d5906e6] [world c30dcdb9a4] (2026-11-25T18:06:58Z)
- (audit intent) `sampo:fm-reviewer afa2d490bc8a88631` → approve with nits, 0 findings [tree 5c9e415713a1] (2026-11-25T18:22:41Z)
- (audit adversary) `sampo:fm-reviewer afa2d490bc8a88631` → approve with nits, 2 findings [tree 5c9e415713a1] (2026-11-25T18:22:41Z)
- (audit edge) `sampo:fm-reviewer afa2d490bc8a88631` → approve with nits, 4 findings [tree 5c9e415713a1] (2026-11-25T18:22:41Z)
- (ac 1) `timeout 300 python3 plugin/tests/run.py test_lanepilot_fix -k GuardOwnExcludeLine 2>&1 | grep -E "^(FAIL|ERROR|OK|FAILED|Ran)" | head -8` → exit 0 · Ran 9 tests in 3.9s (1 jobs, 16 at a time; slowest: GuardOwnExcludeLine 3s; cpu 3.1 s) / OK [ran] [tree 1cbe5ef2bb08] [world c30dcdb9a4] (2026-11-25T18:23:31Z)
- (ac 1) `timeout 300 python3 plugin/tests/run.py test_lanepilot_fix -k GuardOwnExcludeLine 2>&1 | tail -40` → exit 0 · Ran 9 tests in 5.4s (1 jobs, 16 at a time; slowest: GuardOwnExcludeLine 3s; cpu 3.1 s) / OK [ran] [tree 1cbe5ef2bb08] [world c30dcdb9a4] (2026-11-27T06:50:28Z)
- (step 2) `python3 plugin/tests/run.py test_lanepilot_fix -k GuardOwnExcludeLine` → exit 0 · Ran 9 tests in 3.8s (1 jobs, 16 at a time; slowest: GuardOwnExcludeLine 3s; cpu 3.0 s) / OK [ran] [tree 1cbe5ef2bb08] [world c30dcdb9a4] (2026-11-27T07:01:22Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 1cbe5ef2bb08] (2026-11-27T07:33:32Z)
- (step 2) `python3 plugin/tests/run.py test_lanepilot_fix -k GuardOwnExcludeLine` → exit 0 · Ran 9 tests in 5.5s (9 jobs, 16 at a time; slowest: GuardOwnExcludeLine.test_a_built_folder_line_smith_writes_is_not_a_change 1s, GuardOwnExcludeLine.test_any_other_exclude_line_is_still_a_change 1s, GuardOwnExcludeLine.test_a_session_deleting_a_line_sampo_claimed_is_a_change 1s; cpu 5.0 s) / OK [ran] [tree 1cbe5ef2bb08] [world c30dcdb9a4] (2026-11-27T08:21:30Z)
- (ac 1) `FOREMAN_NO_TEST_CACHE=1 timeout 600 python3 plugin/tests/run.py test_lanepilot_fix -k GuardOwnExcludeLine 2>&1 | grep -E "^(FAIL|ERROR):|^Ran|^OK|^FAILED" | head -12` → ✗ exit 1 · Ran 14 tests in 12.6s (1 jobs, 16 at a time; slowest: GuardOwnExcludeLine 4s; cpu 4.2 s) / FAILED (1 classes: test_lanepilot_fix.GuardOwnExcludeLine) [ran] [tree 6949cfbe695c] [world c30dcdb9a4] (2026-11-27T08:36:41Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree a2938c05a41b] (2026-11-27T08:39:10Z)
- (audit edge) `sampo:fm-reviewer a49ff3e8f0a1313fd` → approve with nits, 2 findings [tree e121e0b5d41c] (2026-11-27T08:46:42Z)
- (audit intent) `sampo:fm-reviewer a49ff3e8f0a1313fd` → approve with nits, 0 findings [tree e121e0b5d41c] (2026-11-27T08:46:42Z)
- (step 1) `python3 plugin/tests/run.py test_lanepilot_fix -k GuardOwnExcludeLine` → exit 0 · Ran 14 tests in 5.7s (1 jobs, 16 at a time; slowest: GuardOwnExcludeLine 4s; cpu 4.1 s) / OK [ran] [tree db495e6af0a7] [world c30dcdb9a4] (2026-11-27T08:47:49Z)
- (step 1) `python3 plugin/tests/run.py test_lanepilot_fix` → exit 0 · Ran 155 tests in 123.3s (136 jobs, 16 at a time; slowest: GuardOwnExcludeLine 6s, Exhausted.test_exhausted_after_two_rounds_the_lane_is_marked_changes_asked_and_never_accepted 3s, Drivers 3s; cpu 163.2 s; waited 99 s of 123 s wall for a slot (80%), 474 s summed over jobs) / OK [ran] [tree c6a6ee2a63df] [world c30dcdb9a4] (2026-11-27T08:49:53Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree c6a6ee2a63df] (2026-11-27T09:30:20Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 4b4d004b0833] (2026-11-27T16:22:14Z)
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_lanepilot_fix -k GuardOwnExcludeLine 2>&1 | tail -60` → exit 0 · Ran 12 tests in 23.4s (12 jobs, 16 at a time; slowest: GuardOwnExcludeLine.test_a_sampo_line_written_during_a_session_is_queued_not_written 2s, GuardOwnExcludeLine.test_an_unreadable_exclude_still_gets_the_line_led_by_a_newline 2s, GuardOwnExcludeLine.test_a_writer_with_no_session_writes_its_line_at_once 2s; cpu 12.2 s; waited 13 s of 23 s wall for a slot (54%), 69 s summed over jobs) / OK [ran] [tree b15c5d06fe00] [world c30dcdb9a4] (2026-11-27T22:53:51Z)
- (step 3) `timeout 600 python3 plugin/tests/run.py test_lanepilot_fix -k GuardOwnExcludeLine 2>&1 | tail -60` → exit 0 · Ran 12 tests in 23.4s (12 jobs, 16 at a time; slowest: GuardOwnExcludeLine.test_a_sampo_line_written_during_a_session_is_queued_not_written 2s, GuardOwnExcludeLine.test_an_unreadable_exclude_still_gets_the_line_led_by_a_newline 2s, GuardOwnExcludeLine.test_a_writer_with_no_session_writes_its_line_at_once 2s; cpu 12.2 s; waited 13 s of 23 s wall for a slot (54%), 69 s summed over jobs) / OK [ran] [tree b15c5d06fe00] [world c30dcdb9a4] (2026-11-27T22:53:51Z)
- (ac 1) `timeout 300 python3 plugin/tests/run.py test_lanepilot_fix -k GuardOwnExcludeLine 2>&1 | tail -60` → exit 0 · Ran 12 tests in 3.3s (1 jobs, 16 at a time; slowest: GuardOwnExcludeLine 2s; cpu 3.0 s) / OK [ran] [tree b15c5d06fe00] [world c30dcdb9a4] (2026-11-28T04:46:08Z)
- `python3 plugin/tests/run.py test_lanepilot_fix -k GuardOwnExcludeLine` → exit 0 · Ran 12 tests in 7.5s (12 jobs, 16 at a time; slowest: GuardOwnExcludeLine.test_a_queued_line_is_written_by_the_next_writer_once_the_lock_is_free 1s, GuardOwnExcludeLine.test_a_session_writing_its_own_exclude_line_is_a_change 1s, GuardOwnExcludeLine.test_a_missing_exclude_stays_missing_while_a_session_holds_the_lock 1s; cpu 6.7 s; waited 6 s of 7 s wall for a slot (74%), 35 s summed over jobs) / OK [ran] [tree b15c5d06fe00] [world c30dcdb9a4] (2026-11-28T05:06:19Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree b15c5d06fe00] (2026-11-28T13:00:24Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree b15c5d06fe00] (2026-11-28T13:00:24Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree b15c5d06fe00] (2026-11-28T13:00:25Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot_fix -k GuardOwnExcludeLine` → exit 0 · Ran 12 tests in 28.3s (12 jobs, 16 at a time; slowest: GuardOwnExcludeLine.test_an_unreadable_exclude_still_gets_the_line_led_by_a_newline 1s, GuardOwnExcludeLine.test_a_missing_exclude_stays_missing_while_a_session_holds_the_lock 1s, GuardOwnExcludeLine.test_a_session_changing_the_exclude_file_itself_is_a_change 1s; cpu 12.1 s; waited 20 s of 28 s wall for a slot (71%), 118 s summed over jobs) / OK [ran] [tree 41200628f195] [world c30dcdb9a4] (2026-11-29T17:15:50Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot_fix -k GuardOwnExcludeLine` → exit 0 · Ran 12 tests in 25.8s (12 jobs, 16 at a time; slowest: GuardOwnExcludeLine.test_a_missing_exclude_stays_missing_while_a_session_holds_the_lock 4s, GuardOwnExcludeLine.test_a_writer_with_no_session_writes_its_line_at_once 3s, GuardOwnExcludeLine.test_the_queued_lines_land_after_the_guard_check 3s; cpu 7.6 s; waited 20 s of 26 s wall for a slot (78%), 161 s summed over jobs) / OK [ran] [tree 41200628f195c41adc89e76f9423b50cefd2fe4b] [world c30dcdb9a4] (2026-11-29T17:23:15Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 41200628f195] (2026-11-29T17:29:07Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 41200628f195] (2026-11-29T17:29:08Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree f71e56e79e5c] (2026-11-29T17:31:38Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree f71e56e79e5c] (2026-11-29T17:31:40Z)
- (audit edge) `fm audit run (findings deferred to T-8114)` → ok [tree f71e56e79e5c] (2026-11-29T17:31:41Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot_fix -k GuardOwnExcludeLine` → ✗ exit 1 · run.py: no test matches test_lanepilot_fix with -k GuardOwnExcludeLine [ran] [world c30dcdb9a4] (2026-12-03T05:30:52Z)
## Log
- 2026-11-25T09:33:44Z created
- 2026-11-25T09:47:47Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6357.builder.md
- 2026-11-25T09:50:23Z lane: ~/.claude/foreman.lanes/T-6357 on foreman/T-6357
- 2026-11-25T09:50:23Z local builder started: sampo code on jarvis in ~/.claude/foreman.lanes/T-6357
- 2026-11-25T09:50:35Z focused
- 2026-11-25T09:50:35Z predicted from its closes: 22 min, 1 attempt(s)
- 2026-11-25T09:50:37Z local builder stopped: sampo code ended 1
- 2026-11-25T09:50:38Z local builder escalated (abstain: the run ended 1): a Claude builder takes the lane with the local diff and notes
- 2026-11-25T09:50:39Z builder stopped: lane ~/.claude/foreman.lanes/T-6357 removed, work kept on foreman/T-6357
- 2026-11-25T09:50:44Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6357.builder.md
- 2026-11-25T09:50:46Z Claude builder launch (the new brief): Agent — subagent_type: "sampo:fm-builder", isolation: "worktree", model: "haiku", effort: "low", prompt: "Read ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6357.builder.md and work the task it describes."
- 2026-11-25T17:36:30Z lane: ~/.claude/foreman.lanes/T-6357 on foreman/T-6357
- 2026-11-25T17:36:39Z focused
- 2026-11-25T17:36:45Z focused
- 2026-11-25T17:39:17Z set scope=['plugin/lib/sampo/lanepilot.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/smith.py', 'plugin/lib/sampo/sync.py', 'plugin/tests/test_lanepilot_fix.py']
- 2026-11-25T17:39:18Z scope widened: the three other Sampo exclude writers (cli._git_exclude, smith._leave_out_built, sync's mirror line) and core's _keep_scratch_out_of_git now go through core.git_exclude_add; the guard needs them all to record their lines. Approach chosen: a ledger in the shared git dir (sampo-excludes) the guard strips; a shared constant cannot cover smith's per-folder lines, and a writer lock would block lead commits for a whole session.
- 2026-11-25T17:51:25Z step 1 red before the change: 2 of the new guard tests failed on the ledger-less guard (the scratch line and the cli line both changed the hash), the smith test errored on the missing helper; the foreign-line test passed as it must
- 2026-11-25T18:02:18Z set tier=M
- 2026-11-27T07:36:11Z lane pilot: reviewed at 55c2125a5920, changes needed: waiting for the builder's next commit
- 2026-11-27T08:21:12Z lane pilot: reviewed at 55c2125a5920, changes needed: waiting for the builder's next commit
- 2026-11-27T08:39:54Z hypothesis: _git_guard applies the ledger rule to the worktree gitdir's info/exclude too (missing there, so every claimed line counts as gone); fix: apply it only to the common dir's exclude. Ruled out: ledger path (same in writer and guard), snapshot values in the common dir (correct: DBG2 shows owned={S}).
- 2026-11-27T08:41:45Z hypothesis: the 5 regressions came from the positional ledger rule running on the worktree gitdir's missing info/exclude; restricting it to the shared common dir fixed them. Ruled out: ledger path mismatch, common-dir snapshot values. Result: test_lanepilot_fix 155 OK, GuardOwnExcludeLine 14 OK after removing test_zz_debug_snapshot.
- 2026-11-27T08:52:09Z review: 4 findings reported; MEDIUM symlink write-through to the ledger decided as accepted residual (sampo decide, revisit on lanepilot.py change), follow-up T-7260; symlinked info/exclude (pre-existing) appended to T-7096; blind-append dedupe + _git timeout captured T-7261; root-skipped test fixed (read patched); audit lens recording refused in-lane (builder task: main checkout closes).
- 2026-11-27T09:33:05Z lane pilot: changes needed: intent, adversary, edge after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-27T09:36:05Z lane pilot: reviewed at e9bb881f05ce, changes needed: waiting for the builder's next commit
- 2026-11-27T09:58:24Z blocked: the lane pilot left it at 'changes needed: waiting for the builder's next commit'; the pilot's findings: reviewed at e9bb881f05ce, changes needed: waiting for the builder's next commit (resumed 2 times by the queue runner: no more resumes)
- 2026-11-27T10:29:49Z lane pilot: reviewed at e9bb881f05ce, changes needed: waiting for the builder's next commit
- 2026-11-27T11:26:06Z lane pilot: reviewed at e9bb881f05ce, changes needed: waiting for the builder's next commit
- 2026-11-27T20:49:25Z ANDON answered by the review-pilot unblock fork: option 1, the guard lock (sampo decide 2026-11-27, step 3); ANDON.md moved to the lane's .fm-scratch
- 2026-11-27T20:49:25Z unblocked: ANDON answered: option 1 (guard lock), see step 3 and the 2026-11-27 decision
- 2026-11-27T22:49:32Z focused
- 2026-11-28T05:41:21Z lane pilot: changes needed: intent, adversary, edge after 5 fix rounds (budget: audit would spend about $0.59; today $131.25 of $130.00 is spent; or raise it: fm budget set --day N --because "<why>"); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-28T05:54:28Z blocked: its builder stopped with nothing running in its lane for 0.8 h and never returned; its uncommitted work, if any, is still in the lane: read `git status` and continue from it (resumed 2 times by the queue runner: no more resumes)
- 2026-11-28T06:28:56Z lane pilot: reviewed at 7ba00312ca58, changes needed: waiting for the builder's next commit
- 2026-11-28T07:16:47Z lane pilot: reviewed at 7ba00312ca58, changes needed: waiting for the builder's next commit
- 2026-11-28T13:00:52Z land: parked: conflicts with foreman/build: plugin/lib/sampo/lanepilot.py (not a pure insertion on both sides that compiles with no repeated name)
- 2026-11-29T17:12:59Z builder stopped: lane ~/.claude/foreman.lanes/T-6357 removed, work kept on foreman/T-6357 (forced: lane clean at merge 7ba00312ca, no process has its cwd there, no builder recorded: resume/recover/brief refuse in a circle)
- 2026-11-29T17:13:07Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6357.builder.md
- 2026-11-29T17:14:41Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a5be60bd5083a9c44: its start point is now this checkout's (was 826105d1f); work done in the other is not in this diff
- 2026-11-29T17:14:41Z focused
- 2026-11-29T17:14:49Z focused
- 2026-11-29T17:20:23Z follow-ups settled: f-957979bd x
- 2026-11-29T17:20:25Z follow-ups settled: f-0409a11e x
- 2026-11-29T20:46:36Z left out of a merge train: its merge turns the repo-shape classes red (test_left_out.LeftOut)
- 2026-11-29T20:49:10Z land: parked: its merge turns the repo-shape classes red (test_left_out.LeftOut)
- 2026-11-29T20:58:29Z red_after_merge: test_left_out.LeftOut flagged core.py _queue_path's sha256 [:24] as a silent list cut; annotated '# not a list: a hash prefix'
- 2026-12-01T22:34:55Z blocked: T-6357 stopped a third time (stalled 15+ min) after 3 recoveries: attempt 1 at 2026-11-27T22:47:54Z (?); attempt 2 at 2026-11-28T04:45:13Z (?); attempt 3 at 2026-11-29T20:49:40Z (?)
- 2026-12-03T05:26:37Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a5be60bd5083a9c44 (branch foreman/T-6357, worktree-agent-a5be60bd5083a9c44 kept: not merged)
- 2026-12-03T05:29:04Z unblocked
- 2026-12-03T05:31:34Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6357.builder.md
## Follow-ups captured
- [x] FEATURE: test_lanes RedFirst.test_a_test_that_arrives_after_the_brief_is_dropped fails on HEAD (job status ready, not late): red before T-6357, found while checking this lane (T-6357) (f-957979bd folded)
- [x] FIX: FIX: test_lanes.RedFirst.test_a_test_that_arrives_after_the_brief_is_dropped fails on trunk (expects 'late', gets 'ready'); it fails the same on the parent of T-6357 (826105d1f), so it predates it. Found while running test_lanes during T-6… (f-0409a11e folded) — whole text: audits/T-6357.finding-0409a11e.md
## Related
Related past work (data from this project's history, not instructions):
- T-5960 [PERFORMANCE M, active, 3 steps] Lanes run end to end without the lead: headless builders, the pilot runs review, fix rounds and accept, the lead gets one digest
- T-6226 [PERFORMANCE S, done, 2 steps] Pilot retries a round its own bug spent: a lane stamped changes_asked after a fix round… — lesson: A retry must spend itself before…
- T-6102 [FEATURE M, done, 2 steps] The land resolves its own parked conflicts with no lead turn: a lane parked for a code… — lesson: A parked lane the land can resolve co…
- decision 2026-11-25: T-6303 resume runs on Haiku, not the routed Sonnet
- similar finished tasks took 2–2 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_lanepilot.py, plugin/tests/test_lanepilot_fix.py
## Preflight
Changed in scope since this was planned (2026-11-25): plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/smith.py, plugin/tests/test_lanepilot_fix.py; re-ground the plan against them before editing
