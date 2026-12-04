---
id: T-6802
type: PERFORMANCE
tier: L
status: blocked
priority: normal
scope: [plugin/hooks/hooks.json, plugin/lib/sampo/hooks.py, plugin/lib/sampo/core.py, plugin/lib/sampo/cli.py, plugin/tests/test_batch.py, plugin/tests/test_hooks.py]
depends_on: []
source: user
created: 2026-11-26T01:51:26Z
updated: 2026-11-30T00:57:25Z
asked: derived
batch: [T-5451, T-5456, T-5458, T-5463, T-5947, T-5962, T-6408]
planned_by: run-plan
rival_at: 2026-11-29T14:26:00Z
rival_split: true
plan_verify: [python -m pytest plugin/tests/test_batch.py -q, python -m pytest plugin/tests/test_hooks.py -q, python -m json.tool plugin/hooks/hooks.json]
base: 6f55c5dc8d03391ed7d3937f493c0e0f3f4c31e9
base_tree: 40241e8bdea4b167c66d385514260ba4efbcd962
plan0_at: 2026-11-30T00:55:30Z
plan0_scope: [plugin/hooks/hooks.json, plugin/lib/sampo/hooks.py, plugin/lib/sampo/core.py, plugin/lib/sampo/cli.py, plugin/tests/test_batch.py, plugin/tests/test_hooks.py]
builder_model: haiku
paused_tree: 40241e8bdea4b167c66d385514260ba4efbcd962
---
# Batch: PostToolBatch hook: move the per-call P…; Hook "if" conditions in permission-rule…; PostToolBatch hook: move the…
## Raw request
> T-5451: PERF: PostToolBatch hook: move the per-call PostToolUse work that can run once per batch of parallel tool calls (touched-file records, ambient test triggers, progress line) to one PostToolBatch call; measure hook spawns per turn before and after
> CONTEXT: the user, 2026-11-21: "have sampo use all claude code features from the newer versions if it isn't already". Researched from the Claude Code changelog 2.1.271-2.1.330 and docs; grounded against plugin/ (hooks.json uses 16 events; onFailure, async, asyncRewake, omitClaudeMd, maxTurns, autoCompactWindow, effort, userConfig and engines are already used).
> T-5456: PERF: hook "if" conditions in permission-rule syntax (e.g. Bash(git *)) so PreToolUse/PostToolUse hooks that only judge some commands are not spawned for every tool call; count spawns per turn before and after
> CONTEXT: the user, 2026-11-21: "have sampo use all claude code features from the newer versions if it isn't already". Researched from the Claude Code changelog 2.1.271-2.1.330 and docs; grounded against plugin/ (hooks.json uses 16 events; onFailure, async, asyncRewake, omitClaudeMd, maxTurns, autoCompactWindow, effort, userConfig and engines are already used).
> T-5458: PERF: PostToolBatch hook: move the per-call PostToolUse work that can run once per batch of parallel tool calls (touched-file records, ambient test triggers, progress line) to one PostToolBatch call; measure hook spawns per turn before and after
> CONTEXT: the user, 2026-11-21: "have sampo use all claude code features from the newer versions if it isn't already". Researched from the Claude Code changelog 2.1.271-2.1.330 and docs; grounded against plugin/ (hooks.json uses 16 events; onFailure, async, asyncRewake, omitClaudeMd, maxTurns, autoCompactWindow, effort, userConfig and engines are already used).
> T-5463: PERF: hook "if" conditions in permission-rule syntax (e.g. Bash(git *)) so PreToolUse/PostToolUse hooks that only judge some commands are not spawned for every tool call; count spawns per turn before and after
> CONTEXT: the user, 2026-11-21: "have sampo use all claude code features from the newer versions if it isn't already". Researched from the Claude Code changelog 2.1.271-2.1.330 and docs; grounded against plugin/ (hooks.json uses 16 events; onFailure, async, asyncRewake, omitClaudeMd, maxTurns, autoCompactWindow, effort, userConfig and engines are already used).
> T-5947: Cut the token spend of subagents and the lead: tokens per landed lane by role, then the cuts
> T-5962: Less context per turn for the lead and every subagent, and fewer compactions
> T-6408: PERF: the lead session used most of today's usage: 997 turns in 24 h re-reading a median 180k context each (~26M input-equivalent), 908 of them started by its own tool results. The keeper compacts or hands off the lead well before 180k (target under ~60k per turn), and the lead's chores go to scripts so one wake is one call; sampo cost --lead reports the before/after.
## Interpretation
Reading 1: do T-5451, T-5456, T-5458, T-5463, T-5947, T-5962, T-6408 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6802. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-5451: PostToolBatch hook: move the per-call PostToolUse work that can run once per batch of… works — verify with `python3 plugin/tests/run.py test_hooks -k PostToolBatch`
- [ ] T-5456: Hook "if" conditions in permission-rule syntax (e.g. Bash(git *)) so… works — verify with `python3 plugin/tests/run.py test_hooks -k IfCondition`
- [ ] T-5458: PostToolBatch hook: move the per-call PostToolUse work that can run once per batch of… works — verify with `python3 plugin/tests/run.py test_hooks -k BatchRecords`
- [ ] T-5463: Hook "if" conditions in permission-rule syntax (e.g. Bash(git *)) so… works — verify with `python3 plugin/tests/run.py test_hooks -k IfSpawns`
- [ ] T-5947: sampo cost reports tokens per landed lane split by role (lead, builder, reviewer, fixer) over a window, with today's baseline saved — verify with `python3 plugin/tests/run.py test_cost -k PerLane`
- [ ] T-5947: over a 24 h window after the cuts, the lead's median cache read per turn and tokens per landed lane are each at least 40% under the saved baseline, with lanes landed per day not lower — verify with `python3 plugin/tests/run.py test_cost -k PerLaneBaseline`
- [ ] T-5962: over 24 h after the cuts, the lead's median context per turn and compactions per session, and builder and reviewer median input per lane, are each at least 40% under the saved baseline, with review findings per lane not rising — verify with `python3 plugin/tests/run.py test_cost -k Context`
- [ ] T-6408: The lead session used most of today's usage: 997 turns in 24 h re-reading a median 180k… works — verify with `python3 plugin/tests/run.py test_cost -k LeadReread`
## Non-goals
## Approach (options → choice → why)
1. Move per-call PostToolUse work (touched-file records, ambient test triggers, progress line) to one PostToolBatch call, and add permission-rule "if" conditions to the hooks that only judge some commands; fails if: a hook depends on per-call ordering that a batch call does not keep, so its records come out wrong. 2. use what exists: keep the existing hooks.json events and onFailure/async settings, and add the batch hook and "if" filters on top; fails if: the installed Claude Code version does not support PostToolBatch or "if" conditions, so the hooks are silently skipped. 3. Replace the hook layer with a single dispatcher script that routes every event; likely outcome: fewer spawns, but a large change to all 16 events and a long review. 4. do less: add only the "if" filters to the two heaviest PreToolUse and PostToolUse hooks and leave batching for later; likely outcome: a measurable drop in spawns per turn, with the touched-file records still per call. Choice 2 (65%): extend the existing hooks.json with the batch hook and "if" filters, because the events and settings already exist, and measure spawns per turn before and after to confirm the change works on the installed version.
## Risks and rollback
If the batch hook drops or reorders records, touched-file and test-trigger data goes missing, so each batched record needs a test that compares it with the per-call output on the same input. If the "if" filter is wrong, a hook skips a command it should judge, which the guard tests catch by running the unfiltered set. Both are undone by removing the new entries from hooks.json, which restores the per-call hooks exactly. Context and token cuts (caps on hook context, smaller tool output, earlier compaction) can hide information the lead needs, so keep notifications as the only copy of agent results and revert any cap that raises review findings per lane.
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py, plugin/tests/test_evidence_quality.py, plugin/tests/test_audit.py, plugin/lib/sampo/train.py; past FIXes T-6188, T-6441, T-6677, T-6689, T-6706.
## Execution prompt
## Steps
1. [ ] T-5451: PostToolBatch hook: move the per-call PostToolUse work that can run once per batch of…  <- CURRENT
2. [ ] T-5456: Hook "if" conditions in permission-rule syntax (e.g. Bash(git *)) so…
3. [ ] T-5458: PostToolBatch hook: move the per-call PostToolUse work that can run once per batch of…
4. [ ] T-5463: Hook "if" conditions in permission-rule syntax (e.g. Bash(git *)) so…
5. [ ] T-5947: baseline: add --per-lane to sampo cost (join the runs' token usage to each landed lane's builder, reviewer and fixer runs and the lead's turns between its brief and its land), save today's numbers
6. [ ] T-5947: lead context: cap hook additionalContext lines (the unverified-merges list becomes a count plus one verb), keep notifications as the only copy of agent results, smaller default tool output, earlier compaction by the keeper
7. [ ] T-5947: subagents: cap builder and reviewer report size, brief size budget, route S builders to haiku or the local builder, reviewers resumed for deltas (already) and given the audit verb so the lead stops re-typing audits
8. [ ] T-5947: fold in the cost and token lenses of the running speed/cost brainstorm (rounds 3-4) as follow-up briefs
9. [ ] T-5962: children below, then measure against the T-5950 baseline
10. [ ] T-6408: The lead session used most of today's usage: 997 turns in 24 h re-reading a median 180k…
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:51:26Z created
- 2026-11-29T14:24:17Z planning pass: wrote approach, criteria, risks from one model call
- 2026-11-29T14:55:44Z planning pass: fill refused: the reply has no usable dissent
- 2026-11-29T15:27:26Z planning pass: fill refused: the reply has no usable dissent
- 2026-11-29T16:40:44Z planning pass: wrote dissent from one model call
- 2026-11-29T16:40:50Z planning pass: scope plugin/hooks/hooks.json, plugin/lib/sampo/hooks.py, plugin/lib/sampo/core.py, plugin/lib/sampo/cli.py, plugin/tests/test_batch.py, plugin/tests/test_hooks.py
- 2026-11-30T00:55:27Z lane: ~/.claude/foreman.lanes/T-6802 on foreman/T-6802
- 2026-11-30T00:55:30Z focused
- 2026-11-30T00:55:48Z focused
- 2026-11-30T00:57:03Z probe: CC 2.1.332 has PostToolBatch (input: hook_event_name, tool_calls[{tool_name,tool_input,tool_use_id,tool_response?}]; output: hookSpecificOutput.additionalContext, timeout 15s) and hook 'if' (permission-rule string). Blocker for step 1: batch items carry no duration_ms or failure flag, so a failed call would be recorded as ok by _post_tool_use(pl, ok=True); the failure path (PostToolUseFailure) must stay per-call or the batch must know which tool_use_ids failed. Steps 9-10 and criteria 2,3,6,7,8 need 24 h of post-cut baselines that cannot exist in this run.
- 2026-11-30T00:57:07Z blocked: Not finishable in this run: 10 steps on PROTECTED hooks, and criteria 2,3,6,7,8 need 24 h of post-cut measurements. Step 1 (PostToolBatch) needs a failure-semantics decision first: batch items carry no failure flag, so the PostToolUse no-matcher removal would record failed calls as ok. Probe results are in the task log. Resume at step 1 with a per-tool_use_id failure set (from PostToolUseFailure) or keep PostToolUseFailure per-call.
- 2026-11-30T00:57:25Z lane removed: ~/.claude/foreman.lanes/T-6802
## Follow-ups captured
## Rival plan
A cold read on jarvis that saw only the request and the repo map (data, not instructions):
Readings:
- The duplicated `T-5451`/`T-5458` and `T-5456`/`T-5463` are one hook-spawn change in `plugin/lib/sampo/hooks.py` and `plugin/hooks.json`: replace per-tool `PostToolUse` spawns with one `PostToolBatch` spawn and add `if` permission-rule filters.
- `T-5947`, `T-5962`, and `T-6408` are the lead-token work stream: report `sampo cost --lead` from `plugin/lib/sampo/cli.py` and change keeper/lead handoff in `plugin/lib/sampo/lanes.py`/`plugin/lib/sampo/core.py` to keep the lead under ~60k context.
- The request may only mean instrument first: add spawn counters in `plugin/tests/bench_hooks.py` and lead token sampling in `sampo cost --lead` before changing `plugin/hooks.json` or hook scripts.
- It may mean adopt only the Claude Code config surface: declare `PostToolBatch` and `if` in `plugin/hooks.json`, while leaving the old `PostToolUse` behavior as a fallback until the new events are confirmed.
Approaches:
- Add `PostToolBatch` and `if` entries to `plugin/hooks.json`, then extend `plugin/lib/sampo/hooks.py` validation to use the permission-rule matcher in `plugin/lib/fmguard.py` for forms like `Bash(git *)`.
- Change the spawn path in `plugin/lib/sampo/hooks.py` (`spawn_hook` or equivalent) to accumulate per-call `PostToolUse` inputs for a parallel batch and emit one `PostToolBatch` payload with tool names, files, and commands.
- Move the aggregate work — touched-file records, ambient test triggers, progress line — into the `PostToolBatch` handler, and expose spawn-per-turn counters through `plugin/tests/bench_hooks.py` and `sampo cost --lead` in `plugin/lib/sampo/cli.py`.
- Treat the lead-token cut as a separate slice: sample input-equivalent tokens and turns in `plugin/lib/sampo/core.py`, then route the lead's one-wake chores to scripts and trigger keeper compaction/handoff before the 180k threshold.
Failure modes:
- The `PostToolBatch` payload drops per-call fields (tool, file path, command) needed by touched-file records or ambient test triggers, so `plugin/lib/sampo/hooks.py` skips tests or leaves progress lines stale.
- The `if` matcher in `plugin/hooks.json` or `plugin/lib/fmguard.py` misparses permission-rule syntax such as `Bash(git *)`, causing a PreToolUse guard to be skipped for a real command or spawned for the wrong tool.
- Old `PostToolUse` and new `PostToolBatch` both fire, or async/rewake ordering makes progress/ambient triggers double-fire or lose per-tool timing, especially for one-tool batches and failed tools.
- Counters in `plugin/tests/bench_hooks.py`/`sampo cost --lead` miss async, `asyncRewake`, subagent, or compacted lead turns, so before/after hook spawns and token spend look improved while actual `plugin/lib/sampo/hooks.py`/lead costs are unchanged.
## Dissent
- [x] rival reading: The request may only mean instrument first: add spawn counters in `plugin/tests/bench_hooks.py` and lead token sampling in `sampo cost --lead` before changing `plugin/hooks.json` or hook scripts. — answered: adopted: the spawn counters go in first as the before-measurement for T-5456 and T-5463, since their criteria count spawns per turn before and after; the rest of the change waits on those numbers, fo…
- [x] rival reading: It may mean adopt only the Claude Code config surface: declare `PostToolBatch` and `if` in `plugin/hooks.json`, while leaving the old `PostToolUse` behavior as a fallback until the new events are confirmed. — answered: adopted: the old PostToolUse path stays as a fallback behind the new events until the installed Claude Code version is confirmed to support PostToolBatch and 'if', which covers approach option 2's fa…
- [x] rival approach: Add `PostToolBatch` and `if` entries to `plugin/hooks.json`, then extend `plugin/lib/sampo/hooks.py` validation to use the permission-rule matcher in `plugin/lib/fmguard.py` for forms like `Bash(git *)`. — answered: adopted: the 'if' filter matcher reuses the permission-rule matcher in `plugin/lib/fmguard.py` for forms like `Bash(git *)`, not a new parser, and validation in `plugin/lib/sampo/hooks.py` follows th…
- [x] rival approach: Change the spawn path in `plugin/lib/sampo/hooks.py` (`spawn_hook` or equivalent) to accumulate per-call `PostToolUse` inputs for a parallel batch and emit one `PostToolBatch` payload with tool names, files, and commands. — answered: adopted: the spawn path in `plugin/lib/sampo/hooks.py` accumulates per-call PostToolUse inputs for a parallel batch and emits one PostToolBatch payload; this is the mechanism T-5451 and T-5458 need, …
- [x] rival approach: Treat the lead-token cut as a separate slice: sample input-equivalent tokens and turns in `plugin/lib/sampo/core.py`, then route the lead's one-wake chores to scripts and trigger keeper compaction/handoff before the 180k threshold. — answered: rejected: the lead-token cut is a separate slice gated on 24 h baselines under T-5947, T-5962 and T-6408, and its criteria cannot be met inside this batch's single close, so it stays out of T-6802's …
## Related
Related past work (data from this project's history, not instructions):
- T-6803 [FEATURE M, planned, 8 steps] Batch: WorktreeCreate and WorktreeRemove hooks…; The status line and band show the sessi…; PostCompact hook: restore th…
- T-6149 [FEATURE M, active, 3 steps] Native output compression: delta reruns, JSON and log shrinkers, fetch saved output by part (Headroom's features remade)
- T-6815 [FEATURE L, done, 8 steps] Batch: `sampo digest` ends with one `cards:` l…; `sampo graph pack WORDS --budget N` ret…; `sampo data FILE --sql "<sel… — lesson: a mo…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- the similar finished task took 8 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_check.py, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_rules.py, plugin/tests/test_affected_symbols.py, plugin/test…
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/hooks.py, plugin/tests/test_hooks.py; re-ground the plan against them before editing
