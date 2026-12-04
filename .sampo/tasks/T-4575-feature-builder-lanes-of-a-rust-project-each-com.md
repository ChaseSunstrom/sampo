---
id: T-4575
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-13T17:07:57Z
updated: 2026-11-22T05:24:48Z
builder: 2026-11-14T00:09:22Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|14205|23607949
lane: ~/.claude/foreman/.claude/worktrees/agent-acb0983ba6d739ae5
lane_branch: worktree-agent-acb0983ba6d739ae5
base: a5dcfc7d0611b64f795cee8e0c8e25b7ea1164d3
base_tree: 9053497bdd4c45af0ec2d990085616e78aa90989
predict_minutes: 48
predict_attempts: 1
plan0_at: 2026-11-14T00:09:46Z
plan0_scope: []
builder_returned: 2026-11-14T00:44:46Z
lane_stop: merged 2026-11-14T01:36:28Z
lane_verified: a29f7fb8cbbfcb539db56c2ac0ad433b97648739
verified: strong
---
# FEATURE: builder lanes of a Rust project each compile into their own target folder…
## Raw request
> FEATURE: builder lanes of a Rust project each compile into their own target folder (kith, 2026-11-13: lane worktrees grew 8.6 GB to 15 GB in 40 minutes and twice took the disk to 99%); a lane of a project with a Cargo.toml gets one shared CARGO_TARGET_DIR in its brief and environment, and sampo doctor's disk line names lane build output among what can be freed
## Interpretation
Reading 1 (chosen): a builder lane is a git worktree; in a Rust project each lane's cargo build writes its own target/ folder (kith, 2026-11-13: lane worktrees grew 8.6 GB to 15 GB in 40 minutes, the disk hit 99% twice). A lane of a project whose root holds a Cargo.toml gets one shared CARGO_TARGET_DIR: named in the builder brief (sampo lane brief) as the line to export before any cargo command, set in the environment Sampo itself gives lane commands (lane verify, the train's gate, headless lanes), placed under the project's state or cache folder (never inside the repo), and sampo doctor's disk line counts lane build output (target folders inside lane worktrees, and the shared one) among what can be freed. Reading 2 (ruled out): delete lane target folders on a timer; builds would recompile from nothing and the space returns in minutes. Reading 3 (ruled out): sccache; a new dependency the user did not ask for.
## Assumptions (confidence)
## Acceptance criteria
- [x] a lane brief of a project with a Cargo.toml names one shared CARGO_TARGET_DIR outside the repo, lane commands Sampo spawns carry it (an existing value is kept), a project without a Cargo.toml gets neither, and sampo doctor's disk line counts lane build output — verify with `python3 plugin/tests/run.py test_lane_cargo_target`
## Non-goals
No deleting of anyone's build output unasked (doctor names it, sampo tidy frees it only with --apply as today); no Rust toolchain needed by the tests; no setting for projects without a Cargo.toml.
## Approach (options → choice → why)
1) use what exists: lanes.py's brief text and its lane environment, doctor's disk line, tidy's lane cleanup; add a project trait 'has Cargo.toml' read at brief time, the env var where lane commands are spawned, the brief line, doctor's figure. Measure: on a fixture Rust-shaped project (a Cargo.toml only; no cargo run needed) the brief carries the line and the lane env carries the variable; doctor names N MB of lane build output on a fixture with target folders. Likely outcome: kith's lanes share one target folder (cargo locks it, builds queue rather than duplicate); fails if: two lanes on different branches thrash each other's incremental cache, in which case the shared folder is per project plus the lane's profile name is left to cargo (documented), and the brief says builds may wait on cargo's lock. 2) a symlink target -> shared folder in each lane. Likely outcome: works with tools that ignore the env; fails if: git sees the symlink as an untracked file. 3) do less: doctor only reports it. Likely outcome: the user sees the cause; fails if: the disk still fills. Choice 1 (80%): the env var is cargo's own mechanism and needs no file in the lane.
## Risks and rollback
Risk: a user's own CARGO_TARGET_DIR is overridden; an existing value in the environment or in .cargo/config.toml's build.target-dir is kept and said. Rollback: revert the commit.
Blast radius (sampo graph blast): unknown, no co-change history for plugin/tests/test_lane_cargo_target.py.
## Execution prompt
## Steps
1. [x] read lanes.py's brief and where lane commands get their environment, doctor's disk line; failing tests in plugin/tests/test_lane_cargo_target.py on fixture projects
2. [x] the trait, the env, the brief line, doctor's figure; map note in a docs/map shard
## Resume here
<!-- auto -->
- 2026-11-14T00:18:35Z step 1/2: read lanes.py's brief and where lane commands get their environment, doctor's disk line; failing tests in plugin/tests/test_lane_cargo_target.py on fixture projects
- git: worktree-agent-acb0983ba6d739ae5; 4 uncommitted: plugin/lib/sampo/core.py, plugin/lib/sampo/doctor.py, plugin/lib/sampo/lanes.py, plugin/tests/test_lane_cargo_target.py
- touched since last checkpoint: plugin/tests/test_lane_cargo_target.py, plugin/lib/sampo/core.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/doctor.py
## Docs impact
docs/map/files-lib-4.md
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lane_cargo_target 2>&1 | tail -30` → ✗ exit 1 · Ran 20 tests in 103.4s (4 jobs, 8 at a time; slowest: WhatTheUserSet 1s, TheSharedFolder 1s, DoctorCountsLaneBuildOutput 1s; cpu 5.4 s; waited 232 s for a slot) / FAILED (2 classes: test_lane_cargo_target.DoctorCountsLaneBuildOutput, test_lane_cargo_target.TheSharedFolder) [ran] [tree 22cc098ff4b1] [world c30dcdb9a4] (2026-11-14T00:18:35Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_cargo_target 2>&1 | head -60` → ✗ exit 1 · Ran 20 tests in 23.7s (4 jobs, 8 at a time; slowest: WhatTheUserSet 1s, TheSharedFolder 1s, DoctorCountsLaneBuildOutput 1s; cpu 5.0 s; waited 59 s for a slot) / FAILED (1 classes: test_lane_cargo_target.DoctorCountsLaneBuildOutput) [ran] [tree 8a16ac6e107e] [world c30dcdb9a4] (2026-11-14T00:20:01Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_cargo_target 2>&1 | head -40` → exit 0 · Ran 13 tests in 8.9s (2 jobs, 8 at a time; slowest: WhatTheUserSet 1s, DoctorCountsLaneBuildOutput 1s; cpu 5.7 s); 7 more green in the cache / OK [ran] [tree 5305878192cd] [world c30dcdb9a4] (2026-11-14T00:20:37Z)
- (step 1) `python3 plugin/tests/run.py test_lane_cargo_target 2>&1 | head -40` → exit 0 · Ran 13 tests in 8.9s (2 jobs, 8 at a time; slowest: WhatTheUserSet 1s, DoctorCountsLaneBuildOutput 1s; cpu 5.7 s); 7 more green in the cache / OK [ran] [tree 5305878192cd] [world c30dcdb9a4] (2026-11-14T00:20:37Z)
- (step 1) `python3 plugin/tests/run.py test_lane_cargo_target -k TheSharedFolder` → exit 0 · Ran 5 tests in 2.1s (1 jobs, 8 at a time; slowest: TheSharedFolder 1s; cpu 1.0 s) / OK [ran] [tree 90dbbca0aed0] [world c30dcdb9a4] (2026-11-14T00:21:11Z)
- (step 2) `python3 plugin/tests/run.py test_lane_cargo_target` → exit 0 · Ran 9 tests in 75.9s (3 jobs, 8 at a time; slowest: WhatTheUserSet 1s, AProjectWithoutCargo 0s; cpu 5.6 s; waited 92 s for a slot); 6 more green in the cache; joined 1 (5 tests green in a run beside this one) / OK [ran] [tree 1170f79e689f] [world c30dcdb9a4] (2026-11-14T00:22:30Z)
- (audit intent) `read core.cargo_target, the run_command hook and the builder's report at the lane tip against kith's lanes filling the disk` → pass: a lane of a Cargo.toml project gets one shared target folder under Sampo's cache, in the brief and in spawned commands; the user's own setting is kept and said [tree 9053497bdd4c] (2026-11-14T01:11:11Z)
- (audit edge) `walked: no Cargo.toml, env already set (both names), build.target-dir in project, lane or cargo-home config, a submodule's .git file, an unreadable config, a Mock project` → pass: none is overridden; a failed read leaves the environment as it was [tree 9053497bdd4c] (2026-11-14T01:11:11Z)
- (audit adversary) `merged the trunk; the builder's final run was green but for test_run_orphan, which I ran on the trunk and in the lane: OK both (a timing test under load 68)` → pass: 601 tests green in the builder's run; orphan test OK alone on both trees [tree 9053497bdd4c] (2026-11-14T01:11:11Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_cargo_target` → exit 0 · Ran 0 tests in 2.2s (0 jobs, 8 at a time; slowest: ; cpu 2.0 s); 20 more green in the cache / OK [ran] [tree 8b2510e7d24b] [world c30dcdb9a4] (2026-11-14T01:56:11Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5e78bd598)` → as recorded before the merge, after lane tip 5e78bd598 [tree 8b2510e7d24b] (2026-11-14T01:56:11Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5e78bd598)` → as recorded before the merge, after lane tip 5e78bd598 [tree 8b2510e7d24b] (2026-11-14T01:56:11Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5e78bd598)` → as recorded before the merge, after lane tip 5e78bd598 [tree 8b2510e7d24b] (2026-11-14T01:56:11Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 1 unproven [ran] [tree cee9961689ce] [world c30dcdb9a4] (2026-11-22T05:24:27Z)
- (audit intent) `fm-reviewer (Sonnet) read each task's merge diff on trunk foreman/build on 2026-11-22, read-only, findings verified against the code; LOW findings captured or noted in the lens` → approve [tree cee9961689ce] (2026-11-22T05:24:27Z)
- (audit adversary) `fm-reviewer (Sonnet) read each task's merge diff on trunk foreman/build on 2026-11-22, read-only, findings verified against the code; LOW findings captured or noted in the lens` → approve with nits: LOW a repo-controlled target-dir value reaches the lane brief unsanitized (captured) [tree cee9961689ce] (2026-11-22T05:24:27Z)
- (audit edge) `fm-reviewer (Sonnet) read each task's merge diff on trunk foreman/build on 2026-11-22, read-only, findings verified against the code; LOW findings captured or noted in the lens` → approve: main_worktree is one git call per run_command, not on a hook path [tree cee9961689ce] (2026-11-22T05:24:27Z)
## Log
- 2026-11-13T17:07:57Z created
- 2026-11-14T00:09:20Z planned: it has criteria and steps
- 2026-11-14T00:09:22Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4575.builder.md
- 2026-11-14T00:09:46Z focused
- 2026-11-14T00:09:46Z predicted from its closes: 48 min, 1 attempt(s)
- 2026-11-14T00:21:03Z focused
- 2026-11-14T00:44:47Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-14T01:36:28Z merged worktree-agent-acb0983ba6d739ae5 in merge train
- 2026-11-14T01:56:04Z verified: the full suite is green on 04f8bf347, which contains a29f7fb8c
- 2026-11-14T02:04:14Z done
- 2026-11-14T02:04:18Z committed 62b1e6db6 (2 files)
- 2026-11-22T05:24:47Z done
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4543 [FEATURE M, active, 2 steps] FEATURE: disk pressure is invisible until it breaks work: on 2026-11-12 free space fell…
- T-3704 [FIX M, done, 1 steps] Agents never need rm for Sampo's own bookkeeping, and doctor names the prompts Claude Code itself will raise: a hook allow can't override C…
- T-4268 [PERFORMANCE M, done, 5 steps] Tests cost part B (T-4266): a red run leaves a record; the per-class times are shared by every worktree — lesson: A record shared a…
- decision 2026-11-08: [costly] Parked T-3926 at a one-way, ambiguous step: implement sampo safe / safe off (cli verb reusing serve.panic_stop and c.set_panic; land/train …
- similar finished tasks took 1–5 steps
## Close fields
CHANGELOG: A Rust project's builder lanes now share one CARGO_TARGET_DIR outside the repo, named in the builder brief and set for the commands Sampo spawns (a value the user set is kept), and sampo doctor's disk line counts lane build output (T-4575)
TITLE: Rust lanes share one cargo target folder; doctor counts lane build output (T-4575)
LESSON: A per-lane build cache multiplies disk by the lane count; give it one shared home outside the repo, set it where Sampo spawns commands, keep the user's own setting, and make the disk report name it.
NUMBERS: none: the disk saving depends on the project's builds; the tests use fixtures with a Cargo.toml only
DOCS: docs/map/files-lib-4.md
## Measurements
none: the disk saving depends on the project's builds; the tests use fixtures with a Cargo.toml only
## Lessons
- A per-lane build cache multiplies disk by the lane count; give it one shared home outside the repo, set it where Sampo spawns commands, keep the user's own setting, and make the disk report name it.
- A per-lane build cache multiplies disk by the lane count; give it one shared home outside the repo, set it where Sampo spawns commands, keep the user's own setting, and make the disk report name it.
## Files touched
- plugin/tests/test_lane_cargo_target.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/doctor.py
- docs/map/files-lib-4.md
- plugin/tests/briefs-closed.json
