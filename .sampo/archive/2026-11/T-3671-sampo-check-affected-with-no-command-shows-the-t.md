---
id: T-3671
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-07T16:59:42Z
updated: 2026-11-09T17:42:02Z
base: 0c4dab60f2906ea9b0d14d10f1ec8018b227111a
base_tree: 3230a14531b2edd560e0a94d2ecaf1be442ed17e
predict_minutes: 4
predict_attempts: 1
plan0_at: 2026-11-07T17:00:10Z
plan0_scope: []
builder_returned: 2026-11-07T17:05:08Z
lane_stop: merged 2026-11-07T17:12:19Z
lane_verified: a7ac301f5a210f9b7339f051510577746820d51a
verified: strong
unproven: [docs]
---
# sampo check affected with no command shows the template instead of clearing it; --clear unsets it: a bare 'sampo check affected' (meant as a look) wiped the project's template, so every merge train ran all 7,600 tests and every probe ran only the mod's tests
## Raw request
> sampo check affected with no command shows the template instead of clearing it; --clear unsets it: a bare 'sampo check affected' (meant as a look) wiped the project's template, so every merge train ran all 7,600 tests and every probe ran only the mod's tests
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] check affected with no words prints the template and leaves it; --clear empties it — verify with `python3 plugin/tests/run.py test_cli`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] red test: a bare check affected keeps the template
2. [x] show unless words or --clear
## Resume here
## Docs impact
docs/map/ops-1.md (the affected-tests line now says no command shows, --clear removes)
## Verification evidence
- (step 1) `nice -n 19 python3 -m unittest plugin.tests.test_cli -k affected -k extension 2>&1 | tail -8` → ✗ exit 1 · FAILED (errors=1) / fm: the output reports failing tests but the command exited 0 (a pipe such as | tail hides the exit), so it counts as a failure [ran] [tree 7e9cebcc589c] [world 2f1906870a] (2026-11-07T17:00:33Z)
- (step 1) `nice -n 19 python3 -m unittest discover -s plugin/tests -p test_cli.py -k affected -k extension` → exit 0 · Ran 6 tests in 4.163s / OK [ran] [tree 7e9cebcc589c] [world 2f1906870a] (2026-11-07T17:00:39Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_affected_hubs test_affected_symbols test_ambient test_board_export test_bookkeeping test_bus test_cli test_close_affected test_code test_design_tokens test_docs test_docsdrift test_doctor test_doctrace test_exam test_find test_genesis test_goal test_hooks test_inbox_spec test_lanes test_left_out test_library test_louhi_models test_mcp test_mint test_models test_models_systemone test_moons_scale test_parallel test_proof test_redefinitions test_rename_aliases test_rename_scan test_run_cache test_scaffold test_session_fixes test_showpieces test_site_build test_small_cards test_snapshots test_suite_hygiene test_ui_signals test_verify_alias test_verify_unittest_form && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → exit 0 · 0 fail / Ran 181 tests across 6 files. [19.64s] [ran] [tree 7e9cebcc589c] [world 2f1906870a] (2026-11-07T17:05:05Z)
- (audit self) `Read the diff (plugin/lib/sampo/cli.py _cmd_check affected branch, docs/map/ops-1.md, test_cli.py): intent met, bare check affected and check affected --for EXT now only show; --clear unsets the default or that extension's; words plus --clear is a UsageError; the meta is written and an affected_template event logged only when old differs from new, so a repeat clear or look writes nothing; edge: --for accepts 'tsx' or '.tsx'; adversary: no exec of the string, stored as before; operator: the wipe leaves a ledger event with old and new; maintainer: help text and the ops-1.md map line updated, test covers show, clear, clear --for and the ledger entry` → no issues [tree 281b9f00f686] (2026-11-08T04:22:25Z)
- `python3 plugin/tests/run.py test_cli` → ✗ exit 1 · Ran 181 tests in 199.9s (51 jobs, 16 at a time; slowest: TaskLifecycle 34s, Checks 18s, StateViews 11s) / FAILED (4 classes: test_cli.Checks, test_cli.AuditPrep, test_cli.SetLists, test_cli.EmptyModul (start tree + this task's tests) [ran] [tree 2e10ced241f2] [world 3c28630d6b] (2026-11-08T15:39:17Z)
- `python3 plugin/tests/run.py test_cli` → exit 0 · Ran 178 tests in 164.5s (49 jobs, 16 at a time; slowest: TaskLifecycle 20s, Checks 10s, CaptureAndIntake 8s; cpu 56.3 s); 5 more green in the cache / OK [ran] [tree 2e10ced241f2] [world 3c28630d6b] (2026-11-08T15:39:17Z)
- `python3 plugin/tests/run.py test_cli -k test_bare_check_affected_shows_and_only_clear_unsets` → ✗ exit 1 · Ran 1 tests in 6.8s (1 jobs, 16 at a time; slowest: Checks 0s) / FAILED (1 classes: test_cli.Checks) (start tree + this task's tests) [ran] [tree 5c36e2e359fd] [world 3c28630d6b] (2026-11-08T17:58:04Z)
- `python3 plugin/tests/run.py test_cli -k test_bare_check_affected_shows_and_only_clear_unsets` → exit 0 · Ran 1 tests in 0.7s (1 jobs, 16 at a time; slowest: Checks 0s; cpu 0.5 s) / OK [ran] [tree 5c36e2e359fd] [world 3c28630d6b] (2026-11-08T17:58:04Z)
- (step 2) `python3 plugin/tests/run.py test_cli -k test_bare_check_affected_shows_and_only_clear_unsets` → exit 0 · Ran 1 tests in 0.6s (1 jobs, 16 at a time; slowest: Checks 0s; cpu 0.5 s) / OK [ran] [tree 5c36e2e359fd] [world 3c28630d6b] (2026-11-08T17:58:09Z)
- (ac 1) `python3 plugin/tests/run.py test_cli` → exit 0 · Ran 12 tests in 4.7s (6 jobs, 16 at a time; slowest: AffectedPairs 2s, ResearchListShow 0s, Compile 0s; cpu 5.3 s); 254 more green in the cache / OK [ran] [tree 59ef86396f2f] [world 3c28630d6b] (2026-11-09T17:40:33Z)
- `fm prove --infra` → exit 0 · pass     setup-plugins.sh [shellcheck] / infra: 5 passed, 0 failed, 0 unproven [ran] [tree 59ef86396f2f] [world 3c28630d6b] (2026-11-09T17:40:33Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 8554afc82)` → as recorded before the merge, after lane tip 8554afc82 [tree 59ef86396f2f] (2026-11-09T17:40:33Z)
## Log
- 2026-11-07T16:59:42Z created
- 2026-11-07T17:00:10Z focused
- 2026-11-07T17:00:10Z predicted from its closes: 4 min, 1 attempt(s)
- 2026-11-07T17:00:14Z set approved=True
- 2026-11-07T17:12:19Z merged worktree-agent-aa9a01d48d7217992 in merge train
- 2026-11-07T17:19:27Z verified: the full suite is green on a7ac301f5
- 2026-11-08T17:58:09Z close-prep: red-green proof via test_cli bare check affected test; step 2 evidence
- 2026-11-08T20:31:33Z land: close refused: T-3671 not finished, nothing ran:; capability miss: `helpers` (ran `nice -n 19 python3 -m unittest plugin.tests.test_cli -k affected -k extension 2>&1 | tail -8`) is unresolved; find it (fm which "helpers"), or build and test it (fm new tool NAME), then run the command green with fm task evidence T-3671 --step N --run '<the command>' (or queue the grant, fm ask T-3671 plugin, with a fallback step… @ 7dfc5279279f 8554afc82
- 2026-11-09T02:57:04Z land: close refused: T-3671 not finished, nothing ran:; capability miss: `helpers` (ran `nice -n 19 python3 -m unittest plugin.tests.test_cli -k affected -k extension 2>&1 | tail -8`) is unresolved; find it (fm which "helpers"), or build and test it (fm new tool NAME), then run the command green with fm task evidence T-3671 --step N --run '<the command>' (or queue the grant, fm ask T-3671 plugin, with a fallback step… @ 7dfc5279279f 8554afc82
- 2026-11-09T09:20:03Z land: close refused: T-3671 not finished, nothing ran:; capability miss: `helpers` (ran `nice -n 19 python3 -m unittest plugin.tests.test_cli -k affected -k extension 2>&1 | tail -8`) is unresolved; find it (fm which "helpers"), or build and test it (fm new tool NAME), then run the command green with fm task evidence T-3671 --step N --run '<the command>' (or queue the grant, fm ask T-3671 plugin, with a fallback step… @ 7dfc5279279f 8554afc82
- 2026-11-09T15:41:30Z land: close refused: T-3671: the newest full sampo check on this tree failed (fm doctor): fix it and run sampo check again before closing; its lane is kept @ 7dfc5279279f 8554afc82
- 2026-11-09T17:41:51Z done
- 2026-11-09T17:41:54Z committed 1f7231bcb (1 file)
- 2026-11-09T17:42:02Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-aa9a01d48d7217992
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3416 [FIX M, active, 1 steps] 'sampo check affected <files>' silently replaced the project's affected-tests template…
- T-3602 [FEATURE M, done, 4 steps] PERFORMANCE merge blame without reruns (user 2026-11-06: why rerun tests to find which… — lesson: Narrow a rerun to the failing tests o…
- T-3576 [PERFORMANCE S, done, 2 steps] PERFORMANCE (user 2026-11-06: fast-track the Python CPU fixes): the full suite runs… — lesson: Two background safety nets covering …
- decision 2026-11-06: Post-merge suite back on (supersedes the pause): a close runs only its criteria and affected tests, not the full suite, so the post-merge run is the…
- similar finished tasks took 2–4 steps
## Close fields
CHANGELOG: sampo check affected with no command now just shows the affected-test template instead of wiping it, and the new --clear (with optional --for EXT) removes it, so a quick look can no longer make every train run all the tests (T-3671)
TITLE: check affected shows the template; --clear unsets it (T-3671)
LESSON: A verb that both reads and writes a setting must make the bare form a read-only look, with a separate explicit clear that is logged.
NUMBERS: none: a behaviour fix, not measured; the brief only cites the incident (all 7,600 tests ran per train after the wipe)
DOCS: docs/map/ops-1.md (the affected-tests line now says no command shows, --clear removes)
## Measurements
none: a behaviour fix, not measured; the brief only cites the incident (all 7,600 tests ran per train after the wipe)
## Lessons
- A verb that both reads and writes a setting must make the bare form a read-only look, with a separate explicit clear that is logged.
## Plan gaps
- failed first: step 1 red test: a bare check affected keeps the template
## Files touched
- plugin/tests/test_cli.py
- plugin/lib/sampo/cli.py
- docs/map/ops-1.md
