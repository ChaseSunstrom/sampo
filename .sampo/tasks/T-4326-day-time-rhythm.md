---
id: T-4326
type: FEATURE
tier: XL
status: planned
priority: normal
scope: []
depends_on: [T-4324, T-5259, T-5260, T-5261, T-5262, T-5263, T-5264, T-5265, T-5266]
source: user
created: 2026-11-11T16:55:59Z
updated: 2026-11-26T01:50:46Z
parent: T-4235
batched_in: T-6728
---
# Day-time rhythm
## Raw request
> Milestone m4 of T-4235 (PROGRAMME 4 Work shaping: one request is one unit of work, sized and run as such): Day-time rhythm. Outcome: nothing waits for a night run or a far defer date: deferred work is reviewed when its condition changes and the week's requests land in the week
## Interpretation
nothing waits for a night run or a far defer date: deferred work is reviewed when its condition changes and the week's requests land in the week
This milestone is part of T-4235's Design: its own full plan (Design, Breakdown, Integration) is written when it starts: sampo big plan T-4326.
## Assumptions (confidence)
## Acceptance criteria
- [ ] nothing waits for a night run or a far defer date: deferred work is reviewed when its condition changes and the week's requests land in the week
- [ ] a deferral names its condition: a date more than 7 days ahead is refused naming the condition kinds, and closed T-X, usage under N% and match (woken by a matching capture) join date, reset, when PATH changes, installed NAME and exists PATH — verify with `python3 plugin/tests/run.py test_defer_conditions`
- [ ] the hourly tick revives every deferred task whose condition holds (back to planned, or captured without criteria, the condition on its log), and sampo deferred check exits 1 naming each deferred task with a far date, an overdue one or no condition — verify with `python3 plugin/tests/run.py test_defer_review`
- [ ] each deferred task whose condition is only prose gets one read by a local model (what holds it: tasks, usage, an outside event, nothing, superseded), applied only above the bar, its argument taken structurally — verify with `python3 plugin/tests/run.py test_defer_read`
- [ ] the night's heavy jobs start in the next day-time idle stretch once their interval has passed, from the hooks' sweep or the hourly tick, never while the user types, and a simulated daytime-only week runs them once a day — verify with `python3 plugin/tests/run.py test_idle_night`
- [ ] no nightly clock is left: the staged units hold only the hourly tick, an old nightly unit is still removed by uninstall, and the night's help, plan lines and docs name the idle trigger and its catch-up — verify with `python3 plugin/tests/run.py test_night_trigger`
- [ ] sampo measure week-landed gives the share of the user's requests captured in the window that landed within 7 days, and exits 1 under --min — verify with `python3 plugin/tests/run.py test_measure_week`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write the full plan: sampo big plan T-4326, then sampo big check T-4326  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-11T16:55:59Z created
- 2026-11-19T05:16:44Z big plan: skeleton written (Design, Breakdown, Integration)
- 2026-11-19T06:13:15Z big expand: conditions=T-5259, week=T-5260, far=T-5261, idle=T-5262, review=T-5263, read=T-5264, sweep=T-5265, docs=T-5266
- 2026-11-19T06:23:32Z expanded by the milestone planner workflow: conditions=T-5259 week=T-5260 far=T-5261 idle=T-5262 review=T-5263 read=T-5264 sweep=T-5265 docs=T-5266; cross-milestone file clashes ordered T-4336 first (owns the measure registry), then by milestone number
- 2026-11-26T01:50:46Z batched into T-6728
## Follow-ups captured
## Design
decision: m4 of T-4235. Done means no work waits on a clock the user may never be awake for: a deferral names a condition, the hourly tick revives a deferred task when its condition comes, the heavy night jobs run in the next day-time idle stretch with catch-up, and sampo measure week-landed shows the requests of the user landing within 7 days
decision: relied on, done: T-3303 plugin/lib/sampo/blocked.py, the hourly blocked review on night.tick (night.py:479; due, review, record, verdict cache per task and reason, models.decide on the own and loopback backends of the user only): the deferred review copies its shape
decision: relied on, done: T-2656 cli.py _near (cli.py:415), a capture that matches a deferred task wakes it (revisit set to today); T-0450, T-0958, T-1183, T-1802 core.deferral_due (core.py:7151) and until_condition (core.py:7140): date, local minute, when PATH changes, installed NAME, exists PATH; reset parsed in cli.py:1283
decision: relied on, done: T-4200 and T-4201, the concerns ledger orders the queue so the asks of the user go first, and concerns.USER_SOURCES (concerns.py:61: user, intake, steer) names the captures that are the words of the user; T-2356 night.tick runs from the Stop hook sweep (foresight.py:146) and the hourly timer; T-4278 the night waits for a land before each heavy job
decision: relied on, in a lane: T-5005 plugin/lib/sampo/measure.py, sampo measure NAME with the MEASURES registry; week-landed registers there (child week waits on it)
decision: carried here, not copied: T-4127 parts 3 and 4 (heavy work in the next idle stretch, triggers in the hooks) are child idle; T-4126 (no hardwired nightly clock, every surface swept) is children sweep and docs; both close done-in those children at land. T-4127 part 2 (retrain after 20 labels) belongs to the steward (T-4315), part 1 is the capture path of m2
decision: not here: T-3037 (moons night jobs gate on rows waiting) belongs to T-4338; T-3494 (GPU-idle sensor for exam rounds) stays queued and can read idle.stretch once it lands; T-0793 (cloud routines) stays deferred with condition match; T-3604 (full suite when idle) and T-4120 (free builder slots start work) are other meanings of idle
decision: two new modules, not four. Each new sampo module needs its plugin/lib shim (test_rename_aliases) and a MASTER.md bullet (test_docs), and MASTER.md has about 600 bytes left above the 10 KB margin test_map_room keeps (79402 of 90000 bytes, before the T-5005 bullet). So plugin/lib/sampo/deferral.py holds the kinds, the review, the check and the read (as blocked.py holds its review and read), and plugin/lib/sampo/idle.py the stretch; each MASTER.md bullet under 100 bytes, its detail in the docs/map shard (deferral in files-lib-5 beside fmblocked, idle in files-lib-6, the shard with room)
decision: FAR_DAYS breaks seven tests that defer or block to a far date (test_inbox_more:85, test_planning:31, test_genesis:1104 and 3218, test_robustness:109, test_task_ergonomics:124, test_wake_deferred:17, test_blocked_review:126): child far moves each to a near date or a condition, one line each, so its file count is mechanical, not scope
decision: 14 of the 26 deferred tasks with no condition are rune anticipation-gap inputs (rune.py:4123, source genesis-anticipation), closed as done by the next seal (rune.py:4080): HELD_BY names that source, and the review, read and check leave such a task alone; reviving one would queue 14 inputs as work
decision: this machine has the 02:30 foreman-night timer installed: removing it from units alone leaves the clock running, so install removes an installed foreman-night unit of the project and night.liveness (read by sampo doctor) names one as a leftover nightly clock
decision: agents keep this machine loaded most of the day: load alone must not hold the night forever, so once a night is NIGHT_LATE_H overdue the load check is waived (nice 19 and the land wait still apply); the hourly timer catches up at boot, so a stretch counts from the later of the last prompt and the boot, and the night never starts at login
interface: plugin/lib/sampo/deferral.py: KINDS; FAR_DAYS = 7; HELD_BY; parse(root, text, now) -> stored condition or ValueError naming the kinds (a date more than FAR_DAYS ahead included); due(root, cond, now) -> bool for the new kinds closed T-X[,T-Y] (every named task done or dropped, an archived one counts), usage under N (budget.forecast seven_day used below N; an unknown reading is not due), match (never due by itself: a matching capture sets today, T-2656); core.deferral_due delegates these kinds to it
interface: deferral.review_due(p) hourly; deferral.review(p, apply=True) -> {at, revived: [{id, why}], kept, far, overdue, bare}: a revived task goes to planned (or captured with no criteria), log line revived: COND came, ledger task_revived, the record in state deferred_review.json; deferral.check(p) -> the offenders; a task whose source is in HELD_BY is never revived, read or named
interface: sampo deferred review|list|check [--dry-run] (registered in cli.py with a help tier, named in the fmdeferral MASTER.md bullet): check exits 1 naming each deferred task with a date past FAR_DAYS, a due condition the review has not revived, or no condition
interface: deferral.read(p, brief) -> {choice, probability} over HOLDS (tasks, usage, outside, nothing, superseded) via models.decide, own and loopback backends only; arguments structural (T-ids its reason and depends_on name, the percent its reason names or the budget floor); tasks -> closed T-X, usage -> usage under N, outside -> match, nothing -> revive, superseded -> named for a drop, never applied; asked once per (task, reason), at most ASKS a review
interface: plugin/lib/sampo/idle.py: stretch(p, now) -> (bool, why): no user prompt (ledger prompt events, session snapshots) for IDLE_MIN minutes counted from the later of the last prompt and the boot, 1-minute load per core under IDLE_LOAD (waived once the night is NIGHT_LATE_H overdue), no land holding the train lock, not paused, not sensitive; night_due(p, now) from state night_runs.json (start, end, ok), which every sampo night run writes whatever started it, interval NIGHT_EVERY_H; maybe_night(p) spawns sampo night detached at nice 19 with the stored max-usd when both hold, and records it; a run missed for days runs once at the next stretch
interface: sampo measure week-landed [--min PCT] [--window DAYS]: of the capture events whose source is in concerns.USER_SOURCES in the window, captured at least 7 days before its end, the percent with a task_done or task_done_in within 7 days (a done-in close is a task_done_in event, never a task_drop); a MEASURES entry may name its own ledger kinds and unit (minutes or percent)
decision: no child calls a model in a test (models.decide is stubbed) or runs the real night; time is injected (c.clock or a now argument)
decision: file order, so no two children share a file in one wave: MASTER.md conditions, then idle, then review; deferral.py and docs/map/files-lib-5.md conditions, then review, then read; test_defer_conditions.py conditions, then far; cli.py far, then review; night.py idle, then review, then sweep; test_night_trigger.py sweep, then docs; docs/map/files-lib-3.md week, then docs
note: in flight on night.py and test_night.py: T-3265 (its lane stopped on a conflict since 2026-11-08; 61 lines) and T-5038 (a 7-line night candidate); neither rewrites the file, so no child waits on them, and the later one to land rebases
## Breakdown
[conditions] Deferral conditions: closed T-X, usage under N and match
type: FEATURE
tier: M
files: plugin/lib/sampo/deferral.py, plugin/lib/fmdeferral.py, plugin/lib/sampo/core.py, MASTER.md, docs/map/files-lib-5.md, plugin/tests/test_defer_conditions.py
covers: 2
criterion: deferral.parse takes closed T-2, usage under 60 and match beside date, reset, when PATH changes, installed NAME and exists PATH, and refuses a date more than FAR_DAYS ahead with a ValueError naming every kind; deferral.due and core.deferral_due say closed T-2 is due once T-2 is done, dropped or archived, usage under 60 only on a fresh weekly reading below 60 (an unknown one is not due), and match never by itself :: python3 plugin/tests/run.py test_defer_conditions
step: write test_defer_conditions, then deferral.py (KINDS, FAR_DAYS, parse, due) and core.deferral_due delegating the new kinds; the due-deferral hint on the Next line (core.py:7631) offers a condition, not a date
step: add plugin/lib/fmdeferral.py (the shim, as fmblocked.py), a MASTER.md bullet under 100 bytes and the docs/map/files-lib-5.md entry

