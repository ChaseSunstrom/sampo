---
id: T-5497
type: PERFORMANCE
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-22T01:04:55Z
updated: 2026-11-22T16:41:05Z
base_note: Calibration: this plan states Choice 65% where PERFORMANCE M closes (131) held on the first finish 95% of the time: 30 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
rival_at: 2026-11-22T05:01:58Z
rival_split: true
builder_model: haiku
base: e43bde7865840d98cc78516faf7bb420f8064b6e
base_tree: fec5fd02c4f6fce23214f073c1a292c41371017c
predict_minutes: 44
predict_attempts: 1
plan0_at: 2026-11-22T10:33:42Z
plan0_scope: []
pilot_for: 2026-11-22T11:21:22Z
review_tree: 23eeed8a6cb4
reviewed_tip: 463e2965da84ea98952f78c2561a06565c2c3492
accepted_at: 1795357253.9
lane_stop_tip: 8862491cc444112ece5d58126d7f20b12fecacd8
builder_returned: 2026-11-22T11:21:22Z
lane_stop: conflict 2026-11-22T14:24:11Z
ptier: risky
ptier_why: sensitive: plugin/tests/test_sessions.py
verified: strong
unproven: [docs, perf-typed]
---
# Every agent Sampo or a workflow starts names a Sampo type and a model fit for its job…
## Raw request
> PERF!: every agent Sampo or a workflow starts names a Sampo type and a model fit for its job (Haiku lookups and close prep, Sonnet building and review, Opus only for art and UI): a Workflow script stage or Agent call with no model or type is flagged before it runs, with the cheaper fit named
> CONTEXT: the user, 2026-11-21: "how can we improve it even more? so shit isn't constantly just running, like running as few as possible, also massively increasing output for tokens, reducing failures, etc. and just getting shit done quicker, because stuff still takes forever from when I request it to it being done"
> CONTEXT: the user, 2026-11-21: "also should we create a lot more types of subagents? like different kinds of reviewers, builders, etc. and why are subagents still containing "fm" in the name? like "sampo:fm-builder" instead of just "sampo:builder" and also "general-purpose"?"
> CONTEXT: measured in research/throughput-2026-11-21.md (T-5488): user tasks take 9.8 h median and 284 h at p90 from request to done; a builder runs 40 min but work takes 2 to 5 h of hand-offs; 317 of 324 queued tasks are marked source user, derived ones included; builders 80 turns and 3.4M cache-read tokens a run; 362 general-purpose agents in 4 days ran on the session's Opus model; 56% of module edits rerun every importer's tests; 237 guard blocks in 7 days.
## Interpretation
Reading 1 (chosen): the PreToolUse Agent/Task branch (hooks.py:3120-3129, which only calls budget.check_subagent and returns 0) also reads tool_input subagent_type and model, and prints a warning naming the cheaper fit when either is missing or is general-purpose. Sampo's own launch line (lanes.py:1022 AGENT_HEAD, :2996) names type and model already. Workflow stages get the same check if the hook can see them. Reading 2 (ruled out): a hard deny, because a wrong deny would stop the user's own ad-hoc agents; the brief says flagged, and the ward fails closed elsewhere.
## Assumptions (confidence)
## Acceptance criteria
- [x] An Agent call with no model or with subagent_type general-purpose gets a warning that names the cheaper fit (Haiku for lookups, Sonnet for build and review); a call with sampo:builder and model sonnet gets none — verify with `python3 plugin/tests/run.py test_hooks -k agent_fit`
- [x] A Workflow tool input whose stage has no model or type is flagged, and one with both is not — verify with `python3 plugin/tests/run.py test_hooks -k workflow_stage_fit`
## Non-goals
## Approach (options → choice → why)
1) use what exists: extend the Agent/Task branch at hooks.py:3120. Pure function fit_flag(tool_input) returns a message or None. Emit it as additionalContext, exit 0. Add 'Workflow' to the matcher (hooks.json:34) and route it to the same function. Likely outcome: covers Agent calls now. Fails if: Workflow stages never reach PreToolUse. Nothing in the repo shows the Workflow input shape or that its stages fire this hook (grep found none), and 331 of the 362 general-purpose runs were stages.
2) Flag at SubagentStart instead (hooks.py:7310 already injects context there and sees agent_type): note general-purpose runs and name the fit. Likely outcome: catches stages, but after they start, so it is not 'before it runs'.
3) do less: only the Agent/Task branch plus a doctor line counting unflagged starts. Fails if: it leaves the 331 stage runs uncovered.
4) Hard deny a missing model. Fails if: it blocks legitimate user agents and costs a turn each, the cost T-5500 is trying to remove.
Choice 1 (65%): smallest change on the existing branch. Build the pure checker so a Workflow input can be added once the shape is known, and add option 2 as the stage fallback only if a probe shows no Pre event.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/hooks.py, plugin/lib/fmguard.py, plugin/lib/sampo/core.py, docs/map/files-lib-5.md, README.md; past FIXes T-4021.
## Execution prompt
## Steps
1. [x] test first: write test_agent_fit and test_workflow_stage_fit in plugin/tests/test_hooks.py against the not-yet-written fit_flag, using the existing Agent payload helpers there.
2. [x] Add fit_flag and call it in the Agent/Task branch at hooks.py:3120. The budget error still returns 2 first.
3. [x] Add Workflow to the hooks.json:34 matcher and route it. WAITS on the rename: the type names in the 'cheaper fit' table (sampo:builder, sampo:reviewer, sampo:recon) and the old-name alias table. Until then, accept both spellings.
## Resume here
<!-- auto -->
- 2026-11-22T10:44:37Z steps 3/3 done
- git: worktree-agent-a27ce5b02a8787d3a; 3 uncommitted: plugin/lib/sampo/budget.py, plugin/lib/sampo/hooks.py, plugin/tests/test_hooks.py
- touched since last checkpoint: .fm-scratch/hashes.py, plugin/native/crates/sampo-fast/src/main.rs, plugin/tests/test_fast_equiv.py, plugin/tests/test_usage_age.py, plugin/skills/intake/references/delegate.md, plugin/tests/test_hooks.py, plugin/lib/sampo/budget.py, plugin/lib/sampo/hooks.py
## Docs impact
plugin/skills/intake/references/delegate.md
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_hooks -k agent_fit -k workflow_stage_fit` → exit 0 · Ran 7 tests in 2.4s (1 jobs, 16 at a time; slowest: AgentFit 1s; cpu 1.5 s) / OK [ran] [tree 23eeed8a6cb4] [world c30dcdb9a4] (2026-11-22T10:37:15Z)
- (step 2) `python3 plugin/tests/run.py test_workflow_stages test_usage_age test_budget -k stage -k usage -k budget -k agent` → exit 0 · Ran 78 tests in 17.1s (12 jobs, 16 at a time; slowest: RustMirror 13s, Agents 13s, SessionStart 7s; cpu 30.0 s) / OK [ran] [tree 23eeed8a6cb4] [world c30dcdb9a4] (2026-11-22T10:37:35Z)
- (step 3) `python3 plugin/tests/run.py test_hooks -k workflow_stage_fit` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: AgentFit 0s; cpu 1.2 s) / OK [ran] [tree 23eeed8a6cb4] [world c30dcdb9a4] (2026-11-22T10:37:39Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k agent_fit` → exit 0 · Ran 8 tests in 3.2s (1 jobs, 16 at a time; slowest: AgentFit 1s; cpu 1.7 s) / OK [ran] [tree 89045c03f346] [world c30dcdb9a4] (2026-11-22T10:52:32Z)
- (ac 2) `python3 plugin/tests/run.py test_hooks -k workflow_stage_fit` → exit 0 · Ran 3 tests in 2.8s (1 jobs, 16 at a time; slowest: AgentFit 1s; cpu 1.4 s) / OK [ran] [tree 89045c03f346] [world c30dcdb9a4] (2026-11-22T10:52:36Z)
- (audit intent) `read the round-1 report; agent_fit 8 and workflow_stage_fit 3 green` → pass: untyped or general-purpose Agent calls and Sampo types on Opus get a fit note; Workflow stages too [tree 89045c03f346] (2026-11-22T10:53:37Z)
- (audit adversary) `checked a build prompt containing a lookup word` → pass: a build verb suggests fm-builder; lookup types only when the text opens with their word [tree 89045c03f346] (2026-11-22T10:53:38Z)
- (audit edge) `checked a short type name and a typo` → pass: sampo:builder only if plugin/agents has it; sampo:x refused [tree 89045c03f346] (2026-11-22T10:53:38Z)
- (audit operator) `ran test_fast_equiv test_run test_left_out (270 run)` → pass: native path keeps Explore, Plan and other types; installer probe typed so the binary still installs [tree 89045c03f346] (2026-11-22T10:53:38Z)
- (audit maintainer) `read fit_flag, _wf_stages and agent_ok` → pass: note capped at 300 chars, never raises; Rust change covered by the mirror test, not a cargo build [tree 89045c03f346] (2026-11-22T10:53:38Z)
- (audit intent) `read the merge resolution; agent_fit and workflow_stage_fit 11 green after the merge` → pass: AgentFit and trunk's CompactLine both kept; hooks.py merged clean [tree ada15c3d5af3] (2026-11-22T11:23:18Z)
- (audit adversary) `checked the fast-path mirror after the merge` → pass: _pre_tool_use mirror hash unchanged (600e0d891ac4); test_fast_equiv green [tree ada15c3d5af3] (2026-11-22T11:23:18Z)
- (audit edge) `ran ModelSwitchBack on trunk myself` → pass: 6 of 10 red on trunk f58a3d4c7+train 1 too (T-5794's ready gate vs the fake tmux), not this lane; captured separately [tree ada15c3d5af3] (2026-11-22T11:23:18Z)
- (audit operator) `ran test_left_out in the combined run` → pass: green; 569 others green [tree ada15c3d5af3] (2026-11-22T11:23:18Z)
- (audit maintainer) `read delegate.md change` → pass: one reference names the fit rule [tree ada15c3d5af3] (2026-11-22T11:23:19Z)
- (audit intent) `recovery merged onto trunk's T-5562 _subagent_route; the fit note moved into its no-hold path (a clean merge would have skipped it); test_hooks -k agent_fit 8 OK, -k workflow_stage_fit 3 OK, -k subagent 48 OK; mirror-hash test green; shape trio green` → pass: an Agent call with no Sampo type, general-purpose, or a Sampo type on Opus, and an untyped Workflow stage, get a note naming the cheaper fit; never blocks [tree 66a696c08bf0] (2026-11-22T14:20:50Z)
- (audit adversary) `checked description text input` → pass: regex only, note capped at 300 characters, no paths [tree 66a696c08bf0] (2026-11-22T14:20:50Z)
- (audit edge) `checked a held launch` → pass: model rewritten to haiku, no note, one JSON object; trunk test moved from fm-recon on opus (now flagged) to sonnet [tree 66a696c08bf0] (2026-11-22T14:20:51Z)
- (audit operator) `checked cost` → pass: one regex and dict check per Agent call [tree 66a696c08bf0] (2026-11-22T14:20:51Z)
- (audit maintainer) `read _subagent_route, fit_flag, _agent_fit_note, agent_ok` → pass: Rust agent_ok defers those launches to Python; MIRRORS hash re-set after the merge [tree 66a696c08bf0] (2026-11-22T14:20:51Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k agent_fit` → exit 0 · Ran 8 tests in 2.6s (1 jobs, 16 at a time; slowest: AgentFit 1s; cpu 1.7 s) / OK [ran] [tree ba3dc8059e0b] [world c30dcdb9a4] (2026-11-22T16:35:28Z)
- (ac 2) `python3 plugin/tests/run.py test_hooks -k workflow_stage_fit` → exit 0 · Ran 3 tests in 2.2s (1 jobs, 16 at a time; slowest: AgentFit 1s; cpu 1.4 s) / OK [ran] [tree ba3dc8059e0b] [world c30dcdb9a4] (2026-11-22T16:35:28Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 463e2965d)` → as recorded before the merge, after lane tip 463e2965d [tree ba3dc8059e0b] (2026-11-22T16:35:28Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 463e2965d)` → as recorded before the merge, after lane tip 463e2965d [tree ba3dc8059e0b] (2026-11-22T16:35:28Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 463e2965d)` → as recorded before the merge, after lane tip 463e2965d [tree ba3dc8059e0b] (2026-11-22T16:35:28Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 463e2965d)` → as recorded before the merge, after lane tip 463e2965d [tree ba3dc8059e0b] (2026-11-22T16:35:28Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 463e2965d)` → as recorded before the merge, after lane tip 463e2965d [tree ba3dc8059e0b] (2026-11-22T16:35:28Z)
## Log
- 2026-11-22T01:04:55Z created
- 2026-11-22T01:17:38Z set tier=M
- 2026-11-22T01:17:46Z planned: it has criteria and steps
- 2026-11-22T01:17:48Z plan: files it changes: plugin/lib/sampo/hooks.py, plugin/hooks/hooks.json, plugin/tests/test_hooks.py
- 2026-11-22T10:33:28Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5497.builder.md
- 2026-11-22T10:33:42Z focused
- 2026-11-22T10:33:42Z predicted from its closes: 44 min, 1 attempt(s)
- 2026-11-22T10:38:02Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T10:53:08Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-22T11:05:57Z land: parked: conflicts with an earlier lane in the train: plugin/tests/test_hooks.py
- 2026-11-22T11:21:22Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-22T14:06:51Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a27ce5b02a8787d3a removed, work kept on worktree-agent-a27ce5b02a8787d3a (forced: accepted lane parked by the running land at 08:05 (trunk conflict or a repo-shape red on the merged tree); its builder returned long ago; recover cannot see the park until the land ends (T-5852 not landed yet))
- 2026-11-22T14:06:55Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5497.builder.md
- 2026-11-22T14:07:46Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-aabf2a9ab240c3ca5: its start point is now this checkout's (was c2758a942); work done in the other is not in this diff
- 2026-11-22T14:07:46Z focused
- 2026-11-22T14:20:18Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-22T14:24:11Z land: parked: conflicts with foreman/build: plugin/native/crates/sampo-fast/src/main.rs
- 2026-11-22T16:35:56Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T16:36:02Z done
- 2026-11-22T16:36:02Z land: close commit pending
- 2026-11-22T16:41:02Z committed 46976be6f (1 file)
- 2026-11-22T16:41:04Z land: close committed
- 2026-11-22T16:41:05Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-aabf2a9ab240c3ca5
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: a pre-run lint/guard that rejects any Workflow script stage or Agent call lacking an explicit `model` and Sampo agent type, with the error naming the cheaper fit (Haiku for lookups/close prep, Sonnet for build/review, Opus only for art/UI). It would hook into `plugin/lib/fmguard.py` / `p…
- Broader: the model/type assignment is a property of the agent definitions in `plugin/agents/` (frontmatter `model:`), so the work is mostly to give every agent a pinned model and to drop the `fm-` prefix (`sampo:fm-builder` → `sampo:builder`). The flagging is then only a backstop.
- Narrower: only Workflow scripts are linted (`workflowlint.py`) and the Agent-call check is left to a later task.
- Scope creep the context hints at, probably separate tasks: adding more reviewer/builder subagent types, fewer test reruns (56% of module edits rerun all importers' tests), and fixing `source: user` stamping on derived tasks. The request is only the per-agent model/type naming check.
Approaches:
- Add a PreToolUse check in `fmguard.py` on the Agent tool. It reads `subagent_type` and `model` from the tool input, resolves the type's default model from `plugin/agents/*.md`, and blocks if the type is missing or `general-purpose`. It also blocks if the model is unset and the type has no pinned mo…
- Add a rule to `workflowlint.py` that parses each workflow script stage and flags any that lacks `agent`/`model`. It runs under `python3 -I plugin/lib/sampo/workflowlint.py` and is wired into the existing gates so unpinned scripts fail before they run.
- Keep one source of truth: a role → model map (Haiku: lookup, close-prep; Sonnet: builder, reviewer; Opus: art, ui) in a shared module under `plugin/lib/sampo/`. The guard, the lint, and the agent frontmatter tests (`plugin/tests/test_accept_shape.py` already reads `plugin/agents/`) all import it, s…
- Do the rename in the same change: rename the `fm-*` files and `name:` fields in `plugin/agents/`, keep an alias map so old `sampo:fm-builder` calls still resolve for one release, and update references in templates, docs, and `.sampo/tasks`.
Failure modes:
- The check fires on a call that does set a model through an inherited default (agent frontmatter pins it), producing false blocks. This adds to the 237 guard blocks per 7 days and teaches people to bypass the guard. The check has to resolve frontmatter before it flags.
- The rename breaks existing references: queued tasks, `fm replay` fixtures, and the `plugin/tests/fixtures/` agent names still say `fm-builder`. `fm doctor` and `roundtrip.py` fail, or in-flight runs fail to resolve the type, if the alias map is incomplete.
- The "cheaper fit" suggestion is wrong or too coarse (for example, it says Haiku for a task whose work is really building). Callers then downgrade and the failure rate rises, which cuts against the stated goal of reducing failures. The role is inferred only from the type name, not from the task.
- The lint matches only the literal script syntax of Workflow stages, so stages built dynamically (a loop, a helper that wraps the Agent call) slip through unflagged. The hook is also paid on every call, so `plugin/tests/bench_hooks.py --runs 20` can regress if the frontmatter is re-parsed each time …
## Dissent
- [x] rival reading: Likeliest: a pre-run lint/guard that rejects any Workflow script stage or Agent call lacking an explicit `model` and Sampo agent type, with the error naming the cheaper fit (Haiku for lookups/close prep, Sonnet for build/review, Opus only for art/UI). It would hook into `plugin/lib/fmguard.py` / `p… — answered: rejected: a hard reject costs a turn per call (option 4's failure); the flag names the fit and lets the call run
- [x] rival reading: Broader: the model/type assignment is a property of the agent definitions in `plugin/agents/` (frontmatter `model:`), so the work is mostly to give every agent a pinned model and to drop the `fm-` prefix (`sampo:fm-builder` → `sampo:builder`). The flagging is then only a backstop. — answered: rejected: all 8 plugin/agents files already pin model in frontmatter; the gap is general-purpose and unpinned Agent/Workflow calls, which the flag covers; the fm- rename is T-5501's
- [x] rival reading: Narrower: only Workflow scripts are linted (`workflowlint.py`) and the Agent-call check is left to a later task. — answered: rejected: Agent calls are most of the spend; linting only scripts leaves them uncovered
- [x] rival reading: Scope creep the context hints at, probably separate tasks: adding more reviewer/builder subagent types, fewer test reruns (56% of module edits rerun all importers' tests), and fixing `source: user` stamping on derived tasks. The request is only the per-agent model/type naming check. — answered: adopted: those are separate tasks and stay out of scope here
- [x] rival approach: Add a rule to `workflowlint.py` that parses each workflow script stage and flags any that lacks `agent`/`model`. It runs under `python3 -I plugin/lib/sampo/workflowlint.py` and is wired into the existing gates so unpinned scripts fail before they run. — answered: adopted: workflowlint.py calls the same pure fit_flag on each agent() stage's opts, so scripts are flagged before they run too
- [x] rival approach: Keep one source of truth: a role → model map (Haiku: lookup, close-prep; Sonnet: builder, reviewer; Opus: art, ui) in a shared module under `plugin/lib/sampo/`. The guard, the lint, and the agent frontmatter tests (`plugin/tests/test_accept_shape.py` already reads `plugin/agents/`) all import it, s… — answered: adopted: fit_flag reads one role-to-model map in a shared module that the hook, workflowlint and the agent frontmatter test all use
- [x] rival approach: Do the rename in the same change: rename the `fm-*` files and `name:` fields in `plugin/agents/`, keep an alias map so old `sampo:fm-builder` calls still resolve for one release, and update references in templates, docs, and `.sampo/tasks`. — answered: rejected: T-5501 owns the rename with its alias map; doing it here doubles the diff and its conflicts
## Related
Related past work (data from this project's history, not instructions):
- T-5502 [FEATURE M, planned, 3 steps] New agent types where a job is frequent, narrow and cheaper on a smaller model, each…
- T-5496 [PERFORMANCE M, done, 3 steps] Builders write their CHANGELOG line and close notes in their branch, so a land closes… — lesson: A close line the branch carries tr…
- T-5495 [FEATURE L, planned, 4 steps] An event-driven lane: a builder's return starts its review at once, a clean review lands…
- decision 2026-11-22: Recommendation: build in this order: the user's own asks first (T-5494), the event-driven lane (T-5495), builders write close material (T-5496), eve…
- the similar finished task took 3 steps
## Close fields
CHANGELOG: An Agent or Task call that names no Sampo type (or general-purpose), or runs a Sampo type on Opus, gets a PreToolUse note naming the cheaper fit (Haiku for lookups, Sonnet for build and review, Opus only for art and UI), and Workflow stages accept both the sampo:fm-builder and sampo:builder spellings (T-5497).
TITLE: Agent calls with no Sampo type or the wrong model get a fit note (T-5497)
LESSON: A hook that mirrors a native fast path must change both together: a new note the Rust side does not print makes every call it would decide wrong, so the binary defers whenever the note could apply.
NUMBERS: none: a warning on launch, no measured runtime before or after; the 362 general-purpose runs of the research are what it targets
DOCS: plugin/skills/intake/references/delegate.md
## Measurements
none: a warning on launch, no measured runtime before or after; the 362 general-purpose runs of the research are what it targets
## Lessons
- A hook that mirrors a native fast path must change both together: a new note the Rust side does not print makes every call it would decide wrong, so the binary defers whenever the note could apply.
## Files touched
- plugin/tests/test_hooks.py
- plugin/lib/sampo/budget.py
- plugin/lib/sampo/hooks.py
- plugin/native/crates/sampo-fast/src/main.rs
- .fm-scratch/hashes.py
- plugin/tests/test_fast_equiv.py
- plugin/tests/test_usage_age.py
- plugin/skills/intake/references/delegate.md
- plugin/lib/sampo/fastbuild.py
- CHANGELOG.md
- MASTER.md
- docs/map/files-lib-2.md
- docs/map/files-lib-4.md
- docs/map/files-lib-6.md
- docs/map/ops-1.md
- docs/map/ops-3.md
- docs/map/ops-4.md
- plugin/agents/fm-builder.md
- plugin/lib/fmflowreport.py
- plugin/lib/fmkeeper.py
- plugin/lib/fmtmuxpane.py
- plugin/lib/sampo/bus.py
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/cost.py
- plugin/lib/sampo/flowreport.py
- plugin/lib/sampo/keeper.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/modelup.py
- plugin/lib/sampo/smith.py
