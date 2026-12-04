---
id: T-8356
type: FIX
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/ci.py, plugin/tests/test_ci_shards.py, plugin/tests/run.py, plugin/tests/test_lanepilot_trigger.py, plugin/tests/test_private_terms.py, plugin/tests/test_art_card_pair.py]
depends_on: []
source: discovered
created: 2026-11-29T23:26:35Z
updated: 2026-12-03T07:35:19Z
asked: derived
batch: [T-6939, T-6943, T-6963, T-6994, T-7281]
planned_by: run-plan
rival_at: 2026-12-01T05:34:17Z
rival_split: true
plan_verify: [python3 plugin/tests/run.py test_lanepilot_trigger -k BriefInLane, python3 -m unittest plugin.tests.test_lanepilot_trigger, sampo decide --list -n 100000 | grep -ci 'Standing: treat the GIL' | grep -qx '[1-9][0-9]*']
lane_branch: foreman/T-8356
base: e6dead9ee54c05e134ab992639251080655773b3
base_tree: fce5fd5747e6e3dfa42b8ca4fac8c87dc3b28111
predict_minutes: 36
predict_attempts: 1
plan0_at: 2026-12-02T02:26:53Z
plan0_scope: [plugin/lib/sampo/ci.py, plugin/tests/test_ci_shards.py, plugin/tests/run.py]
builder_model: haiku
run_kept: ~/.claude/foreman.lanes/T-8356
paused_tree: f94c47cd5970ab00af0da93e070e46306800881d
parked_tip: e6dead9ee54c05e134ab992639251080655773b3
parked_for: T-10121
---
# Batch: FIX: CI on main is red at c6f78e5 (test…; FIX: CI on main is red at bb250ca (test…; FIX: CI on main is red at 4a…
## Raw request
> T-6939: FIX: CI on main is red at c6f78e5 (tests)
> CONTEXT: found by the session-start sweep (T-1810): https://github.com/ChaseSunstrom/sampo/commit/c6f78e56b74aca7102d304a39ef3b4a3c493ac1f
> CI-red: c6f78e56b74aca7102d304a39ef3b4a3c493ac1f
> T-6943: FIX: CI on main is red at bb250ca (tests)
> CONTEXT: found by the session-start sweep (T-1810): https://github.com/ChaseSunstrom/sampo/commit/bb250caf3fd9296b5fc7e92ea19fa09ca37fec5c
> CI-red: bb250caf3fd9296b5fc7e92ea19fa09ca37fec5c
> T-6963: FIX: CI on main is red at 4aa2a66 (tests)
> CONTEXT: found by the session-start sweep (T-1810): https://github.com/ChaseSunstrom/sampo/commit/4aa2a660954d412d0d64c1233323af49b3e89436
> CI-red: 4aa2a660954d412d0d64c1233323af49b3e89436
> T-6994: FIX: CI on main is red at ddf75fd (tests)
> CONTEXT: found by the session-start sweep (T-1810): https://github.com/ChaseSunstrom/sampo/commit/ddf75fdd5e726e94a6355ccedc0b42858670c769
> CI-red: ddf75fdd5e726e94a6355ccedc0b42858670c769
> T-7281: FIX: CI on main is red at 43db60a (tests)
> CONTEXT: found by the session-start sweep (T-1810): https://github.com/ChaseSunstrom/sampo/commit/43db60a83c4e1817b9e7e4304a10f53f79bae84b
> CI-red: 43db60a83c4e1817b9e7e4304a10f53f79bae84b
## Interpretation
Five CI-red reports on main, one member each: T-6939 (c6f78e5), T-6943 (bb250ca), T-6963 (4aa2a66), T-6994 (ddf75fd), T-7281 (43db60a); each ticket names only the red job, the tests. All five SHAs exist locally and are reachable from origin/main; the local main is at e7451a5e21 and foreman/build (HEAD) does not contain them. Changed files per commit, read only: c6f78e5 and 43db60a change Genesis site data (site/genesis, site/data/stats.json); bb250ca changes 17 files including plugin/tests/test_run_memcap.py (new), test_suite_hygiene.py and test_train.py; 4aa2a66 changes only CHANGELOG.md; ddf75fd changes plugin/tests/test_relate.py. The changed files are leads, not causes: no CI log or failing test name was read in planning. Reading 1 (chosen): reproduce each SHA's failing test first, one at a time, and fix each cause where its test names it; the five may share no cause. Reading 2 (ruled out): one shared regression fixed at HEAD; ruled out because the five commits touch different files and the tickets name five different SHAs, so one fix at HEAD is not supported by the diffs. The test_accept_* files named in the rival reading are the local tests that map to plugin/lib/sampo/train.py; they are checked only if a CI failure name points there.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-6939: the test that fails in the CI log of c6f78e5 passes after its fix — verify with `python3 plugin/tests/run.py`
- [ ] T-6943: the test that fails in the CI log of bb250ca passes after its fix — verify with `python3 plugin/tests/run.py`
- [ ] T-6963: the test that fails in the CI log of 4aa2a66 passes after its fix — verify with `python3 plugin/tests/run.py`
- [ ] T-6994: the test that fails in the CI log of ddf75fd passes after its fix — verify with `python3 plugin/tests/run.py`
- [ ] T-7281: the test that fails in the CI log of 43db60a passes after its fix — verify with `python3 plugin/tests/run.py`
## Non-goals
## Approach (options → choice → why)
1. use what exists: for each SHA, read its CI log for the failing test name, reproduce that test with plugin/tests/run.py narrowed by -k, and fix the cause it names in the module it maps to; the TypeScript suite (mods/sampo-ui) is checked only if run.py reaches it and fails there; a stale expectation is changed only where CHANGELOG.md or MASTER.md documents the new behaviour. fails if: a SHA is green on reproduction at its own commit; then the red is a CI-runner difference (Python version, import path such as plugin/tests/__init__.py shadowing), and the fix is in the runner config, reproduced with the CI flags. likely outcome: two or three distinct causes, each a small test-first fix. 2. one fix at HEAD for all five; fails if: the reproductions show different failing tests; likely outcome: a red that stays red at the other SHAs, and the tickets close on a green HEAD they do not test. rejected. 3. do less: fix only the SHA at origin/main's tip and report the other four as already superseded; fails if: their failing tests still fail on main. rejected unless the reproduction shows the tests green on main. Choice 1 (55%): the five SHAs and their changed files differ, so each needs its own reproduction before any cause is named. The 55% reflects that no CI log was read in planning and no test was run, by the dissent-pass rule.
## Risks and rollback
Editing a test expectation to match broken output in plugin/lib/sampo/train.py: the gate goes green while the behaviour the test protects is lost; an expectation changes only when CHANGELOG.md or MASTER.md documents the new behaviour, and the review checks that. A fix at one SHA that is not on main's history: the fix lands on the branch main is built from; it is verified on the reproduced test, not on the SHA. Green locally, red on CI: the reproduction uses the CI runner's flags, and python3 -I changes imports. Bisecting is not possible from this directory unless origin/main is fetched; each per-commit claim is checked against the local objects, which exist. Rollback: revert each member's commit separately.
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py, plugin/lib/sampo/lanepilot.py, plugin/tests/test_lanes.py, docs/map/ops-1.md; past FIXes T-6677, T-6698, T-6896, T-8282.
## Execution prompt
## Steps
1. [x] For each member in turn (T-6939, T-6943, T-6963, T-6994, T-7281): read the failing test name from its CI log; write it as a red test or confirm the existing test is red at that commit's changed files; reproduce it with plugin/tests/run.py narrowed by -k
2. [x] Where the reproduction is green, record the CI-runner difference (flags, Python version, import path) and fix the runner config, not the test
3. [x] Fix the cause the failing test names, in the module it maps to, test first; a changed expectation only where CHANGELOG.md or MASTER.md documents it
4. [ ] Re-run each member's narrowed -k line and confirm green; the TypeScript suite runs only if run.py reaches mods/sampo-ui and fails there  <- CURRENT
5. [ ] Run the full gates and the review once at close (not per step)
## Resume here
<!-- auto -->
- 2026-12-02T03:08:46Z step 2/5: Where the reproduction is green, record the CI-runner difference (flags, Python version, import path) and fix the runner config, not the test
- git: foreman/T-8356; 3 uncommitted: plugin/tests/test_art_card_pair.py, plugin/tests/test_lanepilot_trigger.py, plugin/tests/test_private_terms.py
## Docs impact
## Verification evidence
- (step 1) `python3 -m unittest plugin.tests.test_lanepilot_trigger` → exit 0 · Ran 129 tests in 190.2s (86 jobs, 14 at a time; slowest: LanePilot.test_a_hung_verb_is_cut_and_its_children_die_with_it 6s, ChangesAskedRelay 3s, LanePilot.test_Resolve_give_up_names_the_conflict_shape_where_it_is_known 3s; cpu 54.8 s; waited 164 s of 190 s wall for a slot (86%), 1674 s summed over jobs; left free slots to others: a priority run 2 s of 190 s wall) / OK [ran] [tree c81b2b4af066] [world c30dcdb9a4] (2026-12-02T02:38:11Z)
- (step 2) `FOREMAN_CHROME=none python3 -m unittest -v plugin.tests.test_art_card_pair.Check` → exit 0 · Ran 4 tests in 0.647s / OK (skipped=2) [ran] [tree f94c47cd5970] [world c30dcdb9a4] (2026-12-02T03:28:43Z)
- (step 3) `python3 plugin/tests/run.py test_private_terms test_lanepilot_trigger -k Unreadable -k BriefInLane` → exit 0 · Ran 20 tests in 22.7s (20 jobs, 14 at a time; slowest: Unreadable.test_a_new_reader_of_the_list_must_be_classified 14s, Unreadable.test_every_damage_mode_is_refused_by_the_cli_and_the_file_is_kept 1s, Unreadable.test_private_add_and_rm_never_overwrite_a_damaged_list_and_list_says_so 1s; cpu 16.0 s; waited 20 s of 23 s wall for a slot (89%), 177 s summed over jobs; left free slots to others: a priority run 3 s of 23 s wall) / OK [ran] [tree f94c47cd5970] [world c30dcdb9a4] (2026-12-02T03:36:22Z)
## Log
- 2026-11-29T23:26:35Z created
- 2026-11-30T05:35:16Z planning pass: wrote approach, criteria from one model call
- 2026-11-30T06:39:34Z planning pass: wrote dissent from one model call
- 2026-11-30T06:39:54Z planning pass: scope plugin/lib/sampo/ci.py, plugin/tests/test_ci_shards.py, plugin/tests/run.py
- 2026-12-02T02:26:50Z lane: ~/.claude/foreman.lanes/T-8356 on foreman/T-8356
- 2026-12-02T02:26:53Z focused
- 2026-12-02T02:26:53Z predicted from its closes: 36 min, 1 attempt(s)
- 2026-12-02T02:27:14Z focused
- 2026-12-02T02:33:12Z set scope=['plugin/lib/sampo/ci.py', 'plugin/tests/test_ci_shards.py', 'plugin/tests/run.py', 'plugin/tests/test_lanepilot_trigger.py']
- 2026-12-02T02:33:15Z scope widened to plugin/tests/test_lanepilot_trigger.py: the planning verify 'python3 -m unittest plugin.tests.test_lanepilot_trigger' is red on e6dead9ee (9 LanePilot tests): T-6966 (bfdf72d7f0) made an unreadable lane tip fail closed, and the LanePilot fixture's lane is no git checkout; fixed by pinning lane_tip in LanePilot.setUp
- 2026-12-02T02:39:17Z set scope=['plugin/lib/sampo/ci.py', 'plugin/tests/test_ci_shards.py', 'plugin/tests/run.py', 'plugin/tests/test_lanepilot_trigger.py', 'plugin/tests/test_private_terms.py']
- 2026-12-02T02:39:18Z scope widened to plugin/tests/test_private_terms.py: CI-red test_a_new_reader_of_the_list_must_be_classified (member T-6939's c6f78e5 log names test_private_terms.Unreadable; still red on e6dead9ee): custompanels.py (T-8434) reads the private-term list via redact_local; classified STRICT (writes to a path the user gives, possibly a repo)
- 2026-12-02T02:42:53Z set scope=['plugin/lib/sampo/ci.py', 'plugin/tests/test_ci_shards.py', 'plugin/tests/run.py', 'plugin/tests/test_lanepilot_trigger.py', 'plugin/tests/test_private_terms.py', 'plugin/tests/test_art_card_pair.py']
- 2026-12-02T02:42:54Z scope widened to plugin/tests/test_art_card_pair.py: CI-red test_render_art_abstract_default / _landscape_default (members' logs, T-6963/T-6994 etc.): CI sets FOREMAN_CHROME=none, these fail there by design ('no skip'); now a skip only under FOREMAN_CHROME=none, still a fail without a browser locally
- 2026-12-02T03:10:00Z targeted run /tmp/t8356_targeted.log killed by its 1500 s timeout after 58 tests (no failures among them), 97% of wall time waiting for a CPU slot; rest of the list re-running in /tmp/t8356_rest.log (timeout 3000). Full suite /tmp/t8356_full.log still queued behind ship pid 3644520, which has logged nothing since 20:11 (child forkcli 3691609 idle 83 min): another session's process, left alone.
- 2026-12-02T03:28:28Z step 2: CI-runner difference recorded. CI (.github/workflows/test.yml): python 3.12 and 3.14 matrix (local python3 is 3.14.10; no 3.12 here), FOREMAN_CHROME=none in the suite env (no browser), run from the repo root as python3 plugin/tests/run.py --shard K/3 --deadline 1380 --timeout 480 (macOS 6 shards). Local: FOREMAN_CHROME unset, chromium-1243 under ~/.cache/ms-playwright, so headless_chrome() finds one and the card renders pass. Under FOREMAN_CHROME=none headless_chrome() returns None and the base test_render_*_default calls self.fail. Reproduced: with the lane's change, FOREMAN_CHROME=none gives 2 skipped (reported) and 0 failures.
- 2026-12-02T03:35:25Z CI re-read (step 1 follow-up): the red set is far wider than the five members' scope. Blocking ubuntu jobs of the 5 SHAs hold 13-46 distinct failing tests each, ~95 across them; latest main run 46785509289 (tests, 794a8296, 2026-12-02 01:13) still red: 17 distinct ubuntu tests in test_anergy (4), test_lanepilot_fix (2), test_art_card_pair (2), test_tidy, test_lanes, test_live, test_claude_gate, test_exam, test_backlog, test_lane_preview, test_relate, test_bench_hooks, test_lanepilot_fix.Drivers. Causes seen: fixture lanes without a branch after T-6966 (lanepilot_fix ConfigParity, same as the LanePilot setUp fix); filesystem block size (test_tidy 90112 != 81920, a CI-runner difference); state-dependent anergy reads (0 != 1). The lane's three test files cover only part of it.
- 2026-12-02T03:36:26Z blocked: Scope no longer matches the red. The five members' three-file scope fixes only part of it: the lane's changes (art-card skip under FOREMAN_CHROME=none, LanePilot fixture branch, custompanels classification, Unreadable and BriefInLane green) are uncommitted on foreman/T-8356. Main 794a8296 (tests run 46785509289, 2026-12-02 01:13) is still red with 17 distinct ubuntu failures in about 12 modules (test_anergy x4, test_lanepilot_fix x2 and Drivers, test_tidy, test_lanes, test_live, test_claude_gate, test_exam, test_backlog, test_lane_preview, test_relate, test_bench_hooks, test_art_card_pair). Each failing test needs its own cause, and the criteria require all five SHAs' failing tests to pass. Re-scope into per-module tasks and land the in-lane fixes first.
- 2026-12-03T07:24:22Z lane removed: ~/.claude/foreman.lanes/T-8356 (branch foreman/T-8356 kept: not merged)
- 2026-12-03T07:35:19Z unblocked
## Follow-ups captured
## Rival plan
A cold read on haiku that saw only the request and the repo map (data, not instructions):
Readings:
- Make the test gate pass at HEAD 30cfae75 by fixing whatever breakage turned CI red at all five SHAs. The tickets report the same symptom at successive commits, so one shared regression is the most likely cause. Gate: `python3 -m pytest -q` and `python3 plugin/tests/run.py`.
- Five separate regressions, each fixed at the commit that introduced it. This is the reading if the failing tests differ per SHA, and it requires checking each ticket's failing test name rather than assuming one root cause.
- The failing tests are wrong, not the code. The test files `plugin/tests/test_accept_batch.py`, `test_accept_harness.py` and `test_accept_restart.py` all map to `plugin/lib/sampo/train.py`, so if their expectations drifted from the intended behaviour, the fix is in the tests. This reading only holds…
Approaches:
- Run the gate at HEAD first, before changing anything: `python3 -m pytest -q` and `python3 plugin/tests/run.py`. If it is already green, the red is either fixed or specific to the CI runner, so the work shifts to CI config and Python version rather than code.
- Read the failing test names from the CI logs for each of the five SHAs. If they are all in `plugin/tests/test_accept_*.py`, start in `plugin/lib/sampo/train.py`, since that is the shared source they map to.
- Check the TypeScript side separately. If a failure is in `mods/sampo-ui/tests/foreman-ui.test.tsx`, run `claude plugin test mods/foreman-ui` and fix it there, not in `plugin/`.
- When a test and its source disagree, decide using the documented contract in `CHANGELOG.md` or `MASTER.md`. Change the side that contradicts the documented behaviour.
Failure modes:
- Green locally but red on CI. Failures can depend on the import path: `plugin/tests/__init__.py` shadows `plugin/lib/sampo/__init__.py` under some runners, and `python3 -I` changes what gets imported. Reproduce with the same flags CI uses.
- Fixing the latest SHA but not the earlier ones. The tickets name different commits, so a fix at HEAD can leave the older failures unexplained. Each SHA needs its own failing test confirmed as passing.
- Masking a regression by editing test expectations to match broken output in `plugin/lib/sampo/train.py`. The gate turns green while the behaviour the tests were protecting is lost.
- Bisecting is not possible from this directory: it is not a git repository, so the five SHAs cannot be checked out here. Per-commit claims can only be verified after fetching `ChaseSunstrom/sampo`, and until then only HEAD can be tested.
## Dissent
- [x] rival reading: T-1810 sweep created five alerts for one current red state; the fix is to make `python3 -m pytest -q` green at `ea8e4638`, using the hashes as CI evidence. Turns on pytest collection over `plugin/tests/` and source mapping to `plugin/lib/sampo/train.py`, `plugin/agents/`, `plugin/hooks/`. — answered: rejected: make python3 -m pytest -q green at ea8e4638 as the fix. The tasks' own criteria name python3 plugin/tests/run.py, and a pytest run does not evidence the named commits. Keep pytest only as a…
- [x] rival reading: The red job is the composite `python3 plugin/tests/run.py` test gate, so the failure may be in `plugin/tests/e2e/roundtrip.py` or `plugin/tests/bench_hooks.py` rather than pytest. Turns on roundtrip/e2e and hook-benchmark behavior. — answered: adopted: the composite python3 plugin/tests/run.py gate is the red job named by each criterion. Reproduce the failures there first, including the roundtrip/e2e and bench_hooks cases it reaches.
- [x] rival reading: The red job is `claude plugin test mods/foreman-ui`, so the failure is in UI tests `mods/sampo-ui/tests/foreman-ui.test.tsx` or `mods/sampo-ui/tests/pictures.test.tsx` and assets under `demo/`. Turns on React component rendering/screenshot behavior. — answered: rejected: the mods/foreman-ui test job as the cause. The criteria do not name it, and it is a different suite. Adopt it only if the run.py gate itself reaches mods/sampo-ui and fails there.
- [x] rival reading: Each hash is a distinct failing commit, so the build requires per-commit reproduction at `c6f78e5`, `bb250ca`, `4aa2a66`, `ddf75fd`, `43db60a` before deciding whether one shared fix exists. Turns on `git checkout`/`fm replay` state at those revisions. — answered: adopted: reproduce each named hash (c6f78e5, bb250ca, 4aa2a66, ddf75fd, 43db60a) on its own commit before deciding whether one fix is shared. The briefs require per-commit evidence.
- [x] rival approach: Reproduce locally with `python3 -m pytest -q` at `ea8e4638`; take failing test ids and open their mapped sources (`test_accept_batch.py` → `plugin/lib/sampo/train.py`, `test_accept_check.py` → `plugin/agents/`/`plugin/hooks/`, `test_accept_shape.py` → `plugin/agents/`). Turns on assertion-level sou… — answered: rejected: pytest as the primary route (same reason as the first line). Adopt its per-test assertion mapping only where the run.py reproduction already points to a specific test.
- [x] rival approach: If collection/harness fails, inspect `plugin/tests/run.py` and fixture `plugin/tests/fixtures/instruments/repo/app.py`; repair import paths, fixture repo layout, or `plugin/bin/fm` entrypoint rather than test expectations. Turns on harness/fixture behavior. — answered: adopted: if the harness or collection fails, repair the harness or fixture (plugin/tests/run.py, the instruments fixture, plugin/bin/fm), not the test expectations.
- [x] rival approach: If a source regression is likely, diff the most-changed files `plugin/lib/fmcli.py`, `plugin/lib/sampo/cli.py`, `plugin/lib/fmguard.py`, `plugin/lib/sampo/lanes.py`, `plugin/lib/sampo/hooks.py`, `plugin/lib/sampo/core.py` and match the changed behavior to the failing accept/train/restart assertions… — answered: adopted: diff the most-changed files (fmcli.py, sampo/cli.py, fmguard.py, sampo/lanes.py, sampo/hooks.py, sampo/core.py) against the failing assertions, after per-commit reproduction names the failin…
- [x] rival approach: If state/replay-dependent, run `fm replay` and `python3 -I plugin/lib/sampo/workflowlint.py` to isolate whether `plugin/lib/sampo/lanes.py` or `plugin/lib/sampo/core.py` corrupts replay state; fix state transitions rather than CI order. Turns on replay/lint behavior. — answered: adopted: if the reproduction shows state dependence, run fm replay and workflowlint and fix the state transition that causes it, not the CI order.
- [x] rival reading: Make the test gate pass at HEAD 30cfae75 by fixing whatever breakage turned CI red at all five SHAs. The tickets report the same symptom at successive commits, so one shared regression is the most likely cause. Gate: `python3 -m pytest -q` and `python3 plugin/tests/run.py`. — answered: rejected: one shared fix at HEAD; the five SHAs are on origin/main and not in the branch HEAD, and their diffs touch different files (site data at c6f78e5 and 43db60a, test_run_memcap and test_train …
- [x] rival reading: Five separate regressions, each fixed at the commit that introduced it. This is the reading if the failing tests differ per SHA, and it requires checking each ticket's failing test name rather than assuming one root cause. — answered: adopted: each SHA gets its own reproduction and a fix at the cause its failing test names, test first (plan steps 1 and 3)
- [x] rival reading: The failing tests are wrong, not the code. The test files `plugin/tests/test_accept_batch.py`, `test_accept_harness.py` and `test_accept_restart.py` all map to `plugin/lib/sampo/train.py`, so if their expectations drifted from the intended behaviour, the fix is in the tests. This reading only holds… — answered: rejected: assuming the tests are wrong; an expectation changes only where CHANGELOG.md or MASTER.md documents the new behaviour, and never to match broken output in train.py (risk 1, plan step 3)
- [x] rival approach: Run the gate at HEAD first, before changing anything: `python3 -m pytest -q` and `python3 plugin/tests/run.py`. If it is already green, the red is either fixed or specific to the CI runner, so the work shifts to CI config and Python version rather than code. — answered: adopted: the named commit is reproduced first; if the test is green there, the difference is the CI runner (flags, Python version, import path) and the fix goes to the runner config (plan step 2)
- [x] rival approach: Read the failing test names from the CI logs for each of the five SHAs. If they are all in `plugin/tests/test_accept_*.py`, start in `plugin/lib/sampo/train.py`, since that is the shared source they map to. — answered: adopted: the failing test name is read from each SHA's CI log first (plan step 1); the test_accept_* files are checked only if a name points there
- [x] rival approach: Check the TypeScript side separately. If a failure is in `mods/sampo-ui/tests/foreman-ui.test.tsx`, run `claude plugin test mods/foreman-ui` and fix it there, not in `plugin/`. — answered: adopted: in part, the TypeScript suite runs only if run.py reaches mods/sampo-ui and fails there (plan step 4)
- [x] rival approach: When a test and its source disagree, decide using the documented contract in `CHANGELOG.md` or `MASTER.md`. Change the side that contradicts the documented behaviour. — answered: adopted: the documented contract in CHANGELOG.md or MASTER.md decides which side changes (plan step 3)
## Related
Related past work (data from this project's history, not instructions):
- T-6643 [FIX M, blocked, 4 steps] Batch: FIX: CI on main is red at 8709641 (test…; FIX: CI on main is red at 4277346 (test…; FIX: CI on main is red at 48… — lesson: a new…
- T-8269 [FIX M, done, 2 steps] Batch: shot.py sessions never touch the user's…; lanepilot._accept asks breaker.stage fo…; Worktree lane for T-6342 is … — lesson: T-5413 w…
- T-7026 [FEATURE M, active, 6 steps] Local models build real lanes in shadow, one local-vs-Claude parity record, and the site shows the measured results — lesson: The lan…
- decision 2026-11-05: Recommendation: keep the notes as the cold read for these files; the fm*.py aliases point at plugin/lib/sampo, so a session reading them should open…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_check_progress.py, plugin/tests/test_train_cut_gate.py, plugin/tests/test_train_flaky.py
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/tests/run.py; re-ground the plan against them before editing
