---
id: T-4320
type: FEATURE
tier: XL
status: planned
priority: normal
scope: []
depends_on: [T-5226, T-5227, T-5228, T-5229, T-5230, T-5231]
source: user
created: 2026-11-11T16:55:58Z
updated: 2026-11-26T01:50:48Z
parent: T-4234
inferred_deps: [T-4195, T-4226]
inferred_why: T-4195: named in its request; T-4226: named in its request
big_branch: big/T-4320
big_cut: 8bbc2c773aaad5bc92b7c65a7b1d3967c86ba4cf
batched_in: T-6731
---
# Nothing sits
## Raw request
> Milestone m3 of T-4234 (PROGRAMME 3 Foresight: the user never has to say it): Nothing sits. Outcome: a stalled lane, blocked work, a builder stuck in one call and a wait past 1.5 times its typical length are each noticed and acted on within minutes, on any box (T-3303, T-4226, T-4195)
## Interpretation
a stalled lane, blocked work, a builder stuck in one call and a wait past 1.5 times its typical length are each noticed and acted on within minutes, on any box (T-3303, T-4226, T-4195)
This milestone is part of T-4234's Design: its own full plan (Design, Breakdown, Integration) is written when it starts: sampo big plan T-4320.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a stalled lane, blocked work, a builder stuck in one call and a wait past 1.5 times its typical length are each noticed and acted on within minutes, on any box (T-3303, T-4226, T-4195)
- [ ] a session idle on its builders alone is woken within minutes when a builder lane stalls or a builder call hangs, with the task or agent, the cause and its one recovery, on a box with no display and no systemd timer
- [ ] a blocked task whose last open dependency closes is freed by the next Stop sweep (within ten minutes), not up to an hour later, and an unchanged block keeps the hourly cadence
- [ ] an idle session waiting on a background job is woken once the job runs past 1.5 times its own measured typical time (its command or kind, from the ledger), and the line states elapsed against typical
- [ ] sampo task wait states each still-running evidence run as elapsed against its typical, and past 1.5 times says so with what to do
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write the full plan: sampo big plan T-4320, then sampo big check T-4320  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-11T16:55:58Z created
- 2026-11-18T21:01:57Z slice: T-5044 paused train/land stops before any merge
- 2026-11-18T21:02:19Z slice: T-5045 stuck builder call noticed
- 2026-11-19T05:19:53Z big plan: skeleton written (Design, Breakdown, Integration)
- 2026-11-19T06:12:41Z big expand: wake=T-5226, blocked=T-5227, typical=T-5228, waittyp=T-5229, taskwait=T-5230, stalled=T-5231
- 2026-11-19T06:23:13Z expanded by the milestone planner workflow: wake=T-5226 blocked=T-5227 typical=T-5228 waittyp=T-5229 taskwait=T-5230 stalled=T-5231; cross-milestone file clashes ordered T-4336 first (owns the measure registry), then by milestone number
- 2026-11-26T01:50:48Z batched into T-6731
## Follow-ups captured
## Design
note: finished, nothing Sampo starts can sit unnoticed: each of the four kinds of sitting has a detector that reads state only (no model call, no new process) and a path that reaches the acting session within minutes on any box (no display, no systemd timer, no procfs needed)
decision: the acting party is the session: a finding reaches it through sampo next and the drive line, and a session idle at a Stop is woken by the wait-timer Stop hook (plugin/hooks/wait-timer, asyncRewake, exit 2 with one line); a desktop popup alone is never the act
decision: a stalled lane is already noticed: lanes.stalled (FM_STALL_MIN 15 min, T-1156, plugin/lib/sampo/lanes.py:930), lanes.stop_causes and recovery_line in sampo next (core.py:7578) and in the drive (hooks.py:6508), dormant lanes off the builder cap (lanes._stalled_ids, T-4153); missing is the wake: the drive wait record leaves agents out (hooks.py:6628, not agents: they end), so the timer exits at once when a turn waits on builders alone
decision: blocked work is already reviewed: blocked.review frees closed-dependency and capacity-only blocks and names stale ones (T-3303, done), run by night.tick from the Stop sweep (foresight.py:146, SWEEP_EVERY 600 s) and the hourly timer; blocked.due is hourly only (blocked.py:82), so this milestone makes a closed wait or a new block due at once
decision: a builder stuck in one call is T-5045 (in flight): core.stamp_call, core.stuck_calls(older_than, now), selfcheck.STUCK_CALL_S 12 min, selfcheck.stuck_agent_calls in selfcheck.LIVE; it tells the user (selfcheck.act, notify) and a subagent next call ticks it, but an idle parent session is never woken: that is [wake]
decision: a paused machine stopping train and land before any merge, saying so, is T-5044 (in flight, the slice of T-4195)
decision: a wait past 1.5 times typical is already said for two live jobs: selfcheck.slow_jobs (T-3482: the full gates and the ship test, SLOW_X 1.5, SLOW_OVER_S 60), and T-5034 (in flight) adds selfcheck.typical_s(p, event, now) and jobprog rows with elapsed against typical on the live page; missing: a typical for a waited command or the train, the timer waking on it, and sampo task wait saying it (cli.py:3975 prints seconds so far only)
interface: the drive wait record (hooks._drive_push, gate.json wait_jobs) gains lanes: {task id: lane path} for the builders out at the Stop and typ: {job: seconds} for each waited job with a measured typical; wait_timer reads both
interface: selfcheck.typical_of(p, now, cmd=None, event=None, kind=None) is the median of the last passing runs (a command from check_run results and timed evidence s; an event through typical_s of T-5034; the train from land_train seconds), None under 3 runs; selfcheck.over_typical(elapsed, typ) is True past SLOW_X times typ and SLOW_OVER_S over
decision: no new module for the typical time: it sits beside typical_s and SLOW_X in selfcheck, so there is one ratio and one reader (the timer, sampo task wait and slow_jobs agree), and no new shim, MASTER.md bullet or map line has to land on the module index T-3516 (in flight) is rewriting
decision: each wake or line is said once per lane, call or job (hooks._wait_claim), and a user turn or a later Stop cancels it: never a loop
decision: with no history the current limits hold (JOB_TYPICAL_MIN, LONG_JOB_S): a measured typical only brings a wait deadline earlier
decision: for the wake, a lane whose builder has a call running under STUCK_CALL_S (its call stamp cwd inside the lane) is busy, not stalled, so a long test never wakes the session; T-3337 (captured) still fixes the same misfire in the Stop line and lane recover and is not needed before [wake]
boundary: T-4315 (the steward) hands acting on its stall watch to this milestone (its Design: T-4320 acts on stalls and reads steward_stall.stalled, T-5015 in flight); [stalled] takes it, limited to work in flight (a live session, an active task with a live builder) so a parked task never fires
boundary: T-4321 (Predict, probe, act, score) adds its own asyncRewake Stop hook (ahead-wake) after wait-timer; the two claim different keys, so one Stop may wake once for a lead and once for a stall
note: [wake] edits the running-set block of hooks._drive_push that T-3540 (in flight, audited, waiting to land) moves up the function, so [wake] waits on T-3540
note: the Integration run needs T-5044, T-5045, T-5034 and T-5015 landed (their test modules live in their lanes until then)
note: relied on: T-3303 (done); T-5045, T-5044, T-5034, T-5015 and T-3540 (in flight); T-4532 (captured research) confirms the asyncRewake wake in a live session, which the T-4525 timer already relies on
## Breakdown
[wake] A session idle on its builders is woken when one stalls or hangs
type: FEATURE
tier: M
files: plugin/lib/sampo/hooks.py, plugin/tests/test_wake_builders.py
covers: 1, 2
criterion: a Stop that waits on builder agents (alone or beside jobs) arms the wait-timer; it sleeps to the earliest lane stall (FM_STALL_MIN with no lane change) or call deadline (STUCK_CALL_S), re-reads on waking and arms again until the builders return or its own hook time runs out; a lane past the limit or a hung call wakes the session once (exit 2) with the task or agent, the cause and its one recovery; a lane whose builder has a call running under STUCK_CALL_S, a lane that moved, a call that ended, a returned builder or a user turn stay quiet; no display and no systemd timer needed :: python3 plugin/tests/run.py test_wake_builders
step: tests first in plugin/tests/test_wake_builders.py with a fake lane and call stamp, short limits through the env and DISPLAY unset
step: the drive records the builders out (task id and lane path, from the briefs whose builder is out) as lanes in its wait record; wait_timer arms on them as well as on jobs, re-reads lanes.stalled (fresh briefs, not its cache) and core.stuck_calls at each deadline and says each once through hooks._wait_claim

