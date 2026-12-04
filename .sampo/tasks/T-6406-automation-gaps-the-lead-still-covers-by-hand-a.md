---
id: T-6406
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-25T13:45:03Z
updated: 2026-11-26T01:51:27Z
asked: verbatim
inferred_deps: [T-5378]
inferred_why: T-5378: named in its request
batched_in: T-6805
---
# Automation gaps the lead still covers by hand: a headless run's lane that ends with work…
## Raw request
> FIX: Automation gaps the lead still covers by hand: a headless run's lane that ends with work uncommitted (T-5378 just now) waits for a hand `lane recover`; a red merge record (T-5036) holds every land until a hand --reset; 345 landed merges wait for a hand `lane verify`. Each becomes a watcher step that fires itself (recover the lane and relaunch, rerun the record's classes and reset a misattributed one, verify niced in batches), with a test per trigger.
> CONTEXT: the user, 2026-11-25: "I have another account who's usage resets Saturday 9 am, also is everything being automated? Etc? Also can we have the ability for multiple sampo sessions to collaborate and work together on features for their own projects and planning/communicating? For example, kith being able to work with you, parlor, and Jarvis to implement features that make those things compatible with kith, stuff like that, dont launch those sessions yet though. And also sampo working with any harness like codex, any API, etc. Every feature, not just a few things"
## Interpretation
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
- 2026-11-25T13:45:03Z created
- 2026-11-25T14:07:39Z found 2026-11-25: sampo run --parallel 2 sat 33 min in a futex wait with no child session after its one line (T-5378, model haiku), log silent; killed and restarted at --parallel 6. The runner needs a stall watchdog (no child + no log line for N min → name where it waits, recover, move on) and a test.
- 2026-11-25T16:22:23Z steer: 2026-11-25 16:19 UTC: 5 of 6 sampo run lanes (T-5085 T-5716 T-5093 T-5094 T-5121) hit the 60-min worker timeout, killed while in their own whole-suite sampo check (fixed by T-6441, a7556a15b), and were kept with uncommitted work; the runner then skips them (task active, lane new can't reuse). The runner itself should resume a kept lane once in the same worktree (claude -p with the lane's recovery text) before a hand recover.
- 2026-11-26T01:51:27Z batched into T-6805
## Follow-ups captured
