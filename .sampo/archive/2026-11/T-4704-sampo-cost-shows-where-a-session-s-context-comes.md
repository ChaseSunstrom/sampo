---
id: T-4704
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-15T09:31:18Z
updated: 2026-11-15T12:17:06Z
builder_model: haiku
base: c5760a43c08fc31382e76f684f8d2776e566481b
base_tree: 3538d0738bd7bb2e9a30a71dae944ee0c391f1fb
predict_minutes: 52
predict_attempts: 1
plan0_at: 2026-11-15T09:31:42Z
plan0_scope: []
builder_returned: 2026-11-15T10:03:10Z
lane_stop: merged 2026-11-15T12:00:05Z
verified: strong
unproven: [docs]
lane_verified: db48eeaa32f42ac2b397551fe1fb22660ae43bde
---
# sampo cost shows where a session's context comes from: cache-read tokens per reply and replies per closed task by week, and the share of entering context by source (T-3856 step 1)
## Raw request
> sampo cost shows where a session's context comes from: cache-read tokens per reply and replies per closed task by week, and the share of entering context by source (T-3856 step 1)
## Interpretation
T-3856 (lean context) needs its measure before any cut. A hand script over this project's transcripts (2026-11-15) found: cache reads per reply 191k, 336k, 184k over the last three ISO weeks; new tokens entering per reply about 760 to 1580; by source, Bash results 23 percent, prompt snapshots 21, tool-call inputs 16, Read 2.6. So the cost is the standing context re-read on every reply times the number of replies, not any one large result. Reading 1 (chosen): sampo cost gets this as a section, so every later cut is judged by two numbers that already move: cache-read tokens per reply (standing context) and replies per closed task (how often it is re-read). Reading 2 (ruled out): keep the hand script; nobody runs it and nothing gates on it. Reading 3 (ruled out): attribute cost in dollars per source; cache reads are priced per reply, not per source, so the split would be invented.
## Assumptions (confidence)
## Acceptance criteria
- [x] sampo cost (or a flag of it) prints, per ISO week, replies, cache-read tokens per reply, replies per closed task, and the share of context entering by source (tool results by tool, tool-call inputs, hook and reminder notes, user text), from this machine's own transcripts — verify with `python3 plugin/tests/run.py test_cost_sources`
## Non-goals
No transcript text, file name or path in any output, test, fixture or commit (fixtures are made up); nothing leaves the machine; no cut is built here; the rules file is not touched; sampo cost's existing lines are unchanged.
## Approach (options → choice → why)
1) use what exists: sampo cost already walks the transcripts (find its reader in plugin/lib/sampo/cost.py: reuse its file walk, message-id de-duplication and week grouping; do not add a second walker). Add: per assistant reply (one per message id) cache_read_input_tokens and output tokens; per tool result its size by the tool that made it (the tool_use id maps to a name; MCP tools fold to one row); tool-call input sizes; text parts that are system reminders against user text; attachments by kind. Print per ISO week: replies, cache reads per reply, replies per closed task (closed tasks in that week from the task records), and the top sources by share with a count of results over 6000 characters. Tests on synthetic transcripts only (a temp folder with a few made-up lines): a reply split over several lines counts once; a Bash result and a Read result land in their own rows; a week with no closed task prints a dash, not a division error; an unreadable or half-written line is skipped; the output carries numbers only (no transcript text, file names or paths). Likely outcome: about 120 lines; the section costs under a second on top of what sampo cost already reads (say what it adds, measured on this machine's transcripts). fails if: cost.py's walk does not keep per-line data (then extend its one pass, never a second pass). 2) a separate verb, sampo context. fails if: one more verb nobody runs (T-3499: unused verbs). 3) do less: only cache reads per reply by week. fails if: the next cut cannot be aimed, since the sources are the aim. Choice 1 (85%).
## Risks and rollback
Risk: sampo cost gets slower (measured and reported; over one second more goes behind a flag). Rollback: revert the commit.
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/repeats.py, plugin/tests/test_repeats.py, plugin/lib/sampo/cli.py, plugin/tests/test_clock_windows.py, plugin/tests/test_usage_burn.py; past FIXes T-2855, T-3193.
## Execution prompt
## Steps
1. [x] failing tests on synthetic transcripts; the reader; the cost section; map note
## Resume here
## Docs impact
docs/map/ops-2.md (a "Where the context comes from" entry)
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_cost_sources` → ✗ exit 1 · Ran 11 tests in 4.7s (1 jobs, 8 at a time; slowest: ContextSources 0s; cpu 2.6 s) / FAILED (1 classes: test_cost_sources.ContextSources) [ran] [tree 37357d0b4f45] [world c30dcdb9a4] (2026-11-15T09:34:12Z)
- (ac 1) `python3 plugin/tests/run.py test_cost_sources` → exit 0 · Ran 11 tests in 8.3s (1 jobs, 8 at a time; slowest: ContextSources 0s; cpu 4.8 s) / OK [ran] [tree c72bdc6d5b49] [world c30dcdb9a4] (2026-11-15T09:44:42Z)
- (step 1) `python3 plugin/tests/run.py test_cost_sources` → exit 0 · Ran 11 tests in 8.3s (1 jobs, 8 at a time; slowest: ContextSources 0s; cpu 4.8 s) / OK [ran] [tree c72bdc6d5b49] [world c30dcdb9a4] (2026-11-15T09:44:42Z)
- (step 1) `python3 plugin/tests/run.py test_cost_sources` → exit 0 · Ran 0 tests in 4.3s (0 jobs, 8 at a time; slowest: ; cpu 2.5 s); 11 more green in the cache / OK [ran] [tree c72bdc6d5b49] [world c30dcdb9a4] (2026-11-15T09:44:49Z)
- (ac 1) `python3 plugin/tests/run.py test_cost_sources` → exit 0 · Ran 12 tests in 9.2s (1 jobs, 8 at a time; slowest: ContextSources 1s; cpu 5.1 s) / OK [ran] [tree a91d7f137adf] [world c30dcdb9a4] (2026-11-15T09:48:14Z)
- (audit self) `builder's report` → 12 tests on made-up transcript lines, exit 0; the section is appended to sampo cost and existing lines are unchanged; this machine's numbers reported as totals only [tree 71c9709a9d17] (2026-11-15T10:30:40Z)
- (audit edge) `builder's tests` → a week with no closed task prints a dash; half-written lines are skipped; a reply split over several lines counts once; shares are characters not tokens and replies include subagents (stated) [tree 71c9709a9d17] (2026-11-15T10:30:41Z)
- (audit adversary) `privacy read of the report` → output carries numbers and tool names only, a name that is not a plain word prints as other; fixtures are made up; nothing leaves the machine [tree 71c9709a9d17] (2026-11-15T10:30:41Z)
- (audit intent) `the request against the diff` → T-3856 needs its measure before any cut: sampo cost now shows cache reads per reply, replies per closed task and the sources of entering context by week [tree 8fa7af494ab9] (2026-11-15T10:31:00Z)
- (ac 1) `python3 plugin/tests/run.py test_cost_sources` → exit 0 · Ran 0 tests in 2.6s (0 jobs, 8 at a time; slowest: ; cpu 2.1 s); 12 more green in the cache / OK [ran] [tree be66492c80d1] [world c30dcdb9a4] (2026-11-15T12:00:21Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 480ab7e31)` → as recorded before the merge, after lane tip 480ab7e31 [tree be66492c80d1] (2026-11-15T12:00:21Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 480ab7e31)` → as recorded before the merge, after lane tip 480ab7e31 [tree be66492c80d1] (2026-11-15T12:00:21Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 480ab7e31)` → as recorded before the merge, after lane tip 480ab7e31 [tree be66492c80d1] (2026-11-15T12:00:21Z)
## Log
- 2026-11-15T09:31:18Z created
- 2026-11-15T09:31:22Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4704.builder.md
- 2026-11-15T09:31:42Z focused
- 2026-11-15T09:31:42Z predicted from its closes: 52 min, 1 attempt(s)
- 2026-11-15T10:03:08Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-15T12:00:05Z merged worktree-agent-aa7f94803a99bfbea in merge train
- 2026-11-15T12:00:52Z done
- 2026-11-15T12:01:04Z committed 6925dbf53 (1 file)
- 2026-11-15T12:01:10Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-aa7f94803a99bfbea
- 2026-11-15T12:17:06Z verified: the full suite is green on db48eeaa3
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3856 [PERFORMANCE L, planned, 4 steps] Lean context where the tokens go: cache reads are about 70% of all tokens (12 billion a week: every turn re-reads a context whos…
- T-4357 [FIX M, done, 4 steps] Sampo code on local models: loops are still the top failure class after the… — lesson: Before a count drives a plan, open the raw records b…
- T-4295 [FEATURE M, done, 3 steps] FEATURE: sampo code closes a request for an end state after part of it: in the three-arm… — lesson: A step that follows an already-file…
- decision 2026-11-01: [costly] [cites: user steer 2026-11-01: cross-cutting review, gap map redraw, lean substance, proof before presentation, sealed prediction and blind…
## Close fields
CHANGELOG: `sampo cost` ends with a per-ISO-week section showing replies, cache-read tokens per reply, replies per closed task and the share of entering context by source, so lean-context cuts can be judged by numbers that already move (T-4704).
TITLE: sampo cost shows where a session's context comes from, by week (T-4704)
LESSON: Before cutting a cost, put its measure where people already look, and count the thing being re-read (cache reads per reply) alongside the thing added (results), or the cut gets aimed at the wrong source.
NUMBERS: cache reads per reply W44-W46: 156k, 167k, 112k; replies per closed task: 60, 116, 86; section adds about 2.2 s CPU per 21 days (`scan` CPU timed with and without it on this machine's transcripts)
DOCS: docs/map/ops-2.md (a "Where the context comes from" entry)
## Measurements
cache reads per reply W44-W46: 156k, 167k, 112k; replies per closed task: 60, 116, 86; section adds about 2.2 s CPU per 21 days (`scan` CPU timed with and without it on this machine's transcripts)
## Lessons
- Before cutting a cost, put its measure where people already look, and count the thing being re-read (cache reads per reply) alongside the thing added (results), or the cut gets aimed at the wrong source.
## Files touched
- plugin/tests/test_cost_sources.py
- plugin/lib/sampo/cost.py
- docs/map/ops-2.md
- .fm-scratch/timing.py
- .fm-scratch/prof.py
