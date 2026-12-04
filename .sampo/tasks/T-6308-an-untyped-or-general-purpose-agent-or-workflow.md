---
id: T-6308
type: PERFORMANCE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-25T07:58:48Z
updated: 2026-11-27T04:59:40Z
asked: derived
builder_model: haiku
base: fcd602ea9df8b00c97b7c3e0f5ec46b6d65fc106
base_tree: 56f26074626b5a89a0a48d934666f20fa7fa297e
predict_minutes: 26
predict_attempts: 1
plan0_at: 2026-11-25T08:05:27Z
plan0_scope: []
pilot_for: 2026-11-27T03:36:25Z
review_tree: f1c18c1a9c2d
pilot_ok: [edge:0a61637e9fd3edaba71bf7d4eab5f61dbf6a2a76, operator:0a61637e9fd3edaba71bf7d4eab5f61dbf6a2a76]
pilot_tip: 0a61637e9fd3edaba71bf7d4eab5f61dbf6a2a76
pilot_code: 23c226cd2c60
builder_returned: 2026-11-27T03:36:25Z
pilot_done_at: 2026-11-27T04:31:51Z
pilot_exc_tip: 0a61637e9fd3edaba71bf7d4eab5f61dbf6a2a76
pilot_exc_tries: 1
pilot_started: 1795750271
resolves: [changes_asked@2026-11-27T02:29:12Z, changes_asked@2026-11-27T03:31:11Z]
returned_tip: 0a61637e9fd3edaba71bf7d4eab5f61dbf6a2a76
changes_asked: lane-pilot
changes_asked_at: 2026-11-27T03:37:57Z
changes_asked_tree: f1c18c1a9c2d
resolve_reported: cap
deferred_to: T-7129
deferred_tree: f1c18c1a9c2d
reviewed_tip: 0a61637e9fd3edaba71bf7d4eab5f61dbf6a2a76
ptier: normal
ptier_why: agent-driving prose: plugin/skills/intake/references/delegate.md, plugin/skills/playbooks/references/ground/search-first.md
accepted_tip: 0a61637e9fd3edaba71bf7d4eab5f61dbf6a2a76
accepted_at: 1795753910.6
pilot_done_for: 2026-11-27T03:36:25Z
pilot_done_tip: 0a61637e9fd3edaba71bf7d4eab5f61dbf6a2a76
pilot_outcome: accepted
lane_stop: merged 2026-11-27T04:48:12Z
verified: strong
unproven: [docs, perf-typed]
---
# An untyped or general-purpose Agent or Workflow launch with no model inherits the lead's Opus: in kith 49 such agents cost $1,151 (17.7% of its $6,507 at list price). spawn.fill leaves an untyped spawn unchanged; fill haiku for it too (Opus only with a purpose: ui/design stamp), and outside bypass mode deny with the one-line fix instead of passing it on
## Raw request
> An untyped or general-purpose Agent or Workflow launch with no model inherits the lead's Opus: in kith 49 such agents cost $1,151 (17.7% of its $6,507 at list price). spawn.fill leaves an untyped spawn unchanged; fill haiku for it too (Opus only with a purpose: ui/design stamp), and outside bypass mode deny with the one-line fix instead of passing it on
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] an Agent call with no type or general-purpose and no model is filled with haiku in bypass mode and denied with the fix line otherwise; a purpose: ui stamp keeps opus — verify with `python3 plugin/tests/run.py test_spawn -k UntypedHaiku`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first: UntypedHaiku red on trunk
2. [x] spawn.fill and the PreToolUse Agent path: untyped/general-purpose gets haiku; non-bypass deny names the model to add; Workflow agent() stages likewise
## Resume here
<!-- auto -->
- 2026-11-25T09:57:21Z step 1/2: test-first: UntypedHaiku red on trunk
- git: worktree-agent-a8a29e507a71cc2c0; 6 uncommitted: plugin/lib/sampo/hooks.py, plugin/lib/sampo/spawn.py, plugin/native/crates/sampo-fast/src/main.rs, plugin/tests/test_fast_equiv.py, plugin/tests/test_native_decisions.py, plugin/tests/test_spawn.py
- touched since last checkpoint: plugin/tests/test_spawn.py, plugin/tests/test_fast_equiv.py, plugin/lib/sampo/spawn.py, plugin/tests/test_native_decisions.py, plugin/lib/sampo/hooks.py, plugin/native/crates/sampo-fast/src/main.rs
## Docs impact
docs/map/files-lib-8.md, plugin/skills/intake/references/delegate.md
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_spawn -k UntypedHaiku` → ✗ exit 1 · Ran 10 tests in 6.3s (1 jobs, 16 at a time; slowest: UntypedHaiku 0s; cpu 4.9 s) / FAILED (1 classes: test_spawn.UntypedHaiku) [ran] [tree dbcc83174b35] [world c30dcdb9a4] (2026-11-25T08:07:11Z)
- (step 2) `python3 plugin/tests/run.py test_spawn -k UntypedHaiku` → ✗ exit 1 · Ran 10 tests in 1.8s (1 jobs, 16 at a time; slowest: UntypedHaiku 0s; cpu 1.3 s) / FAILED (1 classes: test_spawn.UntypedHaiku) [ran] [tree 43b1dbcce29f] [world c30dcdb9a4] (2026-11-25T08:07:56Z)
- (ac 1) `python3 plugin/tests/run.py test_spawn -k UntypedHaiku` → exit 0 · Ran 10 tests in 1.7s (1 jobs, 16 at a time; slowest: UntypedHaiku 0s; cpu 1.2 s) / OK [ran] [tree 94a41d74e7b8] [world c30dcdb9a4] (2026-11-25T08:08:06Z)
- (step 2) `python3 plugin/tests/run.py test_spawn -k UntypedHaiku` → exit 0 · Ran 10 tests in 1.5s (1 jobs, 16 at a time; slowest: UntypedHaiku 0s; cpu 1.2 s) / OK [ran] [tree 94a41d74e7b8] [world c30dcdb9a4] (2026-11-25T08:08:13Z)
- (step 2) `python3 plugin/tests/run.py test_spawn -k UntypedHaiku` → exit 0 · Ran 10 tests in 1.4s (1 jobs, 16 at a time; slowest: UntypedHaiku 0s; cpu 1.1 s) / OK [ran] [tree e5e221d5a59b] [world c30dcdb9a4] (2026-11-25T08:14:46Z)
- (step 3) `python3 plugin/tests/run.py test_hooks -k SpawnChokepoint -k AgentFit` → exit 0 · Ran 26 tests in 3.1s (2 jobs, 16 at a time; slowest: SpawnChokepoint 2s, AgentFit 1s; cpu 3.0 s) / OK [ran] [tree e5e221d5a59b] [world c30dcdb9a4] (2026-11-25T08:14:54Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree fe8d06b3b00a] (2026-11-25T08:20:50Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree fe8d06b3b00a] (2026-11-25T08:20:50Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree fe8d06b3b00a] (2026-11-25T08:20:51Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree facdbd030a45] (2026-11-25T08:25:41Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree facdbd030a45] (2026-11-25T08:25:41Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree facdbd030a45] (2026-11-25T08:25:42Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree facdbd030a45] (2026-11-25T08:25:42Z)
- (step 1) `python3 plugin/tests/run.py test_spawn -k UntypedHaiku` → ✗ exit 1 · Ran 16 tests in 8.3s (1 jobs, 16 at a time; slowest: UntypedHaiku 0s; cpu 4.9 s) / FAILED (1 classes: test_spawn.UntypedHaiku) [ran] [tree 08fda0995a8d] [world c30dcdb9a4] (2026-11-25T08:57:14Z)
- (ac 1) `python3 plugin/tests/run.py test_spawn -k UntypedHaiku` → exit 0 · Ran 16 tests in 2.8s (1 jobs, 16 at a time; slowest: UntypedHaiku 0s; cpu 1.3 s) / OK [ran] [tree e21971d37910] [world c30dcdb9a4] (2026-11-25T08:58:02Z)
- (step 2) `python3 plugin/tests/run.py test_spawn -k UntypedHaiku` → exit 0 · Ran 16 tests in 1.7s (1 jobs, 16 at a time; slowest: UntypedHaiku 0s; cpu 1.3 s) / OK [ran] [tree e21971d37910] [world c30dcdb9a4] (2026-11-25T08:58:08Z)
- (step 2) `python3 plugin/tests/run.py test_spawn` → exit 0 · Ran 0 tests in 14.1s (0 jobs, 16 at a time; slowest: ; cpu 12.4 s); 55 more green in the cache / OK [ran] [tree d07b42bd2b52] [world c30dcdb9a4] (2026-11-25T09:00:03Z)
- (step 2) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_spawn test_hooks -k AgentFit` → ✗ exit 1 · run.py: no test matches test_spawn with -k AgentFit [ran] [tree d07b42bd2b52] [world c30dcdb9a4] (2026-11-25T09:00:08Z)
- (step 2) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_spawn` → exit 0 · Ran 55 tests in 4.4s (7 jobs, 16 at a time; slowest: SpawnChokepoint 1s, UntypedHaiku 0s, Spawn 0s; cpu 3.0 s) / OK [ran] [tree d07b42bd2b52] [world c30dcdb9a4] (2026-11-25T09:01:17Z)
- (step 2) `python3 plugin/tests/run.py test_native_decisions -k AgentCalls` → exit 0 · Ran 6 tests in 2.5s (1 jobs, 16 at a time; slowest: AgentCalls 0s; cpu 1.1 s) / OK [ran] [tree 91f2d6c6065f] [world c30dcdb9a4] (2026-11-25T09:02:47Z)
- (ac 1) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_spawn -k UntypedHaiku` → exit 0 · Ran 16 tests in 4.3s (1 jobs, 16 at a time; slowest: UntypedHaiku 0s; cpu 1.2 s) / OK [ran] [tree 91f2d6c6065f] [world c30dcdb9a4] (2026-11-25T09:02:53Z)
- (step 2) `python3 plugin/tests/run.py test_spawn -k UntypedHaiku` → exit 0 · Ran 16 tests in 1.8s (1 jobs, 16 at a time; slowest: UntypedHaiku 0s; cpu 1.3 s) / OK [ran] [tree 91f2d6c6065f] [world c30dcdb9a4] (2026-11-25T09:03:01Z)
- (step 2) `python3 plugin/tests/run.py test_hooks -k AgentFit` → exit 0 · Ran 11 tests in 3.0s (1 jobs, 16 at a time; slowest: AgentFit 1s; cpu 1.9 s) / OK [ran] [tree 91f2d6c6065f] [world c30dcdb9a4] (2026-11-25T09:03:15Z)
- (step 2) `python3 plugin/tests/run.py test_hooks -k AgentFit` → exit 0 · Ran 11 tests in 7.8s (1 jobs, 16 at a time; slowest: AgentFit 1s; cpu 2.0 s) / OK [ran] [tree 14786f6050fc] [world c30dcdb9a4] (2026-11-25T09:03:52Z)
- (step 2) `python3 plugin/tests/run.py test_hooks -k SpawnChokepoint` → exit 0 · Ran 15 tests in 3.4s (1 jobs, 16 at a time; slowest: SpawnChokepoint 1s; cpu 2.0 s) / OK [ran] [tree 14786f6050fc] [world c30dcdb9a4] (2026-11-25T09:03:57Z)
- (step 2) `python3 plugin/tests/run.py test_spawn -k UntypedHaiku` → exit 0 · Ran 16 tests in 2.0s (1 jobs, 16 at a time; slowest: UntypedHaiku 0s; cpu 1.2 s) / OK [ran] [tree 14786f6050fc] [world c30dcdb9a4] (2026-11-25T09:04:00Z)
- (step 2) `cargo check --manifest-path plugin/native/crates/sampo-fast/Cargo.toml --offline` → exit 0 · Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.01s [ran] [tree 14786f6050fc] [world c30dcdb9a4] (2026-11-25T09:04:10Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 14786f6050fc] (2026-11-25T09:09:24Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 14786f6050fc] (2026-11-25T09:09:24Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 14786f6050fc] (2026-11-25T09:10:23Z)
- (audit operator) `fm audit run (cached verdict)` → ok [tree 14786f6050fc] (2026-11-25T09:10:24Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 276ded2cebae] (2026-11-25T09:15:37Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 276ded2cebae] (2026-11-25T09:15:37Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 276ded2cebae] (2026-11-25T09:49:07Z)
- (audit operator) `fm audit run (cached verdict)` → ok [tree 276ded2cebae] (2026-11-25T09:49:08Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 1ce8bff4a88b] (2026-11-25T09:53:17Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 1ce8bff4a88b] (2026-11-25T09:53:17Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 1ce8bff4a88b] (2026-11-25T09:53:17Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 1ce8bff4a88b] (2026-11-25T09:53:18Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 1ce8bff4a88b] (2026-11-25T09:54:16Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 1ce8bff4a88b] (2026-11-25T09:54:17Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 1ce8bff4a88b] (2026-11-25T09:54:17Z)
- (ac 1) `python3 plugin/tests/run.py test_spawn -k UntypedHaiku` → exit 0 · Ran 20 tests in 6.0s (1 jobs, 16 at a time; slowest: UntypedHaiku 0s; cpu 5.1 s) / OK [ran] [tree 2b92a3b6db9f] [world c30dcdb9a4] (2026-11-25T09:56:28Z)
- (step 1) `python3 plugin/tests/run.py test_spawn -k UntypedHaiku` → exit 0 · Ran 20 tests in 1.6s (1 jobs, 16 at a time; slowest: UntypedHaiku 0s; cpu 1.2 s) / OK [ran] [tree 18e24c9df191] [world c30dcdb9a4] (2026-11-25T09:58:09Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 18e24c9df191] (2026-11-25T10:06:32Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 18e24c9df191] (2026-11-25T10:06:32Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 18e24c9df191] (2026-11-25T10:06:33Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree 18e24c9df191] (2026-11-25T12:33:08Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 18e24c9df191] (2026-11-25T12:33:09Z)
- (audit operator) `fm audit run (cached verdict)` → ok [tree 18e24c9df191] (2026-11-25T12:33:09Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 18e24c9df191] (2026-11-25T19:41:02Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 18e24c9df191] (2026-11-25T19:41:02Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 18e24c9df191] (2026-11-25T19:41:02Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 18e24c9df191] (2026-11-25T19:41:02Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree 18e24c9df191] (2026-11-25T21:12:22Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 18e24c9df191] (2026-11-25T21:12:22Z)
- (audit operator) `fm audit run (cached verdict)` → ok [tree 18e24c9df191] (2026-11-25T21:12:22Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree 18e24c9df191] (2026-11-25T21:12:22Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 18e24c9df191] (2026-11-25T22:17:34Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 18e24c9df191] (2026-11-26T03:43:12Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 18e24c9df191] (2026-11-26T03:43:12Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 18e24c9df191] (2026-11-26T03:43:13Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 18e24c9df191] (2026-11-26T03:43:13Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree 18e24c9df191] (2026-11-26T22:41:14Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 18e24c9df191] (2026-11-26T22:41:14Z)
- (audit operator) `fm audit run (cached verdict)` → ok [tree 18e24c9df191] (2026-11-26T22:41:15Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree 18e24c9df191] (2026-11-26T22:41:15Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 18e24c9df191] (2026-11-27T01:44:38Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 18e24c9df191] (2026-11-27T01:44:39Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 18e24c9df191] (2026-11-27T01:44:39Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree c06ea63de5e0] (2026-11-27T02:44:47Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree c06ea63de5e0] (2026-11-27T02:46:36Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree c06ea63de5e0] (2026-11-27T02:46:36Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree f1c18c1a9c2d] (2026-11-27T03:41:34Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree f1c18c1a9c2d] (2026-11-27T03:41:34Z)
- (audit intent) `fm audit run (findings deferred to T-7129)` → ok [tree f1c18c1a9c2d] (2026-11-27T04:31:45Z)
- (audit adversary) `fm audit run (findings deferred to T-7129)` → ok [tree f1c18c1a9c2d] (2026-11-27T04:31:46Z)
- (audit maintainer) `fm audit run (findings deferred to T-7129)` → ok [tree f1c18c1a9c2d] (2026-11-27T04:31:46Z)
- (ac 1) `python3 plugin/tests/run.py test_spawn -k UntypedHaiku` → exit 0 · Ran 24 tests in 2.6s (1 jobs, 16 at a time; slowest: UntypedHaiku 0s; cpu 1.4 s) / OK [ran] [tree 22ae5921c7d6] [world c30dcdb9a4] (2026-11-27T04:48:37Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 0a61637e9)` → as recorded before the merge, after lane tip 0a61637e9 [tree 22ae5921c7d6] (2026-11-27T04:48:37Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 0a61637e9)` → as recorded before the merge, after lane tip 0a61637e9 [tree 22ae5921c7d6] (2026-11-27T04:48:37Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 0a61637e9)` → as recorded before the merge, after lane tip 0a61637e9 [tree 22ae5921c7d6] (2026-11-27T04:48:37Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 0a61637e9)` → as recorded before the merge, after lane tip 0a61637e9 [tree 22ae5921c7d6] (2026-11-27T04:48:37Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 0a61637e9)` → as recorded before the merge, after lane tip 0a61637e9 [tree 22ae5921c7d6] (2026-11-27T04:48:37Z)
## Log
- 2026-11-25T07:58:48Z created
- 2026-11-25T08:05:02Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6308.builder.md
- 2026-11-25T08:05:27Z focused
- 2026-11-25T08:05:27Z predicted from its closes: 26 min, 1 attempt(s)
- 2026-11-25T08:16:05Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, lenses
- 2026-11-25T08:25:44Z lane pilot: changes needed: intent after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-25T08:51:46Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-aa379d2024f1e36bb removed, work kept on worktree-agent-aa379d2024f1e36bb (forced: builder returned at its last report (in-process builders share the lead's session, so it reads as alive); the pilot ended changes_asked and holds nothing)
- 2026-11-25T08:51:49Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6308.builder.md
- 2026-11-25T08:55:12Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a5b6f763b03573d7a: its start point is now this checkout's (was 77f208e22); work done in the other is not in this diff
- 2026-11-25T08:55:12Z focused
- 2026-11-25T09:04:29Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-25T09:09:29Z lane pilot: changes needed: intent, adversary, maintainer with no fix round run (the lane's file plugin/native/target/debug/build/sampo-fast-85615836dd6c7738/build-script-build has several hard links (an edit would reach another path)); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-25T09:49:09Z focused
- 2026-11-25T09:53:29Z steer: round-2: cover untyped Workflow launches the same way (fill haiku in bypass, deny with the fix line otherwise); make the native agent_ok judge 'untyped' exactly as spawn.untyped_type does (fork, sampo:/foreman: prefixes, any case) with a parity case in test_fast_equiv; add the CHANGELOG line; the LOWs on inherit/fork scope: keep inherit=no model (it inherits the lead's Opus, the cost this task stops)
- 2026-11-25T09:53:30Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a5b6f763b03573d7a removed, work kept on worktree-agent-a5b6f763b03573d7a (forced: the pilot's review ended changes_asked after its fix round; the builder returned long ago (T-6305 class))
- 2026-11-25T09:53:33Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6308.builder.md
- 2026-11-25T09:53:42Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a8a29e507a71cc2c0: its start point is now this checkout's (was 44c6b73cd); work done in the other is not in this diff
- 2026-11-25T09:53:42Z focused
- 2026-11-25T09:54:18Z lane pilot: tip moved during review (lane was at 61c8b590a8b3, now 61c8b590a8b3); nothing accepted, rerun the pilot
- 2026-11-25T09:59:14Z lane pilot: not awaiting a merge (still running, parked, or its last merge failed)
- 2026-11-25T09:59:34Z decision (ANDON answered): an untyped Workflow stage is denied in every mode, bypass included, with the haiku fix line; a PreToolUse rewrite of a script is fragile, and one denied launch costs a retry where an Opus stage costs the leak this task stops
- 2026-11-26T23:46:23Z lane pilot: reviewed at 81170142019a, changes needed: waiting for the builder's next commit
- 2026-11-27T00:32:02Z lane pilot: reviewed at 81170142019a, changes needed: waiting for the builder's next commit
- 2026-11-27T01:18:42Z lane pilot: reviewed at 81170142019a, changes needed: waiting for the builder's next commit
- 2026-11-27T02:38:47Z lane pilot: a headless agent resolved the changes the review asked for; it returns to the review
- 2026-11-27T02:44:48Z lane pilot: changes needed: intent, adversary, operator, maintainer with no fix round run (the lane's file plugin/native/target/debug/build/sampo-fast-85615836dd6c7738/build-script-build has several hard links (an edit would reach another path)); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-27T03:36:25Z lane pilot: a headless agent resolved the changes the review asked for; it returns to the review
- 2026-11-27T03:41:37Z lane pilot: changes needed: intent, adversary, maintainer with no fix round run (the lane's file plugin/native/target/debug/build/sampo-fast-85615836dd6c7738/build-script-build has several hard links (an edit would reach another path)); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-27T03:49:19Z lane pilot: lane pilot resolve gave up on the changes the review asked for after 2 tries (causes: unknown, unknown): the lane waits for a person
- 2026-11-27T04:48:12Z merged worktree-agent-a8a29e507a71cc2c0 in merge train
- 2026-11-27T04:48:54Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-27T04:49:02Z done
- 2026-11-27T04:49:02Z land: close commit pending
- 2026-11-27T04:59:38Z committed 9bd2c797a (1 file)
- 2026-11-27T04:59:40Z land: close committed
- 2026-11-27T04:59:40Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a8a29e507a71cc2c0
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6200 [RESEARCH M, active, 3 steps] Kith session cost post-mortem: mine kith's whole session (2.4 GB of transcripts) for where its usage went, fix each cause in Sampo f…
- T-5768 [PERFORMANCE L, planned, 3 steps] One spawn chokepoint for the Agent tool. A PreToolUse rule fills a missing model from…
- T-6101 [FEATURE M, done, 2 steps] Haiku is the default Claude model everywhere Sampo picks one: the builder route… — lesson: a default that several readers each spell ou…
- decision 2026-11-04: [cites: user steer 2026-11-04: MOON CATALOGUE AT SCALE: grow the Moons catalogue to 10,000 candidate moons, all about what Sampo can do for its user…
- similar past tasks were M: consider --tier M
## Close fields
CHANGELOG: An Agent or Workflow launch that names no type or model runs on Haiku in bypassPermissions (Opus only with a purpose: ui stamp) and is denied with the model to add in other modes (T-6308).
TITLE: Untyped Agent launches fill haiku in bypass and are denied with the model to add otherwise (T-6308)
LESSON: A launch with no model inherits the session's Opus, so the dearest model does the cheapest work; name the model at the call or let the spawn table fill it.
NUMBERS: none: no run measured spend here; the brief's kith figure ($1,151 of $6,507) is not re-measured
DOCS: docs/map/files-lib-8.md, plugin/skills/intake/references/delegate.md
LENSES: cost: one regex scan of the prompt plus an env read per Agent call, ~100 agents, negligible; error: untyped_model and fill never raise, and _spawn_rule fails open (logs and lets the call through); races: none, a pure function of the payload; test: test_outside_bypass_an_untyped_spawn_is_denied_with_the_one_line_fix fails without the change; input: prompt text and subagent_type are untrusted, and a prompt can choose opus through its purpose stamp (a cost choice, not a safety gate).
## Measurements
none: no run measured spend here; the brief's kith figure ($1,151 of $6,507) is not re-measured
## Lessons
- A launch with no model inherits the session's Opus, so the dearest model does the cheapest work; name the model at the call or let the spawn table fill it.
## Files touched
- plugin/tests/test_spawn.py
- plugin/lib/sampo/spawn.py
- plugin/lib/sampo/hooks.py
- plugin/tests/test_hooks.py
- docs/map/files-lib-8.md
- plugin/skills/intake/references/delegate.md
- plugin/skills/playbooks/references/ground/search-first.md
- plugin/native/crates/sampo-fast/src/main.rs
- plugin/tests/test_native_decisions.py
- plugin/tests/test_fast_equiv.py
- ANDON.md
