---
id: T-9121
type: FIX
tier: M
status: active
priority: normal
scope: [plugin/lib/sampo/claude.py, plugin/lib/sampo/toolproof.py, plugin/tests/test_claude.py, plugin/lib/sampo/killsafe.py, plugin/lib/sampo/keeper.py, plugin/lib/sampo/session.py, plugin/lib/sampo/lanepilot.py, plugin/tests/test_orphan_tools.py, plugin/tests/test_lanepilot_fix.py, plugin/lib/sampo/bench.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/draft.py, plugin/lib/sampo/ideas.py, plugin/lib/sampo/kalevala.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/pilotsig.py, plugin/lib/sampo/serve.py, plugin/lib/sampo/train.py, plugin/tests/test_keeper.py, plugin/tests/test_run.py, plugin/tests/test_draft.py, docs/map/files-lib-8.md, CHANGELOG.md]
depends_on: []
source: discovered
created: 2026-11-30T22:35:13Z
updated: 2026-12-03T15:17:49Z
asked: derived
planned_by: run-plan
plan_verify: [python3 -m unittest plugin.tests.test_claude, python3 -m unittest plugin.tests.test_tool_proof]
builder_model: haiku
base: 2b73589b7ccded85c4ea91da2528b7c7fd872afa
base_tree: 07c8d01cc3c5d2ca76849f8987e1eecd9c4ed7c3
predict_minutes: 38
predict_attempts: 1
plan0_at: 2026-11-30T22:46:24Z
plan0_scope: [plugin/lib/sampo/claude.py, plugin/lib/sampo/toolproof.py, plugin/tests/test_claude.py]
pilot_for: 2026-12-01T11:51:13Z
review_tree: aaec96a8adc8
pilot_tip: e98c197d45937a4a83cb95f5ff6330c275d098d0
pilot_inputs: 5cabb3d471f314f3cb6841f9869b543cf860aadc78497113454bf80f850c1b18
pilot_code: c6d3dc977504
pilot_ok: [adversary:e98c197d45937a4a83cb95f5ff6330c275d098d0, operator:e98c197d45937a4a83cb95f5ff6330c275d098d0]
pilot_reason: changes needed: intent, adversary, edge, operator, maintainer after 1 fix round (sampo: refused: T-9121 not accepted, nothing recorded: the close would refuse this lane: edited outside scope [plugin/lib/sampo/claude.py, plugin/lib/sampo/toolproof.py, plugin/tests/test_claude.py, plugin/lib/sampo/kil
pilot_done_at: 2026-12-01T20:04:31Z
pilot_exc_tip: e98c197d45937a4a83cb95f5ff6330c275d098d0
pilot_exc_tries: 2
pilot_exc_code: c6d3dc977504
pilot_exc_at: 2026-12-01T20:04:31Z
pilot_started: 1796088574
resolves: [changes_asked@2026-12-01T00:13:46Z, changes_asked@2026-12-01T01:29:35Z]
changes_asked: lane-pilot
changes_asked_tree: aaec96a8adc8
resolve_reported: cap
lane_branch: worktree-wf_c55aabdf-f07-96
changes_asked_at: 2026-12-01T20:57:07Z
pilot_done_for: 2026-12-01T11:51:13Z
pilot_done_tip: e98c197d45937a4a83cb95f5ff6330c275d098d0
pilot_outcome: exception
deferred_to: T-9681
deferred_tree: aaec96a8adc8
pilot_gate_key: e98c197d45937a4a83cb95f5ff6330c275d098d0|5cabb3d471f314f3cb6841f9869b543cf860aadc78497113454bf80f850c1b18
run_kept: ~/.claude/foreman/.claude/worktrees/agent-a7ec5eeaef2d7d1a7
resume_model: sonnet
parked_tip: e98c197d45937a4a83cb95f5ff6330c275d098d0
parked_for: T-10126
builder: 2026-12-03T05:37:41Z
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
lane: ~/.claude/foreman/.claude/worktrees/wf_c55aabdf-f07-96
lane_started: 2026-12-03T06:51:29Z
reviewed_tip: 199663e8e069f9b0b8933ef6a6cdff8b1177f7ad
ptier: risky
ptier_why: sensitive: plugin/lib/sampo/session.py, shell=True
accepted_tip: 199663e8e069f9b0b8933ef6a6cdff8b1177f7ad
accepted_at: 1796311069.7
---
# Headless claude sessions Sampo starts leave their tool shells' runs alive after exit: orphaned test runs held 12.4 GB and froze the desktop (2026-11-30)
## Raw request
> Headless claude sessions Sampo starts leave their tool shells' runs alive after exit: orphaned test runs held 12.4 GB and froze the desktop (2026-11-30)
## Interpretation
Reading 1 (chosen): every headless claude session Sampo starts (runner workers, lane pilots' review/fix/lens runs, lanepilot fixes, ideas/research children) owns everything its tool calls started; when the session ends for any reason those processes end too, and a sweep reaps what a crashed launcher left. Measured 2026-11-30: Claude Code runs each tool shell in its own session (PGID = SID = its pid), so killpg on the claude group never reaches them; at a worker's exit its run_in_background shells and their test runs reparent to the user's systemd and live up to an hour at ~700 MB a tree (17 trees, 12.4 GB, desktop froze; 3 more trees, 1.7 GB, within the hour). Reading 2 (ruled out): only stop orphaned test runs (run.py exits when its shell is orphaned): the class is any tool process in any repo (cargo, npm, pytest), and features must work for every repo and language.
## Assumptions (confidence)
## Acceptance criteria
- [ ] When a headless claude session Sampo launched ends (exit, timeout, stall, pause; runner serve.py both Popen sites, pilotsig._run_headless, lanepilot._run_claude and ideas._popen callers), the processes its tool shells started that are still in those shells' own sessions are killed (TERM, KILL after a grace) before the slot is reused; a process a tool call detached on purpose (its own session, e.g. sampo lane land --bg) is left alone. Fixture: a fake claude that starts a setsid tool shell running a child plus a setsid detached daemon, then exits — verify with `python3 plugin/tests/run.py test_orphan_tools`
- [ ] A sweep on the runner tick (and keeper tick when no runner) reaps orphaned Claude Code tool shells of this project: shell-snapshot command shape, FOREMAN_PROJECT equal to this project, parent not a live claude process (reparented to init or a user subreaper), older than a grace; with their sessions. Shells of a live claude, other projects' shells and non-shell processes are never touched; dry run lists them — verify with `python3 plugin/tests/run.py test_orphan_tools -k sweep`
- [ ] Each reap logs an orphans_reaped event (count, RSS freed); serve.py _stop's comment no longer claims the session's tools go with its group — verify with `python3 plugin/tests/run.py test_orphan_tools -k event`
- [ ] The touched modules stay green — verify with `python3 plugin/tests/run.py test_serve test_pilotsig test_child_launch test_killsafe test_lanepilot`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: a per-session token in the launched claude's env (SAMPO_SESSION_TOKEN, a uuid), inherited by every descendant through setsid and double forks; one helper in sampo.killsafe (reap_token(token, grace)) walks own-uid /proc, matches the token in each environ (presence only, never logged or returned), TERMs each holder's session/group, KILLs after a grace, through killsafe's signal path; each launcher calls it in its end path (normal exit, timeout, stall, pause); the token goes into the T-1044 registry entry (ideas._popen's state/children line) so sweep_orphans and the runner/keeper tick reap a crashed launcher's leftovers; Sampo's own deliberate daemons (train.spawn_land and the shared background-spawn helper(s) that --bg verbs use) strip the token from the child env, so a land/ship/run started from a worker's tool call survives; launch sites enumerated by extending test_child_launch's AST walk (every claude launcher must pass the token and reach a reap), not by hand grep. If a real claude does not pass its env to tool shells, the SessionStart hook writes the token into CLAUDE_ENV_FILE (check with one fixture plus one live worker, presence only). Likely outcome: one killsafe helper, ~6 call sites, one AST rule, one sweep. 2) PR_SET_CHILD_SUBREAPER on runner and pilots, reap untracked children. Fails if: Sampo's own detached land/ship becomes the runner's child and is killed; waitpid on untracked children races subprocess's own waits; launchers that are not subreapers (lanepilot, ideas from hooks) still leak. 3) A systemd-run --user --scope per session, stopped at its end. Fails if: no systemd (macOS, containers, CI), and +100 ms per launch. 4) Do less: run.py exits when its launching shell is orphaned. Fails if: the orphan is not run.py (cargo/npm/pytest in other repos) and the freeze recurs. Choice 1 (80%): general across repos and OSes with /proc (on macOS, a ps-based fallback or a skip is named in the docs), reuses the registry, the AST walk and killsafe; measured before/after: orphan tool shells and their RSS after one runner hour.
## Risks and rollback
Blast radius (sampo graph blast): co-changes CHANGELOG.md.
## Execution prompt
## Steps
1. [x] Red first: test_orphan_tools fixtures (fake claude via a script, setsid shells, a detached daemon, a fake reparented shell); prove red
2. [x] One helper in sampo.killsafe: reap_sessions(pids) and sweep_tool_orphans(project, grace, dry); /proc walk, own uid only, through killsafe's signal path
3. [x] Call it after every launcher's session ends and from the runner and keeper ticks; T-8093 (PDEATHSIG lens tools) is the same class: cover it and close it done-in this task
4. [x] Green: the new tests, then the touched modules; measure: orphan shells and their RSS before and after one runner hour
## Resume here
<!-- auto -->
- 2026-12-03T08:08:52Z steps 4/4 done
- git: worktree-wf_c55aabdf-f07-96; 8 uncommitted: plugin/lib/sampo/auditrun.py, plugin/lib/sampo/bench.py, plugin/lib/sampo/draft.py, plugin/lib/sampo/ideas.py, plugin/lib/sampo/keeper.py, plugin/lib/sampo/killsafe.py, plugin/lib/sampo/lanepilot.py, plugin/tests/test_orphan_tools.py
- touched since last checkpoint: plugin/lib/sampo/bench.py, plugin/tests/test_orphan_tools.py, plugin/lib/sampo/killsafe.py, plugin/lib/sampo/keeper.py
- failures met: == p0
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_orphan_tools` → ✗ exit 1 · run.py: no test matches test_orphan_tools [ran] [world c30dcdb9a4] (2026-11-30T22:44:03Z)
- (ac 2) `python3 plugin/tests/run.py test_orphan_tools -k sweep` → ✗ exit 1 · run.py: no test matches test_orphan_tools with -k sweep [ran] [world c30dcdb9a4] (2026-11-30T22:44:03Z)
- (ac 3) `python3 plugin/tests/run.py test_orphan_tools -k event` → ✗ exit 1 · run.py: no test matches test_orphan_tools with -k event [ran] [world c30dcdb9a4] (2026-11-30T22:44:03Z)
- (ac 4) `python3 plugin/tests/run.py test_serve test_pilotsig test_child_launch test_killsafe test_lanepilot` → ✗ exit 1 · not run class: test_serve.CantFailFirstPlan / not run class: test_serve.ImportGuardWriteMeta [ran] [world c30dcdb9a4] (2026-11-30T22:44:03Z)
- (ac 1) `python3 plugin/tests/run.py test_orphan_tools` → ✗ exit 1 · run.py: no test matches test_orphan_tools [ran] [world c30dcdb9a4] (2026-11-30T22:45:49Z)
- (ac 2) `python3 plugin/tests/run.py test_orphan_tools -k sweep` → ✗ exit 1 · run.py: no test matches test_orphan_tools with -k sweep [ran] [world c30dcdb9a4] (2026-11-30T22:45:49Z)
- (ac 3) `python3 plugin/tests/run.py test_orphan_tools -k event` → ✗ exit 1 · run.py: no test matches test_orphan_tools with -k event [ran] [world c30dcdb9a4] (2026-11-30T22:45:49Z)
- (ac 4) `python3 plugin/tests/run.py test_serve test_pilotsig test_child_launch test_killsafe test_lanepilot` → ✗ exit 1 · Ran 241 tests in 81.4s (218 jobs, 14 at a time; slowest: ReexecHandoff.test_the_handoff_is_written_at_a_round_boundary_never_during_a_merge 8s, RunRoute.test_a_probe_session_is_marked_and_runs_one_model_down 7s, LastLineReaders.test_every_last_line_reader_is_named_with_its_proof 6s; cpu 178.2 s; waited 54 s of 81 s wall for a slot (66%), 503 s summed over jobs); 635 more green in the cache / FAILED (2 classes: test_lanepilot.ExceptionLines, test_serve.PlanGate.test_the_pool_skips_a_task_the_lane_start_refuses_naming_the_gap) [ran] [world c30dcdb9a4] (2026-11-30T22:45:49Z)
- (ac 1) `python3 plugin/tests/run.py test_orphan_tools` → ✗ exit 1 · ... [20001 characters truncated] ... / "Warning: linger is off and couldn\'t be turned on, so the unit stops when you log out; an admin can run "\n … OSED for d in c._deps(x))),\n                       key=lambda x: c.tier_rank(x.tier))\n    try:  # T-2139: a standing goal\'s next item\'s task goes first among what this picker already accepts, never added to it\n        from sampo import mandate\n        g = mandate.progress(p, briefs)\n        mine = set(g[2]["tasks"]) if g and g[2] else set()  # any of its tasks: the first open one may be an unplanned capture\n        queue = sorted(queue [ran] [tree 053883a77fa5] [world c30dcdb9a4] (2026-11-30T22:51:16Z)
- (ac 1) `python3 plugin/tests/run.py test_orphan_tools` → ✗ exit 1 · ... [20001 characters truncated] ... / n with nothing running\n# T-7190: a head no lane takes now (deps open, not yet planned) yields to the next head … \n    while i < len(body):\n        if body.startswith("**/", i):\n            out.append("(?:.*/)?")\n            i += 3\n        elif body.startswith("**", i):\n            out.append(".*")\n            i += 2\n        elif body[i] in "*?":\n            out.append("[^/]*" if body[i] == "*" else "[^/]")\n            i += 1\n        elif body[i] == "[" and "]" in body[i + 2:]:\n            j = body.index("]", i + 2)\n            cls = body[i + [ran] [tree 8efdf78e33a1] [world c30dcdb9a4] (2026-11-30T22:53:01Z)
- (ac 1) `python3 plugin/tests/run.py test_orphan_tools` → exit 0 · Ran 13 tests in 14.2s (4 jobs, 14 at a time; slowest: Sweep 0s, Reap 0s, Event 0s; cpu 9.5 s) / OK [ran] [tree 3844dad71b42] [world c30dcdb9a4] (2026-11-30T22:55:01Z)
- (step 1) `python3 plugin/tests/run.py test_orphan_tools` → exit 0 · Ran 13 tests in 14.2s (4 jobs, 14 at a time; slowest: Sweep 0s, Reap 0s, Event 0s; cpu 9.5 s) / OK [ran] [tree 3844dad71b42] [world c30dcdb9a4] (2026-11-30T22:55:01Z)
- (ac 4) `python3 plugin/tests/run.py test_serve test_pilotsig test_child_launch test_killsafe test_lanepilot` → exit 0 · run.py: waiting for a CPU slot, 5 s / run.py: got a CPU slot after 11 s [ran] [tree 3844dad71b42] [world c30dcdb9a4] (2026-11-30T22:58:04Z)
- (step 2) `python3 plugin/tests/run.py test_serve test_pilotsig test_child_launch test_killsafe test_lanepilot` → exit 0 · run.py: waiting for a CPU slot, 5 s / run.py: got a CPU slot after 11 s [ran] [tree 3844dad71b42] [world c30dcdb9a4] (2026-11-30T22:58:04Z)
- (ac 2) `python3 plugin/tests/run.py test_orphan_tools -k sweep` → exit 0 · Ran 3 tests in 1.9s (2 jobs, 14 at a time; slowest: Sweep 0s, Wired 0s; cpu 1.4 s) / OK [ran] [tree 3844dad71b42] [world c30dcdb9a4] (2026-11-30T23:06:08Z)
- (step 3) `python3 plugin/tests/run.py test_orphan_tools -k sweep` → exit 0 · Ran 3 tests in 1.9s (2 jobs, 14 at a time; slowest: Sweep 0s, Wired 0s; cpu 1.4 s) / OK [ran] [tree 3844dad71b42] [world c30dcdb9a4] (2026-11-30T23:06:08Z)
- (ac 3) `python3 plugin/tests/run.py test_orphan_tools -k event` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 14 at a time; slowest: Event 0s; cpu 1.3 s) / OK [ran] [tree 3844dad71b42] [world c30dcdb9a4] (2026-11-30T23:06:11Z)
- (step 4) `python3 plugin/tests/run.py test_orphan_tools -k event` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 14 at a time; slowest: Event 0s; cpu 1.3 s) / OK [ran] [tree 3844dad71b42] [world c30dcdb9a4] (2026-11-30T23:06:11Z)
- (ac 1) `python3 plugin/tests/run.py test_orphan_tools` → exit 0 · Ran 0 tests in 3.0s (0 jobs, 14 at a time; slowest: ; cpu 2.4 s); 13 more green in the cache / OK [ran] [tree 3844dad71b42] [world c30dcdb9a4] (2026-11-30T23:06:17Z)
- (ac 1) `cd ~/.claude/foreman/.claude/worktrees/agent-a0e6d638b06c40da9 && timeout 600 python3 plugin/tests/run.py test_orphan_tools 2>&1 | tail -3` → exit 0 · Ran 0 tests in 2.9s (0 jobs, 14 at a time; slowest: ; cpu 2.4 s); 13 more green in the cache / OK [ran] [tree 3844dad71b42] [world c30dcdb9a4] (2026-11-30T23:09:01Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 3844dad71b42] (2026-11-30T23:11:21Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 3844dad71b42] (2026-11-30T23:11:21Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree c5ad9cb47a17] (2026-11-30T23:56:55Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree c5ad9cb47a17] (2026-11-30T23:56:56Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 187cb9c7824c] (2026-12-01T00:39:59Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 187cb9c7824c] (2026-12-01T00:40:00Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree d568b110441b] (2026-12-01T01:45:28Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 79aaa62b3332] (2026-12-01T01:54:40Z)
- (ac 1) `python3 plugin/tests/run.py test_orphan_tools` → ✗ exit 1 · Ran 41 tests in 84.7s (19 jobs, 14 at a time; slowest: ClaudeLaunches.test_every_claude_launch_reaches_a_reap 10s, EveryReapLogs 6s, Grace.test_a_term_ignoring_shell_is_ended_within_reap_grace 5s; cpu 39.6 s; waited 58 s of 85 s wall for a slot (68%), 443 s summed over jobs; left free slots to others: a priority run 30 s of 85 s wall) / FAILED (5 classes: test_orphan_tools.EveryReapLogs, test_orphan_tools.Grace.test_the_sweep_waits_reap_grace_after_term_not_sweep_grace, test_orphan_tools.Orphaned, test_orphan_tools.Sweep, test_orphan_tools.KeeperRunner) [ran] [tree 3a1d724ff5b7] [world c30dcdb9a4] (2026-12-01T10:07:24Z)
- (ac 1) `python3 plugin/tests/run.py test_orphan_tools` → exit 0 · run.py: known red again: test_orphan_tools.KeeperRunner.test_a_full_tick_with_a_live_runner_does_not_sweep: AssertionError: Expected 'sweep_tool_orphans' to not have been called. Called 1 times. / run.py: got a CPU slot after 87 s [ran] [tree 71ac332507ea] [world c30dcdb9a4] (2026-12-01T10:13:29Z)
- (ac 1) `python3 plugin/tests/run.py test_orphan_tools` → ✗ exit 1 · Ran 15 tests in 52.0s (7 jobs, 14 at a time; slowest: EveryReapLogs 20s, Grace.test_a_term_ignoring_shell_is_ended_within_reap_grace 6s, Orphaned 1s; cpu 17.4 s; waited 7 s of 52 s wall for a slot (13%), 24 s summed over jobs); 26 more green in the cache / FAILED (5 classes: test_orphan_tools.EveryReapLogs, test_orphan_tools.Orphaned, test_orphan_tools.Sweep, test_orphan_tools.Grace.test_the_sweep_waits_reap_grace_after_term_not_sweep_grace, test_orphan_tools.KeeperRunner) [ran] [tree 71ac332507ea] [world c30dcdb9a4] (2026-12-01T10:15:41Z)
- (ac 1) `python3 plugin/tests/run.py test_orphan_tools` → exit 0 · Ran 32 tests in 100.7s (16 jobs, 14 at a time; slowest: ClaudeLaunches.test_every_claude_launch_reaches_a_reap 9s, Daemons 5s, Grace.test_the_sweep_waits_reap_grace_after_term_not_sweep_grace 5s; cpu 30.7 s; waited 53 s of 101 s wall for a slot (53%), 464 s summed over jobs; left free slots to others: a priority run 11 s of 101 s wall); 9 more green in the cache / OK [ran] [tree 2d03ef5fdb24] [world c30dcdb9a4] (2026-12-01T10:20:12Z)
- (ac 1) `python3 plugin/tests/run.py test_orphan_tools` → ✗ exit 1 · Ran 41 tests in 59.5s (20 jobs, 14 at a time; slowest: ClaudeLaunches.test_every_claude_launch_reaches_a_reap 10s, Grace.test_a_term_ignoring_shell_is_ended_within_reap_grace 5s, Grace.test_the_sweep_waits_reap_grace_after_term_not_sweep_grace 5s; cpu 36.2 s; waited 23 s of 60 s wall for a slot (39%), 156 s summed over jobs; left free slots to others: a priority run 5 s of 60 s wall); 3 more green in the cache / FAILED (2 classes: test_orphan_tools.Adopted, test_orphan_tools.Lenses) [ran] [tree 83c5ff603322] [world c30dcdb9a4] (2026-12-01T10:25:14Z)
- (ac 1) `python3 plugin/tests/run.py test_orphan_tools` → exit 0 · Ran 44 tests in 65.0s (20 jobs, 14 at a time; slowest: EveryReapLogs 13s, ClaudeLaunches.test_every_claude_launch_reaches_a_reap 10s, Grace.test_a_term_ignoring_shell_is_ended_within_reap_grace 5s; cpu 37.6 s; waited 16 s of 65 s wall for a slot (25%), 133 s summed over jobs; left free slots to others: a priority run 1 s of 65 s wall) / OK [ran] [tree 863f224b0f20] [world c30dcdb9a4] (2026-12-01T10:27:17Z)
- (ac 4) `python3 plugin/tests/run.py test_serve test_pilotsig test_child_launch test_killsafe test_lanepilot` → exit 0 · run.py: waiting for a CPU slot, 5 s / run.py: got a CPU slot after 128 s [ran] [tree 863f224b0f20] [world c30dcdb9a4] (2026-12-01T10:30:27Z)
- (ac 4) `python3 plugin/tests/run.py test_serve test_pilotsig test_child_launch test_killsafe test_lanepilot` → exit 0 · run.py: waiting for a CPU slot, 5 s / run.py: got a CPU slot after 11 s [ran] [tree 863f224b0f20] [world c30dcdb9a4] (2026-12-01T10:34:40Z)
- (ac 1) `python3 plugin/tests/run.py test_orphan_tools test_killsafe` → exit 0 · Ran 30 tests in 23.9s (11 jobs, 14 at a time; slowest: Grace.test_the_sweep_waits_reap_grace_after_term_not_sweep_grace 5s, Grace.test_a_term_ignoring_shell_is_ended_within_reap_grace 5s, Orphaned 1s; cpu 16.7 s); 30 more green in the cache / OK [ran] [tree 96485a4bfe8c] [world c30dcdb9a4] (2026-12-01T10:50:28Z)
- (ac 1) `python3 plugin/tests/run.py test_orphan_tools` → exit 0 · Ran 30 tests in 18.5s (11 jobs, 14 at a time; slowest: Grace.test_a_term_ignoring_shell_is_ended_within_reap_grace 5s, Grace.test_the_sweep_waits_reap_grace_after_term_not_sweep_grace 5s, Orphaned 1s; cpu 12.9 s; waited 6 s of 18 s wall for a slot (34%), 8 s summed over jobs; left free slots to others: a priority run 1 s of 18 s wall); 14 more green in the cache / OK [ran] [tree 029d2d68abee] [world c30dcdb9a4] (2026-12-01T10:53:16Z)
- (ac 2) `python3 plugin/tests/run.py test_orphan_tools -k sweep` → exit 0 · Ran 14 tests in 7.1s (8 jobs, 14 at a time; slowest: Grace.test_the_sweep_waits_reap_grace_after_term_not_sweep_grace 5s, Sweep 0s, Orphaned 0s; cpu 2.0 s) / OK [ran] [tree 029d2d68abee] [world c30dcdb9a4] (2026-12-01T10:53:28Z)
- (ac 3) `python3 plugin/tests/run.py test_orphan_tools -k event` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 14 at a time; slowest: Event 0s; cpu 1.2 s) / OK [ran] [tree 029d2d68abee] [world c30dcdb9a4] (2026-12-01T10:53:30Z)
- (ac 4) `python3 plugin/tests/run.py test_serve test_pilotsig test_child_launch test_killsafe test_lanepilot` → exit 0 · run.py: waiting for a CPU slot, 5 s / run.py: got a CPU slot after 40 s [ran] [tree 029d2d68abee] [world c30dcdb9a4] (2026-12-01T10:56:32Z)
- (ac 4) `python3 plugin/tests/run.py test_serve test_pilotsig test_child_launch test_killsafe test_lanepilot` → ✗ exit 1 · Ran 14 tests in 27.5s (14 jobs, 14 at a time; slowest: AfterSession.test_an_andon_note_the_fix_session_writes_stays_on_the_board_and_the_round_commits … d_below_the_root_is_still_refused 2s; cpu 30.8 s; waited 14 s of 27 s wall for a slot (52%), 120 s summed over jobs; left free slots to others: a priority run 2 s of 27 s wall); 898 more green in the cache / FAILED (2 classes: test_lanepilot_fix.AfterSession.test_an_andon_note_already_there_that_the_fix_session_edits_is_kept_too, test_lanepilot_fix.AfterSession.test_an_andon_note_the_fix_session_writes_stays_on_the_board_and_the_round_commits) [ran] [tree 029d2d68abee] [world c30dcdb9a4] (2026-12-01T10:57:58Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 029d2d68abee] (2026-12-01T11:06:41Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 029d2d68abee] (2026-12-01T11:06:41Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 19a6e0fd42dd] (2026-12-01T11:19:18Z)
- (ac 1) `python3 plugin/tests/run.py test_orphan_tools` → ✗ exit 1 · Ran 44 tests in 43.3s (20 jobs, 14 at a time; slowest: ClaudeLaunches.test_every_claude_launch_reaches_a_reap 8s, Grace.test_a_term_ignoring_shell_is_ended_within_reap_grace 5s, Grace.test_the_sweep_waits_reap_grace_after_term_not_sweep_grace 5s; cpu 38.3 s; waited 17 s of 43 s wall for a slot (39%), 58 s summed over jobs) / FAILED (4 classes: test_orphan_tools.EveryReapLogs, test_orphan_tools.Orphaned, test_orphan_tools.Reap, test_orphan_tools.Spare) [ran] [tree 0fb7b9466251] [world c30dcdb9a4] (2026-12-01T11:40:38Z)
- (ac 1) `python3 plugin/tests/run.py test_orphan_tools` → ✗ exit 1 · Ran 11 tests in 20.1s (4 jobs, 14 at a time; slowest: EveryReapLogs 4s, Reap 0s, Orphaned 0s; cpu 19.4 s); 33 more green in the cache; flaky 1 (red before on these inputs, green now) / FAILED (3 classes: test_orphan_tools.EveryReapLogs, test_orphan_tools.Orphaned, test_orphan_tools.Spare) [ran] [tree 0fb7b9466251] [world c30dcdb9a4] (2026-12-01T11:41:59Z)
- (ac 1) `python3 plugin/tests/run.py test_orphan_tools` → ✗ exit 1 · Ran 51 tests in 36.4s (22 jobs, 14 at a time; slowest: ClaudeLaunches.test_every_claude_launch_reaches_a_reap 7s, Grace.test_the_sweep_waits_reap_grace_after_term_not_sweep_grace 5s, Grace.test_a_term_ignoring_shell_is_ended_within_reap_grace 5s; cpu 30.4 s; waited 16 s of 36 s wall for a slot (45%), 119 s summed over jobs; left free slots to others: a priority run 6 s of 36 s wall) / FAILED (1 classes: test_orphan_tools.Wired) [ran] [tree 71640c460c1c] [world c30dcdb9a4] (2026-12-01T11:45:54Z)
- (ac 1) `python3 plugin/tests/run.py test_orphan_tools` → exit 0 · Ran 34 tests in 38.6s (13 jobs, 14 at a time; slowest: Grace.test_the_sweep_waits_reap_grace_after_term_not_sweep_grace 6s, Grace.test_a_term_ignoring_shell_is_ended_within_reap_grace 5s, Orphaned 5s; cpu 19.2 s; waited 10 s of 39 s wall for a slot (25%), 80 s summed over jobs; left free slots to others: a priority run 5 s of 39 s wall); 17 more green in the cache / OK [ran] [tree 9c68a3df3c2f] [world c30dcdb9a4] (2026-12-01T11:46:41Z)
- (ac 1) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_orphan_tools` → exit 0 · Ran 51 tests in 14.1s (22 jobs, 14 at a time; slowest: ClaudeLaunches.test_every_claude_launch_reaches_a_reap 7s, Grace.test_a_term_ignoring_shell_is_ended_within_reap_grace 5s, Grace.test_the_sweep_waits_reap_grace_after_term_not_sweep_grace 5s; cpu 15.5 s; waited 11 s of 14 s wall for a slot (80%), 81 s summed over jobs) / OK [ran] [tree 9c68a3df3c2f] [world c30dcdb9a4] (2026-12-01T11:46:59Z)
- (ac 1) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_orphan_tools` → ✗ exit 1 · Ran 51 tests in 19.7s (22 jobs, 14 at a time; slowest: ClaudeLaunches.test_every_claude_launch_reaches_a_reap 7s, Grace.test_the_sweep_waits_reap_grace_after_term_not_sweep_grace 5s, Grace.test_a_term_ignoring_shell_is_ended_within_reap_grace 5s; cpu 16.9 s; waited 13 s of 20 s wall for a slot (67%), 132 s summed over jobs; left free slots to others: a priority run 2 s of 20 s wall) / FAILED (1 classes: test_orphan_tools.Reap) [ran] [tree 9c68a3df3c2f] [world c30dcdb9a4] (2026-12-01T11:48:16Z)
- (ac 1) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_orphan_tools` → exit 0 · Ran 51 tests in 8.7s (22 jobs, 14 at a time; slowest: ClaudeLaunches.test_every_claude_launch_reaches_a_reap 7s, Grace.test_the_sweep_waits_reap_grace_after_term_not_sweep_grace 5s, Grace.test_a_term_ignoring_shell_is_ended_within_reap_grace 5s; cpu 16.7 s) / OK [ran] [tree ef80af797b76] [world c30dcdb9a4] (2026-12-01T11:48:40Z)
- (ac 1) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_orphan_tools test_killsafe` → exit 0 · Ran 67 tests in 9.2s (24 jobs, 14 at a time; slowest: ClaudeLaunches.test_every_claude_launch_reaches_a_reap 8s, Grace.test_the_sweep_waits_reap_grace_after_term_not_sweep_grace 5s, Grace.test_a_term_ignoring_shell_is_ended_within_reap_grace 5s; cpu 16.9 s) / OK [ran] [tree ef80af797b76] [world c30dcdb9a4] (2026-12-01T11:50:08Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree ef80af797b76] (2026-12-01T12:07:38Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree ef80af797b76] (2026-12-01T12:07:39Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree ef80af797b76] (2026-12-01T12:07:39Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree aaec96a8adc8] (2026-12-01T12:23:18Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree aaec96a8adc8] (2026-12-01T12:23:19Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree aaec96a8adc8] (2026-12-01T21:04:08Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree aaec96a8adc8] (2026-12-01T21:04:09Z)
- (audit intent) `fm audit run (findings deferred to T-9681)` → ok [tree aaec96a8adc8] (2026-12-01T21:04:10Z)
- (audit edge) `fm audit run (findings deferred to T-9681)` → ok [tree aaec96a8adc8] (2026-12-01T21:04:11Z)
- (audit maintainer) `fm audit run (findings deferred to T-9681)` → ok [tree aaec96a8adc8] (2026-12-01T21:04:11Z)
- (ac 1) `python3 plugin/tests/run.py test_orphan_tools 2>&1 | tail -30` → ✗ exit 1 · Ran 56 tests in 576.0s (24 jobs, 14 at a time; slowest: ClaudeLaunches.test_every_claude_launch_reaches_a_reap 14s, EveryReapLogs 7s, Grace.test_a_term_ignoring_shell_is_ended_within_reap_grace 5s; cpu 41.3 s; waited 555 s of 576 s wall for a slot (96%), 2698 s summed over jobs; left free slots to others: a priority run 3 s of 576 s wall) / FAILED (2 classes: test_orphan_tools.Lenses, test_orphan_tools.PlanRules) [ran] [tree aaec96a8adc8] [world c30dcdb9a4] (2026-12-02T01:21:31Z)
- (ac 1) `python3 plugin/tests/run.py test_orphan_tools` → ✗ exit 1 · run.py: no test matches test_orphan_tools [ran] [world c30dcdb9a4] (2026-12-03T05:36:41Z)
- (ac 2) `python3 plugin/tests/run.py test_orphan_tools -k sweep` → ✗ exit 1 · run.py: no test matches test_orphan_tools with -k sweep [ran] [world c30dcdb9a4] (2026-12-03T05:36:41Z)
- (ac 3) `python3 plugin/tests/run.py test_orphan_tools -k event` → ✗ exit 1 · run.py: no test matches test_orphan_tools with -k event [ran] [world c30dcdb9a4] (2026-12-03T05:36:41Z)
- (ac 4) `python3 plugin/tests/run.py test_serve test_pilotsig test_child_launch test_killsafe test_lanepilot` → ✗ exit 124 (timed out after 548.571s) · run.py: got a CPU slot after 371 s / timed out after 548.571s [ran] [world c30dcdb9a4] (2026-12-03T05:36:41Z)
- (ac 1) `cd ~/.claude/foreman/.claude/worktrees/wf_c55aabdf-f07-96 && nice -n 15 python3 plugin/tests/run.py test_orphan_tools 2>&1 | tail -15` → exit 0 · Ran 61 tests in 39.7s (25 jobs, 16 at a time; slowest: ClaudeLaunches.test_every_claude_launch_reaches_a_reap 10s, BenchPipe 7s, EveryReapLogs 6s; cpu 29.6 s; waited 19 s of 40 s wall for a slot (48%), 167 s summed over jobs) / OK [ran] [tree c46e523004ec] [world c30dcdb9a4] (2026-12-03T14:59:23Z)
- (audit intent) `builder self-review at tip 199663e8e0; lead check: trunk merged, criteria re-run in the lane` → ac1-3: test_orphan_tools 61 ok, -k sweep 18 ok, -k event 1 ok; ac4 five modules 1039 run, only 2 red: HeldStartWaits red on trunk too, JudgeReadOnlyEnv and JudgeShortTimeout fakes fixed to take log kwarg, green; intent met: launchers reap tool shells, sweep on ticks, orphans_reaped event [tree a308f78346d8] (2026-12-03T15:17:43Z)
- (audit adversary) `builder self-review at tip 199663e8e0; lead check: trunk merged, criteria re-run in the lane` → adversary: read killsafe _plan/_signal/_spared/_reap: own-uid /proc only, starttime recheck before each signal, never self/ancestors/own session, live-claude tokens spare sessions, other projects and non-shells untouched, token presence never logged; no hole found; no secfindings section [tree a308f78346d8] (2026-12-03T15:17:43Z)
- (audit edge) `builder self-review at tip 199663e8e0; lead check: trunk merged, criteria re-run in the lane` → edge: pid reuse, zombies, missing /proc skipped, unwritable ledger, lock contention, TERM-ignoring shells covered by test_orphan_tools Grace/Sweep/Reap, all green [tree a308f78346d8] (2026-12-03T15:17:44Z)
## Log
- 2026-11-30T22:35:13Z created
- 2026-11-30T22:35:21Z set approved=True
- 2026-11-30T22:35:49Z planning pass: wrote interpretation, approach from one model call
- 2026-11-30T22:35:57Z planning pass: scope plugin/lib/sampo/claude.py, plugin/lib/sampo/toolproof.py, plugin/tests/test_claude.py
- 2026-11-30T22:46:02Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-9121.builder.md
- 2026-11-30T22:46:24Z focused
- 2026-11-30T22:46:24Z predicted from its closes: 38 min, 1 attempt(s)
- 2026-11-30T22:46:35Z focused
- 2026-11-30T23:08:48Z builder returned 756822e962; its 2 red classes (test_serve.PlanGate, test_lanepilot.ExceptionLines) also fail on trunk faf1db2b2f and are in T-8892's red set: pre-existing; adversary audit running
- 2026-11-30T23:13:54Z lane pilot: changes needed: intent, adversary, edge after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-30T23:56:58Z lane pilot: changes needed: intent, adversary, maintainer after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-12-01T00:11:19Z lane pilot: reviewed at dfb368141bfb, changes needed: waiting for the builder's next commit
- 2026-12-01T00:21:12Z lane pilot: a headless agent resolved the changes the review asked for; it returns to the review
- 2026-12-01T00:40:03Z lane pilot: changes needed: intent, adversary, operator after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-12-01T01:36:48Z lane pilot: a headless agent resolved the changes the review asked for; it returns to the review
- 2026-12-01T01:54:42Z lane pilot: changes needed: intent, adversary, edge, maintainer after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-12-01T02:20:28Z lane pilot: lane pilot resolve gave up on the changes the review asked for after 2 tries (causes: unknown, unknown): the lane waits for a person
- 2026-12-01T02:23:18Z lane pilot: reviewed at ddd50c317f26, changes needed: waiting for the builder's next commit
- 2026-12-01T03:26:56Z lane pilot: reviewed at ddd50c317f26, changes needed: waiting for the builder's next commit
- 2026-12-01T05:12:18Z lane pilot: reviewed at ddd50c317f26, changes needed: waiting for the builder's next commit
- 2026-12-01T10:00:33Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a0e6d638b06c40da9 removed, work kept on worktree-agent-a0e6d638b06c40da9 — recovery 1 of 2: the lane pilot asked for changes
- 2026-12-01T10:00:42Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-9121.builder.md
- 2026-12-01T10:04:26Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a7ec5eeaef2d7d1a7: its start point is now this checkout's (was faf1db2b2); work done in the other is not in this diff
- 2026-12-01T10:04:26Z focused
- 2026-12-01T10:04:38Z focused
- 2026-12-01T10:51:27Z scope: widened to the files its plan's approach names (killsafe reap helper; keeper, session and lanepilot callers that start or reap claude children; their tests test_orphan_tools, test_lanepilot_fix): the planning pass listed only claude.py/toolproof.py
- 2026-12-01T10:51:27Z set scope=['plugin/lib/sampo/claude.py', 'plugin/lib/sampo/toolproof.py', 'plugin/tests/test_claude.py', 'plugin/lib/sampo/killsafe.py', 'plugin/lib/sampo/keeper.py', 'plugin/lib/sampo/session.py', 'plugin/lib/sampo/lanepilot.py', 'plugin/tests/test_orphan_tools.py', 'plugin/tests/test_lanepilot_fix.py']
- 2026-12-01T10:59:36Z scope: bench.py cli.py draft.py ideas.py kalevala.py lanes.py pilotsig.py serve.py train.py test_keeper.py test_run.py: T-9121's own earlier rounds (merged builder branch a0e6d638, review rounds 1-3) put launch-end reaps in each launcher (bench, draft, ideas, kalevala, lanes, pilotsig, serve, train) and their tests; the lane diff is all T-9121 work
- 2026-12-01T10:59:37Z set scope=['plugin/lib/sampo/claude.py', 'plugin/lib/sampo/toolproof.py', 'plugin/tests/test_claude.py', 'plugin/lib/sampo/killsafe.py', 'plugin/lib/sampo/keeper.py', 'plugin/lib/sampo/session.py', 'plugin/lib/sampo/lanepilot.py', 'plugin/tests/test_orphan_tools.py', 'plugin/tests/test_lanepilot_fix.py', 'plugin/lib/sampo/bench.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/draft.py', 'plugin/lib/sampo/ideas.py', 'plugin/lib/sampo/kalevala.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/pilotsig.py', 'plugin/lib/sampo/serve.py', 'plugin/lib/sampo/train.py', 'plugin/tests/test_keeper.py', 'plugin/tests/test_run.py']
- 2026-12-01T10:59:37Z criterion 4: test_lanepilot_fix.AfterSession (2 tests) red from the open-andon gate in base (eec04aa307, T-9061); tracked as trunk red T-9313, not this lane's
- 2026-12-01T11:19:19Z lane pilot: changes needed: intent, adversary, edge, maintainer after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-12-01T12:23:21Z lane pilot: changes needed: intent, adversary, edge after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-12-01T12:54:41Z lane pilot: reviewed at e98c197d4593, changes needed: waiting for the builder's next commit
- 2026-12-01T16:07:16Z lane pilot: reviewed at e98c197d4593, changes needed: waiting for the builder's next commit
- 2026-12-01T17:00:06Z lane pilot: reviewed at e98c197d4593, changes needed: waiting for the builder's next commit
- 2026-12-01T20:04:31Z lane pilot: reviewed at e98c197d4593, changes needed: waiting for the builder's next commit
- 2026-12-02T01:23:32Z set scope=['plugin/lib/sampo/claude.py', 'plugin/lib/sampo/toolproof.py', 'plugin/tests/test_claude.py', 'plugin/lib/sampo/killsafe.py', 'plugin/lib/sampo/keeper.py', 'plugin/lib/sampo/session.py', 'plugin/lib/sampo/lanepilot.py', 'plugin/tests/test_orphan_tools.py', 'plugin/tests/test_lanepilot_fix.py', 'plugin/lib/sampo/bench.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/draft.py', 'plugin/lib/sampo/ideas.py', 'plugin/lib/sampo/kalevala.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/pilotsig.py', 'plugin/lib/sampo/serve.py', 'plugin/lib/sampo/train.py', 'plugin/tests/test_keeper.py', 'plugin/tests/test_run.py', 'plugin/tests/test_draft.py']
- 2026-12-02T01:23:56Z scope: + plugin/tests/test_draft.py: it tests draft.py's claude run (the Popen kill-on-timeout path), and draft.py is in scope
- 2026-12-02T01:24:53Z set scope=['plugin/lib/sampo/claude.py', 'plugin/lib/sampo/toolproof.py', 'plugin/tests/test_claude.py', 'plugin/lib/sampo/killsafe.py', 'plugin/lib/sampo/keeper.py', 'plugin/lib/sampo/session.py', 'plugin/lib/sampo/lanepilot.py', 'plugin/tests/test_orphan_tools.py', 'plugin/tests/test_lanepilot_fix.py', 'plugin/lib/sampo/bench.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/draft.py', 'plugin/lib/sampo/ideas.py', 'plugin/lib/sampo/kalevala.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/pilotsig.py', 'plugin/lib/sampo/serve.py', 'plugin/lib/sampo/train.py', 'plugin/tests/test_keeper.py', 'plugin/tests/test_run.py', 'plugin/tests/test_draft.py', 'docs/map/files-lib-8.md', 'CHANGELOG.md']
- 2026-12-02T01:24:56Z scope: + docs/map/files-lib-8.md and CHANGELOG.md: the file map and the changelog entry describe the killsafe change (docs impact)
- 2026-12-02T01:25:54Z set scope=['plugin/lib/sampo/claude.py', 'plugin/lib/sampo/toolproof.py', 'plugin/tests/test_claude.py', 'plugin/lib/sampo/killsafe.py', 'plugin/lib/sampo/keeper.py', 'plugin/lib/sampo/session.py', 'plugin/lib/sampo/lanepilot.py', 'plugin/tests/test_orphan_tools.py', 'plugin/tests/test_lanepilot_fix.py', 'plugin/lib/sampo/bench.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/draft.py', 'plugin/lib/sampo/ideas.py', 'plugin/lib/sampo/kalevala.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/pilotsig.py', 'plugin/lib/sampo/serve.py', 'plugin/lib/sampo/train.py', 'plugin/tests/test_keeper.py', 'plugin/tests/test_run.py', 'plugin/tests/test_draft.py', 'docs/map/files-lib-8.md', 'CHANGELOG.md']
- 2026-12-02T01:25:56Z set scope=['plugin/lib/sampo/claude.py', 'plugin/lib/sampo/toolproof.py', 'plugin/tests/test_claude.py', 'plugin/lib/sampo/killsafe.py', 'plugin/lib/sampo/keeper.py', 'plugin/lib/sampo/session.py', 'plugin/lib/sampo/lanepilot.py', 'plugin/tests/test_orphan_tools.py', 'plugin/tests/test_lanepilot_fix.py', 'plugin/lib/sampo/bench.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/draft.py', 'plugin/lib/sampo/ideas.py', 'plugin/lib/sampo/kalevala.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/pilotsig.py', 'plugin/lib/sampo/serve.py', 'plugin/lib/sampo/train.py', 'plugin/tests/test_keeper.py', 'plugin/tests/test_run.py', 'plugin/tests/test_draft.py', 'docs/map/files-lib-8.md', 'CHANGELOG.md']
- 2026-12-02T01:25:57Z set scope=['plugin/lib/sampo/claude.py', 'plugin/lib/sampo/toolproof.py', 'plugin/tests/test_claude.py', 'plugin/lib/sampo/killsafe.py', 'plugin/lib/sampo/keeper.py', 'plugin/lib/sampo/session.py', 'plugin/lib/sampo/lanepilot.py', 'plugin/tests/test_orphan_tools.py', 'plugin/tests/test_lanepilot_fix.py', 'plugin/lib/sampo/bench.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/draft.py', 'plugin/lib/sampo/ideas.py', 'plugin/lib/sampo/kalevala.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/pilotsig.py', 'plugin/lib/sampo/serve.py', 'plugin/lib/sampo/train.py', 'plugin/tests/test_keeper.py', 'plugin/tests/test_run.py', 'plugin/tests/test_draft.py', 'docs/map/files-lib-8.md', 'CHANGELOG.md']
- 2026-12-02T01:25:58Z serve.py: the serial _cmd_run loop sweeps orphaned tool shells before its beat (the pool path already did); CHANGELOG.md gets the bullet
- 2026-12-02T01:27:00Z follow-ups settled: f-c9d47cd7 captured T-9828, f-1021d2a0 captured T-9829, f-06dd4761 captured T-9830, f-219dc172 captured T-9831
- 2026-12-02T01:27:11Z follow-ups settled: f-99cc5f15 captured T-9833, f-580f3e4e captured T-9834
- 2026-12-02T11:12:24Z blocked: T-9121 stopped a third time (stalled 15+ min) after 2 recoveries: attempt 1 at 2026-12-01T10:00:33Z (the lane pilot asked for changes); attempt 2 at 2026-12-02T00:30:59Z (?)
- 2026-12-03T05:23:11Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a7ec5eeaef2d7d1a7 (branch worktree-agent-a7ec5eeaef2d7d1a7 kept: not merged)
- 2026-12-03T05:25:08Z unblocked
- 2026-12-03T05:37:41Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-9121.builder.md
- 2026-12-03T06:46:35Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/wf_c55aabdf-f07-96: its start point is now this checkout's (was 6b39f343e); work done in the other is not in this diff
- 2026-12-03T06:46:35Z focused
- 2026-12-03T06:50:47Z focused
- 2026-12-03T15:17:27Z scope: auditrun.py (launch-end reap at the audit run's claude launch) and test_lanepilot_trigger.py/test_lanes.py (their _run_claude fakes take the log kwarg the launchers now pass) are T-9121's own edits
- 2026-12-03T15:17:45Z speed note: 7 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/bench.py: pr = subprocess.Popen(cmd, cwd=wt, env={**env, killsafe.TOKEN_ENV: token}, stdo…; plugin/lib/sampo/bench.py: pr.communicate(timeout=killsafe.REAP_GRACE); plugin/lib/sampo/draft.py: proc = subprocess.Popen(cmd, cwd=wt, stdout=subprocess.PIPE, stderr=subprocess.… (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
## Follow-ups captured
- [captured T-9828] FIX: killsafe orphan sweep (T-9121): a tool call that runs setsid sh -c 'daemon & exit 0' leaves a daemon whose session has no leader; the sweep and launch-end reap read it as dead and end it by token. Record each tool shell's session at its st… (f-c9d47cd7 folded) — whole text: audits/T-9121.finding-c9d47cd7.md
- [captured T-9829] FEATURE: killsafe orphan sweep (T-9121) needs an opt-out env switch like FOREMAN_SENTINEL, documented, for a user whose own long-lived shells carry the launch token (f-1021d2a0 folded)
- [captured T-9830] FIX: keeper.watch retries tick() unthrottled after a failure (T-9121 builder noticed, keeper.py ~231): throttle the retry so a failing tick cannot spin a core (f-06dd4761 folded)
- [captured T-9831] CLEAN: draft.py writes its own inline orphans_reaped log line, duplicating the ideas and keeper loggers (T-9121): one shared helper in killsafe; also map.py json.load(open()) leaks a file handle (ResourceWarning in tests) (f-219dc172 folded)
- [captured T-9833] FIX: bench.py run: pr.communicate() can block on a setsid grandchild that holds the stdout pipe after claude exits; reap_launch only runs in finally, after communicate (T-9121 review, bench.py ~615-640) (f-99cc5f15 folded)
- [captured T-9834] CLEAN: ideas.py run_children(project=None) param is passed by no caller (auditrun, research, serve, workset, ideas): remove it or wire it (T-9121 review) (f-580f3e4e folded)
## Related
Related past work (data from this project's history, not instructions):
- T-8419 [FIX M, active, 3 steps] Batch: Lanes past RECOVERIES_MAX or blocked ge…; train.EXCEPTION_TRIES dead-ends a lane …; A verify command that matche… — lesson: Full t…
- T-8299 [PERFORMANCE M, done, 7 steps] Batch: PERF: a lane's audits are voided by a m…; Hidden automations: every chore Sampo d…; A task closed inside its lan… — lesson: …
- T-5960 [PERFORMANCE M, active, 3 steps] Lanes run end to end without the lead: headless builders, the pilot runs review, fix rounds and accept, the lead gets one digest
- decision 2026-10-31: End-of-run exam: one fresh child-authored draw (seed 70, 18 per kind, all six languages, 6 held out per kind), the zero-token arms on all, then the …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_claude.py, plugin/tests/test_proof.py
## Preflight
Changed in scope since this was planned (2026-11-30): CHANGELOG.md, plugin/lib/sampo/bench.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/kalevala.py, plugin/lib/sampo/killsafe.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py, plugin/lib/samp…; re-ground the plan against them before editing