[blocked] A blocked task is freed within minutes of its last dependency closing
type: FEATURE
tier: S
files: plugin/lib/sampo/blocked.py, plugin/tests/test_blocked_soon.py
covers: 1, 3
criterion: blocked.due is true at once when the ledger since the last review holds a close (task_done, task_done_in, task_drop) of a task that review recorded as an open wait, or a new block (task_block), so the next Stop sweep tick frees a task whose last wait closed; an unchanged block keeps the hourly cadence and asks no model again (no backend in the test) :: python3 plugin/tests/run.py test_blocked_soon
step: tests first in plugin/tests/test_blocked_soon.py; the review records each kept task open waits, and due(p) reads only the ledger tail since the review (no brief load)

[typical] Each command, event and the train has a measured typical time
type: FEATURE
tier: S
files: plugin/lib/sampo/selfcheck.py, plugin/tests/test_typical.py
covers: 4, 5
criterion: selfcheck.typical_of gives the median of the last passing runs of a command (check_run results and timed evidence), an event (typical_s) or the train (land_train seconds), None under 3 runs and never counting a red run; over_typical is True only past SLOW_X times typical and SLOW_OVER_S over; slow_jobs reads the same two and its lines stay as they are :: python3 plugin/tests/run.py test_typical
step: tests first in plugin/tests/test_typical.py over a planted ledger; then typical_of and over_typical beside typical_s, with slow_jobs through them

