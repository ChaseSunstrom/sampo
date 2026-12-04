---
id: T-5838
type: FEATURE
tier: M
status: done
priority: urgent
scope: [plugin/lib/sampo/serve.py, plugin/lib/sampo/cost.py, plugin/tests/test_cost.py, docs/map/, MASTER.md]
depends_on: [T-5835, T-5837]
source: user
created: 2026-11-22T11:55:12Z
updated: 2026-11-27T00:07:45Z
asked: derived
rival_at: 2026-11-22T12:34:46Z
rival_split: true
builder_model: haiku
predict_minutes: 58
predict_attempts: 1
plan0_at: 2026-11-22T12:36:17Z
plan0_scope: [plugin/lib/sampo/serve.py, plugin/lib/sampo/cost.py, plugin/tests/test_cost.py, docs/map/, MASTER.md]
pilot_for: tip:6df487a90fcc34fc2ce0f69ef43daeabbc45f4e6
lane_stop_tip: 9f63dc4002def13149ce7c2e71543c33a1197484
recoveries: [red_after_merge@2026-11-22T13:37:07Z, merge_conflict@2026-11-22T18:58:52Z]
resolves: [merge_conflict@2026-11-22T16:14:47Z, merge_conflict@2026-11-22T18:11:21Z]
resolve_reported: cap
base: a4a30d4fc833689f1d9447cf2262347a4aa4ad01
base_tree: 8c60edbbec4525c56098e35ddbb92b19ca705f00
review_tree: 73585d1c7076
changes_asked: ac792eebed102383f
changes_asked_at: 2026-11-25T16:34:43Z
changes_asked_tree: 30d98315f93b
reviewed_tip: 6df487a90fcc34fc2ce0f69ef43daeabbc45f4e6
ptier: normal
ptier_why: claimed M; 4 files; 191 changed lines; no linked test for plugin/lib/sampo/cost.py, plugin/lib/sampo/serve.py
accepted_tip: 6df487a90fcc34fc2ce0f69ef43daeabbc45f4e6
accepted_at: 1795737200.2
pilot_outcome: accepted
pilot_done_for: tip:6df487a90fcc34fc2ce0f69ef43daeabbc45f4e6
pilot_done_tip: 6df487a90fcc34fc2ce0f69ef43daeabbc45f4e6
pilot_done_at: 2026-11-26T23:53:20Z
lane_stop: merged 2026-11-27T00:06:35Z
verified: strong
unproven: [docs]
---
# Headless builders and sampo cost --agents read the spawn table (part 3 of T-5768)
## Raw request
> Headless builders and sampo cost --agents read the spawn table (part 3 of T-5768)
## Interpretation
Reading 1: the table is read by every spawn path in this repo that builds an argv without a model: serve._claude_cmd (sampo run, night and the draft path) takes the table's builder model when the tier route gave none, and sampo cost --agents shows model counts and filled counts per type from the spawn:TYPE rows. Reading 2: also rewrite every claude -p builder (ideas, research, session, kalevala, bench). Chosen: Reading 1, because those others already pass an explicit --model by design, so the table would change nothing there; sampo code's own launcher lives outside this repo, and Workflow stages keep T-5680's caps.
## Assumptions (confidence)
- serve._claude_cmd is the one argv with a model-less path: it passes --model only when the tier route gave one (serve.py:502), while ideas.child_cmd, auditrun._argv and research take an explicit model (85%)
- The spawn:TYPE spend rows part 2 writes (feature spawn:TYPE, runs 1, detail model=M filled=0|1) are the sink cost --agents reads; cost._agents already folds subagent:TYPE token rows by bare type name, so the merge keys on that name (80%)
- A headless builder run counts as a spawn of type fm-builder for the table, although it is not an Agent tool call (75%)
- test_cost.py can build a scratch project and call serve._claude_cmd directly, as test_parallel.py does (70%)
## Acceptance criteria
- [x] serve._claude_cmd (the argv behind sampo run, night and the draft path) names the spawn table's builder model when the tier route gave none, keeps a routed model, and SAMPO_SPAWN_TABLE=off leaves the argv as before — verify with `python3 plugin/tests/run.py test_cost -k spawn_headless`
- [x] sampo cost --agents shows, per agent type, tokens (as today), spawns per model and how many the table filled, read from the spawn:TYPE spend rows the hook and the headless path write — verify with `python3 plugin/tests/run.py test_cost -k spawn_models`
## Non-goals
## Approach (options → choice → why)
1) use what exists: serve's own tier routing (models.get(b.tier)) alone. Outcome: no code. Fails because a tier with no route (draft.py passes an empty map) runs on the session default, and nothing shows the model by type. 2) do less: show only tokens by type, which cost --agents already does. Outcome: zero code. Fails because it shows neither which model ran nor how many spawns the table filled, which is the number the user asked for. 3) read the table in _claude_cmd and show model and filled counts per type in cost --agents. Outcome: headless builders get a cheap default and the cost view proves it. Fails if the spawn rows are not there yet, so this child depends on part 2. Choice 3 (80%): small, built on part 1's table and part 2's rows.
## Risks and rollback
A model-less headless run now gets sonnet, cheaper than the session's Opus; an operator who wanted the session model passes --model or sets SAMPO_SPAWN_TABLE=off. cost --agents grows by about one line per type. Rollback: SAMPO_SPAWN_TABLE=off, or git revert.
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/cli.py, docs/map/files-lib-4.md, docs/map/ops-2.md, docs/map/files-lib-2.md, docs/map/files-lib-3.md; past FIXes T-3707, T-5339, T-5470, T-5472.
## Execution prompt
## Steps
1. [x] Write red tests in plugin/tests/test_cost.py (spawn_headless, spawn_models): _claude_cmd with models={} gets the table's model, a routed model stands, the off switch; spawn:fm-scout and spawn:fm-builder spend rows plus subagent: token rows render as one line per type with model counts and filled count
2. [x] serve._claude_cmd: take spawn.model_for('fm-builder') only when the route gave no model, and write the same spawn:TYPE row (detail model=M filled=1) the hook writes; cost._agents: merge the spawn: rows into each type's line
3. [x] Add the docs/map lines and the MASTER.md counts and numbers; run test_cost, test_parallel and test_docs
## Resume here
<!-- auto -->
- 2026-11-25T16:28:34Z steps 3/3 done
- git: foreman/T-5838; 4 uncommitted: docs/map/files-lib-8.md, plugin/lib/sampo/cost.py, plugin/lib/sampo/serve.py, plugin/tests/test_cost.py
- touched since last checkpoint: plugin/lib/sampo/cost.py, plugin/tests/test_cost.py
## Docs impact
docs/map/files-lib-8.md
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_cost -k spawn_headless` → ✗ exit 1 · Ran 3 tests in 2.4s (1 jobs, 16 at a time; slowest: SpawnTable 0s; cpu 1.2 s) / FAILED (1 classes: test_cost.SpawnTable) [ran] [tree e2805aa8f995] [world c30dcdb9a4] (2026-11-22T12:37:57Z)
- (step 1) `python3 plugin/tests/run.py test_cost -k spawn_headless -k spawn_models` → exit 0 · Ran 6 tests in 2.3s (1 jobs, 16 at a time; slowest: SpawnTable 1s; cpu 1.4 s) / OK [ran] [tree e20af6c3ac01] [world c30dcdb9a4] (2026-11-22T12:38:52Z)
- (ac 1) `python3 plugin/tests/run.py test_cost -k spawn_headless` → exit 0 · Ran 3 tests in 2.4s (1 jobs, 16 at a time; slowest: SpawnTable 0s; cpu 1.2 s) / OK [ran] [tree e20af6c3ac01] [world c30dcdb9a4] (2026-11-22T12:38:55Z)
- (ac 2) `python3 plugin/tests/run.py test_cost -k spawn_models` → exit 0 · Ran 3 tests in 1.8s (1 jobs, 16 at a time; slowest: SpawnTable 0s; cpu 1.3 s) / OK [ran] [tree e20af6c3ac01] [world c30dcdb9a4] (2026-11-22T12:38:58Z)
- (step 2) `python3 plugin/tests/run.py test_cost test_outbound test_spawn` → exit 0 · Ran 18 tests in 38.2s (8 jobs, 16 at a time; slowest: SampoSpelling 1s, RoundF 0s, Speed 0s; cpu 27.4 s); 95 more green in the cache / OK [ran] [tree ec53764bc700] [world c30dcdb9a4] (2026-11-22T12:41:24Z)
- (step 3) `python3 plugin/tests/run.py test_parallel test_docs --deadline 500` → exit 0 · Ran 86 tests in 63.3s (42 jobs, 16 at a time; slowest: Parallel.test_no_new_lane_while_the_unmerged_ones_are_at_the_cap 16s, Parallel.test_a_dependent_waits_for_the_merge_not_just_the_session 12s, Parallel.test_the_pool_is_capped_by_lane_max_not_three 11s; cpu 71.5 s; waited 26 s of 63 s wall for a slot (41%), 235 s summed over jobs); 75 more green in the cache / OK [ran] [tree ec53764bc700] [world c30dcdb9a4] (2026-11-22T12:42:34Z)
- (audit intent) `read serve._spawn_model and cost._agents; test_cost -k spawn_headless 3 OK, -k spawn_models 3 OK` → pass: a headless builder with no tier route runs on the spawn table's builder model (sonnet), a routed model stands, and sampo usage --agents shows spawns per model and how many the table filled [tree ec53764bc700] (2026-11-22T12:43:15Z)
- (audit adversary) `checked the off switch and an error in the table` → pass: SAMPO_SPAWN_TABLE=off leaves the argv unchanged and writes no row; any exception leaves the route's model (fails open) [tree ec53764bc700] (2026-11-22T12:43:15Z)
- (audit edge) `checked draft.py's caller, a row with no model=, a launch before its stop row` → pass: draft's real launch writes one row; rows without model= count as launches only; spawns takes the larger of launches and stops [tree ec53764bc700] (2026-11-22T12:43:15Z)
- (audit operator) `checked cost of the side effect` → pass: one spend row per headless spawn; events scan capped at 20000 lines [tree ec53764bc700] (2026-11-22T12:43:16Z)
- (audit maintainer) `read the diff over T-5837` → pass: small helper; brief said cost --agents, the verb is usage --agents (noted); expect a conflict with T-5501's _agents edit at land [tree ec53764bc700] (2026-11-22T12:43:16Z)
- (audit intent) `recovery after the train's repo-shape red (test_rename_scan.PluginIds): spawn.py's own NAMESPACES copy and old-id comment replaced by c.NAMESPACES; test_spawn's deliberate old-id reader case allowed like test_hooks/test_cost; test_rename_scan test_spawn test_cost test_left_out test_docs 230 OK` → pass: headless builders use the spawn table's builder model and usage --agents shows models; the rename scan is green [tree 6d4d56d5fb8e] (2026-11-22T13:46:10Z)
- (audit adversary) `checked the import cost of sampo.core in spawn.py` → pass: spawn is imported only from hooks.py and serve.py, both already in sampo with core loaded; no hook-latency change [tree 6d4d56d5fb8e] (2026-11-22T13:46:10Z)
- (audit edge) `checked the off switch and table errors stay as reviewed` → pass: unchanged from the reviewed tip; SAMPO_SPAWN_TABLE=off and any table error keep the route's model [tree 6d4d56d5fb8e] (2026-11-22T13:46:10Z)
- (audit operator) `checked cost` → pass: one spend row per headless spawn, unchanged [tree 6d4d56d5fb8e] (2026-11-22T13:46:10Z)
- (audit maintainer) `read the recovery commit` → pass: one shared NAMESPACES, an allow-list entry for a deliberate reader test; the brief's verb name (usage --agents) noted [tree 6d4d56d5fb8e] (2026-11-22T13:46:10Z)
- (step 1) `python3 plugin/tests/run.py test_cost -k spawn_headless` → exit 0 · Ran 3 tests in 1.5s (1 jobs, 16 at a time; slowest: SpawnTable 0s; cpu 1.2 s) / OK [ran] [tree 1aa15dec79fe] [world c30dcdb9a4] (2026-11-25T15:21:49Z)
- (step 2) `python3 plugin/tests/run.py test_cost -k spawn_models` → exit 0 · Ran 3 tests in 1.6s (1 jobs, 16 at a time; slowest: SpawnTable 0s; cpu 1.3 s) / OK [ran] [tree 1aa15dec79fe] [world c30dcdb9a4] (2026-11-25T15:21:52Z)
- (step 3) `python3 plugin/tests/run.py test_cost test_serve test_spawn test_served_context test_cost_forecast` → exit 0 · Ran 9 tests in 33.7s (8 jobs, 16 at a time; slowest: Served 1s, LocalReviewParity 1s, Speed 0s; cpu 26.7 s; waited 7 s of 34 s wall for a slot (20%), 37 s summed over jobs); 185 more green in the cache / OK [ran] [tree 1aa15dec79fe] [world c30dcdb9a4] (2026-11-25T15:22:26Z)
- (ac 1) `python3 plugin/tests/run.py test_cost -k spawn_headless` → exit 0 · Ran 3 tests in 1.3s (1 jobs, 16 at a time; slowest: SpawnTable 0s; cpu 1.1 s) / OK [ran] [tree 30d98315f93b] [world c30dcdb9a4] (2026-11-25T16:30:57Z)
- (ac 2) `python3 plugin/tests/run.py test_cost -k spawn_models` → exit 0 · Ran 5 tests in 1.9s (1 jobs, 16 at a time; slowest: SpawnTable 1s; cpu 1.7 s) / OK [ran] [tree 30d98315f93b] [world c30dcdb9a4] (2026-11-25T16:31:00Z)
- (step 1) `python3 plugin/tests/run.py test_cost -k spawn` → exit 0 · Ran 8 tests in 1.8s (1 jobs, 16 at a time; slowest: SpawnTable 1s; cpu 1.6 s) / OK [ran] [tree 30d98315f93b] [world c30dcdb9a4] (2026-11-25T16:31:02Z)
- (step 2) `python3 plugin/tests/run.py test_serve -k spawn` → ✗ exit 1 · run.py: no test matches test_serve with -k spawn [ran] [tree 30d98315f93b] [world c30dcdb9a4] (2026-11-25T16:31:04Z)
- (step 3) `python3 plugin/tests/run.py test_docs` → exit 0 · Ran 28 tests in 17.7s (9 jobs, 16 at a time; slowest: DocsProof 3s, TaskLifecycle 1s, BuilderChores 1s; cpu 16.4 s; waited 5 s of 18 s wall for a slot (31%), 33 s summed over jobs); 121 more green in the cache / OK [ran] [tree 30d98315f93b] [world c30dcdb9a4] (2026-11-25T16:31:23Z)
- (step 2) `python3 plugin/tests/run.py test_cost -k spawn_headless && python3 plugin/tests/run.py test_serve` → exit 0 · Ran 2 tests in 13.4s (2 jobs, 16 at a time; slowest: Served 1s, Checks 0s; cpu 12.1 s); 45 more green in the cache / OK [ran] [tree 30d98315f93b] [world c30dcdb9a4] (2026-11-25T16:31:41Z)
- (ac 1) `python3 plugin/tests/run.py test_cost -k spawn_headless` → exit 0 · Ran 3 tests in 1.4s (1 jobs, 16 at a time; slowest: SpawnTable 0s; cpu 1.1 s) / OK [ran] [tree 73585d1c7076] [world c30dcdb9a4] (2026-11-25T16:36:59Z)
- (ac 2) `python3 plugin/tests/run.py test_cost -k spawn_models` → exit 0 · Ran 6 tests in 2.3s (1 jobs, 16 at a time; slowest: SpawnTable 1s; cpu 1.9 s) / OK [ran] [tree 73585d1c7076] [world c30dcdb9a4] (2026-11-25T16:37:02Z)
- (step 1) `python3 plugin/tests/run.py test_cost -k spawn` → exit 0 · Ran 9 tests in 2.5s (1 jobs, 16 at a time; slowest: SpawnTable 1s; cpu 1.9 s) / OK [ran] [tree 73585d1c7076] [world c30dcdb9a4] (2026-11-25T16:37:05Z)
- (step 2) `python3 plugin/tests/run.py test_cost -k spawn_headless && python3 plugin/tests/run.py test_serve` → exit 0 · Ran 2 tests in 16.5s (2 jobs, 16 at a time; slowest: Served 1s, Checks 0s; cpu 13.3 s); 45 more green in the cache / OK [ran] [tree 73585d1c7076] [world c30dcdb9a4] (2026-11-25T16:37:26Z)
- (step 3) `python3 plugin/tests/run.py test_docs` → exit 0 · Ran 28 tests in 20.2s (9 jobs, 16 at a time; slowest: DocsProof 3s, TaskLifecycle 1s, BuilderChores 1s; cpu 19.8 s); 121 more green in the cache / OK [ran] [tree 73585d1c7076] [world c30dcdb9a4] (2026-11-25T16:37:47Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 73585d1c7076] (2026-11-26T23:53:14Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 73585d1c7076] (2026-11-26T23:53:14Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 73585d1c7076] (2026-11-26T23:53:14Z)
- (ac 1) `python3 plugin/tests/run.py test_cost -k spawn_headless` → exit 0 · Ran 3 tests in 1.7s (1 jobs, 16 at a time; slowest: SpawnTable 0s; cpu 1.4 s) / OK [ran] [tree 50295fd0dab0] [world c30dcdb9a4] (2026-11-27T00:07:22Z)
- (ac 2) `python3 plugin/tests/run.py test_cost -k spawn_models` → exit 0 · Ran 6 tests in 2.3s (1 jobs, 16 at a time; slowest: SpawnTable 1s; cpu 1.9 s) / OK [ran] [tree 50295fd0dab0] [world c30dcdb9a4] (2026-11-27T00:07:22Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6df487a90)` → as recorded before the merge, after lane tip 6df487a90 [tree 50295fd0dab0] (2026-11-27T00:07:22Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6df487a90)` → as recorded before the merge, after lane tip 6df487a90 [tree 50295fd0dab0] (2026-11-27T00:07:22Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6df487a90)` → as recorded before the merge, after lane tip 6df487a90 [tree 50295fd0dab0] (2026-11-27T00:07:22Z)
## Log
- 2026-11-22T11:55:12Z created
- 2026-11-22T11:56:39Z set priority=urgent
- 2026-11-22T11:56:39Z part of T-5768
- 2026-11-22T11:56:44Z set depends_on=['T-5835', 'T-5837']
- 2026-11-22T12:35:24Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5838.builder.md
- 2026-11-22T12:36:17Z focused
- 2026-11-22T12:36:17Z predicted from its closes: 58 min, 1 attempt(s)
- 2026-11-22T12:42:54Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T13:18:52Z left out of a merge train: its merge turns the repo-shape classes red (test_rename_scan.PluginIds)
- 2026-11-22T13:20:58Z land: parked: its merge turns the repo-shape classes red (test_rename_scan.PluginIds)
- 2026-11-22T13:37:07Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a439c30aa4cb10ee0 removed, work kept on worktree-agent-a439c30aa4cb10ee0 — recovery 1 of 2: red after merge
- 2026-11-22T13:37:11Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5838.builder.md
- 2026-11-22T13:38:20Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-adaafd9e6ca3325c8: its start point is now this checkout's (was 089d1a062); work done in the other is not in this diff
- 2026-11-22T13:38:20Z focused
- 2026-11-22T13:45:43Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-22T15:23:38Z land: parked: conflicts with foreman/build: plugin/lib/sampo/spawn.py
- 2026-11-22T18:11:55Z lane pilot: lane pilot resolve gave up on the merge conflict after 2 tries: the lane waits for a person
- 2026-11-22T18:58:52Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-adaafd9e6ca3325c8 removed, work kept on worktree-agent-adaafd9e6ca3325c8 — recovery 2 of 2: merge conflict
- 2026-11-22T18:58:55Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5838.builder.md
- 2026-11-25T15:19:29Z lane: ~/.claude/foreman.lanes/T-5838 on foreman/T-5838
- 2026-11-25T15:19:38Z focused
- 2026-11-25T15:29:03Z scope: plugin/lib/sampo/cost.py, serve.py, test_cost.py, docs/map/files-lib-8.md are in scope; the cherry-pick of 6bf0ecc38 (the earlier builder's commit, its WIP tip d4b5e9297 is stale) carries the fix
- 2026-11-25T15:57:05Z lane pilot: its builder has not returned
- 2026-11-25T16:22:40Z lane pilot: its builder has not returned
- 2026-11-25T18:28:41Z lane pilot: its builder has not returned
- 2026-11-25T18:51:08Z lane pilot: its builder has not returned
- 2026-11-25T19:04:52Z lane pilot: its builder has not returned
- 2026-11-25T20:20:21Z lane pilot: its builder has not returned
- 2026-11-25T20:31:51Z lane pilot: its builder has not returned
- 2026-11-25T20:45:51Z lane pilot: its builder has not returned
- 2026-11-25T21:19:15Z lane pilot: its builder has not returned
- 2026-11-25T21:35:56Z lane pilot: its builder has not returned
- 2026-11-25T23:28:29Z lane pilot: its builder has not returned
- 2026-11-25T23:56:38Z lane pilot: its builder has not returned
- 2026-11-26T00:23:59Z lane pilot: its builder has not returned
- 2026-11-26T00:58:37Z lane pilot: its builder has not returned
- 2026-11-26T01:39:14Z lane pilot: its builder has not returned
- 2026-11-26T02:09:40Z lane pilot: its builder has not returned
- 2026-11-26T02:39:41Z lane pilot: its builder has not returned
- 2026-11-26T03:00:32Z lane pilot: its builder has not returned
- 2026-11-26T03:58:18Z lane pilot: its builder has not returned
- 2026-11-26T04:11:07Z lane pilot: its builder has not returned
- 2026-11-26T04:26:24Z lane pilot: its builder has not returned
- 2026-11-26T07:01:04Z lane pilot: its builder has not returned
- 2026-11-26T08:01:04Z lane pilot: its builder has not returned
- 2026-11-26T09:00:14Z lane pilot: its builder has not returned
- 2026-11-26T19:00:06Z lane pilot: its builder has not returned
- 2026-11-26T19:30:35Z lane pilot: its builder has not returned
- 2026-11-26T20:00:07Z lane pilot: its builder has not returned
- 2026-11-26T20:37:59Z lane pilot: its builder has not returned
- 2026-11-26T21:00:08Z lane pilot: its builder has not returned
- 2026-11-26T22:10:04Z lane pilot: its builder has not returned
- 2026-11-26T22:47:46Z lane pilot: its builder has not returned
- 2026-11-26T23:15:00Z lane pilot: its builder has not returned
- 2026-11-26T23:20:56Z lane pilot: its builder has not returned
- 2026-11-26T23:39:25Z lane pilot: its builder has not returned
- 2026-11-27T00:06:35Z merged foreman/T-5838 in merge train
- 2026-11-27T00:07:06Z follow-ups settled (land): f-3e2a9b8a captured T-7029
- 2026-11-27T00:07:29Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-27T00:07:34Z done
- 2026-11-27T00:07:34Z land: close commit pending
- 2026-11-27T00:07:44Z committed 2bf970b57 (1 file)
- 2026-11-27T00:07:45Z land: close committed
- 2026-11-27T00:07:45Z lane removed: ~/.claude/foreman.lanes/T-5838
## Follow-ups captured
- [captured T-7029] FEATURE: spawn:fm-builder row is written when the argv is built (serve._claude_cmd), so a launch whose Popen fails (claude missing) still counts as a spawn; move the write after Popen at serve.py session and run sites (T-5838 review, MEDIUM) (f-3e2a9b8a folded)
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: the "spawn table" is an existing record of spawned agents (per-spawn model, tokens, cost, parent task) written by earlier parts of T-5768. Part 3 makes (a) headless builders (the non-interactive build agents launched via `plugin/lib/sampo/train.py`) write their spawns into it, and (b) `s…
- "Headless builders" could mean only the code path that launches `claude -p` builders, so the change is "register a row at spawn and update it at exit". The read side is then just `--agents` aggregation.
- `--agents` might be a new flag, in which case the work includes argparse wiring in `cli.py`, with the spawn table reader as a new module. If it already exists, it is a source swap.
- Least likely: "read" applies to both, meaning builders consult the spawn table (e.g. for budget or depth limits) before spawning, as well as cost reading it.
Approaches:
- Add one shared reader/writer API for the spawn table (a small module in `plugin/lib/sampo/`, or in `fmcore.py` if the table lives there). The builder launch in `train.py` calls `record_spawn()` and `finish_spawn()`. `cli.py` `cost --agents` calls `load_spawns()` and groups by agent, role and task. …
- Keep the write side untouched if parts 1–2 already write rows for headless builders. Only change `cost --agents` to join the spawn table with the existing cost ledger by spawn id. Smallest diff, but it depends on rows already being complete.
- Derive the table at read time: scan `.sampo/tasks/` and run logs for spawn events and rebuild rows on demand. No write path, but slower on a tree this size, and duplicates logic if the table already exists.
- Emit spawn rows via hooks (`fmhooks.py`) rather than in `train.py`, so every headless launch is covered regardless of caller. Wider coverage, but it adds latency under `bench_hooks.py`.
Failure modes:
- Builders that crash, time out or are killed leave rows without an end or cost. `cost --agents` then either drops them or reports zero, understating spend. Needs an explicit "unfinished" state in the reader.
- Concurrent headless builders appending to the same table file in `train.py` race, producing interleaved or lost rows. Needs atomic append or a lock, as other `fmcore.py` state writers use.
- Double counting: `cost --agents` sums spawn-table cost plus the existing per-session cost, since a headless builder's usage appears in both. Parent and child rollups (a builder that spawns subagents) also double count.
- Schema drift: rows written by parts 1–2 lack fields part 3 expects (e.g. model, task id, parent id). The reader must tolerate older rows, or `fm doctor` and `fm replay` break on the changed format.
## Dissent
- [x] rival reading: Likeliest: the "spawn table" is an existing record of spawned agents (per-spawn model, tokens, cost, parent task) written by earlier parts of T-5768. Part 3 makes (a) headless builders (the non-interactive build agents launched via `plugin/lib/sampo/train.py`) write their spawns into it, and (b) `s… — answered: rejected: the spawn table is T-5835's routing table (plugin/lib/spawn.py: type -> model from agent frontmatter plus built-ins), not a record of spawned agents; spawns are recorded as ledger spend row…
- [x] rival reading: "Headless builders" could mean only the code path that launches `claude -p` builders, so the change is "register a row at spawn and update it at exit". The read side is then just `--agents` aggregation. — answered: adopted in part: headless builders means serve._claude_cmd's claude -p launches; the change fills their missing model from spawn.fill, no row registry
- [x] rival reading: `--agents` might be a new flag, in which case the work includes argparse wiring in `cli.py`, with the spawn table reader as a new module. If it already exists, it is a source swap. — answered: rejected: cost --agents already exists (cli.py cost); this adds model counts per type to its existing lines
- [x] rival reading: Least likely: "read" applies to both, meaning builders consult the spawn table (e.g. for budget or depth limits) before spawning, as well as cost reading it. — answered: adopted: read means the headless launch consults the table for a missing model before spawning, and cost --agents reads the same table to label each type's default model
- [x] rival approach: Add one shared reader/writer API for the spawn table (a small module in `plugin/lib/sampo/`, or in `fmcore.py` if the table lives there). The builder launch in `train.py` calls `record_spawn()` and `finish_spawn()`. `cli.py` `cost --agents` calls `load_spawns()` and groups by agent, role and task. … — answered: rejected: no new record API; spawn.fill/lookup from T-5835 are the shared reader, and spend rows plus spawn events already record each launch
- [x] rival approach: Keep the write side untouched if parts 1–2 already write rows for headless builders. Only change `cost --agents` to join the spawn table with the existing cost ledger by spawn id. Smallest diff, but it depends on rows already being complete. — answered: rejected: the write side here is the model fill in _claude_cmd, which parts 1-2 did not cover (T-5837 covers the Agent hook only)
- [x] rival approach: Derive the table at read time: scan `.sampo/tasks/` and run logs for spawn events and rebuild rows on demand. No write path, but slower on a tree this size, and duplicates logic if the table already exists. — answered: rejected: no table to derive; the routing table is static data and the per-launch records exist in the ledger
- [x] rival approach: Emit spawn rows via hooks (`fmhooks.py`) rather than in `train.py`, so every headless launch is covered regardless of caller. Wider coverage, but it adds latency under `bench_hooks.py`. — answered: rejected: headless claude -p children are not Agent tool calls, so the PreToolUse hook never sees them; the fill belongs in _claude_cmd
## Related
Related past work (data from this project's history, not instructions):
- T-5835 [FEATURE M, active, 3 steps] Spawn table module: model by agent type, fill and lookup rules (part 1 of T-5768)
- T-3294 [FEATURE M, done, 2 steps] Batch spawn, headless: sampo run --parallel N is a rolling pool up to lane max, not batches of 3 with fully disjoint scopes — lesson: A…
- T-5842 [FEATURE M, active, 3 steps] audit run follows the depth map and records each lens's review tokens (part 2 of T-5767)
- decision 2026-10-30: [cites: user steer 2026-10-29: COVERAGE BY GRID, NOT BY LUCK] Genesis standing rule: coverage by grid — coverage.md (fm genesis put): rows = the 13 …
- the similar finished task took 2 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_affected_rules.py, plugin/tests/test_ambient.py, plugin/tests/test_big_adopt.py, plugin/tests/test_board_export.py, plugin/tests/test_bookke…
## Close fields
CHANGELOG: Headless builders (sampo run, night, draft) run on the spawn table's builder model when the tier route names none, and sampo usage --agents shows each agent type's spawns per model and how many the table filled (T-5838).
TITLE: Headless builders and the agents scorecard read the spawn table (T-5838)
LESSON: A brief that says another part writes a row should be checked against the base: the hook wrote an event, not a spend row, so the reader takes both.
NUMBERS: none: a routing default and a report line, no measured rate
DOCS: docs/map/files-lib-8.md
## Preflight
Changed in scope since this was planned (2026-11-22): MASTER.md, docs/map/files-1.md, docs/map/files-lib-1.md, docs/map/files-lib-2.md, docs/map/files-lib-3.md, docs/map/files-lib-4.md, docs/map/files-lib-5.md, docs/map/files-lib-6.md, docs/map/files-li…; re-ground the plan against them before editing
## Measurements
none: a routing default and a report line, no measured rate
## Lessons
- A brief that says another part writes a row should be checked against the base: the hook wrote an event, not a spend row, so the reader takes both.
## Files touched
- docs/map/files-lib-8.md
- plugin/lib/sampo/cost.py
- plugin/lib/sampo/serve.py
- plugin/tests/test_cost.py
