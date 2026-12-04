---
id: T-4815
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-16T16:09:36Z
updated: 2026-11-17T08:43:11Z
builder_model: haiku
base: 58342fb7a5e87cb745a04d473c5fc0b40eecf187
base_tree: 94bc9133ab5cfd30a40dd4fa54627bb40fe3a118
predict_minutes: 42
predict_attempts: 1
plan0_at: 2026-11-16T16:10:10Z
plan0_scope: []
builder_returned: 2026-11-16T16:20:25Z
lane_stop: merged 2026-11-16T18:30:41Z
lane_verified: bab17fd00e4a7878105d34baf000f188a1b0024a
verified: strong
unproven: [docs, perf-typed]
---
# PERF: sampo cost --sessions counts a session's turns by what started them (a user message, a tool result, a background-task notification, a Stop-hook continuation, a monitor event, other), with the context each kind re-read, so the largest avoidable kind is named (slice of T-3856, its option 2's measure)
## Raw request
> PERF: sampo cost --sessions counts a session's turns by what started them (a user message, a tool result, a background-task notification, a Stop-hook continuation, a monitor event, other), with the context each kind re-read, so the largest avoidable kind is named (slice of T-3856, its option 2's measure)
## Interpretation
T-3856 measured on 2026-11-15 that a session's cost is replies x standing context (about 184k tokens re-read per reply) and that what enters per reply is under 1% of that, so the lever is fewer replies, not smaller results. This session (e43fecc5) has about 7900 turns in 7 days at 186k each. Many of them are not work: a turn started by a background-task notification that only says a builder is still waiting on its own test run, a Stop-hook continuation that says background work runs, a monitor expiry. Nobody knows the split, so nobody can rank what to cut. Reading 1 (taken): count each main-thread turn by what started it, from the transcript's own records: a typed user message, a tool result (an ordinary tool round), a background-task notification (and among them: agent finished vs agent waiting on its own background work vs a shell command finished vs a monitor event or expiry), a Stop-hook continuation (blocking feedback that made the session continue), a compaction or resume, other; with the cache-read tokens each kind re-read. Show it in sampo cost --sessions and --json. Reading 2 (ruled out): classify by reading the text of messages with patterns; the records' own types and fields must decide wherever they can, text only where the harness leaves no field (say which, and keep those patterns few and tested). Numbers, kind names and tool names only: never print message text, paths, task titles or anything a user typed.
## Assumptions (confidence)
## Acceptance criteria
- [x] sampo cost --sessions prints, per session, turns and re-read tokens by trigger kind, from transcripts, numbers and kind names only — verify with `python3 plugin/tests/run.py test_cost_sources test_cost`
## Non-goals
No change to hooks, the drive, or what triggers a turn: this is the measure that ranks those changes. No transcript text in any output.
## Approach (options → choice → why)
1) Read two or three real transcripts of this machine (record types and field names only: how a task-notification, a Stop-hook blocking message and a monitor event arrive; do not copy text out), write the classifier over records in cost.py beside the existing per-session scan, fixture transcripts in tests, a row per kind in --sessions and keys in --json; report this project's last 7 days by kind. likely outcome: about 120 lines; the answer names whether notification and Stop-hook turns are 5% or 40% of the cost. fails if: the harness records no field that tells a Stop-hook continuation from a user message (then use the documented wrapper text the harness itself writes, and say so). 2) A separate verb (sampo turns); likely outcome: the same numbers in a second place. fails if: nobody looks there; cost --sessions is already where cost is read. 3) use what exists: cost.py's session scan, its cache of scans, test_cost_sources' fixture helpers. likely outcome: no second transcript reader; fails if: the cached scan drops the records needed (then extend the cache record, versioned). 4) do less: count only notifications; fails if: the Stop-hook continuations are the larger kind. Choice 1 with 3 (85%).
## Risks and rollback
Risk: printing transcript text (user content): numbers and kind names only, a test asserts it. Risk: the scan slows sampo cost: reuse the cached scan and report its time before and after. Rollback: revert the commit.
## Execution prompt
## Steps
1. [x] classify a turn's trigger from the transcript's own records (find how a task-notification, a Stop-hook feedback message and a monitor event appear in this machine's transcripts by reading two or three real ones, numbers and record types only); failing tests with small fixture transcripts; the row in --sessions and --json; report this project's last 7 days by kind
## Resume here
## Docs impact
docs/map/ops-2.md
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_cost_sources test_cost` → exit 0 · Ran 47 tests in 33.3s (13 jobs, 8 at a time; slowest: TaskCostCap 7s, SkillUsage 1s, ContextSources 0s; cpu 15.0 s; waited 14 s of 33 s wall for a slot (41%), 92 s summed over jobs) / OK [ran] [tree 654fb07a418c] [world c30dcdb9a4] (2026-11-16T16:14:52Z)
- (step 1) `python3 plugin/tests/run.py test_cost_sources test_cost` → exit 0 · Ran 47 tests in 33.3s (13 jobs, 8 at a time; slowest: TaskCostCap 7s, SkillUsage 1s, ContextSources 0s; cpu 15.0 s; waited 14 s of 33 s wall for a slot (41%), 92 s summed over jobs) / OK [ran] [tree 654fb07a418c] [world c30dcdb9a4] (2026-11-16T16:14:52Z)
- (step 1) `python3 plugin/tests/run.py test_cost_sources test_cost` → exit 0 · Ran 5 tests in 4.1s (4 jobs, 8 at a time; slowest: Speed 0s, Readers 0s, BoardIdeas 0s; cpu 3.5 s); 42 more green in the cache / OK [ran] [tree 86f186aaec92] [world c30dcdb9a4] (2026-11-16T16:16:37Z)
- (ac 1) `python3 plugin/tests/run.py test_cost_sources test_cost` → exit 0 · Ran 42 tests in 69.0s (17 jobs, 8 at a time; slowest: SkillUsage 1s, TaskCostCap.test_the_brief_readers_show_the_cost_line 1s, TaskCostCap.test_retry_counts_only_turns_between_a_steps_fail_and_its_next_pass 1s; cpu 11.9 s; waited 62 s of 69 s wall for a slot (90%), 278 s summed over jobs); 6 more green in the cache / OK [ran] [tree e42f96b4bad9] [world c30dcdb9a4] (2026-11-16T16:20:06Z)
- (step 1) `python3 plugin/tests/run.py test_cost_sources -k TurnTriggers` → exit 0 · Ran 11 tests in 1.4s (1 jobs, 8 at a time; slowest: TurnTriggers 0s; cpu 1.0 s) / OK [ran] [tree e42f96b4bad9] [world c30dcdb9a4] (2026-11-16T16:20:11Z)
- (ac 1) `python3 plugin/tests/run.py test_cost_sources test_cost` → exit 0 · Ran 23 tests in 4.9s (12 jobs, 8 at a time; slowest: TaskCostCap.test_a_cap_hit_asks_for_a_checkpoint_and_no_cap_changes_nothing 1s, TaskCostCap.test_the_brief_readers_show_the_cost_line 1s, TaskCostCap.test_every_dispatcher_holds_a_capped_task 1s; cpu 8.5 s); 48 more green in the cache / OK [ran] [tree dfb375411c41] [world c30dcdb9a4] (2026-11-16T18:34:45Z)
- (audit intent) `self: read the diff (cost.trigger_of, _notification, scan(kinds=True)) against the transcripts' own record shapes; a reporting-only change with no gate or write path; train 1116e's gate passed with it merged` → sampo cost --sessions counts each session's turns and re-read tokens by what started the turn: a tool result, a background notice (an agent waiting, a finished command, a monitor event), the user, or the Stop hook [tree dfb375411c41] (2026-11-16T18:34:45Z)
- (audit adversary) `self: read the diff (cost.trigger_of, _notification, scan(kinds=True)) against the transcripts' own record shapes; a reporting-only change with no gate or write path; train 1116e's gate passed with it merged` → it reads the session transcripts only and prints counts; transcript text is never echoed, so no private text reaches the output [tree dfb375411c41] (2026-11-16T18:34:45Z)
- (audit edge) `self: read the diff (cost.trigger_of, _notification, scan(kinds=True)) against the transcripts' own record shapes; a reporting-only change with no gate or write path; train 1116e's gate passed with it merged` → a turn whose start it cannot classify counts as other rather than being dropped; a notice kind it does not know falls back to notification [tree dfb375411c41] (2026-11-16T18:34:45Z)
## Log
- 2026-11-16T16:09:36Z created
- 2026-11-16T16:09:55Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4815.builder.md
- 2026-11-16T16:10:10Z focused
- 2026-11-16T16:10:10Z predicted from its closes: 42 min, 1 attempt(s)
- 2026-11-16T16:20:25Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-16T16:20:38Z self-read of the diff (253 lines: cost.py trigger_of, _notification, scan(kinds=True), _sessions row; tests TurnTriggers): output is kind names and numbers only; one text match (the harness's 'is waiting … background' summary words) bounded to the summary tag; no reviewer (read-only measurement, no write path); ready for a train
- 2026-11-16T18:30:41Z merged worktree-agent-a621af26f14ed8297 in merge train
- 2026-11-16T18:33:10Z verified: the full suite is green on 77a0c00b2, which contains bab17fd00
- 2026-11-16T18:34:56Z done
- 2026-11-17T08:43:11Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a621af26f14ed8297
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4295 [FEATURE M, done, 3 steps] FEATURE: sampo code closes a request for an end state after part of it: in the three-arm… — lesson: A step that follows an already-file…
- T-3856 [PERFORMANCE L, planned, 4 steps] Lean context where the tokens go: cache reads are about 70% of all tokens (12 billion a week: every turn re-reads a context whos…
- T-4704 [FEATURE M, done, 1 steps] sampo cost shows where a session's context comes from: cache-read tokens per reply and replies per closed task by week, and the share o…
- decision 2026-11-01: [cites: user steer 2026-11-01: standing rule (3): never block on the user for a question about rules, gates or process; decide by gen-0 and the stan…
## Close fields
CHANGELOG: `sampo cost --sessions` counts each main-thread turn by what started it (user, tool result, agent finished or waiting, shell finished, monitor event, stop hook, compaction) with the cache-read tokens it re-read, and names the largest avoidable kind (T-4815).
TITLE: Cost sessions: turns by trigger kind with re-read tokens (T-4815)
LESSON: Before cutting a kind of turn, count it from the transcript's own record fields. Here the avoidable kinds were under 5% of re-read, so the lever is tool rounds per task.
NUMBERS: avoidable trigger kinds' share of re-read: unknown → 4.7% of 1.577B cache-read tokens over 7 days (`scan(kinds=True)` on this project's main-thread transcripts); scan time unchanged within noise (4.0–6.4 s before, 3.5–4.9 s after)
DOCS: docs/map/ops-2.md (a bullet on the trigger kinds, their fields and the one text match)
## Measurements
7 days of this project's sessions: 8557 turns re-read 1.577B tokens; tool results 90.7%, notifications 7.8% (agent waiting 2.6%), user 0.8%, Stop hook 0.5% (sampo cost --sessions)
## Lessons
- measure what starts the turns before cutting idle turns: here tool rounds are 90.7% of turns and idle notices 2.6%, so the lever is fewer tool rounds per task
## Files touched
- .fm-scratch/shape.py
- .fm-scratch/shape2.py
- .fm-scratch/shape3.py
- .fm-scratch/shape4.py
- .fm-scratch/shape5.py
- .fm-scratch/report.py
- plugin/tests/test_cost_sources.py
- plugin/lib/sampo/cost.py
- .fm-scratch/shape6.py
- docs/map/ops-2.md
