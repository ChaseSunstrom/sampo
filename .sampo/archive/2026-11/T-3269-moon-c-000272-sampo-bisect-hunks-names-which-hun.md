---
id: T-3269
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/bisecthunk.py, plugin/lib/fmbisecthunk.py, plugin/lib/sampo/cli.py, plugin/tests/test_bisect_hunks.py, MASTER.md, docs/map/files-lib-2.md, CHANGELOG.md]
depends_on: []
source: user
created: 2026-11-06T02:27:24Z
updated: 2026-11-09T09:08:34Z
builder_model: haiku
base: 765a22b77b22af18a892211fd3de9d0406e32331
base_tree: 071ce7ade6d7c67455589e1ccf1849a17065d3fa
predict_minutes: 4
predict_attempts: 1
plan0_at: 2026-11-06T02:28:23Z
plan0_scope: [plugin/lib/sampo/bisecthunk.py, plugin/lib/sampo/cli.py, plugin/tests/test_bisect_hunks.py, CHANGELOG.md]
builder_returned: 2026-11-06T04:01:04Z
lane_stop: merged 2026-11-08T05:08:31Z
lane_verified: 49cddfd7e86456520a7aa7fd81a2681550ee1833
verified: strong
unproven: [docs]
---
# Moon C-000272: sampo bisect --hunks names which hunk of the first bad commit breaks the check
## Raw request
> Moon C-000272: sampo bisect --hunks names which hunk of the first bad commit breaks the check
## Interpretation
Reading 1 (chosen): when a check goes red, sampo bisect already names the first bad commit and its files (cli.py cmd_bisect:5378, first_bad); this adds --hunks, which says which hunk of that commit matters, by reverting each hunk alone in a throwaway worktree and re-running the check (reuses _hunks/_revert_hunk from task prove --hunks, cli.py:2231). Reading 2 (ruled out): a general replay-with-changed-input pipeline stepper, because Sampo has no pipeline-state model and the bisect plus hunk revert is the same what-if for code.
## Assumptions (confidence)
## Acceptance criteria
- [x] bisect --hunks reverts each hunk of the first bad commit alone in a throwaway worktree and names those after which the check passes (file, line range) — verify with `python3 plugin/tests/run.py test_bisect_hunks`
- [x] a commit whose bad change spans two hunks of two files names only the culprit hunk, and the user's tree and worktrees list are unchanged afterwards — verify with `python3 plugin/tests/run.py test_bisect_hunks`
- [x] existing bisect output is unchanged without --hunks — verify with `python3 plugin/tests/run.py test_diagnosis`
## Non-goals
## Approach (options → choice → why)
1. New module bisecthunk.py with culprit_hunks(), lazy-importing cli._hunks/_revert_hunk, plus a --hunks flag in cmd_bisect. Likely outcome: small diff, one cli.py touch, hunk-level answer.
2. Extend task_prove_hunks to take a commit range. Likely outcome: edits the large cli.py function that other lanes touch, merge conflicts.
3. Revert whole files instead of hunks. fails if: a commit's file holds both the culprit and innocent changes, which is the common case.
4. Do less: print git show --stat only. Likely outcome: already what bisect does, no new value.

