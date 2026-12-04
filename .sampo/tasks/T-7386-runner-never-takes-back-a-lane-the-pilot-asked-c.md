---
id: T-7386
type: FIX
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/lanes.py, plugin/lib/sampo/core.py, plugin/tests/test_serve.py, plugin/lib/sampo/serve.py, plugin/lib/sampo/hooks.py]
depends_on: []
source: discovered
created: 2026-11-27T15:44:04Z
updated: 2026-11-27T19:07:09Z
asked: derived
base: 5150b4b97d07a4ae7049547c216989935ebfc51f
review_tree: c10692e9fca2
changes_asked: lane-pilot
changes_asked_at: 2026-11-27T17:56:39Z
changes_asked_tree: c10692e9fca2
ptier: normal
ptier_why: claimed M; 5 files; 295 changed lines; no linked test for plugin/lib/sampo/core.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanes.py, 1 left out
verified: strong
pilot_tip: 91443c561cd876703bbf0ede6a4fecd334fbbaa5
pilot_code: 0f596f0c36cc
pilot_ok: [edge:91443c561cd876703bbf0ede6a4fecd334fbbaa5]
pilot_outcome: exception
pilot_reason: changes needed: intent, adversary, operator, maintainer after 1 fix round (the fix session made no commit (it changed nothing): No edits made. The only finding is a blocked intent review (Read and Grep were denied in don't-ask mode), not a code defect, so there is no behaviour to fix and no test to 
reviewed_tip: 53e2b34ca5756ac99f45c0810a890ffb451d1016
accepted_tip: 53e2b34ca5756ac99f45c0810a890ffb451d1016
accepted_at: 1795804720.4
base_tree: b3d697ff0bd1a2a5c6f16d132e8eaf7913203945
lane_stop: merged 2026-11-27T18:46:24Z
---
# Runner never takes back a lane the pilot asked changes on or one holding a returned builder's uncommitted work: ~20 such lanes hold the files 137 queued tasks wait on, 6-7 of 7 slots idle
## Raw request
> Runner never takes back a lane the pilot asked changes on or one holding a returned builder's uncommitted work: ~20 such lanes hold the files 137 queued tasks wait on, 6-7 of 7 slots idle
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] resume_cause names a cause for a returned lane whose pilot ended 'changes needed:' (exception or changes outcome), clean tree — verify with `python3 plugin/tests/run.py test_serve -k ResumeCauseChanges`
- [x] a returned lane with uncommitted work, quiet 30 min, no process in it, resumes with a note to continue from git status; a busy or recent one does not — verify with `python3 plugin/tests/run.py test_serve -k ResumeCauseDirty`
## Non-goals
## Approach (options → choice → why)
Regression test: the red run on 95a4f6761 (tests before the fix) was FAILED (2 classes: test_serve.ResumeCauseChanges, test_serve.ResumeCauseDirty); green on 7a9e20d01 and after the review fixes (88e0dca4d, 63da2ffa3). Options: (1) a new pilot verb that relays findings to a headless lane; (2) take the lane back in resume_cause with the findings in the prompt; (3) stop the pilot handing back at all. Chose 2: the runner already owns take-backs (T-7110/T-7153), so one cause added beside them, sharing orphaned()'s quiet test.
## Risks and rollback
## Execution prompt
## Steps
1. [x] red tests for both causes next to the T-7110/T-7153 resume_cause tests
2. [x] resume_cause: changes-needed cause, shared quiet helper with orphaned, dirty allowed when left, andon text appended
3. [x] review fixes: andon regular-file read, HEAD from git files with FIFO guard, one cwd read per pass, '+N more findings' marker
## Resume here
## Docs impact
none: internal runner resume logic
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_serve -k ResumeCauseChanges -k ResumeCauseDirty` → exit 0 · Ran 7 tests in 2.5s (2 jobs, 16 at a time; slowest: ResumeCauseChanges 1s, ResumeCauseDirty 1s; cpu 2.5 s) / OK [ran] [tree 51b772b29441] [world c30dcdb9a4] (2026-11-27T16:00:49Z)
- (step 2) `python3 plugin/tests/run.py test_serve -k ResumeCauseChanges -k ResumeCauseDirty -k DeadEndResume -k OrphanResume -k ParkedResume -k LaneResume` → exit 0 · Ran 19 tests in 4.6s (6 jobs, 16 at a time; slowest: DeadEndResume 1s, ResumeCauseChanges 1s, OrphanResume 1s; cpu 5.0 s) / OK [ran] [tree 51b772b29441] [world c30dcdb9a4] (2026-11-27T16:00:55Z)
- (step 3) `python3 plugin/tests/run.py test_serve -k ResumeCauseChanges -k ResumeCauseDirty -k DeadEndResume -k OrphanResume -k ParkedResume -k LaneResume` → exit 0 · Ran 22 tests in 1.8s (6 jobs, 16 at a time; slowest: DeadEndResume 1s, ResumeCauseDirty 1s, ResumeCauseChanges 1s; cpu 4.4 s) / OK [ran] [tree 570d98aabe96] [world c30dcdb9a4] (2026-11-27T16:15:53Z)
- `python3 plugin/tests/run.py test_serve -k ResumeCauseChanges -k ResumeCauseDirty` → ✗ exit 1 · not run (deadline): 1 / not run class: test_serve.ResumeCauseChanges (start tree + this task's tests) [ran] [tree 570d98aabe96] [world c30dcdb9a4] (2026-11-27T16:25:52Z)
- `python3 plugin/tests/run.py test_serve -k ResumeCauseChanges -k ResumeCauseDirty` → exit 0 · Ran 10 tests in 1.7s (2 jobs, 16 at a time; slowest: ResumeCauseDirty 1s, ResumeCauseChanges 1s; cpu 2.2 s) / OK [ran] [tree 570d98aabe96] [world c30dcdb9a4] (2026-11-27T16:25:52Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k ResumeCauseChanges` → exit 0 · Ran 5 tests in 1.5s (1 jobs, 16 at a time; slowest: ResumeCauseChanges 1s; cpu 1.3 s) / OK [ran] [tree 570d98aabe96] [world c30dcdb9a4] (2026-11-27T16:26:09Z)
- (ac 2) `python3 plugin/tests/run.py test_serve -k ResumeCauseDirty` → exit 0 · Ran 5 tests in 1.7s (1 jobs, 16 at a time; slowest: ResumeCauseDirty 1s; cpu 1.4 s) / OK [ran] [tree 570d98aabe96] [world c30dcdb9a4] (2026-11-27T16:26:09Z)
- (audit intent) `intent+adversary+edge+operator: fm-reviewer pass on 7a9e20d01 (4 findings fixed in 88e0dca4d, 1 rejected: builders commit on their own branch and the pilot reviews before land); security review on 88e0dca4d (FIFO in lane git files) fixed in 63da2ffa3; runner pass re-measured on the live project` → 36 of 140 on-disk lanes now have a take-back cause (trunk: 2); the asked-changes and dirty-returned lanes holding files 137 queued tasks wait on are among them [tree 570d98aabe96] (2026-11-27T16:26:09Z)
- (audit adversary) `intent+adversary+edge+operator: fm-reviewer pass on 7a9e20d01 (4 findings fixed in 88e0dca4d, 1 rejected: builders commit on their own branch and the pilot reviews before land); security review on 88e0dca4d (FIFO in lane git files) fixed in 63da2ffa3; runner pass re-measured on the live project` → a FIFO or symlinked ANDON.md, or a FIFO git HEAD, in a lane reads as none at once (tests); an andon is never followed out of the lane into a prompt [tree 570d98aabe96] (2026-11-27T16:26:09Z)
- (audit edge) `intent+adversary+edge+operator: fm-reviewer pass on 7a9e20d01 (4 findings fixed in 88e0dca4d, 1 rejected: builders commit on their own branch and the pilot reviews before land); security review on 88e0dca4d (FIFO in lane git files) fixed in 63da2ffa3; runner pass re-measured on the live project` → a commit after the review, no reviewed tip, a process in the lane, work under 30 min old, an unreadable process list: none taken (tests); a flood of findings stays within 600 chars and says +N more [tree 570d98aabe96] (2026-11-27T16:26:09Z)
- (audit operator) `intent+adversary+edge+operator: fm-reviewer pass on 7a9e20d01 (4 findings fixed in 88e0dca4d, 1 rejected: builders commit on their own branch and the pilot reviews before land); security review on 88e0dca4d (FIFO in lane git files) fixed in 63da2ffa3; runner pass re-measured on the live project` → runner pass 0.35-0.45 s on trunk vs 1.9-2.6 s on the lane at load 18, all git status and _newest on the 36 new candidates; one pass per run-loop pick, never a hook path; candidates leave the slow path once resumed (run_kept) [tree 570d98aabe96] (2026-11-27T16:26:09Z)
- (audit intent) `intent+adversary+edge+operator: fm-reviewer pass on 7a9e20d01 (4 findings fixed in 88e0dca4d, 1 rejected: builders commit on their own branch and the pilot reviews before land); security review on 88e0dca4d (FIFO in lane git files) fixed in 63da2ffa3; runner pass re-measured on the live project` → 36 of 140 on-disk lanes now have a take-back cause (trunk: 2); the asked-changes and dirty-returned lanes holding files 137 queued tasks wait on are among them [tree 570d98aabe96] (2026-11-27T16:49:00Z)
- (audit adversary) `intent+adversary+edge+operator: fm-reviewer pass on 7a9e20d01 (4 findings fixed in 88e0dca4d, 1 rejected: builders commit on their own branch and the pilot reviews before land); security review on 88e0dca4d (FIFO in lane git files) fixed in 63da2ffa3; runner pass re-measured on the live project` → a FIFO or symlinked ANDON.md, or a FIFO git HEAD, in a lane reads as none at once (tests); an andon is never followed out of the lane into a prompt [tree 570d98aabe96] (2026-11-27T16:49:00Z)
- (audit edge) `intent+adversary+edge+operator: fm-reviewer pass on 7a9e20d01 (4 findings fixed in 88e0dca4d, 1 rejected: builders commit on their own branch and the pilot reviews before land); security review on 88e0dca4d (FIFO in lane git files) fixed in 63da2ffa3; runner pass re-measured on the live project` → a commit after the review, no reviewed tip, a process in the lane, work under 30 min old, an unreadable process list: none taken (tests); a flood of findings stays within 600 chars and says +N more [tree 570d98aabe96] (2026-11-27T16:49:00Z)
- (audit operator) `intent+adversary+edge+operator: fm-reviewer pass on 7a9e20d01 (4 findings fixed in 88e0dca4d, 1 rejected: builders commit on their own branch and the pilot reviews before land); security review on 88e0dca4d (FIFO in lane git files) fixed in 63da2ffa3; runner pass re-measured on the live project` → runner pass 0.35-0.45 s on trunk vs 1.9-2.6 s on the lane at load 18, all git status and _newest on the 36 new candidates; one pass per run-loop pick, never a hook path; candidates leave the slow path once resumed (run_kept) [tree 570d98aabe96] (2026-11-27T16:49:00Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree c10692e9fca2] (2026-11-27T17:57:24Z)
- (audit intent) `re-read T-7386 brief and review F1/F2/LOW against the diff` → pass: a dirty or orphaned lane whose builder is gone is taken back; F2 occupied lanes are never taken; F1 (git-free porcelain) declined to T-7419 as a steer [tree f27895452ac9] (2026-11-27T18:38:38Z)
- (audit adversary) `symlinked HEAD, oversized packed-refs, a FIFO at HEAD, a shell standing in the lane` → pass: O_NOFOLLOW + regular-file check refuse the link and FIFO; PACKED_REFS_MAX caps the scan; _occupied blocks the take [tree f27895452ac9] (2026-11-27T18:38:38Z)
- (audit edge) `cwd unreadable (None), cwd in a subdir, a sibling dir sharing the prefix` → pass: None is not occupied for the cause but _lane_left still returns 0; root/sub is occupied; root-other is not (tested) [tree f27895452ac9] (2026-11-27T18:38:38Z)
- (audit operator) `test_serve 112 OK, test_hooks -k head 43 OK, lane suites vs trunk` → pass: test_lanes 4 classes and test_selfcheck.SelfCheck fail identically on trunk (pre-existing, T-6367) [tree f27895452ac9] (2026-11-27T18:38:38Z)
- (audit maintainer) `read _occupied, _lane_left, resume_cause, _reg_open, _lane_head` → pass: one cwd read per pass reused by _lane_left; constants named; docstrings cite the review finding [tree f27895452ac9] (2026-11-27T18:38:38Z)
## Log
- 2026-11-27T15:44:04Z created
- 2026-11-27T15:44:17Z lane: ~/.claude/foreman.lanes/T-7386 on foreman/T-7386
- 2026-11-27T15:59:58Z criterion 1 verify: `python3 plugin/tests/run.py test_lanes -k ResumeCauseChanges` → `python3 plugin/tests/run.py test_serve -k ResumeCauseChanges`
- 2026-11-27T15:59:59Z criterion 2 verify: `python3 plugin/tests/run.py test_lanes -k ResumeCauseDirty` → `python3 plugin/tests/run.py test_serve -k ResumeCauseDirty`
- 2026-11-27T15:59:59Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/core.py', 'plugin/tests/test_serve.py']
- 2026-11-27T16:00:00Z steer: tests live in test_serve.py beside DeadEndResume/OrphanResume (LaneResume helpers); core.andon_first factored out because c.andons skips closed tasks and a pilot-asked lane's task is done
- 2026-11-27T16:00:49Z start point recorded late (no focus had kept one): its diff starts at 23e6714
- 2026-11-27T16:15:47Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/core.py', 'plugin/tests/test_serve.py', 'plugin/lib/sampo/serve.py', 'plugin/lib/sampo/hooks.py']
- 2026-11-27T16:15:48Z scope: serve.py (_kept_lanes reads the process list once per pass for every on-disk lane resume_cause judges, review finding) and hooks.py (_lane_head opens regular files only, security review finding on the new HEAD read); core.py andon_first is the shared ANDON read sampo next and the runner both use
- 2026-11-27T16:49:16Z affected tests waived: all 23 linked reds fail identically on trunk 106bb6faf in the same linked run beside it (trunk 24 red, lane 23, none lane-only); trunk reds are T-7403
- 2026-11-27T16:49:21Z done
- 2026-11-27T16:49:35Z committed 91443c561 (1 file)
- 2026-11-27T18:46:24Z merged foreman/T-7386 in merge train
- 2026-11-27T19:07:09Z lane removed: ~/.claude/foreman.lanes/T-7386
## Follow-ups captured
## Measurements
runner take-back causes: 2 on trunk -> 36 on the lane (140 on-disk lanes judged, 5057 briefs); pass 0.35-0.45 s -> 1.9-2.6 s at load 18
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Why not caught
resume_cause's tests covered only the phrases T-7110 named; nothing measured how many returned lanes no rule took back, so 20 dead-ended lanes sat for days
## Lessons
- A take-back rule keyed on one exact pilot phrase starves the queue when the pilot's wording widens: key take-backs on the outcome plus positive tip evidence, not on text
## Files touched
- plugin/lib/sampo/core.py
- plugin/lib/sampo/hooks.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/serve.py
- plugin/tests/test_serve.py
