---
id: T-5599
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-22T06:07:15Z
updated: 2026-11-22T09:14:53Z
builder_model: haiku
base: 91d6c91699e50cc4dc1a9b07e3f2feea4774b8a8
base_tree: 0ab6f6078ba0d104f4f3b22bacfc5291b4bbeabd
predict_minutes: 44
predict_attempts: 1
plan0_at: 2026-11-22T06:26:47Z
plan0_scope: []
builder_returned: 2026-11-22T06:49:07Z
review_tree: 679612cfabc8
reviewed_tip: 31f4b7da3c51f7c4725cd673097b9f5198cb226e
accepted_at: 1795330985.5
lane_stop: merged 2026-11-22T08:00:16Z
verified: strong
unproven: [meaning, perf-typed]
---
# Multi-id verbs: `sampo task show IDS --section X` and `sampo task ls IDS` take several…
## Raw request
> PERFORMANCE: Multi-id verbs: `sampo task show IDS --section X` and `sampo task ls IDS` take several ids in one call. 166 loop turns and 124 throwaway helper-script writes in the lead (~0.5M a day)
> CONTEXT: the user 2026-11-22: "read all of your past tool calls and turns and all of the other sessions too, and see how we can automate as much as possible with cards, hooks, etc. So you dont get fed unnecessary context and waste turns, same with builders" and "I want to hit the pedal to the metal". Mined in ~/.cache/claude-ops/automation-lead.md and automation-sessions.md (savings in input-equivalent tokens a day; the lead spends ~31M a day, kith ~166M).
## Interpretation
Reading 1 (chosen): neither form exists today. 'sampo task show' takes one id (parser cli.py:9421, handler cli.py:838) and has no --section; 'sampo task ls' is only a guess-alias to 'sampo queue' (ALIASES cli.py:11874, _alias cli.py:11886) that keeps trailing words, so 'task ls T-1 T-2' fails 'unrecognized arguments'. Build: 'task show IDS [--section NAME]' where IDS is any id list or range task_ids already expands (cli.py:3728, used by drop/defer/unblock at cli.py:1277: T-3,T-9 and T-3..T-7, max BULK_MAX 50), printing for each id a '# T-ID title' header then the whole brief, or with --section only that section's body (Brief.section, core.py:4477, short names such as Approach work); and a real 'task ls IDS' printing one line per task: id, status, type, tier, title, criteria met/total, steps done/total. A missing id is named and the rest still print (exit 1), as bulk drop does. 'task ls' with no ids keeps running queue (test_gate_friction.py:175).
Reading 2 (ruled out): a generic 'sampo peek' reader (T-5535-style spec list). Ruled out: separate capture in the mining doc (proposal 3); this task is the two task verbs the 166 loop turns used.
Reading 3 (ruled out): make --section a global flag on 'task' verbs. Ruled out: only show reads sections.
## Assumptions (confidence)
## Acceptance criteria
- [x] 'task show T-A T-B --section Approach' and 'task show T-A,T-C..T-D' print each task's header and that section (or the whole brief); a missing id is named, the rest print, exit 1 — verify with `python3 plugin/tests/run.py test_task_multi`
- [x] 'task ls T-A T-B' prints one line per task (id, status, tier, title, criteria, steps) and bare 'task ls' still runs queue — verify with `python3 plugin/tests/run.py test_task_multi test_gate_friction`
## Non-goals
No 'sampo peek' or file-range reads. No change to 'task show --story/--full/--json' for a single id beyond looping (a list with --json prints a JSON array; --story/--full with several ids prints each in turn). No change to what bare 'task ls' or 'task list' does (still queue, with the quiet note). No multi-id for other task verbs (ac, step, set, evidence).
## Approach (options → choice → why)
Options:
A. Reuse task_ids (cli.py:3728) in the show branch (cli.py:838-856): id positional becomes nargs='+' (parser cli.py:9421), join the words with ',' and expand; loop need_brief over each id, print render or section; add --section NAME. Add tadd('ls') (task_help dict cli.py:9335 needs an 'ls' entry) with ids nargs='*', one line per brief; guard in _alias (cli.py:11886) so ('task','ls') followed by an id word is not rewritten to queue. Fails if: _task_shape (cli.py:11903-11935) treats the extra id words as an action or the active task, or test_help wants every task verb documented elsewhere.
B. A separate verb 'sampo tasks IDS'. Fails if: it adds a top-level verb (help tier, guard table, docs map) for what two existing verbs should do, and the lead's loop calls 'task show' already.
C. use what exists: the bulk comma/range spelling only (no nargs): 'task show T-1,T-2 --section Approach'. Fails if: the lead types 'T-1 T-2' with spaces, as the mined loops do, and gets 'no task T-1,T-2'.
D. do less: --section on a single id only. Fails if: 166 loop turns of one id each remain, which is the point.
Choice A (85%): both spellings work through one expansion, the alias guard is two lines, and the new ls is a ten-line renderer over c.load_briefs/find_brief. Tests: plugin/tests/test_task_multi.py (new) plus test_task_show_full, test_task_reads, test_gate_friction, test_task_bulk, test_help, test_guard_pipes still green.
## Risks and rollback
Risk: _task_shape (cli.py:11903) rewrites task argv with ids; a space-separated second id may be read as a step or reason word: test both spellings. Risk: the guard's read-only table may not know 'task ls' (test_guard_pipes.py:319-334 lists read-only task forms): add it there. Rollback: revert; no state is written by either verb.
## Execution prompt
## Steps
1. [x] TEST first plugin/tests/test_task_multi.py (fixture like test_task_bulk.py:13-20): two and a range of ids, --section, --json array, missing id, ls lines, bare ls still queue.
2. [x] show: parser id nargs='+' and --section (cli.py:9421); handler loops over task_ids (cli.py:3728) at cli.py:838; check _task_shape (cli.py:11903) keeps several id words.
3. [x] ls: tadd('ls') with task_help entry (cli.py:9335), render lines; _alias (cli.py:11886) leaves ('task','ls') alone when an id word follows; add to the read-only lists in test_guard_pipes.py:319-334 and fmguard's read verbs if it keys on them.
## Resume here
<!-- auto -->
- 2026-11-22T06:48:10Z step 1/3: TEST first plugin/tests/test_task_multi.py (fixture like test_task_bulk.py:13-20): two and a range of ids, --section, --json array, missing id, ls lines, bare ls still queue.
- git: worktree-agent-a2361f11aa302cfa1; 0 uncommitted
## Docs impact
none: the `task_help` text is the reference, and no docs list these verbs.
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_task_multi` → ✗ exit 1 · Ran 11 tests in 24.1s (2 jobs, 16 at a time; slowest: MultiShow 4s, MultiLs 2s; cpu 11.3 s) / FAILED (2 classes: test_task_multi.MultiShow, test_task_multi.MultiLs) [ran] [tree 724cc37d9d77] [world c30dcdb9a4] (2026-11-22T06:31:03Z)
- (step 2) `python3 plugin/tests/run.py test_task_multi -k MultiShow` → exit 0 · Ran 8 tests in 19.7s (1 jobs, 16 at a time; slowest: MultiShow 3s; cpu 3.2 s; waited 14 s of 20 s wall for a slot (70%), 14 s summed over jobs) / OK [ran] [tree 679612cfabc8] [world c30dcdb9a4] (2026-11-22T06:35:31Z)
- (step 3) `python3 plugin/tests/run.py test_task_multi -k MultiLs` → exit 0 · Ran 3 tests in 2.6s (1 jobs, 16 at a time; slowest: MultiLs 1s; cpu 1.6 s) / OK [ran] [tree 679612cfabc8] [world c30dcdb9a4] (2026-11-22T06:35:50Z)
- (ac 1) `python3 plugin/tests/run.py test_task_multi test_gate_friction test_task_show_full test_task_reads test_task_bulk test_help test_guard_pipes` → exit 0 · Ran 85 tests in 152.9s (31 jobs, 16 at a time; slowest: ScriptPipeShell 5s, Bulk 3s, MultiShow 3s; cpu 34.0 s; waited 138 s of 153 s wall for a slot (90%), 1153 s summed over jobs) / OK [ran] [tree 679612cfabc8] [world c30dcdb9a4] (2026-11-22T06:38:33Z)
- (ac 2) `python3 plugin/tests/run.py test_task_multi test_gate_friction test_task_show_full test_task_reads test_task_bulk test_help test_guard_pipes` → exit 0 · Ran 85 tests in 152.9s (31 jobs, 16 at a time; slowest: ScriptPipeShell 5s, Bulk 3s, MultiShow 3s; cpu 34.0 s; waited 138 s of 153 s wall for a slot (90%), 1153 s summed over jobs) / OK [ran] [tree 679612cfabc8] [world c30dcdb9a4] (2026-11-22T06:38:33Z)
- (audit intent) `read the brief's criteria against the lane's final diff` → multi-id task show and task ls [tree 679612cfabc8] (2026-11-22T07:03:04Z)
- (audit adversary) `checked the reviewer's HIGH/MED findings against the final commit` → reviewer found no HIGH/MED; guard id list stricter than the CLI [tree 679612cfabc8] (2026-11-22T07:03:04Z)
- (audit edge) `walked the tests for empty, oversized and odd inputs` → corrupt brief caught per id; all-missing prints [] and exits 1 [tree 679612cfabc8] (2026-11-22T07:03:04Z)
- (audit operator) `read the output and refusals a user sees` → --section wins over --full (nit, recorded) [tree 679612cfabc8] (2026-11-22T07:03:04Z)
- (audit maintainer) `read the touched functions for clarity and shared helpers` → single-id callers unchanged across mcp, louhi, smith, drill [tree 679612cfabc8] (2026-11-22T07:03:04Z)
- (ac 1) `python3 plugin/tests/run.py test_task_multi` → exit 0 · Ran 11 tests in 40.3s (2 jobs, 16 at a time; slowest: MultiShow 8s, MultiLs 3s; cpu 12.1 s; waited 16 s of 40 s wall for a slot (40%), 24 s summed over jobs) / OK [ran] [tree fca7af914bd8] [world c30dcdb9a4] (2026-11-22T09:14:11Z)
- (ac 2) `python3 plugin/tests/run.py test_task_multi test_gate_friction` → exit 0 · Ran 16 tests in 41.9s (2 jobs, 16 at a time; slowest: Typos 9s, Flakes 6s; cpu 12.8 s; waited 10 s of 42 s wall for a slot (23%), 10 s summed over jobs); 11 more green in the cache / OK [ran] [tree fca7af914bd8] [world c30dcdb9a4] (2026-11-22T09:14:11Z)
- (step 1) `python3 plugin/tests/run.py test_task_multi` → exit 0 · Ran 11 tests in 40.3s (2 jobs, 16 at a time; slowest: MultiShow 8s, MultiLs 3s; cpu 12.1 s; waited 16 s of 40 s wall for a slot (40%), 24 s summed over jobs) / OK [ran] [tree fca7af914bd8] [world c30dcdb9a4] (2026-11-22T09:14:11Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 31f4b7da3)` → as recorded before the merge, after lane tip 31f4b7da3 [tree fca7af914bd8] (2026-11-22T09:14:11Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 31f4b7da3)` → as recorded before the merge, after lane tip 31f4b7da3 [tree fca7af914bd8] (2026-11-22T09:14:11Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 31f4b7da3)` → as recorded before the merge, after lane tip 31f4b7da3 [tree fca7af914bd8] (2026-11-22T09:14:11Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 31f4b7da3)` → as recorded before the merge, after lane tip 31f4b7da3 [tree fca7af914bd8] (2026-11-22T09:14:11Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 31f4b7da3)` → as recorded before the merge, after lane tip 31f4b7da3 [tree fca7af914bd8] (2026-11-22T09:14:11Z)
## Log
- 2026-11-22T06:07:15Z created
- 2026-11-22T06:15:17Z planned: it has criteria and steps
- 2026-11-22T06:15:20Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5599.builder.md
- 2026-11-22T06:26:47Z focused
- 2026-11-22T06:26:47Z predicted from its closes: 44 min, 1 attempt(s)
- 2026-11-22T06:49:07Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T08:00:16Z merged worktree-agent-a2361f11aa302cfa1 in merge train
- 2026-11-22T08:18:20Z land: close refused: T-5599 not finished, nothing ran: 1 thing missing; self docs: MASTER.md lacks fm pulse; MASTER.md doesn't name the module pulse; its lane is kept @ 61bc9b9ce5a3 31f4b7da3 eb8fbd5683e8
- 2026-11-22T09:14:25Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T09:14:35Z done
- 2026-11-22T09:14:35Z land: close commit pending
- 2026-11-22T09:14:49Z committed a3df67087 (1 file)
- 2026-11-22T09:14:52Z land: close committed
- 2026-11-22T09:14:53Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a2361f11aa302cfa1
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5596 [PERFORMANCE M, planned, 4 steps] Self-healing refusals: when the guard or a gate refuses a call it names the exact…
- T-5593 [PERFORMANCE M, active, 4 steps] One-call waits: a `sampo wait` verb (job id, pid or file condition, up to 570 s, returns…
- T-5608 [FEATURE M, planned, 2 steps] `sampo card help NAME` prints the card's call line from its card.json schema (keys,…
- decision 2026-11-22: T-5565: every grounded brainstorm idea is built, with no checklist page; the slate is ordered by how much each cuts the lead's own tokens and contex…
## Close fields
CHANGELOG: `CHANGELOG: \`sampo task show\` and \`sampo task ls\` take several task ids at once, with a missing id named and the rest still printed (T-5599).
TITLE: `Multi-id verbs: task show IDS and task ls IDS (T-5599)
LESSON: A verb that takes several ids must leave its single-id output byte-identical, and any alias rewrite that catches its name (here `task ls` → queue) needs a guard for id arguments.
NUMBERS: none: this is a CLI output change with no timed or counted metric.
DOCS: none: the `task_help` text is the reference, and no docs list these verbs.
## Measurements
none: this is a CLI output change with no timed or counted metric.
## Lessons
- A verb that takes several ids must leave its single-id output byte-identical, and any alias rewrite that catches its name (here `task ls` → queue) needs a guard for id arguments.
## Plan gaps
- failed first: step 1 TEST first plugin/tests/test_task_multi.py (fixture like test_task_bulk.py:13-20): two and a range …
## Files touched
- plugin/tests/test_task_multi.py
- plugin/lib/sampo/cli.py
- plugin/lib/fmguard.py
- plugin/tests/test_guard_pipes.py
