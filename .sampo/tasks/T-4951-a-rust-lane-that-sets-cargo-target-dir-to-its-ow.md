---
id: T-4951
type: FIX
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-18T05:21:36Z
updated: 2026-11-19T16:29:20Z
rival_at: 2026-11-18T12:28:38Z
rival_split: true
base: fdf50b3b0d21fdb1db6d19c8e42cf4a5f22654ba
base_tree: 5594a56bf9146ca87688e933fa36dfbf583832d4
predict_minutes: 68
predict_attempts: 1
plan0_at: 2026-11-18T12:29:20Z
plan0_scope: []
group: cargo target folders growing disk
lane_stop: merged 2026-11-19T12:23:29Z
verified: strong
lane_verified: a8c1171dbd5dfcd39e3892045d311f3b61bd9863
---
# A Rust lane that sets CARGO_TARGET_DIR to its own worktree builds a second copy beside…
## Raw request
> A Rust lane that sets CARGO_TARGET_DIR to its own worktree builds a second copy beside Sampo's per-lane cargo folder (kith 2026-11-17: 13 worktrees held 79 GB of target/ plus 54 GB in cargo-lanes, / fell 78 → 45 GB free in an hour); sampo tidy only reports it as info (lane_target). Warn at the command (a PreToolUse note when a lane's cargo command or env sets CARGO_TARGET_DIR inside the worktree), and make tidy --apply remove a finished lane's own target/ when its cargo-lanes folder exists
## Interpretation
Reading 1 (chosen): two parts. (a) At the command: a Bash command in a Rust lane that runs cargo with CARGO_TARGET_DIR pointing inside the worktree (or a bare cargo with no Sampo folder in its env) gets a PreToolUse note naming the lane's own folder and the export line; never a block. (b) In tidy --apply: a lane that stays (not landed) whose own cargo-lanes folder exists and whose target/ is cargo's output, held by no process and no running build, loses its target/ (rebuildable; the lane's folder holds the same build). Reading 2: block the command instead of a note (rejected: the user's own CARGO_TARGET_DIR choice stands everywhere else, and a block costs a builder a turn).
## Assumptions (confidence)
## Acceptance criteria
- [x] A Bash command in a Rust lane that runs cargo with CARGO_TARGET_DIR (or --target-dir) inside the worktree, or a bare cargo with no target folder set and no lane cargo config in place, gets one PreToolUse note naming the lane's own folder and the export line; never a refusal; nothing for the main checkout, a non-Rust project, the lane's own folder or the user's own choice — verify with `python3 plugin/tests/run.py test_cargo_lanes -k CargoNote`
- [x] sampo tidy --apply removes the own target/ of a finished lane that stays (its work waits on a merge) when the lane's cargo-lanes folder exists, the folder is cargo's output and no process or build holds it; a dry tidy names it with its size as an APPLY item (not info), a held one is a DECIDE item saying why, a lane still building keeps it, and doctor's disk line counts it as freeable — verify with `python3 plugin/tests/run.py test_cargo_disk -k LaneOwnTarget`
- [x] The cargo, tidy and hook-note suites stay green — verify with `python3 plugin/tests/run.py test_cargo_lanes test_cargo_disk test_lane_cargo_target test_tidy test_self_match_wait test_first_note`
## Non-goals
## Approach (options → choice → why)
1) use what exists: drop_lane_target (lanes.py ~4985: proven cargo output, held and running-build checks) and _lane_targets already find and remove a lane's target/; tidy reports them as info only. Call drop_lane_target from tidy --apply for the rows whose cargo_folder(slug, lane) exists, and add a _cargo_note builder beside _self_wait_note in hooks' PreToolUse notes. Likely outcome: kith's 79 GB of worktree target/ goes at the next tidy and builders hear the export line at the command; fails if a lane mid-build without cargo in the process list loses its target/ (only a rebuild). 2) do less: only the tidy part. Likely outcome: space comes back but the next bare cargo builds it again; fails on the cause. 3) block a cargo command that targets the worktree. Fails: a block costs the builder a turn and overrides what the user may choose. 4) write the lane .cargo/config.toml even when git doesn't ignore it. Fails: a git add -A would commit Sampo's file into the user's repo. Choice 1 (80%): both halves reuse checked code; the note says the line once a session.
## Risks and rollback
## Execution prompt
## Steps
1. [x] Failing tests: CargoNote (hooks note) and LaneOwnTarget (tidy apply)
2. [x] _cargo_note builder; tidy --apply drops the target/ of lanes with a cargo folder; doctor counts it
3. [x] Suites green; adversary and edge audits (never a main checkout's target, never one held)
## Resume here
## Docs impact
docs/map/files-lib-5.md (Rust lanes' own ./target)
## Verification evidence
- `python3 plugin/tests/run.py test_cargo_lanes -k CargoNote` → ✗ exit 1 · Ran 5 tests in 2.9s (1 jobs, 8 at a time; slowest: CargoNote 0s; cpu 2.8 s) / FAILED (1 classes: test_cargo_lanes.CargoNote) (start tree + this task's tests) [ran] [tree 09a6793a996b] [world c30dcdb9a4] (2026-11-18T12:38:41Z)
- `python3 plugin/tests/run.py test_cargo_lanes -k CargoNote` → exit 0 · Ran 5 tests in 1.0s (1 jobs, 8 at a time; slowest: CargoNote 0s; cpu 0.8 s) / OK [ran] [tree 09a6793a996b] [world c30dcdb9a4] (2026-11-18T12:38:41Z)
- (step 1) `python3 plugin/tests/run.py test_cargo_disk -k LaneOwnTarget` → exit 0 · Ran 4 tests in 1.0s (1 jobs, 8 at a time; slowest: LaneOwnTarget 0s; cpu 0.9 s) / OK [ran] [tree 09a6793a996b] [world c30dcdb9a4] (2026-11-18T12:38:57Z)
- (step 2) `python3 plugin/tests/run.py test_cargo_lanes -k CargoNote` → exit 0 · Ran 5 tests in 1.0s (1 jobs, 8 at a time; slowest: CargoNote 0s; cpu 0.8 s) / OK [ran] [tree 09a6793a996b] [world c30dcdb9a4] (2026-11-18T12:38:59Z)
- (step 3) `python3 plugin/tests/run.py test_cargo_lanes test_cargo_disk test_lane_cargo_target test_tidy test_self_match_wait test_first_note` → exit 0 · Ran 62 tests in 13.5s (16 jobs, 8 at a time; slowest: DecisionSunset.test_a_past_sunset_is_expired_in_tidy_and_the_digest_lists_every_decision 6s, DecisionSunset.test_a_costly_decision_is_listed_once_in_the_digest 3s, Lanes 2s; cpu 21.3 s); 213 more green in the cache / OK [ran] [tree 09a6793a996b] [world c30dcdb9a4] (2026-11-18T12:39:13Z)
- (step 1) `python3 plugin/tests/run.py test_cargo_disk -k LaneOwnTarget` → exit 0 · Ran 7 tests in 1.3s (1 jobs, 8 at a time; slowest: LaneOwnTarget 1s; cpu 1.1 s) / OK [ran] [tree 83fdf50a6c20] [world c30dcdb9a4] (2026-11-18T12:41:45Z)
- (step 2) `python3 plugin/tests/run.py test_cargo_lanes -k CargoNote` → exit 0 · Ran 5 tests in 1.0s (1 jobs, 8 at a time; slowest: CargoNote 0s; cpu 0.8 s) / OK [ran] [tree 83fdf50a6c20] [world c30dcdb9a4] (2026-11-18T12:41:46Z)
- (step 3) `python3 plugin/tests/run.py test_cargo_lanes test_cargo_disk test_lane_cargo_target test_tidy test_self_match_wait test_first_note` → exit 0 · Ran 243 tests in 19.4s (43 jobs, 8 at a time; slowest: StalePlans.test_an_untracked_scope_file_newer_than_the_plan_flags_a_replan_until_a_log_line_says_it_was_reread 10s, DeferredTriage.test_edge_cases 7s, DeferredTriage.test_old_with_a_dead_scope_is_drop_a_due_one_is_do_and_the_rest_ask_and_nothing_changes 7s; cpu 54.5 s; waited 10 s of 19 s wall for a slot (50%), 10 s summed over jobs); 35 more green in the cache / OK [ran] [tree 83fdf50a6c20] [world c30dcdb9a4] (2026-11-18T12:42:06Z)
- `sampo check: fm doctor; python3 plugin/tests/e2e/roundtrip.py; python3 plugin/tests/bench_hooks.py --runs 20; claude plugin test mods/foreman-ui; python3 plugin/tests/run.py; fm replay; python3 -I plugin/lib/sampo/workflowlint.py` → ✗ exit 1 · 2 of 7 failed: test_accept_batch.Outcome, test_accept_check.Listed, test_accept_harness.Trunk, test_affected_rules.AffectedRules, test_affected_symbols.AffectedSymbols.test_a_change_not_told_by_function_selects_every_test_that_ran_the_file, test_affected_symbols.AffectedSymbols.test_a_changed_constant_selects_the_tests_that_ran_a_function_reading_it, test_affected_symbols.AffectedSymbols.test_a_changed_decorator_line_names_the_decorated_function, test_affected_symbols.AffectedSymbols.test_a_changed_default_names_its_function, test_affected_symbols.AffectedSymbols.test_a_changed_impo [ran] [tree 83fdf50a6c20] [world c30dcdb9a4] (2026-11-18T13:34:26Z)
- (audit intent) `read the three criteria and kith's report (79 GB of lanes' own ./target beside their cargo folders) against the diff` → met: a cargo build into the worktree gets one note naming the lane's folder and the export (bare, CARGO_TARGET_DIR or --target-dir inside, relative or $PWD forms), never a refusal; tidy --apply takes a finished lane's ./target only with its cargo folder; doctor counts it freeable, not kept; suites green [tree 83fdf50a6c20] (2026-11-18T13:36:11Z)
- (audit adversary) `one fm-reviewer pass on the deletion half (main checkout, a lane still building, links, another project, a lane in use), then rows run as tests` → held after fixes: the reviewer found 4 (a session standing in a finished lane, a lane an open task still names, one unreadable open-file view re-read per lane, a timed-out removal blamed on a holder); all fixed test-first (3 new rows). Cleared by reading: the main checkout (worktree list [1:] plus the lane-home prefix), links (_cargo_output and the realpath test), other projects (slug-keyed folders) [tree 83fdf50a6c20] (2026-11-18T13:36:12Z)
- (audit edge) `a quoted mention, git commit -m text, cd to the main checkout, cd into a subfolder, $PWD and ${PWD}, an unresolvable $VAR value, the lane config in place with an override, the user's own config or variable, the off switch, no Cargo.toml, two spent lanes with an unreadable view` → a quoted or -m mention and a cd elsewhere say nothing; a subfolder cd still notes; $PWD forms resolve; any other $ or glob says nothing (never a guess); an override beats our config; the user's choice and the switch say nothing; one read of open files per run, every row then says why it stayed [tree 83fdf50a6c20] (2026-11-18T13:36:12Z)
- (audit intent) `the task's criteria, unchanged by the repair` → met: the repair touches only what train 5's gate named; the lane's own change is as accepted before [tree fe7be1c94e9e] (2026-11-19T06:49:25Z)
- (audit edge) `train 5 left-out repair: trunk merged, the train's failing classes rerun in the lane` → test_core.LazyPatterns and test_hooks.StageClock green with trunk merged [tree fe7be1c94e9e] (2026-11-19T06:49:25Z)
- (audit adversary) `read the lane's own diff against trunk (git diff foreman/build...lane), not the trunk merge` → the repair swaps re.compile for c.lazy with the same patterns and flags and adds one StageClock name; the flagged guard, install and hooks.json files came in with the trunk merge (T-5341); the lane's own diff adds no input path [tree fe7be1c94e9e] (2026-11-19T06:49:25Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_docs.PluginFiles test_left_out.LeftOut test_rename_aliases.RenameAliases test_run.EnvClassified` → self docs: MASTER.md lacks fm headroom · ✗ exit 1 · Ran 15 tests in 18.0s (3 jobs, 8 at a time; slowest: RenameAliases 7s, LeftOut 0s, EnvClassified 0s; cpu 14.9 s; waited 7 s of 18 s wall for a slot (39%), 9 s summed over jobs); 10 more green in the cache / OK [ran] [tree fe7be1c94e9e] [world c30dcdb9a4] (2026-11-19T13:38:26Z)
- (ac 1) `python3 plugin/tests/run.py test_cargo_lanes -k CargoNote` → exit 0 · Ran 5 tests in 7.1s (1 jobs, 8 at a time; slowest: CargoNote 2s; cpu 1.5 s) / OK [ran] [tree cfd215905b37] [world c30dcdb9a4] (2026-11-19T14:03:02Z)
- (ac 2) `python3 plugin/tests/run.py test_cargo_disk -k LaneOwnTarget` → exit 0 · Ran 7 tests in 11.5s (1 jobs, 8 at a time; slowest: LaneOwnTarget 2s; cpu 1.8 s; waited 7 s of 11 s wall for a slot (57%), 7 s summed over jobs) / OK [ran] [tree cfd215905b37] [world c30dcdb9a4] (2026-11-19T14:03:02Z)
- (ac 3) `python3 plugin/tests/run.py test_cargo_lanes test_cargo_disk test_lane_cargo_target test_tidy test_self_match_wait test_first_note` → exit 0 · Ran 48 tests in 470.2s (11 jobs, 8 at a time; slowest: DeferredTriage.test_edge_cases 30s, DeferredTriage.test_old_with_a_dead_scope_is_drop_a_due_one_is_do_and_the_rest_ask_and_nothing_changes 17s, Rollback 4s; cpu 40.2 s; waited 453 s of 470 s wall for a slot (96%), 2037 s summed over jobs); 250 more green in the cache / OK [ran] [tree cfd215905b37] [world c30dcdb9a4] (2026-11-19T14:03:02Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7ae69606a)` → as recorded before the merge, after lane tip 7ae69606a [tree cfd215905b37] (2026-11-19T14:03:02Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7ae69606a)` → as recorded before the merge, after lane tip 7ae69606a [tree cfd215905b37] (2026-11-19T14:03:02Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7ae69606a)` → as recorded before the merge, after lane tip 7ae69606a [tree cfd215905b37] (2026-11-19T14:03:02Z)
## Log
- 2026-11-18T05:21:36Z created
- 2026-11-18T05:23:17Z pointer: core.cargo_target (core.py ~2204) gives each Rust lane cache/cargo-lanes/<slug>/<lane> and returns (None, why) when the environment or a cargo config already chose a target dir, so a builder's CARGO_TARGET_DIR=$PWD/target wins and the per-lane folder is a second copy; lanes.py has _lane_targets (~4479), drop_lane_target (~4985, used at ~5199 when a lane goes) and tidy's lane_target info row (~5301); fmguard.py ~8688 already parses CARGO_TARGET_DIR= in shell text (the export-to-path rule), so a lane note can reuse that parser
- 2026-11-18T12:20:43Z set tier=M
- 2026-11-18T12:20:51Z planned: it has criteria and steps
- 2026-11-18T12:21:03Z criterion 3 verify: `python3 plugin/tests/run.py test_cargo_lanes test_cargo_disk test_lane_cargo_target test_tidy test_hooks_notes` → `python3 plugin/tests/run.py test_cargo_lanes test_cargo_disk test_lane_cargo_target test_tidy test_self_match_wait test_first_note`
- 2026-11-18T12:28:20Z lane: ~/.claude/foreman.lanes/T-4951 on foreman/T-4951
- 2026-11-18T12:29:20Z focused
- 2026-11-18T12:29:20Z predicted from its closes: 68 min, 1 attempt(s)
- 2026-11-18T12:37:12Z criterion 2 text: sampo tidy --apply removes the own target/ of a lane that stays when the lane's cargo-lanes folder exists, the folder is cargo's output and no process or build holds it; a dry tidy names it with its size (a warn, not info), and doctor's disk line counts it as freeable → sampo tidy --apply removes the own target/ of a finished lane that stays (its work waits on a merge) when the lane's cargo-lanes folder exists, the folder is cargo's output and no process or build holds it; a dry tidy names it with its size as an APPLY item (not info), a held one is a DECIDE item saying why, a lane still building keeps it, and doctor's disk line counts it as freeable
- 2026-11-18T12:37:12Z steer: AC2 names an APPLY item (tidy's severity for what --apply removes; a warn reads DECIDE) and the finished-lane gate the rival read adopted
- 2026-11-19T04:54:29Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py on 598 affected test module(s), failing test_core.LazyPatterns, test_exam.LanesKind, test_hooks.StageClock, test_map_room.MapRoom, test_run.EnvClassified; blamed: bisection, 5 probe(s) of only test_core.LazyPatterns, test_exam.LanesKind, test_hooks.StageClock, test_map_room.MapRoom, 1 left out
    
    ----------------------------------------------------------------------
    Ran 1 test in 0.049s
    
    FAILED (failures=1)
    
      failed class: test_exam.LanesKind.test_kind_lanes_the_drill_recovers_every_stop_by_its_cause_with_the_stub_s_work_kept
      failed class: test_hooks.StageClock
      failed class: test_map_room.MapRoom
      failed class: test_core.LazyPatterns
      failed class: test_run.EnvClassified
    
    Ran 10410 tests in 1792.4s (4431 jobs, 8 at a time; slowest: Rendered 116s, Compare 114s, Worker 104s; cpu 6203.1 s; waited 1763 s of 1792 s wall for a slot (98%), 6177 s summed over jobs; left free slots to others: fair share 165 s of 1792 s wall); 2093 more green in the cache
    
    FAILED (5 classes: test_exam.LanesKind.test_kind_lanes_the_drill_recovers_every_stop_by_its_cause_with_the_stub_s_work_kept, test_hooks.StageClock, test_map_room.MapRoom, test_core.LazyPatterns, test_run.EnvClassified)
- 2026-11-19T06:47:41Z train 5 left it out; repaired 2026-11-19: trunk merged in, test_core.LazyPatterns and test_hooks.StageClock green with trunk merged
- 2026-11-19T06:49:25Z check started on 7ae69606a (pid 995457, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-4951.log)
- 2026-11-19T07:04:01Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-19T12:23:29Z merged foreman/T-4951 in merge train
- 2026-11-19T13:38:27Z its lane's check is red: no failing class recorded (tip 7ae69606a; no retry until the tip moves)
- 2026-11-19T14:03:20Z done
- 2026-11-19T14:03:26Z committed bbc3e8835 (1 file)
- 2026-11-19T14:03:39Z lane removed: ~/.claude/foreman.lanes/T-4951
- 2026-11-19T16:29:20Z verified: the full suite is green on 787233b4a, which contains a8c1171db
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Two coupled changes in Sampo's lane tooling: (a) a PreToolUse warning in `plugin/lib/fmhooks.py` / `fmguard.py` when a lane's Bash cargo command or env sets `CARGO_TARGET_DIR` to a path inside the lane's worktree, and (b) `sampo tidy --apply` in `plugin/lib/sampo/cli.py` deleting a finished lane's …
- Narrower: only the tidy half (the disk reclaim), treating the warning as optional. The incident was disk exhaustion, and tidy is the remediation.
- Broader: prevent the duplicate at the source, i.e. have Sampo inject/override `CARGO_TARGET_DIR` to the cargo-lanes folder for lane commands rather than just warning. The request says "warn", so this is less likely.
- "Inside the worktree" could include a relative `CARGO_TARGET_DIR=target`, or a `--target-dir` flag, or `.cargo/config.toml` `build.target-dir`, not only the literal env var. The request names only the command and env.
Approaches:
- Extend the existing `lane_target` check in the tidy code in `plugin/lib/sampo/cli.py`: reuse its detection to decide the `--apply` action, gated on lane state being finished and the cargo-lanes dir existing. Add a PreToolUse branch in `fmhooks.py` that parses the Bash command for an inline `CARGO_T…
- Put the detection in one shared function (e.g. in `fmcore.py`) returning the offending path; tidy and the hook both call it. This keeps the two halves consistent, at the cost of touching the most-changed file.
- Hook-only warning plus tidy `--apply` as a separate subcommand-level cleanup pass that runs `shutil.rmtree` after a dry-run listing of bytes reclaimed, printed in the tidy report. Keeps the destructive path visibly separate from detection.
- Check lane env from the lane's recorded settings (not just the command text) so a `CARGO_TARGET_DIR` set in the session env is caught. This needs the hook to read the lane record, which adds a lookup on every Bash call and the `bench_hooks.py` latency budget matters.
Failure modes:
- `--apply` deletes a `target/` that is still in use or belongs to an unfinished lane: the "finished" test in the tidy code must use lane state, not mtime, and must handle a lane whose cargo process is still running. Also a `target/` that is a symlink into cargo-lanes must not be followed by `rmtree`…
- Path containment done by string prefix misses symlinks, `..`, relative values, `$PWD`/`$WORKTREE` expansions, so the warning is silently skipped. Conversely, a prefix match makes `/wt/lane1-extra` look inside `/wt/lane1`.
- The hook adds parse cost and false positives on every Bash call: `bench_hooks.py --runs 20` regresses, or the note fires on commands that merely mention the variable (`echo`, `grep CARGO_TARGET_DIR`) rather than cargo invocations, training agents to ignore it.
- Deleting `target/` when the cargo-lanes folder exists but is empty or belongs to a different lane or toolchain, so the lane loses its only build cache and the next build is a full rebuild; the existence check should compare the lane's own folder with non-trivial content.
## Dissent
- [x] rival reading: Two coupled changes in Sampo's lane tooling: (a) a PreToolUse warning in `plugin/lib/fmhooks.py` / `fmguard.py` when a lane's Bash cargo command or env sets `CARGO_TARGET_DIR` to a path inside the lane's worktree, and (b) `sampo tidy --apply` in `plugin/lib/sampo/cli.py` deleting a finished lane's … — answered: adopted: the plan's two halves; the note lives in hooks.py's PreToolUse note builders (fmhooks.py is a shim), not the guard: a note never refuses
- [x] rival reading: Narrower: only the tidy half (the disk reclaim), treating the warning as optional. The incident was disk exhaustion, and tidy is the remediation. — answered: rejected: the incident's cause is the command; without the note the next bare cargo rebuilds the 8-15 GB copy. The tidy half alone is the plan's 'do less' option
- [x] rival reading: Broader: prevent the duplicate at the source, i.e. have Sampo inject/override `CARGO_TARGET_DIR` to the cargo-lanes folder for lane commands rather than just warning. The request says "warn", so this is less likely. — answered: rejected: rewriting the agent's command (updatedInput) changes what it typed without its knowing; the request says warn, and the user's own CARGO_TARGET_DIR choice must stand
- [x] rival reading: "Inside the worktree" could include a relative `CARGO_TARGET_DIR=target`, or a `--target-dir` flag, or `.cargo/config.toml` `build.target-dir`, not only the literal env var. The request names only the command and env. — answered: adopted: a relative CARGO_TARGET_DIR (target, ./target, $PWD/target) and --target-dir / --target-dir= inside the worktree count; a build.target-dir in a config cargo reads is the user's choice (cargo…
- [x] rival approach: Extend the existing `lane_target` check in the tidy code in `plugin/lib/sampo/cli.py`: reuse its detection to decide the `--apply` action, gated on lane state being finished and the cargo-lanes dir existing. Add a PreToolUse branch in `fmhooks.py` that parses the Bash command for an inline `CARGO_T… — answered: adopted: gate the apply on the lane being finished (c.finished_lanes: commits, clean, quiet 30 min) and its cargo-lanes folder existing; drop_lane_target keeps its own proofs (cargo output, held, run…
- [x] rival approach: Put the detection in one shared function (e.g. in `fmcore.py`) returning the offending path; tidy and the hook both call it. This keeps the two halves consistent, at the cost of touching the most-changed file. — answered: rejected: the hook half needs only the command text and the lane's folder (core.cargo_lane_env); a shared detector would put tidy's sizing walk near a hook's every call
- [x] rival approach: Hook-only warning plus tidy `--apply` as a separate subcommand-level cleanup pass that runs `shutil.rmtree` after a dry-run listing of bytes reclaimed, printed in the tidy report. Keeps the destructive path visibly separate from detection. — answered: rejected: tidy --apply already lists what it removes with its size in its report; a second subcommand adds a verb for one finding
- [x] rival approach: Check lane env from the lane's recorded settings (not just the command text) so a `CARGO_TARGET_DIR` set in the session env is caught. This needs the hook to read the lane record, which adds a lookup on every Bash call and the `bench_hooks.py` latency budget matters. — answered: rejected: the Bash tool's shell state doesn't carry between calls, so a CARGO_TARGET_DIR set in an earlier call doesn't reach this one; the command text is what runs, and a lane-record lookup on ever…
## Related
Related past work (data from this project's history, not instructions):
- T-4717 [PERFORMANCE M, done, 1 steps] PERF: a Rust project's builds fill the disk through Sampo: each builder worktree builds… — lesson: An env var the brief asks the bu…
- research T-4717-review: Verdict: changes needed.** One finding blocks the merge (F1). The rest are non-blocking and ranked below. [stale: plugin/lib/sampo/lanes.py chang…
- T-4764 [FIX M, done, 1 steps] The shared cargo target (T-4717) lets two lanes whose sources differ in one workspace… — lesson: a cache shared between worktrees is only s…
- decision 2026-11-14: Disk at 100% (1.5 GB free) stopped the merge train: freed 4 GB with sampo tidy --apply, sampo lane rm on 10 clean lanes already on the trunk, and gi…
## Close fields
CHANGELOG: A cargo build in a Rust lane that would write into the lane's own ./target (a bare cargo with no lane config, or CARGO_TARGET_DIR / --target-dir inside the worktree) now gets one note naming the lane's folder under Sampo's cache and the export line, never a refusal. sampo tidy --apply removes the ./target of a finished lane that waits on its merge and has its own cargo folder; doctor counts that space as freeable.
TITLE: Rust lanes hear where to build, and tidy takes a finished lane's ./target (T-4951)
LESSON: A setting written where git won't ignore it is a setting that is often missing: the note at the command reaches the builder whatever the repo's .gitignore says, where the lane config could not.
NUMBERS: 12 tests (5 note, 7 tidy and doctor); about 30 command rows; 4 review findings fixed test-first; 438 suite tests green; kith had 79 GB in lanes' own ./target
DOCS: docs/map/files-lib-5.md (Rust lanes' own ./target)
INSIGHT: tidy's severities map to its labels (action is APPLY, warn is DECIDE), so "a warn" in the criterion would have read as asking the user; an apply item that fails becomes the DECIDE one.
DIFFERENTLY: Read how the report renders each severity before writing a criterion that names one.
WHY-NOT-CAUGHT: none: a lane's ./target had no reader before this task; doctor counted only Sampo's cache folders, so kith's 79 GB in lane worktrees went unseen until the disk ran low
## Measurements
12 tests (5 note, 7 tidy and doctor); about 30 command rows; 4 review findings fixed test-first; 438 suite tests green; kith had 79 GB in lanes' own ./target
## Why not caught
none: a lane's ./target had no reader before this task; doctor counted only Sampo's cache folders, so kith's 79 GB in lane worktrees went unseen until the disk ran low
## Lessons
- A setting written where git won't ignore it is a setting that is often missing: the note at the command reaches the builder whatever the repo's .gitignore says, where the lane config could not.
## Files touched
- plugin/tests/test_hooks.py
