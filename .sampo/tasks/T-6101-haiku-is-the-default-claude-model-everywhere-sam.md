---
id: T-6101
type: FEATURE
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-23T03:02:04Z
updated: 2026-11-23T03:46:12Z
asked: verbatim
builder_model: haiku
base: a0074c8f4f64f98b8fa093c56c53cc0c3ff09dd9
base_tree: ed86bbc8c60aa3eef9a8e2b5a8e671c0f3b2db94
predict_minutes: 42
predict_attempts: 1
plan0_at: 2026-11-23T03:13:26Z
plan0_scope: []
base_note: Calibration: this plan states Choice 70% where FEATURE M closes (855) held on the first finish 96% of the time: 26 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
builder_returned: 2026-11-23T03:38:40Z
pilot_for: 2026-11-23T03:38:40Z
pilot_done_for: 2026-11-23T03:38:40Z
pilot_done_tip: 881b029f0c02832dd1841b528805e244ee07423a
pilot_outcome: exception
reviewed_tip: 881b029f0c02832dd1841b528805e244ee07423a
ptier: normal
ptier_why: agent-driving prose: plugin/agents/fm-builder.md, plugin/agents/fm-debugger.md, plugin/agents/fm-fixer.md, 3 left out
accepted_tip: 881b029f0c02832dd1841b528805e244ee07423a
accepted_at: 1795405143.5
lane_stop: merged 2026-11-23T03:44:11Z
verified: strong
---
# Haiku is the default Claude model everywhere Sampo picks one: the builder route…
## Raw request
> FEATURE!: Haiku is the default Claude model everywhere Sampo picks one: the builder route (model_route, the probe-down pick, the brief's default), DEPTH_MODEL's reviewer models, the spawn table's per-type models, every headless child (lanepilot reviewers and fixers, rival reads, card fills, the T-6062 explorer, ideas.child_cmd callers), and the PreToolUse Agent hook rewrites a sonnet launch to haiku with no concurrency cap (unlike the usage hold). Sonnet only as an escalation after a Haiku lane's second failed round on one step, logged with its reason; opus only for an explicit art/UI launch; local stays first wherever it already is. One switch holds it (sampo models default haiku|route).
> CONTEXT: the user (2026-11-22 21:0x): "try to use haiku for everything instead of sonnet, so we can get more done with the little usage we have left, and for every single failure/possible failure, have automations or something in place so stuff like that doesn't happen again, and cost is saved, and performance, and its faster".
> CONTEXT: failures seen this evening, each needing a lead turn: T-6090 parked on a lanes.py conflict twice, T-5707 and T-6061 parked (lanepilot.py, test_child_launch.py, lanes.py); T-6048 and T-6062 each grew a docs/map line past 2000 chars (test_docs.MapShards red at land); sampo lane recover refused T-6090 "builder's process is alive" after its agent had returned; sampo lane brief refused T-6089 "waits on T-6044: still building" after T-6044's merge 0ec3dc293 was in foreman/build; four builders lost a turn when the harness refused their .fm-scratch/report.md write ("Subagents should return findings as text"); T-6088's local run spent its output budget thinking 3 times and hit the deadline before step 1; sampo task prove refuses a test-only repair of a trunk red.
> DONE-WHEN: tests show each site picks haiku by default, an explicit sonnet Agent launch is rewritten, and the escalation fires only after two failed rounds :: python3 plugin/tests/run.py test_lanes -k HaikuDefault
## Interpretation
Reading 1 (chosen): narrowed from L to M; the headless children follow in a sibling task. The builder route: lanes.py model_route (3855) defaults to 'sonnet' and route (3926, aliased _route at 3968, called by builder_brief at 5674-5676) returns that pick; both change to 'haiku', and opus is picked only for a task carrying an explicit art or UI tag. DEPTH_MODEL (lanes.py 3087) maps trivial, small, normal and risky to haiku; the reviewer model in lanepilot.lenses_for (lanepilot.py 39-49) is hard-coded 'sonnet' at lines 44 and 48 and becomes 'haiku'; auditrun.py 430 falls back to 'haiku'. The spawn table: spawn.TABLE (spawn.py 16) and the Sampo agent types' frontmatter (agents/fm-*.md 'model:' lines, read by spawn.agent_models at 92) move to haiku except for an art or UI purpose. The PreToolUse Agent hook: hooks._spawn_rule (hooks.py 4099) gets a rewrite, a new spawn.py helper beside fill (116): a launch whose model is sonnet, or opus without an art or UI purpose, is rewritten to haiku in updatedInput under the same bypassPermissions-only rule as fill (T-5597), with no concurrency cap. Escalation: after a Haiku lane's second failed round on one step (round counts from lanes.fixes_for at lanes.py 1915 and the review rounds in lanepilot.py 423), the escalation and its reason are stamped on the brief before the launch, and only then does the hook let a sonnet launch through, logged with the reason. One switch: a project meta key set by 'sampo models default haiku|route' (the models verb, modelup.cmd_models via cli.py 12885); 'route' restores today's pick. Reading 2: the headless children in this task (lanepilot reviewers and fixers, rival reads in second.py 244-255, card fills in cardauthor.py 372, the workset explorer, ideas.child_cmd at ideas.py 79 and its callers at 415 and 1005): ruled out for this task, because each starts through its own client and none passes the Agent hook, so they follow in a sibling task (headless children).
## Assumptions (confidence)
## Acceptance criteria
- [x] tests show each site picks haiku by default, an explicit sonnet Agent launch is rewritten, and the escalation fires only after two failed rounds — verify with `python3 plugin/tests/run.py test_lanes -k HaikuDefault`
- [x] sampo models default route restores the route's pick, and haiku is the default again without it (added: the one switch is not covered by HaikuDefault) — verify with `python3 plugin/tests/run.py test_lanes -k HaikuSwitch`
- [x] an S lane briefed --model local and the T-6062 explorer's local call stay local with the haiku default on — verify with `python3 plugin/tests/run.py test_lanes -k HaikuDefault`
## Non-goals
## Approach (options → choice → why)
1) Reuse the existing seams: model_route and route (lanes.py 3855, 3926), DEPTH_MODEL (3087), spawn.TABLE, agent_models and fill (spawn.py 16, 92, 116), hooks._spawn_rule (hooks.py 4099), the models verb (cli.py 12885) and one project meta key for the switch; the round count from lanes.fixes_for (1915). fails if: the hook sees only the Agent call and not the lane's round history, so the escalation reason must be stamped on the brief before the launch (builder_brief, 5340) or the hook has no reason to let sonnet through. 2) Hard-code haiku at each site with no switch and no hook rewrite. fails if: a real L review or a UI launch loses its only sonnet path with no way back short of a release, and a week of usage cannot be compared with the old pick. 3) Change only the agent frontmatter model lines (agents/fm-*.md) and leave route and DEPTH_MODEL alone. fails if: builders and reviewers keep their picks from model_route and the depth map, which are the real routes. Choice 1 (70%). Security: adversary review (this touches the PreToolUse Agent hook and its updatedInput: the rewrite must never grant a permission the call did not have, and must stay bypassPermissions-only). Never let a stubbed Popen's pid reach os.kill/os.killpg; never write real home paths, user names or hosts into tests or commits. 4) Do less: only the brief's default and the Agent hook rewrite. fails if: reviewers, the spawn table and headless children keep spending Sonnet.
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first: HaikuDefault and HaikuSwitch red on trunk (model_route and route with no history answer haiku; DEPTH_MODEL, lenses_for on a sensitive diff and auditrun's default answer haiku; a sonnet Agent launch in bypassPermissions is rewritten with updatedInput and the same launch in another mode is left alone; an opus launch without an art or UI purpose is rewritten; one failed round writes no escalation, a second writes its reason and lets sonnet through; 'sampo models default route' restores the route's pick)
2. [x] implementation: route defaults and the art/UI opus gate (lanes.py 3855-3935), DEPTH_MODEL (3087), lanepilot.lenses_for (44, 48), auditrun.py 430, spawn.TABLE and the agents/fm-*.md model lines, a spawn.py rewrite helper beside fill, the escalation stamp in builder_brief, hooks._spawn_rule (4099), and the switch in the models verb; no docs/map line (no new verb)
## Resume here
<!-- auto -->
- 2026-11-23T03:34:02Z step 1/2: test-first: HaikuDefault and HaikuSwitch red on trunk (model_route and route with no history answer haiku; DEPTH_MODEL, lenses_for on a sensitive diff and auditrun's default answer haiku; a sonnet Agent launch in bypassPermissions is rewritten with updatedInput and the same launch in another mode is left alone; an opus launch without an art or UI purpose is rewritten; one failed round writes no escalation, a second writes its reason and lets sonnet through; 'sampo models default route' restores the route's pick)
- git: worktree-agent-a402ece5306083a3b; 19 uncommitted: plugin/agents/fm-builder.md, plugin/agents/fm-debugger.md, plugin/agents/fm-fixer.md, plugin/agents/fm-recon.md, plugin/agents/fm-reproducer.md, plugin/agents/fm-reviewer.md, plugin/lib/sampo/auditrun.py, plugin/lib/sampo/core.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanepilot.py
- touched since last checkpoint: plugin/tests/test_spawn.py, plugin/lib/sampo/lanepilot.py, plugin/native/crates/sampo-fast/src/main.rs, plugin/tests/test_fast_equiv.py, plugin/lib/sampo/spawn.py, plugin/lib/sampo/hooks.py, plugin/tests/test_native_decisions.py, plugin/tests/test_hooks.py, plugin/tests/test_lanes.py
## Docs impact
none: the model choices live in the code and the agent frontmatter; test_docs and test_left_out are green
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lanes -k HaikuDefault` → ✗ exit 1 · ... [20004 characters truncated] ... / der review can carry an object for the reviewer to quote."""\n    t = str(text or "").strip()\n    m = _FENCE.m … HEMA: callcards._ask hands the schema to a server\n    that takes one (constrained decoding), and the answer is validated as any reply is. An unreachable or unconfigured\n    model is an error, never a verdict."""\n    from sampo import callcards\n    try:\n        r = callcards._ask({"output": REPLY_SCHEMA, "max_tokens": 2048}, prompt)\n    except ValueError as e:\n        return None, [str(e)[:300]]\n    return parse_typed(lens, r["text"])\n [ran] [tree ff45f255c604] [world c30dcdb9a4] (2026-11-23T03:19:56Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k HaikuDefault` → ✗ exit 1 · ... [20004 characters truncated] ... / der review can carry an object for the reviewer to quote."""\n    t = str(text or "").strip()\n    m = _FENCE.m … HEMA: callcards._ask hands the schema to a server\n    that takes one (constrained decoding), and the answer is validated as any reply is. An unreachable or unconfigured\n    model is an error, never a verdict."""\n    from sampo import callcards\n    try:\n        r = callcards._ask({"output": REPLY_SCHEMA, "max_tokens": 2048}, prompt)\n    except ValueError as e:\n        return None, [str(e)[:300]]\n    return parse_typed(lens, r["text"])\n [ran] [tree ff45f255c604] [world c30dcdb9a4] (2026-11-23T03:19:56Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k HaikuDefault` → ✗ exit 1 · Ran 14 tests in 2.6s (1 jobs, 16 at a time; slowest: HaikuDefault 2s; cpu 2.3 s) / FAILED (1 classes: test_lanes.HaikuDefault) [ran] [tree ff45f255c604] [world c30dcdb9a4] (2026-11-23T03:20:06Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k HaikuSwitch` → ✗ exit 1 · Ran 3 tests in 2.6s (1 jobs, 16 at a time; slowest: HaikuSwitch 1s; cpu 2.2 s) / FAILED (1 classes: test_lanes.HaikuSwitch) [ran] [tree ff45f255c604] [world c30dcdb9a4] (2026-11-23T03:20:12Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k HaikuDefault 2>&1 | tail -80` → ✗ exit 1 · Ran 14 tests in 2.9s (1 jobs, 16 at a time; slowest: HaikuDefault 1s; cpu 2.3 s) / FAILED (1 classes: test_lanes.HaikuDefault) [ran] [tree c6f8ae7ddfba] [world c30dcdb9a4] (2026-11-23T03:25:10Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k HaikuDefault 2>&1 | tail -80` → ✗ exit 1 · Ran 14 tests in 2.9s (1 jobs, 16 at a time; slowest: HaikuDefault 1s; cpu 2.3 s) / FAILED (1 classes: test_lanes.HaikuDefault) [ran] [tree c6f8ae7ddfba] [world c30dcdb9a4] (2026-11-23T03:25:10Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k HaikuDefault 2>&1 | tail -30` → exit 0 · Ran 14 tests in 3.0s (1 jobs, 16 at a time; slowest: HaikuDefault 2s; cpu 2.4 s) / OK [ran] [tree d0f35185dad1] [world c30dcdb9a4] (2026-11-23T03:25:30Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k HaikuDefault 2>&1 | tail -30` → exit 0 · Ran 14 tests in 3.0s (1 jobs, 16 at a time; slowest: HaikuDefault 2s; cpu 2.4 s) / OK [ran] [tree d0f35185dad1] [world c30dcdb9a4] (2026-11-23T03:25:30Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k HaikuDefault 2>&1 | tail -30` → exit 0 · Ran 14 tests in 3.0s (1 jobs, 16 at a time; slowest: HaikuDefault 2s; cpu 2.4 s) / OK [ran] [tree d0f35185dad1] [world c30dcdb9a4] (2026-11-23T03:25:30Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k HaikuSwitch 2>&1 | tail -30` → exit 0 · Ran 3 tests in 2.7s (1 jobs, 16 at a time; slowest: HaikuSwitch 1s; cpu 2.1 s) / OK [ran] [tree d0f35185dad1] [world c30dcdb9a4] (2026-11-23T03:25:33Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k HaikuDefault` → ✗ exit 1 · Ran 14 tests in 5.1s (1 jobs, 16 at a time; slowest: HaikuDefault 2s; cpu 2.5 s) / FAILED (1 classes: test_lanes.HaikuDefault) [ran] [tree 94f1dbd4f10f] [world c30dcdb9a4] (2026-11-23T03:31:28Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k HaikuDefault` → ✗ exit 1 · Ran 14 tests in 5.1s (1 jobs, 16 at a time; slowest: HaikuDefault 2s; cpu 2.5 s) / FAILED (1 classes: test_lanes.HaikuDefault) [ran] [tree 94f1dbd4f10f] [world c30dcdb9a4] (2026-11-23T03:31:28Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k HaikuSwitch` → exit 0 · Ran 3 tests in 3.1s (1 jobs, 16 at a time; slowest: HaikuSwitch 2s; cpu 2.4 s) / OK [ran] [tree 94f1dbd4f10f] [world c30dcdb9a4] (2026-11-23T03:31:31Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k HaikuDefault` → exit 0 · Ran 14 tests in 2.2s (1 jobs, 16 at a time; slowest: HaikuDefault 1s; cpu 1.8 s) / OK [ran] [tree 6cd6a99a1ed3] [world c30dcdb9a4] (2026-11-23T03:31:42Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k HaikuDefault` → exit 0 · Ran 14 tests in 2.2s (1 jobs, 16 at a time; slowest: HaikuDefault 1s; cpu 1.8 s) / OK [ran] [tree 6cd6a99a1ed3] [world c30dcdb9a4] (2026-11-23T03:31:42Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k HaikuDefault` → exit 0 · Ran 14 tests in 2.1s (1 jobs, 16 at a time; slowest: HaikuDefault 1s; cpu 1.8 s) / OK [ran] [tree 6cd6a99a1ed3] [world c30dcdb9a4] (2026-11-23T03:31:47Z)
- (step 2) `python3 plugin/tests/run.py test_lanes` → ✗ exit 1 · Ran 388 tests in 53.2s (294 jobs, 16 at a time; slowest: Land 12s, LaneRecovery.test_a_returned_or_merged_lane_is_never_called_stalled 9s, LaneStart.test_a_lock_timeout_in_the_lease_take_does_not_fail_the_start 6s; cpu 268.0 s; waited 28 s of 53 s wall for a slot (53%), 29 s summed over jobs); 146 more green in the cache / FAILED (1 classes: test_lanes.Lanes.test_a_task_already_merged_is_not_briefed) [ran] [tree bd501143f0c2] [world c30dcdb9a4] (2026-11-23T03:35:32Z)
- (step 2) `python3 plugin/tests/run.py test_lanes` → exit 0 · Ran 388 tests in 60.6s (287 jobs, 16 at a time; slowest: Land 15s, LaneRecovery.test_a_returned_or_merged_lane_is_never_called_stalled 9s, LocalBuilderTimeRun.test_a_lane_run_cut_by_its_deadline_exits_with_its_own_status_and_resume_carries_it_on 7s; cpu 270.5 s; waited 34 s of 61 s wall for a slot (55%), 89 s summed over jobs); 146 more green in the cache / OK [ran] [tree 507455d0af1f] [world c30dcdb9a4] (2026-11-23T03:36:40Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k HaikuDefault` → exit 0 · Ran 14 tests in 2.5s (1 jobs, 16 at a time; slowest: HaikuDefault 1s; cpu 2.2 s) / OK [ran] [tree 507455d0af1f] [world c30dcdb9a4] (2026-11-23T03:36:46Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k HaikuSwitch` → exit 0 · Ran 3 tests in 2.1s (1 jobs, 16 at a time; slowest: HaikuSwitch 1s; cpu 1.8 s) / OK [ran] [tree 507455d0af1f] [world c30dcdb9a4] (2026-11-23T03:36:49Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k HaikuDefault` → exit 0 · Ran 14 tests in 1.9s (1 jobs, 16 at a time; slowest: HaikuDefault 1s; cpu 1.6 s) / OK [ran] [tree 507455d0af1f] [world c30dcdb9a4] (2026-11-23T03:36:51Z)
- (step 2) `python3 plugin/tests/run.py test_left_out test_docs` → exit 0 · Ran 27 tests in 18.5s (8 jobs, 16 at a time; slowest: DocsProof 3s, TaskLifecycle 1s, BoardClose 1s; cpu 18.0 s); 115 more green in the cache / OK [ran] [tree 507455d0af1f] [world c30dcdb9a4] (2026-11-23T03:38:05Z)
- (audit intent) `read hooks._spawn_rule/_models_mode, spawn.haiku/family, lanes escalation and DEPTH_MODEL, native agent_ok` → Haiku is the default at every pick; sonnet only after two failed rounds; sampo models default route restores the old route; local stays first [tree 507455d0af1f] (2026-11-23T03:39:02Z)
- (audit edge) `_models_mode never raises and falls to haiku; rewrite applies only under bypassPermissions as before; native agent_ok defers sonnet/opus to Python so both paths agree; malformed input passes unchanged` → no gap found; the escalation stamp is prompt text (task text could keep sonnet: a cost leak, captured) [tree 507455d0af1f] (2026-11-23T03:39:02Z)
- (audit operator) `every Agent launch naming sonnet/opus is logged with the asked model; one project lookup per Agent call` → cost falls by the haiku/sonnet price ratio on every default pick; escalations bounded and logged [tree 507455d0af1f] (2026-11-23T03:39:02Z)
- (audit adversary) `tried to force a pricier model: a prompt carrying 'escalated: sonnet' or a purpose stamp keeps sonnet/opus; no guard or permission is widened (the hook only rewrites model, allow only in bypass mode as before)` → no security bypass; a forged stamp is a cost leak only, follow-up: stamp as a ledger row [tree 507455d0af1f] (2026-11-23T03:39:02Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k HaikuDefault` → exit 0 · Ran 14 tests in 2.1s (1 jobs, 16 at a time; slowest: HaikuDefault 1s; cpu 1.8 s) / OK [ran] [tree 5059635e16c9] [world c30dcdb9a4] (2026-11-23T03:44:24Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k HaikuSwitch` → exit 0 · Ran 3 tests in 1.7s (1 jobs, 16 at a time; slowest: HaikuSwitch 1s; cpu 1.5 s) / OK [ran] [tree 5059635e16c9] [world c30dcdb9a4] (2026-11-23T03:44:24Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k HaikuDefault` → exit 0 · Ran 14 tests in 2.1s (1 jobs, 16 at a time; slowest: HaikuDefault 1s; cpu 1.8 s) / OK [ran] [tree 5059635e16c9] [world c30dcdb9a4] (2026-11-23T03:44:24Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 881b029f0)` → as recorded before the merge, after lane tip 881b029f0 [tree 5059635e16c9] (2026-11-23T03:44:24Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 881b029f0)` → as recorded before the merge, after lane tip 881b029f0 [tree 5059635e16c9] (2026-11-23T03:44:24Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 881b029f0)` → as recorded before the merge, after lane tip 881b029f0 [tree 5059635e16c9] (2026-11-23T03:44:24Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 881b029f0)` → as recorded before the merge, after lane tip 881b029f0 [tree 5059635e16c9] (2026-11-23T03:44:24Z)
## Log
- 2026-11-23T03:02:04Z created
- 2026-11-23T03:11:59Z set tier=M
- 2026-11-23T03:12:12Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6101.builder.md
- 2026-11-23T03:13:26Z focused
- 2026-11-23T03:13:26Z predicted from its closes: 42 min, 1 attempt(s)
- 2026-11-23T03:38:40Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, lenses
- 2026-11-23T03:38:40Z lane pilot: a git attributes file names a driver: .gitattributes sets merge=sampo-map, which the git config defines (git would run it in the pilot's own calls)
- 2026-11-23T03:44:11Z merged worktree-agent-a402ece5306083a3b in merge train
- 2026-11-23T03:44:35Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-23T03:44:40Z done
- 2026-11-23T03:44:40Z land: close commit pending
- 2026-11-23T03:46:11Z committed bd99206c3 (1 file)
- 2026-11-23T03:46:12Z land: close committed
- 2026-11-23T03:46:12Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a402ece5306083a3b
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6107 [FIX M, planned, 2 steps] A local builder run whose model spends its whole output budget thinking (no text) twice…
- T-6109 [FEATURE M, planned, 2 steps] Every failure becomes an automation without a steer: at each land end and nightly, the…
- T-6102 [FEATURE M, planned, 2 steps] The land resolves its own parked conflicts with no lead turn: a lane parked for a code…
- decision 2026-11-13: T-4491 (two lane checks at once by default) is held out of the trains: on 2026-11-12 two concurrent checks under the 8-core cap each ran past their …
## Close fields
CHANGELOG: Haiku is now the default model for every Sampo pick (builder route, DEPTH_MODEL, spawn table, Agent hook); sonnet only after two failed rounds, and `sampo models default route` restores the history route (T-6101)
TITLE: Haiku is the default Claude model everywhere Sampo picks one (T-6101)
LESSON: a default that several readers each spell out drifts apart; the native fast path and the Python rule must defer the same calls, or a rewrite never runs
NUMBERS: none: a model choice with no timed run; no cost was measured here
DOCS: none: the model choices live in the code and the agent frontmatter; test_docs and test_left_out are green
LENSES: cost: per Agent launch, haiku instead of sonnet x ~100 agents, lower spend, escalations bounded; error: spawn.haiku never raises and fails toward haiku, malformed input passes unchanged; races: _models_mode read per call, no late capture; test: test_spawn_model_a_typed_haiku_is_native_and_a_typed_opus_is_rewritten fails without the change; input: the prompt's escalated/purpose stamps are scanned as plain text, so task text can keep sonnet or opus.
## Measurements
none: a model choice with no timed run; no cost was measured here
## Lessons
- a default that several readers each spell out drifts apart; the native fast path and the Python rule must defer the same calls, or a rewrite never runs
## Plan gaps
- failed first: step 1 test-first: HaikuDefault and HaikuSwitch red on trunk (model_route and route with no history answer…
## Files touched
- plugin/tests/test_lanes.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/lanepilot.py
- plugin/lib/sampo/auditrun.py
- plugin/lib/sampo/spawn.py
- plugin/lib/sampo/hooks.py
- plugin/lib/sampo/modelup.py
- plugin/agents/fm-builder.md
- plugin/agents/fm-debugger.md
- plugin/agents/fm-reproducer.md
- plugin/agents/fm-recon.md
- plugin/agents/fm-reviewer.md
- plugin/agents/fm-fixer.md
- plugin/tests/test_spawn.py
- plugin/tests/test_hooks.py
- plugin/native/crates/sampo-fast/src/main.rs
- plugin/tests/test_native_decisions.py
- plugin/tests/test_fast_equiv.py