[far] task defer and task block refuse a far date and name the conditions
type: FEATURE
tier: M
files: plugin/lib/sampo/cli.py, plugin/tests/test_defer_conditions.py, plugin/tests/test_inbox_more.py, plugin/tests/test_planning.py, plugin/tests/test_genesis.py, plugin/tests/test_robustness.py, plugin/tests/test_task_ergonomics.py, plugin/tests/test_wake_deferred.py, plugin/tests/test_blocked_review.py
after: conditions
covers: 2
criterion: sampo task defer ID --until a date 8 days ahead and sampo task block ID WHY --until the same date exit non-zero naming every condition kind and change nothing; a date 7 days ahead and closed T-X, usage under N and match are stored; the seven tests that deferred or blocked to a far date pass on a near date or a condition :: python3 plugin/tests/run.py test_defer_conditions test_inbox_more test_planning test_genesis test_robustness test_task_ergonomics test_wake_deferred test_blocked_review
step: extend test_defer_conditions with the CLI cases, then route the task defer and task block --until parse in cli.py through deferral.parse and rewrite both --until help texts
step: move each far date in the seven tests (one line each: test_inbox_more:85, test_planning:31, test_genesis:1104 and 3218, test_robustness:109, test_task_ergonomics:124, test_wake_deferred:17, test_blocked_review:126) to a near date or a condition that keeps what the test checks