Choice 1 (85%): isolates new logic in its own module and reuses the proven hunk revert. Captured: none.
## Risks and rollback
Blast radius (sampo graph blast): co-changes MASTER.md, plugin/lib/fmcli.py, plugin/lib/fmgenesis.py, plugin/tests/test_genesis.py, plugin/lib/fmcore.py; past FIXes T-1303, T-1468, T-1473, T-1485, T-1521.
## Execution prompt
## Steps
1. [x] failing test first: temp repo, 3-commit history, one commit with two hunks, only one breaks the check
2. [x] new module plugin/lib/sampo/bisecthunk.py: culprit_hunks(root, sha, cmd, timeout) reusing cli._hunks/_revert_hunk via lazy import
3. [x] add --hunks flag to the bisect parser and print the culprit hunks in cmd_bisect (small edit)
4. [x] CHANGELOG line, run the two test modules
## Resume here
<!-- auto -->
- 2026-11-06T03:38:35Z step 1/4: failing test first: temp repo, 3-commit history, one commit with two hunks, only one breaks the check
- git: worktree-agent-a71b68a594cef35d3; 0 uncommitted
## Docs impact
docs/map/files-lib-2.md
## Verification evidence
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_bisect_hunks` → ✗ exit 1 · Ran 4 tests in 2.5s (1 jobs, 16 at a time; slowest: Hunks 1s) / FAILED (1 classes: test_bisect_hunks.Hunks) [ran] [tree 41ddc0b340e6] [world 2f1906870a] (2026-11-06T02:30:06Z)
- (step 2) `nice -n 10 python3 plugin/tests/run.py test_bisect_hunks` → exit 0 · Ran 4 tests in 8.8s (4 jobs, 16 at a time; slowest: Hunks.test_the_hunk_whose_revert_passes_is_named 7s, Hunks.test_no_single_hunk_is_named_when_two_are_needed 5s, Hunks.test_the_user_tree_and_worktre [ran] [tree e64dd289f686] [world 2f1906870a] (2026-11-06T02:33:12Z)
- (step 3) `nice -n 10 python3 plugin/tests/run.py test_diagnosis` → exit 0 · Ran 14 tests in 32.9s (8 jobs, 16 at a time; slowest: Refuted 30s, NewWork 13s, WhyNotCaught 13s) / OK [ran] [tree e64dd289f686] [world 2f1906870a] (2026-11-06T02:33:47Z)
- (step 4) `nice -n 10 python3 plugin/tests/run.py test_bisect_hunks` → exit 0 · Ran 4 tests in 5.0s (4 jobs, 16 at a time; slowest: Hunks.test_the_hunk_whose_revert_passes_is_named 4s, Hunks.test_no_single_hunk_is_named_when_two_are_needed 3s, Hunks.test_the_user_tree_and_worktre [ran] [tree 14a2cc57d075] [world 2f1906870a] (2026-11-06T02:34:34Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_ambient test_bisect_hunks test_board_export test_bookkeeping test_bus test_cli test_code test_design_tokens test_docs test_docsdrift test_doctor test_exam test_find test_genesis test_goal test_hooks test_inbox_spec test_kalevala test_left_out test_library test_louhi_models test_mcp test_mint test_models test_moons_scale test_parallel test_proof test_rename_scan test_scaffold test_session_fixes test_showpieces test_site_build test_small_cards test_snapshots test_ui_signals test_verify_alias && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → exit 0 · 0 fail / Ran 174 tests across 6 files. [65.88s] [ran] [tree 14a2cc57d075] [world 2f1906870a] (2026-11-06T02:46:33Z)
- (step 1) `PYTHON_CPU_COUNT=2 nice -n 10 python3 plugin/tests/run.py test_bisect_hunks` → ✗ exit 1 · Ran 9 tests in 65.3s (9 jobs, 2 at a time; slowest: Hunks.test_the_hunk_whose_revert_passes_is_named 21s, Hunks.test_no_single_hunk_is_named_when_two_are_needed 20s, Hunks.test_the_json_carries_the_ou [ran] [tree 3e180f7a4da9] [world 2f1906870a] (2026-11-06T03:43:13Z)
- (step 2) `PYTHON_CPU_COUNT=2 nice -n 10 python3 plugin/tests/run.py test_bisect_hunks` → exit 0 · Ran 9 tests in 46.5s (9 jobs, 2 at a time; slowest: Hunks.test_the_hunk_whose_revert_passes_is_named 14s, Hunks.test_no_single_hunk_is_named_when_two_are_needed 14s, Hunks.test_without_the_flag_the_ou [ran] [tree 59da663aba18] [world 2f1906870a] (2026-11-06T03:46:43Z)
- (step 3) `PYTHON_CPU_COUNT=2 nice -n 10 python3 plugin/tests/run.py test_diagnosis` → exit 0 · Ran 14 tests in 118.5s (14 jobs, 2 at a time; slowest: NewWork 33s, Refuted.test_the_rarest_shared_scope_ranks_first_and_the_scan_is_bounded 23s, Fingerprint 21s) / OK [ran] [tree 59da663aba18] [world 2f1906870a] (2026-11-06T03:48:48Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_ambient test_bisect_hunks test_board_export test_bookkeeping test_bus test_cli test_code test_design_tokens test_docs test_docsdrift test_doctor test_exam test_find test_genesis test_goal test_hooks test_inbox_spec test_kalevala test_left_out test_library test_louhi_models test_mcp test_mint test_models test_moons_scale test_parallel test_proof test_rename_scan test_scaffold test_session_fixes test_showpieces test_site_build test_small_cards test_snapshots test_ui_signals test_verify_alias && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → exit 0 · 0 fail / Ran 174 tests across 6 files. [91.05s] [ran] [tree 59da663aba18] [world 2f1906870a] (2026-11-06T04:00:32Z)
- (step 4) `sampo check --affected --evidence T-3269` → exit 0 · ✓ affected tests only (37): python3 plugin/tests/run.py test_ambient test_bisect_hunks test_board_export test_bookkeeping test_bus test_cli test_code test_design_tokens test_docs test_docsdrift test_d [ran] [tree 59da663aba18] [world 2f1906870a] (2026-11-06T04:00:33Z)
- (audit intent) `read merged diff (sampo/bisecthunk.py, cli.py bisect --hunks, fmbisecthunk alias, test_bisect_hunks): each hunk of the first bad commit reverted alone in a throwaway worktree, hunks whose revert passes the check are named by file and line range; test_bisect_hunks 9 green; default bisect output path untouched` → no issues [tree 5c36e2e359fd] (2026-11-08T17:58:09Z)
- (audit edge) `root commit uses the empty tree as parent; more than 60 hunks tests the first 60 and says so (MAX_HUNKS); a timeout counts as failing; worktree creation failure yields None; scratch_worktree removes only its own worktree and admin record, not a whole-repo prune` → no issues [tree 5c36e2e359fd] (2026-11-08T17:58:09Z)
- (audit adversary) `the check runs via sh -c in a scratch worktree with stdin closed, its own session, process group SIGKILLed afterwards, PYTHONDONTWRITEBYTECODE set; the command is the user's own check, not data from the repo, so no new injection surface; user's tree and worktree list verified unchanged by the test` → held, no issues [tree 5c36e2e359fd] (2026-11-08T17:58:09Z)
- (ac 1) `python3 plugin/tests/run.py test_bisect_hunks` → exit 0 · Ran 9 tests in 64.7s (1 jobs, 16 at a time; slowest: Hunks 5s; cpu 6.2 s) / OK [ran] [tree fa54f69dca37] [world 3c28630d6b] (2026-11-09T09:07:48Z)
- (ac 2) `python3 plugin/tests/run.py test_bisect_hunks` → exit 0 · Ran 9 tests in 64.7s (1 jobs, 16 at a time; slowest: Hunks 5s; cpu 6.2 s) / OK [ran] [tree fa54f69dca37] [world 3c28630d6b] (2026-11-09T09:07:48Z)
- (ac 3) `python3 plugin/tests/run.py test_diagnosis` → exit 0 · Ran 1 tests in 49.8s (1 jobs, 16 at a time; slowest: Ladder 1s; cpu 4.3 s); 13 more green in the cache / OK [ran] [tree fa54f69dca37] [world 3c28630d6b] (2026-11-09T09:07:48Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree fa54f69dca37] [world 3c28630d6b] (2026-11-09T09:07:48Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3658249db)` → as recorded before the merge, after lane tip 3658249db [tree fa54f69dca37] (2026-11-09T09:07:48Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3658249db)` → as recorded before the merge, after lane tip 3658249db [tree fa54f69dca37] (2026-11-09T09:07:48Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3658249db)` → as recorded before the merge, after lane tip 3658249db [tree fa54f69dca37] (2026-11-09T09:07:48Z)
## Log
- 2026-11-06T02:27:24Z created
- 2026-11-06T02:27:30Z set scope=['plugin/lib/sampo/bisecthunk.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_bisect_hunks.py', 'CHANGELOG.md']
- 2026-11-06T02:27:31Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3269.builder.md
- 2026-11-06T02:28:22Z focused
- 2026-11-06T02:28:23Z predicted from its closes: 4 min, 1 attempt(s)
- 2026-11-06T02:32:12Z set scope=['plugin/lib/sampo/bisecthunk.py', 'plugin/lib/fmbisecthunk.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_bisect_hunks.py', 'MASTER.md', 'docs/map/files-lib-2.md', 'CHANGELOG.md']
- 2026-11-06T02:32:13Z scope widened: the brief's standing rules need the fm shim (fmbisecthunk.py), a MASTER.md bullet and a docs/map line for the new module
- 2026-11-07T16:20:06Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py, failing test_rename_aliases.RenameAliases; blamed: bisection, 2 probe(s) of the whole red gate
    'fmbisecthunk'
    
    - ['fmbisecthunk', 'fmmodmutate', 'fmobjections']
    + [] : not exactly the shim
    
    ----------------------------------------------------------------------
    Ran 9 tests in 5.355s
    
    FAILED (failures=1, errors=3)
    
      failed class: test_rename_aliases.RenameAliases
    
    Ran 7628 tests in 291.5s (3151 jobs, 16 at a time; slowest: Rendered 108s, LeanKindGateHookDelay 55s, Page.test_sparks_travel_from_caller_to_model_at_desktop_and_phone 44s)
    
    FAILED (1 classes: test_rename_aliases.RenameAliases)
