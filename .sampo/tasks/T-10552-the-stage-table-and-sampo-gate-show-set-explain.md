---
id: T-10552
type: FEATURE
tier: M
status: active
priority: normal
scope: [plugin/lib/sampo/hitl.py, plugin/lib/fmhitl.py, plugin/lib/sampo/cli.py, plugin/tests/test_hitl_policy.py, MASTER.md, docs/map/files-lib-8.md]
depends_on: []
source: user
created: 2026-12-03T19:07:05Z
updated: 2026-12-04T01:07:29Z
asked: derived
parent: T-10494
big_key: c1
big_sig: 07145cfc
harness_plan: big
builder: 2026-12-04T00:44:38Z
builder_model: haiku
big_base: 52d370569bfbd8255ba6fb6153b03fd5a2ef6b4e
builder_proc: archbox-hardened|pid:[4026531836]|4374|1448734
lane: ~/.claude/foreman/.claude/worktrees/wf_6d4234eb-e87-114
lane_branch: worktree-wf_6d4234eb-e87-114
base: 52d370569bfbd8255ba6fb6153b03fd5a2ef6b4e
base_tree: 241c7cf1b43de099d5a28e5842588c15fa7dbaed
predict_minutes: 43
predict_attempts: 1
plan0_at: 2026-12-04T00:58:08Z
plan0_scope: [plugin/lib/sampo/hitl.py, plugin/lib/fmhitl.py, plugin/lib/sampo/cli.py, plugin/tests/test_hitl_policy.py, MASTER.md, docs/map/files-lib-8.md]
lane_started: 2026-12-04T00:58:28Z
---
# The stage table and sampo gate show, set, explain
## Raw request
> Child c1 of T-10494 (A human in the loop at any point, or fully automatic: per stage (intake, plan, build,…): The stage table and sampo gate show, set, explain
> CONTEXT: the user, 2026-12-03: "and stuff from things like grokbot, etc. not specific to code, etc. integrations wtih a bunch of things, able to granularly configure everything, humans in the loop at any point, or fully automatic, etc." Asked right after "what about all of the features? like that multi machine/organization stuff?" (T-6407 Sampo Factory, T-4311 other machines).
## Interpretation
T-10494's Design, the interfaces this child touches:
- note: existing, done: guard categories and grants, and sampo ask raising a permission prompt that only the user's next typed prompt decides (plugin/lib/sampo/cli.py:6767 cmd_ask, plugin/lib/sampo/hooks.py:3020 pending_approvals, :6557 _grant, plugin/lib/sampo/grants.py); this stays the only way to grant a guard category and is never replaced: the stage table is a second, softer layer above it and the stricter of the two always wins (a stage set to auto never opens a guard door).
- note: existing, done: doors sorts steps into two-way and one-way doors (plugin/lib/sampo/doors.py); sampo decide records defaults with --kind costly|outward for the final report (cli.py:7073 cmd_decide); the away summary on return (plugin/lib/sampo/away.py); the ledger and sampo trace (plugin/lib/sampo/ledger.py, core.py:5337 ledger_events); the settings schema of the two UIs (plugin/lib/sampo/settings.py). Children reuse these and build only the stage table, the ask record, the waiting, the channels, the digest, the rules and the drafts.
- interface: hitl.policy_for(p, stage, task=None) -> {"mode": "auto"|"ask"|"notify"|"off", "timeout": seconds, "on_timeout": "pause"|"deny"|"proceed", "channels": [names], "why": [layer lines]}: the one function every stage asks, in plugin/lib/sampo/hitl.py
- note: companions: every new module adds an old-path shim in plugin/lib/ (fmhitl.py, fmhitlchan.py, fmhitlrules.py, fmhitldraft.py; test_rename_aliases wants one), one MASTER.md bullet (test_docs wants one per module) and a docs/map entry in docs/map/files-lib-8.md; the child that adds the module does all three, which is why the children are ordered in one chain.
## Assumptions (confidence)
## Acceptance criteria
- [ ] policy_for returns auto, ask, notify or off for each of the seven stages, taking the task key over the project over the machine profile over the default the autonomy level implies, ask winning over auto and an organization floor only tightening, refuses off for build and land, and sampo gate set, show and explain read and write it and name the deciding layer — verify with `python3 plugin/tests/run.py test_hitl_policy`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
Blast radius (sampo graph blast): co-changes CHANGELOG.md, plugin/lib/sampo/lanes.py, plugin/tests/test_audit.py, plugin/lib/sampo/core.py, plugin/tests/test_lanes.py; past FIXes T-10053, T-6188, T-6449, T-6677, T-6723.
## Execution prompt
## Steps
1. [ ] failing tests over a fixture project, one case per layer pair and per refusal
2. [ ] plugin/lib/sampo/hitl.py with STAGES, MODES, policy_for and its layer reader (meta key stages, profile key, task key stage_<name>); the gate verb registered lazily in cli.py; its fmhitl.py shim, MASTER.md bullet and docs/map entry  <- CURRENT
## Resume here
<!-- auto -->
- 2026-12-04T01:03:01Z step 2/2: plugin/lib/sampo/hitl.py with STAGES, MODES, policy_for and its layer reader (meta key stages, profile key, task key stage_<name>); the gate verb registered lazily in cli.py; its fmhitl.py shim, MASTER.md bullet and docs/map entry
- git: worktree-wf_6d4234eb-e87-114; 2 uncommitted: plugin/lib/sampo/hitl.py, plugin/tests/test_hitl_policy.py
- touched since last checkpoint: plugin/tests/test_hitl_policy.py, plugin/lib/sampo/hitl.py
## Docs impact
## Verification evidence
- (ac 1) `nice -n 15 python3 plugin/tests/run.py test_hitl_policy` → ✗ exit 1 · Ran 35 tests in 77.6s (7 jobs, 16 at a time; slowest: Cli 2s, Defaults 1s, Refusals 1s; cpu 9.3 s; waited 60 s of 78 s wall for a slot (77%), 199 s summed over jobs) / FAILED (1 classes: test_hitl_policy.Cli) [ran] [tree 8fb7642ccc2f] [world c30dcdb9a4] (2026-12-04T01:05:30Z)
- (ac 1) `nice -n 15 python3 plugin/tests/run.py test_hitl_policy` → ✗ exit 1 · Ran 36 tests in 15.2s (7 jobs, 16 at a time; slowest: Cli 2s, Layers 1s, Fields 1s; cpu 8.8 s; waited 6 s of 15 s wall for a slot (39%), 19 s summed over jobs) / FAILED (1 classes: test_hitl_policy.Cli) [ran] [tree 1d24cf437b4e] [world c30dcdb9a4] (2026-12-04T01:07:29Z)
## Log
- 2026-12-03T19:07:05Z created
- 2026-12-04T00:44:38Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-10552.builder.md
- 2026-12-04T00:58:08Z focused
- 2026-12-04T00:58:08Z predicted from its closes: 43 min, 1 attempt(s)
- 2026-12-04T00:58:21Z focused
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-10559 [FEATURE M, planned, 2 steps] One action log and the doctor checks
- T-10556 [FEATURE M, planned, 2 steps] Notify after, the digest and the absent user
- T-10553 [FEATURE M, planned, 2 steps] An ask files a card and only a human answers it
- decision 2026-11-26: [confidence: 90%] Snapshot before a one-way step: T-6118: test first, plugin/tests/test_judgment.py class T6118ProseIsNotACommand: the step 'Run rm …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_check.py, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_rules.py, plugin/tests/test_affected_symbols.py, plugin/test…
## Preflight
Changed in scope since this was planned (2026-12-03): plugin/lib/sampo/cli.py; re-ground the plan against them before editing
