---
id: T-4543
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-13T05:17:20Z
updated: 2026-11-22T05:23:44Z
rival_at: 2026-11-13T14:49:25Z
rival_split: true
builder: 2026-11-13T14:49:45Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|14205|23607949
lane: ~/.claude/foreman/.claude/worktrees/agent-a1fbe2a972ffbc79b
lane_branch: worktree-agent-a1fbe2a972ffbc79b
base: 686e4ba10f014c1da615a4067daac65f4da396a0
base_tree: 36184d2a89950d0cbb7089590cee37a5f49ea14c
predict_minutes: 48
predict_attempts: 1
plan0_at: 2026-11-13T14:50:04Z
plan0_scope: []
doors: [1]
builder_returned: 2026-11-13T15:55:36Z
lane_stop: merged 2026-11-13T16:26:44Z
lane_verified: 8853245969650070fa30d5e5f9e15cab42d58de7
verified: strong
unproven: [docs, meaning]
---
# FEATURE: disk pressure is invisible until it breaks work: on 2026-11-12 free space fell…
## Raw request
> FEATURE: disk pressure is invisible until it breaks work: on 2026-11-12 free space fell from 36 to 32 GB in three hours (97% used), a test that read real free disk turned trunk red, and a builder reported writes failing. sampo doctor gets a disk check (warn under 10% or 40 GB free, fail under 5 GB, naming the largest Sampo-owned reclaimables: done lanes, no-task lanes, scratch worktrees, old outputs, with their sizes); the session's Next line carries it; sampo tidy lists reclaimable bytes per item and sorts by size
## Interpretation
Reading 1 (chosen): Sampo sees disk pressure and frees what it owns: sampo doctor warns under 10% or 40 GB free and fails under 5 GB, naming Sampo's own reclaimables with sizes; sampo tidy lists a finished lane (a worktree that is clean, whose tip is already in the trunk, older than a day, with no running agent and not the trunk tip itself) as an APPLY item with its bytes, largest first, and --apply removes those with git worktree remove (never forced). Measured 2026-11-13: 49 of 124 worktrees are such lanes, 6.9 GB; free disk 25 GB, 98% used. Reading 2 (ruled out): delete anything outside Sampo's own lanes, state and caches; the user's projects, docker images and VMs hold most of the disk and are theirs.
## Assumptions (confidence)
## Acceptance criteria
- [x] sampo doctor warns under 10% or 40 GB free and fails under 5 GB, naming Sampo's largest reclaimables with sizes; sampo tidy lists clean lanes whose tip is in the trunk (older than a day, not the trunk tip, no running agent) with bytes, largest first, and --apply removes them without force; no test reads the real disk — verify with `python3 plugin/tests/run.py test_disk_pressure`
## Non-goals
Nothing outside Sampo's own lanes, state and caches is measured for removal or removed; no forced worktree removal; unmerged or dirty lanes are never touched; no automatic apply (tidy --apply stays the act).
## Approach (options → choice → why)
1) use what exists: sampo tidy already has dry-run and --apply with APPLY items (archive_task, stale lanes) and sampo doctor has checks with warn and fail; add a disk check to doctor (shutil.disk_usage on the project's filesystem, thresholds as constants) and a merged-lane item to tidy that uses git worktree list, merge-base --is-ancestor against the trunk, a clean status, the worktree's age, and the lane's task state; removal by git worktree remove without --force so git itself refuses a dirty tree. Likely outcome: 6.9 GB freed on this machine by one tidy --apply; fails if: a just-started builder's worktree (tip equal to the trunk tip, clean) is taken for finished, so a tip equal to the trunk's and anything younger than a day are skipped, and a test covers it. 2) a size cap on lanes with oldest-first eviction. Likely outcome: bounded disk; fails if: it evicts unmerged work. 3) do less: the doctor check only. Likely outcome: pressure is seen; fails if: nothing frees it, and the user has to. Choice 1 (85%): both verbs exist and the rule for finished is checkable by git.
## Risks and rollback
Risk: removing a lane someone still wants; bounded by merged-and-clean (the work is in the trunk), the age floor and git's own refusal. Risk: tests read the real disk and turn red on a full machine (T-4541 was that); every test patches the disk reading. Rollback: revert the commit; removed lanes' commits remain in the trunk.
Blast radius (sampo graph blast): unknown, no co-change history for plugin/tests/test_disk_pressure.py.
## Execution prompt
## Steps
1. [x] failing tests in plugin/tests/test_disk_pressure.py (doctor thresholds with a patched disk reading; tidy lists a merged clean old lane, skips a dirty one, an unmerged one, a young one and one at the trunk tip; --apply removes only the listed). Undo: cp -a ~/.claude/foreman/state/projects/foreman-4a056f/door-snapshots/T-4543-step1/. ~/.claude/foreman/.claude/worktrees/agent-a1fbe2a972ffbc79b/
2. [x] the doctor check, the tidy item and its apply; the Next line carries a disk fail; map entry in a docs/map shard
## Resume here
<!-- auto -->
- 2026-11-13T15:30:39Z steps 2/2 done
- git: worktree-agent-a1fbe2a972ffbc79b; 5 uncommitted: plugin/lib/sampo/doctor.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/selfcheck.py, plugin/tests/test_disk_pressure.py, plugin/tests/briefs-closed.json
- touched since last checkpoint: plugin/tests/briefs-closed.json, plugin/tests/test_run.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/selfcheck.py, plugin/lib/sampo/doctor.py, plugin/tests/test_disk_pressure.py
## Docs impact
docs/map/files-lib-4.md (fmtidy entry)
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_disk_pressure` → exit 0 · Ran 0 tests in 2.3s (0 jobs, 8 at a time; slowest: ; cpu 2.1 s); 28 more green in the cache / OK [ran] [tree 022d584f1179] [world c30dcdb9a4] (2026-11-13T15:11:37Z)
- (step 2) `python3 plugin/tests/run.py test_disk_pressure test_doctor test_selfcheck` → exit 0 · Ran 54 tests in 8.7s (26 jobs, 8 at a time; slowest: LockProbe 4s, Command 3s, SelfCheck 2s; cpu 17.5 s); 150 more green in the cache / OK [ran] [tree 022d584f1179] [world c30dcdb9a4] (2026-11-13T15:11:46Z)
- (ac 1) `python3 plugin/tests/run.py test_disk_pressure` → exit 0 · (no output) [ran] [tree 9436d72adab4] [world c30dcdb9a4] (2026-11-13T15:55:13Z)
- (audit intent) `one fm-reviewer read c51a4a783 in full; the builder fixed its five findings in f9ac044b7 on top of the trunk` → doctor warns and fails on low disk naming Sampo's own reclaimables; tidy lists clean, merged, day-old lanes with bytes and --apply removes them without force; an agent lock is lifted only for a dead pid, a worktree mid-rebase or merge is skipped, only lane-named branches are deleted [tree d8b8c0e40e7f] (2026-11-13T15:55:50Z)
- (audit edge) `the reviewer's findings on a live agent's lock, a full disk at Stop time, and a bad pin value` → lock lifted only when the pid in its reason is dead or its start time differs; one deadline bounds the scan and a stamp limits it to once per 300 s, skipped when the stamp cannot be written; non-finite or impossible pins fall back to the real reading and doctor says when a pin is in force [tree d8b8c0e40e7f] (2026-11-13T15:55:50Z)
- (audit adversary) `asked what can still remove something wanted and what was not rerun` → nothing outside git's worktree list is touched and removal is never forced; open and named: the lsof fallback is outside the deadline, doctor's old dir_bytes is unbounded. The builder ran the eleven named modules at the tip: 384 tests run, 338 more green in the cache, OK; after a test-only cleanup fix it reran test_disk_pressure alone (14 tests, OK), not the full list [tree d8b8c0e40e7f] (2026-11-13T15:55:50Z)
- (ac 1) `python3 plugin/tests/run.py test_disk_pressure` → exit 0 · Ran 2 tests in 5.0s (1 jobs, 8 at a time; slowest: DoctorSplitsWhatTidyCannotFree 0s; cpu 4.3 s); 41 more green in the cache / OK [ran] [tree 2b924185fe23] [world c30dcdb9a4] (2026-11-17T00:32:04Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 1 unproven [ran] [tree 2b924185fe23] [world c30dcdb9a4] (2026-11-17T00:32:04Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip f9ac044b7)` → as recorded before the merge, after lane tip f9ac044b7 [tree 2b924185fe23] (2026-11-17T00:32:04Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip f9ac044b7)` → as recorded before the merge, after lane tip f9ac044b7 [tree 2b924185fe23] (2026-11-17T00:32:04Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip f9ac044b7)` → as recorded before the merge, after lane tip f9ac044b7 [tree 2b924185fe23] (2026-11-17T00:32:04Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 1 unproven [ran] [tree cee9961689ce] [world c30dcdb9a4] (2026-11-22T05:23:44Z)
- (audit intent) `fm-reviewer (Sonnet) read each task's merge diff on trunk foreman/build on 2026-11-22, read-only, findings verified against the code; LOW findings captured or noted in the lens` → approve: worktree remove without force; lock liveness from /proc stat field 22 [tree cee9961689ce] (2026-11-22T05:23:44Z)
- (audit adversary) `fm-reviewer (Sonnet) read each task's merge diff on trunk foreman/build on 2026-11-22, read-only, findings verified against the code; LOW findings captured or noted in the lens` → approve with nits: non-forced removal keyed on real paths; no secrets in output [tree cee9961689ce] (2026-11-22T05:23:44Z)
- (audit edge) `fm-reviewer (Sonnet) read each task's merge diff on trunk foreman/build on 2026-11-22, read-only, findings verified against the code; LOW findings captured or noted in the lens` → approve with nits: LOW doctor's output scan and the lsof fallback have no deadline [tree cee9961689ce] (2026-11-22T05:23:44Z)
## Log
- 2026-11-13T05:17:20Z created
- 2026-11-13T07:10:21Z measured 2026-11-13 01:12: lanes hold 15 GB (foreman.lanes 8.1 GB in 63 folders, .claude/worktrees 7.0 GB in 55); 26 listed lanes have no task. A sweep that removes lanes whose branch is fully merged and whose task is done belongs to this task; no verb does it today (sampo which found none)
- 2026-11-13T14:08:30Z measured 2026-11-13 08:40: 49 of 124 worktrees are clean with a tip already in foreman/build and hold 6.9 GB; the sweep must skip a worktree whose tip is the trunk tip (a builder that has just started looks the same) and any with a running agent. Free disk 26 GB (98%), down from 30 GB seven hours earlier
- 2026-11-13T14:48:57Z set tier=M
- 2026-11-13T14:49:03Z planned: it has criteria and steps
- 2026-11-13T14:49:45Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4543.builder.md
- 2026-11-13T14:50:04Z focused
- 2026-11-13T14:50:04Z predicted from its closes: 48 min, 1 attempt(s)
- 2026-11-13T14:55:33Z step 1 text: failing tests in plugin/tests/test_disk_pressure.py (doctor thresholds with a patched disk reading; tidy lists a merged clean old lane, skips a dirty one, an unmerged one, a young one and one at the trunk tip; --apply removes only the listed) → failing tests in plugin/tests/test_disk_pressure.py (doctor thresholds with a patched disk reading; tidy lists a merged clean old lane, skips a dirty one, an unmerged one, a young one and one at the trunk tip; --apply removes only the listed). Undo: cp -a ~/.claude/foreman/state/projects/foreman-4a056f/door-snapshots/T-4543-step1/. ~/.claude/foreman/.claude/worktrees/agent-a1fbe2a972ffbc79b/
- 2026-11-13T14:55:34Z focused
- 2026-11-13T15:12:02Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-13T15:55:36Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-13T16:26:44Z merged worktree-agent-a1fbe2a972ffbc79b in merge train
- 2026-11-13T16:54:57Z verified: the full suite is green on b6484e4de, which contains 885324596
- 2026-11-14T01:09:36Z land --merged: left active: its lane has uncommitted work (plugin/tests/briefs-closed.json): commit it or remove it, nothing is discarded
- 2026-11-17T00:47:13Z done
- 2026-11-17T00:47:20Z committed 7a3f2ec47 (1 file)
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: three coordinated changes in the Sampo CLI. (1) a disk check in `sampo doctor` (probably `plugin/lib/sampo/cli.py`, possibly also `fm doctor` in `plugin/lib/fmcli.py`) with warn at <10% or <40 GB free, fail at <5 GB, and detail naming the largest Sampo-owned reclaimables with sizes. (2) …
- Narrower: only `sampo doctor` gets the check, and the Next line and tidy sorting are secondary polish that reuse its output.
- Broader: also fix the root cause. The test that reads real free disk should be mocked or isolated, so trunk doesn't go red when the host disk is full. The request mentions that failure but asks only for visibility.
- Ambiguity: "Sampo-owned" is undefined. It could mean paths under `.sampo/` (tasks, archive, research) or lane worktrees living elsewhere, such as under `/run/user/1000/fm-children-*`. "Fail under 5 GB" may also be checked first, since 5 GB is below 10% on any disk under 50 GB.
Approaches:
- Single shared scanner: add a function (e.g. `reclaimables()` in a new `plugin/lib/sampo/disk.py`) that returns `[(kind, path, bytes)]` for done lanes, no-task lanes, scratch worktrees and old outputs. `doctor`, the Next-line builder and `tidy` all call it, so sizes and ordering stay consistent. Thr…
- Doctor-first, tidy later: implement `check_disk()` in the doctor check list using `shutil.disk_usage` and a bounded `du`-style walk for the top N items. Then reuse that walk in `tidy`, which adds a sort-by-size and a bytes column.
- Reuse the Rust fast path: compute sizes in `plugin/native/crates/sampo-fast/src/main.rs` for speed on 9k+ files and call it from Python, falling back to a Python walk. This is faster, but it adds a build and parity burden.
- Cached status file: a hook writes disk status to a small state file at session start/stop, and the Next line only reads it, so the hot path never walks the tree.
Failure modes:
- Sizing cost: walking worktrees and `.sampo/research` (2.8k files) on every session's Next line slows hooks and breaks `plugin/tests/bench_hooks.py --runs 20`. The Next line must use a cached or cheap `disk_usage`-only value, not the full scan.
- Wrong filesystem or double counting: `shutil.disk_usage` on the cwd can measure a different mount than the one holding the lanes (`/run/user/1000` is tmpfs here). Hardlinked or symlinked worktree files get counted twice, so the reclaimable sizes overstate and `tidy` ranks them wrongly.
- Threshold logic: the 10% and 40 GB warn conditions are an OR, and the fail is absolute 5 GB. If evaluation order or boundaries are off, a small disk reports warn where it should report fail. Tests that read real free space will make the new tests flaky too, so `shutil.disk_usage` has to be injectab…
- Unsafe reclaimable classification: "done lane" and "no-task lane" are judged from task state. If `tidy` or doctor labels a lane with unmerged work as reclaimable, the listing invites deleting it. The listing must stay read-only and exclude dirty or unpushed worktrees, or flag them.
## Dissent
- [x] rival reading: Likeliest: three coordinated changes in the Sampo CLI. (1) a disk check in `sampo doctor` (probably `plugin/lib/sampo/cli.py`, possibly also `fm doctor` in `plugin/lib/fmcli.py`) with warn at <10% or <40 GB free, fail at <5 GB, and detail naming the largest Sampo-owned reclaimables with sizes. (2) … — answered: adopted: the plan is these three changes; the doctor check, the tidy item with bytes, and the Next line
- [x] rival reading: Narrower: only `sampo doctor` gets the check, and the Next line and tidy sorting are secondary polish that reuse its output. — answered: rejected: seeing the pressure without freeing anything leaves the user to do it; the 6.9 GB of finished lanes is the point
- [x] rival reading: Broader: also fix the root cause. The test that reads real free disk should be mocked or isolated, so trunk doesn't go red when the host disk is full. The request mentions that failure but asks only for visibility. — answered: adopted: already done for the one test (T-4541), and the criterion says no test reads the real disk
- [x] rival reading: Ambiguity: "Sampo-owned" is undefined. It could mean paths under `.sampo/` (tasks, archive, research) or lane worktrees living elsewhere, such as under `/run/user/1000/fm-children-*`. "Fail under 5 GB" may also be checked first, since 5 GB is below 10% on any disk under 50 GB. — answered: adopted: Sampo-owned is defined in the Interpretation as its lanes (worktrees git lists for this repo), its state outputs and caches; the fail threshold is checked before the warn
- [x] rival approach: Single shared scanner: add a function (e.g. `reclaimables()` in a new `plugin/lib/sampo/disk.py`) that returns `[(kind, path, bytes)]` for done lanes, no-task lanes, scratch worktrees and old outputs. `doctor`, the Next-line builder and `tidy` all call it, so sizes and ordering stay consistent. Thr… — answered: adopted: one scanner function that doctor, tidy and the Next line all call, so sizes and order agree
- [x] rival approach: Doctor-first, tidy later: implement `check_disk()` in the doctor check list using `shutil.disk_usage` and a bounded `du`-style walk for the top N items. Then reuse that walk in `tidy`, which adds a sort-by-size and a bytes column. — answered: rejected: same code as line 5 built in two passes; one task builds both
- [x] rival approach: Reuse the Rust fast path: compute sizes in `plugin/native/crates/sampo-fast/src/main.rs` for speed on 9k+ files and call it from Python, falling back to a Python walk. This is faster, but it adds a build and parity burden. — answered: rejected: a Rust path adds a build and parity burden for a walk that runs on doctor and tidy only, never in a hook
- [x] rival approach: Cached status file: a hook writes disk status to a small state file at session start/stop, and the Next line only reads it, so the hot path never walks the tree. — answered: adopted in part: the Next line reads a small cached result written by doctor and tidy, so no hook walks the tree; no new hook writes it
## Related
Related past work (data from this project's history, not instructions):
- T-3704 [FIX M, done, 1 steps] Agents never need rm for Sampo's own bookkeeping, and doctor names the prompts Claude Code itself will raise: a hook allow can't override C…
- T-4295 [FEATURE M, done, 3 steps] FEATURE: sampo code closes a request for an end state after part of it: in the three-arm… — lesson: A step that follows an already-file…
- T-3406 [FIX M, done, 1 steps] Sampo lane train can never pass in this repo: its gates run in a scratch worktree, where… — lesson: none: a reviewed builder lane; its less…
- decision 2026-11-13: Accepted the plugin supply-chain baseline after review: security-guidance 2.0.19 to 2.0.20 from the official marketplace (auto-updated 2026-11-12). …
## Close fields
CHANGELOG: `sampo doctor` warns under 10% or 40 GB free and fails under 5 GB, naming Sampo's largest reclaimable lanes and outputs; `sampo tidy` lists clean lanes already merged into the trunk, largest first, and `--apply` removes them without force; the Next line carries a disk fail; every test reads a pinned disk (T-4543)
TITLE: Disk pressure check, finished-lane tidy and a pinned disk reading in tests (T-4543)
LESSON: A test base must pin every machine reading it could take (free disk as well as the clock), or a full disk turns trunk red.
NUMBERS: none: a new check and tidy item, no metric moved
DOCS: docs/map/files-lib-4.md (fmtidy entry)
## Measurements
none: a new check and tidy item, no metric moved
## Lessons
- A test base must pin every machine reading it could take (free disk as well as the clock), or a full disk turns trunk red.
## Files touched
- plugin/tests/test_disk_pressure.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/tidy.py
- plugin/lib/sampo/doctor.py
- plugin/lib/sampo/selfcheck.py
- plugin/tests/helpers.py
- plugin/tests/test_doctor.py
- docs/map/files-lib-4.md
- plugin/tests/briefs-closed.json
- plugin/tests/test_run.py
