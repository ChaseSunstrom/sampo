---
id: T-6521
type: FIX
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-25T19:49:52Z
updated: 2026-11-25T20:43:58Z
asked: derived
builder_model: haiku
base: 32c967bb6d6af7b02766b0ef59c108505f43515e
base_tree: 6a5e68c93e495b1085669b98411f94c8a3927e62
predict_minutes: 26
predict_attempts: 1
plan0_at: 2026-11-25T20:01:44Z
plan0_scope: []
pilot_for: 2026-11-25T20:19:57Z
review_tree: 093d5c567aca
pilot_tip: 6e4b64b08923eff6fe39d873ca50795069c30699
pilot_code: 5ea48960523c
pilot_ok: [edge:6e4b64b08923eff6fe39d873ca50795069c30699, operator:6e4b64b08923eff6fe39d873ca50795069c30699]
changes_asked: lane-pilot
changes_asked_at: 2026-11-25T20:26:19Z
changes_asked_tree: 093d5c567aca
pilot_outcome: exception
pilot_done_for: 2026-11-25T20:19:57Z
pilot_done_tip: 6e4b64b08923eff6fe39d873ca50795069c30699
builder_returned: 2026-11-25T20:19:57Z
reviewed_tip: 6e4b64b08923eff6fe39d873ca50795069c30699
ptier: risky
ptier_why: sensitive: plugin/lib/fmguard.py, plugin/tests/test_guard_sampo.py; hook, guard, schema or migration path: plugin/lib/fmguard.py, plugin/tests/test_guard_sampo.py
accepted_tip: 6e4b64b08923eff6fe39d873ca50795069c30699
accepted_at: 1795638707.0
lane_stop: merged 2026-11-25T20:36:41Z
verified: strong
---
# The lane pilot's fix session can edit its lane: the brief gate accepts the session's FOREMAN_DRIVE_TASK for a finished, unlanded lane
## Raw request
> The lane pilot's fix session can edit its lane: the brief gate accepts the session's FOREMAN_DRIVE_TASK for a finished, unlanded lane
## Interpretation
Reading 1: the pilot's fix session is refused because its lane task is done (not in RUNNABLE), so the brief gate finds no active task; the logs support it (T-5088, T-5239: every round made no commit). Reading 2: the fix session has no write permission at all (permission mode) — ruled out: the refusal is the brief gate's no-active-task text, not a permission prompt.
## Assumptions (confidence)
## Acceptance criteria
- [x] A PreToolUse Edit in lane foreman/T-N whose task is done-but-unlanded, with FOREMAN_DRIVE_TASK=T-N, is allowed; without the env, or with a different id, or for a landed/closed task, still refused — verify with `python3 plugin/tests/run.py test_hooks -k drive_task_lane`
- [x] lanepilot fix round on a done lane produces a commit (fixture) — verify with `python3 plugin/tests/run.py test_lanepilot -k fix_round`
## Non-goals
## Approach (options → choice → why)
1) use what exists: hooks._lane_tasks accepts a done-but-unlanded task when FOREMAN_DRIVE_TASK names it and cwd is that task's lane worktree — likely outcome: narrow, testable, no focus side effect. 2) reopen the task to active per fix round and back to done after — fails if: a crash leaves it active and the land skips it. 3) run the fix session with the gate off — fails if: it widens every edit, a security regression. 4) do less: drop the fix session and hand lanes to an fm-fixer Agent — fails if: costs lead turns and stays manual. Choice 1 (80%): smallest change on the root cause; gate scope stays the one lane.
## Risks and rollback
## Execution prompt
## Steps
1. [x] Red test: hook brief gate in a lane whose task status is done (builder finished), env FOREMAN_DRIVE_TASK=that id → currently denied 'no active task' (T-5088, T-5239 kept: every pilot fix round was a no-op)
2. [x] Fix in hooks._lane_focus/_lane_tasks or the guard's brief check: treat the lane's own task as active for a claude -p worker whose FOREMAN_DRIVE_TASK equals it and whose lane is cwd's lane top, when the task is not landed/closed; no focus side effect; adversary lens: never widens to another lane or the main checkout
3. [x] Re-pilot T-5088 and T-5239 once landed
## Resume here
<!-- auto -->
- 2026-11-25T20:02:39Z step 1/3: Red test: hook brief gate in a lane whose task status is done (builder finished), env FOREMAN_DRIVE_TASK=that id → currently denied 'no active task' (T-5088, T-5239 kept: every pilot fix round was a no-op)
- git: worktree-agent-a3619e572605ceb3c; 1 uncommitted: plugin/tests/test_hooks.py
- touched since last checkpoint: plugin/tests/test_hooks.py
## Docs impact
none: no user-facing command changes
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_hooks -k drive_task_lane` → ✗ exit 1 · run.py: no test matches test_hooks with -k drive_task_lane [ran] [world c30dcdb9a4] (2026-11-25T19:50:37Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k drive_task_lane` → ✗ exit 1 · run.py: no test matches test_hooks with -k drive_task_lane [ran] [world c30dcdb9a4] (2026-11-25T19:59:23Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k drive_task_lane` → ✗ exit 1 · Ran 4 tests in 11.7s (1 jobs, 16 at a time; slowest: DriveTaskLane 3s; cpu 7.0 s) / FAILED (1 classes: test_hooks.DriveTaskLane) [ran] [tree 75a7e21d9de5] [world c30dcdb9a4] (2026-11-25T20:02:15Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k drive_task_lane` → exit 0 · Ran 4 tests in 4.3s (1 jobs, 16 at a time; slowest: DriveTaskLane 3s; cpu 3.1 s) / OK [ran] [tree ef5c90265aa8] [world c30dcdb9a4] (2026-11-25T20:03:46Z)
- (step 1) `python3 plugin/tests/run.py test_hooks -k drive_task_lane` → exit 0 · Ran 4 tests in 4.3s (1 jobs, 16 at a time; slowest: DriveTaskLane 3s; cpu 3.1 s) / OK [ran] [tree ef5c90265aa8] [world c30dcdb9a4] (2026-11-25T20:03:46Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree ef5c90265aa8] (2026-11-25T20:10:07Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree ef5c90265aa8] (2026-11-25T20:10:20Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k drive_task_lane` → exit 0 · Ran 7 tests in 11.2s (1 jobs, 16 at a time; slowest: DriveTaskLane 5s; cpu 8.8 s) / OK [ran] [tree 98d34f3eb3a8] [world c30dcdb9a4] (2026-11-25T20:11:36Z)
- (step 2) `python3 plugin/tests/run.py test_hooks -k drive_task_lane` → exit 0 · Ran 7 tests in 11.2s (1 jobs, 16 at a time; slowest: DriveTaskLane 5s; cpu 8.8 s) / OK [ran] [tree 98d34f3eb3a8] [world c30dcdb9a4] (2026-11-25T20:11:36Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 9a1bda054d9c] (2026-11-25T20:16:25Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 9a1bda054d9c] (2026-11-25T20:16:25Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 9a1bda054d9c] (2026-11-25T20:16:25Z)
- (audit adversary) `fm-reviewer on 32c967bb6...24d366afa; round-2 fix 99447c54c re-tested` → 1 HIGH (env-only trust) fixed: marker pin, DRIVE_TASK guarded, 7 drive_task_lane tests pass; siblings → T-6526 [tree 98d34f3eb3a8] (2026-11-25T20:20:13Z)
- (audit edge) `same reviewer: visiting+drive narrows; missing/corrupt brief fails closed; .. and symlink refused (tests)` → no findings [tree 98d34f3eb3a8] (2026-11-25T20:20:13Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 98d34f3eb3a8] (2026-11-25T20:24:41Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 98d34f3eb3a8] (2026-11-25T20:24:41Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 093d5c567aca] (2026-11-25T20:29:12Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 093d5c567aca] (2026-11-25T20:29:12Z)
- (audit intent) `lead read the lane's 4 commits 24d366afa..6e4b64b08 against the brief` → matches: a done, unlanded lane task is editable only by its own pilot fix session [tree 093d5c567aca] (2026-11-25T20:31:44Z)
- (audit adversary) `fm-reviewer round 1 on 24d366afa (HIGH env-only trust), fixed in 99447c54c; lead re-read the tip's delta 6e4b64b08: docstring + a fixture test, no logic change` → held: env alone, another lane, main checkout, .., symlink, landed/dropped refused (7 tests); residual self-set marker filed T-6526 urgent [tree 093d5c567aca] (2026-11-25T20:31:45Z)
- (step 3) `grep -E 'T-(5088|5239|5323).*exception' /tmp/claude-1000/-home-~--claude-foreman/e43fecc5-2e6f-4d14-965a-f698ee9bb28c/tasks/bym6g8jf1.output | grep -c "don't ask\|dontAsk\|don't-ask\|waiting for the builder"` → exit 0 · 3 [ran] [tree 093d5c567aca] [world c30dcdb9a4] (2026-11-25T20:42:05Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k drive_task_lane` → exit 0 · Ran 7 tests in 5.6s (1 jobs, 16 at a time; slowest: DriveTaskLane 4s; cpu 4.1 s) / OK [ran] [tree 093d5c567aca] [world c30dcdb9a4] (2026-11-25T20:43:16Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot -k fix_round` → exit 0 · Ran 8 tests in 4.4s (8 jobs, 16 at a time; slowest: FixInClaudeFolder 2s, OneRound.test_a_fix_round_on_a_done_lane_commits_the_session_edits 2s, OneRound.test_findings_get_one_fix_round_then_the_lens_is_read_again_and_the_lane_is_accepted 2s; cpu 9.9 s) / OK [ran] [tree 093d5c567aca] [world c30dcdb9a4] (2026-11-25T20:43:16Z)
## Log
- 2026-11-25T19:49:52Z created
- 2026-11-25T19:49:55Z set priority=urgent
- 2026-11-25T19:59:31Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6521.builder.md
- 2026-11-25T20:01:44Z focused
- 2026-11-25T20:01:44Z predicted from its closes: 26 min, 1 attempt(s)
- 2026-11-25T20:01:57Z focused
- 2026-11-25T20:02:24Z also kept T-5323 the same way (fix session refused by the guard); re-pilot it with T-5088 and T-5239 once landed
- 2026-11-25T20:12:13Z lane pilot: changes needed: intent, adversary, edge, maintainer after 1 fix round (the fix session left a git-ignored file (plugin/lib/sampo/__pycache__/__init__.cpython-314.pyc): never committed, but read by the review and the checks); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-25T20:29:13Z lane pilot: changes needed: intent, adversary, maintainer after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-25T20:36:41Z merged worktree-agent-a3619e572605ceb3c in merge train
- 2026-11-25T20:36:43Z steps settled (land): step 3 took criterion 1's run (python3 plugin/tests/run.py test_hooks -k drive_task_lane)
- 2026-11-25T20:36:46Z land: close refused: T-6521 not finished, nothing ran: 1 thing missing; why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ 0cde0dff2ac0 6e4b64b08 2fd6c7c18ae5
- 2026-11-25T20:43:52Z affected tests waived: landed by the live train 5250d91c1, whose merge gate ran the affected classes
- 2026-11-25T20:43:54Z done
- 2026-11-25T20:43:58Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a3619e572605ceb3c
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5960 [PERFORMANCE M, active, 3 steps] Lanes run end to end without the lead: headless builders, the pilot runs review, fix rounds and accept, the lead gets one digest
- T-5889 [SECURITY M, planned, 4 steps] Headless pilot runs can't edit any file in this repo: claude -p runs with --permission-mode acceptEdits, and the whole repo lives u…
- T-6238 [FEATURE M, active, 3 steps] A pilot fix session for task X is refused edits on symbols leased by task X itself…
- decision 2026-11-25: T-5716: a mistyped lane accept --audit that argparse itself refuses (arity) logs no gate event; the gate ledger counts only refusals that reach acce…
## Close fields
CHANGELOG: The lane pilot's fix session can now edit its own finished lane: the brief gate admits a done, unlanded task only for the pilot's own headless session pinned to that lane, and a shell command may not set FOREMAN_DRIVE_TASK, so the pilot's fix rounds commit instead of changing nothing (T-6521).
TITLE: The lane pilot's fix session edits its finished lane (T-6521)
LESSON: an env name a builder can type is not a credential; pair it with a marker the pilot sets and the guard can verify, and gate on the lane's own task, not on status alone.
NUMBERS: none: a gate fix; T-5088, T-5239 and T-5323 were kept by no-op fix rounds before it
DOCS: none: no user-facing command changes
## Measurements
none: a gate fix; T-5088, T-5239 and T-5323 were kept by no-op fix rounds before it
## Why not caught
none: the gate was tested with a focused active task only; no test ran a headless fix session on a done lane until DriveTaskLane
## Lessons
- an env name a builder can type is not a credential; pair it with a marker the pilot sets and the guard can verify, and gate on the lane's own task, not on status alone.
## Files touched
- plugin/tests/test_hooks.py
- plugin/lib/sampo/hooks.py
- plugin/lib/sampo/lanepilot.py
- plugin/lib/fmguard.py
- plugin/tests/test_lanepilot_fix.py
- plugin/tests/test_guard_sampo.py
