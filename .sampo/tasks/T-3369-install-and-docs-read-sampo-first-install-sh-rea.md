---
id: T-3369
type: CLEAN
tier: S
status: done
priority: normal
scope: [install.sh, INSTALL.md, MASTER.md, README.md, site/stats.py, plugin/tests/test_install.py]
depends_on: []
source: followup
created: 2026-11-06T06:03:46Z
updated: 2026-11-21T00:50:55Z
base: a929a82e53dd7d70c8b7aa807c8df48117f3f8e0
base_tree: 595525860cea1fe974e97d130b9dc6a72712151a
predict_minutes: 2
predict_attempts: 1
plan0_at: 2026-11-06T06:19:47Z
plan0_scope: [install.sh, INSTALL.md, MASTER.md, README.md, site/stats.py, plugin/tests/test_install.py]
builder_returned: 2026-11-06T06:48:28Z
lane_stop: merged 2026-11-18T17:20:07Z
lane_verified: ddea7c7d3408c437063196a725af380e4459c73f
verified: ok
unproven: [docs, infra, typed]
---
# Install and docs read SAMPO_* first: install.sh reads only FOREMAN_* (install.sh:19-26) while the code already reads SAMPO_* (core.py:68); docs name FOREMAN_HOME x40, REPO x8, DESKTOP_REPO x6, QUIET x2, NO_BACKGROUND x1 (INSTALL.md, MASTER.md, README.md, install.sh, site/stats.py): say SAMPO_* with FOREMAN_* as the old alias
## Raw request
> Install and docs read SAMPO_* first: install.sh reads only FOREMAN_* (install.sh:19-26) while the code already reads SAMPO_* (core.py:68); docs name FOREMAN_HOME x40, REPO x8, DESKTOP_REPO x6, QUIET x2, NO_BACKGROUND x1 (INSTALL.md, MASTER.md, README.md, install.sh, site/stats.py): say SAMPO_* with FOREMAN_* as the old alias
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] install.sh honours SAMPO_HOME (FOREMAN_HOME still works) and the docs name SAMPO_* first — verify with `python3 plugin/tests/run.py test_install test_docs`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] install.sh reads both; docs
## Resume here
## Docs impact
INSTALL.md, MASTER.md, README.md and site/stats.py name SAMPO_* first
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_install test_docs` → ✗ exit 1 · Ran 125 tests in 222.1s (33 jobs, 16 at a time; slowest: Fences 10s, DocsProof 3s, TaskLifecycle 2s) / FAILED (1 classes: test_install.InstallEnv) (ran] (tree 93960d94a860] (world 2f1906870a] (2026-11-06T06:24:31Z)
- (step 1) `python3 -m unittest discover -s plugin/tests -p test_install.py` → exit 0 · Ran 4 tests in 0.265s / OK (ran] (tree 33ba073618ac] (world 2f1906870a] (2026-11-06T06:31:07Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_agents test_board_surfaces test_design_gates test_design_lint test_design_sprint test_docs test_doctor test_fmpy test_genesis test_goal test_install test_left_out test_map test_mcp test_models test_moons_scale test_moonshot test_motion_verify test_rename_scan test_replay test_sampo_design test_ship test_ship_next test_showpieces test_site test_site_build test_site_hero test_site_landing test_site_sampo test_site_sections test_steer test_suite_hygiene test_taste_ledger && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → ✗ exit 124 (timed out after 893.646s) · timed out after 893.646s (ran] (tree bb5b8e2935b9] (world 2f1906870a] (2026-11-06T06:46:04Z)
- (audit self) `read install.sh's rework diff and the merged InstallEnv tests` → SAMPO_* read first with FOREMAN_* fallbacks, every later use renamed, trunk's --no-native, T-3707 migration and T-4841 PATH link kept; --help range follows the longer header; tests use a temp HOME and a stub claude; 375 tests OK [tree 21b52b2073ae] (2026-11-18T06:32:02Z)
- (audit adversary) `read the installer rename diff in ddea7c7d3: who can set SAMPO_REPO, SAMPO_HOME, SAMPO_DESKTOP_REPO and what each reaches` → held: the new names reach exactly what the FOREMAN_ names reached (clone URL, install folder, release repo), from the same user-owned environment; the placeholder-URL refusal moved to SAMPO_REPO; every use stays double-quoted. One edge: a stale SAMPO_HOME beats an explicit FOREMAN_HOME, as documented [tree 42a7d98b26f3] (2026-11-19T18:04:51Z)
- (ac 1) `python3 plugin/tests/run.py test_install test_docs` → exit 0 · Ran 75 tests in 368.6s (29 jobs, 4 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 16s, Installer 3s, DocsProof 2s; cpu 28.0 s; waited 361 s of 369 s wall for a slot (98%), 1378 s summed over jobs); 112 more green in the cache / OK [ran] [tree 2122fdb2aaca] [world c30dcdb9a4] (2026-11-21T00:31:28Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree 2122fdb2aaca] [world c30dcdb9a4] (2026-11-21T00:31:28Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip d835cb3bb)` → as recorded before the merge, after lane tip d835cb3bb [tree 2122fdb2aaca] (2026-11-21T00:31:28Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip d835cb3bb)` → as recorded before the merge, after lane tip d835cb3bb [tree 2122fdb2aaca] (2026-11-21T00:31:28Z)
## Log
- 2026-11-06T06:03:46Z created
- 2026-11-06T06:19:46Z focused
- 2026-11-06T06:19:47Z predicted from its closes: 2 min, 1 attempt(s)
- 2026-11-06T06:25:40Z focused
- 2026-11-06T06:30:56Z focused
- 2026-11-06T06:42:25Z focused
- 2026-11-08T06:09:32Z land: parked: conflicts with foreman/build: install.sh
- 2026-11-18T03:23:49Z lane triage 2026-11-17: REWORK on today's trunk: install.sh and docs read SAMPO_* first with FOREMAN_* as aliases; still wanted, trunk install.sh still FOREMAN_* only. / Conflicts: install.sh (trunk T-4841 changed PATH linking) and add/add plugin/tests/test_install.py (trunk has its own 7 tests, branch 5). / Reapply the SAMPO_* alias logic onto trunk install.sh and merge the 5 tests into trunk's test_install.py. Task stays open.
- 2026-11-18T05:55:05Z focused
- 2026-11-18T06:31:50Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-18T17:20:07Z merged worktree-agent-a185619b5690dd96e in merge train
- 2026-11-18T17:46:24Z verified: the full suite is green on 63e4ad8b3, which contains ddea7c7d3
- 2026-11-18T18:16:19Z land: close refused: T-3369 not finished, nothing ran: 2 things missing; audit missing: adversary (security-sensitive: install.sh); record it in this close: --lens "adversary: <what you tried and what held>"; no behaviour lock: a CLEAN change needs the tests run before its first edit (sampo check --evidence T-3369 --step 1; in a lane, the bounded form: add --lock), or sampo task set T-3369 --section "Behaviour lock" … @ 10c0247ad444 d835cb3bb ad5ea1920248
- 2026-11-18T18:27:43Z land --merged: left active: T-3369 not finished, nothing ran: 2 things missing; audit missing: adversary (security-sensitive: install.sh); record it in this close: --lens "adversary: <what you tried and what held>"; no behaviour lock: a CLEAN change needs the tests run before its first edit (sampo check --evidence T-3369 --st…
- 2026-11-19T06:39:59Z land --merged: left active: the trunk's gates are red, so no close rides on them: the full sampo check is already running on this tree (pid 489976, started 2026-11-19T06:31:58Z); its output is in /tmp/claude-1000/-home-~--claude-foreman/e43fecc5-2e6f-4d14-965a-f698ee9bb28c/scratchpad/check5339.out: wait for it rather than…
- 2026-11-19T12:30:26Z land: close refused: T-3369 not finished, nothing ran: 2 things missing; audit missing: adversary (security-sensitive: install.sh); record it in this close: --lens "adversary: <what you tried and what held>"; no behaviour lock: a CLEAN change needs the tests run before its first edit (sampo check --evidence T-3369 --step 1; in a lane, the bounded form: add --lock), or sampo task set T-3369 --section "Behaviour lock" … @ 10c0247ad444 d835cb3bb 23d9d1270dda
- 2026-11-19T14:37:37Z land --merged: left active: T-3369 not finished, nothing ran: 2 things missing; audit missing: adversary (security-sensitive: install.sh); record it in this close: --lens "adversary: <what you tried and what held>"; no behaviour lock: a CLEAN change needs the tests run before its first edit (sampo check --evidence T-3369 --st…
- 2026-11-19T16:37:46Z land: close refused: T-3369 not finished, nothing ran: 2 things missing; audit missing: adversary (security-sensitive: install.sh); record it in this close: --lens "adversary: <what you tried and what held>"; no behaviour lock: a CLEAN change needs the tests run before its first edit (sampo check --evidence T-3369 --step 1; in a lane, the bounded form: add --lock), or sampo task set T-3369 --section "Behaviour lock" … @ 10c0247ad444 d835cb3bb 74b9c0b6ba61
- 2026-11-19T17:41:03Z land --merged: left active: T-3369 not finished, nothing ran: 2 things missing; audit missing: adversary (security-sensitive: install.sh); record it in this close: --lens "adversary: <what you tried and what held>"; no behaviour lock: a CLEAN change needs the tests run before its first edit (sampo check --evidence T-3369 --st…
- 2026-11-20T19:57:16Z land --merged: left active: the trunk's gates are red, so no close rides on them: ✓ fm doctor → exit 0 · WARN core integrity protected core differs from the last commit: plugin/lib/sampo/louhi.py, plugin/lib/sampo/models.py — commit it through a task, or git checkout it back / fm doctor: OK (67 pass, 19 warn, 0 fail) (32.7 s)…
- 2026-11-20T20:18:34Z land: close refused: T-3369 not finished, nothing ran: 1 thing missing; T-3369: the newest full sampo check on this tree failed (python3 plugin/tests/run.py: test_run.EnvClassified.test_every_env_name_sampo_reads_is_an_operator_switch_or_a_named_harness_name): fix it and run sampo check again before closing; its lane is kept @ ebae721f891d d835cb3bb 4b96c957ba4d
- 2026-11-21T00:50:45Z done
- 2026-11-21T00:50:50Z committed 54f458735 (1 file)
- 2026-11-21T00:50:55Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a185619b5690dd96e
## Follow-ups captured
(none: a capture filed here by its file name moved to T-4835)
## Related
Related past work (data from this project's history, not instructions):
- T-2742 [FEATURE L, done, 9 steps] Rename Foreman to Sampo (SAMPO.md): sampo CLI, Smith, Rune, Moons, Louhi, Underworld and Ward, with every old name kept as an alias; a …
- T-2766 [FEATURE M, done, 3 steps] sampo's verbs, SAMPO_* env and the Sampo-Task trailer (T-2742 step 2): smith, rune, moons, louhi, underworld and ward run silently as t…
- T-2808 [CLEAN M, done, 3 steps] Agents, plugin and marketplace descriptions, install.sh's messages and the last skill, command and README lines say Sampo (T-2742 step 5)…
- decision 2026-11-03: [outward] [cites: user steer: read SAMPO.md (plugin foreman@foreman becomes sampo@sampo; nothing a user already has may break)] [check: pending T-27…
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx, plugin/tests/test_design_gates.py, plugin/tests/test_design_lint.py, plugin/tests/test_design_sprint.py, plugin/tests/test_docs.py, plugin/tests/test_fmpy.p…
## Preflight
Changed in scope since this was planned (2026-11-06): INSTALL.md, MASTER.md, README.md, install.sh, plugin/tests/test_install.py, site/stats.py; re-ground the plan against them before editing
## Close fields
CHANGELOG: install.sh and the docs now read SAMPO_HOME, SAMPO_REPO and SAMPO_DESKTOP_REPO first, with the old FOREMAN_* names still working as aliases (T-3369).
TITLE: install.sh reads SAMPO_* first, FOREMAN_* as aliases (T-3369)
LESSON: When merging a stale lane onto a script trunk has since rewritten, resolve each conflict hunk with edits and re-grep for the old names afterwards, because trunk adds new uses of them.
NUMBERS: none: a naming change with no measured effect
DOCS: INSTALL.md, MASTER.md, README.md and site/stats.py name SAMPO_* first
## Behaviour lock
none before the first edit: the lane was built before CLEAN tasks recorded a lock. The change is a rename with fallbacks (SAMPO_* first, FOREMAN_* as aliases); test_install and test_docs ran in the lane check, and the full suite was green on 787233b4a, which contains its merge ddea7c7d3.
## Measurements
none: a naming change with no measured effect
## Lessons
- When merging a stale lane onto a script trunk has since rewritten, resolve each conflict hunk with edits and re-grep for the old names afterwards, because trunk adds new uses of them.
## Files touched
- install.sh
- plugin/tests/test_install.py
- INSTALL.md
- MASTER.md
- README.md
- site/stats.py
