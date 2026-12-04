---
id: T-8882
type: FIX
tier: M
status: planned
priority: urgent
scope: [plugin/lib/sampo/serve.py, plugin/lib/sampo/lanepilot.py, plugin/tests/test_serve.py]
depends_on: []
source: user
created: 2026-11-30T16:16:45Z
updated: 2026-12-03T06:39:27Z
asked: verbatim
batched_in: T-9032
lane_branch: worktree-agent-a3cdee18c54ccf572
base: dfe59735822638da9781011d03427b4004c86a9d
base_tree: 4459ba1620d30bcc8f1504f3b6bc316edf2e12ca
predict_minutes: 38
predict_attempts: 1
plan0_at: 2026-11-30T21:03:08Z
plan0_scope: [plugin/lib/sampo/serve.py, plugin/lib/sampo/lanepilot.py, plugin/tests/test_serve.py]
base_note: Calibration: this plan states Choice 70% where FIX M closes (457) held on the first finish 92% of the time: 22 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
pilot_for: 2026-11-30T23:54:46Z
review_tree: 286eca6b5037
pilot_tip: 064d5e10116dbe9d9306ba4db67f64dc214fdfa7
pilot_inputs: ef6c77b8ecc526f224548774a4a3ed5c8ae90bd008dfe3f500acf5c44b09e97f
pilot_code: a17b29229de6
pilot_ok: [adversary:8918f4fa765fd5cb9139d6960c76d34060bfcc32]
pilot_reason: the guard refuses .sampo/archive/2026-09/T-0009-can-you-make-it-so-stuff-can-get-done-easier-for.md (state-direct)
pilot_done_at: 2026-12-03T05:34:59Z
pilot_exc_tip: 42b4961dbfe424c6efd05eb927de6f3aecb8d18e
pilot_exc_tries: 1
pilot_exc_code: 689ba8f5e534
pilot_exc_at: 2026-12-03T05:34:59Z
builder_returned: 2026-11-30T23:54:46Z
returned_tip: e2d839cc4513387b05ba45e260a543b570e53506
pilot_done_for: 2026-11-30T23:54:46Z
pilot_done_tip: 42b4961dbfe424c6efd05eb927de6f3aecb8d18e
pilot_outcome: exception
builder: 2026-12-03T06:39:27Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
---
# Dormant lanes: a resumed lane session that commits a fix and stops is never re-reviewed,…
## Raw request
> FIX!: Dormant lanes: a resumed lane session that commits a fix and stops is never re-reviewed, so the lane sits with no owner
> CONTEXT: The user, 2026-11-30: "you've said probably 30x the fixes that are landing are going to solve the throughput problem, but they never do". Measured over 7 days for T-8877: returned lanes that land take a median 1.2 h from builder done to trunk; the land is busy only 39% of the time with a median of 1 lane per train, so the land is not the constraint. 69 of 108 returned lanes have not landed, and most have no owner. Earlier fixes sped up the land, which was already idle.
> CONTEXT: serve.py _set_resume (around line 1803) takes back a parked lane (resume_park); the session fixes the findings, commits, then stops (idle_stop, hooks.py around 8733); nothing reviews or accepts the new head. 14 lanes sit at active with resume_park as their last event (e.g. T-5960, T-6187, T-6309, T-6343); no lane pilot process runs. Lanes left out of a train (T-6620, T-7833, T-8156, T-8214) sit with no re-queue, and changes-asked lanes with no fixer wait. Related, done: T-6982, T-8697, T-7592 (none covers a re-review after a resumed session stops).
> MUST: every returned lane has an owner at all times: after a resumed session's idle_stop with new commits, the pilot re-reviews the new head and accepts it or asks for changes; a left-out lane goes back to triage and the queue; a changes-asked lane with no live fixer gets one.
> DONE-WHEN: a resumed lane that commits and stops is reviewed on the next tick :: python3 plugin/tests/run.py test_serve -k dormant
> DONE-WHEN: a lane left out of a train is re-queued and a changes-asked lane with no fixer gets one :: python3 plugin/tests/run.py test_serve -k ownerless
## Interpretation
Reading 1 (chosen): every returned lane must have an owner at all times. The serve loop finds the lanes nobody holds and gives each its owner by cause: a lane whose resumed session committed after resume_park and then stopped (idle_stop) gets its new head re-reviewed; a lane left out of a train goes back to triage and the land queue; a changes-asked lane with no live fixer gets one. Reading 2 (ruled out): start a lane pilot process per lane. No pilot runs today and a process per lane multiplies daemons; the gap is that nothing in the existing sweep looks at these states, so a daemon would only restate it.
## Assumptions (confidence)
## Acceptance criteria
- [ ] Dormant lanes: a resumed lane session that commits a fix and stops is re-reviewed on the next tick, so it never sits with no owner — verify with `python3 plugin/tests/run.py test_serve -k dormant`
- [ ] every returned lane has an owner: a lane left out of a train is re-queued and a changes-asked lane with no live fixer gets one — verify with `python3 plugin/tests/run.py test_serve -k ownerless`
## Non-goals
## Approach (options → choice → why)
1) use what exists: lanepilot.rereview(p, b, tip, why) already unstamps a head so the next pilot sweep reviews it again; call it from the serve sweep for each dormant lane (last event resume_park, head moved since) — fails if: no pilot process runs to take the unstamped head (none ran on 2026-11-30), so the sweep must start the review itself. 2) do less: only the dormant case — fails if: the left-out lanes (T-6620, T-7833, T-8156, T-8214) and the changes-asked lanes keep waiting, which the MUST line forbids. 3) one owner sweep: classify each returned, unlanded lane by owner (live session, fixer, review, land queue, blocked, ANDON) and act on the owner-less ones by cause, reusing option 1's unstamp plus a direct review start when no pilot runs — likely outcome: all three causes covered in about 120 lines plus tests, and the classifier is importable for T-8885. Choice 3 (70%): the MUST line asks for an owner at all times; options 1 and 2 leave causes uncovered.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanepilot.py, plugin/tests/test_lanepilot_fix.py, plugin/lib/sampo/lanes.py, CHANGELOG.md, plugin/tests/test_parallel.py; past FIXes T-6188, T-6239, T-6399, T-6409, T-6412.
## Execution prompt
## Steps
1. [ ] Red first: test_serve tests dormant (a lane resumed after resume_park commits, then idle_stop: the next tick reviews its new head) and ownerless (a left-out lane returns to triage and the queue; a changes-asked lane with no live fixer gets a fixer); sampo task prove both red
2. [ ] Owner sweep in serve.py: one classifier of returned, unlanded lanes by owner and cause, acting on the owner-less ones (review the moved head even with no pilot process running, re-queue, fixer); the classifier importable for T-8885  <- CURRENT
3. [ ] Green: the two tests, then test_serve and test_lanepilot whole
## Resume here
<!-- auto -->
- 2026-11-30T23:32:16Z step 2/3: Owner sweep in serve.py: one classifier of returned, unlanded lanes by owner and cause, acting on the owner-less ones (review the moved head even with no pilot process running, re-queue, fixer); the classifier importable for T-8885
- git: worktree-agent-a3cdee18c54ccf572; 5 uncommitted: plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/serve.py, plugin/tests/test_lanepilot_fix.py, plugin/tests/test_serve.py, plugin/lib/sampo/headlessbox.py
- touched since last checkpoint: plugin/tests/test_lanepilot_fix.py, plugin/tests/test_serve.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/serve.py
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_serve -k dormant` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: DormantResume 0s; cpu 1.2 s) / OK [ran] [tree 58db41cb929e87c3297b24acf7e208c47dcf423d] [world c30dcdb9a4] (2026-11-30T21:12:02Z)
- (ac 2) `python3 plugin/tests/run.py test_serve -k ownerless` → exit 0 · Ran 3 tests in 1.3s (1 jobs, 16 at a time; slowest: OwnerlessReturn 0s; cpu 1.2 s) / OK [ran] [tree 58db41cb929e87c3297b24acf7e208c47dcf423d] [world c30dcdb9a4] (2026-11-30T21:12:02Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 58db41cb929e] (2026-11-30T21:13:26Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k dormant` → exit 0 · Ran 1 tests in 4.1s (1 jobs, 14 at a time; slowest: DormantResume 1s; cpu 1.7 s) / OK [ran] [tree e2b0979a325c53378be35d5d85e746e49da8f307] [world c30dcdb9a4] (2026-11-30T23:16:33Z)
- (ac 2) `python3 plugin/tests/run.py test_serve -k ownerless` → exit 0 · Ran 6 tests in 5.7s (1 jobs, 14 at a time; slowest: OwnerlessReturn 2s; cpu 2.4 s) / OK [ran] [tree e2b0979a325c53378be35d5d85e746e49da8f307] [world c30dcdb9a4] (2026-11-30T23:16:33Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree e2b0979a325c] (2026-11-30T23:22:28Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 50bb9cafb10e] (2026-11-30T23:35:20Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k dormant` → exit 0 · Ran 1 tests in 7.1s (1 jobs, 14 at a time; slowest: DormantResume 2s; cpu 1.7 s) / OK [ran] [tree 5c018b4068a79e043264aa58c650620cb5159396] [world c30dcdb9a4] (2026-11-30T23:55:15Z)
- (ac 2) `python3 plugin/tests/run.py test_serve -k ownerless` → exit 0 · Ran 6 tests in 12.8s (1 jobs, 14 at a time; slowest: OwnerlessReturn 7s; cpu 2.5 s) / OK [ran] [tree 5c018b4068a79e043264aa58c650620cb5159396] [world c30dcdb9a4] (2026-11-30T23:55:15Z)
## Log
- 2026-11-30T16:16:45Z created
- 2026-11-30T16:28:46Z set scope=['plugin/lib/sampo/serve.py', 'plugin/lib/sampo/lanepilot.py', 'plugin/tests/test_serve.py']
- 2026-11-30T19:45:14Z batched into T-9032
- 2026-11-30T21:03:08Z focused
- 2026-11-30T21:03:08Z predicted from its closes: 38 min, 1 attempt(s)
- 2026-11-30T21:03:35Z focused
- 2026-11-30T21:15:58Z lane pilot: changes needed: intent, edge after 1 fix round (the fix session moved the lane branch (it has no git)); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-30T23:35:21Z lane pilot: tip moved during review (lane was at f7f6bcf7a3fa, now f7f6bcf7a3fa); nothing accepted, rerun the pilot
- 2026-11-30T23:55:25Z lane pilot: the guard refuses .sampo/archive/2026-09/T-0009-can-you-make-it-so-stuff-can-get-done-easier-for.md (state-direct)
- 2026-12-01T00:06:02Z lane pilot: the guard refuses .sampo/archive/2026-09/T-0009-can-you-make-it-so-stuff-can-get-done-easier-for.md (state-direct)
- 2026-12-01T01:30:01Z lane pilot: the guard refuses .sampo/archive/2026-09/T-0009-can-you-make-it-so-stuff-can-get-done-easier-for.md (state-direct)
- 2026-12-01T02:20:57Z lane pilot: the guard refuses .sampo/archive/2026-09/T-0009-can-you-make-it-so-stuff-can-get-done-easier-for.md (state-direct)
- 2026-12-01T03:21:41Z lane pilot: the guard refuses .sampo/archive/2026-09/T-0009-can-you-make-it-so-stuff-can-get-done-easier-for.md (state-direct)
- 2026-12-01T05:10:08Z lane pilot: the guard refuses .sampo/archive/2026-09/T-0009-can-you-make-it-so-stuff-can-get-done-easier-for.md (state-direct)
- 2026-12-01T06:47:00Z lane pilot: the guard refuses .sampo/archive/2026-09/T-0009-can-you-make-it-so-stuff-can-get-done-easier-for.md (state-direct)
- 2026-12-01T09:33:09Z lane pilot: the guard refuses .sampo/archive/2026-09/T-0009-can-you-make-it-so-stuff-can-get-done-easier-for.md (state-direct)
- 2026-12-01T10:14:51Z lane pilot: the guard refuses .sampo/archive/2026-09/T-0009-can-you-make-it-so-stuff-can-get-done-easier-for.md (state-direct)
- 2026-12-01T12:52:00Z lane pilot: the guard refuses .sampo/archive/2026-09/T-0009-can-you-make-it-so-stuff-can-get-done-easier-for.md (state-direct)
- 2026-12-01T16:39:48Z lane pilot: the guard refuses .sampo/archive/2026-09/T-0009-can-you-make-it-so-stuff-can-get-done-easier-for.md (state-direct)
- 2026-12-01T22:54:09Z lane pilot: the guard refuses .sampo/archive/2026-09/T-0009-can-you-make-it-so-stuff-can-get-done-easier-for.md (state-direct)
- 2026-12-02T00:03:47Z lane pilot: the guard refuses .sampo/archive/2026-09/T-0009-can-you-make-it-so-stuff-can-get-done-easier-for.md (state-direct)
- 2026-12-02T00:14:02Z lane pilot: the guard refuses .sampo/archive/2026-09/T-0009-can-you-make-it-so-stuff-can-get-done-easier-for.md (state-direct)
- 2026-12-02T02:33:51Z lane pilot: the guard refuses .sampo/archive/2026-09/T-0009-can-you-make-it-so-stuff-can-get-done-easier-for.md (state-direct)
- 2026-12-02T10:58:37Z lane pilot: the guard refuses .sampo/archive/2026-09/T-0009-can-you-make-it-so-stuff-can-get-done-easier-for.md (state-direct)
- 2026-12-02T17:10:13Z lane pilot: the guard refuses .sampo/archive/2026-09/T-0009-can-you-make-it-so-stuff-can-get-done-easier-for.md (state-direct)
- 2026-12-03T01:30:36Z lane pilot: the guard refuses .sampo/archive/2026-09/T-0009-can-you-make-it-so-stuff-can-get-done-easier-for.md (state-direct)
- 2026-12-03T03:44:48Z lane pilot: the guard refuses .sampo/archive/2026-09/T-0009-can-you-make-it-so-stuff-can-get-done-easier-for.md (state-direct)
- 2026-12-03T05:34:59Z lane pilot: the guard refuses .sampo/archive/2026-09/T-0009-can-you-make-it-so-stuff-can-get-done-easier-for.md (state-direct)
- 2026-12-03T06:36:34Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a3cdee18c54ccf572 (branch worktree-agent-a3cdee18c54ccf572 kept: not merged)
- 2026-12-03T06:39:27Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8882.builder.md
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-9032 [FIX M, active, 24 steps] Pipeline speed batch: runner fills every slot, dead-end and changes-asked lanes resume, pilot fix rounds and andons dec…
- T-8697 [FIX L, active, 3 steps] Returned-and-stuck lanes: record why builders stop, measure the backlog honestly — lesson: A read cap that ends the start search must not…
- T-8885 [FIX M, done, 3 steps] The watchdog's throughput alarm mixes landed and never-landed lanes and names no cause — lesson: A throughput alarm must say which lanes ar…
- decision 2026-11-30: [confidence: 80%] [revisit: after 2026-12-14] Keep the runner's exclusive hold on lane files under 256 KB (serve.py, lanepilot.py, test_serve.py); s…
- the similar finished task took 3 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_baseline_close.py, plugin/tests/test_batch_T6632.py, plugin/tests/test_lanepilot.py, plugin/tests/test_lanepilot_fix.py, plugin/tests/test_s…
## Preflight
Changed in scope since this was planned (2026-11-30): plugin/lib/sampo/serve.py, plugin/tests/test_serve.py; re-ground the plan against them before editing
