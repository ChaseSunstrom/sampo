---
id: T-10424
type: FIX
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T15:38:37Z
updated: 2026-12-03T15:39:03Z
asked: derived
---
# Runner sessions: soft deadline before the 60 min cap and a stall watch aware of child processes
## Raw request
> Runner sessions: soft deadline before the 60 min cap and a stall watch aware of child processes
## Interpretation
Reading 1 (chosen): a headless runner session that is still working near the 60 minute cap gets a soft deadline at 75% of the cap, where the pool stops it, commits the lane's WIP, records where it stopped and relaunches it in the same tick; the stall watch counts a live child process (a test run, a slot wait) as activity; changes asked with nothing taking them up get a 15 min deadline. Reading 2 (ruled out): raising the 60 minute cap or the stall limit, because the data shows long runs are mostly hollow turns (284 median turns, 13.3M tokens) and a longer cap only wastes more.
## Assumptions (confidence)
## Acceptance criteria
- [ ] A session past its soft deadline (75% of the cap) is stopped with its lane's WIP committed and a where-it-stopped note, and its task resumes in the same tick; a session with a live child process or slot wait is not stalled — verify with `python3 plugin/tests/run.py test_serve -k SoftDeadlineWrapUp`
- [ ] A task asked for changes that nothing took up for 15 min is picked up; the 30 min quiet limit for an orphaned lane stays — verify with `python3 plugin/tests/run.py test_serve -k AskedNothingTook`
## Non-goals
## Approach (options → choice → why)
Option 1: _watch returns a soft result at 75% of the timeout; the pool commits WIP in the lane, sets resume_why, relaunches at once; stall check also reads the session's child processes. likely outcome: hollow runs end with kept work and the next session starts from a note. Option 2: use-what-exists: reuse resume_why and the existing stalled-resume path (run_stalled then a fresh session from the brief) by only adding the soft result and routing it through that path; likely outcome: smallest change, same tick relaunch comes from the existing pool loop. Option 3: do-less: only lower --stall; fails if a long test run is silent in the transcript, so live work is killed. Option 4: inject a message into the live session via stdin; fails if headless claude -p reads no stdin after start. Choice 2 (70%): extends the existing wait/resume path with a soft result, no new channel.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Failing tests first: SoftDeadlineWrapUp, ChildAwareStall, AskedNothingTook in plugin/tests/test_serve.py  <- CURRENT
2. [ ] serve._watch: a soft-deadline result at 75% of the timeout; a transcript-silent session with a live child process counts as live; the pool commits WIP in the lane, sets resume_why to where it stopped, and relaunches in the same tick
3. [ ] A 15 min deadline for changes_asked with nothing taking it up (lanes.py), ORPHAN_QUIET_S unchanged; run the gates, verify and close
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_serve -k SoftDeadlineWrapUp` → ✗ exit 1 · run.py: no test matches test_serve with -k SoftDeadlineWrapUp [ran] [world c30dcdb9a4] (2026-12-03T15:39:03Z)
- (ac 2) `python3 plugin/tests/run.py test_serve -k AskedNothingTook` → ✗ exit 1 · run.py: no test matches test_serve with -k AskedNothingTook [ran] [world c30dcdb9a4] (2026-12-03T15:39:03Z)
## Log
- 2026-12-03T15:38:37Z created
## Follow-ups captured
