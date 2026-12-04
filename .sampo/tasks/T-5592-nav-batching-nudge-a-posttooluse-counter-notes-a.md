---
id: T-5592
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-22T06:07:15Z
updated: 2026-11-22T08:14:52Z
builder_model: haiku
base: 91d6c91699e50cc4dc1a9b07e3f2feea4774b8a8
base_tree: 0ab6f6078ba0d104f4f3b22bacfc5291b4bbeabd
predict_minutes: 44
predict_attempts: 1
plan0_at: 2026-11-22T06:24:19Z
plan0_scope: []
review_tree: 41fa5de52d4e
builder_returned: 2026-11-22T06:41:03Z
reviewed_tip: e62921071a24287ffe7a919fe8e9c16aa1bafa34
accepted_at: 1795329717.1
lane_stop: merged 2026-11-22T08:00:15Z
verified: strong
unproven: [docs, perf-typed]
---
# Nav-batching nudge: a PostToolUse counter notes after 3 back-to-back single-read turns…
## Raw request
> PERFORMANCE: Nav-batching nudge: a PostToolUse counter notes after 3 back-to-back single-read turns (Read, Grep, sed, cat, ls) to batch reads in one turn, like the edit-batching note at hooks.py:2925, plus one line in the builder and reviewer agent files. 454 lead turns and 441 kith turns a day could be batched (~5.8M a day)
> CONTEXT: the user 2026-11-22: "read all of your past tool calls and turns and all of the other sessions too, and see how we can automate as much as possible with cards, hooks, etc. So you dont get fed unnecessary context and waste turns, same with builders" and "I want to hit the pedal to the metal". Mined in ~/.cache/claude-ops/automation-lead.md and automation-sessions.md (savings in input-equivalent tokens a day; the lead spends ~31M a day, kith ~166M).
## Interpretation
Reading 1 (chosen): a lead-session nudge plus agent-file lines. A PostToolUse note (async hook, shaped like _thrash_note at plugin/lib/sampo/hooks.py:2909) fires once the session's last 3 assistant turns each made exactly one call and every call was a read (Read, Grep, Glob, or a Bash cat, sed -n, ls, head, tail, grep, rg, find), telling it to put independent reads in one message; one line in plugin/agents/fm-builder.md and fm-reviewer.md says the same, because a subagent's PostToolUse notes land in the main thread's context (hooks.py:2913), so the hook stays lead-only. Reading 2: count read calls, not turns, so any 3 reads in a row note, parallel or not: ruled out, it would scold a model that already batches.
## Assumptions (confidence)
## Acceptance criteria
- [x] after 3 back-to-back single-read turns (Read, Grep, Glob, sed, cat, ls) in the lead's transcript the PostToolUse hook answers with one note to batch reads in one turn, then stays quiet for the next 40 calls — verify with `python3 plugin/tests/run.py test_nav_nudge -k test_three_single_read_turns_note_once`
- [x] no note for a turn with parallel reads, a turn with an Edit or a non-read Bash, fewer than 3 turns or a subagent's call, and an unreadable transcript never errors — verify with `python3 plugin/tests/run.py test_nav_nudge -k test_batches_edits_and_subagents_never_note`
- [x] one line in the builder and reviewer agent files tells them to batch independent reads in one turn — verify with `python3 plugin/tests/run.py test_nav_nudge -k test_agent_files_carry_the_batching_line`
## Non-goals
Not a refusal or a guard rule: a note only. The 454 lead turns and 441 kith turns a day that could be batched (~5.8M a day) are the motive and the figure to re-measure after a day, not a number a test asserts. Subagents get the agent-file line, never a hook note.
## Approach (options → choice → why)
1) use what exists: copy _thrash_note (hooks.py:2909) and _by_hand_note (hooks.py:2777): once per window through _first_time (hooks.py:2764) and a state file in state/sessions/<sid>.nav, wired into _post_tool_use at the Bash early return (hooks.py:5116) and beside _big_read_note (hooks.py:5144), lead only (skip when the payload has agent_id); read the turns with a bounded tail reader modelled on _turn_calls (hooks.py:6374) that groups tool_use blocks by message.id. fails if: the transcript tail is unreadable or its message ids split one parallel batch into several turns, so a model that already batches is told to. 2) a time-gap counter: count read-type PostToolUse calls with no transcript read, a turn being a call more than 1.5 s after the previous one. fails if: model latency under 1.5 s or a slow tool run merges or splits turns, so the note fires on correct batching and the model learns to ignore it. 3) do less: only the agent-file lines (fm-builder.md, fm-reviewer.md) and no hook. fails if: the lead's 454 single-read turns a day and kith's 441 get no nudge, since the lead has no agent file. Choice 1 (82%): exact turn grouping costs one bounded tail read in an async hook and only when the call is a read; its false-positive case, a parallel batch, is what the tests pin; option 2 guesses turns and option 3 skips the lead.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/fmguard.py, plugin/lib/sampo/core.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/lanes.py, docs/map/ops-1.md; past FIXes T-3707, T-4021, T-4826, T-4993, T-5386.
## Execution prompt
## Steps
1. [x] failing tests first in a new plugin/tests/test_nav_nudge.py (HookCase, plugin/tests/test_hooks.py:261; fixture transcripts with distinct message ids): the three tests the criteria name
2. [x] hooks.py: _read_call(tool, ti) classifier, _turn_shapes(path) tail reader (last ~64 KB, tool_use blocks grouped by message.id), _nav_note(pl, ti) with its state file and 40-call window, wired at hooks.py:5116 and hooks.py:5144, lead only
3. [x] one line each in plugin/agents/fm-builder.md (the contract list, near its Grep/Glob line) and plugin/agents/fm-reviewer.md (Procedure step 1); leave the text before 'Report in' in step with lanes.py:991 and test_lanes.py:1721
4. [x] run test_nav_nudge, then python3 plugin/tests/run.py test_hooks -k PostToolUse once for the neighbours
## Resume here
<!-- auto -->
- 2026-11-22T06:29:56Z step 1/4: failing tests first in a new plugin/tests/test_nav_nudge.py (HookCase, plugin/tests/test_hooks.py:261; fixture transcripts with distinct message ids): the three tests the criteria name
- git: worktree-agent-a5579c901b9dc78c6; 4 uncommitted: plugin/agents/fm-builder.md, plugin/agents/fm-reviewer.md, plugin/lib/sampo/hooks.py, plugin/tests/test_nav_nudge.py
- touched since last checkpoint: plugin/agents/fm-builder.md, plugin/agents/fm-reviewer.md, plugin/lib/sampo/hooks.py, plugin/tests/test_nav_nudge.py
## Docs impact
plugin/agents/fm-builder.md and plugin/agents/fm-reviewer.md carry the batching line
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_nav_nudge` → ✗ exit 1 · Ran 4 tests in 13.9s (2 jobs, 16 at a time; slowest: NavNudge 1s, NavNudgeAgents 0s; cpu 8.6 s) / FAILED (2 classes: test_nav_nudge.NavNudge, test_nav_nudge.NavNudgeAgents) [ran] [tree 09f9538a8c02] [world c30dcdb9a4] (2026-11-22T06:26:37Z)
- (step 2) `python3 plugin/tests/run.py test_nav_nudge` → exit 0 · Ran 4 tests in 13.8s (2 jobs, 16 at a time; slowest: NavNudge 2s, NavNudgeAgents 0s; cpu 10.1 s) / OK [ran] [tree 9e1ce2d27a82] [world c30dcdb9a4] (2026-11-22T06:28:24Z)
- (step 3) `python3 plugin/tests/run.py test_nav_nudge -k test_agent_files_carry_the_batching_line` → exit 0 · Ran 1 tests in 2.1s (1 jobs, 16 at a time; slowest: NavNudgeAgents 0s; cpu 1.1 s) / OK [ran] [tree 9e1ce2d27a82] [world c30dcdb9a4] (2026-11-22T06:28:40Z)
- (step 4) `python3 plugin/tests/run.py test_hooks -k PostToolUse --deadline 540` → exit 0 · Ran 7 tests in 3.0s (1 jobs, 16 at a time; slowest: PostToolUse 2s; cpu 2.1 s) / OK [ran] [tree 9e1ce2d27a82] [world c30dcdb9a4] (2026-11-22T06:29:00Z)
- (step 2) `python3 plugin/tests/run.py test_nav_nudge` → exit 0 · Ran 3 tests in 14.0s (1 jobs, 16 at a time; slowest: NavNudge 2s; cpu 10.1 s); 1 more green in the cache / OK [ran] [tree 41fa5de52d4e] [world c30dcdb9a4] (2026-11-22T06:29:54Z)
- (ac 1) `python3 plugin/tests/run.py test_nav_nudge -k test_three_single_read_turns_note_once` → exit 0 · Ran 1 tests in 2.5s (1 jobs, 16 at a time; slowest: NavNudge 1s; cpu 1.7 s) / OK [ran] [tree 41fa5de52d4e] [world c30dcdb9a4] (2026-11-22T06:30:33Z)
- (ac 2) `python3 plugin/tests/run.py test_nav_nudge -k test_batches_edits_and_subagents_never_note` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 16 at a time; slowest: NavNudge 1s; cpu 1.2 s) / OK [ran] [tree 41fa5de52d4e] [world c30dcdb9a4] (2026-11-22T06:30:37Z)
- (ac 3) `python3 plugin/tests/run.py test_nav_nudge -k test_agent_files_carry_the_batching_line` → exit 0 · Ran 1 tests in 22.4s (1 jobs, 16 at a time; slowest: NavNudgeAgents 0s; cpu 1.1 s; waited 20 s of 22 s wall for a slot (90%), 20 s summed over jobs) / OK [ran] [tree 41fa5de52d4e] [world c30dcdb9a4] (2026-11-22T06:31:02Z)
- (step 3) `python3 plugin/tests/run.py test_nav_nudge -k test_unchanged_transcript_size_never_reopens_it` → ✗ exit 1 · Ran 1 tests in 8.6s (1 jobs, 16 at a time; slowest: NavNudge 0s; cpu 1.1 s; waited 6 s of 9 s wall for a slot (74%), 6 s summed over jobs) / FAILED (1 classes: test_nav_nudge.NavNudge) [ran] [tree af973bb6b311] [world c30dcdb9a4] (2026-11-22T06:38:09Z)
- (step 4) `python3 plugin/tests/run.py test_nav_nudge` → ✗ exit 1 · Ran 5 tests in 19.5s (2 jobs, 16 at a time; slowest: NavNudge 2s, NavNudgeAgents 0s; cpu 10.3 s) / FAILED (1 classes: test_nav_nudge.NavNudge) [ran] [tree 0583e4d6ec7a] [world c30dcdb9a4] (2026-11-22T06:38:46Z)
- (step 4) `python3 plugin/tests/run.py test_nav_nudge` → exit 0 · Ran 4 tests in 39.5s (1 jobs, 16 at a time; slowest: NavNudge 2s; cpu 10.1 s; waited 20 s of 39 s wall for a slot (51%), 20 s summed over jobs); 1 more green in the cache / OK [ran] [tree f8511ba01f44] [world c30dcdb9a4] (2026-11-22T06:39:38Z)
- (step 5) `python3 .fm-scratch/nav_timing.py` → exit 0 · before: parse per read call = 2.00 ms (mean of 30) / after: skipped read call = 0.0157 ms (mean of 3000; stat + state read) [ran] [tree f8511ba01f44] [world c30dcdb9a4] (2026-11-22T06:39:49Z)
- (ac 1) `python3 plugin/tests/run.py test_nav_nudge -k test_three_single_read_turns_note_once` → exit 0 · Ran 1 tests in 5.5s (1 jobs, 16 at a time; slowest: NavNudge 2s; cpu 1.7 s) / OK [ran] [tree f8511ba01f44] [world c30dcdb9a4] (2026-11-22T06:40:03Z)
- (ac 2) `python3 plugin/tests/run.py test_nav_nudge -k test_batches_edits_and_subagents_never_note` → exit 0 · Ran 1 tests in 22.4s (1 jobs, 16 at a time; slowest: NavNudge 1s; cpu 1.3 s; waited 20 s of 22 s wall for a slot (90%), 20 s summed over jobs) / OK [ran] [tree f8511ba01f44] [world c30dcdb9a4] (2026-11-22T06:40:28Z)
- (ac 3) `python3 plugin/tests/run.py test_nav_nudge -k test_agent_files_carry_the_batching_line` → exit 0 · Ran 1 tests in 21.8s (1 jobs, 16 at a time; slowest: NavNudgeAgents 0s; cpu 1.1 s; waited 20 s of 22 s wall for a slot (92%), 20 s summed over jobs) / OK [ran] [tree f8511ba01f44] [world c30dcdb9a4] (2026-11-22T06:40:53Z)
- (audit intent) `fm-reviewer Sonnet (operator) + lead read of round-1 diff` → approve: note after 3 back-to-back single-read turns, once per 41 calls [tree f8511ba01f44] (2026-11-22T06:41:55Z)
- (audit adversary) `fm-reviewer Sonnet (operator) + lead read of round-1 diff` → approve: subagent and no-project calls never read the transcript [tree f8511ba01f44] (2026-11-22T06:41:55Z)
- (audit edge) `fm-reviewer Sonnet (operator) + lead read of round-1 diff` → approve: unchanged transcript size never reopens it (test); .nav swept at SessionStart [tree f8511ba01f44] (2026-11-22T06:41:55Z)
- (audit operator) `fm-reviewer Sonnet (operator) + lead read of round-1 diff` → approve after e62921071: parse 2.00 ms -> skipped 0.016 ms per read call [tree f8511ba01f44] (2026-11-22T06:41:56Z)
- (audit maintainer) `fm-reviewer Sonnet (operator) + lead read of round-1 diff` → approve: 5 tests in test_nav_nudge green [tree f8511ba01f44] (2026-11-22T06:41:56Z)
- (ac 1) `python3 plugin/tests/run.py test_nav_nudge -k test_three_single_read_turns_note_once` → exit 0 · Ran 1 tests in 2.8s (1 jobs, 16 at a time; slowest: NavNudge 1s; cpu 1.7 s) / OK [ran] [tree 863c99710d21] [world c30dcdb9a4] (2026-11-22T08:14:11Z)
- (ac 2) `python3 plugin/tests/run.py test_nav_nudge -k test_batches_edits_and_subagents_never_note` → exit 0 · Ran 1 tests in 2.0s (1 jobs, 16 at a time; slowest: NavNudge 1s; cpu 1.3 s) / OK [ran] [tree 863c99710d21] [world c30dcdb9a4] (2026-11-22T08:14:11Z)
- (ac 3) `python3 plugin/tests/run.py test_nav_nudge -k test_agent_files_carry_the_batching_line` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 16 at a time; slowest: NavNudgeAgents 0s; cpu 1.1 s) / OK [ran] [tree 863c99710d21] [world c30dcdb9a4] (2026-11-22T08:14:11Z)
- (step 3) `python3 plugin/tests/run.py test_nav_nudge -k test_unchanged_transcript_size_never_reopens_it` → exit 0 · Ran 1 tests in 2.0s (1 jobs, 16 at a time; slowest: NavNudge 0s; cpu 1.1 s) / OK [ran] [tree 863c99710d21] [world c30dcdb9a4] (2026-11-22T08:14:11Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip e62921071)` → as recorded before the merge, after lane tip e62921071 [tree 863c99710d21] (2026-11-22T08:14:11Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip e62921071)` → as recorded before the merge, after lane tip e62921071 [tree 863c99710d21] (2026-11-22T08:14:11Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip e62921071)` → as recorded before the merge, after lane tip e62921071 [tree 863c99710d21] (2026-11-22T08:14:11Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip e62921071)` → as recorded before the merge, after lane tip e62921071 [tree 863c99710d21] (2026-11-22T08:14:11Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip e62921071)` → as recorded before the merge, after lane tip e62921071 [tree 863c99710d21] (2026-11-22T08:14:11Z)
## Log
- 2026-11-22T06:07:15Z created
- 2026-11-22T06:22:37Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5592.builder.md
- 2026-11-22T06:24:19Z focused
- 2026-11-22T06:24:19Z predicted from its closes: 44 min, 1 attempt(s)
- 2026-11-22T06:31:21Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T08:00:15Z merged worktree-agent-a5579c901b9dc78c6 in merge train
- 2026-11-22T08:14:23Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T08:14:33Z done
- 2026-11-22T08:14:33Z land: close commit pending
- 2026-11-22T08:14:49Z committed e2172048d (1 file)
- 2026-11-22T08:14:52Z land: close committed
- 2026-11-22T08:14:52Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a5579c901b9dc78c6
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5598 [PERFORMANCE M, planned, 4 steps] Agent reports capped: a subagent's final report over ~1.5 KB is cut to 1.5 KB plus a…
- T-5595 [PERFORMANCE M, planned, 5 steps] Builder brief and agent file diet: drop the 9.7 KB copy of the builder contract the…
- T-5597 [PERFORMANCE M, planned, 4 steps] Big-Read auto-limit: a refused whole-file Read over the size cap is rewritten through…
- decision 2026-11-22: T-5565: every grounded brainstorm idea is built, with no checklist page; the slate is ordered by how much each cuts the lead's own tokens and contex…
## Close fields
CHANGELOG: The lead gets one note to batch independent reads after three single-read turns in a row, quiet for the next 40 calls, and the builder and reviewer agents carry the same batching line (T-5592).
TITLE: Lead nav-batching nudge after three single-read turns (T-5592)
LESSON: A hook that counts a behaviour across turns must read the transcript by message id, so parallel calls in one turn count once and a subagent's note never reaches the lead.
NUMBERS: none: a behaviour nudge with no timed path; the tests count notes, not tokens
DOCS: plugin/agents/fm-builder.md and plugin/agents/fm-reviewer.md carry the batching line
## Measurements
none: a behaviour nudge with no timed path; the tests count notes, not tokens
## Lessons
- A hook that counts a behaviour across turns must read the transcript by message id, so parallel calls in one turn count once and a subagent's note never reaches the lead.
## Plan gaps
- failed first: step 1 failing tests first in a new plugin/tests/test_nav_nudge.py (HookCase, plugin/tests/test_hooks.py:2…
## Files touched
- plugin/tests/test_nav_nudge.py
- plugin/lib/sampo/hooks.py
- plugin/agents/fm-builder.md
- plugin/agents/fm-reviewer.md
- .fm-scratch/nav_timing.py