[waittyp] A waited job wakes the session past 1.5 times its own typical
type: FEATURE
tier: M
files: plugin/lib/sampo/hooks.py, plugin/tests/test_wait_typical.py
after: wake, typical
covers: 1, 4
criterion: the drive records each waited job typical (selfcheck.typical_of by its command, its kind or the train) as typ in its wait record, and the wait-timer wakes once the job is over_typical, the line naming elapsed against typical; with no history JOB_TYPICAL_MIN and LONG_JOB_S hold as before, a typical only brings the deadline earlier, and a turn or a later Stop cancels it :: python3 plugin/tests/run.py test_wait_typical
step: tests first in plugin/tests/test_wait_typical.py; the drive fills typ beside kinds in wait_jobs; the wait_timer deadline is the earlier of job_limit and the over_typical point; wait_wake states elapsed against typical

[taskwait] sampo task wait states elapsed against typical
type: FEATURE
tier: S
files: plugin/lib/sampo/cli.py, plugin/tests/test_task_wait_typical.py
after: typical
covers: 1, 5
criterion: a still-running evidence run prints its elapsed and its command typical from selfcheck.typical_of; once over_typical it adds that it runs past its usual time, with its log and how to stop it; with no history it prints elapsed alone :: python3 plugin/tests/run.py test_task_wait_typical
step: in cli.task_wait the still-running line reads selfcheck.typical_of and over_typical, tests first in plugin/tests/test_task_wait_typical.py

[stalled] Work the steward stall watch names is told with its one action
type: FEATURE
tier: S
files: plugin/lib/sampo/selfcheck.py, plugin/tests/test_stalled_work.py
after: typical
covers: 1
criterion: a self-check stalled_work in selfcheck.CHECKS reads steward_stall.stalled and names each live session and each active task with a live builder gone quiet past its threshold, with its silence against its usual gap and one action (message or stop the agent, sampo lane recover ID, or sampo task block ID with why); a task with no live builder, a task lanes.stalled already names and a closed session are left out, the same row is told once, and with no row it says nothing :: python3 plugin/tests/run.py test_stalled_work
step: tests first in plugin/tests/test_stalled_work.py with a stubbed steward_stall.stalled and planted briefs; then the check on its own CHECKS line (as T-3540 adds its own)
## Integration
criterion: the four kinds of sitting and the steward stall are each noticed and acted on together: the new modules and the in-flight and done ones pass as one run :: python3 plugin/tests/run.py test_wake_builders test_blocked_soon test_typical test_wait_typical test_task_wait_typical test_stalled_work test_stuck_agent_call test_train_paused test_jobprog test_steward_stall test_blocked_review test_lane_stall test_wait_deadline test_selfcheck
covers: 1
## Children
wake → T-5226  A session idle on its builders is woken when one stalls or …  (block 99f6fc1f)
blocked → T-5227  A blocked task is freed within minutes of its last dependen…  (block 4b99d851)
typical → T-5228  Each command, event and the train has a measured typical ti…  (block 4d79ff43)
waittyp → T-5229  A waited job wakes the session past 1.5 times its own typic…  (block b39e3d10)
taskwait → T-5230  sampo task wait states elapsed against typical  (block a662883f)
stalled → T-5231  Work the steward stall watch names is told with its one act…  (block 135e10ba)
