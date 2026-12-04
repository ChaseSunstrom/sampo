---
id: T-4311
type: FEATURE
tier: XL
status: planned
priority: normal
scope: []
depends_on: [T-4308, T-5197, T-5198, T-5199, T-5200, T-5201, T-5202]
source: user
created: 2026-11-11T16:55:57Z
updated: 2026-11-26T01:50:47Z
parent: T-4232
big_branch: big/T-4311
big_cut: ce7825e6ef0e45d0ac7f477992906fa5c9797beb
batched_in: T-6729
---
# Other machines within a minute
## Raw request
> Milestone m4 of T-4232 (PROGRAMME 1 Fast path: a change takes effect in minutes, at a tenth of the CPU): Other machines within a minute. Outcome: a landed change reaches the other sessions and boxes within a minute of the merge, and a running session picks up new hook code without a restart where the harness allows
## Interpretation
a landed change reaches the other sessions and boxes within a minute of the merge, and a running session picks up new hook code without a restart where the harness allows
This milestone is part of T-4232's Design: its own full plan (Design, Breakdown, Integration) is written when it starts: sampo big plan T-4311.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a landed change reaches the other sessions and boxes within a minute of the merge, and a running session picks up new hook code without a restart where the harness allows
- [ ] for a change between two commits, Sampo names what a running session must do: nothing (picked up at its next call), /reload-plugins, a restart, or a file to Read
- [ ] a merge reaches every live session on this machine within a minute: the land sends one bus note naming the step a reload-, restart- or read-needing change asks for, before it closes any task, and records reach_sessions
- [ ] the mail monitor of a running session runs new plugin code within 30 s of a merge without the harness restarting it, losing or repeating no mail line
- [ ] a merge of the Sampo checkout the plugin runs from pushes the landed head to every registered box, which takes it with its own sampo update and tells its own sessions the same way, and box_live records the seconds since the merge; an unreachable or refusing box is a recorded line, never a failed land
- [ ] sampo measure merge-to-sessions and merge-to-boxes report the medians from reach_sessions and box_live, a refused or unreachable box counting as a miss
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
risk: a box now takes a landed head before the full suite has passed it (T-4308 proves behind); a red head reaches the box until its revert lands, and the next merge pushes that revert. Rollback: sampo update --undo on the box, or sampo conductor remote rm NAME stops the pushes
risk: the box sync of T-3895 stashes local edits on the box; sampo update --from refuses a dirty tree instead, so a box with local edits is a recorded miss until they are committed or dropped
risk: c2 and the T-5004 and T-5007 lanes edit the same fast-forward block of train._run; c2 is cut from the trunk after both land
## Execution prompt
## Steps
1. [ ] write the full plan: sampo big plan T-4311, then sampo big check T-4311  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-11T16:55:57Z created
- 2026-11-19T05:04:24Z big plan: skeleton written (Design, Breakdown, Integration)
- 2026-11-19T06:11:47Z big expand: c1=T-5197, c2=T-5198, c3=T-5199, c6=T-5200, c4=T-5201, c5=T-5202
- 2026-11-19T06:22:57Z expanded by the milestone planner workflow: c1=T-5197 c2=T-5198 c3=T-5199 c6=T-5200 c4=T-5201 c5=T-5202; cross-milestone file clashes ordered T-4336 first (owns the measure registry), then by milestone number
- 2026-11-26T01:50:47Z batched into T-6729
## Follow-ups captured
## Design
note: Done = a train merge reaches every live session on this machine within a minute (hook code at its next call; one bus note for what the harness loads only on /reload-plugins, a restart or a Read), the mail monitor of each session re-execs on the new code, and the same merge reaches every registered box within a minute: the land pushes its head there, the box takes it with its own sampo update and tells its own sessions; each step a ledger event that sampo measure holds to a bound.
note: existing, done: hooks run per event from the plugin root, read in place (plugin/hooks/hook:20-22; a directory marketplace, plugin/lib/sampo/doctor.py:2246-2251), so plugin/lib and hook script changes are live at the next call after the train fast-forward (plugin/lib/sampo/train.py:1359 _fast_forward, called once at train.py:1282 inside train._run, which the land and the single-lane merge at plugin/lib/sampo/lanes.py:3381 both reach)
note: existing, done: T-3851 new skills told to live sessions over the bus (train.py:1947 announce_skills, called only by the land and after the closes at train.py:2243-2247); T-3852 the live page server re-execs on new code within 30 s (plugin/lib/sampo/live.py:941-1006, _code_id); T-4239 the ship_done ledger event (train.py:1536 _ship_end)
note: existing, done: boxes are registered by sampo conductor remote add (name, ssh target, fm path, default REMOTE_FM at plugin/lib/sampo/bus.py:814) and reached over the user ssh (bus.py:833 remotes, bus.py:843 _ssh, BatchMode, ConnectTimeout 5); the list is machine-wide, not per project
note: existing, done, outside the repo: T-3895 keeps the one registered box at the landed tree of this machine, unpushed commits too (the user asked for exactly that): an ops script pushes the landed head to the box as refs/heads/sampo-latest, fast-forwards it there and turns the origin push of the box off; only an ops land runner calls it, so a land from a session or the drive leaves the box behind. c4 and c6 move that into Sampo for every registered box and every merge; the ops sync can retire once box_live shows the box current for a week
note: existing, in flight: T-3881 sampo update in plugin/lib/sampo/update.py (fetch origin, refuse a dirty tree, a branch other than main and a history ahead of or diverged from origin main, fast-forward, migrations, sampo-fast sum check, record and undo, an update ledger event; built, lane dormant). On the T-3895 box (not main, ahead of origin) an update from origin would refuse or find nothing at every merge, so the box path needs c6
note: existing, in flight: T-5005 sampo measure in plugin/lib/sampo/measure.py with its MEASURES registry (one function and one line per measure; the read filters event names); T-5004 records merged_at, the moment of the fast-forward, in the result of train._run; T-5007 rewrites the fast-forward block of train._run (a train onto an integration branch moves it by update-ref and logs no landing) and the land loop where announce_skills is called
note: existing, queued and adopted, not copied: T-3882 the automatic update of an install that follows origin main (on by default, one switch off, a daily check) and the session carry-on (/reload-plugins typed into a tmux session, resume_after_reload); it reads reach.needs below
note: external deps for expand: c2 waits on T-5004 and T-5007 (both edit the fast-forward block of train._run that c2 calls from); c5 waits on T-5005 (measure.py); c6 waits on T-3881 (update.py and its parser)
note: companions: c1 adds plugin/lib/fmreach.py (test_rename_aliases wants an old-path shim per module), one MASTER.md bullet (test_docs wants one per module) and a docs/map entry; T-3516 (parked, triaged REWORK) rewrites every MASTER.md bullet on the trunk it lands on, so c1 does not wait on it
note: reach.code_id is the rule that live._code_id (live.py:944) and train._code_id (train.py:2478) already hold; c1 adds it once for the monitor and leaves those two alone
note: unverified here: the reload table for skill text, agents, commands and output styles comes from Claude Code docs (research/T-3874-recon.md quotes hooks, MCP and LSP at /reload-plugins and monitors at a restart); c1 keeps the table as data, so a correction is one line
interface: reach.needs(root, a, b) -> {"now": [paths], "reload": [paths], "restart": [paths], "read": [paths]} in plugin/lib/sampo/reach.py: what a running session must do for the change between commits a and b; one path-pattern table kept as data in the module
interface: reach.code_id(root) -> the committed plugin tree id (git rev-parse HEAD:plugin), empty outside git: the one check that the code moved
interface: reach.tell(root, a, b) sends one bus note to all live sessions on the machine it runs on when needs(root, a, b) asks a reload, a restart or a Read (new skills named too) and returns the counts; the merge here and the update on a box both call it
interface: reach.after_merge(p, main, base, tip, merged_at): the one guarded call train._run makes right after it fast-forwards the live branch of the Sampo checkout the plugin runs from: tell, announce_skills, the reach_sessions event and (c4) the box fan-out; it never raises into the train
interface: reach.push_boxes(p, head, merged_at) starts one detached fan-out (python3 -m sampo.reach) and returns at once
interface: sampo update --from REF: a box takes a head this machine pushed to it (no fetch, any branch; the T-3881 dirty, diverged, lock, record and undo rules kept)
interface: ledger reach_sessions {sha, seconds (note sent minus the merge), needs (count per bucket), told (live sessions)}, written once per train that moved the live branch
interface: ledger box_live {box (its registered name, never its address), sha (landed), to (the head of the box after), status (updated, current, refused, unreachable), seconds (since the merge), exit}, written to the ledger of this machine: one clock, no skew between machines
interface: measures merge-to-sessions and merge-to-boxes in measure.MEASURES, in minutes, held by sampo measure NAME --max 1
decision: live on this machine is the tree the hooks run from, as T-4308 (M2) leaves it, its last-green fallback included; this milestone adds no second tree
decision: a registered box runs what this machine runs: the landed head, pushed at the merge, its clock starting at the merge (criterion 1, and the T-3895 ask: landed Sampo, even unpushed); an install nobody registered follows origin main through T-3881 and T-3882. The first plan took origin main at the push, which misses criterion 1 by the length of a full-suite ship and is refused on the one real box
decision: push the head, the box takes it: the fan-out pushes the landed head over the user ssh (BatchMode, ConnectTimeout 5) into the Sampo checkout of the box (the folder its registered fm path runs from) as refs/heads/sampo-latest, the ref the T-3895 sync uses, then runs fm update --from sampo-latest --json there; the ssh already grants a shell, so the push adds no trust the box did not give
decision: only a merge that moves the live branch of the Sampo checkout the plugin runs from tells sessions or pushes to boxes: a merge in another project, or a train onto a T-5007 integration branch, changes no running Sampo
decision: one fan-out at a time per project; a merge during a running one marks it to go once more with the then head; boxes run in parallel within one fan-out
decision: an unreachable or refusing box is a box_live line and a miss in the measure, never a failed land; the next merge pushes the then head, so a missed box catches up then
decision: the note goes right after the fast-forward, before any close (closes can take minutes); announce_skills moves there too, so a single-lane merge tells as well
decision: what the harness allows (research/T-3874-recon.md): hook scripts, plugin/lib and skill text apply at the next call; hooks.json, plugin.json, agents, commands and output styles at /reload-plugins; monitors at a restart, except that the mail monitor re-execs its own code; rules load at session start, so the note names the file to Read
decision: the mail monitor (plugin/monitors/monitors.json runs bin/fm bus watch) re-execs at a poll boundary when reach.code_id moves, checked at most every 30 s, carrying its mail cursor (the since timestamp of bus.watch) through the exec in its environment, so no line is lost or printed twice and the bus parser in cli.py gains no flag; FOREMAN_NO_BACKGROUND turns the exec off in tests
decision: non-goal: rebuilding plugin/native/sampo-fast after a merge; a stale binary hands every call to the Python hook at once (plugin/lib/sampo/fastbuild.py:299-328), correct and slower; that cost belongs to T-4312
decision: non-goal: the MCP server process; each tool shells out to a fresh sampo (plugin/lib/sampo/mcp.py:181), only its tool list waits for /reload-plugins
## Breakdown
[c1] What a change needs from a running session
type: FEATURE
tier: S
files: plugin/lib/sampo/reach.py, plugin/lib/fmreach.py, plugin/tests/test_reach_needs.py, docs/map/files-lib-6.md, MASTER.md
covers: 2
criterion: reach.needs sorts a two-commit diff into now, reload, restart and read (hooks.json reload, monitors.json restart, rules read, plugin/lib now, tests and docs in no bucket) and reach.code_id moves only on a committed plugin change :: python3 plugin/tests/run.py test_reach_needs
step: failing tests over a fixture repo with one commit per bucket and one docs-only commit
step: plugin/lib/sampo/reach.py with the path-pattern table, needs() and code_id(); its plugin/lib/fmreach.py shim, its entry in docs/map/files-lib-6.md and one bullet in MASTER.md

