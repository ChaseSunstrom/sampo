---
id: T-5495
type: FEATURE
tier: L
status: blocked
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-22T01:04:55Z
updated: 2026-12-03T12:48:15Z
base_note: Calibration: this plan states Choice 65% where FEATURE L closes (99) held on the first finish 93% of the time: 28 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
batched_in: T-7027
---
# An event-driven lane: a builder's return starts its review at once, a clean review lands…
## Raw request
> FEATURE!: an event-driven lane: a builder's return starts its review at once, a clean review lands the lane and the land closes the task, with no step waiting for the session's next turn; the report shows each lane's time per stage
> CONTEXT: the user, 2026-11-21: "how can we improve it even more? so shit isn't constantly just running, like running as few as possible, also massively increasing output for tokens, reducing failures, etc. and just getting shit done quicker, because stuff still takes forever from when I request it to it being done"
> CONTEXT: the user, 2026-11-21: "also should we create a lot more types of subagents? like different kinds of reviewers, builders, etc. and why are subagents still containing "fm" in the name? like "sampo:fm-builder" instead of just "sampo:builder" and also "general-purpose"?"
> CONTEXT: measured in research/throughput-2026-11-21.md (T-5488): user tasks take 9.8 h median and 284 h at p90 from request to done; a builder runs 40 min but work takes 2 to 5 h of hand-offs; 317 of 324 queued tasks are marked source user, derived ones included; builders 80 turns and 3.4M cache-read tokens a run; 362 general-purpose agents in 4 days ran on the session's Opus model; 56% of module edits rerun every importer's tests; 237 guard blocks in 7 days.
## Interpretation
Reading 1 (chosen): when a builder returns in a project in live land mode, Sampo itself starts the review as a detached process, records the verdict, spawns the land on a clean verdict, and the land's own close finishes the task. Each stage's time goes in the ledger and is shown by `lane list`/the report. Reading 2 (ruled out): a hook launching an Agent-tool reviewer. Hooks cannot call the Agent tool; only detached processes (spawn_land, the accept check, headless `claude -p` audits) can be started from one.
## Assumptions (confidence)
## Acceptance criteria
- [ ] A builder return in a live project starts one detached flow, and a clean review spawns the land and closes the task with no main-thread call — verify with `python3 plugin/tests/run.py test_lane_flow -k test_clean_return_reviews_lands_closes`
- [ ] A review with findings starts no land and leaves the lane for its builder — verify with `python3 plugin/tests/run.py test_lane_flow -k test_findings_stop_flow`
- [ ] `sampo lane list` shows each lane's stage times (built, reviewed, landed, closed) — verify with `python3 plugin/tests/run.py test_lane_flow -k test_stage_times_listed`
## Non-goals
## Approach (options → choice → why)
1) use what exists: in subagent_stop (hooks.py:7426), after _mark_builder/_close_fields (7438-7439) and for an fm-builder return with a non-hollow report (7457) in a live project (train.live_mode, train.py:689-695), start a detached `sampo lane flow ID` modelled on tripwire.start (tripwire.py:113-136). It runs auditrun.run (headless lens reviewers, auditrun.py:40), and on all-ok runs the audits through the `sampo task audit` path that `_close` reads (train.py:3027-3036). It then calls spawn_land (train.py:3204), and close_landed (train.py:2775) closes. Likely outcome: works, because every step exists; the new code is the glue and the stage timestamps. Fails if: the headless lens reviewers are weaker than the fm-reviewer agent and let defects through, which the behind suite and revert (T-5444) catch.
2) Move only the main thread's turn: the hook's additionalContext says `launch fm-reviewer now`. Fails if: the hook output still waits on the session's next turn, which is the measured delay.
3) do less: spawn only the land after a builder return, and only when an audit is already on record. Likely outcome: removes the land-to-close hours but not the build-to-review wait.
Choice 1 (65%): the only option with no waiting on a turn. Cap it to live projects so gated projects are unchanged. Split the stage-time report into its own follow-up if the builder runs long.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] test first: write test_lane_flow.py with the three tests above, using the spar SubagentStop payload (spar.py:41), a stubbed reviewer and FOREMAN_NO_BACKGROUND handled as spawn_land does (train.py:3207).  <- CURRENT
2. [ ] Add `flow` (lanes.py): review, record audits, then spawn_land; log a `lane_stage` event per step.
3. [ ] Call it from subagent_stop behind the live-mode check and FOREMAN_NO_BACKGROUND; add stage times to lane list.
4. [ ] Update the docs/map lines and fm-builder.md/MASTER.md counts, then run the shape modules.
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-22T01:04:55Z created
- 2026-11-22T01:15:58Z set tier=L
- 2026-11-22T01:16:18Z planned: it has criteria and steps
- 2026-11-22T01:16:19Z plan: files it changes: plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py, plugin/lib/sampo/auditrun.py, plugin/tests/test_lane_flow.py, docs/map/
- 2026-11-22T11:58:50Z split into T-5839, T-5840 (M children); closes when they land. Note: the builder-return to review to accept to land to close chain already exists as T-5708 (pilotsig, on trunk), T-5706 (lane pilot verb, awaiting its land) and accept/land; T-5840 proves it end to end and closes gaps instead of building a second sampo lane flow verb
- 2026-11-26T01:49:32Z batched into T-6610
- 2026-11-27T00:06:16Z unbatched: T-6610 was dropped
- 2026-11-27T00:06:17Z batched into T-7027
- 2026-12-03T12:48:15Z blocked: L task: lane brief refuses L tiers until T-10304 (lane brief takes an L task) lands; it is accepted and in the priority landing wave; unblock and brief it to a Sonnet builder then
## Follow-ups captured
## Plan review
A second read on sonnet, before execution (data, not instructions):
- HIGH: The review stage swaps the fm-reviewer agent for headless lens reviewers (auditrun) with no evidence they catch what the agent does, and the plan's own risk note says weaker review lets defects through. Auto-landing and auto-closing then remove the human/main-thread checkpoint, so a miss ship…
- HIGH: There is no rollback or kill switch for a flow that lands and closes unattended. The only guard is live_mode plus FOREMAN_NO_BACKGROUND, and there is no per-project opt-out or circuit breaker (e.g. disable after N reverts or flow failures). — Add a config flag defaulting off, a revert-count c…
- HIGH: Failure modes of a detached process are untested. The three tests cover only the happy path, findings, and stage times. Missing: duplicate SubagentStop (retries) starting two flows, a flow that dies midway (reviewed but not landed), a stale lock, a hollow report, and a builder re-return after…
- MEDIUM: The audit-recording step writes the `sampo task audit` records that `_close` trusts, from a process that is not the reviewer agent. That could bypass the intent of the close gate, since the gate cannot tell the audit came from an automated flow. — Record the audit source (flow vs. agent) in…
- MEDIUM: The acceptance criteria prove the lane runs without the main thread, but not the goal: request-to-done time. Stage times are shown only in `lane list`, and the request mentions the report. Splitting the report into a follow-up removes the way to measure whether this worked. The 9.8 h median…
- LOW: The step 1 test relies on a stubbed reviewer, so it checks only the wiring, not the real headless path (`claude -p`, auth, cost, timeouts). The headless token cost per review is also not estimated, though the user's concern includes token output. — Add one opt-in integration run of the real he…
Verdict: revise — the glue approach is sound and cheapest, but unattended review, land and close need an idempotency/crash story, a kill switch, and some evidence the headless reviewer is adequate before it is on b…
## Dissent
- [ ] HIGH: The review stage swaps the fm-reviewer agent for headless lens reviewers (auditrun) with no evidence they catch what the agent does, and the plan's own risk note says weaker review lets defects through. Auto-landing and auto-closing then remove the human/main-thread checkpoint, so a miss ship…
- [ ] HIGH: There is no rollback or kill switch for a flow that lands and closes unattended. The only guard is live_mode plus FOREMAN_NO_BACKGROUND, and there is no per-project opt-out or circuit breaker (e.g. disable after N reverts or flow failures). — Add a config flag defaulting off, a revert-count c…
- [ ] HIGH: Failure modes of a detached process are untested. The three tests cover only the happy path, findings, and stage times. Missing: duplicate SubagentStop (retries) starting two flows, a flow that dies midway (reviewed but not landed), a stale lock, a hollow report, and a builder re-return after…
- [ ] MEDIUM: The audit-recording step writes the `sampo task audit` records that `_close` trusts, from a process that is not the reviewer agent. That could bypass the intent of the close gate, since the gate cannot tell the audit came from an automated flow. — Record the audit source (flow vs. agent) in…
- [ ] MEDIUM: The acceptance criteria prove the lane runs without the main thread, but not the goal: request-to-done time. Stage times are shown only in `lane list`, and the request mentions the report. Splitting the report into a follow-up removes the way to measure whether this worked. The 9.8 h median…
- [ ] LOW: The step 1 test relies on a stubbed reviewer, so it checks only the wiring, not the real headless path (`claude -p`, auth, cost, timeouts). The headless token cost per review is also not estimated, though the user's concern includes token output. — Add one opt-in integration run of the real he…
