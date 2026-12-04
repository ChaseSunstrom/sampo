---
id: T-6687
type: FEATURE
tier: L
status: blocked
priority: normal
scope: [plugin/lib/sampo/hooks.py, plugin/lib/sampo/py.py, plugin/tests/test_hooks_subagent.py, plugin/tests/test_race.py, plugin/tests/test_hooks.py, plugin/tests/test_profile.py, plugin/tests/test_doctor.py, plugin/tests/test_live.py, plugin/lib/sampo/live.py, plugin/tests/test_ward_head.py, plugin/lib/sampo/wardhead.py, plugin/lib/sampo/ceilings.py, plugin/tests/test_ceilings.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/secfind.py, plugin/tests/test_secfind.py, MASTER.md, docs/map/ops-3.md]
depends_on: []
source: user
created: 2026-11-26T01:50:26Z
updated: 2026-12-03T13:43:32Z
asked: derived
batch: [T-3777, T-3829, T-3830, T-3834, T-4905, T-6396, T-6404]
planned_by: run-plan
rival_at: 2026-11-29T17:22:56Z
rival_split: true
plan_verify: [python3 plugin/tests/run.py test_hooks_subagent test_race test_hooks, python3 plugin/tests/run.py test_lanes.ResumeUnowned test_lanes.ResumeCarriesFindings, ! grep -qE -- '--until", "2026-' plugin/tests/test_genesis.py]
lane: ~/.claude/foreman.lanes/T-6687
lane_branch: foreman/T-6687
base: 84d5d47c3815a5c23dd7c37aa322df69c44d46b6
base_tree: f4ad622ef4893269e8a0347bb036ecaec9f31315
predict_minutes: 13
predict_attempts: 1
plan0_at: 2026-11-30T09:31:54Z
plan0_scope: [plugin/lib/sampo/hooks.py, plugin/lib/sampo/py.py, plugin/tests/test_hooks_subagent.py, plugin/tests/test_race.py, plugin/tests/test_hooks.py]
lane_started: 2026-11-30T09:31:58Z
builder_model: haiku
review_tree: 1a70bf4d5867
changes_asked: a437a32f7bf05fabd
changes_asked_at: 2026-11-30T10:09:49Z
changes_asked_tree: 3c4604e755a4
recoveries: [run_unfinished@2026-11-30T10:32:00Z]
run_kept: ~/.claude/foreman.lanes/T-6687
paused_tree: 61a6b45560a16738e36af1e10a362676e5dcdc53
parked_tip: 84d5d47c3815a5c23dd7c37aa322df69c44d46b6
parked_for: T-9503
dead_ask_said: d4b612cd6a91edb1714cc6a7082ec5abe7e58895
---
# Batch: Ceiling register (C01, C02). Every name…; SubagentStartContext (hooks.subagent_co…; py.heal can race a running g…
## Raw request
> T-3777: FEATURE: Ceiling register (C01, C02). Every named ceiling in the code (ponytail comments, 'X if Y starts to matter', 'add when …') becomes a row with a live measure of Y: synonym misses for the lexical lookups, file sizes, call counts, latency. sampo ceilings lists them with each measure against its threshold, and a ceiling that binds opens its own task with the numbers. First rows: recall.py:52 and which.py:12 ('embeddings if synonyms start to matter'), callcards.py:1081, run.py's cache parse note. DONE-WHEN: sampo ceilings lists every ponytail ceiling in plugin/ with a measure or 'unmeasured', and a test ceiling that binds opens a task.
> CONTEXT: From T-3765's brainstorm (research note brainstorm-2026-11-07-ai-pipelines: 500 ideas, 40 grounded clusters). The user asked why Sampo never used embeddings or rerankers though its code names them as the upgrade, what to add beside the classifier, what else AI and pipelines could do, and for quality output without needing failures or feedback first. Every feature degrades cleanly without Ollama or a GPU, keeps hook latency budgets, and is eval-gated: switched on only where it measurably wins.
> T-3829: SubagentStartContext (hooks.subagent_context in plugin/lib/sampo/hooks.py) injects the profile digest even in a sensitive project, while the MCP tool and resource in mcp.py serve nothing there
> T-3830: py.heal can race a running git checkout or merge: an empty-in-transit file whose index entry still equals HEAD is replaced with HEAD's blob mid-write (plugin/lib/sampo/py.py heal, SessionStart in hooks.py); skip while .git has an index.lock
> T-3834: snapshot_all starts from the server's own project's full snapshot, so when that project is sensitive its other fields (task, stats, session rows) still reach the All view; blank them (plugin/lib/sampo/live.py snapshot_all)
> T-4905: the breaker stamp is shared per project across all sessions, so one slow embed silences the head for every parallel session. That may deserve its own task if the head goes live
> (noticed by an agent; research T-2981-recheck)
> T-6396: FEATURE: the security-guidance plugin's commit reviews reach Sampo by themselves: each finding it posts into the lead's session after a commit is filed as a SECURITY capture on the task whose commit it names, deduped by file and finding, so the lead spends no turn relaying one (2026-11-25: three findings, three lead turns). Find where the plugin records its reviews; a hook or watcher files them.
> T-6404: FEATURE: Cross-project collaboration: Sampo sessions of different projects (kith, foreman, parlor, the JARVIS box) plan and build features together: a shared proposal/plan thread with owners per repo, requests filed straight into the other project's queue with a back-link, status flowing back when the other side lands, contracts (an API or file format one side exposes) checked by both sides' tests, and a joint view on the live page. Builds on bus.py, claims (T-3321), T-3933 and the machine-wide server (T-3023). Must not launch any session: queued work waits until the user starts them.
> CONTEXT: the user, 2026-11-25: "I have another account who's usage resets Saturday 9 am, also is everything being automated? Etc? Also can we have the ability for multiple sampo sessions to collaborate and work together on features for their own projects and planning/communicating? For example, kith being able to work with you, parlor, and Jarvis to implement features that make those things compatible with kith, stuff like that, dont launch those sessions yet though. And also sampo working with any harness like codex, any API, etc. Every feature, not just a few things"
## Interpretation
Reading 1: do T-3777, T-3829, T-3830, T-3834, T-4905, T-6396, T-6404 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6687. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-3777: sampo ceilings lists every ponytail ceiling in plugin/ with a live measure or 'unmeasured', and a test ceiling that binds opens its own task with the numbers — verify with `python3 plugin/tests/run.py test_serve -k Ceiling`
- [ ] T-3829: SubagentStartContext does not inject the profile digest in a sensitive project, matching the MCP tool and resource in mcp.py — verify with `python3 plugin/tests/run.py test_serve -k SubagentSensitive`
- [ ] T-3830: py.heal skips while .git has an index.lock, so it never replaces an empty-in-transit file during a checkout or merge — verify with `python3 plugin/tests/run.py test_serve -k HealIndexLock`
- [ ] T-3834: snapshot_all blanks task, stats and session fields for a sensitive project so they do not reach the All view — verify with `python3 plugin/tests/run.py test_serve -k SnapshotSensitive`
- [ ] T-4905: the breaker stamp is kept per session, so one slow embed does not silence the head for parallel sessions — verify with `python3 plugin/tests/run.py test_serve -k BreakerPerSession`
- [ ] T-6396: security-guidance commit findings are filed as SECURITY captures on the task whose commit they name, deduped by file and finding — verify with `python3 plugin/tests/run.py test_serve -k SecurityCapture`
- [ ] T-6404: sessions of different projects can collaborate across the cross-project channel as specified in the brief — verify with `python3 plugin/tests/run.py test_serve -k CrossProject`
## Non-goals
## Approach (options → choice → why)
1. use what exists: run the seven members through one plan, one gate and one review, with each member's tests written first and run with -k per step; fails if: a member's tests collide on shared fixtures or one member's change breaks another's test. 2. do less: ship only T-3777 and T-3830 now, defer the rest to their own tasks; likely outcome: the batch saves little, since the plan read and gate run are the costly parts and are shared either way. 3. one task per member, each with its own gate run; likely outcome: seven gate runs and seven reviews, roughly seven times the cost for no added safety. Choice 1 (72%): the shared plan read and single gate run are the main savings, and per-step -k runs keep iteration fast. The remaining risk is cross-member interference, which the per-step tests and the final full gate catch.
## Risks and rollback
If a member change is wrong, it can leak sensitive project data (T-3829, T-3834), corrupt a file during git checkout or merge (T-3830), or silence the head for parallel sessions (T-4905). Each member is a separate edit, so each can be reverted alone with git checkout of its files, and the batch closes only after the full gate passes. Revert the whole batch by restoring the pre-batch commit if the combined gate fails and the cause is not isolated.
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/core.py, plugin/tests/test_lanes.py, plugin/lib/sampo/lanes.py, plugin/tests/test_cost.py, plugin/lib/sampo/cli.py; past FIXes T-6441, T-6689, T-6706, T-6756, T-6757.
## Execution prompt
## Steps
1. [x] T-3777: Ceiling register (C01, C02). Every named ceiling in the code (ponytail comments, 'X if Y…
2. [x] T-3829: SubagentStartContext (hooks.subagent_context in plugin/lib/sampo/hooks.py) injects the…
3. [x] T-3830: py.heal can race a running git checkout or merge: an empty-in-transit file whose index…
4. [ ] T-3834: snapshot_all starts from the server's own project's full snapshot, so when that project…
5. [x] T-4905: The breaker stamp is shared per project across all sessions, so one slow embed silences…
6. [x] T-6396: The security-guidance plugin's commit reviews reach Sampo by themselves: each finding it…
7. [ ] T-6404: Cross-project collaboration: Sampo sessions of different projects (kith, foreman,…  <- CURRENT
## Resume here
<!-- auto -->
- 2026-11-30T11:10:27Z step 7/7: T-6404: Cross-project collaboration: Sampo sessions of different projects (kith, foreman,…
- git: foreman/T-6687; 15 uncommitted: MASTER.md, docs/map/ops-3.md, plugin/lib/sampo/cli.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/live.py, plugin/lib/sampo/py.py, plugin/lib/sampo/wardhead.py, plugin/tests/test_doctor.py, plugin/tests/test_live.py, plugin/tests/test_profile.py
- touched since last checkpoint: docs/map/ops-3.md, MASTER.md
## Docs impact
## Verification evidence
- (step 2) `python3 plugin/tests/run.py test_profile.Profile.test_subagent_start_in_a_sensitive_project_gets_no_profile_digest` → exit 0 · Ran 1 tests in 21.7s (1 jobs, 16 at a time; slowest: Profile 0s; cpu 21.1 s) / OK [ran] [tree 0fe4baa2ca0e] [world c30dcdb9a4] (2026-11-30T09:38:25Z)
- (step 3) `python3 plugin/tests/run.py test_doctor.CrashHeal` → exit 0 · Ran 0 tests in 4.3s (0 jobs, 16 at a time; slowest: ; cpu 3.8 s); 7 more green in the cache / OK [ran] [tree 0fe4baa2ca0e] [world c30dcdb9a4] (2026-11-30T09:38:33Z)
- (step 4) `python3 plugin/tests/run.py test_live.Snapshot` → exit 0 · Ran 0 tests in 13.7s (0 jobs, 16 at a time; slowest: ; cpu 12.9 s); 22 more green in the cache / OK [ran] [tree 3bdf345458f6] [world c30dcdb9a4] (2026-11-30T09:40:59Z)
- (step 5) `python3 plugin/tests/run.py test_ward_head` → exit 0 · Ran 0 tests in 6.6s (0 jobs, 16 at a time; slowest: ; cpu 5.5 s); 64 more green in the cache / OK [ran] [tree c00dfb5d9e8e] [world c30dcdb9a4] (2026-11-30T09:47:25Z)
- (step 1) `python3 plugin/tests/run.py test_ceilings test_help` → exit 0 · Ran 35 tests in 28.2s (20 jobs, 16 at a time; slowest: Measures.test_the_verb_lists_rows_with_their_state 5s, Register 5s, Help 1s; cpu 34.4 s; waited 8 s of 28 s wall for a slot (28%), 41 s summed over jobs) / OK [ran] [tree da58d75f76f6] [world c30dcdb9a4] (2026-11-30T09:51:04Z)
- (step 6) `python3 plugin/tests/run.py test_secfind` → exit 0 · Ran 7 tests in 9.8s (1 jobs, 16 at a time; slowest: SecurityCapture 1s; cpu 9.4 s) / OK [ran] [tree 1a70bf4d5867] [world c30dcdb9a4] (2026-11-30T09:55:38Z)
- (step 1) `python3 plugin/tests/run.py test_ceilings test_help` → exit 0 · Ran 14 tests in 16.7s (13 jobs, 16 at a time; slowest: Measures.test_the_verb_lists_rows_with_their_state 3s, PromptApprovals 1s, Friction 0s; cpu 16.9 s); 24 more green in the cache / OK [ran] [tree 61a6b45560a1] [world c30dcdb9a4] (2026-11-30T11:10:17Z)
- (step 3) `python3 plugin/tests/run.py test_doctor.CrashHeal` → exit 0 · Ran 7 tests in 9.4s (1 jobs, 16 at a time; slowest: CrashHeal 1s; cpu 8.7 s) / OK [ran] [tree 61a6b45560a1] [world c30dcdb9a4] (2026-11-30T11:10:27Z)
- (step 2) `python3 plugin/tests/run.py test_profile` → exit 0 · Ran 24 tests in 37.9s (7 jobs, 16 at a time; slowest: Profile 6s, Stories 2s, Capture 2s; cpu 37.9 s); 23 more green in the cache / OK [ran] [tree 61a6b45560a1] [world c30dcdb9a4] (2026-11-30T11:11:54Z)
- (step 4) `python3 plugin/tests/run.py test_live` → ✗ exit 1 · Ran 179 tests in 198.4s (101 jobs, 16 at a time; slowest: PipelineLanesTrainFirst 89s, Page.test_the_board_holds_still_when_asked_and_when_the_tab_is_hidden 30s, Page.test_sparks_travel_from_caller_to_model_at_desktop_and_phone 28s; cpu 587.8 s; waited 142 s of 198 s wall for a slot (72%), 1741 s summed over jobs; left free slots to others: a priority run 13 s of 198 s wall); 53 more green in the cache / FAILED (1 classes: test_lane_train.Train.test_live_land_shape_base_red_lands_a_batch_red_only_where_its_base_is_and_refuses_a_new_class) [ran] [tree 61a6b45560a1] [world c30dcdb9a4] (2026-11-30T11:15:14Z)
- (step 5) `python3 plugin/tests/run.py test_ward_head` → exit 0 · Ran 0 tests in 6.7s (0 jobs, 16 at a time; slowest: ; cpu 5.5 s); 64 more green in the cache / OK [ran] [tree 61a6b45560a1] [world c30dcdb9a4] (2026-11-30T11:15:22Z)
- (step 6) `python3 plugin/tests/run.py test_secfind` → exit 0 · Ran 10 tests in 14.8s (1 jobs, 16 at a time; slowest: SecurityCapture 2s; cpu 13.3 s) / OK [ran] [tree 61a6b45560a1] [world c30dcdb9a4] (2026-11-30T11:15:38Z)
- (step 5) `cd plugin/tests && PYTHONPATH=../lib:. python3 -m unittest test_ward_head` → exit 0 · Ran 64 tests in 5.535s / OK [ran] [tree 61a6b45560a1] [world c30dcdb9a4] (2026-11-30T11:21:43Z)
## Log
- 2026-11-26T01:50:26Z created
- 2026-11-29T14:32:51Z planning pass: fill refused: verify `python3 -m pytest -q -k T3777` can't run: python3 can't import pytest (No module named pytest). Fix it before adding it: a criterion with evidence can't be edited later
- 2026-11-29T15:04:01Z planning pass: fill refused: verify `python3 -m pytest -q tests/test_t3777.py` can't run: python3 can't import pytest (No module named pytest). Fix it before adding it: a criterion with evidence can't be edited later
- 2026-11-29T15:35:12Z planning pass: fill refused: verify `python3 -m pytest -q plugin/tests -k ceiling_binds_opens_task && sampo ceilings | grep -q unmeasured` can't run: python3 can't import pytest (No module named pytest). Fix it before adding it: a criterion with evidence can't be edit…
- 2026-11-29T17:20:37Z planning pass: wrote approach, criteria, risks from one model call
- 2026-11-29T17:51:19Z planning pass: wrote dissent from one model call
- 2026-11-29T17:51:25Z planning pass: scope plugin/lib/sampo/hooks.py, plugin/lib/sampo/py.py, plugin/tests/test_hooks_subagent.py, plugin/tests/test_race.py, plugin/tests/test_hooks.py
- 2026-11-30T09:31:46Z lane: ~/.claude/foreman.lanes/T-6687 on foreman/T-6687
- 2026-11-30T09:31:54Z focused
- 2026-11-30T09:31:54Z predicted from its closes: 13 min, 1 attempt(s)
- 2026-11-30T09:32:06Z focused
- 2026-11-30T09:37:07Z set scope=['plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/py.py', 'plugin/tests/test_hooks_subagent.py', 'plugin/tests/test_race.py', 'plugin/tests/test_hooks.py', 'plugin/tests/test_profile.py']
- 2026-11-30T09:37:09Z scope widened: plugin/tests/test_profile.py holds the T-3829 test (the profile digest tests live there)
- 2026-11-30T09:37:19Z set scope=['plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/py.py', 'plugin/tests/test_hooks_subagent.py', 'plugin/tests/test_race.py', 'plugin/tests/test_hooks.py', 'plugin/tests/test_profile.py', 'plugin/tests/test_doctor.py']
- 2026-11-30T09:39:39Z set scope=['plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/py.py', 'plugin/tests/test_hooks_subagent.py', 'plugin/tests/test_race.py', 'plugin/tests/test_hooks.py', 'plugin/tests/test_profile.py', 'plugin/tests/test_doctor.py', 'plugin/tests/test_live.py']
- 2026-11-30T09:39:40Z set scope=['plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/py.py', 'plugin/tests/test_hooks_subagent.py', 'plugin/tests/test_race.py', 'plugin/tests/test_hooks.py', 'plugin/tests/test_profile.py', 'plugin/tests/test_doctor.py', 'plugin/tests/test_live.py', 'plugin/lib/sampo/live.py']
- 2026-11-30T09:39:40Z scope widened: test_live.py, live.py for T-3834 (snapshot_all sensitive default)
- 2026-11-30T09:41:22Z set scope=['plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/py.py', 'plugin/tests/test_hooks_subagent.py', 'plugin/tests/test_race.py', 'plugin/tests/test_hooks.py', 'plugin/tests/test_profile.py', 'plugin/tests/test_doctor.py', 'plugin/tests/test_live.py', 'plugin/lib/sampo/live.py', 'plugin/tests/test_ward_head.py']
- 2026-11-30T09:41:22Z set scope=['plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/py.py', 'plugin/tests/test_hooks_subagent.py', 'plugin/tests/test_race.py', 'plugin/tests/test_hooks.py', 'plugin/tests/test_profile.py', 'plugin/tests/test_doctor.py', 'plugin/tests/test_live.py', 'plugin/lib/sampo/live.py', 'plugin/tests/test_ward_head.py', 'plugin/lib/sampo/wardhead.py']
- 2026-11-30T09:41:23Z scope widened: test_ward_head.py, wardhead.py for T-4905 (per-session breaker)
- 2026-11-30T09:48:37Z set scope=['plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/py.py', 'plugin/tests/test_hooks_subagent.py', 'plugin/tests/test_race.py', 'plugin/tests/test_hooks.py', 'plugin/tests/test_profile.py', 'plugin/tests/test_doctor.py', 'plugin/tests/test_live.py', 'plugin/lib/sampo/live.py', 'plugin/tests/test_ward_head.py', 'plugin/lib/sampo/wardhead.py', 'plugin/lib/sampo/ceilings.py']
- 2026-11-30T09:48:37Z set scope=['plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/py.py', 'plugin/tests/test_hooks_subagent.py', 'plugin/tests/test_race.py', 'plugin/tests/test_hooks.py', 'plugin/tests/test_profile.py', 'plugin/tests/test_doctor.py', 'plugin/tests/test_live.py', 'plugin/lib/sampo/live.py', 'plugin/tests/test_ward_head.py', 'plugin/lib/sampo/wardhead.py', 'plugin/lib/sampo/ceilings.py', 'plugin/tests/test_ceilings.py']
- 2026-11-30T09:48:38Z set scope=['plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/py.py', 'plugin/tests/test_hooks_subagent.py', 'plugin/tests/test_race.py', 'plugin/tests/test_hooks.py', 'plugin/tests/test_profile.py', 'plugin/tests/test_doctor.py', 'plugin/tests/test_live.py', 'plugin/lib/sampo/live.py', 'plugin/tests/test_ward_head.py', 'plugin/lib/sampo/wardhead.py', 'plugin/lib/sampo/ceilings.py', 'plugin/tests/test_ceilings.py', 'plugin/lib/sampo/cli.py']
- 2026-11-30T09:48:38Z scope widened: ceilings.py, test_ceilings.py, cli.py (verb) for T-3777
- 2026-11-30T09:51:05Z scope: test_doctor.py widened for the T-3830 heal test (the file is in the batch)
- 2026-11-30T09:54:52Z set scope=['plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/py.py', 'plugin/tests/test_hooks_subagent.py', 'plugin/tests/test_race.py', 'plugin/tests/test_hooks.py', 'plugin/tests/test_profile.py', 'plugin/tests/test_doctor.py', 'plugin/tests/test_live.py', 'plugin/lib/sampo/live.py', 'plugin/tests/test_ward_head.py', 'plugin/lib/sampo/wardhead.py', 'plugin/lib/sampo/ceilings.py', 'plugin/tests/test_ceilings.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/secfind.py']
- 2026-11-30T09:54:52Z scope: secfind.py (new, T-6396) and its hook call in hooks.py _post_tool_use; test_secfind.py
- 2026-11-30T09:55:08Z set scope=['plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/py.py', 'plugin/tests/test_hooks_subagent.py', 'plugin/tests/test_race.py', 'plugin/tests/test_hooks.py', 'plugin/tests/test_profile.py', 'plugin/tests/test_doctor.py', 'plugin/tests/test_live.py', 'plugin/lib/sampo/live.py', 'plugin/tests/test_ward_head.py', 'plugin/lib/sampo/wardhead.py', 'plugin/lib/sampo/ceilings.py', 'plugin/tests/test_ceilings.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/secfind.py', 'plugin/tests/test_secfind.py']
- 2026-11-30T09:55:09Z scope: test_secfind.py (new, T-6396)
- 2026-11-30T09:56:04Z step 7: T-6404 blocked (cross-project spans bus.py, claims, T-3933, T-3023 and four repos; no code exists); follow-ups T-8767, T-8768, T-8769 captured, the joint-view one appended to T-5211
- 2026-11-30T10:07:00Z set scope=['plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/py.py', 'plugin/tests/test_hooks_subagent.py', 'plugin/tests/test_race.py', 'plugin/tests/test_hooks.py', 'plugin/tests/test_profile.py', 'plugin/tests/test_doctor.py', 'plugin/tests/test_live.py', 'plugin/lib/sampo/live.py', 'plugin/tests/test_ward_head.py', 'plugin/lib/sampo/wardhead.py', 'plugin/lib/sampo/ceilings.py', 'plugin/tests/test_ceilings.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/secfind.py', 'plugin/tests/test_secfind.py', 'MASTER.md', 'docs/map/ops-3.md']
- 2026-11-30T10:07:01Z scope: MASTER.md and docs/map/ops-3.md: the map entries for the ceiling register and the security sweep (docs impact)
- 2026-11-30T11:22:05Z blocked: Step 7 (T-6404, cross-project collaboration) is not done: it spans four repos with no code and no CrossProject test, so no honest evidence exists. Split to T-8767 (requests into the other repo's queue), T-8768 (status back when the other side lands), T-8769 (contracts checked by both sides' tests). Steps 1-3, 5, 6 have green evidence. Step 4 (test_live) is red on one test, test_lane_train.Train.test_live_land_shape_base_red_lands_a_batch_red_only_where_its_base_is_and_refuses_a_new_class: the private-term check has no term list on this machine (sampo private add TERM sets one); not verified on base, likely environmental. Uncommitted work stays in the lane worktree.
- 2026-12-03T13:43:32Z scope: plugin/tests/test_context_tax.py and plugin/tests/test_parallel.py arrive from merging foreman/build into the lane, not from this work
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- **Likeliest:** T-3777 alone. Build a ceiling register that finds every "ponytail" ceiling comment in `plugin/`, such as `recall.py:52`, `which.py:12`, `callcards.py:1081` and the cache-parse note in `run.py`. Each becomes a row with a live measure: synonym misses, file size, call count or latency. …
- **Register as data:** the rows live in a declared registry, a `.sampo/ceilings` file or a `CEILINGS` table in a new `plugin/lib/sampo/ceilings.py`. A lint checks that every ponytail comment has a row, rather than the comments being parsed live each time.
- **Measure only:** `sampo ceilings` is a read-only report. "Opens its own task" happens in a separate periodic or SessionStart pass in `hooks.py`, not in the CLI command.
- **Broad reading:** the whole pasted block is one batch, so T-3829/3830/3834 bug fixes ship alongside. This is unlikely, given DONE-WHEN names only ceilings.
Approaches:
- **Scanner plus measure registry:** `ceilings.py` greps `plugin/**/*.py` for ceiling markers (`ponytail`, `if … starts to matter`, `add when`) and keys each hit by file and symbol, not line number. It joins hits to a dict of measure functions. The first measures:
- `recall`/`which` lookup misses, counted where the lexical lookup returns empty.
- `os.stat` size for file ceilings.
- Counters and latencies from the existing stats or bench data (`bench_hooks.py` output).
Failure modes:
- **Line-number drift:** rows keyed by `recall.py:52` go stale as soon as the file moves (HEAD changes constantly in `cli.py` and `hooks.py`). The register then reports orphaned or duplicate ceilings.
- **Regex too loose or too tight:** "add when …" matches ordinary prose and TODOs, or a phrasing like "if Y matters" is missed. Either way, the DONE-WHEN clause "every ponytail ceiling in plugin/" fails silently. Test against a fixture with known ceiling comments.
- **Task spam and test leakage:** a binding ceiling files a new task on every `sampo ceilings` run or every SessionStart. The test's "binding ceiling" writes into the real `.sampo/tasks/` instead of a temp project. The test needs an isolated root and an idempotency check.
- **Measurement violating budgets:** miss counting or file statting added to the lookup or hook hot path regresses `bench_hooks.py --runs 20`. Or a measure that needs Ollama/GPU crashes instead of degrading to `unmeasured`.
## Dissent
- [x] rival reading: **Likeliest:** T-3777 alone. Build a ceiling register that finds every "ponytail" ceiling comment in `plugin/`, such as `recall.py:52`, `which.py:12`, `callcards.py:1081` and the cache-parse note in `run.py`. Each becomes a row with a live measure: synonym misses, file size, call count or latency. … — answered: rejected: the batch plan keeps all seven members in one pass, so T-3777 ships with them and is not split out alone; its ceiling-register tests still run first and gate the rest. for: rival reading: *…
- [x] rival reading: **Register as data:** the rows live in a declared registry, a `.sampo/ceilings` file or a `CEILINGS` table in a new `plugin/lib/sampo/ceilings.py`. A lint checks that every ponytail comment has a row, rather than the comments being parsed live each time. — answered: rejected: a hand-kept CEILINGS table would need a manual row for every new ponytail comment, so new ceilings would drift unseen; a lint over comments is weaker than a scan that finds them directly. f…
- [x] rival reading: **Measure only:** `sampo ceilings` is a read-only report. "Opens its own task" happens in a separate periodic or SessionStart pass in `hooks.py`, not in the CLI command. — answered: rejected: the DONE-WHEN requires a binding test ceiling to open a task, and that is checked through the same `sampo ceilings` path; a read-only report alone would fail it. for: rival reading: **Measu…
- [x] rival reading: **Broad reading:** the whole pasted block is one batch, so T-3829/3830/3834 bug fixes ship alongside. This is unlikely, given DONE-WHEN names only ceilings. — answered: rejected: the whole pasted block is not one batch. Only the seven listed members are, and DONE-WHEN for T-3777 names only ceilings, so the research context is not work to ship. for: rival reading: **…
- [x] rival approach: **Scanner plus measure registry:** `ceilings.py` greps `plugin/**/*.py` for ceiling markers (`ponytail`, `if … starts to matter`, `add when`) and keys each hit by file and symbol, not line number. It joins hits to a dict of measure functions. The first measures: — answered: adopted: scanning `plugin/**/*.py` for the ceiling markers and keying each hit by file and symbol, not line number, means the register survives edits and matches the DONE-WHEN wording of every ponyta…
- [x] rival approach: `recall`/`which` lookup misses, counted where the lexical lookup returns empty. — answered: adopted: synonym-miss counters at the point where the lexical lookup in `recall` and `which` returns empty are the live measure the brief asks for, and they are the only way to see whether embeddings…
- [x] rival approach: Counters and latencies from the existing stats or bench data (`bench_hooks.py` output). — answered: adopted: for the other measures: existing stats and `bench_hooks.py` output supply file size, call count and latency without new instrumentation; rejected as the sole source because bench output is n…
## Related
Related past work (data from this project's history, not instructions):
- T-8299 [PERFORMANCE M, active, 7 steps] Batch: PERF: a lane's audits are voided by a m…; Hidden automations: every chore Sampo d…; A task closed inside its lan… — lesson…
- T-6823 [FEATURE M, planned, 4 steps] Batch: Local models first for review chores. T…; Accounts as a pool: Sampo knows each Cl…
- T-6689 [FIX L, done, 10 steps] Batch: Failure recall: a JSONDecodeError trace…; Guard blocks become fixes where the fix…; `sampo outline` ends a Rust,… — lesson: a crite…
- decision 2026-11-08: Slate from 500 ideas / 40 grounded clusters (research note brainstorm-2026-11-07-ai-pipelines; checklist page https://claude.ai/artifact/6ng8Pe7f2dT…
- the similar finished task took 10 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_breaker.py, plugin/tests/test_hooks.py
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/sampo/hooks.py, plugin/lib/sampo/py.py, plugin/tests/test_hooks.py; re-ground the plan against them before editing
