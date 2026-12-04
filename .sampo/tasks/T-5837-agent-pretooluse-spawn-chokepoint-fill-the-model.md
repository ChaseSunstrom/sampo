---
id: T-5837
type: FEATURE
tier: M
status: done
priority: urgent
scope: [plugin/lib/sampo/hooks.py, plugin/native/crates/sampo-fast/src/main.rs, plugin/tests/test_hooks.py, plugin/tests/test_native_decisions.py, docs/map/]
depends_on: [T-5835]
source: user
created: 2026-11-22T11:55:00Z
updated: 2026-11-22T20:30:39Z
asked: derived
rival_at: 2026-11-22T12:08:39Z
rival_split: true
builder_model: haiku
big_base: f500581224c7e8924b0b0a84f38da687a0aa18ef
base: 66ec37838a5e53f1e01ecef7140cf6d570317061
base_tree: 60bddebcedd3d821ee64ffead931f43203697a09
predict_minutes: 58
predict_attempts: 1
plan0_at: 2026-11-22T12:09:46Z
plan0_scope: [plugin/lib/sampo/hooks.py, plugin/native/crates/sampo-fast/src/main.rs, plugin/tests/test_hooks.py, plugin/tests/test_native_decisions.py, docs/map/]
base_note: Calibration: this plan states Choice 75% where FEATURE M closes (833) held on the first finish 96% of the time: 21 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
pilot_for: 2026-11-22T14:43:04Z
review_tree: 3bea0c68ca43
stacked_on: T-5835
lane_stop_tip: f2fb3aca8c202f0c70eaa6afb721c89be25082fa
ptier: risky
ptier_why: sensitive: plugin/lib/fmguard.py, plugin/lib/sampo/cardauthor.py, plugin/tests/test_cardauthor.py, 2 left out; hook, guard, schema or migration path: plugin/lib/fmguard.py, plugin/tests/test_guard_sampo.py
reviewed_tip: d829db1af3c64e5f414e796d54ee39b514a5c891
accepted_at: 1795359063.3
lane_stop: merged 2026-11-22T15:22:41Z
verified: strong
unproven: [docs]
---
# Agent PreToolUse spawn chokepoint: fill the model by updatedInput, refuse a lookup, log type and model (part 2 of T-5768)
## Raw request
> Agent PreToolUse spawn chokepoint: fill the model by updatedInput, refuse a lookup, log type and model (part 2 of T-5768)
## Interpretation
Reading 1: the Agent/Task branch of _pre_tool_use (hooks.py:3559) becomes the one spawn chokepoint: after the isolation and budget checks it asks spawn.lookup_refusal (deny) and then spawn.fill (allow with updatedInput), logs a spawn:TYPE row, and fails open on any error; the native sampo-fast path defers whatever the fill or the refusal could change. Reading 2: leave the native path alone and rely on its stale-source check (it defers while hooks.py differs from the build). Chosen: Reading 1, because once the binary is rebuilt from main.rs it would allow a model-less Agent call before Python ever ran, silently skipping the fill.
## Assumptions (confidence)
- [verified: `grep -n 'updatedInput' plugin/lib/sampo/hooks.py` → exit 0 · 3589:                                                             "updatedInput": rw[0), "additionalContext": rw[1)}}))] Claude Code honours hookSpecificOutput.updatedInput with permissionDecision allow for the Agent tool as it does for Read (T-5593 and T-5597 use it for Read, gated on bypassPermissions); the first test pins the contract on a recorded payload, and the fallback is a deny that names the model (80%: hooks.py:3589 already answers PreToolUse with updatedInput for its Bash rewrite; the hook output is tool-generic, and a deny fallback covers a host that ignores it for Agent)
- Answering allow does not skip a permission prompt the user's own rules would raise for Agent, because Agent launches are not prompted by default; decided rather than assumed: the hook answers allow with updatedInput only when the payload's permission_mode is bypassPermissions or acceptEdits, and ask with updatedInput otherwise, so it never skips a prompt the user's rules would raise; a test pins both modes (85%)
- One budget.record row per spawn (feature spawn:TYPE, runs 1, detail model=M filled=0|1) is cheap and keeps spend.jsonl as the one sink that cost --agents already reads (85%)
- sampo-fast is a gitignored build: only main.rs changes in git, the binary is rebuilt by the usual build step, and until then fresh() is false so Python decides every call (80%)
## Acceptance criteria
- [x] An Agent call with no model prints an allow whose updatedInput holds the spawn table's model for its type with every other tool_input field intact, an explicit model gets no rewrite, and SAMPO_SPAWN_TABLE=off or an error inside the rule leaves the call unchanged (fail open) — verify with `python3 plugin/tests/run.py test_hooks -k spawn_model`
- [x] A general-purpose lookup spawn is denied with a reason naming the typed agent, an fm-fixer or fm-resolver launch without worktree isolation is still denied first, and each allowed spawn logs its type, model and whether the table filled it as a spawn:TYPE spend row — verify with `python3 plugin/tests/run.py test_hooks -k spawn_lookup`
- [x] sampo-fast defers every Agent or Task call that has no model, no subagent_type or a general-purpose type to Python, so the native path can never skip the fill or the refusal — verify with `python3 plugin/tests/run.py test_native_decisions -k agent`
## Non-goals
## Approach (options → choice → why)
1) use what exists: the T-5774-style defer in sampo-fast and the frontmatter model: lines alone. Outcome: nothing new to write. Fails because built-in types and calls that pass the session model ignore the frontmatter, and nothing fills, refuses or logs. 2) do less: a PostToolUse note after an untyped spawn. Outcome: cheap and safe. Fails because the spend has already happened by then. 3) a PreToolUse rule in hooks.py's Agent branch through the updatedInput rewrite path, using part 1's spawn module, plus the native defer. Outcome: defaults become cheap with nobody choosing, and a general-purpose lookup is refused naming the typed agent. Fails if Claude Code ignores updatedInput.model for the Agent tool; the first test pins that and the fallback is a deny naming the model. Choice 3 (75%): the only option that acts before the spend, and failing open keeps a bug here from blocking spawns.
## Risks and rollback
Fail open: any exception in the fill leaves the call unchanged, and the lookup refusal runs only when the rule ran cleanly. A too-eager refusal blocks a legitimate general-purpose spawn: the refusal names the typed agent, and SAMPO_SPAWN_TABLE=off lifts it. The Rust edit only widens a defer: the worst case is one Python start for a rare Agent call. Workflow stages keep T-5680's own caps. Rollback: SAMPO_SPAWN_TABLE=off disables the fill and the refusal at once; git revert removes the wiring and the defer.
Blast radius (sampo graph blast): co-changes plugin/lib/fmguard.py, plugin/lib/sampo/core.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/lanes.py, docs/map/files-lib-4.md; past FIXes T-3707, T-4021, T-4993.
## Execution prompt
## Steps
1. [x] Write red tests in plugin/tests/test_hooks.py (spawn_model, spawn_lookup): the first pins the hook contract with the same stdout shape as the Read rewrite (hooks.py:3589: permissionDecision allow plus updatedInput) and the deny fallback naming the model if Claude Code ignores updatedInput.model for the Agent tool; then explicit model, off switch, a raising rule, the lookup deny, the isolation deny still first
2. [x] Wire the Agent/Task branch of _pre_tool_use (hooks.py:3559) after _isolation_denial and check_subagent: spawn.lookup_refusal then deny, else spawn.fill then allow with updatedInput, one budget.record spawn:TYPE row (detail model=M filled=0|1); any exception logs and returns 0 unchanged
3. [x] Make sampo-fast's agent_ok (main.rs) defer a call with no model or an untyped or general-purpose type to Python, as T-5796 did for fixers; add the test_native_decisions case; run test_hooks, test_native_decisions, test_fast_equiv; add the docs/map line
## Resume here
<!-- auto -->
- 2026-11-22T14:25:33Z steps 3/3 done
- git: worktree-agent-a1c4ec3e16962189b; 1 uncommitted: plugin/tests/test_hooks.py
- touched since last checkpoint: plugin/lib/sampo/budget.py, plugin/skills/intake/references/delegate.md, plugin/tests/test_usage_age.py, plugin/lib/fmguard.py, plugin/lib/sampo/doctor.py, plugin/lib/sampo/hooks.py, plugin/tests/test_doctor.py, plugin/tests/test_fast_equiv.py, plugin/tests/test_risk.py, plugin/lib/sampo/fastbuild.py, plugin/native/crates/sampo-fast/src/main.rs, plugin/tests/test_hooks.py
## Docs impact
docs/map/files-lib-8.md (spawn chokepoint bullet), docs/map/files-1.md (native Agent path now covers only typed calls with a model).
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_hooks -k spawn_model` → exit 0 · Ran 6 tests in 1.1s (1 jobs, 16 at a time; slowest: SpawnChokepoint 0s; cpu 0.9 s) / OK [ran] [tree 3bea0c68ca43] [world c30dcdb9a4] (2026-11-22T12:16:06Z)
- (step 2) `python3 plugin/tests/run.py test_hooks -k spawn_lookup` → exit 0 · Ran 5 tests in 1.2s (1 jobs, 16 at a time; slowest: SpawnChokepoint 0s; cpu 1.0 s) / OK [ran] [tree 3bea0c68ca43] [world c30dcdb9a4] (2026-11-22T12:16:08Z)
- (step 3) `python3 plugin/tests/run.py test_native_decisions -k agent` → exit 0 · Ran 5 tests in 1.0s (1 jobs, 16 at a time; slowest: AgentCalls 0s; cpu 0.8 s) / OK [ran] [tree 3bea0c68ca43] [world c30dcdb9a4] (2026-11-22T12:16:10Z)
- (step 1) `python3 plugin/tests/run.py test_hooks -k spawn` → exit 0 · Ran 14 tests in 3.4s (1 jobs, 16 at a time; slowest: SpawnChokepoint 2s; cpu 2.0 s) / OK [ran] [tree d921a57c5cae] [world c30dcdb9a4] (2026-11-22T12:32:08Z)
- (step 3) `python3 plugin/tests/run.py test_fast_equiv test_usage_age test_native_decisions test_builder` → exit 0 · Ran 19 tests in 35.7s (6 jobs, 16 at a time; slowest: Brief 4s, SecondCheck 2s, Install 1s; cpu 21.1 s); 156 more green in the cache / OK [ran] [tree d921a57c5cae] [world c30dcdb9a4] (2026-11-22T12:32:49Z)
- (audit intent) `test_hooks -k spawn 14 OK; test_native_decisions -k agent OK after fix round 1` → pass: the Agent hook fills a missing model from the spawn table, refuses a lookup sent to a general agent with the words that make a prompt not a lookup, and logs a spawn event [tree d921a57c5cae] (2026-11-22T12:33:33Z)
- (audit adversary) `review found the fill answered allow in every permission mode (would skip a user's ask rule); fix round gates it on bypassPermissions like T-5597's Read rewrite` → pass: default, plan, acceptEdits, dontAsk, auto, empty and odd modes print nothing for the fill (tested); the deny stands in every mode; odd payloads fail open [tree d921a57c5cae] (2026-11-22T12:33:36Z)
- (audit edge) `checked an explicit model, SAMPO_SPAWN_TABLE=off under the FOREMAN_ name, a non-dict tool_input, a non-string model` → pass: each leaves the call unchanged; native agent_ok defers exactly the calls the rule can change; the install probe corpus follows [tree d921a57c5cae] (2026-11-22T12:33:37Z)
- (audit operator) `checked per-call cost and the shared cargo cache` → pass: one table lookup and one event row per untyped or modelless spawn; the builder's cargo clean of sampo-fast in the lane cache only forces rebuilds [tree d921a57c5cae] (2026-11-22T12:33:37Z)
- (audit maintainer) `read _spawn_rule, spawn.fill/lookup, main.rs agent_ok and fastbuild.corpus` → pass: one chokepoint; follow-up worth filing: fastbuild.corpus and test_fast_equiv keep separate Agent probe lists [tree d921a57c5cae] (2026-11-22T12:33:37Z)
- (audit intent) `T-5837 slice of test_hooks (spawn, subagent, agent_fit, workflow_stage_fit, monitor, SpawnChokepoint) green; after merging T-5497, T-3360 and foreman/build: test_fast_equiv test_hooks test_native_decisions test_doctor test_usage_age test_left_out test_docs 936 run, one source-regex test updated, then test_native_decisions test_left_out test_docs and test_run -k EnvClassified green` → pass: the Agent/Task PreToolUse branch is the spawn chokepoint: fills a missing model (bypass mode only), denies a lookup sent to a general agent, logs spawn:TYPE, and prints exactly one JSON object [tree 3acbc86ba02b] (2026-11-22T14:43:29Z)
- (audit adversary) `read the stated precedence in _pre_tool_use's Agent branch` → pass: a held usage decision is final; a table deny beats the fit note; a fill carries the note as additionalContext in the same object; never two objects [tree 3acbc86ba02b] (2026-11-22T14:43:29Z)
- (audit edge) `checked an untyped or general-purpose call, the note-alone case, and the MIRRORS hash` → pass: the table never fills an untyped call; note-alone is tested for real; MIRRORS hash fc44bade7843 unchanged with a private CARGO_TARGET_DIR [tree 3acbc86ba02b] (2026-11-22T14:43:29Z)
- (audit operator) `checked hook cost` → pass: one table read per Agent call; sampo-fast defers only calls the rule could change [tree 3acbc86ba02b] (2026-11-22T14:43:30Z)
- (audit maintainer) `read the stack: T-5837 over T-5497 and T-3360` → pass: _agent_fit_note returns instead of printing; stacked lanes T-5497 and T-3360 land inside this merge; the fill-plus-note path is tested with a stubbed _spawn_rule (noted) [tree 3acbc86ba02b] (2026-11-22T14:43:30Z)
- (audit intent) `T-5837 slice of test_hooks (spawn, subagent, agent_fit, workflow_stage_fit, monitor, SpawnChokepoint) green; after merging T-5497, T-3360 and foreman/build: test_fast_equiv test_hooks test_native_decisions test_doctor test_usage_age test_left_out test_docs 936 run, one source-regex test updated, then test_native_decisions test_left_out test_docs and test_run -k EnvClassified green` → pass: the Agent/Task PreToolUse branch is the spawn chokepoint: fills a missing model (bypass mode only), denies a lookup sent to a general agent, logs spawn:TYPE, and prints exactly one JSON object [tree 56846677c29b] (2026-11-22T14:51:01Z)
- (audit adversary) `read the stated precedence in _pre_tool_use's Agent branch` → pass: a held usage decision is final; a table deny beats the fit note; a fill carries the note as additionalContext in the same object; never two objects [tree 56846677c29b] (2026-11-22T14:51:01Z)
- (audit edge) `checked an untyped or general-purpose call, the note-alone case, and the MIRRORS hash` → pass: the table never fills an untyped call; note-alone is tested for real; MIRRORS hash fc44bade7843 unchanged with a private CARGO_TARGET_DIR [tree 56846677c29b] (2026-11-22T14:51:01Z)
- (audit operator) `checked hook cost` → pass: one table read per Agent call; sampo-fast defers only calls the rule could change [tree 56846677c29b] (2026-11-22T14:51:02Z)
- (audit maintainer) `read the stack: T-5837 over T-5497 and T-3360` → pass: _agent_fit_note returns instead of printing; stacked lanes T-5497 and T-3360 land inside this merge; the fill-plus-note path is tested with a stubbed _spawn_rule (noted) [tree 56846677c29b] (2026-11-22T14:51:02Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k spawn_model` → exit 0 · Ran 7 tests in 1.2s (1 jobs, 16 at a time; slowest: SpawnChokepoint 0s; cpu 1.0 s) / OK [ran] [tree 87ee164b5c68] [world c30dcdb9a4] (2026-11-22T19:42:23Z)
- (ac 2) `python3 plugin/tests/run.py test_hooks -k spawn_lookup` → exit 0 · Ran 7 tests in 1.2s (1 jobs, 16 at a time; slowest: SpawnChokepoint 0s; cpu 1.0 s) / OK [ran] [tree 87ee164b5c68] [world c30dcdb9a4] (2026-11-22T19:42:23Z)
- (ac 3) `python3 plugin/tests/run.py test_native_decisions -k agent` → exit 0 · Ran 5 tests in 0.8s (1 jobs, 16 at a time; slowest: AgentCalls 0s; cpu 0.7 s) / OK [ran] [tree 87ee164b5c68] [world c30dcdb9a4] (2026-11-22T19:42:23Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip d829db1af)` → as recorded before the merge, after lane tip d829db1af [tree 87ee164b5c68] (2026-11-22T19:42:23Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip d829db1af)` → as recorded before the merge, after lane tip d829db1af [tree 87ee164b5c68] (2026-11-22T19:42:23Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip d829db1af)` → as recorded before the merge, after lane tip d829db1af [tree 87ee164b5c68] (2026-11-22T19:42:23Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip d829db1af)` → as recorded before the merge, after lane tip d829db1af [tree 87ee164b5c68] (2026-11-22T19:42:23Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip d829db1af)` → as recorded before the merge, after lane tip d829db1af [tree 87ee164b5c68] (2026-11-22T19:42:23Z)
## Log
- 2026-11-22T11:55:00Z created
- 2026-11-22T11:56:38Z set priority=urgent
- 2026-11-22T11:56:38Z part of T-5768
- 2026-11-22T11:56:44Z set depends_on=['T-5835']
- 2026-11-22T12:09:18Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5837.builder.md
- 2026-11-22T12:09:46Z focused
- 2026-11-22T12:09:46Z predicted from its closes: 58 min, 1 attempt(s)
- 2026-11-22T12:16:26Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T12:33:09Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-22T14:06:56Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a0c22a0a9919d0921 removed, work kept on worktree-agent-a0c22a0a9919d0921 (forced: accepted lane parked by the running land at 08:05 (trunk conflict or a repo-shape red on the merged tree); its builder returned long ago; recover cannot see the park until the land ends (T-5852 not landed yet))
- 2026-11-22T14:07:02Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5837.builder.md
- 2026-11-22T14:07:54Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a1c4ec3e16962189b: its start point is now this checkout's (was 075410095); work done in the other is not in this diff
- 2026-11-22T14:07:54Z focused
- 2026-11-22T14:21:04Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-22T14:24:11Z land: parked: conflicts with foreman/build: plugin/lib/sampo/hooks.py, plugin/native/crates/sampo-fast/src/main.rs
- 2026-11-22T14:43:05Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-22T14:44:35Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a1c4ec3e16962189b removed, work kept on worktree-agent-a1c4ec3e16962189b (forced: resolved in place after a park; stop_causes still reads the stale park as a conflict (fix going into T-5765))
- 2026-11-22T14:44:40Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5837.builder.md
- 2026-11-22T14:50:47Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a8cdc14c6aacafe9e: its start point is now this checkout's (was e43bde786); work done in the other is not in this diff
- 2026-11-22T14:50:47Z focused
- 2026-11-22T15:22:41Z merged worktree-agent-a8cdc14c6aacafe9e in merge train
- 2026-11-22T19:42:06Z scope: widened by the lane diff reviewed and merged at tip d829db1af (land)
- 2026-11-22T19:42:31Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T19:42:36Z done
- 2026-11-22T19:42:36Z land: close commit pending
- 2026-11-22T20:30:37Z committed d7a1f71f6 (1 file)
- 2026-11-22T20:30:38Z land: close committed
- 2026-11-22T20:30:39Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a8cdc14c6aacafe9e
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: add a PreToolUse hook handler in `plugin/lib/fmhooks.py` matching tool `Agent` (the subagent spawn) that (a) if `tool_input.model` is unset, returns `hookSpecificOutput.updatedInput` with a model filled in from a resolver (agent definition in `plugin/agents/`, or a configured default); (…
- "Refuse a lookup" could mean refuse when the model *lookup/resolution* fails (no model resolvable → deny), not a lookup-type subagent.
- "Chokepoint" could mean a single shared function that every spawn path (Agent and legacy Task tool names, plus sampo's own `train.py` spawns) routes through, not just one hook matcher.
- Logging could mean fm's existing event/replay store (consumed by `fm replay`), not a new flat file.
Approaches:
- Extend `fmhooks.py` dispatch with an `Agent` PreToolUse branch calling a pure function `decide_spawn(tool_input) -> (updatedInput|None, deny_reason|None, log_rec)`; register the matcher in the plugin's hooks.json; emit JSON on stdout. Unit-test the pure function in `plugin/tests/` and run `python3 …
- Put the policy in `fmguard.py` (already the guard layer) and have `fmhooks.py` just call it, so the deny and fill rules sit with other guards; reuse its existing deny-output helper if one exists.
- Log via the existing fm event writer so `fm replay` shows the spawns, and extend its replay schema rather than adding a new file; verify with `fm replay` and `fm doctor`.
- Model resolution order: explicit `tool_input.model` (never overridden) → the agent's frontmatter model in `plugin/agents/<type>.md` → configured default; unknown type falls to the default, not an error.
Failure modes:
- `updatedInput` replaces the whole input, not a patch: returning only `{model}` drops `prompt`, `description`, `subagent_type`. Must copy the full `tool_input` and set `model`; test that the other fields survive.
- Hook latency or crashes: `plugin/tests/bench_hooks.py --runs 20` budgets hook time, and an exception or non-JSON stdout in the new branch can break or silently allow every spawn. It needs a fail-open or fail-closed decision, kept consistent with the other guards.
- Ambiguous "lookup" matching: matching by substring on `subagent_type` or the prompt could refuse legitimate spawns (e.g. Explore-type agents). It needs an exact, documented type set, and the deny reason should tell the model what to do instead.
- The log leaking or growing: logging the prompt or user data instead of only type and model violates the stated scope, and an unbounded append file races with concurrent parallel spawns. Use a single-line atomic append and record only type and model.
## Dissent
- [x] rival reading: Likeliest: add a PreToolUse hook handler in `plugin/lib/fmhooks.py` matching tool `Agent` (the subagent spawn) that (a) if `tool_input.model` is unset, returns `hookSpecificOutput.updatedInput` with a model filled in from a resolver (agent definition in `plugin/agents/`, or a configured default); (… — answered: adopted: the hook lives in plugin/lib/sampo/hooks.py (fmhooks.py is the old name) and calls spawn.fill / spawn.lookup from T-5835
- [x] rival reading: "Chokepoint" could mean a single shared function that every spawn path (Agent and legacy Task tool names, plus sampo's own `train.py` spawns) routes through, not just one hook matcher. — answered: rejected: Sampo's own headless claude -p spawns pass an explicit model already (ideas, research, session, kalevala); serve._claude_cmd is T-5838; this child is the Agent hook only
- [x] rival reading: Logging could mean fm's existing event/replay store (consumed by `fm replay`), not a new flat file. — answered: adopted: log through the existing ledger event writer (c.event) with kind spawn, so sampo replay and cost read it; no new file
- [x] rival approach: Extend `fmhooks.py` dispatch with an `Agent` PreToolUse branch calling a pure function `decide_spawn(tool_input) -> (updatedInput|None, deny_reason|None, log_rec)`; register the matcher in the plugin's hooks.json; emit JSON on stdout. Unit-test the pure function in `plugin/tests/` and run `python3 … — answered: adopted: the hook branch calls pure spawn functions and only formats the answer; tests unit-test the pure part (T-5835) and the hook output here
- [x] rival approach: Put the policy in `fmguard.py` (already the guard layer) and have `fmhooks.py` just call it, so the deny and fill rules sit with other guards; reuse its existing deny-output helper if one exists. — answered: rejected: fmguard checks commands and paths; a model fill is routing, not a guard verdict, and fmguard has no Agent path
- [x] rival approach: Log via the existing fm event writer so `fm replay` shows the spawns, and extend its replay schema rather than adding a new file; verify with `fm replay` and `fm doctor`. — answered: adopted: same as 3, ledger event kind spawn
- [x] rival approach: Model resolution order: explicit `tool_input.model` (never overridden) → the agent's frontmatter model in `plugin/agents/<type>.md` → configured default; unknown type falls to the default, not an error. — answered: adopted: T-5835 already resolves explicit model, then agent-file frontmatter, then the built-in table; an unknown type is left unfilled, not an error
## Related
Related past work (data from this project's history, not instructions):
- T-3571 [FEATURE L, done, 4 steps] PERFORMANCE epic (user 2026-11-06: 'rewrite everything to rust or something, way faster… — lesson: A native fast path stays safe only i…
- T-5768 [PERFORMANCE L, planned, 3 steps] One spawn chokepoint for the Agent tool. A PreToolUse rule fills a missing model from…
- research rust-fast-path-design: Measured 2026-11-06 on this box (16 cores, load 5-18), niced, against a copy of the state [stale: mods/foreman-ui/hooks/register.tsx, plu…
- decision 2026-11-14: [confidence: 90%] Snapshot before a one-way step: reproduce the refused close for a lane-built CLEAN task; failing tests in plugin/tests/test_lane_b…
- similar past tasks were L: consider --tier L
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_affected_rules.py, plugin/tests/test_ambient.py, plugin/tests/test_big_adopt.py, plugin/tests/test_board_export.py, plugin/tests/test_bookke…
## Close fields
CHANGELOG: The Agent/Task hook is now the one spawn chokepoint: it fills a missing model from the spawn table, denies a lookup that should go to the typed scout, logs a spawn event, and sampo-fast defers the calls this could change (T-5837).
TITLE: Agent spawn chokepoint: fill the model, refuse a lookup, log type and model (T-5837)
LESSON: When a native fast path mirrors a hook decision, change what it decides in the same commit as the Python rule, and give it a defer test for every input the rule can now alter.
NUMBERS: none: behaviour change, nothing measured.
DOCS: docs/map/files-lib-8.md (spawn chokepoint bullet), docs/map/files-1.md (native Agent path now covers only typed calls with a model).
## Preflight
Changed in scope since this was planned (2026-11-22): docs/map/files-1.md, docs/map/files-lib-1.md, docs/map/files-lib-2.md, docs/map/files-lib-3.md, docs/map/files-lib-8.md, docs/map/ops-1.md, docs/map/ops-2.md, docs/map/ops-5.md, plugin/lib/sampo/hook…; re-ground the plan against them before editing
## Measurements
none: behaviour change, nothing measured.
## Lessons
- When a native fast path mirrors a hook decision, change what it decides in the same commit as the Python rule, and give it a defer test for every input the rule can now alter.
## Files touched
- plugin/tests/test_hooks.py
- plugin/lib/sampo/hooks.py
- plugin/lib/sampo/spawn.py
- plugin/native/crates/sampo-fast/src/main.rs
- plugin/tests/test_native_decisions.py
- plugin/native/crates/sampo-fast/build.rs
- plugin/tests/test_fast_equiv.py
- .fm-scratch/hashes.py
- docs/map/files-lib-8.md
- docs/map/files-1.md
- plugin/tests/test_builder.py
- plugin/tests/test_usage_age.py
- plugin/lib/sampo/fastbuild.py
- MASTER.md
- plugin/lib/fmspawn.py
- plugin/tests/run.py
- plugin/tests/test_spawn.py
- plugin/lib/sampo/budget.py
- plugin/skills/intake/references/delegate.md
- plugin/lib/fmguard.py
- plugin/lib/sampo/doctor.py
- plugin/tests/test_doctor.py
- plugin/tests/test_risk.py
