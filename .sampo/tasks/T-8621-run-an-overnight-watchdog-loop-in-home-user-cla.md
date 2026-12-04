---
id: T-8621
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-30T05:53:09Z
updated: 2026-12-04T01:00:17Z
asked: derived
steer_method_rate: 0.218
inferred_deps: [T-8474]
inferred_why: T-8474: named in its request
builder: 2026-12-04T01:00:17Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|4374|1448734
---
# Run an overnight watchdog loop in ~/.claude/foreman while the user sleeps. The…
## Raw request
> Overnight watchdog (user asleep; goal: as much of the queue landed by 8 am CST as possible; never idle, never break things). In ~/.claude/foreman, check, in one or two Bash calls: (1) land: `tail -8 state/projects/foreman-4a056f/land.log` and whether an `fm lane land` process runs; no land running and lanes accepted → `timeout 60 ./plugin/bin/fm lane land --bg --batch 16`; (2) runner: `pgrep -af '[s]ampo run|[f]m run'`; no runner → start it the way ~/.cache/claude-ops/scripts/runner_after.sh does; once T-8474 is on trunk and the live run's log shows it still at 6 lanes, hand it width with `timeout 60 sampo run --parallel 24` (only while run.lock is held: `flock -n state/projects/foreman-4a056f/run.lock true` exits 1); (3) trunk health: last 3 commits, `sampo next` head; a red trunk from a landed merge → fix it in a lane, or revert that merge; (4) disk `df -h /home` (under 9 GB: free lane caches/targets before any train); (5) stuck lanes: lanes parked or 'waiting for the builder's next commit' with no fixer running → launch sampo:fm-fixer agents (worktree isolation, adopt branch foreman/<id>) in one message; (6) no land running and 'left for a hand close' lines since the last land → work them per /sampo:hand-close (several at once: sampo lane land --merged); (7) builders busy, CPU sane. Act on what's broken, then end the turn quietly (one line, no message unless something changed). Respect all standing constraints (no FOREMAN_PILOT_* env, no sampo ask, no kill of land/runner/pilots, trunk frozen during trains, no side closes while a land runs, kith untouched, local models off, never raise the USD 130 daily cap).
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
Reading 1 (chosen): the overnight watchdog tick (plugin/lib/sampo/watchdog.py overnight(), built by T-8186, T-8230, T-8460) already checks disk, starts a land and starts the runner while the user is away; what this capture adds and the code lacks is (a) the land is started wide (`--batch 16`), (b) lanes the last land left for a hand close are named in the tick note, once no land runs, so the lead loads sampo:hand-close, (c) the known gaps its own docstring lists (trunk health) get a note line. Reading 2 (ruled out): rebuild the whole watchdog loop or add a runner-width bump keyed to T-8474 and run.lock; ruled out because the loop exists and is done, and the width bump is a one-night gate on a task still active, which would be dead code by morning.
## Assumptions (confidence)
## Acceptance criteria
- [ ] the watchdog starts the land with --batch 16 — verify with `python3 -m unittest plugin.tests.test_watchdog.Overnight.test_the_land_start_carries_batch_16`
- [ ] with no land running, lanes the land log says were left for a hand close and whose tasks are still open are named in one overnight note that points at sampo:hand-close; done tasks and a running land give no note — verify with `python3 -m unittest plugin.tests.test_watchdog.Overnight.test_hand_close_lanes_are_one_note_when_no_land_runs`
- [ ] the overnight docstring no longer lists the hand-close check as a gap, and the whole watchdog suite stays green — verify with `python3 -m unittest plugin.tests.test_watchdog`
## Non-goals
## Approach (options → choice → why)
Option 1: extend overnight() in watchdog.py with three small pieces: LAND_ARGV adds --batch 16, a model-free hand-close reader over land.log (ids from 'left for a hand close T-N' lines whose task is still open), and a trunk-health line (last commit subject names a revert or the post-merge verify record is red); each is a note line, started at most once per GAP_S like the others; likely outcome: tests stay small, no new process starts beyond the land that already starts. Option 2: use-what-exists: only change the land argv and rely on the existing hooks.py hand-close nudge (it fires on land output lines); likely outcome: the batch width is fixed but a land run by the watchdog detached into land.log never reaches a lead's hook, so hand closes sit unseen overnight. Option 3: do-less: close T-8621 as a duplicate of T-8460; fails if the user wakes to lanes still left for a hand close and a land started at the default 8 lanes per train. Option 4: a new sampo verb `watch` that runs the whole checklist itself; fails if it duplicates the tick (two alarms, two launch gates) and costs a larger change for the same lines. Choice 1 (70%): smallest change that closes the real gap, reuses _start, GAP_S gating and the existing test harness.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write the failing tests first in plugin/tests/test_watchdog.py class Overnight: the batch argv test and the hand-close note tests (open id named, done id skipped, running land silent, one start per GAP_S)  <- CURRENT
2. [ ] In plugin/lib/sampo/watchdog.py add LAND_ARGV with --batch 16 used by the land start, and a hand_closes(p) reader over the tail of the project land.log that returns the still-open ids; add its note line to overnight() after the land check, only when train.landing(p) is false
3. [ ] Update the overnight docstring (the gap list), add a CHANGELOG line, run the whole watchdog suite and sampo check --affected
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 -m unittest plugin.tests.test_watchdog.Overnight.test_the_land_start_carries_batch_16` → ✗ exit 1 · run.py: no test matches test_watchdog.Overnight.test_the_land_start_carries_batch_16 [ran] [world c30dcdb9a4] (2026-12-03T19:12:38Z)
- (ac 2) `python3 -m unittest plugin.tests.test_watchdog.Overnight.test_hand_close_lanes_are_one_note_when_no_land_runs` → ✗ exit 1 · run.py: no test matches test_watchdog.Overnight.test_hand_close_lanes_are_one_note_when_no_land_runs [ran] [world c30dcdb9a4] (2026-12-03T19:12:38Z)
- (ac 1) `python3 -m unittest plugin.tests.test_watchdog.Overnight.test_the_land_start_carries_batch_16` → ✗ exit 1 · run.py: no test matches test_watchdog.Overnight.test_the_land_start_carries_batch_16 [ran] [world c30dcdb9a4] (2026-12-03T19:13:45Z)
- (ac 2) `python3 -m unittest plugin.tests.test_watchdog.Overnight.test_hand_close_lanes_are_one_note_when_no_land_runs` → ✗ exit 1 · run.py: no test matches test_watchdog.Overnight.test_hand_close_lanes_are_one_note_when_no_land_runs [ran] [world c30dcdb9a4] (2026-12-03T19:13:45Z)
- (ac 1) `python3 -m unittest plugin.tests.test_watchdog.Overnight.test_the_land_start_carries_batch_16` → ✗ exit 1 · run.py: no test matches test_watchdog.Overnight.test_the_land_start_carries_batch_16 [ran] [world c30dcdb9a4] (2026-12-03T19:14:41Z)
- (ac 2) `python3 -m unittest plugin.tests.test_watchdog.Overnight.test_hand_close_lanes_are_one_note_when_no_land_runs` → ✗ exit 1 · run.py: no test matches test_watchdog.Overnight.test_hand_close_lanes_are_one_note_when_no_land_runs [ran] [world c30dcdb9a4] (2026-12-03T19:14:41Z)
- (ac 1) `python3 -m unittest plugin.tests.test_watchdog.Overnight.test_the_land_start_carries_batch_16` → ✗ exit 1 · run.py: no test matches test_watchdog.Overnight.test_the_land_start_carries_batch_16 [ran] [world c30dcdb9a4] (2026-12-04T01:00:04Z)
- (ac 2) `python3 -m unittest plugin.tests.test_watchdog.Overnight.test_hand_close_lanes_are_one_note_when_no_land_runs` → ✗ exit 1 · run.py: no test matches test_watchdog.Overnight.test_hand_close_lanes_are_one_note_when_no_land_runs [ran] [world c30dcdb9a4] (2026-12-04T01:00:04Z)
## Log
- 2026-11-30T05:53:09Z created
- 2026-12-03T19:10:51Z set tier=M
- 2026-12-04T01:00:17Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8621.builder.md
## Follow-ups captured
