---
id: T-5680
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-22T06:09:12Z
updated: 2026-11-22T18:32:06Z
rival_at: 2026-11-22T06:17:59Z
rival_split: true
builder_model: haiku
base: 91d6c91699e50cc4dc1a9b07e3f2feea4774b8a8
base_tree: 0ab6f6078ba0d104f4f3b22bacfc5291b4bbeabd
predict_minutes: 44
predict_attempts: 1
plan0_at: 2026-11-22T06:26:50Z
plan0_scope: []
changes_asked: a462b1f14c9f9d741
changes_asked_at: 2026-11-22T06:52:23Z
changes_asked_tree: d520e40d9a66
builder_returned: 2026-11-22T07:10:02Z
reviewed_tip: b8c19a8048a5d46a5c78e4172685a0510931eb87
accepted_at: 1795331463.7
lane_stop: merged 2026-11-22T08:00:16Z
ptier: risky
ptier_why: sensitive: plugin/hooks/hooks.json; hook, guard, schema or migration path: plugin/hooks/hooks.json
verified: strong
unproven: [docs, meaning, perf-typed]
---
# Workflow stages typed and capped: refuse a Workflow agent() stage with no agentType and…
## Raw request
> PERFORMANCE: Workflow stages typed and capped: refuse a Workflow agent() stage with no agentType and no model on Opus, and give every stage a maxTurns; 13 untyped Opus review stages used 101.6 Mtok in 12 minutes on 11-18. T-5497 only warns today
> CONTEXT: the user 2026-11-22: "automate as much as possible with cards, hooks, etc. So you dont get fed unnecessary context and waste turns, same with builders" and "pedal to the metal". Mined from 331 subagent transcripts (2026-11-18 to 11-21) in ~/.cache/claude-ops/automation-builders.md; savings in Mtok a day of cache reads, ~170 a day in all.
## Interpretation
Reading 1 (chosen): refuse (deny, exit 2) a Workflow tool call whose script has an agent(...) stage that names no agentType and no model, because such a stage inherits the session's Opus. Two corrections to the task text: (1) nothing warns today: T-5497 is still 'planned' and hooks.py has no Workflow branch; the PreToolUse Agent/Task branch (hooks.py:3205-3213) only calls budget.check_subagent, and hooks.json:34 does not match the Workflow tool at all, so the hook never runs for it. (2) 'give every stage a maxTurns' cannot be a per-stage script option: Workflow agent() takes label, phase, schema, model, effort, isolation, agentType only (workflow-authoring reference). The cap is carried by the agent type's own frontmatter maxTurns (fm-reviewer 40, fm-recon 40, fm-scout 20, fm-debugger 30, fm-reproducer 40; fm-builder has none). So 'capped' = the stage's type must be one with a maxTurns, and fm-builder.md gets one. The hook reads the script from tool_input.script, or the file at tool_input.scriptPath, or the saved workflow named in tool_input.name (plugin/workflows/*.js), and scans each agent( call's options literal; a spread-only opts (review.js:80 { ...opts, agentType }) counts as typed when that call names agentType.
Reading 2 (ruled out): also deny Agent/Task calls with no subagent_type: that is T-5497 (warn) and T-5681 (lean fixer types). Ruled out here: the Workflow branch only.
Reading 3 (ruled out): warn only. Ruled out: T-5497's warning did not stop 13 untyped Opus stages (101.6 Mtok in 12 minutes); the user asked for a refusal.
## Assumptions (confidence)
## Acceptance criteria
- [x] a Workflow payload whose script has an agent() stage with no agentType and no model is denied naming the fix; stages with agentType sampo:fm-* or model haiku/sonnet pass; the shipped ideas.js and review.js pass — verify with `python3 plugin/tests/run.py test_workflow_stages`
- [x] every sampo:fm-* agent type file has a maxTurns, hooks.json matches Workflow, and doctor still accepts the agents — verify with `python3 plugin/tests/run.py test_workflow_stages test_doctor`
## Non-goals
The request's clause 'T-5497 only warns today': there is no warning in the tree (T-5497 is still planned, hooks.py has no Workflow or Agent type check), so nothing is replaced; T-5497's own Agent/Task warning stays its work and is not built here. No Agent/Task-tool check (T-5497 warns on those, T-5681 adds sampo:fm-fixer and fm-resolver types: if T-5497 lands first this reuses its type table, else it defines the table in budget.py for T-5497 to reuse). No change to the shipped plugin/workflows/ideas.js and review.js beyond what the new check needs to pass (review.js:68 names agentType 'general-purpose' with effort low and no maxTurns: retype it to sampo:fm-scout). No new module (a new lib module trips the repo-shape classes). No per-stage maxTurns in scripts: the Workflow API has none.
## Approach (options → choice → why)
Options:
A. In the PreToolUse path add a 'Workflow' branch beside the Agent/Task one (hooks.py:3205): budget.workflow_problems(tool_input) (new function in plugin/lib/sampo/budget.py next to check_subagent, budget.py:467) returns the stages to refuse; the hook prints a deny with the fix named (agentType 'sampo:fm-scout' for lookups, 'sampo:fm-reviewer' for review, 'sampo:fm-recon' for research, 'sampo:fm-builder' to build; or model 'haiku'|'sonnet') like the existing deny JSON at hooks.py:3225-3231; add Workflow to the matcher at plugin/hooks/hooks.json:34; add maxTurns to plugin/agents/fm-builder.md (doctor.py:482 already validates the key). Fails if: Claude Code does not run PreToolUse hooks for the Workflow tool (then the matcher is dead: the test must feed the hook a Workflow payload directly, and the brief records that live behaviour is unverified), or the regex scan misreads an opts object built dynamically.
B. Lint the scripts only in a doctor check (doctor.py:1510 style) over plugin/workflows/*.js. Fails if: the user's ad-hoc inline Workflow scripts (the 13 untyped Opus stages) are never seen, which is the whole problem.
C. use what exists: reuse workflowlint.py's reader. Fails if: it parses GitHub workflow YAML, not JavaScript, so nothing is reusable.
D. do less: print the warning T-5497 describes. Fails if: it repeats what already failed to stop the spend.
Choice A (78%): the only place that sees inline scripts before they run; the unverified part is whether the harness fires the hook for Workflow, so step 1 writes the test against the hook function and step 4 names the live check for the lead to do once. Tests: plugin/tests/test_workflow_stages.py (new, fixture like test_hooks_subagent.py) plus test_hooks.py, test_workflows.py, test_workflow_lint.py green.
## Risks and rollback
Risk: a false refusal stops a legitimate workflow: the denial names the one-line fix, and a stage with an explicit model other than opus passes. Risk: scripts built dynamically (agent(p, opts) with opts from a variable) are unreadable by a scan: refuse only a call whose literal opts show neither key and no spread/variable; leave unknowns allowed. Rollback: revert; remove Workflow from the matcher.
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/train.py; past FIXes T-4544, T-4826, T-5475.
## Execution prompt
## Steps
1. [x] TEST first plugin/tests/test_workflow_stages.py: payloads {script:..}, {scriptPath:..}, {name:'review'}; untyped, typed, model-only, spread-opts, dynamic opts; the two shipped scripts clean; every plugin/agents/fm-*.md has maxTurns; hooks.json PreToolUse matcher contains Workflow.
2. [x] budget.py:467 workflow_problems(tool_input): script text from script, scriptPath or plugins/workflows/<name>.js; one scan of agent( call option literals for agentType and model; return [(label or line, fix)].
3. [x] hooks.py:3205: 'Workflow' branch calls it and prints the deny JSON (shape at hooks.py:3225); hooks.json:34 matcher gains Workflow; plugin/agents/fm-builder.md gains maxTurns; plugin/workflows/review.js:68 retyped.
4. [x] note in the task Log the one live check for the lead: run a tiny untyped Workflow once and confirm the denial appears (the harness firing the hook for Workflow is the unverified link).
## Resume here
<!-- auto -->
- 2026-11-22T06:56:15Z step 1/4: TEST first plugin/tests/test_workflow_stages.py: payloads {script:..}, {scriptPath:..}, {name:'review'}; untyped, typed, model-only, spread-opts, dynamic opts; the two shipped scripts clean; every plugin/agents/fm-*.md has maxTurns; hooks.json PreToolUse matcher contains Workflow.
- git: worktree-agent-aedee074d98126de8; 1 uncommitted: plugin/tests/test_workflow_stages.py
- touched since last checkpoint: plugin/tests/test_workflow_stages.py
## Docs impact
none: the change is in the hook, the workflows and one agent file; no doc describes the stage options
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_workflow_stages` → ✗ exit 1 · Ran 29 tests in 13.1s (5 jobs, 16 at a time; slowest: StageCheck 0s, Hooks 0s, AgentFiles 0s; cpu 7.0 s) / FAILED (5 classes: test_workflow_stages.StageCheck, test_workflow_stages.Hooks, test_workflow_stages.AgentFiles, test_workflow_stages.ShippedScripts, test_workflow_stages.AgentTypes) [ran] [tree ed1517d4d208] [world c30dcdb9a4] (2026-11-22T06:29:53Z)
- (ac 1) `python3 plugin/tests/run.py test_workflow_stages` → ✗ exit 1 · ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^ / AssertionError: Regex didn't match: '(?m)^maxTurns: [1-9][0-9]*$' not found in '---\nname … m. sampo verbs\n  run from your worktree act on your lane (T-1196: builders hit 31 isolation refusals by leaving it). Bare `sampo` (or\n  `fm`) from your worktree re-runs your lane\'s own plugin/bin (T-2843); if its stderr line doesn\'t name your worktree,\n  use `python3 plugin/bin/sampo` for every sampo call (a bare one lints and writes the main install\'s files).\n- Test-first; record each step: `sampo task evidence <ID> --step N --run "<cm [ran] [tree bc08361558d7] [world c30dcdb9a4] (2026-11-22T06:32:31Z)
- (ac 1) `python3 plugin/tests/run.py test_workflow_stages` → exit 0 · Ran 29 tests in 23.8s (5 jobs, 16 at a time; slowest: StageCheck 0s, AgentFiles 0s, AgentTypes 0s; cpu 7.7 s; waited 15 s of 24 s wall for a slot (63%), 25 s summed over jobs) / OK [ran] [tree d520e40d9a66] [world c30dcdb9a4] (2026-11-22T06:33:43Z)
- (step 3) `python3 plugin/tests/run.py test_workflow_stages` → exit 0 · Ran 29 tests in 23.8s (5 jobs, 16 at a time; slowest: StageCheck 0s, AgentFiles 0s, AgentTypes 0s; cpu 7.7 s; waited 15 s of 24 s wall for a slot (63%), 25 s summed over jobs) / OK [ran] [tree d520e40d9a66] [world c30dcdb9a4] (2026-11-22T06:33:43Z)
- (step 2) `python3 plugin/tests/run.py test_workflow_stages` → exit 0 · Ran 0 tests in 4.0s (0 jobs, 16 at a time; slowest: ; cpu 2.9 s); 29 more green in the cache / OK [ran] [tree d520e40d9a66] [world c30dcdb9a4] (2026-11-22T06:33:53Z)
- (ac 1) `python3 plugin/tests/run.py test_workflow_stages test_hooks test_workflows test_workflow_lint test_doctor` → exit 0 · run.py: waiting for a CPU slot, 5 s / run.py: got a CPU slot after 76 s [ran] [tree d520e40d9a66] [world c30dcdb9a4] (2026-11-22T06:36:56Z)
- (ac 2) `python3 plugin/tests/run.py test_workflow_stages test_hooks test_workflows test_workflow_lint test_doctor` → exit 0 · run.py: waiting for a CPU slot, 5 s / run.py: got a CPU slot after 76 s [ran] [tree d520e40d9a66] [world c30dcdb9a4] (2026-11-22T06:36:56Z)
- (step 4) `python3 plugin/tests/run.py test_workflow_stages test_hooks test_workflows test_workflow_lint test_doctor` → exit 0 · run.py: waiting for a CPU slot, 5 s / run.py: got a CPU slot after 76 s [ran] [tree d520e40d9a66] [world c30dcdb9a4] (2026-11-22T06:36:56Z)
- (step 3) `python3 plugin/tests/run.py test_workflow_stages test_hooks test_workflows test_workflow_lint test_doctor` → exit 0 · Ran 113 tests in 157.8s (51 jobs, 16 at a time; slowest: Fits 8s, LockProbe 8s, Probes 2s; cpu 47.4 s; waited 140 s of 158 s wall for a slot (89%), 781 s summed over jobs); 622 more green in the cache / OK [ran] [tree d520e40d9a66] [world c30dcdb9a4] (2026-11-22T06:44:32Z)
- (ac 1) `python3 plugin/tests/run.py test_workflow_stages` → ✗ exit 1 · Ran 41 tests in 12.7s (5 jobs, 16 at a time; slowest: StageCheck 1s, AgentFiles 0s, AgentTypes 0s; cpu 7.7 s) / FAILED (3 classes: test_workflow_stages.StageCheck, test_workflow_stages.AgentFiles, test_workflow_stages.Hooks) [ran] [tree 1a5f72dc2c06] [world c30dcdb9a4] (2026-11-22T06:55:39Z)
- (ac 1) `python3 plugin/tests/run.py test_workflow_stages` → exit 0 · Ran 41 tests in 29.7s (5 jobs, 16 at a time; slowest: AgentFiles 0s, AgentTypes 0s, Hooks 0s; cpu 7.8 s; waited 20 s of 30 s wall for a slot (68%), 85 s summed over jobs) / OK [ran] [tree edf945ba4cbd] [world c30dcdb9a4] (2026-11-22T07:02:00Z)
- (step 3) `python3 plugin/tests/run.py test_workflow_stages test_doctor test_workflows test_workflow_lint` → exit 0 · Ran 197 tests in 91.2s (64 jobs, 16 at a time; slowest: ViewsRepair 14s, LockProbe 13s, Fits 9s; cpu 68.9 s; waited 70 s of 91 s wall for a slot (76%), 723 s summed over jobs); 86 more green in the cache / OK [ran] [tree edf945ba4cbd] [world c30dcdb9a4] (2026-11-22T07:03:37Z)
- (step 3) `python3 plugin/tests/run.py test_workflow_stages test_doctor test_workflows test_workflow_lint` → exit 0 · Ran 239 tests in 154.9s (69 jobs, 16 at a time; slowest: ViewsRepair 16s, LockProbe 8s, Fits 7s; cpu 70.9 s; waited 136 s of 155 s wall for a slot (88%), 1227 s summed over jobs); 45 more green in the cache / OK [ran] [tree b9415a5db05d] [world c30dcdb9a4] (2026-11-22T07:06:49Z)
- (audit intent) `read the brief's criteria against the lane's final diff` → untyped Workflow stages refused; builder maxTurns 320 from the p90/max data [tree b9415a5db05d] (2026-11-22T07:11:02Z)
- (audit adversary) `checked the reviewer's HIGH/MED findings against the final commit` → regex literals lexed; open string/template/comment at EOF fails closed; dynamic types need an fm literal; spreads read or refused [tree b9415a5db05d] (2026-11-22T07:11:02Z)
- (audit edge) `walked the tests for empty, oversized and odd inputs` → relative and ~ scriptPath via payload cwd; unknown name refused; escaped identifiers refused [tree b9415a5db05d] (2026-11-22T07:11:02Z)
- (audit operator) `read the output and refusals a user sees` → labels printable ASCII; deny names the stage [tree b9415a5db05d] (2026-11-22T07:11:02Z)
- (audit maintainer) `read the touched functions for clarity and shared helpers` → known holes named in the docstring; live harness key check is a residual [tree b9415a5db05d] (2026-11-22T07:11:03Z)
- (ac 1) `python3 plugin/tests/run.py test_workflow_stages` → exit 0 · Ran 1 tests in 9.8s (1 jobs, 16 at a time; slowest: AgentTypes 0s; cpu 7.2 s); 41 more green in the cache / OK [ran] [tree 1de3fa781d93] [world c30dcdb9a4] (2026-11-22T08:21:28Z)
- (ac 2) `python3 plugin/tests/run.py test_workflow_stages test_doctor` → ✗ exit 1 · Ran 120 tests in 141.6s (47 jobs, 16 at a time; slowest: ViewsRepair 9s, LockProbe 7s, Fits 7s; cpu 52.8 s; waited 39 s of 142 s wall for a slot (28%), 481 s summed over jobs); 117 more green in the cache; joined 2 (4 tests green in a run beside this one) / FAILED (2 classes: test_doctor.Checks, test_doctor.CodeTreeDocs) [ran] [tree 1de3fa781d93] [world c30dcdb9a4] (2026-11-22T08:21:28Z)
- (ac 2) `python3 plugin/tests/run.py test_workflow_stages test_doctor` → ✗ exit 1 · Ran 230 tests in 38.2s (69 jobs, 16 at a time; slowest: ViewsRepair 11s, LockProbe 8s, Fits 8s; cpu 65.4 s; waited 10 s of 38 s wall for a slot (27%), 102 s summed over jobs); 4 more green in the cache / FAILED (1 classes: test_doctor.CodeTreeDocs) [ran] [tree 595cc0981255] [world c30dcdb9a4] (2026-11-22T11:54:42Z)
- (ac 2) `python3 plugin/tests/run.py test_workflow_stages test_doctor` → exit 0 · Ran 231 tests in 24.3s (70 jobs, 16 at a time; slowest: ViewsRepair 7s, Fits 6s, LockProbe 6s; cpu 60.1 s); 4 more green in the cache / OK [ran] [tree 14fcf7ea218f] [world c30dcdb9a4] (2026-11-22T18:31:41Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b8c19a804)` → as recorded before the merge, after lane tip b8c19a804 [tree 14fcf7ea218f] (2026-11-22T18:31:41Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b8c19a804)` → as recorded before the merge, after lane tip b8c19a804 [tree 14fcf7ea218f] (2026-11-22T18:31:41Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b8c19a804)` → as recorded before the merge, after lane tip b8c19a804 [tree 14fcf7ea218f] (2026-11-22T18:31:41Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b8c19a804)` → as recorded before the merge, after lane tip b8c19a804 [tree 14fcf7ea218f] (2026-11-22T18:31:41Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b8c19a804)` → as recorded before the merge, after lane tip b8c19a804 [tree 14fcf7ea218f] (2026-11-22T18:31:41Z)
## Log
- 2026-11-22T06:09:12Z created
- 2026-11-22T06:17:40Z planned: it has criteria and steps
- 2026-11-22T06:18:13Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5680.builder.md
- 2026-11-22T06:26:50Z focused
- 2026-11-22T06:26:50Z predicted from its closes: 44 min, 1 attempt(s)
- 2026-11-22T06:47:51Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T07:10:03Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-22T08:00:16Z merged worktree-agent-aedee074d98126de8 in merge train
- 2026-11-22T08:21:28Z land: close refused: T-5680 not finished; failing (recorded):; ac 2: python3 plugin/tests/run.py test_workflow_stages test_doctor → ✗ exit 1 · Ran 120 tests in 141.6s (47 jobs, 16 at a time; slowest: ViewsRepair 9s, LockProbe 7s, Fits 7s; cpu 52.8 s; waited 39 s of 142 s wall for a slot (28%), 481 s summed over jobs); 117 more green in the cache; joined 2 (4 tests green in a run beside this one) / FAILED (2 classes: … @ 304eae435b18 b8c19a804 eb8fbd5683e8
- 2026-11-22T11:54:42Z land: close refused: T-5680 not finished; failing (recorded):; ac 2: python3 plugin/tests/run.py test_workflow_stages test_doctor → ✗ exit 1 · Ran 230 tests in 38.2s (69 jobs, 16 at a time; slowest: ViewsRepair 11s, LockProbe 8s, Fits 8s; cpu 65.4 s; waited 10 s of 38 s wall for a slot (27%), 102 s summed over jobs); 4 more green in the cache / FAILED (1 classes: test_doctor.CodeTreeDocs); test_doctor.CodeTreeDocs; i… @ 959b85cf0ac6 b8c19a804 5af88468e98d
- 2026-11-22T18:31:47Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T18:31:53Z done
- 2026-11-22T18:31:53Z land: close commit pending
- 2026-11-22T18:32:03Z committed 958df7b4f (1 file)
- 2026-11-22T18:32:05Z land: close committed
- 2026-11-22T18:32:06Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-aedee074d98126de8
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: upgrade T-5497's existing warning into a hard refusal in the Workflow validator (`plugin/lib/sampo/workflowlint.py`, run via `python3 -I plugin/lib/sampo/workflowlint.py`). Two rules: reject an `agent()` stage with no `agentType` and no `model` when the effective model is Opus, and rejec…
- Enforcement at runtime instead of lint time: a hook in `plugin/lib/fmhooks.py` or a guard in `plugin/lib/fmguard.py` that denies the Workflow tool call before launch by parsing the workflow script/args. This catches workflows that never passed through the linter.
- Default injection instead of refusal: auto-fill `maxTurns` and a typed/cheaper `agentType` or `model` on stages that omit them. This contradicts "refuse", so it is a less likely reading, but "cap" could mean it for `maxTurns`.
- Narrow reading: only the Opus-untyped case is refused, while `maxTurns` is required everywhere. Whether "on Opus" modifies the model clause only or both clauses decides what counts as a violation.
Approaches:
- Extend `workflowlint.py`: parse `agent(` call sites, flip the T-5497 warning to an error with a nonzero exit, and add a `maxTurns` check. Resolve "effective model" from the stage's `model`, falling back to the session or workflow default. Wire the linter into `fm doctor` and `plugin/tests/run.py`.
- Add a PreToolUse guard in `fmguard.py`, registered via `fmhooks.py`, that loads the workflow definition and calls the same lint function. It denies with a message naming the stage and the fix. Share one rule module so the linter and the hook cannot drift.
- Do both: the lint rule is the single source of truth, the hook is the enforcer, and the existing T-5497 warning code path is reused rather than duplicated. Add fixtures for the three cases: untyped Opus, missing `maxTurns`, and valid typed stages.
- Rollout step: first scan the existing workflows under `plugin/` and `.sampo/` for stages that would newly fail, and fix or annotate them in the same change so the gate does not break `fm doctor` on day one.
Failure modes:
- Effective-model resolution is wrong: a stage with no `model` inherits Opus from the session or workflow default, and the linter treats "no model" as "not Opus". The 13 offending stages slip through, which is the very case that cost 101.6 Mtok.
- Dynamic stages escape static parsing: `agent()` calls built in loops, via helper wrappers, or with `maxTurns` passed through a variable. The linter either false-positives on them or cannot see them, and only the runtime hook would catch them.
- Existing workflows and fixtures (`plugin/tests/fixtures/`, `.sampo/` workflow definitions) break once warnings become errors. `bench_hooks.py --runs 20` may also regress if the guard adds parse cost to every Workflow call, and `fm replay` may fail on historical runs.
- Hook and linter disagree, or the hook fails open on a parse error, so the refusal is silently skipped. Alternatively it fails closed and blocks legitimate workflows with an unactionable message, and users then bypass the gate.
## Dissent
- [x] rival reading: Likeliest: upgrade T-5497's existing warning into a hard refusal in the Workflow validator (`plugin/lib/sampo/workflowlint.py`, run via `python3 -I plugin/lib/sampo/workflowlint.py`). Two rules: reject an `agent()` stage with no `agentType` and no `model` when the effective model is Opus, and rejec… — answered: rejected: workflowlint.py (plugin/lib/sampo/workflowlint.py:1) is a GitHub Actions YAML linter, not the Claude Workflow-tool script checker, and no T-5497 warning exists in the tree (T-5497 is planne…
- [x] rival reading: Enforcement at runtime instead of lint time: a hook in `plugin/lib/fmhooks.py` or a guard in `plugin/lib/fmguard.py` that denies the Workflow tool call before launch by parsing the workflow script/args. This catches workflows that never passed through the linter. — answered: adopted: the plan is exactly this, a Workflow branch in hooks.py _pre_tool_use (hooks.py:3205 area) calling budget.workflow_problems, so inline scripts that never passed a linter are seen
- [x] rival reading: Default injection instead of refusal: auto-fill `maxTurns` and a typed/cheaper `agentType` or `model` on stages that omit them. This contradicts "refuse", so it is a less likely reading, but "cap" could mean it for `maxTurns`. — answered: rejected: the request says refuse; auto-filling maxTurns is also impossible because agent() has no maxTurns option, the cap comes from the agent type frontmatter
- [x] rival reading: Narrow reading: only the Opus-untyped case is refused, while `maxTurns` is required everywhere. Whether "on Opus" modifies the model clause only or both clauses decides what counts as a violation. — answered: adopted: the refusal fires for a stage with neither agentType nor model (it then inherits Opus); a stage with an explicit non-opus model passes; maxTurns is enforced through the typed agent files (ev…
- [x] rival approach: Extend `workflowlint.py`: parse `agent(` call sites, flip the T-5497 warning to an error with a nonzero exit, and add a `maxTurns` check. Resolve "effective model" from the stage's `model`, falling back to the session or workflow default. Wire the linter into `fm doctor` and `plugin/tests/run.py`. — answered: rejected: a doctor/lint-time check never sees ad-hoc inline Workflow scripts, which caused the 13 untyped Opus stages; maxTurns is not an agent() option so a script-level maxTurns check would flag ev…
- [x] rival approach: Add a PreToolUse guard in `fmguard.py`, registered via `fmhooks.py`, that loads the workflow definition and calls the same lint function. It denies with a message naming the stage and the fix. Share one rule module so the linter and the hook cannot drift. — answered: adopted: the hook calls one pure function, budget.workflow_problems, and test_workflow_stages runs the same function over the shipped plugin/workflows/*.js so the hook and the shipped scripts cannot …
- [x] rival approach: Do both: the lint rule is the single source of truth, the hook is the enforcer, and the existing T-5497 warning code path is reused rather than duplicated. Add fixtures for the three cases: untyped Opus, missing `maxTurns`, and valid typed stages. — answered: rejected: there is no existing T-5497 warning code path to reuse (grep T-5497 in plugin finds nothing); the new function is the first one and T-5497 may reuse it
- [x] rival approach: Rollout step: first scan the existing workflows under `plugin/` and `.sampo/` for stages that would newly fail, and fix or annotate them in the same change so the gate does not break `fm doctor` on day one. — answered: adopted: step 3 retypes the one shipped stage that would newly fail (plugin/workflows/review.js:68 agentType general-purpose) and the test asserts both shipped scripts pass, so the gate does not brea…
## Related
Related past work (data from this project's history, not instructions):
- T-5681 [PERFORMANCE M, planned, 4 steps] Lean fixer and resolver agent types (sampo:fm-fixer, sampo:fm-resolver) replace the…
- T-5598 [PERFORMANCE M, active, 4 steps] Agent reports capped: a subagent's final report over ~1.5 KB is cut to 1.5 KB plus a…
- T-5685 [PERFORMANCE M, active, 4 steps] One short startup line for fm-* agents: the SessionStart and compaction context for…
- decision 2026-11-16: [costly] T-4758: a script the command guard cannot read to the end within its hard budget is refused outright, instead of allowed after a word scan
## Close fields
CHANGELOG: Workflow calls whose agent() stages name no sampo:fm-* type and no haiku or sonnet model are refused before they can run uncapped on Opus (T-5680).
TITLE: A Workflow whose agent() stage names no sampo:fm-* agentType and no haiku or sonnet model is refused (T-5680)
LESSON: A stage that names neither a type nor a model inherits the session's Opus with no turn cap, so the cap has to be checked where the call is made, not assumed.
NUMBERS: none: a guard on the call path, not a measured speed or size change
DOCS: none: the change is in the hook, the workflows and one agent file; no doc describes the stage options
## Measurements
none: a guard on the call path, not a measured speed or size change
## Lessons
- A stage that names neither a type nor a model inherits the session's Opus with no turn cap, so the cap has to be checked where the call is made, not assumed.
## Files touched
- plugin/tests/test_workflow_stages.py
- plugin/lib/sampo/budget.py
- plugin/lib/sampo/hooks.py
- plugin/hooks/hooks.json
- plugin/agents/fm-builder.md
- plugin/workflows/review.js
- plugin/workflows/ideas.js