[c2] A merge tells the live sessions here within a minute
type: FEATURE
tier: M
files: plugin/lib/sampo/train.py, plugin/lib/sampo/reach.py, plugin/tests/test_reach_land.py
after: c1
covers: 3
criterion: a fixture train merging a hooks.json and a rules change sends one bus note to all naming /reload-plugins and the rules file to Read before its first close runs, a merge of plugin/lib alone sends none, a train in a repo that is not the Sampo checkout the plugin runs from or onto an integration branch sends none, and each train that moved the live branch writes reach_sessions with the seconds since its merge :: python3 plugin/tests/run.py test_reach_land
step: failing test over a fixture land whose stand-in close records when it ran
step: reach.tell and reach.after_merge in reach.py; one guarded call in train._run right after the fast-forward (merged_at from T-5004), and announce_skills moved from the land loop into after_merge

[c3] The mail monitor runs new code without a restart
type: FEATURE
tier: S
files: plugin/lib/sampo/bus.py, plugin/tests/test_bus_watch_reexec.py
after: c1
covers: 4
criterion: bus.watch, given a code id that moves between polls, stops at the poll boundary asking for a re-exec with its mail cursor, and a watch started from that cursor prints each later line once and no earlier one :: python3 plugin/tests/run.py test_bus_watch_reexec
step: failing tests with a patched reach.code_id and a fixture mail file
step: the code-id check at most every 30 s at the poll boundary, the cursor read from the environment the exec set, and os.execv of the same argv (off under FOREMAN_NO_BACKGROUND)