[idle] Heavy background work runs in the next day-time idle stretch
type: FEATURE
tier: M
files: plugin/lib/sampo/idle.py, plugin/lib/fmidle.py, plugin/lib/sampo/night.py, MASTER.md, docs/map/files-lib-6.md, plugin/tests/test_idle_night.py
after: conditions
covers: 5
criterion: with an injected clock, five days of sessions from 09:00 to 17:00 and none at night start the night once a day in a stretch with no prompt for IDLE_MIN minutes; never during typing, under load, while a land holds the train lock or in the first IDLE_MIN minutes after boot; under constant load a night NIGHT_LATE_H overdue still starts at the next prompt-free stretch; two triggers in one stretch start it once, and a run another trigger started counts as the run :: python3 plugin/tests/run.py test_idle_night
step: write test_idle_night, then idle.stretch, night_due and maybe_night with the night_runs.json record (start, end, ok), which cmd_night writes on every run
step: call idle.maybe_night from night.tick, so the hooks sweep and the hourly timer both start a due night detached at nice 19
step: add plugin/lib/fmidle.py, a MASTER.md bullet under 100 bytes and the docs/map/files-lib-6.md entry

[week] The week requests land in the week: sampo measure week-landed
type: FEATURE
tier: M
files: plugin/lib/sampo/measure.py, plugin/tests/test_measure_week.py, docs/map/files-lib-3.md
covers: 7
criterion: on a hand-built ledger, week-landed counts only captures whose source is in concerns.USER_SOURCES and that are at least 7 days old in the window, counts a task_done or a task_done_in within 7 days as landed and a plain drop as not, prints the percent, and exits 1 under --min while accept-to-live still reads minutes :: python3 plugin/tests/run.py test_measure_week
step: write test_measure_week, then let a MEASURES entry name its ledger kinds and unit, and register week-landed reading capture, task_done and task_done_in events
step: name week-landed in the fmmeasure entry of docs/map/files-lib-3.md

