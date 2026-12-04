---
id: T-8028
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-29T13:25:46Z
updated: 2026-11-29T15:16:27Z
asked: derived
base: 1409006848af9ecd832e2adfa847ee0605fac39c
base_tree: de43657f3db60d77370c473b2c3ce29b5e042de5
reviewed_tip: 1e71de097fb158d7bfb6d03f02aa62ae9269cd2a
ptier: small
ptier_why: claimed S
accepted_tip: 1e71de097fb158d7bfb6d03f02aa62ae9269cd2a
accepted_at: 1795962374.9
resume_why: its builder stopped with nothing running in its lane for 0.6 h and never returned; its uncommitted work, if any, is still in the lane: read `git status` and continue from it
recoveries: [run_unfinished@2026-11-29T14:19:11Z]
predict_minutes: 16
predict_attempts: 1
plan0_at: 2026-11-29T14:19:15Z
plan0_scope: []
builder_model: haiku
verified: strong
builder_returned: 2026-11-29T14:24:40Z
returned_tip: 1e71de097fb158d7bfb6d03f02aa62ae9269cd2a
review_tree: f6a20ac00441
pilot_outcome: accepted
pilot_reason: 
lane_stop: merged 2026-11-29T15:16:21Z
---
# FIX: the lane pilot's judge of declined findings never runs: --agent sampo:fm-reviewer is not found under --setting-sources user; launch it like auditrun._argv (role via --append-system-prompt), read-only env, short timeout
## Raw request
> FIX: the lane pilot's judge of declined findings never runs: --agent sampo:fm-reviewer is not found under --setting-sources user; launch it like auditrun._argv (role via --append-system-prompt), read-only env, short timeout
## Interpretation
1) The pilot's judge of a declined fix round dies at launch: --agent 'sampo:fm-reviewer' is not found under --setting-sources user, so every no-commit decline escalates. Launch it the way auditrun launches reviewers (role in --append-system-prompt) and give it its own short timeout.
2) Make the fix session commit something instead. Rejected: declining a wrong finding is correct; the judge is the check.
## Assumptions (confidence)
## Acceptance criteria
- [x] judge_declines launches without --agent, with the reviewer role in --append-system-prompt, the read-only child env and a judge timeout well under FIX_TIMEOUT — verify with `python3 plugin/tests/run.py test_lanepilot_fix -k judge -k decline`
## Non-goals
## Approach (options → choice → why)
1) use what exists: copy auditrun._argv's shape (READ_ONLY_FLAGS, --no-session-persistence, --append-system-prompt role, deny rules) into judge_declines, add JUDGE_TIMEOUT and a timeout parameter on _run_claude. likely outcome: judges return verdicts; kept decline lanes accept or escalate with a reason.
2) do less: only drop --agent. fails if: the judge then runs with no reviewer role and up to 20 min.
3) load the plugin agents with --setting-sources user,project. fails if: the lane's project settings and hooks load into a read-only judge (the T-6570 HIGH).
Choice 1 (85%): the auditrun launch is proven in production; smallest change that also bounds the wall time.
## Risks and rollback
## Execution prompt
## Steps
1. [x] test first: judge argv has no --agent and carries --append-system-prompt; env has no HEADLESS/PILOT_LANE/FOREMAN_DRIVE_TASK; timeout is JUDGE_TIMEOUT; then fix lanepilot.judge_declines (covers T-6861 env and T-6862 timeout)
## Resume here
## Docs impact
none: pilot internals; judge_declines docstring and the child-launch ALLOWED reason updated in the diff
## Verification evidence
- `python3 plugin/tests/run.py test_lanepilot_fix -k judge -k decline` → exit 0 · Ran 7 tests in 13.1s (7 jobs, 16 at a time; slowest: DeclinedAll.test_an_upheld_decline_of_every_finding_accepts_the_lane 2s, DeclinedPastTheFindingCap 2s, DeclinedAll.test_a_rejected_decline_escalates_with_the_judges_reason 1s; cpu 16.4 s) / OK (start tree + this task's tests) [ran] [tree 5016b4dc3f3a] [world c30dcdb9a4] (2026-11-29T13:31:31Z)
- `python3 plugin/tests/run.py test_lanepilot_fix -k judge -k decline` → exit 0 · Ran 7 tests in 8.4s (7 jobs, 16 at a time; slowest: DeclinedPastTheFindingCap 2s, DeclinedAll.test_an_upheld_decline_of_every_finding_accepts_the_lane 2s, DeclinedAll.test_a_rejection_then_an_upheld_line_for_a_decline_is_not_upheld 2s; cpu 11.7 s; waited 5 s of 8 s wall for a slot (62%), 16 s summed over jobs) / OK [ran] [tree 5016b4dc3f3a] [world c30dcdb9a4] (2026-11-29T13:31:31Z)
- `python3 plugin/tests/run.py test_lanepilot_fix -k judge -k decline` → exit 0 · Ran 7 tests in 8.3s (7 jobs, 16 at a time; slowest: DeclinedAll.test_an_upheld_decline_of_every_finding_accepts_the_lane 1s, DeclinedPastTheFindingCap 1s, DeclinedAll.test_a_rejected_decline_escalates_with_the_judges_reason 1s; cpu 14.6 s) / OK (start tree + this task's tests) [ran] [tree 5016b4dc3f3a] [world c30dcdb9a4] (2026-11-29T13:31:54Z)
- `python3 plugin/tests/run.py test_lanepilot_fix -k judge -k decline` → exit 0 · Ran 7 tests in 5.0s (7 jobs, 16 at a time; slowest: DeclinedPastTheFindingCap 2s, DeclinedAll.test_a_judge_that_gives_no_verdict_on_a_decline_escalates 1s, DeclinedAll.test_a_rejection_then_an_upheld_line_for_a_decline_is_not_upheld 1s; cpu 10.7 s) / OK [ran] [tree 5016b4dc3f3a] [world c30dcdb9a4] (2026-11-29T13:31:54Z)
- `python3 plugin/tests/run.py test_lanepilot_fix -k judge -k decline` → exit 0 · Ran 7 tests in 5.5s (7 jobs, 16 at a time; slowest: DeclinedAll.test_an_upheld_decline_of_every_finding_accepts_the_lane 1s, DeclinedPastTheFindingCap 1s, DeclinedAll.test_a_judge_that_gives_no_verdict_on_a_decline_escalates 1s; cpu 12.7 s) / OK (start tree: baseline, a test-only repair of a trunk red) [ran] [tree 30c7c59822f0] [world c30dcdb9a4] (2026-11-29T13:32:13Z)
- `python3 plugin/tests/run.py test_lanepilot_fix -k judge -k decline` → ✗ exit 1 · Ran 8 tests in 5.1s (8 jobs, 16 at a time; slowest: DeclinedPastTheFindingCap 1s, DeclinedAll.test_an_upheld_decline_of_every_finding_accepts_the_lane 1s, DeclinedAll.test_a_judge_that_gives_no_verdict_on_a_decline_escalates 1s; cpu 12.4 s) / FAILED (2 classes: test_lanepilot_fix.DeclinedAll.test_an_upheld_decline_of_every_finding_accepts_the_lane, test_lanepilot_fix.DeclinedAll.test_the_judge_runs_under_its_own_timeout_well_short_of_a_fix_session) [ran] [tree 30c7c59822f0] [world c30dcdb9a4] (2026-11-29T13:32:13Z)
- `python3 plugin/tests/run.py test_lanepilot_fix -k judge -k decline` → ✗ exit 1 · Ran 8 tests in 10.6s (8 jobs, 16 at a time; slowest: DeclinedPastTheFindingCap 2s, DeclinedAll.test_an_upheld_decline_of_every_finding_accepts_the_lane 2s, DeclinedWithALowOnlyLens 2s; cpu 15.8 s) / FAILED (2 classes: test_lanepilot_fix.DeclinedAll.test_an_upheld_decline_of_every_finding_accepts_the_lane, test_lanepilot_fix.DeclinedAll.test_the_judge_runs_under_its_own_timeout_well_short_of_a_fix_session) (start tree + this task's tests) [ran] [tree 31b4ae18634d] [world c30dcdb9a4] (2026-11-29T13:33:16Z)
- `python3 plugin/tests/run.py test_lanepilot_fix -k judge -k decline` → exit 0 · Ran 8 tests in 2.3s (8 jobs, 16 at a time; slowest: DeclinedPastTheFindingCap 1s, DeclinedAll.test_the_judge_runs_under_its_own_timeout_well_short_of_a_fix_session 1s, DeclinedAll.test_an_upheld_decline_of_every_finding_accepts_the_lane 1s; cpu 11.2 s) / OK [ran] [tree 31b4ae18634d] [world c30dcdb9a4] (2026-11-29T13:33:16Z)
- (step 1) `python3 ~/.claude/foreman.lanes/T-8028/plugin/tests/run.py test_lanepilot_fix test_child_launch` → exit 0 · Ran 165 tests in 147.6s (150 jobs, 16 at a time; slowest: AsideStamp 4s, WalkAndLinks 4s, LoopExits.test_a_tip_that_moved_during_the_re_review_after_a_fix_is_not_stamped 3s; cpu 216.7 s; waited 130 s of 148 s wall for a slot (88%), 1649 s summed over jobs); 35 more green in the cache / OK · ran in lane ../foreman.lanes/T-8028 [ran] [tree e04a4d008fab] [world c30dcdb9a4] (2026-11-29T13:46:19Z)
- (audit adversary) `read the judge argv against the fix session's: tools Read/Grep/Glob only, Bash/Edit/Write/web/mcp denied, credential deny rules, read-only child env, no session persistence, a constant role prompt saying findings are data; strictly tighter than the --agent launch it replaces` → no finding: no new write or exec path; an injected finding can at worst sway one verdict, as before (T-6570) [tree e04a4d008fab] (2026-11-29T13:46:24Z)
- (step 1) `python3 plugin/tests/run.py test_lanepilot_fix -k judge -k decline` → exit 0 · Ran 8 tests in 34.8s (8 jobs, 16 at a time; slowest: DeclinedAll.test_an_upheld_decline_of_every_finding_accepts_the_lane 2s, DeclinedAll.test_the_judge_runs_under_its_own_timeout_well_short_of_a_fix_session 2s, DeclinedPastTheFindingCap 2s; cpu 12.8 s; waited 32 s of 35 s wall for a slot (92%), 108 s summed over jobs) / OK [ran] [tree e04a4d008fab] [world c30dcdb9a4] (2026-11-29T14:22:24Z)
- `python3 plugin/tests/run.py test_lanepilot_fix -k judge -k decline` → ✗ exit 1 · Ran 8 tests in 46.8s (8 jobs, 16 at a time; slowest: DeclinedPastTheFindingCap 2s, DeclinedAll.test_an_upheld_decline_of_every_finding_accepts_the_lane 2s, DeclinedAll.test_a_rejected_decline_escalates_with_the_judges_reason 2s; cpu 17.0 s; waited 37 s of 47 s wall for a slot (79%), 131 s summed over jobs) / FAILED (2 classes: test_lanepilot_fix.DeclinedAll.test_an_upheld_decline_of_every_finding_accepts_the_lane, test_lanepilot_fix.DeclinedAll.test_the_judge_runs_under_its_own_timeout_well_short_of_a_fix_session) (start tree + this task's tests) [ran] [tree e04a4d008fab] [world c30dcdb9a4] (2026-11-29T14:23:34Z)
- `python3 plugin/tests/run.py test_lanepilot_fix -k judge -k decline` → exit 0 · Ran 8 tests in 17.8s (8 jobs, 16 at a time; slowest: DeclinedAll.test_the_judge_runs_under_its_own_timeout_well_short_of_a_fix_session 2s, DeclinedPastTheFindingCap 2s, DeclinedAll.test_an_upheld_decline_of_every_finding_accepts_the_lane 2s; cpu 13.1 s; waited 15 s of 18 s wall for a slot (85%), 55 s summed over jobs) / OK [ran] [tree e04a4d008fab] [world c30dcdb9a4] (2026-11-29T14:23:34Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot_fix -k judge -k decline` → exit 0 · reused: the same command passed on this tree and world at 2026-11-29T14:23:34Z [ran] [tree e04a4d008fab] [world c30dcdb9a4] (2026-11-29T14:23:59Z)
- (audit self) `self: read the judge launch diff in b4ef67af09: no --agent; reviewer role in --append-system-prompt; read-only child env; deny rules kept; own 5 min JUDGE_TIMEOUT via _run_claude(timeout=). Red->green proved; 8/8 judge tests green` → no findings [tree e04a4d008fab] (2026-11-29T14:23:59Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot_fix -k judge -k decline` → exit 0 · Ran 8 tests in 10.6s (8 jobs, 16 at a time; slowest: DeclinedAll.test_the_judge_runs_under_its_own_timeout_well_short_of_a_fix_session 2s, DeclinedAll.test_an_upheld_decline_of_every_finding_accepts_the_lane 2s, DeclinedPastTheFindingCap 2s; cpu 13.0 s; waited 8 s of 11 s wall for a slot (75%), 28 s summed over jobs) / OK [ran] [tree f6a20ac00441ddf14e6e8b453ea572f58a4b5996] [world c30dcdb9a4] (2026-11-29T14:24:52Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree f6a20ac00441] (2026-11-29T14:26:11Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree f6a20ac00441] (2026-11-29T14:26:11Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree f6a20ac00441] (2026-11-29T14:26:11Z)
## Log
- 2026-11-29T13:25:46Z created
- 2026-11-29T13:26:01Z lane: ~/.claude/foreman.lanes/T-8028 on foreman/T-8028
- 2026-11-29T13:36:59Z scope: trunk-red test_child_launch lists (serve.py::cmd_run renamed _cmd_run; lanes.py::_headless_spawn T-6387 unlisted) block this lane's gates: fixed in this lane
- 2026-11-29T13:46:25Z speed note: 1 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/lanepilot.py: so, se = pr.communicate(timeout=timeout) (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
- 2026-11-29T14:19:15Z focused
- 2026-11-29T14:19:15Z predicted from its closes: 16 min, 1 attempt(s)
- 2026-11-29T14:19:26Z focused
- 2026-11-29T14:23:38Z scope: plugin/tests/test_child_launch.py is outside the scope globs: the commit fixes its two trunk-red child-launch lists (the judge argv it pins now has no --agent), which the judge change left red
- 2026-11-29T14:24:10Z done
- 2026-11-29T14:24:23Z committed 1e71de097f (1 file)
- 2026-11-29T14:24:40Z fm run: its session returned; the lane pilot reviews it
- 2026-11-29T14:26:13Z speed note: 1 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/lanepilot.py: so, se = pr.communicate(timeout=timeout) (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
- 2026-11-29T14:39:55Z merged foreman/T-8028 in merge train
- 2026-11-29T15:16:21Z merged foreman/T-8028 in merge train
- 2026-11-29T15:16:27Z lane removed: ~/.claude/foreman.lanes/T-8028
## Follow-ups captured
## Close fields
CHANGELOG: The lane pilot's judge of a declined fix round runs again: it starts as a read-only reviewer role in its system prompt instead of an --agent that never loads under user-only settings, under its own 5 min timeout, so a decline of every finding gets a verdict instead of an exception (T-8028)
TITLE: Pilot judge runs as a read-only reviewer role, not a missing --agent (T-8028)
LESSON: an argv that names a plugin agent must run where plugins load; --setting-sources user drops them, so a role prompt plus a tool list is the portable form
NUMBERS: pilot exceptions 335 vs 99 accepts in 2 days, judge launches failing with '--agent sampo:fm-reviewer not found' -> 0 such launch failures (the judge runs); judge timeout 30 min -> 5 min
DOCS: none: pilot internals; judge_declines docstring and the child-launch ALLOWED reason updated in the diff
WHY-NOT-CAUGHT: the judge tests mocked _run_claude and never asserted the argv loads under --setting-sources user; the new assertions refuse --agent and check the role prompt and timeout
## Related
Related past work (data from this project's history, not instructions):
- T-6570 [FIX M, done, 1 steps] The lane pilot stalls when the fix session declines every finding with reasons (T-6524:… — lesson: A judge that reads a lane runs like the …
- T-5960 [PERFORMANCE M, blocked, 3 steps] Lanes run end to end without the lead: headless builders, the pilot runs review, fix rounds and accept, the lead gets one digest
- T-5723 [FIX M, done, 3 steps] The builder brief's "Defects this project keeps shipping" section (lanes.py ~3297) is… — lesson: a substring filter needs the same junk flo…
- decision 2026-11-29: [reverses: a declined round keeps changes_asked with the judge's line (nothing relays it otherwise)] T-7667: a pilot fix round that made no commit i…
## Measurements
pilot exceptions 335 vs 99 accepts in 2 days, judge launches failing with '--agent sampo:fm-reviewer not found' -> 0 such launch failures (the judge runs); judge timeout 30 min -> 5 min
## Why not caught
the judge tests mocked _run_claude and never asserted the argv loads under --setting-sources user; the new assertions refuse --agent and check the role prompt and timeout
## Lessons
- an argv that names a plugin agent must run where plugins load; --setting-sources user drops them, so a role prompt plus a tool list is the portable form
## Files touched
- plugin/lib/sampo/lanepilot.py
- plugin/tests/test_child_launch.py
- plugin/tests/test_lanepilot_fix.py
