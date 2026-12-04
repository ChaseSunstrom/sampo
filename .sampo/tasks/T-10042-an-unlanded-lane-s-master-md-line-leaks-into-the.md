---
id: T-10042
type: FIX
tier: M
status: active
priority: urgent
scope: [plugin/lib/sampo/core.py, plugin/lib/sampo/hooks.py, plugin/tests/test_hooks.py]
depends_on: []
source: discovered
created: 2026-12-02T13:38:42Z
updated: 2026-12-03T19:34:40Z
asked: derived
inferred_deps: [T-6864]
inferred_why: T-6864: named in its request
builder: 2026-12-03T18:29:58Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|4374|1448734
lane: ~/.claude/foreman/.claude/worktrees/wf_9d2a4fda-4f5-77
lane_branch: worktree-wf_9d2a4fda-4f5-77
base: edfdf46c8314fb0fd09d10b4fb57d0263822e213
base_tree: e7c9c1531afd618580bcf1a82cb45749b7ac1752
predict_minutes: 57
predict_attempts: 1
plan0_at: 2026-12-03T18:45:08Z
plan0_scope: [plugin/lib/sampo/core.py, plugin/lib/sampo/hooks.py, plugin/tests/test_hooks.py]
lane_started: 2026-12-03T18:45:31Z
reviewed_tip: ad0759ff55ee3ab6cc9e235fcbf64df27c0ccb29
ptier: normal
ptier_why: claimed M; no linked test for plugin/lib/sampo/core.py
accepted_tip: ad0759ff55ee3ab6cc9e235fcbf64df27c0ccb29
accepted_at: 1796326480.0
---
# An unlanded lane's MASTER.md line leaks into the main checkout: at 07:26:18 on…
## Raw request
> FIX: an unlanded lane's MASTER.md line leaks into the main checkout: at 07:26:18 on 2026-12-02 the main checkout's MASTER.md gained an uncommitted 'fm solving' map line, identical to the line on foreman/T-6864 (commit 1241712c28), while T-6864 ran only in the runner and was in no land. Effects: sampo doctor FAILs 'self docs: fm solving isn't an fm command', and an uncommitted map edit in the main checkout makes the land close nothing more. Find the writer (a hook or map update in a lane session resolving the root to the main checkout, or the runner's plan/merge step), make it write only inside its own worktree, test with a lane session that edits a map line and a main checkout that stays clean
(Reworded for the brief: the file name the line mentions is dropped, the meaning is unchanged. Found 2026-12-03: the writer is the lane worker's own Edit tool on the main checkout path; builder_confine does not confine a runner worker in a lane.)
## Interpretation
Reading 1 (chosen): the writer is the lane session's own Edit tool. The ledger shows session 718d67ef (an fm run worker for T-6864, working its lane) logged touched MASTER.md with tool Edit on the MAIN checkout path at 13:26:18Z, right after the close gate (which then read the main checkout's MASTER.md, T-10070) refused with 'MASTER.md lacks fm solving'; a minute later it widened scope and edited the lane's own copy. The edit went through because core.builder_confine confines only a brief with builder meta or an editing agent: a runner worker in a lane has neither, so its edits to files of the main checkout are unconfined. Fix: a session working in its own lane (p.lane set, not a main session visiting) is confined to that lane by the same guard pair. Reading 2 (ruled out): the land or train writes MASTER.md in the main checkout (merge driver, _relieve, stash set-aside in train.py): the leak happened with no land, T-6864 sat in the runner only, and the ledger has the Edit event with the main path, so no train code is the writer.
## Assumptions (confidence)
## Acceptance criteria
- [ ] A session in a lane (p.lane set, a brief with lane_branch, no builder meta, no agent_type) has builder_confine return (lane, main checkout), and a PreToolUse Edit of the main checkout's MASTER.md by that session is denied while an Edit of the lane's own MASTER.md is allowed — verify with `python3 plugin/tests/run.py test_hooks -k lane_session_edit_main`
- [ ] A main-checkout session (p.lane None) and a main session visiting an agent-<id> worktree stay unconfined: builder_confine returns None for both — verify with `python3 plugin/tests/run.py test_hooks -k lane_session_edit_main`
## Non-goals
## Approach (options → choice → why)
Option 1: in core.builder_confine, also return (lane, main) when p.lane is set and the active brief names that lane (meta lane_branch or lane_born) and the session is not visiting; hooks._guard_ctx already passes it as ctx.confine. Likely outcome: the Edit to the main path is denied with the guard's confine message naming the lane; one function, reuses the existing confine for Edit, Write and Bash. Option 2: use-what-exists: copy the _drive_lane_brief branch in hooks._guard_ctx (confine = (p.lane, main) when a drive brief exists) and widen it to any lane brief. Likely outcome: same effect, but the rule lives in hooks only, so a stored command guard (cli.py:1743) and a settings write (settings.py:657) stay unconfined: the three paths drift apart. Option 3: do-less: change only the close gate message to name the lane path (T-10070 already makes the gate read the lane's MASTER.md). fails if: a worker edits the main path for any other reason (a typed absolute path, a gate message from another check), the leak returns and the main checkout goes dirty again. Option 4: add a post-hoc check that restores a dirty main MASTER.md. fails if: it hides the cause, races a user's own edit in the main checkout and rewrites uncommitted work. Choice 1 (80%): one rule in builder_confine reaches the hook, a stored command's guard and a settings write at once, and it stops the write instead of cleaning up after it.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanes.py, CHANGELOG.md, plugin/lib/sampo/lanes.py, plugin/lib/sampo/cli.py, plugin/tests/test_cost.py; past FIXes T-10048, T-10254, T-6441, T-6668, T-6677.
## Execution prompt
## Steps
1. [ ] Write red tests in plugin/tests/test_hooks.py named test_lane_session_edit_main_*: a real git worktree lane with a brief carrying lane_branch and no builder meta; assert builder_confine(p, act, '') is (lane, main) and the PreToolUse hook denies an Edit of <main>/MASTER.md and allows <lane>/MASTER.md; also the two unconfined cases (main session, visiting agent-<id>); run sampo task prove for the red
2. [x] Edit core.builder_confine (core.py) so a non-visiting lane session with a lane brief gets the (lane, main) pair, and keep hooks._guard_ctx's _visiting rule and the drive-brief branch unchanged; check settings.py:657 and cli.py:1743 callers pass the brief so they confine too
3. [ ] Run python3 plugin/tests/run.py test_hooks test_guard test_pilotsig test_callcards for regressions, then sampo check --affected; add a CHANGELOG line  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_hooks -k lane_session_edit_main` → ✗ exit 1 · run.py: no test matches test_hooks with -k lane_session_edit_main [ran] [world c30dcdb9a4] (2026-12-03T18:29:18Z)
- (ac 2) `python3 plugin/tests/run.py test_hooks -k lane_session_edit_main` → ✗ exit 1 · run.py: no test matches test_hooks with -k lane_session_edit_main [ran] [world c30dcdb9a4] (2026-12-03T18:29:18Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k lane_session_edit_main` → ✗ exit 1 · run.py: no test matches test_hooks with -k lane_session_edit_main [ran] [world c30dcdb9a4] (2026-12-03T18:29:42Z)
- (ac 2) `python3 plugin/tests/run.py test_hooks -k lane_session_edit_main` → ✗ exit 1 · run.py: no test matches test_hooks with -k lane_session_edit_main [ran] [world c30dcdb9a4] (2026-12-03T18:29:42Z)
- (ac 1) `nice -n 15 python3 plugin/tests/run.py test_hooks -k lane_session_edit_main` → ✗ exit 1 · Ran 3 tests in 10.5s (1 jobs, 16 at a time; slowest: LaneSessionEditMain 2s; cpu 7.0 s) / FAILED (1 classes: test_hooks.LaneSessionEditMain) [ran] [tree 136accf52899] [world c30dcdb9a4] (2026-12-03T18:46:35Z)
- (ac 2) `nice -n 15 python3 plugin/tests/run.py test_hooks -k lane_session_edit_main` → ✗ exit 1 · Ran 3 tests in 10.5s (1 jobs, 16 at a time; slowest: LaneSessionEditMain 2s; cpu 7.0 s) / FAILED (1 classes: test_hooks.LaneSessionEditMain) [ran] [tree 136accf52899] [world c30dcdb9a4] (2026-12-03T18:46:35Z)
- (ac 1) `nice -n 15 python3 plugin/tests/run.py test_hooks -k lane_session_edit_main` → exit 0 · Ran 3 tests in 7.8s (1 jobs, 16 at a time; slowest: LaneSessionEditMain 5s; cpu 3.2 s) / OK [ran] [tree b1b54c4506dd] [world c30dcdb9a4] (2026-12-03T18:46:54Z)
- (ac 2) `nice -n 15 python3 plugin/tests/run.py test_hooks -k lane_session_edit_main` → exit 0 · Ran 3 tests in 7.8s (1 jobs, 16 at a time; slowest: LaneSessionEditMain 5s; cpu 3.2 s) / OK [ran] [tree b1b54c4506dd] [world c30dcdb9a4] (2026-12-03T18:46:54Z)
- (step 2) `nice -n 15 python3 plugin/tests/run.py test_hooks -k lane_session_edit_main` → exit 0 · Ran 3 tests in 7.8s (1 jobs, 16 at a time; slowest: LaneSessionEditMain 5s; cpu 3.2 s) / OK [ran] [tree b1b54c4506dd] [world c30dcdb9a4] (2026-12-03T18:46:54Z)
- (audit intent) `builder self-review at tip ad0759ff55; lead check: trunk merged, criteria and repo-shape re-run in the lane` → ran nice -n 15 test_hooks -k lane_session_edit_main in the lane: 3 tests OK; the diff matches the brief: builder_confine returns (lane, main) for a non-visiting lane session whose brief names the lane [tree 60771fbb6da6] (2026-12-03T19:34:31Z)
- (audit adversary) `builder self-review at tip ad0759ff55; lead check: trunk merged, criteria and repo-shape re-run in the lane` → adversary: read the core.py builder_confine diff; it only widens confine (never loosens), keyed on brief meta lane/lane_branch and p.lane set; no secfindings section; _visiting and main-session cases stay unconfined (tested) [tree 60771fbb6da6] (2026-12-03T19:34:32Z)
- (audit edge) `builder self-review at tip ad0759ff55; lead check: trunk merged, criteria and repo-shape re-run in the lane` → edge: main session (p.lane None) and a visiting agent-<id> worktree return None, covered by the 3 LaneSessionEditMain tests, OK [tree 60771fbb6da6] (2026-12-03T19:34:32Z)
## Log
- 2026-12-02T13:38:42Z created
- 2026-12-02T15:29:12Z set scope=['plugin/lib/sampo/train.py', 'plugin/lib/sampo/lanes.py', 'plugin/tests/test_train.py']
- 2026-12-03T18:28:44Z set scope=['plugin/lib/sampo/core.py', 'plugin/lib/sampo/hooks.py', 'plugin/tests/test_hooks.py'], tier=M
- 2026-12-03T18:29:58Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-10042.builder.md
- 2026-12-03T18:45:08Z focused
- 2026-12-03T18:45:08Z predicted from its closes: 57 min, 1 attempt(s)
- 2026-12-03T18:45:24Z focused
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6675 [FIX M, active, 9 steps] Batch: The Ward resolves a relative path writt…; Ward: a builder in another project's la…; FIX: the coordinator can't m…
- T-4349 [FEATURE M, active, 4 steps] FEATURE: sampo lane sync ID [--onto BRANCH]: a finished lane that conflicts with main…
- T-8299 [PERFORMANCE M, done, 7 steps] Batch: PERF: a lane's audits are voided by a m…; Hidden automations: every chore Sampo d…; A task closed inside its lan… — lesson: …
- decision 2026-11-27: T-7148: the land's guard_refused (core) was a self-change row on one recorded ps command that reads /proc/<pid>/fd/1; its verdict is state-direct wh…
- the similar finished task took 7 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_breaker.py, plugin/tests/test_builder_wide_check.py, plugin/tests/test_close_one_view.py, plugin/tests/test_close_own_change.py, plugin/test…
## Preflight
Changed in scope since this was planned (2026-12-02): plugin/lib/sampo/core.py, plugin/lib/sampo/hooks.py, plugin/tests/test_hooks.py; re-ground the plan against them before editing
