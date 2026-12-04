---
id: T-7153
type: FIX
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-27T05:14:34Z
updated: 2026-11-27T06:11:31Z
asked: derived
base: 2c40a09f23130b792e6a6ac037ac4259f1e4986c
base_tree: ad28b490fa434bcffe689045cd9044e58e9cf86f
predict_minutes: 30
predict_attempts: 1
plan0_at: 2026-11-27T05:27:50Z
plan0_scope: []
ptier: normal
ptier_why: claimed M; no files to measure; no diff to measure
verified: strong
review_tree: f28bd5f5630c
reviewed_tip: 7ad1faa5587625b38a4a79b828bb908726887dc8
accepted_tip: 7ad1faa5587625b38a4a79b828bb908726887dc8
accepted_at: 1795759024.9
lane_stop: merged 2026-11-27T06:11:27Z
---
# Orphaned lanes: a lane whose builder died shows 'building' forever and nothing takes it back (18 here, 5 h to 475 h): the queue runner resumes it, the board says stalled
## Raw request
> Orphaned lanes: a lane whose builder died shows 'building' forever and nothing takes it back (18 here, 5 h to 475 h): the queue runner resumes it, the board says stalled
## Interpretation
Reading 1 (chosen): a lane whose builder is gone without returning (no live builder or pilot, no process in it, nothing new for 30 min) is taken back by the queue runner and counted as a recovery, and the board says stalled. Reading 2 (ruled out): only relabel the board; the user asked why lanes sit forever, and a label alone leaves them sitting.
## Assumptions (confidence)
## Acceptance criteria
- [x] an open lane with no process in it, not returned, quiet 30 min is a resume cause counted as a recovery; a live process, a returned builder or recent work is not — verify with `python3 plugin/tests/run.py test_serve -k OrphanResume`
- [x] the board labels such a lane stalled, not building — verify with `python3 plugin/tests/run.py test_board -k stalled`
## Non-goals
## Approach (options → choice → why)
1) A new orphan branch in lanes.resume_cause, reused by serve._kept_lanes and the board (one predicate, lanes.orphaned). likely outcome: the 26 stuck lanes resume within one runner pass, capped by RECOVERIES_MAX. 2) use what exists: lanes stall_min / dormant in sampo lane list. fails if: those only report, nothing acts on them, which is why T-6626 sat for days. 3) do less: board label only. fails if: lanes still never finish. 4) A separate orphan sweeper daemon. fails if: another process to keep alive, and it duplicates the runner's resume path. Choice 1 (85%): one predicate shared by the actor (runner) and the display (board); no new process.
## Risks and rollback
## Execution prompt
## Steps
1. [x] lanes.orphaned + resume_cause's orphan branch, counted as a recovery so a lane that dies again is capped
2. [x] board and smithboard label stalled
## Resume here
## Docs impact
none: no doc lists the board's lane states; the runner's resume causes are documented in resume_cause's docstring
## Verification evidence
- `python3 plugin/tests/run.py test_serve -k OrphanResume` → ✗ exit 1 · Ran 3 tests in 5.9s (1 jobs, 16 at a time; slowest: OrphanResume 1s; cpu 5.3 s) / FAILED (1 classes: test_serve.OrphanResume) (start tree + this task's tests) [ran] [tree 0200b1a63c76] [world c30dcdb9a4] (2026-11-27T05:28:09Z)
- `python3 plugin/tests/run.py test_serve -k OrphanResume` → exit 0 · Ran 3 tests in 2.0s (1 jobs, 16 at a time; slowest: OrphanResume 1s; cpu 1.5 s) / OK [ran] [tree 0200b1a63c76] [world c30dcdb9a4] (2026-11-27T05:28:09Z)
- `python3 plugin/tests/run.py test_board -k stalled` → ✗ exit 1 · Ran 1 tests in 5.7s (1 jobs, 16 at a time; slowest: Collect 0s; cpu 5.2 s) / FAILED (1 classes: test_board.Collect) (start tree + this task's tests) [ran] [tree 0200b1a63c76] [world c30dcdb9a4] (2026-11-27T05:28:18Z)
- `python3 plugin/tests/run.py test_board -k stalled` → exit 0 · Ran 1 tests in 1.3s (1 jobs, 16 at a time; slowest: Collect 0s; cpu 1.1 s) / OK [ran] [tree 0200b1a63c76] [world c30dcdb9a4] (2026-11-27T05:28:18Z)
- (step 1) `python3 plugin/tests/run.py test_serve -k OrphanResume` → exit 0 · Ran 3 tests in 1.7s (1 jobs, 16 at a time; slowest: OrphanResume 1s; cpu 1.4 s) / OK [ran] [tree 0200b1a63c76] [world c30dcdb9a4] (2026-11-27T05:28:26Z)
- (step 2) `python3 plugin/tests/run.py test_board -k stalled` → exit 0 · Ran 1 tests in 1.1s (1 jobs, 16 at a time; slowest: Collect 0s; cpu 1.0 s) / OK [ran] [tree 0200b1a63c76] [world c30dcdb9a4] (2026-11-27T05:28:28Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k OrphanResume` → exit 0 · reused: the same command passed on this tree and world at 2026-11-27T05:28:26Z [ran] [tree 0200b1a63c76] [world c30dcdb9a4] (2026-11-27T05:32:46Z)
- (ac 2) `python3 plugin/tests/run.py test_board -k stalled` → exit 0 · reused: the same command passed on this tree and world at 2026-11-27T05:28:28Z [ran] [tree 0200b1a63c76] [world c30dcdb9a4] (2026-11-27T05:32:46Z)
- (audit intent) `self-review of the full diff against each lens; tests for each not-an-orphan case; the related files' 906 tests run, their 4 red classes red at base too` → T-6626-style lanes (no builder_proc, builder stopped on an andon, nothing running, quiet for hours) are adopted by _kept_lanes with the andon in the resume prompt, and the board shows stalled; Reading 2 (label only) would have left them stuck [tree 0200b1a63c76] (2026-11-27T05:32:46Z)
- (audit edge) `self-review of the full diff against each lens; tests for each not-an-orphan case; the related files' 906 tests run, their 4 red classes red at base too` → live builder_proc, a builder_proc on another host, a pilot holding the lane, any process cwd inside the lane, builder_returned, quiet under 30 min, and an lsof failure (None) each keep a lane out; at RECOVERIES_MAX the lane is blocked with the diagnosis, never looped [tree 0200b1a63c76] (2026-11-27T05:32:46Z)
- (audit edge) `self-review of the full diff against each lens; tests for each not-an-orphan case; the related files' 906 tests run, their 4 red classes red at base too` → an Agent-tool builder that died while its lead session lives keeps builder_proc alive and is not adopted (conservative gap, known) [tree 0200b1a63c76] (2026-11-27T05:32:46Z)
- (audit operator) `self-review of the full diff against each lens; tests for each not-an-orphan case; the related files' 906 tests run, their 4 red classes red at base too` → _cwds runs once per runner pass and only when an open lane needs it; git status runs only for lanes with no live process and no cwd; the board caches its orphan set 60 s and falls back to none on any error [tree 0200b1a63c76] (2026-11-27T05:32:46Z)
- (audit adversary) `self-review of the full diff against each lens; tests for each not-an-orphan case; the related files' 906 tests run, their 4 red classes red at base too` → the only new input in a prompt is the lane's own ANDON.md first line capped at 300 chars, written by the same builder whose work the resumed session continues; no new exec, path or secret handling [tree 0200b1a63c76] (2026-11-27T05:32:46Z)
- (audit maintainer) `self-review of the full diff against each lens; tests for each not-an-orphan case; the related files' 906 tests run, their 4 red classes red at base too` → one orphaned() in lanes.py shared by the runner and the board, ORPHAN_WHY prefix ties the recovery count to the cause; the new state is in LANE_STATES and both colour maps [tree 0200b1a63c76] (2026-11-27T05:32:46Z)
- (audit edge) `fm-reviewer read every changed path; findings fixed test-first` → double recovery count, per-lane rescan on an unread cwd list and the 120 s git wait fixed; OrphanResume green [tree f4e615f18a11] (2026-11-27T05:57:00Z)
- (audit intent) `fm-reviewer against the brief` → Agent-tool builders are a documented gap (the lead sees their return) [tree f4e615f18a11] (2026-11-27T05:57:00Z)
- (audit adversary) `fm-reviewer` → none found [tree f4e615f18a11] (2026-11-27T05:57:00Z)
## Log
- 2026-11-27T05:14:34Z created
- 2026-11-27T05:14:38Z set priority=urgent
- 2026-11-27T05:14:39Z lane: ~/.claude/foreman.lanes/T-7153 on foreman/T-7153
- 2026-11-27T05:27:47Z criterion 1 verify: `python3 plugin/tests/run.py test_lanes -k Orphan` → `python3 plugin/tests/run.py test_serve -k OrphanResume`
- 2026-11-27T05:27:47Z criterion 1 text: an open lane with no process in it, not returned, quiet 30 min is a resume cause; a live process, a returned builder or recent work is not → an open lane with no process in it, not returned, quiet 30 min is a resume cause counted as a recovery; a live process, a returned builder or recent work is not
- 2026-11-27T05:27:50Z focused
- 2026-11-27T05:27:50Z predicted from its closes: 30 min, 1 attempt(s)
- 2026-11-27T05:32:43Z scope: board.py, smithboard.py and board.js carry the new stalled lane state the board shows; serve.py's _kept_lanes adopts orphans; lanes.py holds the orphan test both share
- 2026-11-27T05:32:43Z set priority=urgent
- 2026-11-27T05:32:48Z done
- 2026-11-27T05:32:56Z committed 0210e62fe (1 file)
- 2026-11-27T06:11:27Z merged foreman/T-7153 in merge train
- 2026-11-27T06:11:31Z lane removed: ~/.claude/foreman.lanes/T-7153
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6859 [FEATURE M, done, 3 steps] Throughput watchdog that acts, not files: every 30 min measure idle runner slots, lanes… — lesson: a metric that drops n=0 hides the st…
- T-5960 [PERFORMANCE M, active, 3 steps] Lanes run end to end without the lead: headless builders, the pilot runs review, fix rounds and accept, the lead gets one digest
- T-6387 [FEATURE M, active, 3 steps] Reboot recovery needs no lead: sampo recover finishes every lane itself
- decision 2026-11-25: [revisit: when plugin/lib/sampo/bus.py changes @b58ced158291] T-6238 lease rule: a builder's return drops only builder-made leases (tags scope, edit…
- the similar finished task took 3 steps
## Why not caught
no test asserted that a lane whose builder is gone ever leaves building: resume_cause (T-7110) covered land parks and pilot dead ends only, and the board's state chain fell through to building by default; no outcome check alarmed on a lane untouched for hours
## Lessons
- A state shown by default hides the failure: every lane state needs positive evidence (a live process or a recent write); a lane with none is its own state that the runner acts on
