---
id: T-5894
type: SECURITY
tier: M
status: planned
priority: urgent
scope: []
depends_on: [T-5889]
source: discovered
created: 2026-11-22T16:40:14Z
updated: 2026-11-26T01:49:58Z
asked: derived
batched_in: T-6642
---
# sampo run sessions and draft runs get the headless builder confinement and the T-5889 permission mode: serve._claude_cmd and draft.py spawn claude -p with acceptEdits and no FOREMAN_PILOT_HEADLESS, so under a .claude path (every lane lives in <repo>/.claude/worktrees) they can't edit, and bypass there would be unconfined; this is what lets sampo run drain the queue with no lead turns
## Raw request
> sampo run sessions and draft runs get the headless builder confinement and the T-5889 permission mode: serve._claude_cmd and draft.py spawn claude -p with acceptEdits and no FOREMAN_PILOT_HEADLESS, so under a .claude path (every lane lives in <repo>/.claude/worktrees) they can't edit, and bypass there would be unconfined; this is what lets sampo run drain the queue with no lead turns
## Interpretation
Reading A (chosen): give the sampo run and draft spawns the same two things the lane pilot has: HEADLESS_ENV so Sampo's guard confines the session to its lane as a builder, then pilotsig's permission-mode choice. Reading B (ruled out): switch them to bypass alone; without HEADLESS_ENV the guard does not treat them as confined builders (T-5889 builder's note), so that would be unconfined. Found 2026-11-22 by T-5889's builder.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a sampo run session and a draft run in a lane under a .claude path start with FOREMAN_PILOT_HEADLESS=1 and the pilot's permission mode; one with no lane keeps acceptEdits; the guard refuses their writes outside the lane and into Sampo state — verify with `python3 plugin/tests/run.py test_serve test_draft -k HeadlessMode`
## Non-goals
## Approach (options → choice → why)
1) use what exists: call pilotsig._permission_mode and set core.HEADLESS_ENV in serve._claude_cmd and draft.py's spawn, sharing one helper (fails if: a sampo run session legitimately works outside one lane worktree, e.g. on the main checkout with no lane; then keep acceptEdits there) ; 2) do less: only set HEADLESS_ENV and keep acceptEdits (fails if: every lane is under .claude, so edits still fail and sampo run stays unusable for lanes) ; 3) move the spawn of sampo run sessions into pilotsig._headless itself (fails if: sampo run's session options, budget and stall logic differ too much for one function) -> Choice 1 (85%): one shared helper, both spawns confined then given the mode
## Risks and rollback
## Execution prompt
## Steps
1. [ ] read serve._claude_cmd, draft.py's spawn and pilotsig._permission_mode/_claude_env  <- CURRENT
2. [ ] red tests for both spawns: env marker, mode by lane path, no-lane case, guard refusals in that mode
3. [ ] one shared helper in pilotsig (or core) used by all three spawns
4. [ ] docs line next to T-5889's in docs/map/files-lib-2.md
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-22T16:40:14Z created
- 2026-11-22T16:40:14Z set priority=urgent
- 2026-11-26T01:49:58Z batched into T-6642
## Follow-ups captured
