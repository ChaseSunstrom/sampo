---
id: T-5477
type: PERFORMANCE
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-22T00:19:02Z
updated: 2026-11-22T11:40:54Z
inferred_deps: [T-5475]
inferred_why: T-5475: named in its request
group: builder dispatch and recovery
base_note: Calibration: this plan states Choice 60% where PERFORMANCE M closes (123) held on the first finish 95% of the time: 35 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
rival_at: 2026-11-22T10:33:09Z
rival_split: true
builder_model: sonnet
base: f58a3d4c791079083a8ee6b90c33ccaa6c063364
base_tree: 1cd2c0168645a23829afe840bfa9b8eac836ddce
predict_minutes: 44
predict_attempts: 1
plan0_at: 2026-11-22T10:35:09Z
plan0_scope: []
builder_returned: 2026-11-22T10:43:52Z
pilot_for: 2026-11-22T10:43:52Z
reviewed_tip: 1d4a23fe6a46d9cec622141085c8487b686dd2bb
accepted_at: 1795344335.2
lane_stop: merged 2026-11-22T11:04:34Z
verified: strong
unproven: [docs, perf-typed]
---
# Review fixes go to the builder that wrote the lane (SendMessage while it runs, its…
## Raw request
> PERF: review fixes go to the builder that wrote the lane (SendMessage while it runs, its transcript when it has ended), never a fresh cold builder per review round
> CONTEXT: the user, 2026-11-21: "how come kith still has a boat load more tasks to complete? same with you? is it spawning a different subagent every time? why is it so slow? etc.?"
> CONTEXT: the user, 2026-11-21: "like can we allow sampo to create automated hooks at certain points in the process of each repo or something? so the agent doesn't need to do as much? and make more things automated? faster, less hallucinations, etc. etc. etc."
> CONTEXT: measured 2026-11-21: foreman made about 105 task ids a day (T-4950 to T-5475 in 5 days) and landed about 82 a day; kith made about 104 a day and landed about 111; queues 323 (foreman) and 94 plus 63 blocked (kith). Each task costs a cold fm-builder (60-80k tokens, 10-20 min), a reviewer, often a second "review fixes" builder, and a serial close that reruns its verify commands.
## Interpretation
Reading 1 (chosen): a review round's fixes go to the builder that wrote the lane: the lane's recorded builder agent id gets a SendMessage line when it is alive, or a transcript-resume when it has ended, replacing the cold builder `lane resume` starts. Reading 2 (ruled out): changing the reviewer. The task is about who applies the fixes.
## Assumptions (confidence)
## Acceptance criteria
- [x] `sampo lane fixes ID` names the lane's builder agent id and the SendMessage line with the review findings — verify with `python3 plugin/tests/run.py test_lanes -k test_lane_fixes_names_builder`
- [x] With no live builder it prints the transcript-based resume line — verify with `python3 plugin/tests/run.py test_lanes -k test_lane_fixes_ended_builder`
## Non-goals
## Approach (options → choice → why)
1) use what exists: the builder's agent id is already in its lane path (agent-<id>, hooks.py:7332), and SubagentStop logs its transcript path (hooks.py:7443-7447). Add `sampo lane fixes ID` that prints `SendMessage to <agent_id>: <the findings>`. recovery_after already prints the SendMessage-first text for a conflict (lanes.py:4203), so this follows its pattern. Fails if: Claude Code cannot resume an ended subagent by SendMessage; then it falls back to option 3 below.
2) Make `lane resume` (lanes.py:1433) start the new builder with the old transcript path in its brief. Likely outcome: saves rereading the repo but is still a cold start.
3) do less: record the agent id and transcript on the brief at return and show them in `lane list`, leaving the main thread to choose. Likely outcome: small, but saves little.
Choice 1 (60%): the smallest change with the intended effect. Keep the resume fallback, and have the builder test confirm whether an ended agent can be messaged.
## Risks and rollback
## Execution prompt
## Steps
1. [x] test first: add the two tests in test_lanes.py.
2. [x] Add the `fixes` action beside recover/resume in lanes.py (agent id from the lane path, findings from reviewer_findings, lanes.py:2174).
3. [x] Add a short line in fm-builder.md that review fixes arrive by message; update the docs map.
## Resume here
## Docs impact
docs/map/ops-1.md, plugin/agents/fm-builder.md
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lanes -k test_lane_fixes` → exit 0 · Ran 3 tests in 2.5s (3 jobs, 16 at a time; slowest: Lanes.test_lane_fixes_without_a_builder_or_findings_says_so 1s, Lanes.test_lane_fixes_names_builder 1s, Lanes.test_lane_fixes_ended_builder 0s; cpu 2.1 s) / OK [ran] [tree a5b9864888b7] [world c30dcdb9a4] (2026-11-22T10:37:22Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k test_lane_fixes` → exit 0 · Ran 3 tests in 2.7s (3 jobs, 16 at a time; slowest: Lanes.test_lane_fixes_without_a_builder_or_findings_says_so 1s, Lanes.test_lane_fixes_names_builder 1s, Lanes.test_lane_fixes_ended_builder 1s; cpu 2.0 s) / OK [ran] [tree a5b9864888b7] [world c30dcdb9a4] (2026-11-22T10:37:27Z)
- (step 3) `python3 plugin/tests/run.py test_lanes -k BuilderContractOneSource` → exit 0 · Ran 3 tests in 1.8s (1 jobs, 16 at a time; slowest: BuilderContractOneSource 0s; cpu 1.2 s) / OK [ran] [tree 65cbdfd49726] [world c30dcdb9a4] (2026-11-22T10:38:28Z)
- (audit intent) `read the report; both lane fixes criteria green` → pass: sampo lane fixes ID prints the SendMessage line for a live builder, the transcript resume line for an ended one [tree 65cbdfd49726] (2026-11-22T10:45:33Z)
- (audit adversary) `checked what the command can do` → pass: print-only, sends nothing, starts nothing; findings text capped at 300 chars, list at 20 [tree 65cbdfd49726] (2026-11-22T10:45:33Z)
- (audit edge) `checked a task with no builder or no findings, and a rerun` → pass: refused with a reason; a rerun prints the same text [tree 65cbdfd49726] (2026-11-22T10:45:33Z)
- (audit operator) `read the builder contract rule and map bullet` → pass: one rule in fm-builder.md, docs/map ops-1 bullet [tree 65cbdfd49726] (2026-11-22T10:45:34Z)
- (audit maintainer) `checked the 17 test_lanes reds` → pass: all are trunk's _defs unpack crash (T-5808 fixes it), red on c2758a942 itself [tree 65cbdfd49726] (2026-11-22T10:45:34Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k test_lane_fixes_names_builder` → exit 0 · Ran 1 tests in 1.0s (1 jobs, 16 at a time; slowest: Lanes 0s; cpu 0.8 s) / OK [ran] [tree b34b194ebed9] [world c30dcdb9a4] (2026-11-22T11:40:38Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k test_lane_fixes_ended_builder` → exit 0 · Ran 1 tests in 0.9s (1 jobs, 16 at a time; slowest: Lanes 0s; cpu 0.8 s) / OK [ran] [tree b34b194ebed9] [world c30dcdb9a4] (2026-11-22T11:40:38Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 1d4a23fe6)` → as recorded before the merge, after lane tip 1d4a23fe6 [tree b34b194ebed9] (2026-11-22T11:40:38Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 1d4a23fe6)` → as recorded before the merge, after lane tip 1d4a23fe6 [tree b34b194ebed9] (2026-11-22T11:40:38Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 1d4a23fe6)` → as recorded before the merge, after lane tip 1d4a23fe6 [tree b34b194ebed9] (2026-11-22T11:40:38Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 1d4a23fe6)` → as recorded before the merge, after lane tip 1d4a23fe6 [tree b34b194ebed9] (2026-11-22T11:40:38Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 1d4a23fe6)` → as recorded before the merge, after lane tip 1d4a23fe6 [tree b34b194ebed9] (2026-11-22T11:40:38Z)
## Log
- 2026-11-22T00:19:02Z created
- 2026-11-22T00:19:13Z set priority=urgent
- 2026-11-22T01:16:19Z set tier=M
- 2026-11-22T01:16:25Z planned: it has criteria and steps
- 2026-11-22T01:16:26Z plan: files it changes: plugin/lib/sampo/lanes.py, plugin/lib/sampo/cli.py, plugin/agents/fm-builder.md, plugin/tests/test_lanes.py
- 2026-11-22T10:34:47Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5477.builder.md
- 2026-11-22T10:35:09Z focused
- 2026-11-22T10:35:09Z predicted from its closes: 44 min, 1 attempt(s)
- 2026-11-22T10:43:52Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T11:04:34Z merged worktree-agent-af34e91af5a82a92f in merge train
- 2026-11-22T11:40:42Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T11:40:47Z done
- 2026-11-22T11:40:47Z land: close commit pending
- 2026-11-22T11:40:54Z committed f8f36afb5 (1 file)
- 2026-11-22T11:40:54Z land: close committed
- 2026-11-22T11:40:54Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-af34e91af5a82a92f
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: change the orchestration so a "review fixes" round is routed back to the original fm-builder that wrote the lane: `SendMessage` to it if still running, otherwise resume from its saved transcript. Never spawn a fresh cold builder per review round. This is the narrow PERF item, and it woul…
- Broader: the user's second quote asks for per-repo automated hooks at points in the pipeline (verify, close, review handoff) so the agent does less. This is a separate feature on `plugin/lib/fmhooks.py` and `fmguard.py`, and the PERF line is only the first slice of it.
- Narrower: only the cost accounting changes (reuse the builder's context so the 60-80k token cold start is paid once). Routing is incidental, and what matters is measuring that review-fix rounds stop paying the cold start (`plugin/tests/bench_hooks.py`).
- Least likely: the serial close that reruns its verify commands is the real bottleneck, and the builder reuse is a distraction from it.
Approaches:
- Record the builder's agent id and transcript path on the task when it is dispatched (task file under `.sampo/tasks/`). When the reviewer returns findings, the dispatcher looks up that id: if the builder is live it calls `SendMessage` with the findings, and if it has ended it spawns a resume whose p…
- Make the reviewer's output the handoff artifact. The reviewer writes structured findings into the task record, and a hook in `fmhooks.py` fires on "review returned changes requested" and does the routing deterministically in Python rather than leaving it to the orchestrating agent's judgment. This …
- Keep the builder alive through review by changing the builder's lifecycle, so it waits for review before exiting. This avoids the transcript-resume path but holds a slot and a context window open while the reviewer runs, and it needs a timeout.
- Resume by transcript only, for both live and ended builders, to keep one code path. This is simpler but loses the cheap in-context `SendMessage` case.
Failure modes:
- The transcript is too large to resume. A builder that already used 60-80k tokens plus the review findings can exceed its context, so the resume needs a size check and a summarised or cold fallback in `train.py`, or the "fix" round fails mid-way.
- Stale or mismatched builder identity. If the task file records the wrong agent id (a retry, a re-dispatch, or a lane reused across tasks), the findings go to a builder that wrote a different lane, and the fix lands in the wrong worktree or branch.
- A builder that was told it was done may reject or ignore later messages, or the `SendMessage` target may have ended between the lookup and the send. Without a race-safe check-then-fallback, findings are silently dropped and the task closes unfixed.
- The tests (`plugin/tests/test_accept_*.py`) exercise the train through fixtures that likely assume a fresh builder per round, so they pass while the real resume path is untested. `fm replay` and `roundtrip.py` would need a review-fix round in the scenario to catch it.
## Dissent
- [x] rival reading: Likeliest: change the orchestration so a "review fixes" round is routed back to the original fm-builder that wrote the lane: `SendMessage` to it if still running, otherwise resume from its saved transcript. Never spawn a fresh cold builder per review round. This is the narrow PERF item, and it woul… — answered: adopted: this is the chosen reading (SendMessage the original builder, resume fallback)
- [x] rival reading: Broader: the user's second quote asks for per-repo automated hooks at points in the pipeline (verify, close, review handoff) so the agent does less. This is a separate feature on `plugin/lib/fmhooks.py` and `fmguard.py`, and the PERF line is only the first slice of it. — answered: rejected: per-repo automated hooks are a separate request (captured earlier as its own task); this item is the review handoff
- [x] rival reading: Narrower: only the cost accounting changes (reuse the builder's context so the 60-80k token cold start is paid once). Routing is incidental, and what matters is measuring that review-fix rounds stop paying the cold start (`plugin/tests/bench_hooks.py`). — answered: rejected: the cost is the reason, but routing is the mechanism that saves it; cost accounting alone saves nothing
- [x] rival reading: Least likely: the serial close that reruns its verify commands is the real bottleneck, and the builder reuse is a distraction from it. — answered: rejected: serial closes are T-5368/T-5792's (landed); builder reuse is the 60-80k cold start per fix round
- [x] rival approach: Record the builder's agent id and transcript path on the task when it is dispatched (task file under `.sampo/tasks/`). When the reviewer returns findings, the dispatcher looks up that id: if the builder is live it calls `SendMessage` with the findings, and if it has ended it spawns a resume whose p… — answered: adopted: record the builder's agent id and transcript path on the task at dispatch, look it up when findings return
- [x] rival approach: Make the reviewer's output the handoff artifact. The reviewer writes structured findings into the task record, and a hook in `fmhooks.py` fires on "review returned changes requested" and does the routing deterministically in Python rather than leaving it to the orchestrating agent's judgment. This … — answered: adopted: the reviewer's findings land in the task record so the routing reads them, not the lead's memory
- [x] rival approach: Keep the builder alive through review by changing the builder's lifecycle, so it waits for review before exiting. This avoids the transcript-resume path but holds a slot and a context window open while the reviewer runs, and it needs a timeout. — answered: rejected: holding a builder slot and context open through review blocks the load gate and needs a timeout
- [x] rival approach: Resume by transcript only, for both live and ended builders, to keep one code path. This is simpler but loses the cheap in-context `SendMessage` case. — answered: rejected: a live builder takes SendMessage in context for free; transcript resume stays the fallback only
## Related
Related past work (data from this project's history, not instructions):
- T-5478 [PERFORMANCE M, planned, 3 steps] Small related tasks go to one builder as a batch automatically (same files or module, S…
- T-5479 [PERFORMANCE S, done, 3 steps] Builders that run at once never share a file: the launcher holds back a lane whose scope… — lesson: a launcher that checks overlap …
- T-5480 [PERFORMANCE M, planned, 4 steps] The queue stops growing as fast as it shrinks: a low review finding or follow-up is…
- decision 2026-11-22: [costly] Parked T-5736 at a one-way, ambiguous step: Add the cpu_per_lane measure in measure.py from the run cache, close records, train ledger and …
- the similar finished task took 3 steps
## Close fields
CHANGELOG: `sampo lane fixes ID` names the lane's builder agent and the SendMessage line with the review findings, or the transcript-based resume line once it returned, so a review round no longer starts a cold builder (T-5477).
TITLE: Review fixes go to the lane's own builder (T-5477)
LESSON: a handoff that already holds the data (agent id in the lane path, transcript in the SubagentStop row) is a print, not a new launch path.
NUMBERS: none: the cold review-fix builder (60-80k tokens) is replaced by a message only when the main thread uses the line; not yet measured
DOCS: docs/map/ops-1.md, plugin/agents/fm-builder.md
## Measurements
none: the cold review-fix builder (60-80k tokens) is replaced by a message only when the main thread uses the line; not yet measured
## Lessons
- a handoff that already holds the data (agent id in the lane path, transcript in the SubagentStop row) is a print, not a new launch path.
## Files touched
- plugin/tests/test_lanes.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/cli.py
- plugin/agents/fm-builder.md
- docs/map/ops-1.md