[review] The tick revives deferred work when its condition comes
type: FEATURE
tier: M
files: plugin/lib/sampo/deferral.py, plugin/lib/sampo/night.py, plugin/lib/sampo/cli.py, MASTER.md, docs/map/files-lib-5.md, plugin/tests/test_defer_review.py
after: far, idle
covers: 3
criterion: a deferred task whose file changed, whose closed T-X came or that a capture woke is back to planned (captured with no criteria) with revived on its log after one tick, one still waiting stays deferred, a genesis-anticipation input is never revived or named, the review runs once an hour, and sampo deferred check exits 1 naming a far date, an overdue condition and a task with none, and 0 when none is left :: python3 plugin/tests/run.py test_defer_review
step: write test_defer_review, then deferral.review_due, review and check with HELD_BY and the deferred_review.json record
step: register sampo deferred review|list|check in cli.py with a help tier, and name it in the fmdeferral MASTER.md bullet and its docs/map/files-lib-5.md entry
step: run the review from night.tick beside the blocked review, each in its own try

[read] The deferred pile gets real conditions
type: FEATURE
tier: M
files: plugin/lib/sampo/deferral.py, docs/map/files-lib-5.md, plugin/tests/test_defer_read.py
after: review
covers: 4
criterion: with models.decide stubbed, a reason naming T-5 waits on closed T-5, one naming a usage floor of 75% waits on usage under 75, an outside event waits on match, nothing-holds is revived, superseded is only named, an answer under the bar changes nothing, an unchanged reason is asked once, and a genesis-anticipation input is never asked :: python3 plugin/tests/run.py test_defer_read
step: write test_defer_read, then deferral.read with HOLDS and the structural arguments, called from deferral.review for deferred tasks with no condition or a date standing in for one (never one in HELD_BY), at most ASKS a review; the files-lib-5 entry names it

