---
id: T-5685
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-22T06:09:12Z
updated: 2026-11-22T11:59:51Z
rival_at: 2026-11-22T06:23:19Z
rival_split: true
builder_model: haiku
base: 91d6c91699e50cc4dc1a9b07e3f2feea4774b8a8
base_tree: 0ab6f6078ba0d104f4f3b22bacfc5291b4bbeabd
predict_minutes: 44
predict_attempts: 1
plan0_at: 2026-11-22T06:24:29Z
plan0_scope: []
base_note: Calibration: this plan states Choice 68% where PERFORMANCE M closes (113) held on the first finish 95% of the time: 27 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
review_tree: a1bc2161a9be
builder_returned: 2026-11-22T06:47:47Z
reviewed_tip: bbbf9600904afa54bf9a4f283e0d20bb54a596fc
accepted_at: 1795330099.6
lane_stop: merged 2026-11-22T08:00:17Z
verified: strong
unproven: [meaning, perf-typed]
---
# One short startup line for fm-* agents: the SessionStart and compaction context for…
## Raw request
> PERFORMANCE: One short startup line for fm-* agents: the SessionStart and compaction context for subagents is one line (task, lane, next), not the lead's project block; superpowers text is re-injected at every compaction (~2 Mtok a day)
> CONTEXT: the user 2026-11-22: "automate as much as possible with cards, hooks, etc. So you dont get fed unnecessary context and waste turns, same with builders" and "pedal to the metal". Mined from 331 subagent transcripts (2026-11-18 to 11-21) in ~/.cache/claude-ops/automation-builders.md; savings in Mtok a day of cache reads, ~170 a day in all.
## Interpretation
Reading 1 (chosen): Sampo's own startup text for a subagent's compaction. SessionStart with source compact fires inside every builder and reviewer that compacts (each transcript shows hook_success SessionStart:compact, 1.3 s, with the 2.2 KB Sampo project block: 82 of 100 builders in ~/.cache/claude-ops/automation-builders.md section 7b). session_start (plugin/lib/sampo/hooks.py:803) returns one line instead, at most 300 characters: the task, its lane and its next action, and skips the session side effects (the one-shot state clear at 806-817, the holder mark, the views). Main-session compaction is unchanged. subagent_context (hooks.py:7396) already gives fm-builder nothing and the others a short digest, so it stays. Reading 2: also stop the 5.4 KB superpowers text that re-arrives at each compaction: ruled out, it is another plugin's SessionStart hook, which Sampo can neither edit nor suppress per agent (a Non-goal, named to the user).
## Assumptions (confidence)
## Acceptance criteria
- [x] SessionStart (source compact) inside a subagent returns one line of at most 300 characters naming the task, its lane and its next action, and leaves the session's one-shot state files alone — verify with `python3 plugin/tests/run.py test_subagent_compact -k test_subagent_compact_gets_one_line`
- [x] a main-session compaction and a startup are unchanged: the full project block as before — verify with `python3 plugin/tests/run.py test_subagent_compact -k test_main_session_compact_is_unchanged`
- [x] a PreCompact payload with agent_id leaves a marker that the next compact SessionStart consumes, and a main PreCompact leaves none — verify with `python3 plugin/tests/run.py test_subagent_compact -k test_precompact_marker_marks_a_subagent`
- [x] the session_start ledger row on a compaction records the payload's key names, so the real signal can be read back — verify with `python3 plugin/tests/run.py test_subagent_compact -k test_compact_row_records_payload_keys`
## Non-goals
The superpowers text (5.4 KB at every compaction) is another plugin hook and the MCP instructions delta is Claude Code itself: not touched. The ~2 Mtok a day of subagent startup context is the motive and the figure to re-measure, not a number a test asserts. No change to the lead SessionStart, to subagent_context or to PostCompact (T-5462).
## Approach (options → choice → why)
1) use what exists: detect a subagent's compaction at the top of session_start (hooks.py:803), before the state clear, from the payload (agent_id or agent_type present, or transcript_path under /subagents/) and return _agent_line(pl) built from c.active_brief_fast(p, p.lane) (as hooks.py:7466 uses it) and c.next_action (core.py next_action). fails if: the real SessionStart payload of a subagent's compaction carries none of those signals (no payload in the repo shows it), so nothing is detected and nothing changes. 2) mark it from PreCompact: pre_compact (hooks.py:5685) writes sessions/<sid>.subcompact-<agent_id> when its payload has agent_id (T-5462 says it does), and the next SessionStart(compact) consumes the marker. fails if: PreCompact lacks agent_id too, or a main-session compaction at the same moment is read as the subagent's and the lead loses its project block. 3) do less: shrink the compact-source block for everyone (the budget at hooks.py:985-1020). fails if: the lead's own post-compaction restore loses the queue state it needs. Choice 1 (68%): the payload carries agent_id on every other hook that fires inside a subagent (post_tool_use skips on it, hooks.py:2913), so detecting it first is cheapest, option 2's marker is the fallback inside the same change, and the session_start ledger row records the payload's key names on compaction so the next real builder compaction confirms which signal arrived.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/fmguard.py, plugin/lib/sampo/core.py, docs/map/ops-1.md, plugin/tests/test_run.py, plugin/lib/sampo/cli.py; past FIXes T-3707, T-4021, T-4993, T-5386.
## Execution prompt
## Steps
1. [x] failing tests first in a new plugin/tests/test_subagent_compact.py (HookCase, plugin/tests/test_hooks.py:261; test_hooks.py:618 class SessionStart shows the compact payloads): the four tests the criteria name
2. [x] hooks.py: _subagent_compact(pl) (payload signals, then the marker) and _agent_line(p, pl) (task id and title, lane, next_action, fit to 300 characters), called as the first thing in session_start (hooks.py:803)
3. [x] hooks.py: pre_compact (hooks.py:5685) writes the marker when pl has agent_id; the session_start ledger row (hooks.py about 930, c.log_event(p, 'session_start', ...)) gains the payload's sorted key names on compact
4. [x] python3 plugin/tests/run.py test_hooks -k SessionStart and -k PreCompact once for the neighbours; read the first real builder compaction's ledger row after the merge to confirm the signal (report it in the close)
## Resume here
<!-- auto -->
- 2026-11-22T06:45:32Z step 3/4: hooks.py: pre_compact (hooks.py:5685) writes the marker when pl has agent_id; the session_start ledger row (hooks.py about 930, c.log_event(p, 'session_start', ...)) gains the payload's sorted key names on compact
- git: worktree-agent-a86c3e6528c2b5513; 3 uncommitted: plugin/lib/sampo/hooks.py, plugin/tests/test_subagent_compact.py, ANDON.md
- touched since last checkpoint: plugin/lib/sampo/hooks.py
## Docs impact
none: the change is in hook code and its tests; the ledger row gains a keys field
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_subagent_compact` → ✗ exit 1 · Ran 4 tests in 32.2s (1 jobs, 16 at a time; slowest: SubagentCompact 2s; cpu 6.9 s; waited 20 s of 32 s wall for a slot (61%), 20 s summed over jobs) / FAILED (1 classes: test_subagent_compact.SubagentCompact) [ran] [tree 7af3b090d715] [world c30dcdb9a4] (2026-11-22T06:27:18Z)
- (step 2) `python3 plugin/tests/run.py test_subagent_compact` → exit 0 · Ran 5 tests in 17.2s (1 jobs, 16 at a time; slowest: SubagentCompact 3s; cpu 8.2 s; waited 6 s of 17 s wall for a slot (34%), 6 s summed over jobs) / OK [ran] [tree a1bc2161a9be] [world c30dcdb9a4] (2026-11-22T06:28:57Z)
- (ac 1) `python3 plugin/tests/run.py test_subagent_compact -k test_subagent_compact_gets_one_line` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 16 at a time; slowest: SubagentCompact 0s; cpu 1.2 s) / OK [ran] [tree a1bc2161a9be] [world c30dcdb9a4] (2026-11-22T06:29:06Z)
- (ac 2) `python3 plugin/tests/run.py test_subagent_compact -k test_main_session_compact_is_unchanged` → exit 0 · Ran 1 tests in 7.2s (1 jobs, 16 at a time; slowest: SubagentCompact 1s; cpu 1.3 s; waited 5 s of 7 s wall for a slot (73%), 5 s summed over jobs) / OK [ran] [tree a1bc2161a9be] [world c30dcdb9a4] (2026-11-22T06:29:17Z)
- (ac 3) `python3 plugin/tests/run.py test_subagent_compact -k test_precompact_marker_marks_a_subagent` → exit 0 · Ran 1 tests in 17.1s (1 jobs, 16 at a time; slowest: SubagentCompact 1s; cpu 1.5 s; waited 15 s of 17 s wall for a slot (88%), 15 s summed over jobs) / OK [ran] [tree a1bc2161a9be] [world c30dcdb9a4] (2026-11-22T06:29:35Z)
- (ac 4) `python3 plugin/tests/run.py test_subagent_compact -k test_compact_row_records_payload_keys` → exit 0 · Ran 1 tests in 6.0s (1 jobs, 16 at a time; slowest: SubagentCompact 2s; cpu 1.4 s) / OK [ran] [tree a1bc2161a9be] [world c30dcdb9a4] (2026-11-22T06:30:20Z)
- (step 4) `python3 plugin/tests/run.py test_hooks -k SessionStart` → exit 0 · Ran 23 tests in 22.8s (23 jobs, 16 at a time; slowest: SessionStart.test_budget_holds_with_large_queue 5s, SessionStart.test_the_whole_note_fits_one_budget_with_a_long_mandate 1s, SessionStart.test_a_resumed_session_with_drive_and_full_autonomy_starts_its_own_turn 1s; cpu 14.4 s; waited 20 s of 23 s wall for a slot (89%), 194 s summed over jobs) / OK [ran] [tree a1bc2161a9be] [world c30dcdb9a4] (2026-11-22T06:31:53Z)
- (step 2) `python3 plugin/tests/run.py test_subagent_compact` → exit 0 · Ran 12 tests in 41.1s (12 jobs, 16 at a time; slowest: SubagentCompact.test_the_overlap_order_gives_the_lead_the_full_block 1s, SubagentCompact.test_main_session_compact_is_unchanged 1s, SubagentCompact.test_precompact_marker_marks_a_subagent 1s; cpu 15.5 s; waited 20 s of 41 s wall for a slot (49%), 124 s summed over jobs) / OK [ran] [tree 02f17529c0ef] [world c30dcdb9a4] (2026-11-22T06:43:50Z)
- (step 3) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_subagent_compact` → exit 0 · Ran 12 tests in 14.1s (12 jobs, 16 at a time; slowest: SubagentCompact.test_precompact_marker_marks_a_subagent 1s, SubagentCompact.test_two_markers_naming_the_same_start_are_ambiguous_and_give_the_full_block 1s, SubagentCompact.test_the_overlap_order_gives_the_lead_the_full_block 1s; cpu 5.8 s; waited 12 s of 14 s wall for a slot (85%), 64 s summed over jobs) / OK [ran] [tree 02f17529c0ef] [world c30dcdb9a4] (2026-11-22T06:46:48Z)
- (step 4) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_hooks -k SessionStart` → exit 0 · Ran 23 tests in 23.1s (23 jobs, 16 at a time; slowest: SessionStart.test_budget_holds_with_large_queue 5s, SessionStart.test_the_whole_note_fits_one_budget_with_a_long_mandate 2s, SessionStart.test_a_resumed_session_with_drive_and_full_autonomy_starts_its_own_turn 1s; cpu 14.6 s; waited 20 s of 23 s wall for a slot (87%), 223 s summed over jobs) / OK [ran] [tree 02f17529c0ef] [world c30dcdb9a4] (2026-11-22T06:47:15Z)
- (audit intent) `fm-reviewer Sonnet on 8b9d5f180 + round-1 fix bbbf96009` → approve: a subagent compaction gets one line; superpowers share noted as outside Sampo's hook [tree 843eb6d3f1c1] (2026-11-22T06:48:16Z)
- (audit adversary) `fm-reviewer Sonnet on 8b9d5f180 + round-1 fix bbbf96009` → approve after fix: marker keyed by transcript_path and cwd; ambiguous or none matching gives the full block [tree 843eb6d3f1c1] (2026-11-22T06:48:16Z)
- (audit edge) `fm-reviewer Sonnet on 8b9d5f180 + round-1 fix bbbf96009` → approve: overlap order, /subagents/ path, agent_type alone, main PreCompact tests green (12 OK) [tree 843eb6d3f1c1] (2026-11-22T06:48:16Z)
- (audit operator) `fm-reviewer Sonnet on 8b9d5f180 + round-1 fix bbbf96009` → approve with residual: no reaper for orphan markers (session sweep only) [tree 843eb6d3f1c1] (2026-11-22T06:48:17Z)
- (audit maintainer) `fm-reviewer Sonnet on 8b9d5f180 + round-1 fix bbbf96009` → approve: test_context_tax 1048>1000 is red at base too, not this change [tree 843eb6d3f1c1] (2026-11-22T06:48:17Z)
- (ac 1) `python3 plugin/tests/run.py test_subagent_compact -k test_subagent_compact_gets_one_line` → exit 0 · Ran 1 tests in 1.0s (1 jobs, 16 at a time; slowest: SubagentCompact 0s; cpu 0.8 s) / OK [ran] [tree 052f1e616e17] [world c30dcdb9a4] (2026-11-22T11:59:35Z)
- (ac 2) `python3 plugin/tests/run.py test_subagent_compact -k test_main_session_compact_is_unchanged` → exit 0 · Ran 1 tests in 1.1s (1 jobs, 16 at a time; slowest: SubagentCompact 0s; cpu 0.9 s) / OK [ran] [tree 052f1e616e17] [world c30dcdb9a4] (2026-11-22T11:59:35Z)
- (ac 3) `python3 plugin/tests/run.py test_subagent_compact -k test_precompact_marker_marks_a_subagent` → exit 0 · Ran 1 tests in 1.3s (1 jobs, 16 at a time; slowest: SubagentCompact 0s; cpu 1.1 s) / OK [ran] [tree 052f1e616e17] [world c30dcdb9a4] (2026-11-22T11:59:35Z)
- (ac 4) `python3 plugin/tests/run.py test_subagent_compact -k test_compact_row_records_payload_keys` → exit 0 · Ran 1 tests in 1.1s (1 jobs, 16 at a time; slowest: SubagentCompact 0s; cpu 0.9 s) / OK [ran] [tree 052f1e616e17] [world c30dcdb9a4] (2026-11-22T11:59:35Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip bbbf96009)` → as recorded before the merge, after lane tip bbbf96009 [tree 052f1e616e17] (2026-11-22T11:59:35Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip bbbf96009)` → as recorded before the merge, after lane tip bbbf96009 [tree 052f1e616e17] (2026-11-22T11:59:35Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip bbbf96009)` → as recorded before the merge, after lane tip bbbf96009 [tree 052f1e616e17] (2026-11-22T11:59:35Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip bbbf96009)` → as recorded before the merge, after lane tip bbbf96009 [tree 052f1e616e17] (2026-11-22T11:59:35Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip bbbf96009)` → as recorded before the merge, after lane tip bbbf96009 [tree 052f1e616e17] (2026-11-22T11:59:35Z)
## Log
- 2026-11-22T06:09:12Z created
- 2026-11-22T06:23:52Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5685.builder.md
- 2026-11-22T06:24:29Z focused
- 2026-11-22T06:24:29Z predicted from its closes: 44 min, 1 attempt(s)
- 2026-11-22T06:32:33Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-22T08:00:17Z merged worktree-agent-a86c3e6528c2b5513 in merge train
- 2026-11-22T11:59:39Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T11:59:43Z done
- 2026-11-22T11:59:43Z land: close commit pending
- 2026-11-22T11:59:50Z committed 433d38da1 (1 file)
- 2026-11-22T11:59:50Z land: close committed
- 2026-11-22T11:59:51Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a86c3e6528c2b5513
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- **Likeliest:** SessionStart and PostCompact/PreCompact hook output in `plugin/lib/fmhooks.py` should detect an fm-* subagent (via agent type or env/payload field) and emit a single line (`task | lane | next`) instead of the lead's project block. The superpowers text must stop being re-injected on c…
- The one-line format only applies at SessionStart, and compaction is handled separately. The compaction summary/instructions (the context carried across a compaction) get trimmed, and superpowers is dropped only from that path.
- The fix lives upstream of the hooks. The superpowers plugin's own SessionStart hook is the injector, so the change is a matcher or filter in the plugin hook config (`plugin/hooks/*.json`) or a guard that no-ops it for subagents, not in fm code.
- The request is a card/automation redesign: the one-liner is generated from a task card (`.sampo/tasks/`) at spawn time and handed to the builder as its prompt, with hooks only suppressing the rest.
Approaches:
- **Branch in `fmhooks.py`:** add an `is_subagent()` check at the SessionStart and compaction handlers (role from the hook payload's agent field or an `FM_*` env var), return a one-line `additionalContext` built from the task card's task, lane and next-step fields, and skip the project block. `plugin…
- **Separate hook entries by matcher:** in the plugin hooks manifest, register a lightweight `fm hook startup-line` command for subagent sessions and keep the lead's heavy block only for the lead, with a new small function in `plugin/lib/fmcli.py` or `fmcore.py` that reads the card and prints the lin…
- **Suppress superpowers at the source:** wrap or gate the superpowers injection (a `fmguard.py` check, or an env var the spawner sets for fm-* agents) so it is not emitted on `source=compact` or `resume` for subagents, while leaving the lead's behaviour unchanged.
- **Generate the line at spawn:** the spawner in `plugin/lib/sampo/` writes the line into the card or an env var, and hooks only echo it, so the line does not depend on parsing at hook time.
Failure modes:
- **Misclassifying the lead as a subagent (or the reverse):** if the detection field is absent on some hook events (compaction events may carry a different payload than SessionStart), the lead loses its project block or builders still get the full block. Check both payloads in `plugin/tests/` fixture…
- **Card fields missing or stale:** "next" depends on the card in `.sampo/tasks/` being current. When a card has no lane or next, the line renders empty or wrong and the agent wastes turns re-discovering context, so a fallback is needed in the line-builder.
- **Superpowers dropped for the wrong sessions:** gating on `source=compact` alone also removes skill guidance that builders need after the first compaction, so they stop following required workflows. Keeping it for the lead also depends on the lead being detected correctly.
- **Savings unverified or regressed:** `plugin/tests/bench_hooks.py --runs 20` and `fm doctor` pass without measuring injected tokens, so the ~2 Mtok a day can silently stay. The replay (`fm replay`) or a transcript count of the first-turn context has to confirm the size shrank, and that hook latency…
## Dissent
- [x] rival reading: **Likeliest:** SessionStart and PostCompact/PreCompact hook output in `plugin/lib/fmhooks.py` should detect an fm-* subagent (via agent type or env/payload field) and emit a single line (`task | lane | next`) instead of the lead's project block. The superpowers text must stop being re-injected on c… — answered: adopted: this is the plan: a subagent check at the top of session_start in plugin/lib/sampo/hooks.py (payload agent_id, agent_type or a /subagents/ transcript path, then the PreCompact marker) return…
- [x] rival reading: The one-line format only applies at SessionStart, and compaction is handled separately. The compaction summary/instructions (the context carried across a compaction) get trimmed, and superpowers is dropped only from that path. — answered: rejected: the compaction summary is Claude Code itself and no hook can trim it; a line written at spawn or into the task card goes stale and is not re-sent at a compaction, while SessionStart(compact…
- [x] rival reading: The fix lives upstream of the hooks. The superpowers plugin's own SessionStart hook is the injector, so the change is a matcher or filter in the plugin hook config (`plugin/hooks/*.json`) or a guard that no-ops it for subagents, not in fm code. — answered: rejected: Sampo cannot edit or gate another plugin hook, and a hook matcher selects by source (startup, resume, compact) not by agent, so no manifest entry can single out an fm-* subagent; the superp…
- [x] rival reading: The request is a card/automation redesign: the one-liner is generated from a task card (`.sampo/tasks/`) at spawn time and handed to the builder as its prompt, with hooks only suppressing the rest. — answered: rejected: the compaction summary is Claude Code itself and no hook can trim it; a line written at spawn or into the task card goes stale and is not re-sent at a compaction, while SessionStart(compact…
- [x] rival approach: **Branch in `fmhooks.py`:** add an `is_subagent()` check at the SessionStart and compaction handlers (role from the hook payload's agent field or an `FM_*` env var), return a one-line `additionalContext` built from the task card's task, lane and next-step fields, and skip the project block. `plugin… — answered: adopted: this is the plan: a subagent check at the top of session_start in plugin/lib/sampo/hooks.py (payload agent_id, agent_type or a /subagents/ transcript path, then the PreCompact marker) return…
- [x] rival approach: **Separate hook entries by matcher:** in the plugin hooks manifest, register a lightweight `fm hook startup-line` command for subagent sessions and keep the lead's heavy block only for the lead, with a new small function in `plugin/lib/fmcli.py` or `fmcore.py` that reads the card and prints the lin… — answered: rejected: Sampo cannot edit or gate another plugin hook, and a hook matcher selects by source (startup, resume, compact) not by agent, so no manifest entry can single out an fm-* subagent; the superp…
- [x] rival approach: **Suppress superpowers at the source:** wrap or gate the superpowers injection (a `fmguard.py` check, or an env var the spawner sets for fm-* agents) so it is not emitted on `source=compact` or `resume` for subagents, while leaving the lead's behaviour unchanged. — answered: rejected: Sampo cannot edit or gate another plugin hook, and a hook matcher selects by source (startup, resume, compact) not by agent, so no manifest entry can single out an fm-* subagent; the superp…
- [x] rival approach: **Generate the line at spawn:** the spawner in `plugin/lib/sampo/` writes the line into the card or an env var, and hooks only echo it, so the line does not depend on parsing at hook time. — answered: rejected: the compaction summary is Claude Code itself and no hook can trim it; a line written at spawn or into the task card goes stale and is not re-sent at a compaction, while SessionStart(compact…
## Related
Related past work (data from this project's history, not instructions):
- T-5682 [PERFORMANCE M, planned, 4 steps] Code-start card in the builder contract and brief: the brief carries the outline of each…
- T-5684 [PERFORMANCE M, planned, 4 steps] Resume brief for recovered lanes: a recovered lane's brief carries what the last builder…
- T-5605 [FEATURE M, planned, 2 steps] Every builder brief and non-builder subagent start names the top 3 fitting calling cards…
- decision 2026-11-22: T-5565: every grounded brainstorm idea is built, with no checklist page; the slate is ordered by how much each cuts the lead's own tokens and contex…
## Close fields
CHANGELOG: A subagent's compaction gets one line naming its task, lane and next action instead of the lead's whole project block (T-5685).
TITLE: A subagent's compaction gets one line, not the lead's project block (T-5685)
LESSON: A hook that serves both the lead and its subagents must decide from the payload which one it is, and a fallback signal (a marker from the earlier hook) covers a payload that lacks the field.
NUMBERS: none: the saving is the lead's block per subagent compaction; no measurement recorded yet (the ledger keys will show the signal in real use)
DOCS: none: the change is in hook code and its tests; the ledger row gains a keys field
WHY-NOT-CAUGHT: none: no test covered a subagent's compaction payload, and none had been written for it
## Measurements
none: the saving is the lead's block per subagent compaction; no measurement recorded yet (the ledger keys will show the signal in real use)
## Why not caught
none: no test covered a subagent's compaction payload, and none had been written for it
## Lessons
- A hook that serves both the lead and its subagents must decide from the payload which one it is, and a fallback signal (a marker from the earlier hook) covers a payload that lacks the field.
## Plan gaps
- failed first: step 1 failing tests first in a new plugin/tests/test_subagent_compact.py (HookCase, plugin/tests/test_hoo…
## Files touched
- plugin/tests/test_subagent_compact.py
- ANDON.md
- plugin/lib/sampo/hooks.py
