---
id: T-3666
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-07T16:43:31Z
updated: 2026-11-08T20:30:55Z
rival_at: 2026-11-07T17:21:59Z
rival_split: true
base: 9d8dfff0dd12918dbdf3637b24a703de7f115e3a
base_tree: 05c23103dc92b2dbb8fd0869adcc23821213590b
predict_minutes: 12
predict_attempts: 1
plan0_at: 2026-11-07T17:22:12Z
plan0_scope: []
builder_returned: 2026-11-07T17:45:38Z
lane_stop: merged 2026-11-07T18:12:40Z
lane_verified: 56e12bdb8c040bcde6881a84920c4fb7080c2c08
inferred_deps: [T-3638]
inferred_why: T-3638: reuses the green suite T-3638 changes
group: post-merge verify and ship pipeline
verified: strong
unproven: [perf-typed]
---
# Sampo ship pushes the newest commit the post-merge verify passed, reusing its green full…
## Raw request
> sampo ship pushes the newest commit the post-merge verify passed, reusing its green full suite, instead of running the full suite again on HEAD: with trains landing every ~30 min HEAD never matches a verified tree, so each hourly ship ran its own ~80 CPU-min suite (10:35 run beside the train's gate run)
## Interpretation
Reading 1 (chosen): when no commits are named, sampo ship targets the newest first-parent ancestor of HEAD whose own tree a clean, uncached (full) post-merge verify passed, picks the steps up to it (not HEAD), and reuses that recorded pass instead of running the suite, through the T-3468 reuse path (the pushed tree may differ from the verified one only in CI-skipped or mirror files; stats-like differences run their affected tests). It says which commit it pushed and how many newer first-parent commits wait. Fallback to testing HEAD when no verified commit is newer than origin main (picks empty), with --head, with named commits, or when the ship's test isn't the verify's suite (parallelism -j aside). Private and secret scans, the grant, the tree==tested check stay. Reading 2 (ruled out): fast-forward main to the verified commit itself: main holds cherry-picks (ship re-picks every time), so the verified commit isn't a descendant of main; picking up to it gives the same tree.
## Assumptions (confidence)
## Acceptance criteria
- [x] A ship whose newest fully verified commit is older than HEAD pushes that commit's steps with no suite run, saying which commit and how many newer ones wait; the private scan still runs on it — verify with `python3 plugin/tests/run.py test_ship -k verified_commit`
- [x] No verified commit newer than main, --head, or a ship test other than the verify's suite: the ship tests HEAD as today — verify with `python3 plugin/tests/run.py test_ship -k tests_head`
- [x] Only a clean uncached verify (a merge's own tree, or the HEAD probe) records a full pass; cached, flaky and reverted-tree runs record none — verify with `python3 plugin/tests/run.py test_lanes -k full_pass`
- [x] Every existing ship and post-merge test still passes — verify with `python3 plugin/tests/run.py test_ship test_lanes.PostMergeVerify`
## Non-goals
## Approach (options → choice → why)
1) record each clean uncached verify pass (pm_verify green with no reverts, and the HEAD probe) as {sha, tree, cmd, env, at} in postmerge/.full.json; ship walks HEAD's first-parent history for the newest such tree, picks up to it, and _gated_pass (generalised to a target commit) returns the verify pass. likely outcome: ship CPU ~80 min -> seconds when a full verify landed since the last ship. fails if: uncached verifies are rarer than ships (then it falls back as today). 2) use what exists: pm records' uncached flag + covered_by. fails if: a requeued cached rerun keeps the stale uncached flag (it is set before the run and never cleared), so a cached pass would be trusted; and the HEAD probe records no flag, so most verified trees are invisible. 3) do less: make the ship test cached (SAMPO_CACHE_FULL=1). likely outcome: ~10x cheaper ships but fails if: the cache misses a break (T-3638's review found it can), and that break reaches GitHub. Choice 1 (85%): exact-tree reuse of a real full run, smallest new surface.
## Risks and rollback
Risk: a stale or foreign pass trusted: guarded by exact tree, env_id, CACHE_DAYS age, same suite command; the T-3468 diff rules refuse a plugin .py or CI difference. Risk: ships lag HEAD by up to one uncached verify interval (4 h or 6 verifies): the message says how many wait; --head ships HEAD now. Rollback: sampo ship --head, or revert the commit.
## Execution prompt
## Steps
1. [x] Failing tests: verify records full passes (test_lanes), ship targets the verified commit and falls back (test_ship)
2. [x] lanes: pm_full_pass/pm_full_passes, recorded by pm_verify and the HEAD probe on a clean uncached run
3. [x] release.ship: the verified target, --head, _gated_pass on the target with the verify pass, the message
4. [x] Measure CPU-s of one ship before (--head) and after on the same commits; docs and the full affected check
## Resume here
<!-- auto -->
- 2026-11-07T17:43:45Z step 4/4: Measure CPU-s of one ship before (--head) and after on the same commits; docs and the full affected check
- git: worktree-agent-a399cb6e81433f3f7; 5 uncommitted: plugin/lib/sampo/cli.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/release.py, plugin/tests/test_lanes.py, plugin/tests/test_ship.py
- touched since last checkpoint: plugin/lib/sampo/cli.py, .fm-scratch/bench_ship.py, plugin/lib/sampo/release.py
## Docs impact
none: the new --head flag and the changed ship behaviour are documented in the ship verb's help text in plugin/lib/sampo/cli.py; no README, MASTER.md or docs/ file changed
## Verification evidence
- (step 1) `FOREMAN_NO_TEST_CACHE=1 nice -n 19 python3 plugin/tests/run.py test_lanes -k full_pass` → ✗ exit 1 · Ran 4 tests in 2.6s (1 jobs, 16 at a time; slowest: PostMergeVerify 1s) / FAILED (1 classes: test_lanes.PostMergeVerify) [ran] [tree 148803fb2903] [world 2f1906870a] (2026-11-07T17:26:08Z)
- (step 2) `FOREMAN_NO_TEST_CACHE=1 nice -n 19 python3 plugin/tests/run.py test_lanes -k full_pass` → exit 0 · Ran 4 tests in 35.1s (1 jobs, 16 at a time; slowest: PostMergeVerify 33s) / OK [ran] [tree 536cbb45e63e] [world 2f1906870a] (2026-11-07T17:29:22Z)
- (step 3) `FOREMAN_NO_TEST_CACHE=1 nice -n 19 python3 plugin/tests/run.py test_ship test_lanes.PostMergeVerify` → exit 0 · Ran 105 tests in 19.2s (105 jobs, 16 at a time; slowest: Ship.test_a_green_ship_records_the_footprint_and_a_red_one_does_not 7s, Ship.test_a_tower_update_pushed_while_the_ship_tests_is_re_picked_over [ran] [tree 93edad0f9742] [world 2f1906870a] (2026-11-07T17:33:56Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_affected_hubs test_affected_symbols test_cli test_close_affected test_doctor test_lane_twins test_lanes test_left_out test_louhi_models test_mint test_models test_models_systemone test_redefinitions test_release test_rename_aliases test_rename_scan test_ship test_suite_hygiene test_verify_alias test_verify_unittest_form && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → ✗ exit 1 · test_ship.Ship.test_the_test_run_is_marked_while_it_runs_and_waits_for_a_live_check, test_cli_speed.ForkServer · Ran 873 tests in 301.2s (267 jobs, 16 at a time; slowest: Lanes 272s, RaceEvidence 140s, TaskLifecycle 131s) / FAILED (2 classes: test_ship.Ship.test_the_test_run_is_marked_while_it_runs_and_waits_for [ran] [tree cc362c4a743c] [world 2f1906870a] (2026-11-07T17:42:14Z)
- (step 4) `nice -n 19 python3 .fm-scratch/bench_ship.py` → exit 0 · Ran 1 test in 87.960s / OK [ran] [tree cc362c4a743c] [world 2f1906870a] (2026-11-07T17:45:13Z)
- (audit intent) `Read the lane diff (plugin/lib/sampo/release.py, lanes.py, cli.py and tests) against the brief: pm_verify and the HEAD probe record a clean uncached full pass in postmerge/.full.json; ship walks HEAD's first-parent line for the newest commit whose tree has a pass from the same suite, env and within CACHE_DAYS, picks steps only up to it and reuses the pass; --head, named commits, --check, or a non-suite ship test fall back to testing HEAD; the new test_ship and test_lanes tests cover each criterion` → no issues [tree 281b9f00f686] (2026-11-08T04:21:58Z)
- (audit edge) `Checked release.py _suite (drops -j N, -jN, --jobs=N so job count never changes the suite identity, bad quoting falls back to the raw string), _verified (empty ship test returns None because the default fm check includes lint gates; stale pass past CACHE_DAYS ignored; 500-commit first-parent window; last-shipped commit must be an ancestor), lanes.pm_full_pass/pm_full_passes (unreadable or non-list .full.json gives [], keep newest 50, written atomically under the lock, cached, flaky and reverted runs record nothing per test_lanes tests)` → no issues [tree 281b9f00f686] (2026-11-08T04:21:58Z)
- (audit intent) `re-read git diff 56e12bdb8^1 56e12bdb8 (release._verified/_suite/_picks/ship target+full, lanes.pm_full_pass(es), cli --head, _gated_pass target/full)` → verified: ship without commits targets the newest first-parent commit (past base and last ship, descended from last) whose tree has an uncached full-suite pass with the same suite (-j ignored), same env_id, within CACHE_DAYS; picks are rebuilt for that target; --head, --check and explicit commits keep the old behaviour; any exception falls back to HEAD tested [tree 2e10ced241f2] (2026-11-08T15:40:46Z)
- (audit edge) `traced _verified (empty said => None, since the default fm check includes lint gates; merge-base --is-ancestor nonzero => skipped), _gated_pass full branch (still refuses .github changes and plugin/*.py differences between the verified tree and the pushed tree), pm_full_pass FULL_KEEP=50 under lock, pm_full_passes tolerating corrupt json` → clean: a main that moved in python files makes reuse refuse and the suite run; mixed-type JSON rows are filtered. Minor: record is keyed by tree only, so an identical tree on another branch reuses it, which is correct [tree 2e10ced241f2] (2026-11-08T15:40:47Z)
- (audit operator) `checked ship's output: it prints which commit ships, the verify run reused, and how many newer commits wait; --head opts out; help text updated in cli.py` → clean: visible and reversible; docs: cli help covers it [tree 2e10ced241f2] (2026-11-08T15:40:47Z)
- (audit maintainer) `read the release.py _picks closure replacing inline picks logic and pm_full_pass duplicated at two lanes call sites` → clean: small duplication of the 'if full: pm_full_pass' tail in two verify paths, acceptable; tests added in test_ship (+96) and test_lanes (+44) [tree 2e10ced241f2] (2026-11-08T15:40:47Z)
- (audit intent) `read merged diff (lanes/ship: _verified, _gated_pass target/full, _picks(upto)): ship pushes the newest commit the post-merge verify passed in full, announces commit and how many newer wait, private scan still runs; ran test_ship -k verified_commit (4 OK) and test_lanes -k full_pass (4 OK)` → no issues [tree 5c36e2e359fd] (2026-11-08T17:57:45Z)
- (audit edge) `--head or a ship test other than the verify's suite ships HEAD as before; _verified raising is caught and falls back to HEAD with a printed note; target with no picks falls back to HEAD and drops full; k newer commits count uses first-parent target..HEAD; only a clean uncached verify records a full pass` → no issues [tree 5c36e2e359fd] (2026-11-08T17:57:45Z)
- (audit adversary) `tried: could a stale or forged verify record push an untested tree? _verified matches by tree hash and requires the commit be an ancestor-compatible first-parent entry; the private scan is untouched and still runs on the shipped commit; failure paths ship HEAD tested rather than skip tests` → held, no bypass found [tree 5c36e2e359fd] (2026-11-08T17:57:45Z)
- (ac 1) `python3 plugin/tests/run.py test_ship -k verified_commit` → exit 0 · Ran 4 tests in 1.1s (4 jobs, 16 at a time; slowest: Ship.test_a_verified_commit_older_than_head_ships_without_the_suite 1s, Ship.test_no_verified_commit_newer_than_main_tests_head 0s, Ship.test_a_veri [ran] [tree 8a36919d269f] [world 3c28630d6b] (2026-11-08T20:30:37Z)
- (ac 2) `python3 plugin/tests/run.py test_ship -k tests_head` → exit 0 · Ran 4 tests in 1.0s (4 jobs, 16 at a time; slowest: Ship.test_head_flag_tests_head 0s, Ship.test_the_default_fm_check_tests_head 0s, Ship.test_another_suite_command_or_env_or_a_stale_pass_tests_head 0 [ran] [tree 8a36919d269f] [world 3c28630d6b] (2026-11-08T20:30:37Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k full_pass` → exit 0 · Ran 4 tests in 0.9s (1 jobs, 16 at a time; slowest: PostMergeVerify 0s; cpu 0.8 s) / OK [ran] [tree 8a36919d269f] [world 3c28630d6b] (2026-11-08T20:30:37Z)
- (ac 4) `python3 plugin/tests/run.py test_ship test_lanes.PostMergeVerify` → exit 0 · Ran 61 tests in 5.7s (61 jobs, 16 at a time; slowest: Ship.test_the_test_run_is_marked_while_it_runs_and_waits_for_a_live_check 3s, Ship.test_a_green_ship_records_the_footprint_and_a_red_one_does_not [ran] [tree 8a36919d269f] [world 3c28630d6b] (2026-11-08T20:30:37Z)
- `fm prove --infra` → exit 0 · pass     setup-plugins.sh [shellcheck] / infra: 5 passed, 0 failed, 0 unproven [ran] [tree 8a36919d269f] [world 3c28630d6b] (2026-11-08T20:30:37Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c00f41d3d)` → as recorded before the merge, after lane tip c00f41d3d [tree 8a36919d269f] (2026-11-08T20:30:37Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c00f41d3d)` → as recorded before the merge, after lane tip c00f41d3d [tree 8a36919d269f] (2026-11-08T20:30:37Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c00f41d3d)` → as recorded before the merge, after lane tip c00f41d3d [tree 8a36919d269f] (2026-11-08T20:30:37Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c00f41d3d)` → as recorded before the merge, after lane tip c00f41d3d [tree 8a36919d269f] (2026-11-08T20:30:37Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c00f41d3d)` → as recorded before the merge, after lane tip c00f41d3d [tree 8a36919d269f] (2026-11-08T20:30:37Z)
## Log
- 2026-11-07T16:43:31Z created
- 2026-11-07T17:20:28Z planned: it has criteria and steps
- 2026-11-07T17:20:29Z set approved=True
- 2026-11-07T17:22:12Z focused
- 2026-11-07T17:22:12Z predicted from its closes: 12 min, 1 attempt(s)
- 2026-11-07T18:12:40Z merged worktree-agent-a399cb6e81433f3f7 in merge train
- 2026-11-07T18:21:05Z verified: the full suite is green on 56e12bdb8, which contains 56e12bdb8
- 2026-11-08T17:57:45Z close-prep: re-audited intent+edge+adversary on the merged diff
- 2026-11-08T20:30:48Z done
- 2026-11-08T20:30:55Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a399cb6e81433f3f7
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: `sampo ship` (likely `plugin/lib/sampo/cli.py`) should pick the newest commit whose post-merge verify passed, push that, and reuse that run's green full-suite result rather than re-running the suite on HEAD. The complaint is that the hourly ship ran its own ~80 CPU-min suite (10:35) next…
- Narrower: only the redundant suite run is the bug. Ship's selection logic may already pick the verified commit, but a guard (for example a "HEAD must match a verified tree" check) triggers a re-run when HEAD differs. The fix would then be to relax that check, not to change selection.
- Alternative: the verified-result record is the problem. The post-merge verify stores its pass keyed by commit or tree hash, and ship can't find or trust it. The fix would be to write or look up that record differently, so it keeps working after later trains land.
- Less likely: dedupe or serialize the two suite runs (train gate vs. ship) with a lock or cache, without changing which commit ships.
Approaches:
- Verified-marker lookup: have post-merge verify write a marker (commit SHA, tree hash, suite result, timestamp) to a known location, such as under `.sampo/`. `sampo ship` in `plugin/lib/sampo/cli.py` reads the newest passing marker, checks that the commit is an ancestor of HEAD and is reachable from…
- Git-native: record the verified SHA as a ref or note (`refs/sampo/verified`) updated by the verify step. Ship resolves that ref and pushes it directly (`git push origin <sha>:<branch>`). Nothing is stored in the working tree, and there is no file-format drift.
- Ship-side tree-hash cache: keep ship running its gate flow but key results by tree hash, so a suite pass on any commit is reused for any commit with an identical tree. This does not fix the case where HEAD's tree never matches a verified tree, so it only helps partly.
- Gate-level change: have the gates listed in the map (`plugin/tests/run.py`, the roundtrip e2e, `bench_hooks.py`) skip when a valid marker exists for the target SHA. This puts the skip logic in the runner instead of `ship`, which scatters it across callers.
Failure modes:
- Staleness gap: the newest verified commit is older than HEAD, so ship pushes a state that excludes recent landed trains. Any fix that is still pending in HEAD stays unshipped, and the push can be rejected as non-fast-forward if the remote moved. The code needs an explicit decision on how to handle …
- A marker that records only "passed" and not which suite or gates ran. If `fm doctor`, `fm replay`, or the bench gate aren't part of the post-merge verify, ship quietly weakens the gates it used to enforce when it skips them.
- Race between the verify writer and the ship reader: ship reads a marker while verify is mid-write, or a failed later verify doesn't invalidate or supersede an earlier pass, so "newest passing" picks a commit that a later run found broken.
- Hidden dependency on HEAD in the ship path: version bumps or `CHANGELOG.md` edits that ship produces after the suite are made on HEAD, so the pushed tree differs from the verified tree and the reuse claim is false. The code needs to check what ship writes on top.
## Dissent
- [x] rival reading: Narrower: only the redundant suite run is the bug. Ship's selection logic may already pick the verified commit, but a guard (for example a "HEAD must match a verified tree" check) triggers a re-run when HEAD differs. The fix would then be to relax that check, not to change selection. — answered: rejected: ship has no HEAD-must-match-a-verified-tree guard; it always tests HEAD (release.ship -> _run_test), so selection is the change
- [x] rival reading: Alternative: the verified-result record is the problem. The post-merge verify stores its pass keyed by commit or tree hash, and ship can't find or trust it. The fix would be to write or look up that record differently, so it keeps working after later trains land. — answered: adopted: the record is the change: postmerge/.full.json keyed by tree, looked up over HEAD's first-parent history so later trains don't hide it
- [x] rival reading: Less likely: dedupe or serialize the two suite runs (train gate vs. ship) with a lock or cache, without changing which commit ships. — answered: rejected: the train gate runs the affected tests, not the full suite; the two full runs are the verify and the ship, and reuse removes the ship's
- [x] rival approach: Verified-marker lookup: have post-merge verify write a marker (commit SHA, tree hash, suite result, timestamp) to a known location, such as under `.sampo/`. `sampo ship` in `plugin/lib/sampo/cli.py` reads the newest passing marker, checks that the commit is an ancestor of HEAD and is reachable from… — answered: adopted: that is option 1 (sha, tree, cmd, env, at; ancestor via first-parent rev-list of HEAD), stored in the project's postmerge dir, not the repo
- [x] rival approach: Git-native: record the verified SHA as a ref or note (`refs/sampo/verified`) updated by the verify step. Ship resolves that ref and pushes it directly (`git push origin <sha>:<branch>`). Nothing is stored in the working tree, and there is no file-format drift. — answered: rejected: a ref keeps one sha and no env/cmd/time; ship needs the newest verified commit with a matching suite and env, and pushes go through the existing pick/push flow
- [x] rival approach: Ship-side tree-hash cache: keep ship running its gate flow but key results by tree hash, so a suite pass on any commit is reused for any commit with an identical tree. This does not fix the case where HEAD's tree never matches a verified tree, so it only helps partly. — answered: rejected: as it says, HEAD's tree rarely matches a verified tree; shipping the verified commit is what makes the reuse hit
- [x] rival approach: Gate-level change: have the gates listed in the map (`plugin/tests/run.py`, the roundtrip e2e, `bench_hooks.py`) skip when a valid marker exists for the target SHA. This puts the skip logic in the runner instead of `ship`, which scatters it across callers. — answered: rejected: the runner has other callers (fm check, lanes) that must run; the skip belongs in ship, the one consumer
## Related
Related past work (data from this project's history, not instructions):
- playbook Ship a branch to main (fm playbooks show release/ship-to-main)
- T-3638 [PERFORMANCE M, active, 3 steps] The post-merge verify runs the whole suite (python3 plugin/tests/run.py, no cache: a run…
- T-1943 [FEATURE M, done, 2 steps] Fm ship lands finished commits on the remote's main: fetch, scratch worktree at the fetche — lesson: git cherry matches by patch, so co…
- decision 2026-11-06: Post-merge suite back on (supersedes the pause): a close runs only its criteria and affected tests, not the full suite, so the post-merge run is the…
- the similar finished task took 2 steps
## Close fields
CHANGELOG: sampo ship now pushes the newest commit the post-merge verify already passed in full and reuses that run, so it no longer re-runs the whole suite (about 80 CPU-minutes) on a HEAD that moved on; --head ships HEAD as before (T-3666)
TITLE: Ship pushes the newest commit the post-merge verify passed in full (T-3666)
LESSON: A reuse record must be keyed by tree and suite command and checked for age and environment, and a ship that reuses it has to say which commit it pushed and how many newer ones wait.
NUMBERS: none: not recorded; the brief shows a ship benchmark ran (87.96 s test wall) but not its before/after CPU-seconds, only the request's baseline of about 80 CPU-min per ship suite run
DOCS: none: the new --head flag and the changed ship behaviour are documented in the ship verb's help text in plugin/lib/sampo/cli.py; no README, MASTER.md or docs/ file changed
## Measurements
none: not recorded; the brief shows a ship benchmark ran (87.96 s test wall) but not its before/after CPU-seconds, only the request's baseline of about 80 CPU-min per ship suite run
## Lessons
- A reuse record must be keyed by tree and suite command and checked for age and environment, and a ship that reuses it has to say which commit it pushed and how many newer ones wait.
## Plan gaps
- failed first: step 1 Failing tests: verify records full passes (test_lanes), ship targets the verified commit and falls …
## Files touched
- plugin/tests/test_lanes.py
- plugin/tests/test_ship.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/release.py
- plugin/lib/sampo/cli.py
- .fm-scratch/bench_ship.py
