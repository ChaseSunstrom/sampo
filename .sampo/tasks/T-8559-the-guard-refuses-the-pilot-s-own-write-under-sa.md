---
id: T-8559
type: FIX
tier: M
status: done
priority: urgent
scope: [plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py]
depends_on: []
source: user
created: 2026-11-30T03:55:35Z
updated: 2026-12-03T23:55:21Z
asked: verbatim
plan_verify: [python3 plugin/tests/run.py test_lanepilot_trigger -k BriefInLane, python3 -m unittest plugin.tests.test_lanepilot_trigger]
planned_by: run-plan
lane_branch: foreman/T-8559
base: 242c2528cc5b5960c0adee4a6706206aaf262a2c
base_tree: 61f446477bf94063c85e852fc447e0bc3701a6b4
predict_minutes: 37
predict_attempts: 1
plan0_at: 2026-12-01T19:30:58Z
plan0_scope: [plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py]
builder_model: haiku
review_tree: 61f446477bf9
changes_asked: a5f982c588630f7e7
changes_asked_at: 2026-12-03T05:21:49Z
changes_asked_tree: 61f446477bf9
ptier: risky
ptier_why: sensitive: plugin/tests/fixtures/harness_guard.py; hook, guard, schema or migration path: plugin/tests/fixtures/harness_guard.py
verified: strong
pilot_tip: 242c2528cc5b5960c0adee4a6706206aaf262a2c
pilot_inputs: ab6d77df6fadf81ec4f608f118ddb23ee895118e7b6c8ea930672fe70a324ff7
pilot_code: cf4e55ae907b
pilot_ok: []
pilot_outcome: exception
pilot_reason: changes needed: intent, adversary, edge after 1 fix round (1 fix round spent); escalated after one builder relaunch, not marked changes_asked: sampo next names it, and a new fix needs its own findings
pilot_exc_tip: 181e6985cf49e328f98917c2a732ef0592b55621
pilot_exc_tries: 2
pilot_exc_code: 5d33f6b018c3
pilot_exc_at: 2026-12-02T00:41:58Z
dead_ask_said: 4aabf751ba620f4fceda6e3431514a4cf36b33b4
pilot_for: 2026-12-01T20:28:00Z
pilot_done_for: 2026-12-01T20:28:00Z
pilot_done_tip: 181e6985cf49e328f98917c2a732ef0592b55621
pilot_done_at: 2026-12-02T00:41:58Z
parked_tip: 242c2528cc5b5960c0adee4a6706206aaf262a2c
parked_for: T-10094
lane: ~/.claude/foreman.lanes/T-8559
lane_born: 2026-12-03T05:12:22Z
lane_started: 2026-12-03T05:12:50Z
lane_stop: refused 2026-12-03T13:45:18Z leased
lane_stop_tip: 8c9200850e13ece8783a7806b66e0dac63d3a0fd
reviewed_tip: 4aabf751ba620f4fceda6e3431514a4cf36b33b4
accepted_tip: 4aabf751ba620f4fceda6e3431514a4cf36b33b4
accepted_at: 1796342121.7
---
# The guard refuses the pilot's own write under .sampo/archive (18 pilot exceptions in two…
## Raw request
> FIX: the guard refuses the pilot's own write under .sampo/archive (18 pilot exceptions in two days, "the guard refuses .sampo/archive/…"): fix the false positive in the guard itself, so Sampo's own archive move is allowed and a user's write elsewhere under .sampo stays refused.
> CONTEXT: the user, 2026-11-29: "How can we make it so fix rounds dont need as much, and everything gets one shot more, etc. and how can we have more builders running? Etc." Ledger since 2026-11-22: 558 lanes landed, 59% in one shot; 605 of 691 pilot fix rounds were followed by another changes request (88%); 835 of 930 fix answers said "no shell, nothing run"; 68 lanes that took 3+ review rounds cost USD 185 in review against USD 43 for 380 one-shot lanes; review spend about USD 187 a day.
> DONE-WHEN: a guard test allows the archive move the pilot makes and still refuses an unrelated .sampo write.
## Interpretation
Reading 1: the brief as written, a guard false positive: the guard refuses the pilot's own write under .sampo/archive, so the guard rule should exempt Sampo's archive move and still refuse an unrelated .sampo write. Reading 2: Reframed 2026-12-01 by the lead: this is no guard false positive. The guard is right to refuse `.sampo/` in a lane. The cause is the fix round's commit: `lanepilot.py` (the `git add -A` before `commit -m "Fix review findings, round N"`, about line 1737) stages everything in the lane's worktree, including `.sampo/` mirror files that changed there. f7f6bcf7a3 (T-8882, lane .claude/worktrees/agent-a3cdee18c54ccf572) committed 2,711 `.sampo` files that way (757 `.sampo/archive` modifications); ece8a62c92 (T-5686, lane agent-a93efccf4aadf3d8c) committed 2,709. `land_holds` then runs `fmguard.check("Write", …)` on every lane file and parks the lane as a pilot exception ("the guard refuses .sampo/archive/… (state-direct)"): the 18 exceptions this task counted. Reading 2 holds: the commit evidence shows the fix round staged the mirror files, and loosening the guard would let a lane write state, which the lead's rule forbids.
## Assumptions (confidence)
## Acceptance criteria
- [x] a fix round in a lane whose .sampo/ changed commits only the fix, none of the mirror, and leaves the worktree clean — verify with `python3 plugin/tests/run.py test_lanepilot -k Mirror`
- [x] land_holds names a lane's mirror files as their own cause, and the pilot's recovery restores them to the merge base — verify with `python3 plugin/tests/run.py test_lanes -k Mirror`
- [x] the guard is unchanged and its tests stay green — verify with `python3 plugin/tests/run.py test_guard_sampo test_guard_state_key`
## Non-goals
never loosen or work around the guard; never touch the main checkout's .sampo/
## Approach (options → choice → why)
1) Loosen the guard (the old choice): wrong, it would let a lane write state. Rejected. fails if: a lane could then write .sampo state, which the guard exists to stop. 2) The fix round never commits the sync mirror: before staging, restore `.sampo/` (and the old `.foreman/` mirror name, `c.MIRRORS`) to the lane's HEAD; stage with a pathspec that excludes them. A lane never changes the mirror: `sync.mirror()` is the main checkout's only (T-0134). fails if: a mirror change is made inside the lane by something other than the fix round (option 4 unresolved). 3) Plus: `land_holds` names a lane that carries mirror files as its own cause ("the lane carries N sync-mirror files; a lane never changes .sampo/"), and the pilot's recovery restores them to the merge base in one commit, so a lane already carrying them recovers without a person. likely outcome: the two known lanes and any future lane carrying mirror files recover without a person. use what exists: the pilot's recovery path already restores merge-base files, so only the land_holds name is new. 4) Find the writer: what changed the mirror inside a lane worktree (a probe: run the fix round's steps on a test lane and diff .sampo). Fix it at its source if it is Sampo's. likely outcome: the writer is found and fixed at its source. fails if: the writer is outside Sampo, in which case option 2 is the only guard. 5) do less: skip options 2 and 4, keep only the land_holds naming in option 3. likely outcome: the 18 exceptions become named but still parked, and the fix round keeps committing mirror files. Choice: 2 + 3 + 4 (70%): 2 and 3 are the must-haves, since they stop the commit and name the cause; 4 finds whether another writer exists. Then clean the two known lanes once their builders are idle: one commit each restoring `.sampo/` to the merge base.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanes.py, plugin/tests/test_lanepilot.py, plugin/lib/sampo/train.py, plugin/lib/sampo/cli.py, plugin/tests/test_lanepilot_fix.py; past FIXes T-5906, T-5907, T-6188, T-6239, T-6332.
## Execution prompt
## Steps
1. [x] failing tests first (test_lanepilot -k Mirror, test_lanes -k Mirror), then the fix round restores and excludes the mirror before staging (lanepilot.py near the "Fix review findings, round" commit)
2. [x] land_holds names mirror files as their own cause; the pilot recovery restores them to the merge base in one commit
3. [x] probe what writes the mirror inside a lane worktree; fix it at its source if it is Sampo's
## Resume here
<!-- auto -->
- 2026-12-03T05:21:10Z steps 3/3 done
- git: foreman/T-8559; 0 uncommitted
- failures met: sed: can't read fmguard.py: no such file or directory
## Docs impact
none: the restore is internal; the CHANGELOG line is the user-facing note
## Verification evidence
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_lanepilot -k Mirror 2>&1 | tail -30` → ✗ exit 1 · Ran 2 tests in 12.1s (1 jobs, 14 at a time; slowest: MirrorInFixCommit 2s; cpu 6.7 s) / FAILED (1 classes: test_lanepilot_fix.MirrorInFixCommit) [ran] [tree 388cbb5a508e] [world c30dcdb9a4] (2026-12-01T19:33:53Z)
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_lanepilot -k Mirror 2>&1 | tail -15` → exit 0 · Ran 2 tests in 3.5s (1 jobs, 14 at a time; slowest: MirrorInFixCommit 2s; cpu 2.1 s) / OK [ran] [tree 85416137a833] [world c30dcdb9a4] (2026-12-01T19:34:11Z)
- (step 1) `timeout 900 python3 plugin/tests/run.py test_lanepilot -k Mirror 2>&1 | tail -15` → exit 0 · Ran 2 tests in 3.5s (1 jobs, 14 at a time; slowest: MirrorInFixCommit 2s; cpu 2.1 s) / OK [ran] [tree 85416137a833] [world c30dcdb9a4] (2026-12-01T19:34:11Z)
- (step 1) `python3 plugin/tests/run.py test_lanepilot -k Mirror` → exit 0 · Ran 2 tests in 3.4s (1 jobs, 14 at a time; slowest: MirrorInFixCommit 2s; cpu 2.0 s) / OK [ran] [tree c0664e1f8b01] [world c30dcdb9a4] (2026-12-01T19:51:50Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k Mirror` → exit 0 · Ran 2 tests in 3.1s (1 jobs, 14 at a time; slowest: MirrorHold 1s; cpu 1.9 s) / OK [ran] [tree c0664e1f8b01] [world c30dcdb9a4] (2026-12-01T19:51:55Z)
- (step 3) `python3 plugin/tests/run.py test_guard_sampo test_guard_state_key` → exit 0 · Ran 0 tests in 16.4s (0 jobs, 14 at a time; slowest: ; cpu 12.2 s); 93 more green in the cache / OK [ran] [tree c0664e1f8b01] [world c30dcdb9a4] (2026-12-01T19:52:13Z)
- (step 3) `python3 ~/.cache/claude-ops/t8559_probe.py ~/.claude/foreman.lanes/T-8559` → exit 0 · lane ~/.claude/foreman.lanes/T-8559 / mirror ~/.claude/foreman [ran] [tree c0664e1f8b01] [world c30dcdb9a4] (2026-12-01T19:53:31Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k Mirror` → exit 0 · Ran 3 tests in 3.4s (1 jobs, 14 at a time; slowest: MirrorHold 2s; cpu 2.1 s) / OK [ran] [tree 1d386985f706] [world c30dcdb9a4] (2026-12-01T19:58:32Z)
- `python3 plugin/tests/run.py test_lanepilot -k Mirror` → ✗ exit 1 · Ran 2 tests in 11.8s (1 jobs, 14 at a time; slowest: MirrorInFixCommit 1s; cpu 7.6 s) / FAILED (1 classes: test_lanepilot_fix.MirrorInFixCommit) (start tree + this task's tests) [ran] [tree 1d386985f706] [world c30dcdb9a4] (2026-12-01T20:26:26Z)
- `python3 plugin/tests/run.py test_lanepilot -k Mirror` → exit 0 · Ran 2 tests in 3.0s (1 jobs, 14 at a time; slowest: MirrorInFixCommit 1s; cpu 2.0 s) / OK [ran] [tree 1d386985f706] [world c30dcdb9a4] (2026-12-01T20:26:26Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k Mirror` → exit 0 · reused: the same command passed on this tree and world at 2026-12-01T20:26:26Z [ran] [tree 1d386985f706] [world c30dcdb9a4] (2026-12-01T20:27:05Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k Mirror` → exit 0 · reused: the same command passed on this tree and world at 2026-12-01T19:58:32Z [ran] [tree 1d386985f706] [world c30dcdb9a4] (2026-12-01T20:27:05Z)
- (ac 3) `python3 plugin/tests/run.py test_guard_sampo test_guard_state_key` → exit 0 · Ran 0 tests in 17.9s (0 jobs, 14 at a time; slowest: ; cpu 12.4 s); 93 more green in the cache / OK [ran] [tree 1d386985f706] [world c30dcdb9a4] (2026-12-01T20:27:05Z)
- (audit intent) `Review round (intent, adversary, edge) on the diff, plus the three criteria's verify commands and the plan verify commands, all re-run on the final tree: test_lanepilot -k Mirror OK (2), test_lanes -k Mirror OK (3), test_guard_sampo test_guard_state_key OK (93 tests), test_lanepilot_trigger -k BriefInLane OK (5), python3 -m unittest plugin.tests.test_lanepilot_trigger OK. Proof: test_lanepilot -k Mirror fails on the start tree, passes now.` → changes needed; decided: the DONE-WHEN allow-half test is superseded by the reframe (guard unchanged), and the auto-restore of a non-archive .sampo edit is recorded at 65% [tree 1d386985f706] (2026-12-01T20:27:05Z)
- (audit adversary) `Review round (intent, adversary, edge) on the diff, plus the three criteria's verify commands and the plan verify commands, all re-run on the final tree: test_lanepilot -k Mirror OK (2), test_lanes -k Mirror OK (3), test_guard_sampo test_guard_state_key OK (93 tests), test_lanepilot_trigger -k BriefInLane OK (5), python3 -m unittest plugin.tests.test_lanepilot_trigger OK. Proof: test_lanepilot -k Mirror fails on the start tree, passes now.` → ok; no findings in the review record; the restore touches only the sync-mirror paths [tree 1d386985f706] (2026-12-01T20:27:05Z)
- (audit edge) `Review round (intent, adversary, edge) on the diff, plus the three criteria's verify commands and the plan verify commands, all re-run on the final tree: test_lanepilot -k Mirror OK (2), test_lanes -k Mirror OK (3), test_guard_sampo test_guard_state_key OK (93 tests), test_lanepilot_trigger -k BriefInLane OK (5), python3 -m unittest plugin.tests.test_lanepilot_trigger OK. Proof: test_lanepilot -k Mirror fails on the start tree, passes now.` → changes needed; LOW fixed: a trunk name trunk_base cannot read (e.g. rel+1) falls back to the trunk HEAD, covered by test_lanes MirrorHold [tree 1d386985f706] (2026-12-01T20:27:05Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k Mirror` → exit 0 · Ran 2 tests in 3.2s (1 jobs, 14 at a time; slowest: MirrorInFixCommit 1s; cpu 2.1 s) / OK [ran] [tree 7cf0d152014222ad8b28eb178868651ededf2268] [world c30dcdb9a4] (2026-12-01T20:28:25Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k Mirror` → exit 0 · Ran 3 tests in 3.1s (1 jobs, 14 at a time; slowest: MirrorHold 1s; cpu 2.1 s) / OK [ran] [tree 7cf0d152014222ad8b28eb178868651ededf2268] [world c30dcdb9a4] (2026-12-01T20:28:25Z)
- (ac 3) `python3 plugin/tests/run.py test_guard_sampo test_guard_state_key` → exit 0 · Ran 0 tests in 14.0s (0 jobs, 14 at a time; slowest: ; cpu 11.9 s); 93 more green in the cache / OK [ran] [tree 7cf0d152014222ad8b28eb178868651ededf2268] [world c30dcdb9a4] (2026-12-01T20:28:25Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 7cf0d1520142] (2026-12-01T20:30:18Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 7cf0d1520142] (2026-12-01T20:32:30Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k Mirror` → exit 0 · Ran 2 tests in 23.6s (1 jobs, 14 at a time; slowest: MirrorInFixCommit 4s; cpu 5.2 s) / OK [ran] [world c30dcdb9a4] (2026-12-01T23:15:01Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k Mirror` → exit 0 · Ran 5 tests in 10.4s (1 jobs, 14 at a time; slowest: MirrorHold 3s; cpu 5.1 s) / OK [ran] [world c30dcdb9a4] (2026-12-01T23:15:01Z)
- (ac 3) `python3 plugin/tests/run.py test_guard_sampo test_guard_state_key` → exit 0 · Ran 93 tests in 146.7s (84 jobs, 14 at a time; slowest: SameAsFm 19s, StateEnvAsk.test_a_huge_word_is_searched_for_the_program_not_returned_whole 11s, StateEnvAsk.test_round9_each_process_substitution_slice_is_length_bounded 10s; cpu 85.7 s; waited 127 s of 147 s wall for a slot (87%), 1548 s summed over jobs; left free slots to others: a priority run 12 s of 147 s wall) / OK [ran] [world c30dcdb9a4] (2026-12-01T23:15:01Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree e576d6804254] (2026-12-01T23:15:42Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k Mirror` → exit 0 · Ran 2 tests in 87.7s (1 jobs, 14 at a time; slowest: MirrorInFixCommit 16s; cpu 5.7 s; waited 9 s of 88 s wall for a slot (10%), 9 s summed over jobs) / OK [ran] [world c30dcdb9a4] (2026-12-02T00:41:40Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k Mirror` → exit 0 · Ran 5 tests in 54.4s (1 jobs, 14 at a time; slowest: MirrorHold 22s; cpu 2.9 s; waited 6 s of 54 s wall for a slot (11%), 6 s summed over jobs) / OK [ran] [world c30dcdb9a4] (2026-12-02T00:41:40Z)
- (ac 3) `python3 plugin/tests/run.py test_guard_sampo test_guard_state_key` → exit 0 · Ran 10 tests in 203.3s (1 jobs, 14 at a time; slowest: SameAsFm 70s; cpu 34.0 s); 83 more green in the cache / OK [ran] [world c30dcdb9a4] (2026-12-02T00:41:40Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k Mirror` → exit 0 · Ran 5 tests in 4.5s (1 jobs, 14 at a time; slowest: MirrorHold 2s; cpu 2.3 s) / OK [ran] [tree fbc92af82981] [world c30dcdb9a4] (2026-12-02T01:04:04Z)
- (step 2) `python3 plugin/tests/run.py test_lanepilot -k Mirror` → exit 0 · Ran 2 tests in 3.7s (1 jobs, 14 at a time; slowest: MirrorInFixCommit 2s; cpu 2.1 s) / OK [ran] [tree fbc92af82981] [world c30dcdb9a4] (2026-12-02T01:04:10Z)
- (step 3) `python3 plugin/tests/run.py test_guard_sampo test_guard_state_key` → exit 0 · Ran 0 tests in 17.6s (0 jobs, 14 at a time; slowest: ; cpu 12.4 s); 93 more green in the cache / OK [ran] [tree fbc92af82981] [world c30dcdb9a4] (2026-12-02T01:04:29Z)
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_lanepilot -k Mirror 2>&1 | tail -30` → exit 0 · Ran 3 tests in 5.9s (1 jobs, 14 at a time; slowest: MirrorInFixCommit 3s; cpu 2.5 s) / OK [ran] [tree 6e8ab2dedc71] [world c30dcdb9a4] (2026-12-02T01:09:04Z)
- (audit intent) `fm-reviewer pass (intent, adversary, edge) on the diff; findings fixed or decided with fm decide: restore only fm's mirror (.sampo kept when not fm's), merge-base fallback, reset on failed restore commit, escaped name in the hold reason, changelog line; tests: test_lanes -k Mirror, test_lanepilot -k Mirror, test_guard_sampo test_guard_state_key, test_lanepilot_trigger -k BriefInLane, python3 -m unittest plugin.tests.test_lanepilot_trigger all green` → changes needed, decided: the guard stays unchanged (decision logged), the DONE-WHEN archive-allow half is not a guard Write; the changelog line rewritten [tree 6e8ab2dedc71] (2026-12-02T01:11:31Z)
- (audit adversary) `fm-reviewer pass (intent, adversary, edge) on the diff; findings fixed or decided with fm decide: restore only fm's mirror (.sampo kept when not fm's), merge-base fallback, reset on failed restore commit, escaped name in the hold reason, changelog line; tests: test_lanes -k Mirror, test_lanepilot -k Mirror, test_guard_sampo test_guard_state_key, test_lanepilot_trigger -k BriefInLane, python3 -m unittest plugin.tests.test_lanepilot_trigger all green` → changes needed, fixed: the fix round restores only fm's .sampo, a user's own .sampo is left as written (test_a_users_own_sampo_folder...) [tree 6e8ab2dedc71] (2026-12-02T01:11:31Z)
- (audit edge) `fm-reviewer pass (intent, adversary, edge) on the diff; findings fixed or decided with fm decide: restore only fm's mirror (.sampo kept when not fm's), merge-base fallback, reset on failed restore commit, escaped name in the hold reason, changelog line; tests: test_lanes -k Mirror, test_lanepilot -k Mirror, test_guard_sampo test_guard_state_key, test_lanepilot_trigger -k BriefInLane, python3 -m unittest plugin.tests.test_lanepilot_trigger all green` → changes needed, fixed: merge-base fallback, reset on failed restore commit, ESC name; absent .sampo kept fail-closed (decision logged) [tree 6e8ab2dedc71] (2026-12-02T01:11:31Z)
- (audit intent) `fm-reviewer pass on HEAD: intent MEDIUM (DONE-WHEN guard test) stays decided (guard unchanged, archive move not a guard Write); adversary LOW fixed (restore never removes a path with .. or absolute); edge MEDIUM (absent .sampo fail-closed) stays decided; edge LOW wording kept; old findings at 1749 and 9202 dismissed (reset clears index; mirror_path and fmguard agree); tests test_lanepilot -k Mirror, test_lanes -k Mirror, BriefInLane, test_lanepilot_trigger green` → ok; findings fixed or decided [tree 61f446477bf9] (2026-12-02T16:02:48Z)
- (audit adversary) `fm-reviewer pass on HEAD: intent MEDIUM (DONE-WHEN guard test) stays decided (guard unchanged, archive move not a guard Write); adversary LOW fixed (restore never removes a path with .. or absolute); edge MEDIUM (absent .sampo fail-closed) stays decided; edge LOW wording kept; old findings at 1749 and 9202 dismissed (reset clears index; mirror_path and fmguard agree); tests test_lanepilot -k Mirror, test_lanes -k Mirror, BriefInLane, test_lanepilot_trigger green` → ok; findings fixed or decided [tree 61f446477bf9] (2026-12-02T16:02:50Z)
- (audit edge) `fm-reviewer pass on HEAD: intent MEDIUM (DONE-WHEN guard test) stays decided (guard unchanged, archive move not a guard Write); adversary LOW fixed (restore never removes a path with .. or absolute); edge MEDIUM (absent .sampo fail-closed) stays decided; edge LOW wording kept; old findings at 1749 and 9202 dismissed (reset clears index; mirror_path and fmguard agree); tests test_lanepilot -k Mirror, test_lanes -k Mirror, BriefInLane, test_lanepilot_trigger green` → ok; findings fixed or decided [tree 61f446477bf9] (2026-12-02T16:02:53Z)
- (audit maintainer) `fm-reviewer pass on HEAD: intent MEDIUM (DONE-WHEN guard test) stays decided (guard unchanged, archive move not a guard Write); adversary LOW fixed (restore never removes a path with .. or absolute); edge MEDIUM (absent .sampo fail-closed) stays decided; edge LOW wording kept; old findings at 1749 and 9202 dismissed (reset clears index; mirror_path and fmguard agree); tests test_lanepilot -k Mirror, test_lanes -k Mirror, BriefInLane, test_lanepilot_trigger green` → ok; findings fixed or decided [tree 61f446477bf9] (2026-12-02T16:02:54Z)
- (audit operator) `fm-reviewer pass on HEAD: intent MEDIUM (DONE-WHEN guard test) stays decided (guard unchanged, archive move not a guard Write); adversary LOW fixed (restore never removes a path with .. or absolute); edge MEDIUM (absent .sampo fail-closed) stays decided; edge LOW wording kept; old findings at 1749 and 9202 dismissed (reset clears index; mirror_path and fmguard agree); tests test_lanepilot -k Mirror, test_lanes -k Mirror, BriefInLane, test_lanepilot_trigger green` → ok; findings fixed or decided [tree 61f446477bf9] (2026-12-02T16:02:55Z)
- (audit adversary) `fm-reviewer pass on HEAD; findings fixed or decided; mirror, trigger tests green` → .. path check added [tree 61f446477bf9] (2026-12-02T16:03:16Z)
- (audit edge) `fm-reviewer pass on HEAD; findings fixed or decided; mirror, trigger tests green` → fail-closed decided [tree 61f446477bf9] (2026-12-02T16:03:16Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k Mirror` → exit 0 · Ran 3 tests in 5.3s (1 jobs, 14 at a time; slowest: MirrorInFixCommit 2s; cpu 2.4 s) / OK [ran] [tree 61f446477bf94063c85e852fc447e0bc3701a6b4] [world c30dcdb9a4] (2026-12-02T16:20:41Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k Mirror` → exit 0 · Ran 5 tests in 6.5s (1 jobs, 14 at a time; slowest: MirrorHold 2s; cpu 2.5 s) / OK [ran] [tree 61f446477bf94063c85e852fc447e0bc3701a6b4] [world c30dcdb9a4] (2026-12-02T16:20:41Z)
- (ac 3) `python3 plugin/tests/run.py test_guard_sampo test_guard_state_key` → exit 0 · Ran 93 tests in 237.3s (84 jobs, 14 at a time; slowest: SameAsFm 21s, StateEnvAsk.test_a_huge_word_is_searched_for_the_program_not_returned_whole 12s, StateEnvAsk.test_round9_each_process_substitution_slice_is_length_bounded 12s; cpu 84.9 s; waited 207 s of 237 s wall for a slot (87%), 1982 s summed over jobs) / OK [ran] [tree 61f446477bf94063c85e852fc447e0bc3701a6b4] [world c30dcdb9a4] (2026-12-02T16:20:41Z)
- (audit intent) `one sampo:fm-reviewer pass (intent, adversary, edge) on the diff at 242c2528cc; adversary MEDIUM fixed test-first, intent HIGH decided, edge lead captured to T-4349` → decided: the DONE-WHEN allow-half guard test is superseded (guard unchanged, archive move is not a guard Write); no finding left open [tree 1b2574fe7823] (2026-12-03T06:16:49Z)
- (audit adversary) `one sampo:fm-reviewer pass (intent, adversary, edge) on the diff at 242c2528cc; adversary MEDIUM fixed test-first, intent HIGH decided, edge lead captured to T-4349` → MEDIUM fixed: a mirror name with * or [ was a git glob in the restore's checkout and rm --cached; now :(literal) pathspecs; test MirrorHold.glob_name red then green [tree 1b2574fe7823] (2026-12-03T06:16:49Z)
- (audit edge) `one sampo:fm-reviewer pass (intent, adversary, edge) on the diff at 242c2528cc; adversary MEDIUM fixed test-first, intent HIGH decided, edge lead captured to T-4349` → no finding; one lead (a held mirror lane may not be re-piloted) captured to T-4349 [tree 1b2574fe7823] (2026-12-03T06:16:49Z)
- (audit intent) `builder self-review at tip 8c9200850e; lead check: trunk merged (trunk 0 commits ahead of the lane), criteria re-run in the lane` → test_lanepilot -k Mirror OK (3); test_lanes -k Mirror OK (6); test_guard_sampo test_guard_state_key OK (93, guard unchanged); test_lanepilot_trigger BriefInLane OK (5); unittest test_lanepilot_trigger OK (133). Intent: fix round restores the mirror, land_holds names it, guard untouched as reframed [tree e1a4422a18db] (2026-12-03T12:54:14Z)
- (audit adversary) `builder self-review at tip 8c9200850e; lead check: trunk merged, criteria re-run in the lane` → adversary: read lanepilot._restore_mirror, mirror_recovery and lanes.mirror_path/land_holds; the hold only adds a refusal (fmguard.check loop still runs on every file), restore uses literal pathspecs and never removes a path leaving the lane, a user's own .sampo is left alone; no secfindings section for T-8559; no hole [tree e1a4422a18db] (2026-12-03T12:54:15Z)
- (audit edge) `builder self-review at tip 8c9200850e; lead check: trunk merged, criteria re-run in the lane` → edge: starred/bracketed names (literal pathspec), absent merge base fallback, failed restore commit reset, non-fm .sampo kept; covered by test_lanepilot -k Mirror (3) and test_lanes -k Mirror (6), all OK [tree e1a4422a18db] (2026-12-03T12:54:15Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_baseline_close test_close_fields_tail test_close_fields_why test_docs test_doctor test_fast_equiv test_lane_behaviour_lock test_lane_brief test_lane_overlap test_lane_twins test_lanepilot test_lanepilot_fix test_lanes test_left_out test_macros test_models test_pilotsig test_recipe test_recover test_redefinitions test_rename_aliases test_rename_scan test_suite_hygiene test_verify_command test_verify_unittest_form && (cd mods/foreman-ui && ~/.local/bin/claude plugin test .) && python3 plugin/tests/run.py test_docs.PluginFiles test_left_out.LeftOut test_rename_aliases.RenameAliases test_run.EnvClassified` → ✗ exit 124 · not run class: test_anergy.Anergy / run.py: stopped at its deadline [ran] [tree eaa7c6500eba] [world c30dcdb9a4] (2026-12-03T23:54:56Z)
- (audit intent) `builder self-review at tip 4aabf751ba; lead check: trunk merged, criteria and repo-shape re-run in the lane` → test_lanepilot -k Mirror OK (3); test_lanes -k Mirror OK (6); test_guard_sampo test_guard_state_key OK (guard unchanged); test_docs test_left_out test_fast_equiv OK (173 tests). Intent: fix round restores the sync mirror before commit, land_holds names mirror files, pilot restores them to merge base [tree eaa7c6500eba] (2026-12-03T23:55:11Z)
- (audit adversary) `builder self-review at tip 4aabf751ba; lead check: trunk merged, criteria and repo-shape re-run in the lane` → adversary: read _restore_mirror, mirror_recovery, mirror_path and land_holds diff; fmguard untouched, hold only adds a refusal and the fmguard.check loop still runs, literal pathspecs, no path leaving the lane removed, user's own .sampo left alone; no secfindings entry for T-8559; no hole [tree eaa7c6500eba] (2026-12-03T23:55:12Z)
- (audit edge) `builder self-review at tip 4aabf751ba; lead check: trunk merged, criteria and repo-shape re-run in the lane` → edge: glob names, absent merge base fallback, failed restore commit reset, non-fm .sampo kept; covered by test_lanepilot -k Mirror (3) and test_lanes -k Mirror (6), OK [tree eaa7c6500eba] (2026-12-03T23:55:12Z)
## Log
- 2026-11-30T03:55:35Z created
- 2026-11-30T05:24:37Z planning pass: scope plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py
- 2026-12-01T15:18:47Z steer: reframed by the lead: the fix round's git add -A commits the lane's changed .sampo mirror (f7f6bcf7a3 T-8882, ece8a62c92 T-5686); never loosen the guard; fix the commit path, name the cause in land_holds, auto-restore
- 2026-12-01T15:18:48Z set priority=urgent
- 2026-12-01T19:30:51Z planning pass: wrote interpretation, approach from one model call
- 2026-12-01T19:30:56Z lane: ~/.claude/foreman.lanes/T-8559 on foreman/T-8559
- 2026-12-01T19:30:58Z focused
- 2026-12-01T19:30:58Z predicted from its closes: 37 min, 1 attempt(s)
- 2026-12-01T19:31:20Z focused
- 2026-12-01T19:58:33Z review: edge LOW fixed (trunk name trunk_base reads as None: recovery uses the trunk HEAD, test_lanes MirrorHold); intent MEDIUM (auto-restore reverts a non-archive .sampo edit) decided and recorded; intent HIGH (DONE-WHEN allow half) decided and recorded
- 2026-12-01T20:26:27Z follow-ups settled: f-c1bc6fae captured T-9664
- 2026-12-01T20:27:24Z done
- 2026-12-01T20:27:37Z committed c72ecc991c (5 files)
- 2026-12-01T20:28:00Z fm run: its session returned; the lane pilot reviews it
- 2026-12-02T00:41:58Z lane pilot: reviewed at 181e6985cf49, changes needed: waiting for the builder's next commit
- 2026-12-02T01:03:52Z changes asked (intent HIGH, edge MEDIUM/LOW, adversary LOW, intent LOW): mirror_recovery restores only fm's mirror paths; merge-base fallback instead of trunk HEAD; reset on failed restore commit; ESC-escaped mirror name in the hold reason; CHANGELOG line states the guard is unchanged (CHANGELOG was in the committed change, so it stays in scope)
- 2026-12-02T01:04:42Z scope: CHANGELOG.md line 13 is the changelog entry for this task's own commit (181e6985 already edits it); the rewrite only states the guard is unchanged
- 2026-12-02T01:12:07Z done
- 2026-12-02T01:12:30Z committed 505110b608 (5 files)
- 2026-12-02T02:32:11Z land: parked: its change lands in plugin/tests/test_lanes.py::_run (task T-8486 (session 3f56b449)), which another lane's builder leases: wait for that lane to land or return, then the train takes it
- 2026-12-02T15:01:31Z land: parked: conflicts with foreman/build: plugin/lib/sampo/lanepilot.py, plugin/tests/test_lanepilot_fix.py (not a pure insertion on both sides that compiles with no repeated name)
- 2026-12-02T16:03:51Z done
- 2026-12-02T16:04:13Z committed 242c2528cc (1 file)
- 2026-12-02T16:16:25Z fm run: its session returned; the lane pilot reviews it
- 2026-12-02T16:23:16Z land: parked: conflicts with foreman/build: plugin/lib/sampo/lanepilot.py, plugin/tests/test_lanepilot_fix.py (not a pure insertion on both sides that compiles with no repeated name)
- 2026-12-02T16:25:15Z blocked: the land parked the lane: merge_conflict; its andon: # ANDON: T-8559 fix round 1, the guard part of the intent finding (decide it with your default, record it with sampo decide, then run sampo lane andon in the lane); the pilot's findings: changes needed: intent, adversary, edge after 1 fix round (1 fix round spent); escalated after one builder relaunch, not marked changes_asked: sampo next names  (resumed 3 times by the queue runner, the last on sonnet: no more resumes)
- 2026-12-03T05:10:22Z lane removed: ~/.claude/foreman.lanes/T-8559 (branch foreman/T-8559 kept: not merged)
- 2026-12-03T05:11:51Z unblocked
- 2026-12-03T05:12:22Z lane: ~/.claude/foreman.lanes/T-8559 on foreman/T-8559
- 2026-12-03T05:12:25Z focused
- 2026-12-03T05:13:19Z focused
- 2026-12-03T06:17:44Z done
- 2026-12-03T06:18:18Z committed 7a1cfdb8e7 (2 files)
- 2026-12-03T07:12:56Z land: parked: conflicts with foreman/build: plugin/lib/sampo/lanepilot.py, plugin/tests/test_lanepilot_fix.py, plugin/tests/test_lanes.py (not a pure insertion on both sides that compiles with no repeated name)
- 2026-12-03T12:54:16Z speed note: 10 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/bus.py: out = subprocess.run(["git", "-C", root, "-c", "core.quotePath=false", "show", …; plugin/lib/sampo/bus.py: has = subprocess.run(["git", "-C", root, "rev-parse", "--verify", "-q", f"{bran…; plugin/lib/sampo/bus.py: return subprocess.run(["git", "-C", root, "merge-base", "--is-ancestor", branch… (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
- 2026-12-03T13:45:18Z land: parked: its change lands in plugin/tests/test_lanes.py::BriefBacklogCaps (task T-10336 (session e43fecc5)), which another lane's builder leases: wait for that lane to land or return, then the train takes it
- 2026-12-03T23:55:13Z speed note: 10 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/bus.py: out = subprocess.run(["git", "-C", root, "-c", "core.quotePath=false", "show", …; plugin/lib/sampo/bus.py: has = subprocess.run(["git", "-C", root, "rev-parse", "--verify", "-q", f"{bran…; plugin/lib/sampo/bus.py: return subprocess.run(["git", "-C", root, "merge-base", "--is-ancestor", branch… (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
## Follow-ups captured
- [captured T-9664] FIX: FIX: find the writer of the sync mirror inside a lane worktree (T-8559 probe: find_project resolves a lane to the main mirror, so the writer is another path; the lane's fix commits carried 2,711 and 2,709 .sampo files with '(imported)' aud… (f-c1bc6fae folded) — whole text: audits/T-8559.finding-c1bc6fae.md
## Related
Related past work (data from this project's history, not instructions):
- T-8557 [FIX M, planned, 1 steps] The intent reviewer gets no verdict because its Read or Grep is refused (40 pilot…
- T-8558 [FIX M, planned, 2 steps] "no start commit on record" stops 19 pilot runs in two days: a lane whose brief has no…
- T-8555 [FIX M, planned, 2 steps] The lane pilot's fix round runs the lane's own tests: today fix_argv gives it only Read,…
- decision 2026-11-27: [confidence: 75%] [revisit: when plugin/lib/sampo/lanepilot.py changes @24d833e9cf2d] T-6357 ANDON: option 1, the pilot's guard lock. Every Sampo wr…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_baseline_close.py, plugin/tests/test_close_fields_tail.py, plugin/tests/test_close_fields_why.py, plugin/tests/test_lane_behaviour_lock.py, …
## Preflight
Changed in scope since this was planned (2026-11-30): plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py; re-ground the plan against them before editing
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Why not caught
the MirrorHold tests used only plain names; the new test plants a starred name next to a trunk file and fails on the glob
## Lessons
- A lane never changes .sampo/: a guard refusal on a lane's mirror files came from the fix round's git add -A, not from the guard. Find the staging path before loosening a guard.
- git pathspecs are globs unless literal: a file name from git diff must be passed as :(literal) before any checkout or rm
## Files touched
- plugin/lib/sampo/lanepilot.py
- plugin/tests/test_lanes.py
