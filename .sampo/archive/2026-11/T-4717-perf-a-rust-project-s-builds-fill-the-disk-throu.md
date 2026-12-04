---
id: T-4717
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-15T13:59:41Z
updated: 2026-11-15T18:35:18Z
builder_model: haiku
base: efe3bb20014b66be59187c612b4e8593d28095bc
base_tree: f92c82f9a3b46cc2254a47df4f20a7bfa3184e87
predict_minutes: 34
predict_attempts: 1
plan0_at: 2026-11-15T15:00:19Z
plan0_scope: []
builder_returned: 2026-11-15T16:07:45Z
lane_stop: merged 2026-11-15T18:08:31Z
verified: strong
unproven: [docs, perf-typed]
lane_verified: 178fdfa346a9574f23bb82053f4423c4526f0f58
---
# PERF: a Rust project's builds fill the disk through Sampo: each builder worktree builds…
## Raw request
> PERF: a Rust project's builds fill the disk through Sampo: each builder worktree builds its own target folder (kith: 7 lanes, 36 GB) while Sampo's shared cargo-target cache for the same project holds another 35 GB and the main target 61 GB (2026-11-15: about 10 GB an hour, 124 GB free to 71 GB in nine hours). Either lanes really share one target (CARGO_TARGET_DIR set for every lane command, so the per-lane folders stay empty) or the cache is dropped; the shared cache needs a size cap with oldest-first pruning, a finished lane's target folder is removed when it returns, and sampo doctor's disk line names these by size
## Interpretation
Measured 2026-11-15 on a Rust project driven by Sampo: seven builder worktrees held 36 GB of per-lane target folders, Sampo's shared cargo cache for the same project (state cache/cargo-target, core.py near CARGO_VAR and T-4575's lanes.py helper) held another 35 GB, the project's own target 61 GB; free space fell about 10 GB an hour and a train stops under about 9 GB. T-4575 meant lanes to share one target, yet the lanes still filled their own: so the shared variable reaches only commands Sampo itself runs (gates), not the builder's own shell commands in its worktree. Wanted: find by test which lane commands do not get the shared target and make them get it (the builder's Bash commands through the hook that already sets a lane's environment, or a cargo config written into the worktree, whichever exists); give the shared cache a size cap with oldest-first pruning; remove a lane's own target folder when the lane is removed or lands; and make sampo doctor's disk line and sampo tidy name these folders by size. Reading two (ruled out): drop the shared cache; then every lane rebuilds from nothing, the opposite of T-4575. Reading three (ruled out): only document it; the disk still fills.
## Assumptions (confidence)
## Acceptance criteria
- [x] a Rust project's lane commands build into the one shared target; the shared cache is pruned oldest-first to its cap and never a recently used entry; a removed or landed lane's own target folder is gone; doctor and tidy name these folders with sizes — verify with `python3 plugin/tests/run.py test_cargo_disk`
## Non-goals
Never delete a project's own target folder or anything outside Sampo's cache and its lanes' worktrees; no cargo invocation in tests; no change for non-Rust projects; no deletion of a folder in use.
## Approach (options → choice → why)
Option A: use what exists: core.py's cargo target helper and CARGO_VAR, lanes.py's T-4575 helper, the lane environment code, doctor's disk line and its 'Sampo could free' list (disk_reclaimables), sampo tidy. Failing tests first with a fake Rust project in a temp repo (a Cargo.toml is enough; no real cargo run): a lane's builder command environment carries the shared target (red where it does not today); the cache over its cap prunes least-recently-used entries down to the cap and never a folder a live process holds open or that was used in the last hour; removing or landing a lane removes its own target folder; doctor's reclaimable list names lane target folders and the shared cache with sizes; tidy --apply frees finished lanes' targets. Cap from a constant with an env override, default a share of the disk (10 percent, at most 40 GB). Likely outcome: 150 lines over core.py, lanes.py, doctor and tidy, one new test module. fails if: Claude Code gives a subagent's Bash no way to inherit a variable (then write .cargo/config.toml with the target dir into the worktree at lane creation, kept out of git by the lane's exclude file). Option B: only prune (cap the cache, remove finished lanes' targets). Likely outcome: growth bounded but lanes still build twice. fails if: seven live lanes alone exceed the room. Option C: do less: a doctor line only. fails if: nobody reads it before the disk is full. Choice A (80%).
## Risks and rollback
Risk: pruning a cache entry a running build uses (guarded by recent-use time and a live-holder check, pinned by tests); two lanes sharing one target wait on cargo's own lock (accepted by T-4575). Rollback: revert the commits.
## Execution prompt
## Steps
1. [x] failing tests, then the shared target for lane commands, the cap and prune, lane cleanup, doctor and tidy lines; modules green; map note
## Resume here
<!-- auto -->
- 2026-11-15T16:06:56Z steps 1/1 done
- git: worktree-agent-af07525dd7e0a7ad4; 0 uncommitted
- touched since last checkpoint: plugin/tests/test_cargo_disk.py, plugin/lib/sampo/lanes.py, docs/map/files-lib-4.md, plugin/tests/run.py, plugin/tests/test_lane_cargo_target.py, plugin/tests/test_disk_pressure.py
## Docs impact
docs/map/files-lib-4.md (a new "Rust lanes' disk (T-4717)" line)
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_cargo_disk 2>&1 | tail -30` → ✗ exit 1 · Ran 40 tests in 10.3s (5 jobs, 8 at a time; slowest: ThePrune 1s, TheLaneConfig 1s, DoctorAndTidyNameThem 1s; cpu 8.8 s) / FAILED (5 classes: test_cargo_disk.ThePrune, test_cargo_disk.TheLaneConfig, test_cargo_disk.DoctorAndTidyNameThem, test_cargo_disk.TheLaneOwnTarget, test_cargo_disk.TheCap) [ran] [tree 40a22bde66c3] [world c30dcdb9a4] (2026-11-15T15:06:12Z)
- (ac 1) `python3 plugin/tests/run.py test_cargo_disk 2>&1 | tail -60` → ✗ exit 1 · Ran 40 tests in 15.4s (5 jobs, 8 at a time; slowest: ThePrune 2s, TheLaneConfig 2s, DoctorAndTidyNameThem 1s; cpu 8.4 s) / FAILED (1 classes: test_cargo_disk.DoctorAndTidyNameThem) [ran] [tree c5b01c3c0b3e] [world c30dcdb9a4] (2026-11-15T15:11:21Z)
- (ac 1) `python3 plugin/tests/run.py test_cargo_disk` → exit 0 · Ran 41 tests in 11.9s (5 jobs, 8 at a time; slowest: ThePrune 1s, TheLaneConfig 1s, DoctorAndTidyNameThem 1s; cpu 9.2 s) / OK [ran] [tree e5e97cb34b0a] [world c30dcdb9a4] (2026-11-15T15:14:08Z)
- (step 1) `python3 plugin/tests/run.py test_cargo_disk` → exit 0 · Ran 41 tests in 11.9s (5 jobs, 8 at a time; slowest: ThePrune 1s, TheLaneConfig 1s, DoctorAndTidyNameThem 1s; cpu 9.2 s) / OK [ran] [tree e5e97cb34b0a] [world c30dcdb9a4] (2026-11-15T15:14:08Z)
- (step 1) `python3 plugin/tests/run.py test_cargo_disk` → exit 0 · Ran 5 tests in 6.1s (1 jobs, 8 at a time; slowest: TheLaneOwnTarget 0s; cpu 5.5 s); 36 more green in the cache / OK [ran] [tree 183479f76ded] [world c30dcdb9a4] (2026-11-15T15:33:51Z)
- (ac 1) `python3 plugin/tests/run.py test_cargo_disk` → ✗ exit 1 · Ran 62 tests in 10.0s (5 jobs, 8 at a time; slowest: DoctorAndTidyNameThem 2s, ThePrune 1s, TheLaneConfig 1s; cpu 10.0 s) / FAILED (1 classes: test_cargo_disk.ThePrune) [ran] [tree 59ef998c47fa] [world c30dcdb9a4] (2026-11-15T15:52:02Z)
- (ac 1) `python3 plugin/tests/run.py test_cargo_disk` → ✗ exit 1 · Ran 62 tests in 7.7s (5 jobs, 8 at a time; slowest: DoctorAndTidyNameThem 2s, TheLaneConfig 1s, ThePrune 1s; cpu 8.9 s) / FAILED (1 classes: test_cargo_disk.ThePrune) [ran] [tree 244d333c6bc2] [world c30dcdb9a4] (2026-11-15T15:52:24Z)
- (ac 1) `python3 plugin/tests/run.py test_cargo_disk` → ✗ exit 1 · Ran 48 tests in 7.2s (3 jobs, 8 at a time; slowest: DoctorAndTidyNameThem 1s, TheLaneConfig 1s, ThePrune 1s; cpu 8.0 s); 14 more green in the cache / FAILED (1 classes: test_cargo_disk.ThePrune) [ran] [tree 6f67b3037742] [world c30dcdb9a4] (2026-11-15T15:52:44Z)
- (ac 1) `python3 plugin/tests/run.py test_cargo_disk` → exit 0 · Ran 60 tests in 14.5s (4 jobs, 8 at a time; slowest: TheLaneConfig 8s, DoctorAndTidyNameThem 2s, TheLaneOwnTarget 1s; cpu 9.4 s); 2 more green in the cache / OK [ran] [tree ff8a6cf9476a] [world c30dcdb9a4] (2026-11-15T15:53:15Z)
- (step 1) `python3 plugin/tests/run.py test_cargo_disk` → exit 0 · Ran 0 tests in 2.5s (0 jobs, 8 at a time; slowest: ; cpu 2.3 s); 62 more green in the cache / OK [ran] [tree 9aad75f7f97c] [world c30dcdb9a4] (2026-11-15T16:02:59Z)
- (audit intent) `one reviewer pass on the diff, then the builder's round on its seven findings` → the ask was that a Rust project's lanes stop filling the disk: lanes now build into the one shared target through a marked config in the lanes' parent folder, the cache is capped and pruned oldest-first, a landed lane's proven cargo target goes, doctor and tidy name the folders [tree fad6560d6949] (2026-11-15T16:26:49Z)
- (audit adversary) `reviewer pressed on what the prune and the lane cleanup can delete` → blocker fixed: a lane's target is removed only with cargo's CACHEDIR.TAG and nothing tracked in it; every prune removal is checked to lie under the registered cache root after resolving links, the root itself excluded; no info/exclude edit; path written as a TOML literal [tree fad6560d6949] (2026-11-15T16:26:49Z)
- (audit edge) `reviewer findings on in-use entries and cost` → a profile whose .cargo-lock is held is skipped in all stages, holders re-read per stage; no per-Bash-call hook work; an off switch SAMPO_CARGO_SHARED=0; last use rests on mtime on noatime mounts and the lock probe is tested with fake files only [tree fad6560d6949] (2026-11-15T16:26:49Z)
- (ac 1) `python3 plugin/tests/run.py test_cargo_disk` → exit 0 · Ran 0 tests in 3.7s (0 jobs, 8 at a time; slowest: ; cpu 3.0 s); 62 more green in the cache / OK [ran] [tree b0bfebe5dc22] [world c30dcdb9a4] (2026-11-15T18:11:03Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c7f7faeb2)` → as recorded before the merge, after lane tip c7f7faeb2 [tree b0bfebe5dc22] (2026-11-15T18:11:03Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c7f7faeb2)` → as recorded before the merge, after lane tip c7f7faeb2 [tree b0bfebe5dc22] (2026-11-15T18:11:03Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c7f7faeb2)` → as recorded before the merge, after lane tip c7f7faeb2 [tree b0bfebe5dc22] (2026-11-15T18:11:03Z)
## Log
- 2026-11-15T13:59:41Z created
- 2026-11-15T14:43:30Z planned: it has criteria and steps
- 2026-11-15T15:00:00Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4717.builder.md
- 2026-11-15T15:00:19Z focused
- 2026-11-15T15:00:19Z predicted from its closes: 34 min, 1 attempt(s)
- 2026-11-15T15:34:08Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-15T16:03:15Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-15T16:07:45Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-15T18:08:31Z merged worktree-agent-af07525dd7e0a7ad4 in merge train
- 2026-11-15T18:11:43Z done
- 2026-11-15T18:11:52Z committed 6a004a479 (1 file)
- 2026-11-15T18:11:57Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-af07525dd7e0a7ad4
- 2026-11-15T18:35:18Z verified: the full suite is green on 178fdfa34, which contains 178fdfa34
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4575 [FEATURE M, done, 2 steps] FEATURE: builder lanes of a Rust project each compile into their own target folder… — lesson: A per-lane build cache multiplies disk by…
- T-4655 [PERFORMANCE S, done, 1 steps] Lanes each keep their own Python bytecode: 949 MB of *.pyc across the worktrees in… — lesson: A cache removed by a sweep must be li…
- T-4543 [FEATURE M, active, 2 steps] FEATURE: disk pressure is invisible until it breaks work: on 2026-11-12 free space fell…
- decision 2026-11-14: Disk at 100% (1.5 GB free) stopped the merge train: freed 4 GB with sampo tidy --apply, sampo lane rm on 10 clean lanes already on the trunk, and gi…
- similar finished tasks took 1–2 steps
## Close fields
CHANGELOG: A Rust lane's own cargo commands now build into the project's one shared target through a git-excluded lane `.cargo/config.toml`, the shared cache has a cap with an oldest-first prune under `sampo tidy --apply`, a landed lane's own `target/` is removed, and doctor and tidy name these folders with sizes (T-4717).
TITLE: A Rust lane builds into the shared target, the cache has a cap and a prune, a landed lane's target goes (T-4717)
LESSON: An env var the brief asks the builder to export never reaches the builder's own commands. Put the setting where the tool reads it by itself (a config in the working tree), and when a process renames env prefixes at start, read the name the code sees, not the one a test sets.
NUMBERS: none: the work stops a 36 GB per-lane target growth and caps the cache at 40 GB; no real project's disk was measured (tests use fake files).
DOCS: docs/map/files-lib-4.md (a new "Rust lanes' disk (T-4717)" line)
## Measurements
none: the work stops a 36 GB per-lane target growth and caps the cache at 40 GB; no real project's disk was measured (tests use fake files).
## Lessons
- An env var the brief asks the builder to export never reaches the builder's own commands. Put the setting where the tool reads it by itself (a config in the working tree), and when a process renames env prefixes at start, read the name the code sees, not the one a test sets.
## Files touched
- plugin/tests/test_cargo_disk.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/hooks.py
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/tidy.py
- plugin/lib/sampo/doctor.py
- docs/map/files-lib-4.md
- plugin/tests/run.py
- plugin/tests/test_lane_cargo_target.py
- plugin/tests/test_disk_pressure.py
