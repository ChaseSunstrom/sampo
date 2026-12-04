---
id: T-4830
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-16T21:10:51Z
updated: 2026-11-16T23:16:48Z
builder_model: haiku
base: 78ac8292f94f34b850fd5579a70b2402708af5b8
base_tree: dd6838088069e1587f4dea4d09bceaea14f1f1b8
predict_minutes: 42
predict_attempts: 1
plan0_at: 2026-11-16T21:11:37Z
plan0_scope: []
builder_returned: 2026-11-16T21:51:50Z
lane_stop: merged 2026-11-16T23:07:34Z
lane_verified: 972635d4168a2ef2596b5d5357df2f9a0693167e
verified: strong
unproven: [docs, perf-typed]
---
# sampo cost --outputs counts every part of a context, not only tool results (slice of T-3856)
## Raw request
> sampo cost --outputs counts every part of a context, not only tool results (slice of T-3856)
## Interpretation
Reading 1: extend the existing walk (cost.outputs_reread, T-4825) so every part that sits in a context is a kind: tool results as now, plus thinking, own text and tool input, attachments by their type, compact summaries, task notices and hook text; the report names the unaccounted rest per call (system prompt and tool schemas, which transcripts do not hold). Chosen. Reading 2: a separate verb with its own walk; ruled out: it duplicates the per-file, per-message-id and compaction logic. Ground truth from T-3856's scratch measure (2026-11-16, this session): main thread 184K per call with thinking about 16.5% of re-reads and re-attached attachments about 14%; subagents' instructions 6.5%. Facts the walk must respect: one API message is split over several transcript entries (one content block each) sharing message.id; thinking text is not stored (signature only), so thinking is estimated as output_tokens minus (text plus tool-input characters)/4 over the whole message, never below 0; attachment entries have type 'attachment' with attachment.type (instructions, skill_listing, invoked_skills, queued_command, file, hook_additional_context, deferred_tools_delta, agent_listing_delta, ...); prompt_snapshot and deferred_tools_record are not sent to the model as text and are skipped; a user entry with isCompactSummary is the compact summary.
## Assumptions (confidence)
## Acceptance criteria
- [x] outputs_reread counts thinking (estimated per message id), own text and tool input, attachments by type (prompt snapshots and deferred-tool records skipped), compact summaries, task notices and hook text, main and sub, each cleared at a compaction — verify with `python3 plugin/tests/run.py test_cost -k context_parts`
- [x] the report prints each side's accounted parts and the unaccounted rest per call (system prompt, tool schemas), with tool_output_reread_tokens unchanged for its readers — verify with `python3 plugin/tests/run.py test_cost`
## Non-goals
## Approach (options → choice → why)
1) Extend outputs_reread: more kinds in the same live counter, the same once-per-message-id rule and compaction clearing; tool_output_reread_tokens keeps its meaning (tool results only) and a parts total and an unaccounted-per-call figure are added. Outcome: one walk, one report. Fails if a new kind double-counts a tool result (tested: a tool_result is never also a text kind).
2) A new --context verb with its own walk. Outcome: the same figures from a second copy of the walk. Fails when one copy learns a transcript change and the other does not; rejected.
3) Do less: keep the scratch script outside the repo. Outcome: no code change. Fails because nobody else, and no later session, can run it; rejected.
Choice 1 (85%).
## Risks and rollback
## Execution prompt
## Steps
1. [x] failing tests on synthetic transcripts: a message split over entries, attachments, a compaction, a prompt snapshot
2. [x] extend outputs_reread and _outputs; docs/map line
## Resume here
<!-- auto -->
- 2026-11-16T21:50:45Z step 1/2: failing tests on synthetic transcripts: a message split over entries, attachments, a compaction, a prompt snapshot
- git: worktree-agent-a64501391edd4915c; 3 uncommitted: docs/map/ops-2.md, plugin/lib/sampo/cost.py, plugin/tests/test_cost.py
- touched since last checkpoint: docs/map/ops-2.md, plugin/lib/sampo/cost.py, plugin/tests/test_cost.py
## Docs impact
docs/map/ops-2.md
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_cost -k context_parts` → ✗ exit 1 · Ran 1 tests in 3.2s (1 jobs, 8 at a time; slowest: OutputsReread 0s; cpu 2.6 s) / FAILED (1 classes: test_cost.OutputsReread) [ran] [tree 2917ef7ece29] [world c30dcdb9a4] (2026-11-16T21:16:55Z)
- (step 1) `python3 plugin/tests/run.py test_cost -k context_parts` → ✗ exit 1 · Ran 1 tests in 0.7s (1 jobs, 8 at a time; slowest: OutputsReread 0s; cpu 0.6 s) / FAILED (1 classes: test_cost.OutputsReread) [ran] [tree 2917ef7ece29] [world c30dcdb9a4] (2026-11-16T21:16:59Z)
- (ac 2) `python3 plugin/tests/run.py test_cost` → exit 0 · Ran 53 tests in 94.3s (14 jobs, 8 at a time; slowest: TaskCostCap 3s, SkillUsage 1s, OutputsReread 0s; cpu 10.1 s; waited 90 s of 94 s wall for a slot (96%), 249 s summed over jobs) / OK [ran] [tree 0e10a97d825f] [world c30dcdb9a4] (2026-11-16T21:20:32Z)
- (step 2) `python3 plugin/tests/run.py test_cost` → exit 0 · Ran 6 tests in 5.7s (5 jobs, 8 at a time; slowest: Speed 0s, BoardIdeas 0s, RoundF 0s; cpu 4.9 s); 47 more green in the cache / OK [ran] [tree 0e10a97d825f] [world c30dcdb9a4] (2026-11-16T21:20:40Z)
- (ac 2) `python3 plugin/tests/run.py test_cost` → ✗ exit 1 · Ran 54 tests in 12.3s (14 jobs, 8 at a time; slowest: TaskCostCap 3s, SkillUsage 1s, OutputsReread 0s; cpu 10.0 s; waited 6 s of 12 s wall for a slot (52%), 28 s summed over jobs) / FAILED (1 classes: test_cost.OutputsReread) [ran] [tree 26830008f854] [world c30dcdb9a4] (2026-11-16T21:38:40Z)
- (ac 2) `python3 plugin/tests/run.py test_cost` → exit 0 · Ran 54 tests in 10.4s (14 jobs, 8 at a time; slowest: TaskCostCap 3s, SkillUsage 1s, OutputsReread 0s; cpu 9.7 s; waited 6 s of 10 s wall for a slot (53%), 30 s summed over jobs) / OK [ran] [tree 9ddff577372f] [world c30dcdb9a4] (2026-11-16T21:39:27Z)
- (step 2) `python3 plugin/tests/run.py test_cost` → exit 0 · Ran 5 tests in 3.3s (4 jobs, 8 at a time; slowest: Speed 0s, BoardIdeas 0s, Readers 0s; cpu 3.3 s); 49 more green in the cache / OK [ran] [tree b8f3888cd233] [world c30dcdb9a4] (2026-11-16T21:39:41Z)
- (ac 2) `python3 plugin/tests/run.py test_cost` → exit 0 · Ran 23 tests in 7.6s (7 jobs, 8 at a time; slowest: TaskCostCap 3s, SkillUsage 1s, OutputsReread 0s; cpu 8.3 s); 31 more green in the cache / OK [ran] [tree c2ffec71c2f9] [world c30dcdb9a4] (2026-11-16T21:42:44Z)
- (ac 1) `python3 plugin/tests/run.py test_cost -k context_parts` → ✗ exit 1 · Ran 1 tests in 0.9s (1 jobs, 8 at a time; slowest: OutputsReread 0s; cpu 0.7 s) / FAILED (1 classes: test_cost.OutputsReread) [ran] [tree 131f82b3048c] [world c30dcdb9a4] (2026-11-16T21:45:25Z)
- (ac 2) `python3 plugin/tests/run.py test_cost` → exit 0 · Ran 54 tests in 12.5s (14 jobs, 8 at a time; slowest: TaskCostCap 3s, SkillUsage 2s, OutputsReread 1s; cpu 9.8 s; waited 7 s of 12 s wall for a slot (60%), 25 s summed over jobs) / OK [ran] [tree 113d9071e4d1] [world c30dcdb9a4] (2026-11-16T21:46:02Z)
- (ac 2) `python3 plugin/tests/run.py test_cost` → exit 0 · Ran 25 tests in 7.3s (8 jobs, 8 at a time; slowest: TaskCostCap 3s, SkillUsage 1s, OutputsReread 0s; cpu 8.3 s); 29 more green in the cache / OK [ran] [tree 1f5498d5506a] [world c30dcdb9a4] (2026-11-16T21:46:22Z)
- (step 2) `python3 plugin/tests/run.py test_cost` → exit 0 · Ran 16 tests in 5.8s (5 jobs, 8 at a time; slowest: Speed 0s, BoardIdeas 0s, Readers 0s; cpu 5.0 s); 38 more green in the cache / OK [ran] [tree 1f5498d5506a] [world c30dcdb9a4] (2026-11-16T21:46:30Z)
- (ac 1) `python3 plugin/tests/run.py test_cost -k context_parts` → exit 0 · Ran 1 tests in 0.8s (1 jobs, 8 at a time; slowest: OutputsReread 0s; cpu 0.6 s) / OK [ran] [tree 3b40b21ea311] [world c30dcdb9a4] (2026-11-16T23:16:33Z)
- (ac 2) `python3 plugin/tests/run.py test_cost` → exit 0 · Ran 15 tests in 5.7s (4 jobs, 8 at a time; slowest: Speed 0s, TurnTriggers 0s, RoundF 0s; cpu 4.2 s); 54 more green in the cache / OK [ran] [tree 3b40b21ea311] [world c30dcdb9a4] (2026-11-16T23:16:33Z)
- (step 1) `python3 plugin/tests/run.py test_cost -k context_parts` → exit 0 · Ran 1 tests in 0.8s (1 jobs, 8 at a time; slowest: OutputsReread 0s; cpu 0.6 s) / OK [ran] [tree 3b40b21ea311] [world c30dcdb9a4] (2026-11-16T23:16:33Z)
- (audit intent) `review: one fm-reviewer pass approved; criterion test_cost -k context_parts green; train 1116k gate passed` → T-3856 asked where each reply's tokens go; --outputs now shows thinking, own text, tool input, attachments by type and summaries per agent type, so the instructions share (6.5% of subagent reads) is visible [tree 3b40b21ea311] (2026-11-16T23:16:33Z)
- (audit edge) `review: one fm-reviewer pass approved; criterion test_cost -k context_parts green; train 1116k gate passed` → an unknown record type is counted, not zero; thinking is an upper bound only for replies with a thinking block [tree 3b40b21ea311] (2026-11-16T23:16:33Z)
- (audit adversary) `review: one fm-reviewer pass approved; criterion test_cost -k context_parts green; train 1116k gate passed` → read-only over the user's own transcripts; no content leaves the machine, only sizes [tree 3b40b21ea311] (2026-11-16T23:16:33Z)
## Log
- 2026-11-16T21:10:51Z created
- 2026-11-16T21:11:18Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4830.builder.md
- 2026-11-16T21:11:37Z focused
- 2026-11-16T21:11:37Z predicted from its closes: 42 min, 1 attempt(s)
- 2026-11-16T21:27:16Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-16T23:07:34Z merged worktree-agent-a64501391edd4915c in merge train
- 2026-11-16T23:12:59Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a64501391edd4915c
- 2026-11-16T23:13:54Z focused
- 2026-11-16T23:16:32Z verified: the full suite is green on 7940228aa, which contains 972635d41
- 2026-11-16T23:16:48Z done
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3856 [PERFORMANCE L, planned, 4 steps] Lean context where the tokens go: cache reads are about 70% of all tokens (12 billion a week: every turn re-reads a context whos…
- T-4815 [PERFORMANCE M, done, 1 steps] PERF: sampo cost --sessions counts a session's turns by what started them (a user message, a tool result, a background-task notific…
- research orchestration-2026-11-08: Question: would it be good to have orchestrators managing orchestrators, agents messaging each other, small models and [stale: plugin/…
- decision 2026-11-01: [costly] [cites: user steer 2026-11-01: cross-cutting review, gap map redraw, lean substance, proof before presentation, sealed prediction and blind…
## Close fields
CHANGELOG: sampo cost --outputs counts every part of a context, not only tool results: thinking (an upper bound, only for replies with a thinking block), the model's own text, tool input, attachments by type (only the text the model receives: hook stdout and UI-only types count nothing, unknown types fall back to their non-metadata fields), compact summaries and task notices, main and subagents, with the unaccounted rest per call (T-4830).
TITLE: sampo cost --outputs counts every context part the model receives (T-4830)
LESSON: a size measure counts what the consumer receives, never the record's serialized form, and an unknown record type falls back to being counted, never to zero.
NUMBERS: none: a measurement fix; the unaccounted row needs a run on a real session for a before/after.
DOCS: docs/map/ops-2.md (the outputs lines, thinking as an upper bound).
## Measurements
none: a measurement fix; the unaccounted row needs a run on a real session for a before/after.
## Lessons
- a size measure counts what the consumer receives, never the record's serialized form, and an unknown record type falls back to being counted, never to zero
## Plan gaps
- failed first: step 1 failing tests on synthetic transcripts: a message split over entries, attachments, a compaction, a …
## Files touched
- plugin/tests/test_cost.py
- plugin/lib/sampo/cost.py
- docs/map/ops-2.md
- plugin/lib/sampo/cli.py
- CHANGELOG.md