[sweep] No nightly clock is left
type: FEATURE
tier: S
files: plugin/lib/sampo/night.py, plugin/tests/test_night.py, plugin/tests/test_night_trigger.py
after: review, idle
covers: 6
criterion: night.units and write_staged hold only the hourly tick unit and cron line and the plan lines name the idle trigger and its catch-up; install removes an installed foreman-night unit of the project and uninstall still removes one; night.liveness names an installed foreman-night timer as a leftover nightly clock; the night help names the idle trigger, the catch-up and how to change the interval :: python3 plugin/tests/run.py test_night_trigger
step: write test_night_trigger, then drop the 02:30 unit from units and write_staged, remove an old nightly unit in install, keep its name in uninstall, name it in liveness, and update test_night where it asserted the nightly unit
step: rewrite the night docstring and help

[docs] The docs say the night runs in the next idle stretch
type: FEATURE
tier: S
files: README.md, docs/map/ops-3.md, docs/map/ops-4.md, docs/map/files-lib-3.md, plugin/tests/test_night_trigger.py
after: sweep, week, read
covers: 6
criterion: README, docs/map/ops-3.md and the fmnight entry of docs/map/files-lib-3.md no longer say sampo night runs nightly or at 02:30 and name the idle trigger and its catch-up, and docs/map/ops-4.md names the new condition kinds, FAR_DAYS and sampo deferred :: python3 plugin/tests/run.py test_night_trigger
step: extend test_night_trigger with the docs checks, then rewrite the README Runs unattended row and night timers line (README.md:330 and 645), the night lines of ops-3, the waiting-on-the-outside-world line of ops-4 (ops-4.md:72) and the fmnight entry
## Integration
criterion: the rhythm holds as one: conditions parse and far dates are refused, the tick revives what came, the pile is read, an idle stretch starts the night, no nightly unit is staged, the docs say so and the week measure reads it :: python3 plugin/tests/run.py test_defer_conditions test_defer_review test_defer_read test_idle_night test_night_trigger test_measure_week test_night test_blocked_review test_wake_deferred
criterion: on the real state no deferred task waits on a far date, an overdue condition or none :: sampo deferred check
criterion: the week requests land in the week :: sampo measure week-landed --min 80 --window 28
covers: 1
## Children
conditions → T-5259  Deferral conditions: closed T-X, usage under N and match  (block efa376fe)
week → T-5260  The week requests land in the week: sampo measure week-land…  (block 1a17d164)
far → T-5261  task defer and task block refuse a far date and name the co…  (block f5189d55)
idle → T-5262  Heavy background work runs in the next day-time idle stretch  (block 3cd68284)
review → T-5263  The tick revives deferred work when its condition comes  (block 7b3d2f46)
read → T-5264  The deferred pile gets real conditions  (block fc576be0)
sweep → T-5265  No nightly clock is left  (block a33268f4)
docs → T-5266  The docs say the night runs in the next idle stretch  (block 3c013bd7)
