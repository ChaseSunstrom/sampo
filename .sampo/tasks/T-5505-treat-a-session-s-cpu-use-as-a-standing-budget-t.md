---
id: T-5505
type: FEATURE
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-22T01:28:33Z
updated: 2026-11-26T01:49:34Z
steer_method_rate: 0.218
batched_in: T-6612
---
# Treat a session's CPU use as a standing budget: the harness and everything it spawns…
## Raw request
> also again, why is there so much shit running that the CPU is at 100% use? I thought the goal was to get it to no more than 10% each session, without sacrafising anything, including making it more performant, cost effective, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- Treat a session's CPU use as a standing budget: the harness and everything it spawns (agents, builds, test runners, watchers, indexers, dev servers, subagents) must average no more than 10% CPU per session. Peaks must be brief and tied to a specific task.
- When CPU is high, investigate now rather than explaining or speculating. Take a snapshot (`top`/`ps` sorted by CPU, per-process and per-core, with parent/child tree), identify the top consumers, and report what each is, who started it, and why it is running.
- Find the root cause of each heavy consumer: runaway or orphaned processes, busy-polling loops, file watchers over huge trees (including `/run/user/1000/fm-children-1000` and its subdirectories), duplicate or stale agent instances, unbounded parallelism, and repeated re-indexing or re-running of the…
- Fix causes at the source, not by throttling symptoms. Replace polling with event-driven waits, cap concurrency to what the work needs, deduplicate redundant processes, exclude irrelevant paths from watchers and indexes, cache results, and shut down processes as soon as their task is done.
- Meeting the 10% target must not sacrifice anything: no loss of correctness, test coverage, features, or output quality. Performance (latency and throughput) and cost (tokens, API spend, compute) must stay the same or improve. Never meet the budget by dropping checks or skipping work.
- Prove each fix with before/after measurements over a comparable window: CPU percent, wall time, and cost where relevant. Confirm the test suite and behavior are unchanged. State results plainly, including any consumer still above budget and why.
- Make the budget self-enforcing. Add a lightweight check that samples session CPU (for example, a cheap periodic or end-of-task sample, not a busy loop) and flags or fails when the 10% average is exceeded, naming the offending process. The check itself must cost almost nothing.
- Apply the budget to every session, not just this one. Record the cause and fix in the project's docs or config (for example, ignore lists, concurrency limits, and the budget itself) so it persists and a regression is caught.
- Only stop or kill processes this session or its harness started. For any other process, such as the user's own apps or system services, report it and ask before touching it. Any change that is destructive, system-wide, or hard to reverse (killing services, changing system settings, deleting caches …
- If the 10% target can't be reached without a real tradeoff, say so with the numbers and options. Don't quietly trade something away.
## Assumptions (confidence)
## Acceptance criteria
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-22T01:28:33Z created
- 2026-11-22T01:39:42Z steer: the user, 2026-11-21: the budget and every performance fix apply to every session and project (kith, parlor, JARVIS), not only Sampo's own repo
- 2026-11-26T01:49:34Z batched into T-6612
## Follow-ups captured
