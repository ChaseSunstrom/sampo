---
id: T-5488
type: RESEARCH
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-22T00:49:50Z
updated: 2026-11-22T01:05:51Z
base: ec3461a884351ac2212d64cca436fa0abd73b3ce
base_tree: 63671a470ed3c63c22b913a7f06926a8a39a8327
predict_minutes: 3
predict_attempts: 1
plan0_at: 2026-11-22T00:50:04Z
plan0_scope: []
verified: strong
unproven: [research-uncited]
---
# Measure where request-to-done time, tokens and test CPU go, and plan the cuts: fewer runs, more output per token, fewer failures, faster done
## Raw request
> Measure where request-to-done time, tokens and test CPU go, and plan the cuts: fewer runs, more output per token, fewer failures, faster done
## Interpretation
Reading 1 (chosen): the user wants the whole pipeline faster and cheaper (fewer automatic test runs, more done per token, fewer failed attempts, shorter request-to-done), measured from the ledger, run records and transcripts, then the biggest cuts built. Reading 2 (ruled out): only more test CPU tweaks; the message names tokens, failures and request-to-done latency too.
## Assumptions (confidence)
## Acceptance criteria
- [x] a measured breakdown (latency by stage, tokens per agent, test runs by origin, failures by class) and a ranked plan filed as tasks — verify with `test -s ~/.claude/foreman/research/throughput-2026-11-21.md`
## Non-goals
## Approach (options → choice → why)
1) use what exists: read the ledger, run-cache records and subagent transcripts with read-only scripts, rank by measured cost — likely outcome: a grounded plan in one pass. 2) a sampo ideas lens fan-out first — fails if: the lenses never saw the numbers, so they guess at causes and cost tokens. 3) do less: file the user's words as one task and work the queue — fails if: the queue order puts it behind 300 self-made tasks, the very latency complained about. Choice 1 (85%): the numbers decide the order, and each cut is filed and started at once.
## Risks and rollback
## Execution prompt
## Steps
1. [x] measure latency, tokens, queue, guard blocks, cache misses
2. [x] rank the cuts and file them
## Resume here
## Docs impact
research/throughput-2026-11-21.md
## Verification evidence
- (ac 1) `test -s ~/.claude/foreman/research/throughput-2026-11-21.md` → exit 0 · (no output) [ran] [tree b0d3b76d54f7] [world c30dcdb9a4] (2026-11-22T01:05:38Z)
- (step 1) `test -s ~/.claude/foreman/research/throughput-2026-11-21.md` → exit 0 · (no output) [ran] [tree b0d3b76d54f7] [world c30dcdb9a4] (2026-11-22T01:05:38Z)
- (step 2) `test -s ~/.claude/foreman/research/throughput-2026-11-21.md` → exit 0 · (no output) [ran] [tree b0d3b76d54f7] [world c30dcdb9a4] (2026-11-22T01:05:38Z)
- (audit edge) `self: every number in the doc came from a read-only script run this turn over the ledger, run-cache records and transcripts; the docstring hypothesis was measured and refuted (56% either way) rather than filed; each plan item is filed (T-5494 to T-5502) with its measured baseline` → the source split is unreliable (317 of 324 marked user), so the latency by source is read as by urgency instead, and T-5494 fixes the label itself [tree b0d3b76d54f7] (2026-11-22T01:05:38Z)
- (audit intent) `self: every number in the doc came from a read-only script run this turn over the ledger, run-cache records and transcripts; the docstring hypothesis was measured and refuted (56% either way) rather than filed; each plan item is filed (T-5494 to T-5502) with its measured baseline` → covers each thing the user named: fewer runs (T-5499, T-5484, T-5485), output per token (T-5497, T-5498, T-5502), failures (T-5500, T-5479), request to done (T-5494, T-5495, T-5496), and the agent names (T-5501) [tree b0d3b76d54f7] (2026-11-22T01:05:38Z)
## Log
- 2026-11-22T00:49:50Z created
- 2026-11-22T00:50:04Z focused
- 2026-11-22T00:50:04Z predicted from its closes: 3 min, 1 attempt(s)
- 2026-11-22T01:05:40Z affected tests waived: a research note, no code
- 2026-11-22T01:05:44Z done
- 2026-11-22T01:05:51Z committed befcc0447 (1 file)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4788 [FIX M, done, 1 steps] Sampo ship's affected-tests stage stops at a ~880 s deadline: with 208 affected files… — lesson: a fixed limit on work whose size varies cu…
- T-3667 [PERFORMANCE M, done, 3 steps] Profile where a test run's CPU goes by process kind (test bodies in the job process, the… — lesson: Profile CPU by process kind fir…
- T-3867 [FEATURE L, planned, 5 steps] Calling cards for big models too: one Sampo verb (a macro) that does a whole routine…
- decision 2026-11-05: [costly] Parked T-3006 at a one-way, ambiguous step: failing tests with a fake model: the state message, the deliberate trigger, the check-before-ed…
- similar finished tasks took 1–3 steps
## Decision
Recommendation: build in this order: the user's own asks first (T-5494), the event-driven lane (T-5495), builders write close material (T-5496), every agent typed and model-routed (T-5497), the agent rename (T-5501), then briefs that carry code (T-5498), defs as cache units (T-5499), guard blocks as fixes (T-5500), new agent types measured (T-5502). Would change if: a stage breakdown of one week's lanes shows a different stage holding most of the 2 to 5 hours of work time.
## Lessons
- Measure before ranking: the docstring idea looked strong and measured at zero; counting defs as their own units measured at 56% → 35%
## Files touched
- research/throughput-2026-11-21.md
