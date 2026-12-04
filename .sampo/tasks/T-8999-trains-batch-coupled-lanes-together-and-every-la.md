---
id: T-8999
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-30T18:41:19Z
updated: 2026-12-04T00:57:45Z
asked: verbatim
builder: 2026-12-04T00:57:45Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|4374|1448734
---
# Trains batch coupled lanes together, and every lane writes a heartbeat doctor and…
## Raw request
> FEATURE: Trains batch coupled lanes together, and every lane writes a heartbeat doctor and recover read
> CONTEXT: The user, 2026-11-30: "super research/brainstorm how we can super improve the intelligence/quality of sampo, without increasing cost or reducing efficiency/performance, etc. to be way smarter than frontier models like opus and fable, with local models like [a 27B model on the LAN box], for example". Brainstorm T-8878 (research note brainstorm-20261130-intelligence): 444 ideas in 26 clusters, every cluster grounded in the code. A 27B model beats a frontier model only on narrow, checkable work, through verifiers, selection among samples, test-time compute spent where candidates disagree, and learning from the ledger; these tasks build those levers. Every task holds cost flat or lower and adds nothing to a train's or lane's critical path. Local models stay on shadow lanes and idle work under T-8197's duty cap until shadow parity and speed match.
> CONTEXT: Grounding: foresight.py (about line 475) knows which files change together, but trains batch lanes without it and find joint reds afterwards (T-5806's peel bisects them); kickoff.py _predicted (248); doctor.py (2479) checks heartbeats for run and night only; recover.py (364, 894) and lanepilot.py (2221) find stuck lanes by indirect signs. Missing: (1) lanes whose files co-change go in the same train batch, or the later one waits for the earlier, so a conflict or a joint red is met once; (2) each lane's pilot writes a heartbeat (phase, last progress, pid), doctor names a lane silent for N minutes, and recover takes it up. Related: T-8882 (dormant lanes), T-8883 (runner fill), T-8885.
> MUST: the heartbeat is one small file write per phase change, never a process or poll on a hook path.
> DONE-WHEN: two coupled lanes go in the same train batch :: python3 plugin/tests/run.py test_lane_train -k coupling
> DONE-WHEN: a lane with a stale heartbeat is named by doctor and taken up by recover :: python3 plugin/tests/run.py test_doctor -k lane_heartbeat
## Interpretation
Reading 1 (chosen): two small additions to the lane pipeline. (a) The land's train cut (train.py _land_trains, beside _overlap_split) keeps lanes whose changed files historically co-change (foresight's commit-history pair counts) in the same train batch, or the later one waits for the next train, so a joint red or conflict is met once. (b) Each lane pilot writes one small heartbeat file (phase, last progress time, pid) at every phase change; doctor names a lane whose beat is silent for N minutes and sampo recover takes it up (drops the dead beat and starts the pilot sweep). Reading 2 (ruled out): a builder heartbeat for the T-7008 residual (builder launched but never focused), because T-7008 is done and the request names the lane's pilot, doctor.py's check and recover.py; a polling process or hook-path write is also ruled out by the MUST line.
## Assumptions (confidence)
## Acceptance criteria
- [ ] two coupled lanes (files that co-changed in history) go in the same train batch, and an uncoupled lane stays out of a capped batch it would otherwise fill — verify with `python3 plugin/tests/run.py test_lane_train -k coupling`
- [ ] a lane with a stale heartbeat is named by doctor and taken up by recover; a fresh beat and a finished lane are not named — verify with `python3 plugin/tests/run.py test_doctor -k lane_heartbeat`
- [ ] the lane pilot writes its beat at each phase change with one atomic write and no process, and a failed write never fails the pilot — verify with `python3 plugin/tests/run.py test_lanepilot -k heartbeat`
## Non-goals
## Approach (options → choice → why)
Option 1: pair counts from foresight (_cochange's PAIR_COMMITS/PAIR_MIN/PAIR_SHARE history), exposed as a pure helper foresight.coupled(root, files_a, files_b); train.py gains _couple(main, ready, cut, by) that runs after the express/ordinary sort and before _overlap_split, pulling a ready lane's coupled partners into the cut batch, or deferring the lane whose partner does not fit; heartbeat as one atomic JSON write per phase under the project state dir (lanebeat.py, about 60 lines) called from lanepilot.pilot at gate, review, fix and accept, plus doctor.check_lane_heartbeats and a recover.stale_beats step that recover_apply runs; likely outcome: both DONE-WHEN tests pass, no new process, one file write per phase. Option 2: use-what-exists: reuse lane_overlap (same def or same file) for coupling and the existing stalled()/stopped() signals for silence; likely outcome: overlap is the opposite rule (it splits lanes that touch the same file, T-6102), and stalled() reads file changes of a live builder, not the pilot, so neither names a silent pilot or groups co-changing lanes. Option 3: do-less: only the heartbeat, or only coupling; fails if: the user asked for both and the two DONE-WHEN lines each name one. Option 4: a daemon that polls every lane and a coupling graph kept in a database; fails if: it adds a process and a poll (the MUST line forbids it) and a persistent graph goes stale as the repo moves. Choice 1 (80%): reuses the existing history reader and recover/doctor patterns, adds one file write per phase and nothing on a hook path.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Red tests first: test_lane_train coupling (two lanes whose files co-change in git history train in one batch; an unrelated lane does not join; a pair that does not fit the cap moves together), test_doctor lane_heartbeat (stale beat WARN naming the lane, fresh and finished beats silent), test_lanepilot heartbeat (beat written at each phase, write failure swallowed)  <- CURRENT
2. [ ] Add foresight.coupled(root, files_a, files_b) over the existing pair counts (cached per head), and train._couple(main, ready, cut, by) called in _land_trains before _overlap_split; hub files (lane_overlap._hub) never couple
3. [ ] Add lanebeat.py: beat(p, tid, phase) atomic JSON write {phase, at, pid} under the project state dir, read(p), stale(p, minutes, now); call beat from lanepilot.pilot at gate, review, fix, accept and done; the write is wrapped so it can never raise into the pilot
4. [ ] Add doctor.check_lane_heartbeats (WARN naming each lane silent for N minutes whose pid is dead or whose beat is old; N from FM_LANE_BEAT_MIN, default 30) wired into the doctor run list, and recover.stale_beats used by lanes.recover_apply: it removes the dead beat and starts one pilot sweep (train._start_pilot_sweep)
5. [ ] Run the three named test modules plus test_lane_overlap and test_recover in the foreground, sampo check --affected, update docs/map and CHANGELOG, and close with sampo task finish
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lane_train -k coupling` → ✗ exit 1 · run.py: no test matches test_lane_train with -k coupling [ran] [world c30dcdb9a4] (2026-12-03T19:11:04Z)
- (ac 2) `python3 plugin/tests/run.py test_doctor -k lane_heartbeat` → ✗ exit 1 · run.py: no test matches test_doctor with -k lane_heartbeat [ran] [world c30dcdb9a4] (2026-12-03T19:11:04Z)
- (ac 3) `python3 plugin/tests/run.py test_lanepilot -k heartbeat` → ✗ exit 1 · run.py: no test matches test_lanepilot with -k heartbeat [ran] [world c30dcdb9a4] (2026-12-03T19:11:04Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_train -k coupling` → ✗ exit 1 · run.py: no test matches test_lane_train with -k coupling [ran] [world c30dcdb9a4] (2026-12-04T00:57:23Z)
- (ac 2) `python3 plugin/tests/run.py test_doctor -k lane_heartbeat` → ✗ exit 1 · run.py: no test matches test_doctor with -k lane_heartbeat [ran] [world c30dcdb9a4] (2026-12-04T00:57:23Z)
- (ac 3) `python3 plugin/tests/run.py test_lanepilot -k heartbeat` → ✗ exit 1 · run.py: no test matches test_lanepilot with -k heartbeat [ran] [world c30dcdb9a4] (2026-12-04T00:57:23Z)
## Log
- 2026-11-30T18:41:19Z created
- 2026-12-04T00:57:45Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8999.builder.md
## Follow-ups captured
