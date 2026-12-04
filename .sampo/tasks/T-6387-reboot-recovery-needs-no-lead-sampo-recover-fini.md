---
id: T-6387
type: FEATURE
tier: M
status: blocked
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-25T12:31:09Z
updated: 2026-11-29T02:34:18Z
asked: derived
builder_model: haiku
base: fcd602ea9df8b00c97b7c3e0f5ec46b6d65fc106
base_tree: 56f26074626b5a89a0a48d934666f20fa7fa297e
predict_minutes: 40
predict_attempts: 1
plan0_at: 2026-11-25T12:35:46Z
plan0_scope: []
pilot_for: 2026-11-27T04:29:25Z
review_tree: 5cdd6a439a73
pilot_tip: 75b4707892d1bada651a1e880f62acc8168676fd
pilot_code: 23c226cd2c60
pilot_ok: [intent:75b4707892d1bada651a1e880f62acc8168676fd, adversary:75b4707892d1bada651a1e880f62acc8168676fd, edge:75b4707892d1bada651a1e880f62acc8168676fd]
resolves: [uncommitted@2026-11-26T23:23:13Z, changes_asked@2026-11-27T03:49:21Z, changes_asked@2026-11-27T04:06:47Z]
pilot_done_at: 2026-11-27T04:35:00Z
pilot_exc_tip: 552e1e8336d5992c482c0fae748d1930ccbdc0b4
pilot_exc_tries: 1
pilot_done_for: 2026-11-27T04:29:25Z
pilot_done_tip: afaab74bab74d5dc2076155cce567778e29d9f3c
pilot_outcome: accepted
pilot_started: 1795752406
deferred_to: T-7131
deferred_tree: 5cdd6a439a73
changes_asked: lane-pilot
changes_asked_tree: 072df9ce6192
lane_stop_tip: 75b4707892d1bada651a1e880f62acc8168676fd
resolve_reported: cap
recoveries: [red_after_merge@2026-11-27T04:19:30Z, run_unfinished@2026-11-27T05:47:03Z]
builder_returned: 2026-11-27T04:29:25Z
returned_tip: afaab74bab74d5dc2076155cce567778e29d9f3c
reviewed_tip: 9eea2e96c50e3285c6363fe354dd233b80d3d4d3
ptier: normal
ptier_why: claimed M; 7 files; 597 changed lines; no linked test for plugin/lib/sampo/lanes.py, plugin/lib/sampo/pilotsig.py, plugin/lib/sampo/recover.py, 1 left out
accepted_tip: 9eea2e96c50e3285c6363fe354dd233b80d3d4d3
accepted_at: 1795754100.0
lane_stop: merged 2026-11-27T04:48:12Z
run_kept: ~/.claude/foreman/.claude/worktrees/agent-a10c855e5702fe39d
resume_why: the lane pilot gave up resolving its park
---
# Reboot recovery needs no lead: sampo recover finishes every lane itself
## Raw request
> Reboot recovery needs no lead: sampo recover finishes every lane itself
## Interpretation
Reading 1 (chosen): after a reboot the lead does nothing by hand: sampo recover itself removes merged lanes, hands commit-no-report lanes and returned lanes to the pilot, and relaunches every stopped builder headless so its return goes to the pilot, not a session. Reading 2 (ruled out): recover only prints a fuller to-do list for the lead; the user's steer 'why is it not automated' rejects any list the lead must work by hand.
## Assumptions (confidence)
## Acceptance criteria
- [ ] sampo recover runs the lane recovery itself: a lane already merged is removed, a lane that ended with a commit and no report goes to the pilot, a returned lane awaiting review starts one detached pilot sweep, and each launch line starts its builder headless (claude -p with the fm-builder agent in the lane's worktree, or lane local for --model local) with no session's Agent call — verify with `python3 plugin/tests/run.py test_recover -k RecoverApplies`
- [ ] sampo pause, drive off and the load gate hold every launch back with a one-line reason, a second recover does nothing, and its report lists one line per lane saying what it did — verify with `python3 plugin/tests/run.py test_recover -k RecoverApplies`
## Non-goals
## Approach (options → choice → why)
1. Apply mode in lanes.recover_all, called by recover.run; headless launch reuses run.py's claude -p session code; likely outcome: zero lead turns after a reboot, small diff. 2. A separate sampo recover --apply flag the lead must remember; fails if: the lead forgets, the same chore stays a hand step. 3. A systemd/cron unit that runs the whole recovery at boot (T-6008); fails if: no session and no user consent for builder spend; kept as T-6008, which calls this path. 4. Do less: only lane rm and pilot hand-off, leave launches to the lead; fails if: launches are the bulk of the chore and each Agent return wakes the lead (T-6385). Choice 1 (80%): uses what exists (recover_all, lanepilot sweep lock, run.py sessions), runs by default, pause/drive/load gate respected.
## Risks and rollback
Blast radius (sampo graph blast): co-changes docs/map/files-lib-4.md, plugin/lib/sampo/cli.py, plugin/lib/sampo/lanes.py, docs/map/files-lib-2.md, docs/map/files-lib-1.md; past FIXes T-5470, T-5472, T-5845.
## Execution prompt
## Steps
1. [x] Red tests in plugin/tests/test_recover.py class RecoverApplies: stub stop_causes with a merged lane, a no_report lane and a launchable lane; assert the rm, the pilot hand-off and one headless launch; paused gives none; a second run gives none
2. [x] lanes.recover_all gains apply mode: merged → the lane rm path; no_report → lanepilot (detached sweep, one at a time via its SWEEP_DIR lock); launch lines → a headless launcher that reuses run.py's claude -p session code, detached, its return read by the pilot, never the lead
3. [x] recover.run calls it after the land restart; sampo recover prints what it did per lane; docs line in MASTER.md's recover row
## Resume here
<!-- auto -->
- 2026-11-27T04:26:52Z step 2/3: lanes.recover_all gains apply mode: merged → the lane rm path; no_report → lanepilot (detached sweep, one at a time via its SWEEP_DIR lock); launch lines → a headless launcher that reuses run.py's claude -p session code, detached, its return read by the pilot, never the lead
- git: worktree-agent-a10c855e5702fe39d; 4 uncommitted: docs/map/files-lib-2.md, plugin/lib/sampo/lanes.py, plugin/lib/sampo/pilotsig.py, plugin/tests/test_recover.py
- touched since last checkpoint: ~/.claude/foreman/.claude/worktrees/agent-a082fa1c34e3a7d38/plugin/tests/test_recover.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/pilotsig.py, plugin/tests/test_recover.py, docs/map/files-lib-2.md
- failures met: failed class: test_recover_cause.cause.test_a_release_needs_a_reason_and_leaves_a_ledger_…; failed class: test_recover_cause.cause; fatal: unable to resolve revision: -a0
## Docs impact
MASTER.md: the fmrecover bullet now says sampo recover finishes the lanes itself via lanes.recover_apply, with no lead (T-6387). docs/map/files-lib-2.md: the fmrecover entry carries the same change. No other doc names the recover row.
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_recover -k RecoverApplies` → ✗ exit 1 · run.py: no test matches test_recover with -k RecoverApplies [ran] [world c30dcdb9a4] (2026-11-25T12:31:24Z)
- (ac 2) `python3 plugin/tests/run.py test_recover -k RecoverApplies` → ✗ exit 1 · run.py: no test matches test_recover with -k RecoverApplies [ran] [world c30dcdb9a4] (2026-11-25T12:31:24Z)
- (ac 1) `python3 plugin/tests/run.py test_recover -k RecoverApplies` → ✗ exit 1 · run.py: no test matches test_recover with -k RecoverApplies [ran] [world c30dcdb9a4] (2026-11-25T12:31:33Z)
- (ac 2) `python3 plugin/tests/run.py test_recover -k RecoverApplies` → ✗ exit 1 · run.py: no test matches test_recover with -k RecoverApplies [ran] [world c30dcdb9a4] (2026-11-25T12:31:33Z)
- (ac 1) `python3 plugin/tests/run.py test_recover -k RecoverApplies` → ✗ exit 1 · run.py: no test matches test_recover with -k RecoverApplies [ran] [world c30dcdb9a4] (2026-11-25T12:31:59Z)
- (ac 2) `python3 plugin/tests/run.py test_recover -k RecoverApplies` → ✗ exit 1 · run.py: no test matches test_recover with -k RecoverApplies [ran] [world c30dcdb9a4] (2026-11-25T12:31:59Z)
- (ac 1) `python3 plugin/tests/run.py test_recover -k RecoverApplies` → ✗ exit 1 · Ran 4 tests in 6.0s (1 jobs, 16 at a time; slowest: RecoverApplies 0s; cpu 5.0 s) / FAILED (1 classes: test_recover.RecoverApplies) [ran] [tree 4f044957fd2f] [world c30dcdb9a4] (2026-11-25T12:37:56Z)
- (ac 2) `python3 plugin/tests/run.py test_recover -k RecoverApplies` → ✗ exit 1 · Ran 4 tests in 6.0s (1 jobs, 16 at a time; slowest: RecoverApplies 0s; cpu 5.0 s) / FAILED (1 classes: test_recover.RecoverApplies) [ran] [tree 4f044957fd2f] [world c30dcdb9a4] (2026-11-25T12:37:56Z)
- (ac 1) `python3 plugin/tests/run.py test_recover -k RecoverApplies` → exit 0 · Ran 4 tests in 1.9s (1 jobs, 16 at a time; slowest: RecoverApplies 0s; cpu 1.5 s) / OK [ran] [tree c4c7630c0f5f] [world c30dcdb9a4] (2026-11-25T12:40:37Z)
- (ac 2) `python3 plugin/tests/run.py test_recover -k RecoverApplies` → exit 0 · Ran 4 tests in 1.9s (1 jobs, 16 at a time; slowest: RecoverApplies 0s; cpu 1.5 s) / OK [ran] [tree c4c7630c0f5f] [world c30dcdb9a4] (2026-11-25T12:40:37Z)
- (step 3) `python3 plugin/tests/run.py test_recover -k RecoverApplies` → exit 0 · Ran 4 tests in 1.9s (1 jobs, 16 at a time; slowest: RecoverApplies 0s; cpu 1.5 s) / OK [ran] [tree c4c7630c0f5f] [world c30dcdb9a4] (2026-11-25T12:40:37Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree c4c7630c0f5f] (2026-11-25T12:44:16Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree f47c5c976fa0] (2026-11-25T21:32:03Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree f47c5c976fa0] (2026-11-26T23:22:44Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree e94d9b8ff95f] (2026-11-26T23:25:29Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 2251862d4509] (2026-11-27T02:17:07Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 288981271e80] (2026-11-27T03:57:58Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 288981271e80] (2026-11-27T03:57:58Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree e3345a5436bd] (2026-11-27T03:59:15Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree e3345a5436bd] (2026-11-27T03:59:15Z)
- (audit intent) `fm audit run (findings deferred to T-7116)` → ok [tree e3345a5436bd] (2026-11-27T03:59:16Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 797821e2040a] (2026-11-27T04:13:38Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 072df9ce6192] (2026-11-27T04:14:55Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 072df9ce6192] (2026-11-27T04:14:55Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 072df9ce6192] (2026-11-27T04:14:56Z)
- (ac 1) `python3 plugin/tests/run.py test_recover -k RecoverApplies` → exit 0 · Ran 17 tests in 5.5s (2 jobs, 16 at a time; slowest: RecoverApplies 1s, RecoverAppliesHeadless 0s; cpu 5.4 s) / OK [ran] [tree 7774f3580226] [world c30dcdb9a4] (2026-11-27T04:26:47Z)
- (ac 2) `python3 plugin/tests/run.py test_recover -k RecoverApplies` → exit 0 · Ran 17 tests in 5.5s (2 jobs, 16 at a time; slowest: RecoverApplies 1s, RecoverAppliesHeadless 0s; cpu 5.4 s) / OK [ran] [tree 7774f3580226] [world c30dcdb9a4] (2026-11-27T04:26:47Z)
- (step 1) `python3 plugin/tests/run.py test_recover -k RecoverApplies` → exit 0 · Ran 17 tests in 5.5s (2 jobs, 16 at a time; slowest: RecoverApplies 1s, RecoverAppliesHeadless 0s; cpu 5.4 s) / OK [ran] [tree 7774f3580226] [world c30dcdb9a4] (2026-11-27T04:26:47Z)
- (ac 1) `python3 plugin/tests/run.py test_recover -k RecoverApplies` → exit 0 · Ran 17 tests in 2.2s (2 jobs, 16 at a time; slowest: RecoverApplies 1s, RecoverAppliesHeadless 0s; cpu 2.1 s) / OK [ran] [tree 8b86a467da09] [world c30dcdb9a4] (2026-11-27T04:27:40Z)
- (ac 2) `python3 plugin/tests/run.py test_recover -k RecoverApplies` → exit 0 · Ran 17 tests in 2.2s (2 jobs, 16 at a time; slowest: RecoverApplies 1s, RecoverAppliesHeadless 0s; cpu 2.1 s) / OK [ran] [tree 8b86a467da09] [world c30dcdb9a4] (2026-11-27T04:27:40Z)
- (step 2) `python3 plugin/tests/run.py test_recover -k RecoverApplies` → exit 0 · Ran 17 tests in 2.2s (2 jobs, 16 at a time; slowest: RecoverApplies 1s, RecoverAppliesHeadless 0s; cpu 2.1 s) / OK [ran] [tree 8b86a467da09] [world c30dcdb9a4] (2026-11-27T04:27:40Z)
- (ac 1) `python3 plugin/tests/run.py test_recover -k RecoverApplies` → exit 0 · Ran 18 tests in 1.7s (2 jobs, 16 at a time; slowest: RecoverApplies 1s, RecoverAppliesHeadless 0s; cpu 1.7 s) / OK [ran] [tree 54147afb7b84] [world c30dcdb9a4] (2026-11-27T04:29:00Z)
- (ac 2) `python3 plugin/tests/run.py test_recover -k RecoverApplies` → exit 0 · Ran 18 tests in 1.7s (2 jobs, 16 at a time; slowest: RecoverApplies 1s, RecoverAppliesHeadless 0s; cpu 1.7 s) / OK [ran] [tree 54147afb7b84] [world c30dcdb9a4] (2026-11-27T04:29:00Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 54147afb7b84] (2026-11-27T04:30:25Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 54147afb7b84] (2026-11-27T04:30:26Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree a177728dc3bc] (2026-11-27T04:33:02Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree a177728dc3bc] (2026-11-27T04:33:02Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 5cdd6a439a73] (2026-11-27T04:34:56Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 5cdd6a439a73] (2026-11-27T04:34:56Z)
- (audit adversary) `fm audit run (findings deferred to T-7131)` → ok [tree 5cdd6a439a73] (2026-11-27T04:34:57Z)
## Log
- 2026-11-25T12:31:09Z created
- 2026-11-25T12:32:06Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6387.builder.md
- 2026-11-25T12:32:35Z live case after it lands: T-5686 (commit, no report) and the ~20 stopped lanes sampo recover listed 2026-11-25 are relaunched by it, not by hand
- 2026-11-25T12:33:27Z steer (user 2026-11-25): 'why do you need to keep doing turns like this, instead of doing everything once … spawning subagents like this … wasteful': recovery is one call with no lead follow-up; builders it starts never come back through a session's Agent tool
- 2026-11-25T12:35:46Z focused
- 2026-11-25T12:35:46Z predicted from its closes: 40 min, 1 attempt(s)
- 2026-11-25T12:35:56Z focused
- 2026-11-25T12:45:38Z lane pilot: changes needed: adversary, edge after 1 fix round (the fix session moved the lane branch (it has no git)); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-25T12:50:23Z security review (automated, 2 HIGH): the headless relaunch lacks fix_argv's confinement -> T-6393; no headless relaunch runs until it lands.
- 2026-11-25T12:53:03Z follow-ups settled: f-46e8a247 x
- 2026-11-25T14:35:02Z lane pilot: reviewed at 566a504b1a2b, changes needed: waiting for the builder's next commit
- 2026-11-25T20:45:51Z lane pilot: reviewed at 1207a5690ed7, changes needed: waiting for the builder's next commit
- 2026-11-25T21:32:22Z lane pilot: reviewed at 09c3086e9300, changes needed: waiting for the builder's next commit
- 2026-11-26T23:26:14Z lane pilot: a headless agent resolved the stopped lane; it returns to the review
- 2026-11-26T23:26:15Z lane pilot: reviewed at 412412b03e08, changes needed: waiting for the builder's next commit
- 2026-11-26T23:46:26Z lane pilot: reviewed at 412412b03e08, changes needed: waiting for the builder's next commit
- 2026-11-27T00:32:02Z lane pilot: reviewed at 412412b03e08, changes needed: waiting for the builder's next commit
- 2026-11-27T01:18:43Z lane pilot: reviewed at 412412b03e08, changes needed: waiting for the builder's next commit
- 2026-11-27T03:55:37Z lane pilot: a headless agent resolved the changes the review asked for; it returns to the review
- 2026-11-27T03:59:18Z lane pilot: changes needed: intent, adversary, edge after 1 fix round (Next: sampo next); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-27T04:09:55Z lane pilot: a headless agent resolved the changes the review asked for; it returns to the review
- 2026-11-27T04:14:57Z lane pilot: changes needed: intent, adversary, edge after 1 fix round (Next: sampo next); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-27T04:15:00Z land: parked: held: not reviewed at this tip: the lane pilot asked for changes (changes_asked); the lane pilot reviews it (sampo lane pilot T-6387), or sampo lane accept T-6387 --audit LENS HOW RESULT
- 2026-11-27T04:17:08Z lane pilot: lane pilot resolve gave up on the changes the review asked for after 2 tries (causes: unknown, unknown): the lane waits for a person
- 2026-11-27T04:19:30Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a082fa1c34e3a7d38 removed, work kept on worktree-agent-a082fa1c34e3a7d38 — recovery 1 of 2: red after merge
- 2026-11-27T04:19:33Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6387.builder.md
- 2026-11-27T04:24:37Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a10c855e5702fe39d: its start point is now this checkout's (was d099baaad); work done in the other is not in this diff
- 2026-11-27T04:24:37Z focused
- 2026-11-27T04:24:42Z focused
- 2026-11-27T04:48:12Z merged worktree-agent-a10c855e5702fe39d in merge train
- 2026-11-27T04:49:24Z land: close refused: T-6387 not finished, nothing ran: 1 thing missing; docs impact missing: --docs "<docs updated | none: why>"; its lane is kept @ 10806ff6081c 9eea2e96c ad79a70d3a95
- 2026-11-27T05:37:32Z land: close refused: T-6387 not finished, nothing ran: 1 thing missing; docs impact missing: --docs "<docs updated | none: why>"; its lane is kept @ 10806ff6081c 9eea2e96c 31b3c9fece16
- 2026-11-27T06:24:42Z blocked: the lane pilot gave up resolving its park (resumed 2 times by the queue runner: no more resumes)
- 2026-11-27T06:24:54Z land: close refused: T-6387 not finished, nothing ran: 1 thing missing; docs impact missing: --docs "<docs updated | none: why>"; its lane is kept @ 10806ff6081c 9eea2e96c 019eb241dec9
- 2026-11-27T07:58:29Z land: close refused: T-6387 not finished, nothing ran: 1 thing missing; docs impact missing: --docs "<docs updated | none: why>"; its lane is kept @ 10806ff6081c 9eea2e96c 0ff814682343
- 2026-11-27T09:19:48Z land: close refused: T-6387 not finished, nothing ran: 1 thing missing; docs impact missing: --docs "<docs updated | none: why>"; its lane is kept @ 10806ff6081c 9eea2e96c 6954aeac344c
- 2026-11-27T12:18:31Z land: close refused: T-6387 not finished, nothing ran: 1 thing missing; docs impact missing: --docs "<docs updated | none: why>"; its lane is kept @ 10806ff6081c 9eea2e96c e4ef49da996b
- 2026-11-27T17:46:31Z land: close refused: T-6387 not finished, nothing ran: 1 thing missing; docs impact missing: --docs "<docs updated | none: why>"; its lane is kept @ 10806ff6081c 9eea2e96c 0f8355a7f083
- 2026-11-28T00:18:13Z land: close refused: T-6387 not finished, nothing ran: 1 thing missing; docs impact missing: --docs "<docs updated | none: why>"; its lane is kept @ 10806ff6081c 9eea2e96c 2d66108e6db0
- 2026-11-28T06:38:41Z land: close refused: T-6387 not finished, nothing ran: 1 thing missing; docs impact missing: --docs "<docs updated | none: why>"; its lane is kept @ 10806ff6081c 9eea2e96c a12788e040d5
- 2026-11-28T13:10:30Z land: close refused: T-6387 not finished, nothing ran: 1 thing missing; docs impact missing: --docs "<docs updated | none: why>"; its lane is kept @ 10806ff6081c 9eea2e96c5 d47c19a5c16c
- 2026-11-28T14:11:17Z land: close refused: T-6387 not finished, nothing ran: 1 thing missing; docs impact missing: --docs "<docs updated | none: why>"; its lane is kept @ 10806ff6081c 9eea2e96c5 33d5ad23c5d6
- 2026-11-28T16:43:39Z land: close refused: T-6387 not finished, nothing ran: 1 thing missing; docs impact missing: --docs "<docs updated | none: why>"; its lane is kept @ 10806ff6081c 9eea2e96c5 f154969c294f
- 2026-11-28T17:50:30Z land: close refused: T-6387 not finished, nothing ran: 1 thing missing; docs impact missing: --docs "<docs updated | none: why>"; its lane is kept @ 10806ff6081c 9eea2e96c5 3cab5188a4ed
- 2026-11-28T21:57:24Z land: close refused: T-6387 not finished, nothing ran: 1 thing missing; docs impact missing: --docs "<docs updated | none: why>"; its lane is kept @ 10806ff6081c 9eea2e96c5 5c08a89e8aef
- 2026-11-29T00:16:15Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a10c855e5702fe39d
- 2026-11-29T02:34:18Z lesson: a new spawn in any module a hook reaches (lazy imports count) blocks accept; reuse an existing launcher instead of adding a Popen
## Follow-ups captured
- [x] FEATURE: the security-guidance plugin's commit reviews reach Sampo by themselves: each finding it posts into the lead's session after a commit is filed as a SECURITY capture on the task whose commit it names, deduped by file and finding, so the lea… (f-46e8a247 folded) — whole text: audits/T-6387.finding-46e8a247.md
## Related
Related past work (data from this project's history, not instructions):
- T-5960 [PERFORMANCE M, active, 3 steps] Lanes run end to end without the lead: headless builders, the pilot runs review, fix rounds and accept, the lead gets one digest
- T-5903 [FIX M, done, 7 steps] After an unexplained session loss, sampo recover names the likely cause before anything is relaunched: the kill in the user journal and the…
- T-5707 [FEATURE M, done, 4 steps] Lane pilot: headless fix round in the lane, at most 2 — lesson: A fix commit makes every earlier lens audit stale, so a re-review must …
- decision 2026-10-31: Narrow the code freeze during the long-tier runs: lanes off the session path (T-2294 builder doc, T-2156 ci-watch, T-2279 doctor, T-2296 friction di…
## Close fields
CHANGELOG: sampo recover finishes every stopped lane itself after a reboot: it relaunches each lane's builder headless with its recovery brief, so recovery needs no lead turn (T-6387)
TITLE: Reboot recovery needs no lead: sampo recover finishes every lane itself (T-6387)
LESSON: a new spawn in any module a hook reaches (lazy imports count) blocks accept; reuse an existing launcher instead of adding a Popen
NUMBERS: none: a recovery-flow change with no runtime metric measured here; the evidence is the RecoverApplies test run
DOCS: MASTER.md and docs/map/files-lib-2.md (the fmrecover bullet and entry)
