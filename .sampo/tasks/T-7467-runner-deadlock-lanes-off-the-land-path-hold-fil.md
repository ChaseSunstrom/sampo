---
id: T-7467
type: FIX
tier: M
status: done
priority: urgent
scope: [plugin/lib/sampo/serve.py, plugin/tests/test_serve.py]
depends_on: []
source: user
created: 2026-11-27T20:51:15Z
updated: 2026-11-27T22:24:24Z
asked: derived
rival_at: 2026-11-27T20:52:22Z
rival_split: true
base: e88e284134b8ad7a99e01f6e1490589c1d5ebae5
review_tree: 554258cf2701
changes_asked: a878f455cc6e2a04f
changes_asked_at: 2026-11-27T22:09:34Z
changes_asked_tree: 554258cf2701
reviewed_tip: 8c6d27815398adae519b8a8ec60f05ac8edd0aca
ptier: normal
ptier_why: claimed M; 173 changed lines
accepted_tip: 8c6d27815398adae519b8a8ec60f05ac8edd0aca
accepted_at: 1795817745.1
base_tree: c77d7bc82423160a90a9a28c5c9a22d5de7c6ce2
lane_stop: merged 2026-11-27T22:23:41Z
verified: ok
unproven: [typed]
---
# Runner deadlock: lanes off the land path hold files, and a file-held head stalls the whole pool
## Raw request
> Runner deadlock: lanes off the land path hold files, and a file-held head stalls the whole pool
## Interpretation
Reading 1 (chosen): the runner pool fills no slot ("5 slot(s) free, none filled; ... 7 free") because two rules compound. (a) `_unlanded` counts every finished, unmerged lane as holding its files, including lanes the land will not take until something else happens: asked for changes at their current tree (the land's own `_pilot_says_changes` refuses them), parked at their current tip (`lanes.parked` skips them), or given up by the pilot (`resolve_reported`). Measured 2026-11-27: 24 unlanded lanes hold 127 queued tasks; 9 of the lanes are off the land path, some for 4+ hours. (b) T-7190's no-yield guard: a head that cannot run (deps open, plan gap, unplanned) and whose files touch a running or unlanded lane is neither run nor yielded past, so the free tasks behind it never start.
Reading 2 (ruled out): the land is slow and the fix is to land faster. Ruled out: the off-path lanes are not in any land's batch at all (the land refuses or skips them), so a faster land frees none of their files; and the head-of-line block stalls slots even with zero unlanded lanes.
## Assumptions (confidence)
## Acceptance criteria
- [x] lanes asked for changes at their tree (or at no recorded tree), parked at their tip (or by an untipped park with no commit since), or given up by the pilot hold no files once 1800 s (OFF_PATH_GRACE_S) passed since the ask or park, and never while a pilot round runs on the lane — verify with `python3 plugin/tests/run.py test_serve -k UnlandedOffPath`
- [x] a head a lane's files keep from running yields to later tasks on other files, which run; behind a running lane tasks on its files still wait, behind an unlanded lane they don't (the land may take hours) — verify with `python3 plugin/tests/run.py test_serve -k HeadYields`
## Non-goals
## Approach (options → choice → why)
1) use what exists: drop off-path lanes in `_unlanded` with the land's own tests (changes_asked at the tip's tree as `_pilot_says_changes` reads it; lane_stop kind in `lanes._STOP_KINDS` with lane_stop_tip == tip as `lanes.parked` reads it; resolve_reported), using the tips `_unlanded` already reads plus one batched `git rev-parse TIP^{tree}` cached per tip; and replace T-7190's no-yield with a yield that reserves the head's files (an `ahead` list seeded into `_batch`'s `passed`), so later tasks on its files still wait behind it while tasks on other files run. Likely outcome: the pool fills slots at once; a head keeps its place on its files.
2) do less: revert T-7190's no-yield only. Fails if: unlanded off-path lanes still hold 127 tasks, so the 7 free ones run but the rest stay held for hours; and a passed head's files are taken by a later task (the overtaking T-7190 was written to stop).
3) clear the marks instead (pop changes_asked/resolve_reported on a timer). Fails if: the land then reads the lane as ready and trains it unreviewed; the marks are the land's own refusal and must stay.
4) land the off-path lanes by hand. Fails if: it is a one-off; the next hand-back reopens the deadlock.
Choice 1 (85%): it fixes both causes at their rule, reads only what the land itself reads, and keeps T-7190's intent (a head is not overtaken on its own files).
## Risks and rollback
## Execution prompt
## Steps
1. [x] tests red: off-path lanes and the yielding head
2. [x] _unlanded drops off-path lanes; the pool yields a file-held head and reserves its files
3. [x] affected gates green
## Resume here
## Docs impact
none: the runner's pick rules are internal; the serve.py docstrings of _unlanded, _off_land_path and _lane_heads say the rule
## Verification evidence
- (step 1) `new test_serve.py on the lane's start tree (HEAD d68af7ea4, a throwaway worktree): python3 plugin/tests/run.py test_serve -k HeadYields -k UnlandedOffPath` → FAILED (2 classes): UnlandedOffPath errors=13 (no off-path release), HeadYields failures=1 (test_a_head_waiting_on_a_land_yields_and_holds_no_files: got [T-0004]); the running-lane guard test passes on both [tree 554258cf2701] (2026-11-27T21:34:27Z)
- (step 2) `python3 plugin/tests/run.py test_serve -k HeadYields -k UnlandedOffPath` → exit 0 · Ran 15 tests in 7.4s (2 jobs, 16 at a time; slowest: UnlandedOffPath 4s, HeadYields 2s; cpu 4.5 s) / OK [ran] [tree 554258cf2701] [world c30dcdb9a4] (2026-11-27T21:34:36Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k UnlandedOffPath` → exit 0 · Ran 13 tests in 4.1s (1 jobs, 16 at a time; slowest: UnlandedOffPath 3s; cpu 3.2 s) / OK [ran] [tree 554258cf2701] [world c30dcdb9a4] (2026-11-27T22:06:11Z)
- (ac 2) `python3 plugin/tests/run.py test_serve -k HeadYields` → exit 0 · Ran 2 tests in 2.3s (1 jobs, 16 at a time; slowest: HeadYields 1s; cpu 2.0 s) / OK [ran] [tree 554258cf2701] [world c30dcdb9a4] (2026-11-27T22:06:14Z)
- (step 3) `python3 plugin/tests/run.py test_serve` → exit 0 · Ran 2 tests in 12.0s (2 jobs, 16 at a time; slowest: Served 1s, Checks 0s; cpu 10.6 s); 126 more green in the cache / OK [ran] [tree 554258cf2701] [world c30dcdb9a4] (2026-11-27T22:06:27Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k UnlandedOffPath` → exit 0 · Ran 15 tests in 3.7s (1 jobs, 16 at a time; slowest: UnlandedOffPath 3s; cpu 3.2 s) / OK [ran] [tree d7bec495615c] [world c30dcdb9a4] (2026-11-27T22:13:21Z)
- (ac 2) `python3 plugin/tests/run.py test_serve -k HeadYields` → exit 0 · Ran 2 tests in 2.1s (1 jobs, 16 at a time; slowest: HeadYields 1s; cpu 1.8 s) / OK [ran] [tree d7bec495615c] [world c30dcdb9a4] (2026-11-27T22:13:24Z)
- (audit intent) `fm-reviewer round 1 on 93d2d2f62 against the brief and both criteria; its 3 real findings fixed in 8c6d27815 (untipped park, AC1 wording, a test comment)` → pass: both criteria hold; 15 UnlandedOffPath + 2 HeadYields tests and the full test_serve (127) green [tree d7bec495615c] (2026-11-27T22:15:41Z)
- (audit adversary) `tried to make an on-path lane drop its files: a fresh ask or park (under OFF_PATH_GRACE_S), a pilot round in flight (pilotsig.held), changes asked on an older tree, a park whose tip moved since` → pass: each still holds (tests per case); resolve_reported matches resume_cause's cap handling; recover not clearing it captured as T-7494 [tree d7bec495615c] (2026-11-27T22:15:41Z)
- (audit edge) `unreadable or gone tip, untipped legacy park before and after a commit, no recorded ask tree, LANE_HEADS overflow past LANE_FILES_MAX` → pass: an unreadable tip gives no head so the lane holds (fail-closed); both untipped cases tested; overflow clears the cache; _stop ignoring its signal captured as T-7495 [tree d7bec495615c] (2026-11-27T22:15:41Z)
- `python3 plugin/tests/run.py test_serve -k UnlandedOffPath -k HeadYields` → ✗ exit 1 · Ran 17 tests in 26.5s (2 jobs, 16 at a time; slowest: UnlandedOffPath 10s, HeadYields 2s; cpu 9.5 s) / FAILED (2 classes: test_serve.UnlandedOffPath, test_serve.HeadYields) (start tree + this task's tests) [ran] [tree d7bec495615c] [world c30dcdb9a4] (2026-11-27T22:16:36Z)
- `python3 plugin/tests/run.py test_serve -k UnlandedOffPath -k HeadYields` → exit 0 · Ran 17 tests in 15.8s (2 jobs, 16 at a time; slowest: UnlandedOffPath 10s, HeadYields 4s; cpu 4.9 s) / OK [ran] [tree d7bec495615c] [world c30dcdb9a4] (2026-11-27T22:16:36Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k UnlandedOffPath` → exit 0 · Ran 15 tests in 3.7s (1 jobs, 16 at a time; slowest: UnlandedOffPath 3s; cpu 3.1 s) / OK [ran] [tree 1681bed39edd] [world c30dcdb9a4] (2026-11-27T22:24:01Z)
- (ac 2) `python3 plugin/tests/run.py test_serve -k HeadYields` → exit 0 · Ran 2 tests in 2.1s (1 jobs, 16 at a time; slowest: HeadYields 1s; cpu 1.8 s) / OK [ran] [tree 1681bed39edd] [world c30dcdb9a4] (2026-11-27T22:24:01Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 8c6d27815)` → as recorded before the merge, after lane tip 8c6d27815 [tree 1681bed39edd] (2026-11-27T22:24:01Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 8c6d27815)` → as recorded before the merge, after lane tip 8c6d27815 [tree 1681bed39edd] (2026-11-27T22:24:01Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 8c6d27815)` → as recorded before the merge, after lane tip 8c6d27815 [tree 1681bed39edd] (2026-11-27T22:24:01Z)
## Log
- 2026-11-27T20:51:15Z created
- 2026-11-27T20:51:22Z lane: ~/.claude/foreman.lanes/T-7467 on foreman/T-7467
- 2026-11-27T21:34:15Z criterion 2 text: a head that cannot run and shares a lane's files yields to a later task on other files, which runs; tasks on its files still wait → a head a lane's files keep from running yields to later tasks on other files, which run; behind a running lane tasks on its files still wait, behind an unlanded lane they don't (the land may take hours)
- 2026-11-27T21:34:16Z steer: the user asked why the deadlock wasn't fixed; fixed directly. Measured live: a head passed over only for an unlanded lane's files reserved its other files, and 131 of 134 free tasks sat behind such reservations, so that case no longer reserves (running lanes still do, T-3294). A park on an accepted tip and a pilot that gave up but runs again were mis-read; both fixed. Pick simulation: starts 0 -> 3 (off-path release) -> 8 (no reservation behind a land); reserved 131 -> 53. Hot-file serialization left for T-7477.
- 2026-11-27T21:34:27Z start point recorded late (no focus had kept one): its diff starts at d68af7e
- 2026-11-27T22:01:30Z set priority=urgent
- 2026-11-27T22:13:12Z criterion 1 text: lanes asked for changes at their tree, parked at their tip, or given up by the pilot hold no files → lanes asked for changes at their tree (or at no recorded tree), parked at their tip (or by an untipped park with no commit since), or given up by the pilot hold no files once 1800 s (OFF_PATH_GRACE_S) passed since the ask or park, and never while a pilot round runs on the lane
- 2026-11-27T22:23:41Z merged foreman/T-7467 in merge train
- 2026-11-27T22:24:05Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-27T22:24:09Z done
- 2026-11-27T22:24:09Z land: close commit pending
- 2026-11-27T22:24:21Z committed 364c4e92d (1 file)
- 2026-11-27T22:24:23Z land: close committed
- 2026-11-27T22:24:24Z lane removed: ~/.claude/foreman.lanes/T-7467
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- **Most likely:** a lane that can no longer reach landing on its own (parked, failed, blocked, awaiting an answer or review, dead worker) keeps its file claim. The queue head overlaps that claim, and the scheduler in `plugin/lib/sampo/lanes.py` waits on the head instead of dispatching later non-over…
- Claim lifetime only: `lanes.py`/`core.py` should treat files as held only while a lane is running or on the land path (`train.py`). Others release their claim and reconcile conflicts at land time.
- Scheduler only: holding the files is correct (unlanded diffs need protection). The bug is that a file-held head ends the dispatch pass, so it should be skipped and later eligible tasks started.
- True cycle: the off-path lane is itself waiting on something only the stalled pool can provide (a dependency, fix-up task or slot, possibly the head), so the runner must detect the cycle and break or escalate it.
Approaches:
- Define one predicate, "this lane state holds files", from an explicit list of land-path states (running, gating, queued in `train.py`, landing). Every overlap check in `lanes.py` and any guard in `hooks.py`/`fmguard.py` uses it. Off-path lanes keep their worktree and branch, and must pass an overla…
- Backfill in the dispatch loop: skip the file-held head and start the next task whose files overlap neither a held claim nor the skipped head's files. This reservation stops the head being starved, and claims stay unchanged.
- Combine them by state: terminal or dead lanes release; resumable lanes with uncommitted or unlanded work keep their claim but are backfilled around. The head reports the holding lane and its reason through `cli.py` status.
- Let a blocked head resolve its holder: requeue or resume the off-path lane at the front, or, after a bound, park it with its diff preserved and transfer the claim. This handles cycles, but is the most state-heavy option.
Failure modes:
- Releasing a parked or failed lane's files lets a second lane edit them. On resume, the old branch conflicts in `train.py`, or silently carries stale content, unless re-entry reacquires the claim and rebases before landing.
- Misclassifying a state as off the land path: retrying, awaiting acceptance, ejected from a batch but being repaired, or restarting after a runner crash (`test_accept_restart.py`). Claims must be derived the same way from persisted state after restart as in the live loop.
- Naive skip-the-head starves it, because a stream of later tasks keeps taking overlapping files. Skipping must also respect `needs`/dependency order and the pool cap, including whether parked lanes still count as occupied slots.
- Fixing only the dispatcher in `lanes.py` while another overlap check (claim at lane start, edit guard in `fmguard.py`/`hooks.py`, train admission) still sees the old holder. The head is then dispatched and refused repeatedly, or idle/drain detection reports "nothing runnable" and exits or spins.
## Dissent
- [x] rival reading: **Most likely:** a lane that can no longer reach landing on its own (parked, failed, blocked, awaiting an answer or review, dead worker) keeps its file claim. The queue head overlaps that claim, and the scheduler in `plugin/lib/sampo/lanes.py` waits on the head instead of dispatching later non-over… — answered: adopted: the plan's reading, both halves (claims of off-path lanes, and a held head ending the pass)
- [x] rival reading: Claim lifetime only: `lanes.py`/`core.py` should treat files as held only while a lane is running or on the land path (`train.py`). Others release their claim and reconcile conflicts at land time. — answered: adopted as part (a): only lanes the land itself refuses or skips release; checked by the land's own rules
- [x] rival reading: Scheduler only: holding the files is correct (unlanded diffs need protection). The bug is that a file-held head ends the dispatch pass, so it should be skipped and later eligible tasks started. — answered: adopted as part (b), with (a): measured 127 tasks held by lanes, 9 of them off the land path for hours, so backfill alone leaves most of the queue held
- [x] rival reading: True cycle: the off-path lane is itself waiting on something only the stalled pool can provide (a dependency, fix-up task or slot, possibly the head), so the runner must detect the cycle and break or escalate it. — answered: adopted: the measured cycle is T-7373 (the pilot fix) held by T-5960 and T-7047, both off the land path; part (a) releases them, which breaks it without a cycle detector
- [x] rival approach: Define one predicate, "this lane state holds files", from an explicit list of land-path states (running, gating, queued in `train.py`, landing). Every overlap check in `lanes.py` and any guard in `hooks.py`/`fmguard.py` uses it. Off-path lanes keep their worktree and branch, and must pass an overla… — answered: rejected: hooks/fmguard hold no file claims; the one claim reader is serve._unlanded, so the predicate lives beside it
- [x] rival approach: Backfill in the dispatch loop: skip the file-held head and start the next task whose files overlap neither a held claim nor the skipped head's files. This reservation stops the head being starved, and claims stay unchanged. — answered: adopted: the ahead reservation seeded into _batch's passed list
- [x] rival approach: Combine them by state: terminal or dead lanes release; resumable lanes with uncommitted or unlanded work keep their claim but are backfilled around. The head reports the holding lane and its reason through `cli.py` status. — answered: adopted in part: resumable lanes with work on the land path keep their claim; the held-back tally already names the reason
- [x] rival approach: Let a blocked head resolve its holder: requeue or resume the off-path lane at the front, or, after a bound, park it with its diff preserved and transfer the claim. This handles cycles, but is the most state-heavy option. — answered: rejected: most state-heavy; lanes.resume_cause already resumes parked and capped lanes
## Close fields
TITLE: Runner deadlock: lanes off the land path hold no files, and a file-held head yields the slot (T-7467)
CHANGELOG: The runner no longer stalls with free slots: lanes parked, asked for changes or given up by the pilot stop holding their files after 30 minutes, and a queue head held by a lane's files lets later tasks on other files run (T-7467)
DOCS: none: the runner's pick rules are internal; the serve.py docstrings of _unlanded, _off_land_path and _lane_heads say the rule
LESSON: a hold that waits on another actor must name when it stops counting; a claim kept by a lane nobody will land again is a deadlock, not a wait
WHY-NOT-CAUGHT: no test drove the pick loop with an unlandable lane on the head's files; HeadYields and UnlandedOffPath now do, and the runner's "slot(s) free, none filled" journal line had no alarm
## Why not caught
no test drove the pick loop with an unlandable lane on the head's files; HeadYields and UnlandedOffPath now do, and the runner's "slot(s) free, none filled" journal line had no alarm
## Lessons
- a hold that waits on another actor must name when it stops counting; a claim kept by a lane nobody will land again is a deadlock, not a wait
## Files touched
- plugin/lib/sampo/serve.py
- plugin/tests/test_serve.py
