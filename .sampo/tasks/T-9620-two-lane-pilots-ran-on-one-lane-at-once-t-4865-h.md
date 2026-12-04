---
id: T-9620
type: FIX
tier: S
status: planned
priority: normal
scope: [plugin/lib/sampo/lanepilot.py, plugin/tests/test_lanepilot.py]
depends_on: []
source: discovered
created: 2026-12-01T18:19:43Z
updated: 2026-12-02T09:47:36Z
asked: derived
builder: 2026-12-01T18:26:21Z
builder_model: local
builder_local: jarvis
inferred_deps: [T-4865]
inferred_why: T-4865: named in its request
---
# Two lane pilots ran on one lane at once: T-4865 had sampo.pilotsig's pilot and fm lane pilot --all's pilot for 7+ min, started 35 s apart; take a per-lane pilot lock before the review child spawns
## Raw request
> Two lane pilots ran on one lane at once: T-4865 had sampo.pilotsig's pilot and fm lane pilot --all's pilot for 7+ min, started 35 s apart; take a per-lane pilot lock before the review child spawns
## Interpretation
Reading 1 (chosen): two pilots run one lane at once. The spawn path (pilotsig.spawn, a detached `sampo.pilotsig` child) holds a single-flight claim (pilot_pid), but `fm lane pilot ID` (lanepilot.cmd, then lanepilot.pilot) takes no per-lane lock, and the sweep lock (SWEEP_DIR) covers only `--all`. So a sweep's pilot and a spawned pilot both reach the reviews of the same lane (T-4865: 7+ min, started 35 s apart). Fix: one non-blocking per-lane lock in pilot() before any paid review. Reading 2: the claim (pilotsig.held) lapsed and a tick re-spawned; ruled out as the main cause, because the two processes were both live at once, which a lapsed claim alone does not explain.
## Assumptions (confidence)
## Acceptance criteria
- [ ] two pilots on one lane at once: the second refuses before any review runs, and the first finishes unaffected — verify with `python3 plugin/tests/run.py test_lanepilot -k OnePilotPerLane`
## Non-goals
## Approach (options → choice → why)
Use what exists: the sweep already takes c.lock(..., timeout=0.0) for its own run (lanepilot.cmd, T-6226); the same primitive per lane is the smallest change. Choice 1 (75%): in lanepilot.pilot(), take c.lock(os.path.join(p.dir, pilot-<tid>), timeout=0.0) around the whole run, released at exit; a second process gets done('exception', 'the lane's pilot is running') before any review. Fails if: a crashed holder leaves no lock behind (flock dies with its process) and a lock file in p.dir is only a marker; a sweep that holds SWEEP_DIR and then reaches pilot() takes the lane lock too, which is the intended order. Likely outcome: the second process refuses in milliseconds, one review per lane. Choice 2 (20%): check pilotsig.held(b) under the project lock at pilot() start and stamp pilot_pid to this process. Fails if: it changes the claim semantics T-7014 fixed (a pilot's own pid reads as held), and a claim written before the spawn's pid lands is not seen. Choice 3 (5%): do less: rely on the spawn's single flight and the sweep lock, and log the overlap. Fails if: the overlap is the bug itself. Rejected: 2 and 3.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Failing test OnePilotPerLane in plugin/tests/test_lanepilot.py: hold the lane's pilot lock in one process, call pilot() for the same lane from a second, assert the second returns exception naming the running pilot and that no review (patch the review call and count it) ran  <- CURRENT
2. [ ] In plugin/lib/sampo/lanepilot.py pilot(), take the non-blocking per-lane lock c.lock(os.path.join(p.dir, 'pilot-<tid>'), timeout=0.0), the same form as the sweep's SWEEP_DIR lock around the run (after the gate and before the first paid review); a LockTimeout returns done('exception', ...) with no review and no outcome recorded
3. [ ] Green OnePilotPerLane and the existing pilot tests (test_lanepilot -k Pilot) to confirm the single-pilot path is unchanged
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k OnePilotPerLane` → ✗ exit 1 · run.py: no test matches test_lanepilot with -k OnePilotPerLane [ran] [world c30dcdb9a4] (2026-12-01T18:25:51Z)
## Log
- 2026-12-01T18:19:43Z created
- 2026-12-01T18:26:21Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-9620.builder.md
- 2026-12-01T20:16:51Z seen again 2026-12-01: T-8455 piloted by pilotsig's pilot 2670780 (running a fix round) while a hand 'fm lane pilot T-8455' (2740449) ran Haiku reviewers on the same lane
## Follow-ups captured
