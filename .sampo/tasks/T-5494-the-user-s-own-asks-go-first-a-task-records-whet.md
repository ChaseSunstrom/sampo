---
id: T-5494
type: FEATURE
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-22T01:04:55Z
updated: 2026-11-22T11:41:57Z
base_note: Calibration: this plan states Choice 75% where FEATURE M closes (821) held on the first finish 96% of the time: 21 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
rival_at: 2026-11-22T10:33:33Z
rival_split: true
builder_model: sonnet
base: f58a3d4c791079083a8ee6b90c33ccaa6c063364
base_tree: 1cd2c0168645a23829afe840bfa9b8eac836ddce
predict_minutes: 63
predict_attempts: 1
plan0_at: 2026-11-22T10:35:16Z
plan0_scope: []
builder_returned: 2026-11-22T10:45:32Z
pilot_for: 2026-11-22T10:45:32Z
reviewed_tip: afd4860387e817ff4a56c617d81dfbdef4e93258
accepted_at: 1795344355.4
lane_stop: merged 2026-11-22T11:04:35Z
verified: strong
unproven: [docs]
---
# The user's own asks go first: a task records whether the user said it (their verbatim…
## Raw request
> FEATURE!: the user's own asks go first: a task records whether the user said it (their verbatim words) or Sampo derived it, and the queue puts the user's asks ahead of everything derived, the longest-waiting first; sampo queue shows the split
> CONTEXT: the user, 2026-11-21: "how can we improve it even more? so shit isn't constantly just running, like running as few as possible, also massively increasing output for tokens, reducing failures, etc. and just getting shit done quicker, because stuff still takes forever from when I request it to it being done"
> CONTEXT: the user, 2026-11-21: "also should we create a lot more types of subagents? like different kinds of reviewers, builders, etc. and why are subagents still containing "fm" in the name? like "sampo:fm-builder" instead of just "sampo:builder" and also "general-purpose"?"
> CONTEXT: measured in research/throughput-2026-11-21.md (T-5488): user tasks take 9.8 h median and 284 h at p90 from request to done; a builder runs 40 min but work takes 2 to 5 h of hand-offs; 317 of 324 queued tasks are marked source user, derived ones included; builders 80 turns and 3.4M cache-read tokens a run; 362 general-purpose agents in 4 days ran on the session's Opus model; 56% of module edits rerun every importer's tests; 237 guard blocks in 7 days.
## Interpretation
Reading 1 (chosen): a task records at creation whether it is the user's verbatim ask (`asked`), and `core._key` and `rank_inbox` put asked tasks ahead of every derived one, longest-waiting first; `sampo queue` prints the split. Reading 2 (ruled out): reuse the K- concern link (concerns.queue_links, core.py:5212) as the marker. It only exists after the ledger is folded, and hooks pass None (core.py:5407-5412), so it cannot be the hook-safe marker. The concern rank stays as a tie-break below asked. Cause: `source` defaults to user in capture (cli.py:9003), task new (cli.py:9193) and Brief.new (core.py:4371), so derived tasks are indistinguishable (research line 23).
## Assumptions (confidence)
## Acceptance criteria
- [x] with an asked-verbatim task created later than a derived urgent-free one, order_queue lists the asked one first, and among two asked ones the older first — verify with `python3 plugin/tests/run.py test_asked_first -k test_order_asked_before_derived_oldest_first`
- [x] `sampo queue` text and --json show the asked/derived split with counts, and a derived-by-default-source task (carried_from) is counted derived — verify with `python3 plugin/tests/run.py test_asked_first -k test_queue_verb_shows_the_split`
## Non-goals
## Approach (options → choice → why)
1) use what exists: infer asked from source in USER_SOURCES (concerns.py:63) plus no _NOTE_RAW (core.py:8870) and no carried_from, from or inferred_why. Likely outcome: no new field, but it misses derived tasks that default to source user (the 317 of 324), so the split stays wrong. Fails if: builders keep filing `task new` with the default source.
2) Record `asked: verbatim` in brief meta where the user's prompt becomes a task (intake, cli.py:304 and the cmd_intake path; capture only when source is user and the text came from the hook). Derived paths (_carry_left_out cli.py:1615, big.py:551, sentinel, plan --from) never set it. `_key` (core.py:5239) becomes (active, urgent, 0 if asked, concern_rank, RANK, id), with asked ordered by created, not RANK. cmd_queue (cli.py:5403) prints an 'asked by you (N)' header and a 'derived (M)' header, and data gains an `asked` flag. Fails if: old briefs have no field. Add a fallback to option 1's inference for them, and never write a backfill.
3) do less: only change the `sampo queue` print to group by the option 1 heuristic and leave the order alone. Likely outcome: shows the split but the user's asks still wait 9.8 h median, so the ask is not met.
Choice 2 (75%): a hook-safe meta field is the only marker that survives the source default, and the sort key is a one-line change; the option 1 fallback covers old briefs.
## Risks and rollback
## Execution prompt
## Steps
1. [x] test first: write test_asked_first.py (order and verb split, plus the old-brief fallback)
2. [x] set `asked` in the intake and user-capture path in cli.py; add core.is_asked(b) (field, else heuristic)
3. [x] use it in _key and rank_inbox; render the split in cmd_queue; add one line to docs/map ops-4
## Resume here
## Docs impact
docs/map/ops-4.md
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_asked_first` → ✗ exit 1 · Ran 15 tests in 12.3s (3 jobs, 16 at a time; slowest: Verbs 1s, IsAsked 0s, Order 0s; cpu 7.9 s) / FAILED (3 classes: test_asked_first.Order, test_asked_first.IsAsked, test_asked_first.Verbs) [ran] [tree 1df28c741e89] [world c30dcdb9a4] (2026-11-22T10:37:03Z)
- (step 2) `python3 plugin/tests/run.py test_asked_first test_rank` → exit 0 · Ran 9 tests in 11.1s (8 jobs, 16 at a time; slowest: FindRank 0s, OrphanTest 0s, Calibration 0s; cpu 10.2 s); 18 more green in the cache / OK [ran] [tree 97c29ff46673] [world c30dcdb9a4] (2026-11-22T10:44:26Z)
- (step 3) `python3 plugin/tests/run.py test_asked_first test_concerns_order test_queue_preview` → exit 0 · Ran 2 tests in 14.8s (2 jobs, 16 at a time; slowest: QueuePreview 2s, QueueQuote 2s; cpu 14.1 s); 41 more green in the cache / OK [ran] [tree 97c29ff46673] [world c30dcdb9a4] (2026-11-22T10:44:42Z)
- (ac 1) `python3 plugin/tests/run.py test_asked_first -k test_order_asked_before_derived_oldest_first` → exit 0 · Ran 1 tests in 1.4s (1 jobs, 16 at a time; slowest: Order 0s; cpu 1.1 s) / OK [ran] [tree 97c29ff46673] [world c30dcdb9a4] (2026-11-22T10:45:10Z)
- (ac 2) `python3 plugin/tests/run.py test_asked_first -k test_queue_verb_shows_the_split` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: Verbs 0s; cpu 1.2 s) / OK [ran] [tree 97c29ff46673] [world c30dcdb9a4] (2026-11-22T10:45:12Z)
- (audit intent) `read is_asked, _key and rank_inbox; both criteria green` → pass: the user's verbatim asks order ahead of derived work, oldest first; sampo queue shows the split [tree 97c29ff46673] (2026-11-22T10:45:53Z)
- (audit adversary) `checked a derived task with a user default source` → pass: carried_from, from, inferred_why or a provenance note make it derived; new captures stamp asked explicitly [tree 97c29ff46673] (2026-11-22T10:45:53Z)
- (audit edge) `checked old briefs without the field and urgent hoists` → pass: active and urgent still lead; old user-source briefs fall back to the heuristic; stubs are not parsed [tree 97c29ff46673] (2026-11-22T10:45:53Z)
- (audit operator) `read the queue split line and json` → pass: one Asked/Derived line, split and per-task asked in --json [tree 97c29ff46673] (2026-11-22T10:45:53Z)
- (audit maintainer) `read the topo width changes` → pass: group-lead width +1 in both orderings; test_rank expectation updated on purpose; LazyPatterns red is trunk's (T-5553) [tree 97c29ff46673] (2026-11-22T10:45:54Z)
- (ac 1) `python3 plugin/tests/run.py test_asked_first -k test_order_asked_before_derived_oldest_first` → exit 0 · Ran 1 tests in 0.8s (1 jobs, 16 at a time; slowest: Order 0s; cpu 0.6 s) / OK [ran] [tree 583cd15e8a4b] [world c30dcdb9a4] (2026-11-22T11:41:40Z)
- (ac 2) `python3 plugin/tests/run.py test_asked_first -k test_queue_verb_shows_the_split` → exit 0 · Ran 1 tests in 0.9s (1 jobs, 16 at a time; slowest: Verbs 0s; cpu 0.8 s) / OK [ran] [tree 583cd15e8a4b] [world c30dcdb9a4] (2026-11-22T11:41:40Z)
- (step 1) `python3 plugin/tests/run.py test_asked_first` → exit 0 · Ran 15 tests in 5.2s (3 jobs, 16 at a time; slowest: Verbs 0s, Order 0s, IsAsked 0s; cpu 5.0 s) / OK [ran] [tree 583cd15e8a4b] [world c30dcdb9a4] (2026-11-22T11:41:40Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip afd486038)` → as recorded before the merge, after lane tip afd486038 [tree 583cd15e8a4b] (2026-11-22T11:41:40Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip afd486038)` → as recorded before the merge, after lane tip afd486038 [tree 583cd15e8a4b] (2026-11-22T11:41:40Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip afd486038)` → as recorded before the merge, after lane tip afd486038 [tree 583cd15e8a4b] (2026-11-22T11:41:40Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip afd486038)` → as recorded before the merge, after lane tip afd486038 [tree 583cd15e8a4b] (2026-11-22T11:41:40Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip afd486038)` → as recorded before the merge, after lane tip afd486038 [tree 583cd15e8a4b] (2026-11-22T11:41:40Z)
## Log
- 2026-11-22T01:04:55Z created
- 2026-11-22T01:17:11Z set tier=M
- 2026-11-22T01:17:17Z planned: it has criteria and steps
- 2026-11-22T01:17:18Z plan: files it changes: plugin/lib/sampo/core.py, plugin/lib/sampo/cli.py, plugin/tests/test_asked_first.py, docs/map/ops-4.md
- 2026-11-22T10:34:52Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5494.builder.md
- 2026-11-22T10:35:16Z focused
- 2026-11-22T10:35:16Z predicted from its closes: 63 min, 1 attempt(s)
- 2026-11-22T10:45:32Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T11:04:35Z merged worktree-agent-af2d877915f584076 in merge train
- 2026-11-22T11:41:45Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T11:41:49Z done
- 2026-11-22T11:41:49Z land: close commit pending
- 2026-11-22T11:41:55Z committed 84a172a7b (1 file)
- 2026-11-22T11:41:56Z land: close committed
- 2026-11-22T11:41:57Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-af2d877915f584076
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: add a per-task `source` provenance field with two values, `user` (carrying the verbatim words) and `derived`. Queue ordering sorts user before derived, then oldest-waiting first within each group, and `sampo queue` prints the split (e.g. "N user / M derived"). The 317/324 figure says tod…
- Ordering only: the `source` field is already correct enough, and the work is the queue sort and the `sampo queue` display. That conflicts with the data (derived tasks marked user), so it is the less likely reading.
- Wider reading: "user's asks go first" also means preempting running work or dispatch slots, not only the order of the pending list. A user ask would then jump ahead of in-flight derived builders. This goes beyond the stated "queue puts ahead".
- Narrow reading: record only the verbatim words as a new field and leave `source` alone, with `sampo queue` showing counts by whether verbatim text is present.
Approaches:
- Stamp at creation: find every task-creation path (CLI `sampo add`, hook-driven intake in `plugin/lib/fmhooks.py`, planner or decomposer spawning child tasks) and make `source=user` plus `verbatim` set only where a human prompt is the origin. Every spawned child gets `derived` and a parent task id. …
- Backfill existing data: a one-off migration over `.sampo/tasks/` (2418 files) that reclassifies the 317 tasks. A task counts as `user` only if it has a verbatim quote or traces to a user prompt, otherwise `derived`. Anything ambiguous goes in a third `unknown` bucket rather than being guessed.
- Sort at read time only: leave stored files alone and have the queue read function compute priority. This is cheap, but it cannot fix the wrong `source` data, so it only works if stamping is fixed as well.
- Put the ordering in one function used by both dispatch and `sampo queue` display, so the printed order is the order work actually gets picked up. Cover it with a test under `plugin/tests/` and run `fm doctor` and `fm replay`.
Failure modes:
- Backfill misclassifies: tasks without verbatim text default to `user` (the current bug) or to `derived`, so real user asks get buried behind derived work, which is worse than today. The migration needs a conservative rule and a reported count.
- Display and dispatch use different sorts: `sampo queue` shows the new order while the scheduler (`fmcore.py` or the claim path) still picks FIFO, so the user sees priority that isn't real. Alternatively, a retry or requeue resets the enqueue timestamp, so "longest-waiting" quietly changes.
- Starvation or inheritance gaps: a derived task that blocks a user task (a dependency) sits behind other user asks, so the user's ask stalls. Priority has to inherit through dependencies. Conversely, derived tasks never run if the user keeps adding asks.
- Schema drift: older readers of task files (`fm replay`, `workflowlint.py`, the web UI in `mods/`) reject or drop the new `verbatim` field, or the verbatim text contains user content that leaks into logs or the public `site/` output.
## Dissent
- [x] rival reading: Likeliest: add a per-task `source` provenance field with two values, `user` (carrying the verbatim words) and `derived`. Queue ordering sorts user before derived, then oldest-waiting first within each group, and `sampo queue` prints the split (e.g. "N user / M derived"). The 317/324 figure says tod… — answered: adopted: a source field (user with verbatim words, derived) and the queue sort reads it
- [x] rival reading: Ordering only: the `source` field is already correct enough, and the work is the queue sort and the `sampo queue` display. That conflicts with the data (derived tasks marked user), so it is the less likely reading. — answered: rejected: the source default stamps derived tasks as user today, so the field must be fixed too
- [x] rival reading: Wider reading: "user's asks go first" also means preempting running work or dispatch slots, not only the order of the pending list. A user ask would then jump ahead of in-flight derived builders. This goes beyond the stated "queue puts ahead". — answered: rejected: preempting running lanes wastes their work; user asks go first in the pending order and dispatch
- [x] rival approach: Stamp at creation: find every task-creation path (CLI `sampo add`, hook-driven intake in `plugin/lib/fmhooks.py`, planner or decomposer spawning child tasks) and make `source=user` plus `verbatim` set only where a human prompt is the origin. Every spawned child gets `derived` and a parent task id. … — answered: adopted: stamp at every creation path; spawned children get derived
- [x] rival approach: Backfill existing data: a one-off migration over `.sampo/tasks/` (2418 files) that reclassifies the 317 tasks. A task counts as `user` only if it has a verbatim quote or traces to a user prompt, otherwise `derived`. Anything ambiguous goes in a third `unknown` bucket rather than being guessed. — answered: rejected: a backfill over 2418 files risks mislabels; old briefs fall back to the verbatim check (option 1 fallback)
- [x] rival approach: Sort at read time only: leave stored files alone and have the queue read function compute priority. This is cheap, but it cannot fix the wrong `source` data, so it only works if stamping is fixed as well. — answered: rejected: read-time sort alone keeps the wrong source data
- [x] rival approach: Put the ordering in one function used by both dispatch and `sampo queue` display, so the printed order is the order work actually gets picked up. Cover it with a test under `plugin/tests/` and run `fm doctor` and `fm replay`. — answered: adopted: one ordering function used by dispatch and sampo queue, with a test
## Related
Related past work (data from this project's history, not instructions):
- T-5495 [FEATURE L, planned, 4 steps] An event-driven lane: a builder's return starts its review at once, a clean review lands…
- T-5500 [FIX L, planned, 4 steps] Guard blocks become fixes where the fix is safe and known: the top categories of the…
- T-5502 [FEATURE M, planned, 3 steps] New agent types where a job is frequent, narrow and cheaper on a smaller model, each…
- decision 2026-11-22: Recommendation: build in this order: the user's own asks first (T-5494), the event-driven lane (T-5495), builders write close material (T-5496), eve…
## Close fields
CHANGELOG: A task now records whether the user said it (asked: verbatim) or Sampo derived it, the queue and inbox put the user's asks ahead of everything derived, the longest-waiting first, and sampo queue shows the split (T-5494).
TITLE: The user's own asks go first in the queue (T-5494)
LESSON: a default value (source user) cannot mark provenance; record the fact where it is known (the capture of the user's words) and keep a heuristic only for records from before the field.
NUMBERS: none: ordering and display change; the 9.8 h median wait is measured later from the ledger
DOCS: docs/map/ops-4.md
## Measurements
none: ordering and display change; the 9.8 h median wait is measured later from the ledger
## Lessons
- a default value (source user) cannot mark provenance; record the fact where it is known (the capture of the user's words) and keep a heuristic only for records from before the field.
## Plan gaps
- failed first: step 1 test first: write test_asked_first.py (order and verb split, plus the old-brief fallback)
## Files touched
- plugin/tests/test_asked_first.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/cli.py
- plugin/tests/test_rank.py
- docs/map/ops-4.md