[c6] A box takes a head this machine pushed
type: FEATURE
tier: S
files: plugin/lib/sampo/update.py, plugin/lib/sampo/cli.py, plugin/tests/test_update_from.py
after: c2
covers: 5
criterion: sampo update --from REF --json in a fixture clone fast-forwards the checked-out branch, whatever its name, to REF without fetching origin, writes the update record and event, refuses a dirty tree, a diverged history and a missing REF with one line each and changes nothing, and after a move calls reach.tell for the old head to REF :: python3 plugin/tests/run.py test_update_from
step: failing tests over a fixture clone holding a sampo-latest ref, with a dirty case, a diverged case and a stand-in reach.tell
step: a --from REF source in update.py beside origin main (no fetch, no branch rule; the dirty, diverged, lock, record and undo rules kept), the flag in the update parser in cli.py, and reach.tell after a move

[c4] A merge brings every registered box to its head
type: FEATURE
tier: M
files: plugin/lib/sampo/reach.py, plugin/tests/test_reach_boxes.py
after: c2, c6
covers: 5
criterion: after a fixture merge a stand-in ssh on PATH pushes the head into each registered box clone as sampo-latest and runs its update --from there once per box, box_live records each status, head and seconds since the merge, an unreachable box and a refusal are recorded lines while the train still succeeds, a merge in a repo that is not the Sampo checkout pushes nowhere, and a merge during a running fan-out makes it go once more with the new head :: python3 plugin/tests/run.py test_reach_boxes
step: failing tests with a fixture Sampo checkout, two box clones (one dirty) and an ssh shim on PATH that runs the remote command locally
step: reach.push_boxes (detached through python3 -m sampo.reach, one marker per project with again, boxes in parallel, bus.remotes for the list, the box checkout from its registered fm path) and its call from reach.after_merge

