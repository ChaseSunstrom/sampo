---
id: T-4816
type: PERFORMANCE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-16T16:21:30Z
updated: 2026-11-16T16:59:05Z
base: e1b2ad0579fe23b9ada6decb5837f7cb9be613fe
base_tree: 31adaa891f77b622cfd504149f4093b5c92d5fb3
predict_minutes: 16
predict_attempts: 1
plan0_at: 2026-11-16T16:45:36Z
plan0_scope: []
verified: strong
unproven: [perf-typed]
---
# PERF: builders run tests in the foreground and never end a turn on their own background job (plugin/agents/fm-builder.md, fm-reproducer.md, sampo lane brief): each such stop costs the main session a ~186k-token turn (T-4815: 204 agent-waiting turns, 41M tokens, 2.6% of a week's re-read)
## Raw request
> PERF: builders run tests in the foreground and never end a turn on their own background job (plugin/agents/fm-builder.md, fm-reproducer.md, sampo lane brief): each such stop costs the main session a ~186k-token turn (T-4815: 204 agent-waiting turns, 41M tokens, 2.6% of a week's re-read)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] the builder and reproducer definitions and the lane brief say: tests in the foreground with a timeout under 10 minutes, no turn ended while an own job runs, no sleep to wait — verify with `python3 plugin/tests/run.py test_agents test_lanes`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] edit the two agent files and the brief text; a test that the brief carries the rule; a week later read agent-waiting turns in sampo cost --sessions
## Resume here
## Docs impact
none: the agent definitions are the documentation and the lane brief is built from them
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_agents test_lanes` → exit 0 · Ran 280 tests in 164.4s (149 jobs, 8 at a time; slowest: PostMergeVerify 15s, SelfChangeGate 11s, LaneRecovery.test_a_returned_or_merged_lane_is_never_called_stalled 9s; cpu 107.9 s; waited 158 s of 164 s wall for a slot (96%), 1070 s summed over jobs); 18 more green in the cache / OK [ran] [tree 28ff4114b7c1] [world c30dcdb9a4] (2026-11-16T16:48:40Z)
- (ac 1) `python3 plugin/tests/run.py test_agents test_lanes` → exit 0 · reused: the same command passed on this tree and world at 2026-11-16T16:48:40Z [ran] [tree 28ff4114b7c1] [world c30dcdb9a4] (2026-11-16T16:48:57Z)
- (audit intent) `self: read the two rule texts and the test; the brief's contract is built from fm-builder.md (lanes.contract), so the lane brief carries the rule with no second copy; test_lanes and test_agents pass` → builders and reproducers run their checks in the foreground with a timeout up to 10 minutes, split longer runs, and never end a turn on their own running job or sleep to wait [tree 28ff4114b7c1] (2026-11-16T16:48:57Z)
- (audit adversary) `self: read the two rule texts and the test; the brief's contract is built from fm-builder.md (lanes.contract), so the lane brief carries the rule with no second copy; test_lanes and test_agents pass` → the main thread itself was the source (its messages told builders to background runs): the rule now says to run in the foreground even when a message asks otherwise; a builder can still ignore it, which the cost meter's agent-waiting share will show [tree 28ff4114b7c1] (2026-11-16T16:48:57Z)
- (audit edge) `self: read the two rule texts and the test; the brief's contract is built from fm-builder.md (lanes.contract), so the lane brief carries the rule with no second copy; test_lanes and test_agents pass` → a single module over 10 minutes (test_guard under load) must be split with -k; a foreground run blocks the builder's own turn, which costs nothing since it has no other work [tree 28ff4114b7c1] (2026-11-16T16:48:57Z)
- (audit self) `self: read the two rule texts and the test; the brief's contract is built from fm-builder.md (lanes.contract), so the lane brief carries the rule with no second copy; test_lanes and test_agents pass` → no findings [tree 28ff4114b7c1] (2026-11-16T16:48:57Z)
## Log
- 2026-11-16T16:21:30Z created
- 2026-11-16T16:45:36Z focused
- 2026-11-16T16:45:36Z predicted from its closes: 16 min, 1 attempt(s)
- 2026-11-16T16:59:00Z done
- 2026-11-16T16:59:05Z committed 621de368a (3 files)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-2495 [FIX S, done, 2 steps] Under economy mode the Stop drive offers main-thread prep, never a builder lane — lesson: a drive message is a per-turn cost: when a mode f…
- T-3127 [FEATURE M, done, 3 steps] Self-awareness part 2: turn-end self-checks, one per miss class, that fire with numbers before the user would ask (T-3123) — lesson: A …
- T-4223 [FEATURE M, done, 4 steps] big tiers part D (T-4219): one turn and one report for a big task: the stop hold, sampo big status, numbers — lesson: A lane whose work…
- decision 2026-11-06: Recommendation: none to act on; route to plugin/lib/sampo/ rather than the fm*.py aliases, and drop the aliases when their two releases end (T-2742)…
## Measurements
agent-waiting notices: 2.6% of 8557 main-thread turns over 7 days (sampo cost --sessions, T-4815) before; to re-read a week on
## Lessons
- a subagent that backgrounds its run and ends its turn turns one wait into two main-thread turns: subagents wait in the foreground, and the main thread must not tell them otherwise
## Files touched
- plugin/agents/fm-builder.md
- plugin/agents/fm-reproducer.md
- plugin/tests/test_lanes.py
