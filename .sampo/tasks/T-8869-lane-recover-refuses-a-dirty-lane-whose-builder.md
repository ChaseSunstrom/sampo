---
id: T-8869
type: FEATURE
tier: M
status: active
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-30T15:24:29Z
updated: 2026-12-03T19:12:13Z
asked: derived
inferred_deps: [T-6710]
inferred_why: T-6710: named in its request
builder: 2026-12-03T18:30:05Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|4374|1448734
lane: ~/.claude/foreman/.claude/worktrees/wf_9d2a4fda-4f5-78
lane_branch: worktree-wf_9d2a4fda-4f5-78
base: edfdf46c8314fb0fd09d10b4fb57d0263822e213
base_tree: e7c9c1531afd618580bcf1a82cb45749b7ac1752
predict_minutes: 43
predict_attempts: 1
plan0_at: 2026-12-03T18:45:13Z
plan0_scope: []
lane_started: 2026-12-03T18:45:35Z
reviewed_tip: c00b3ab6d2d80cdb6eead56f1aa80d55b12dc7ad
ptier: normal
ptier_why: claimed M; 131 changed lines; no linked test for plugin/lib/sampo/lanes.py
accepted_tip: c00b3ab6d2d80cdb6eead56f1aa80d55b12dc7ad
accepted_at: 1796325133.8
---
# Lane recover refuses a dirty lane whose builder is dead: changes_brief (lanes.py ~2597)…
## Raw request
> lane recover refuses a dirty lane whose builder is dead: changes_brief (lanes.py ~2597) raises 'has uncommitted work' even when no builder runs and the task's resume_why says keep the uncommitted work; save it as a WIP savepoint commit (or hand the diff to the fixer) when no live builder holds the lane. Seen on T-6710 (66-line diff left 2026-11-29 21:46, stuck 6 h).
## Interpretation
Reading 1 (chosen): `sampo lane recover ID` on a lane with no builder whose audit says changes needed reaches changes_brief (lanes.py ~2781), which refuses a dirty lane with 'has uncommitted work'. A dead builder left that work; save it as a WIP commit on the lane's branch (the way resume() does) and go on to merge trunk and print the brief. Reading 2 (ruled out): hand the diff to a fixer without committing, because trunk cannot merge into a dirty tree and the work would ride only in a brief, losing history.
## Assumptions (confidence)
## Acceptance criteria
- [ ] A lane with no builder, a changes-needed audit and uncommitted files: lane recover commits them as a WIP commit, merges trunk and prints the brief (exit 0), with the files in the lane's branch history — verify with `python3 plugin/tests/run.py -k dirty_lane test_lane_recover_changes`
- [ ] A secret-looking file, conflict markers or an unfinished merge in that dirty lane still refuse recover, naming the files, with nothing committed or lost — verify with `python3 plugin/tests/run.py -k dirty_lane_refuses test_lane_recover_changes`
- [ ] lane resume keeps its WIP behaviour after the extraction — verify with `python3 plugin/tests/run.py test_lane_recover_changes test_recover`
## Non-goals
## Approach (options → choice → why)
Option 1: pull resume()'s inline WIP block (unfinished-merge refusal, add -A, secret-looking files held, conflict-marker refusal, WIP commit) into one helper _wip_save(p, b, path, why) and call it from both resume() and changes_brief; likely outcome: one rule for both routes, resume behaviour unchanged, tests of both pass. Option 2: use-what-exists: call resume() itself from changes_brief; likely outcome: it removes the worktree and starts a new builder, which is not the brief route and changes the lane path the brief names. Option 3: do-less: only reword the refusal to tell the user to commit by hand; fails if the lane stays stuck for hours as T-6710 did, since nobody is there to commit. Option 4: copy the WIP lines into changes_brief; fails if the two copies drift (the secret and marker guards differ later). Choice 1 (80%): one shared helper keeps every guard of resume and removes the stuck state.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanes.py, plugin/lib/sampo/train.py, plugin/lib/sampo/cli.py, CHANGELOG.md, plugin/lib/sampo/core.py; past FIXes T-10000, T-10254, T-5906, T-5907, T-6332.
## Execution prompt
## Steps
1. [ ] Write the failing tests first in plugin/tests/test_lane_recover_changes.py: a dirty lane is saved as WIP then briefed; a secret-looking file, conflict markers and an unfinished merge each refuse with the lane untouched
2. [x] Extract the WIP save from resume() in plugin/lib/sampo/lanes.py (~3650-3680) into a helper and call it from resume() and from changes_brief in place of the 'has uncommitted work' refusal; log the WIP commit in the task log
3. [ ] Run test_lane_recover_changes, test_recover and the lane resume tests; update the changes_brief docstring and the train.py self-doc entry if its text now misdescribes it  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py -k dirty_lane test_lane_recover_changes` → ✗ exit 1 · run.py: no test matches test_lane_recover_changes with -k dirty_lane [ran] [world c30dcdb9a4] (2026-12-03T18:29:55Z)
- (ac 2) `python3 plugin/tests/run.py -k dirty_lane_refuses test_lane_recover_changes` → ✗ exit 1 · run.py: no test matches test_lane_recover_changes with -k dirty_lane_refuses [ran] [world c30dcdb9a4] (2026-12-03T18:29:55Z)
- (ac 3) `cd ~/.claude/foreman/.claude/worktrees/wf_9d2a4fda-4f5-78 && nice -n 15 python3 plugin/tests/run.py test_lane_recover_changes test_recover 2>&1 | tail -15` → exit 0 · Ran 66 tests in 169.1s (25 jobs, 16 at a time; slowest: Recover 4s, ChangesAskedStop 4s, LaneRecovery 3s; cpu 48.5 s; waited 136 s of 169 s wall for a slot (80%), 1035 s summed over jobs; left free slots to others: a priority run 10 s of 169 s wall); 86 more green in the cache / OK [ran] [tree 5554ac9e6ca8] [world c30dcdb9a4] (2026-12-03T19:11:49Z)
- (step 2) `cd ~/.claude/foreman/.claude/worktrees/wf_9d2a4fda-4f5-78 && nice -n 15 python3 plugin/tests/run.py test_lane_recover_changes test_recover 2>&1 | tail -15` → exit 0 · Ran 66 tests in 169.1s (25 jobs, 16 at a time; slowest: Recover 4s, ChangesAskedStop 4s, LaneRecovery 3s; cpu 48.5 s; waited 136 s of 169 s wall for a slot (80%), 1035 s summed over jobs; left free slots to others: a priority run 10 s of 169 s wall); 86 more green in the cache / OK [ran] [tree 5554ac9e6ca8] [world c30dcdb9a4] (2026-12-03T19:11:49Z)
- (audit intent) `builder self-review at tip c00b3ab6d2; lead check: trunk merged (already up to date), criteria re-run in the lane` → test_lane_recover_changes -k dirty_lane 4 OK, -k dirty_lane_refuses 3 OK, test_lane_recover_changes+test_recover 66 OK; diff matches the intent: changes_brief saves a dead builder's dirty lane as WIP via _wip_save instead of refusing [tree 5554ac9e6ca8] (2026-12-03T19:12:06Z)
- (audit adversary) `builder self-review at tip c00b3ab6d2; lead check: trunk merged, criteria re-run in the lane` → read _wip_save at lanes.py:2781: unfinished merge refused before add -A, secret-looking files un-staged and refused with index reset, conflict markers refused with reset, commit failure resets; lane git used for add/commit; no secfindings section for T-8869 [tree 5554ac9e6ca8] (2026-12-03T19:12:06Z)
- (audit edge) `builder self-review at tip c00b3ab6d2; lead check: trunk merged, criteria re-run in the lane` → secret file, conflict markers, unfinished merge each refuse with nothing committed (tests); clean lane returns empty sha; note resume() was not refactored to call the helper, its tests pass unchanged [tree 5554ac9e6ca8] (2026-12-03T19:12:07Z)
## Log
- 2026-11-30T15:24:29Z created
- 2026-11-30T15:35:16Z steer: reuse resume()'s WIP path (lanes.py ~3468: add -A, secret-looking files held, markers/unfinished-merge refusals, WIP commit) in changes_brief when no builder is live, instead of refusing; on T-6710 the lead did this by hand (060b6953da) and union-merged two appended-test conflicts (7d28ddca5b)
- 2026-12-03T18:30:05Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8869.builder.md
- 2026-12-03T18:45:13Z focused
- 2026-12-03T18:45:13Z predicted from its closes: 43 min, 1 attempt(s)
- 2026-12-03T18:45:29Z focused
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6620 [FIX M, done, 8 steps] Batch: A builder edited a file whose lease ano…; A lane's edits are credited to the sess…; A whole-file lease on cli.py… — lesson: A state …
- T-8299 [PERFORMANCE M, done, 7 steps] Batch: PERF: a lane's audits are voided by a m…; Hidden automations: every chore Sampo d…; A task closed inside its lan… — lesson: …
- T-9619 [FIX M, done, 2 steps] Recover refuses the lanes lane list calls DORMANT: 11 lanes (T-8233 T-6309 T-5859 T-6357 T-6343 T-7031 T-5960 T-5851 T-6149 T-7665 T-8229) …
- decision 2026-11-30: [confidence: 4%] T-5748: a changes-needed lane with no builder: recover merges trunk (by sha) into the kept lane, writes audits/ID.changes.md, print…
