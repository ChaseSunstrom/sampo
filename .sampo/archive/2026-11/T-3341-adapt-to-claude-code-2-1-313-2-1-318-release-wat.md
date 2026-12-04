---
id: T-3341
type: FEATURE
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/doctor.py, plugin/tests/test_doctor.py, plugin/agents/fm-builder.md]
depends_on: []
source: discovered
created: 2026-11-06T05:09:24Z
updated: 2026-11-09T09:53:41Z
base: 16fb5f3a3ce3c588094b6ce924932ca46014ba38
base_tree: 62202a2f16e4bd04fb71741f9597f0421c8407da
predict_minutes: 2
predict_attempts: 1
plan0_at: 2026-11-06T06:19:42Z
plan0_scope: [plugin/lib/sampo/doctor.py, plugin/tests/test_doctor.py, plugin/agents/fm-builder.md]
builder_returned: 2026-11-06T06:47:45Z
lane_stop: merged 2026-11-08T19:25:19Z
lane_verified: 5498b806bdcfd9aa9d7b962af305ed84ec201f01
verified: ok
unproven: [docs, meaning, typed]
---
# Claude Code 2.1.311-2.1.318 adaptation: doctor gate for SubagentStop firing once per subagent (2.1.311; older versions overcount budget rows), and fm-builder.md pins effort: high like every other agent (2.1.316-317 effort routing), with a test that every agent names effort
## Raw request
> Adapt to Claude Code 2.1.313-2.1.318 (release watch 2026-11-06): doctor's CC_FEATURES (doctor.py:1099) stops at 2.1.312. Add: pooled group budgets and CLAUDE_CODE_SUBAGENT_EFFORT (2.1.316) set per lane class (builder, reviewer, scout) and shown by doctor; a doctor warning when hook fan-out passes the 24-concurrent-hooks cap (2.1.312); ingest the claude_code.safety_event OTel event (2.1.307) into the guard's audit stats; gate the subagent worktree lifetime fix (2.1.311) for lanes. Source: https://raw.githubusercontent.com/anthropics/claude-code/main/CHANGELOG.md
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] check_cc_features((2,1,310)) warns naming SubagentStop and (2,1,318) passes; every plugin/agents/*.md names effort: — verify with `python3 plugin/tests/run.py test_doctor`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] two failing tests
2. [x] CC_FEATURES row and the builder's effort line
## Resume here
## Docs impact
none: the diff changed doctor.py, plugin/agents/fm-builder.md and tests.
## Verification evidence
- (step 2) `python3 plugin/tests/run.py test_doctor` → exit 0 · Ran 116 tests in 261.8s (44 jobs, 16 at a time; slowest: ViewsRepair 6s, Timing 4s, LockProbe 3s) / OK (ran] (tree bd56b52649db] (world 2f1906870a] (2026-11-06T06:26:25Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_agents test_audit test_builder test_claims test_claude test_debug test_diagnosis test_docs test_doctor test_export test_foresight test_handoff test_judgment test_lanes test_left_out test_lib_hostile test_models test_onwrite test_rename_scan test_roles test_session test_session_fixes test_site_sections test_supply_delta && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → ✗ exit 124 (timed out after 846.259s) · timed out after 846.259s (ran] (tree bd56b52649db] (world 2f1906870a] (2026-11-06T06:40:39Z)
- (audit self) `read the merged diff (5498b806b): doctor's CC_FEATURES gains the 2.1.311 SubagentStop row (adopted when a hooks json names SubagentStop), fm-builder.md pins effort: high like every other agent, and a test reads each agent's frontmatter for an effort line` → no issues: a data row and a frontmatter line; the test reads frontmatter only (31480fc1e), so a body mention can't satisfy it [tree 07c5735bbe23] (2026-11-09T09:34:44Z)
- (ac 1) `python3 plugin/tests/run.py test_doctor` → exit 0 · Ran 68 tests in 149.3s (20 jobs, 16 at a time; slowest: ViewsRepair 7s, LockProbe 5s, Timing 4s; cpu 30.7 s); 126 more green in the cache / OK [ran] [tree 0a50e2348aff] [world 3c28630d6b] (2026-11-09T09:53:06Z)
- (step 1) `python3 plugin/tests/run.py test_doctor` → exit 0 · Ran 68 tests in 149.3s (20 jobs, 16 at a time; slowest: ViewsRepair 7s, LockProbe 5s, Timing 4s; cpu 30.7 s); 126 more green in the cache / OK [ran] [tree 0a50e2348aff] [world 3c28630d6b] (2026-11-09T09:53:06Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 31480fc1e)` → as recorded before the merge, after lane tip 31480fc1e [tree 0a50e2348aff] (2026-11-09T09:53:06Z)
## Log
- 2026-11-06T05:09:24Z created
- 2026-11-06T05:52:52Z planned from capture
- 2026-11-06T06:19:40Z focused
- 2026-11-06T06:19:42Z predicted from its closes: 2 min, 1 attempt(s)
- 2026-11-06T06:42:35Z moot: 24-hook cap (prompt/agent hooks only; Sampo has none), safety_event (CC stopped sending it in 2.1.312), pooled group budgets (gateway admin only). CLAUDE_CODE_SUBAGENT_EFFORT and worktree-lifetime gate stay in T-3384.
- 2026-11-06T06:42:40Z focused
- 2026-11-08T19:25:19Z merged worktree-agent-ae02f38ec38d05dfc in merge train
- 2026-11-08T19:55:51Z verified: the full suite is green on 5498b806b, which contains 5498b806b
- 2026-11-09T09:53:31Z done
- 2026-11-09T09:53:36Z committed 4a91dfff5 (1 file)
- 2026-11-09T09:53:41Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ae02f38ec38d05dfc
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3297 [PERFORMANCE L, done, 4 steps] PERF part 1: one slot pool for every test run on the machine, a fork server for the tests' fm calls, a perf bench, and a builder ce…
- T-0785 [FEATURE S, done, 2 steps] fm doctor names the Foreman features the installed Claude Code is too old for — lesson: a probe for a setting must look where Foreman w…
- research claude-code-capabilities: Method.** I read the README, the plugins/ and examples/ directory listings, the docs overview, and the CHANGELOG (about 1.06M characte…
- decision 2026-11-05: [costly] T-3219: the standing core yes now passes self-change gate holds made only of footprint, verb-count or hook-speed rows, per the user's 'I sa…
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx, plugin/tests/test_agents.py, plugin/tests/test_audit.py, plugin/tests/test_builder.py, plugin/tests/test_claims.py, plugin/tests/test_claude.py, plugin/test…
## Preflight
Changed in scope since this was planned (2026-11-06): plugin/agents/fm-builder.md, plugin/lib/sampo/doctor.py, plugin/tests/test_doctor.py; re-ground the plan against them before editing
## Close fields
CHANGELOG: sampo doctor now warns when the installed Claude Code is older than 2.1.311, which counts a subagent stop more than once and overcounts budget rows, and the fm-builder agent pins effort: high like every other agent. (T-3341)
TITLE: Doctor warns on old SubagentStop; fm-builder pins effort (T-3341)
DOCS: none: the diff changed doctor.py, plugin/agents/fm-builder.md and tests.
## Files touched
- plugin/tests/test_doctor.py
- plugin/lib/sampo/doctor.py
- plugin/agents/fm-builder.md