- 2026-11-08T05:08:31Z merged worktree-agent-a71b68a594cef35d3 in merge train
- 2026-11-08T05:09:49Z verified: the full suite is green on 1c74379ca, which contains 49cddfd7e
- 2026-11-08T17:58:10Z close-prep: close fields, docs impact, intent+edge+adversary audits
- 2026-11-08T20:19:24Z land: close refused: T-3269 not finished, nothing ran:; edited outside scope [plugin/lib/sampo/bisecthunk.py, plugin/lib/fmbisecthunk.py, plugin/lib/sampo/cli.py, plugin/tests/test_bisect_hunks.py, MASTER.md, docs/map/files-lib-2.md, CHANGELOG.md]: .claude-plugin/marketplace.json, .github/workflows/test.yml, .gitignore, BUILD_PROMPT.md, INSTALL.md, demo/record_live.py, design/site/12-forge-illustrated/_src/page.html,… @ 7017be9350cf 3658249db
- 2026-11-09T02:56:14Z land: close refused: T-3269 not finished, nothing ran:; edited outside scope [plugin/lib/sampo/bisecthunk.py, plugin/lib/fmbisecthunk.py, plugin/lib/sampo/cli.py, plugin/tests/test_bisect_hunks.py, MASTER.md, docs/map/files-lib-2.md, CHANGELOG.md]: .claude-plugin/marketplace.json, .github/workflows/test.yml, .gitignore, BUILD_PROMPT.md, INSTALL.md, demo/record_live.py, design/site/12-forge-illustrated/_src/page.html,… @ 7017be9350cf 3658249db
- 2026-11-09T09:08:13Z done
- 2026-11-09T09:08:19Z committed 4fe8950d6 (1 file)
- 2026-11-09T09:08:34Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a71b68a594cef35d3
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-2766 [FEATURE M, done, 3 steps] sampo's verbs, SAMPO_* env and the Sampo-Task trailer (T-2742 step 2): smith, rune, moons, louhi, underworld and ward run silently as t…
- T-2918 [FEATURE M, done, 4 steps] M-02 slice: sampo regen PATH deletes one of Sampo's own modules in a throwaway worktree and regrows it on the local 27B from its intent…
- T-2914 [FEATURE M, done, 3 steps] Meaning is planned, not labelled after: a user's M or L plan names each clause of their request that no criterion checks before work st…
- decision 2026-11-05: [costly] Parked T-3006 at a one-way, ambiguous step: failing tests with a fake model: the state message, the deliberate trigger, the check-before-ed…
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx, plugin/tests/test_cli.py, plugin/tests/test_mint.py, plugin/tests/test_rename_scan.py, plugin/tests/test_verify_alias.py
## Close fields
CHANGELOG: sampo bisect --hunks names the hunk of the first bad commit that breaks the check, by file and line range (T-3269)
TITLE: sampo bisect --hunks names the culprit hunk (T-3269)
DOCS: docs/map/files-lib-2.md
LESSON: run a check in its own process group and kill the group, so its children cannot outlive it and skew the next hunk
## Lessons
- run a check in its own process group and kill the group, so its children cannot outlive it and skew the next hunk
## Files touched
- plugin/tests/test_bisect_hunks.py
- plugin/lib/sampo/bisecthunk.py
- plugin/lib/sampo/cli.py
- plugin/lib/fmbisecthunk.py
- MASTER.md
- docs/map/files-lib-2.md
