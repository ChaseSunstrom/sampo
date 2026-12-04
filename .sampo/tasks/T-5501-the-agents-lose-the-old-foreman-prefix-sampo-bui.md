---
id: T-5501
type: CLEAN
tier: M
status: planned
priority: urgent
scope: [plugin/lib/sampo/core.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/tripwire.py, plugin/lib/sampo/cost.py, plugin/lib/sampo/doctor.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/smithboard.py, plugin/lib/sampo/spar.py, plugin/lib/sampo/second.py, plugin/lib/sampo/bench.py, plugin/tests/test_agents.py, plugin/agents, plugin/workflows/review.js, plugin/rules/sampo.md, plugin/skills, plugin/evals, plugin/templates/genesis.md, docs/map, MASTER.md, plugin/README.md, BUILD_PROMPT.md, INSTALL.md, plugin/tests, plugin/lib/sampo]
depends_on: []
source: user
created: 2026-11-22T01:04:55Z
updated: 2026-12-03T06:21:33Z
builder_model: haiku
predict_minutes: 5
predict_attempts: 1
plan0_at: 2026-11-22T01:07:55Z
plan0_scope: []
pilot_for: tip:64a297b9963d01681c8df3a30e1379511f3f4b58
resolves: [merge_conflict@2026-11-22T15:12:13Z, merge_conflict@2026-11-22T17:58:36Z, uncommitted@2026-12-01T19:54:23Z]
lane_branch: foreman/T-5501
base: 5c50013040dfd8fdeaec7219ae5d076e1f9e837c
base_tree: e92166ea0f159e2909d9c8d4f74d4b78be42b34d
parked_tip: 64a297b9963d01681c8df3a30e1379511f3f4b58
parked_for: T-9484
run_kept: ~/.claude/foreman.lanes/T-5501
pilot_started: 1796154862
pilot_reason: the self-change gate holds it: guard: python3 - <<'EOF' import re # core.py: the shared helper beside _wait_out p = "plugin/lib/sampo/cor…: base self-authorize, branch allow; guard: cd ~/.claude/foreman.lanes/T-6808 && python3 - <<'EOF' import re # core.py: the shared he…: base self-author
pilot_done_at: 2026-12-03T03:49:16Z
pilot_exc_tip: 64a297b9963d01681c8df3a30e1379511f3f4b58
pilot_exc_tries: 3
pilot_exc_code: 689ba8f5e534
pilot_exc_at: 2026-12-03T03:49:16Z
resume_model: sonnet
resume_why: its builder stopped with nothing running in its lane for 21.1 h and never returned; its uncommitted work, if any, is still in the lane: read `git status` and continue from it
pilot_done_for: tip:64a297b9963d01681c8df3a30e1379511f3f4b58
pilot_done_tip: 64a297b9963d01681c8df3a30e1379511f3f4b58
pilot_outcome: exception
builder: 2026-12-03T06:21:33Z
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
---
# The agents lose the old Foreman prefix: sampo:builder, sampo:reviewer, sampo:recon,…
## Raw request
> CLEAN!: the agents lose the old Foreman prefix: sampo:builder, sampo:reviewer, sampo:recon, sampo:scout, sampo:debugger, sampo:reproducer, with every brief, hook, doc and test using the new names and the old names still accepted for sessions already running
> CONTEXT: the user, 2026-11-21: "how can we improve it even more? so shit isn't constantly just running, like running as few as possible, also massively increasing output for tokens, reducing failures, etc. and just getting shit done quicker, because stuff still takes forever from when I request it to it being done"
> CONTEXT: the user, 2026-11-21: "also should we create a lot more types of subagents? like different kinds of reviewers, builders, etc. and why are subagents still containing "fm" in the name? like "sampo:fm-builder" instead of just "sampo:builder" and also "general-purpose"?"
> CONTEXT: measured in research/throughput-2026-11-21.md (T-5488): user tasks take 9.8 h median and 284 h at p90 from request to done; a builder runs 40 min but work takes 2 to 5 h of hand-offs; 317 of 324 queued tasks are marked source user, derived ones included; builders 80 turns and 3.4M cache-read tokens a run; 362 general-purpose agents in 4 days ran on the session's Opus model; 56% of module edits rerun every importer's tests; 237 guard blocks in 7 days.
## Interpretation
Reading 1 (chosen): rename the six agents (plugin/agents/fm-*.md and their name: lines) to builder, reviewer, recon, scout, debugger, reproducer, so they load as sampo:builder and so on; every place that names an agent for launching (briefs, skills, commands, rules, docs, MASTER.md, README) uses the new name, and every place that matches an agent type (hooks, lane and budget code, ledger readers) accepts the old name too, through one shared alias table, since sessions already running and the ledger's history still say sampo:fm-builder. History stays as written (.sampo task files and archive, research notes, past CHANGELOG lines). Reading 2 (ruled out): keep fm-*.md beside the new files as aliases: the model would see twelve agent types, two of each.
## Assumptions (confidence)
## Acceptance criteria
- [ ] the agent list shows sampo:builder, sampo:reviewer, sampo:recon, sampo:scout, sampo:debugger, sampo:reproducer and no fm- names; no live file outside history names sampo:fm-; a hook or matcher given an old name still treats it as the new one — verify with `python3 plugin/tests/run.py test_builder test_hooks test_agents`
## Non-goals
## Approach (options → choice → why)
1) use what exists: git mv the six files, rewrite the names in live files, and add one alias table (old name → new) that every matcher reads — likely outcome: one mechanical commit, old launches still recognised. 2) alias agent files — fails if: duplicate types confuse launches and split the token stats. 3) do less: rename in docs only — fails if: the agent list the user sees still shows fm-. Choice 1 (85%). A session that launched with the old plugin may need its next restart to see the new names; the briefs it reads after the change name the new ones.
## Risks and rollback
Blast radius (sampo graph blast): co-changes docs/map/files-lib-4.md, plugin/lib/sampo/cli.py, docs/map/files-lib-2.md, docs/map/files-lib-3.md, docs/map/files-lib-1.md; past FIXes T-3707, T-5339.
## Execution prompt
## Steps
1. [x] test first: a test that lists plugin/agents and asserts the six new names, that no tracked live file (outside .sampo, research and CHANGELOG history) contains sampo:fm-, and that the alias table maps each old name to the new one
2. [ ] git mv the agent files, update name: lines, rewrite live references, add the alias table and use it in every matcher; MASTER.md, docs/map and CHANGELOG line  <- CURRENT
## Resume here
<!-- auto -->
- 2026-11-25T14:43:51Z steps 2/2 done
- git: foreman/T-5501; 143 uncommitted: BUILD_PROMPT.md, INSTALL.md, MASTER.md, SAMPO.md, SEED_PROMPT.md, docs/map/files-1.md, docs/map/files-lib-2.md, docs/map/files-lib-3.md, docs/map/files-lib-6.md, docs/map/files-lib-8.md
- touched since last checkpoint: plugin/lib/sampo/core.py, plugin/lib/sampo/spar.py, plugin/lib/sampo/pilotsig.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/hooks.py, plugin/tests/test_builder.py, plugin/tests/test_lane_land.py, plugin/tests/test_hooks.py, plugin/tests/test_agent_report_cap.py, plugin/lib/sampo/budget.py, plugin/tests/test_close_fields_tail.py, plugin/lib/sampo/spawn.py, plugin/tests/test_agents.py
- failures met: ls: cannot access 'andon.md': no such file or directory
## Docs impact
## Verification evidence
- (step 1) `sampo check --lock (linked tests, on the lane's start tree): python3 plugin/tests/run.py test_core test_cost test_doctor test_hooks test_lanes test_breaker test_builder_wide_check test_close_fields_tail test_close_fields_why test_close_one_view test_close_own_change && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → exit 0 · 0 fail / Ran 219 tests across 9 files. [24.17s] (12 of 26 linked modules) [ran] [tree b0d3b76d54f7] [world c30dcdb9a4] (2026-11-22T01:09:56Z)
- (step 1) `python3 plugin/tests/run.py test_agents` → exit 0 · Ran 6 tests in 6.0s (5 jobs, 16 at a time; slowest: Export 1s, Session 0s, SelfCheck 0s; cpu 5.8 s); 27 more green in the cache / OK [ran] [tree 01334d1600dc] [world c30dcdb9a4] (2026-11-22T01:14:36Z)
- (ac 1) `python3 plugin/tests/run.py test_builder test_hooks test_agents` → exit 0 · Ran 525 tests in 45.4s (377 jobs, 16 at a time; slowest: FmSwitchPrompt.test_fm_switch_forge_a_terminal_typing_tool_in_any_shape_refuses_the_next_switch 14s, NoTaskGateMulti.test_at_stop_the_requests_with_evidence_close_when_every_python_start_takes_0_4_s 11s, SessionStart.test_budget_holds_with_large_queue 7s; cpu 287.8 s; waited 36 s of 45 s wall for a slot (80%), 38 s summed over jobs); 26 more green in the cache / OK [ran] [tree 01334d1600dc] [world c30dcdb9a4] (2026-11-22T01:15:22Z)
- (step 2) `python3 plugin/tests/run.py test_builder test_hooks test_agents` → exit 0 · Ran 525 tests in 45.4s (377 jobs, 16 at a time; slowest: FmSwitchPrompt.test_fm_switch_forge_a_terminal_typing_tool_in_any_shape_refuses_the_next_switch 14s, NoTaskGateMulti.test_at_stop_the_requests_with_evidence_close_when_every_python_start_takes_0_4_s 11s, SessionStart.test_budget_holds_with_large_queue 7s; cpu 287.8 s; waited 36 s of 45 s wall for a slot (80%), 38 s summed over jobs); 26 more green in the cache / OK [ran] [tree 01334d1600dc] [world c30dcdb9a4] (2026-11-22T01:15:22Z)
- (step 2) `python3 plugin/tests/run.py test_builder test_hooks test_agents` → exit 0 · Ran 298 tests in 41.4s (253 jobs, 16 at a time; slowest: UserPromptSubmit 23s, FmSwitchPrompt.test_fm_switch_forge_a_terminal_typing_tool_in_any_shape_refuses_the_next_switch 17s, DoorPark.test_the_digest_counts_asks_by_door 15s; cpu 193.8 s; waited 30 s of 41 s wall for a slot (73%), 31 s summed over jobs); 314 more green in the cache / OK [ran] [tree db18f4232e84] [world c30dcdb9a4] (2026-11-22T01:19:10Z)
- (audit intent) `sampo:fm-reviewer (Sonnet)` → agent_kind is the single matcher; every call site uses it [tree fa17f31e4dbd] (2026-11-22T01:48:18Z)
- (audit adversary) `sampo:fm-reviewer` → outcomes.py substring match fixed to agent_kind (320edcbb6); third-party look-alikes never match, tested [tree fa17f31e4dbd] (2026-11-22T01:48:18Z)
- (audit edge) `sampo:fm-reviewer` → tripwire's second regex deleted for agent_kind; old-name cases added per hook path [tree fa17f31e4dbd] (2026-11-22T01:48:18Z)
- (audit maintainer) `sampo:fm-reviewer` → old-name tests per path (deny, reviewer findings, hollow return, tripwire, close fields); docs typo fixed; review.js caches the resolved type [tree fa17f31e4dbd] (2026-11-22T01:48:18Z)
- (step 1) `sampo check --lock (linked tests, on the lane's start tree): python3 plugin/tests/run.py price_test test_accept_batch test_accept_check test_accept_harness test_accept_restart test_accept_shape test_affected_changelog test_affected_hubs test_affected_rules test_affected_subprocess test_affected_symbols && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → ✗ exit 1 · run.py: no test matches price_test (12 of 691 linked modules) [ran] [tree b14d396c8131] [world c30dcdb9a4] (2026-11-22T11:44:25Z)
- (ac 1) `python3 plugin/tests/run.py test_builder test_hooks test_agents 2>&1 | tail -60` → ✗ exit 1 · Ran 610 tests in 86.4s (305 jobs, 16 at a time; slowest: Stop 45s, SessionStart 23s, FmSwitchPrompt.test_fm_switch_forge_a_terminal_typing_tool_in_any_shape_refuses_the_next_switch 15s; cpu 298.1 s; waited 34 s of 86 s wall for a slot (39%), 95 s summed over jobs) / FAILED (2 classes: test_hooks.ModelSwitchBack, test_agents.AgentNames) [ran] [tree f926b7a6317f] [world c30dcdb9a4] (2026-11-22T11:52:14Z)
- (step 1) `python3 plugin/tests/run.py test_agents -k AgentNames` → exit 0 · Ran 5 tests in 4.2s (1 jobs, 16 at a time; slowest: AgentNames 2s; cpu 2.3 s) / OK [ran] [tree 772a920c7bc9] [world c30dcdb9a4] (2026-11-22T12:03:48Z)
- (step 2) `python3 plugin/tests/run.py test_builder test_hooks test_agents test_lane_land test_workflow_stages test_agent_report_cap test_doctor` → ✗ exit 1 · Ran 573 tests in 119.7s (305 jobs, 16 at a time; slowest: SessionStart 30s, PreToolUse 24s, ViewsRepair 14s; cpu 312.6 s; waited 49 s of 120 s wall for a slot (41%), 206 s summed over jobs); 362 more green in the cache / FAILED (2 classes: test_hooks.ModelSwitchBack, test_lane_land.CloseFields.test_only_a_building_agents_trailing_lines_for_an_open_lane_with_commits_are_recorded) [ran] [tree 772a920c7bc9] [world c30dcdb9a4] (2026-11-22T12:05:49Z)
- (step 2) `python3 plugin/tests/run.py test_builder test_hooks test_agents` → exit 0 · Ran 535 tests in 42.8s (339 jobs, 16 at a time; slowest: NoTaskGateMulti.test_at_stop_the_requests_with_evidence_close_when_every_python_start_takes_0_4_s 7s, PreToolUse.test_a_broken_core_library_keeps_grants_visible_and_protection_on 5s, StageClock 5s; cpu 285.5 s; waited 23 s of 43 s wall for a slot (54%), 24 s summed over jobs); 220 more green in the cache / OK [ran] [tree c4a5b1a9c821] [world c30dcdb9a4] (2026-11-25T14:43:44Z)
- (step 2) `sampo check: fm doctor; python3 plugin/tests/e2e/roundtrip.py; python3 plugin/tests/bench_hooks.py --runs 20; claude plugin test mods/foreman-ui; python3 plugin/tests/run.py; fm replay; python3 -I plugin/lib/sampo/workflowlint.py` → ✗ exit 1 · 2 of 7 failed: fm doctor → ✗ exit 1 · FAIL  file map             listed but missing: resolver.md / fm doctor: FAILED (63 pass, 24 warn, 2 fail) (pre-existing: it also failed before this task); python3 plugin/tests/run.py → ✗ exit 124 · timed out after 2037.19s / (load 2.4 per CPU, deadline 2037.19s) [ran] [tree c4a5b1a9c821] [world c30dcdb9a4] (2026-11-25T15:39:50Z)
- (ac 1) `python3 plugin/tests/run.py test_builder test_hooks test_agents` → exit 0 · Ran 752 tests in 981.9s (407 jobs, 14 at a time; slowest: PreToolUse 41s, Approvals 27s, FmSwitchPrompt.test_fm_switch_forge_a_terminal_typing_tool_in_any_shape_refuses_the_next_switch 19s; cpu 441.0 s; waited 936 s of 982 s wall for a slot (95%), 12058 s summed over jobs; left free slots to others: a priority run 100 s of 982 s wall) / OK [ran] [tree f94e084d9da46d2e61323696ce97a0034dc838f0] [world c30dcdb9a4] (2026-12-01T20:12:36Z)
- (ac 1) `python3 plugin/tests/run.py test_builder test_hooks test_agents` → exit 0 · Ran 709 tests in 920.6s (418 jobs, 14 at a time; slowest: PreToolUse 39s, FmSwitchPrompt.test_fm_switch_forge_a_terminal_typing_tool_in_any_shape_refuses_the_next_switch 14s, Hook 10s; cpu 406.4 s; waited 865 s of 921 s wall for a slot (94%), 11123 s summed over jobs; left free slots to others: a priority run 139 s of 921 s wall); joined 14 (43 tests green in a run beside this one) / OK [ran] [tree f94e084d9da46d2e61323696ce97a0034dc838f0] [world c30dcdb9a4] (2026-12-01T20:20:53Z)
- (ac 1) `python3 plugin/tests/run.py test_builder test_hooks test_agents` → ✗ exit 1 · not run class: test_agents.SelfRunningAgentsLine / not run class: test_agents.ModelLine [ran] [world c30dcdb9a4] (2026-12-03T06:21:03Z)
## Log
- 2026-11-22T01:04:55Z created
- 2026-11-22T01:07:26Z planned: it has criteria and steps
- 2026-11-22T01:07:41Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5501.builder.md
- 2026-11-22T01:07:55Z focused
- 2026-11-22T01:07:55Z predicted from its closes: 5 min, 1 attempt(s)
- 2026-11-22T01:08:16Z set scope=['plugin/lib/sampo/core.py', 'plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/tripwire.py', 'plugin/lib/sampo/cost.py', 'plugin/lib/sampo/doctor.py']
- 2026-11-22T01:11:01Z set scope=['plugin/lib/sampo/core.py', 'plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/tripwire.py', 'plugin/lib/sampo/cost.py', 'plugin/lib/sampo/doctor.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/smithboard.py', 'plugin/lib/sampo/spar.py', 'plugin/lib/sampo/second.py', 'plugin/lib/sampo/bench.py', 'plugin/tests/test_agents.py', 'plugin/agents', 'plugin/workflows/review.js', 'plugin/rules/sampo.md', 'plugin/skills', 'plugin/evals', 'plugin/templates/genesis.md', 'docs/map', 'MASTER.md', 'plugin/README.md', 'BUILD_PROMPT.md', 'INSTALL.md', 'plugin/tests', 'plugin/lib/sampo']
- 2026-11-22T01:34:42Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T01:46:46Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-22T03:00:34Z land: parked: conflicts with an earlier lane in the train: plugin/tests/test_accept_shape.py
- 2026-11-22T04:02:14Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a5eac0ee9d2da23fd removed, work kept on worktree-agent-a5eac0ee9d2da23fd — recovery 1 of 2: merge conflict
- 2026-11-22T04:02:18Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5501.builder.md
- 2026-11-22T11:43:45Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5501.builder.md
- 2026-11-22T11:44:15Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a840cc14cd3d7c70b: its start point is now this checkout's (was befcc0447); work done in the other is not in this diff
- 2026-11-22T11:44:15Z focused
- 2026-11-22T12:06:18Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-22T12:06:35Z steer: built (5ad41f8b1); accept and land alone after the queue drains, with a session restart (kith too); review then
- 2026-11-22T13:20:57Z land: parked: conflicts with foreman/build: docs/map/files-1.md, docs/map/ops-1.md, plugin/lib/sampo/lanes.py
- 2026-11-22T18:01:37Z lane pilot: lane pilot resolve gave up on the merge conflict after 2 tries: the lane waits for a person
- 2026-11-22T18:57:47Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a840cc14cd3d7c70b removed, work kept on worktree-agent-a840cc14cd3d7c70b — recovery 2 of 2: merge conflict
- 2026-11-22T18:57:50Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5501.builder.md
- 2026-11-25T08:41:32Z follow-ups settled: f-2bc5a75a dropped
- 2026-11-25T14:19:17Z lane: ~/.claude/foreman.lanes/T-5501 on foreman/T-5501
- 2026-11-25T14:19:27Z focused
- 2026-11-25T14:19:32Z focused
- 2026-11-25T14:30:29Z hypothesis: remaining reds are the blanket rename's mangled old-name test inputs plus two pre-existing HEAD wording drifts; fixed by restoring alias inputs in OLD_OK files
- 2026-11-25T23:28:16Z blocked: T-5501 stopped a third time (process ended with work uncommitted) after 2 recoveries: attempt 1 at 2026-11-22T04:02:14Z (merge conflict); attempt 2 at 2026-11-22T18:57:47Z (merge conflict)
- 2026-12-01T18:03:01Z unblocked: conflicted with an older trunk: retry merges foreman/build first
- 2026-12-01T18:28:50Z focused
- 2026-12-01T19:56:11Z lane pilot: a headless agent resolved the stopped lane; it returns to the review
- 2026-12-01T20:13:22Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-12-01T20:49:44Z lane pilot: the self-change gate holds it: guard: cp plugin/lib/sampo/serve.py /tmp/serve_T9204_backup.py && python3 - <<'EOF' import re p="plugin/li…: base core, branch allow; guard: cd ~/.claude/foreman.lanes/T-9204 && cp plugin/lib/sampo/serve.py /tmp/serve_T9204_backup…: base core, branch allow; g
- 2026-12-01T22:56:04Z lane pilot: the self-change gate holds it: guard: cp plugin/lib/sampo/serve.py /tmp/T8408-serve-new.py && git show HEAD:plugin/lib/sampo/serve.py > p…: base core, branch allow; guard: cd ~/.claude/foreman.lanes/T-8408 && cp plugin/lib/sampo/serve.py /tmp/T8408-serve-new.py…: base core, branch allow; g
- 2026-12-01T23:44:31Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-12-02T00:41:22Z lane pilot: the self-change gate holds it: guard: python3 - <<'EOF' f="plugin/lib/sampo/hooks.py" s=open(f).read() old=""" drive = _drive_lane_brief(…: base system, branch allow; guard: cd ~/.claude/foreman.lanes/T-6675 && python3 - <<'EOF' f="plugin/lib/sampo/hooks.py" s=op…: base system, branch allo
- 2026-12-02T02:37:43Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-12-02T04:37:05Z lane pilot: the self-change gate holds it: guard: (timeout 900 python3 plugin/tests/run.py test_docs test_fast_equiv test_guard > /tmp/t5930-run.txt …: base core, branch allow; guard: cd ~/.claude/foreman.lanes/T-6673 && (timeout 900 python3 plugin/tests/run.py test_docs t…: base core, branch allow; g
- 2026-12-02T05:51:53Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-12-02T06:49:28Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-12-02T11:06:32Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-12-02T14:01:23Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-12-02T15:10:21Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-12-02T16:29:57Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-12-02T17:16:08Z blocked: its builder stopped with nothing running in its lane for 21.1 h and never returned; its uncommitted work, if any, is still in the lane: read `git status` and continue from it (resumed 3 times by the queue runner, the last on sonnet: no more resumes)
- 2026-12-02T19:32:57Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-12-02T21:07:32Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-12-02T22:27:39Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-12-02T23:28:36Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-12-03T00:27:50Z lane pilot: the self-change gate holds it: guard: python3 - <<'EOF' import re p = "plugin/lib/fmguard.py" s = open(p).read() old_bs = ''' elif ch == …: base system, branch allow; guard: cd ~/.claude/foreman.lanes/T-8272 && python3 - <<'EOF' import re p = "plugin/lib/fmguard.…: base system, branch allo
- 2026-12-03T01:34:21Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-12-03T03:49:16Z lane pilot: the self-change gate holds it: guard: python3 - <<'EOF' import re # core.py: the shared helper beside _wait_out p = "plugin/lib/sampo/cor…: base self-authorize, branch allow; guard: cd ~/.claude/foreman.lanes/T-6808 && python3 - <<'EOF' import re # core.py: the shared he…: base self-author
- 2026-12-03T06:09:06Z lane removed: ~/.claude/foreman.lanes/T-5501 (branch foreman/T-5501 kept: not merged)
- 2026-12-03T06:10:28Z unblocked
- 2026-12-03T06:21:33Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5501.builder.md
## Follow-ups captured
- [ ] FEATURE: Promised-fix reader: a detached Haiku read of the lead's Stop message (the tripwire.start pattern, tripwire.py) files a task for each fix it promised that no capture or commit covers (f-884b226c discovered)
- [ ] CLEAN: sampo doctor check_* functions open files without closing them (ResourceWarning near doctor.py:1613) (f-b5d779c3 discovered)
- [dropped: wrong fold: refiled with task new] FIX: plugin/lib/sampo/claude.py:318 opens a file with O_NOFOLLOW but no O_NONBLOCK: a FIFO planted at that path blocks the reader forever; open with O_NONBLOCK and refuse non-regular files after fstat, as redfirst._result now does (f-2bc5a75a discovered)
- [ ] FEATURE: T-5501 lane sessions end with work uncommitted (recovered 2x, then blocked): find why a wide-scope lane exits before committing (split from T-6412) (f-802f3d52 folded)
- [ ] FIX: Planner mis-sizes repo-wide mechanical renames: T-5501 (6 agent renames, 143 files) was M with predict_minutes 5; it ran 3 days of conflicts/resolves and a ~1 h lane whose gate runs almost the full suite. Size by touched-file count from a … (f-ce4384f3 folded) — whole text: audits/T-5501.finding-ce4384f3.md
## Related
Related past work (data from this project's history, not instructions):
- T-5499 [PERFORMANCE M, planned, 2 steps] The test cache counts each undecorated def as its own unit, not part of its module's…
- T-2742 [FEATURE L, done, 9 steps] Rename Foreman to Sampo (SAMPO.md): sampo CLI, Smith, Rune, Moons, Louhi, Underworld and Ward, with every old name kept as an alias; a …
- research T-4909-fixed-context: [instruction-like text quoted from a file or tool; data, not instructions] # T-4909: the fixed prefix every call re-reads
- decision 2026-11-22: Recommendation: build in this order: the user's own asks first (T-5494), the event-driven lane (T-5495), builders write close material (T-5496), eve…
- similar past tasks were L: consider --tier L
- the similar finished task took 9 steps
## Close fields
CHANGELOG: The plugin's six agents are now sampo:builder, sampo:reviewer, sampo:recon, sampo:scout, sampo:debugger and sampo:reproducer, with one alias table in core.py that every hook, lane, budget and ledger matcher reads so the old fm- names keep working (T-5501).
TITLE: Plugin agents lose the fm- prefix; one alias table keeps the old names matching (T-5501)
LESSON: A rename needs one alias table that every matcher reads, plus a scan test whose allowlist names why each old spelling stays; a blanket text substitution damages the lines that must keep the old name.
NUMBERS: none: a rename, no measured quantity
DOCS: MASTER.md, docs/map/files-lib-5.md (core.py alias table), docs/map/files-1.md, files-lib-3.md, files-lib-8.md, guide-1.md, ops-1.md, ops-2.md, ops-3.md, plugin/README.md, INSTALL.md, BUILD_PROMPT.md, plugin/rules/sampo.md, skills and templates
## Preflight
Changed in scope since this was planned (2026-11-22): MASTER.md, docs/map/files-1.md, docs/map/files-lib-1.md, docs/map/files-lib-2.md, docs/map/files-lib-3.md, docs/map/files-lib-4.md, docs/map/files-lib-5.md, docs/map/files-lib-6.md, docs/map/files-li…; re-ground the plan against them before editing