[c5] Two measures hold the minute
type: FEATURE
tier: S
files: plugin/lib/sampo/measure.py, plugin/tests/test_measure_reach.py
after: c2, c4
covers: 6
criterion: sampo measure merge-to-sessions and merge-to-boxes print the windowed medians from seeded reach_sessions and box_live events, exit 1 over --max 1, count a refused or unreachable box as a miss, and exit 1 on an empty window under a bound :: python3 plugin/tests/run.py test_measure_reach
step: failing tests over a seeded ledger
step: two functions and two MEASURES lines, and the event filter of measure.read widened to the two new events
## Integration
criterion: the parts work as one in fixtures: needs, the merge note, the monitor re-exec, the box update from a pushed head, the box fan-out and the two measures :: python3 plugin/tests/run.py test_reach_needs test_reach_land test_bus_watch_reexec test_update_from test_reach_boxes test_measure_reach
criterion: over a week of lands every registered box ran the landed head within a minute of the merge, as a median :: sampo measure merge-to-boxes --max 1 --window 7
criterion: over a week of lands the note reached the live sessions here within a minute of each merge, as a median :: sampo measure merge-to-sessions --max 1 --window 7
covers: 1
## Children
c1 → T-5197  What a change needs from a running session  (block da910180)
c2 → T-5198  A merge tells the live sessions here within a minute  (block 3a4b91c9)
c3 → T-5199  The mail monitor runs new code without a restart  (block 9d5776ff)
c6 → T-5200  A box takes a head this machine pushed  (block ebbdd9eb)
c4 → T-5201  A merge brings every registered box to its head  (block 90b7be66)
c5 → T-5202  Two measures hold the minute  (block dced4a72)
