---
id: T-4096
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/tests/test_private_terms.py, plugin/tests/test_misses_why.py, CHANGELOG.md]
depends_on: []
source: user
created: 2026-11-09T17:13:47Z
updated: 2026-11-09T22:40:19Z
base: ddbc1ddec43e86a66d7e58644efe3dc8fd8cc92a
base_tree: e327e56857a7cb6875992f29ad8abf459288cb90
predict_minutes: 16
predict_attempts: 1
plan0_at: 2026-11-09T17:15:39Z
plan0_scope: [plugin/tests/test_private_terms.py, plugin/tests/test_misses_why.py, CHANGELOG.md]
verified: strong
lane_stop: merged 2026-11-09T22:37:49Z
lane_stop_tip: 3b575e3ca1848899d22a4ca31a3f26761ee624da
lane_verified: 697cad987a87e7836f754ef9dbe42ae8966853b6
---
# FIX: ship refused on a private term (the JARVIS login) in test_misses_why.py, added by T-3931; nothing scans the tracked tree for the user's private terms before ship, so a test now does
## Raw request
> FIX: ship refused on a private term (the JARVIS login) in test_misses_why.py, added by T-3931; nothing scans the tracked tree for the user's private terms before ship, so a test now does
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] no tracked file holds one of the user's private terms — verify with `python3 plugin/tests/run.py test_private_terms`
- [x] test_misses_why still passes with a made-up login — verify with `python3 plugin/tests/run.py test_misses_why`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] red: a tree-wide private-term test
2. [x] fix: a made-up login in test_misses_why
## Resume here
## Docs impact
none: a test
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_private_terms` → red as expected (exit 1) · Ran 1 tests in 1.3s (1 jobs, 16 at a time; slowest: TrackedTree 0s; cpu 1.3 s); 2 more green in the cache / FAILED (1 classes: test_private_terms.TrackedTree) [ran] [tree 1f19808e7fe7] [world 3c28630d6b] (2026-11-09T17:16:10Z)
- (step 2) `python3 plugin/tests/run.py test_misses_why` → exit 0 · Ran 0 tests in 1.5s (0 jobs, 16 at a time; slowest: ; cpu 1.0 s); 23 more green in the cache / OK [ran] [tree 43c7895e60a1] [world 3c28630d6b] (2026-11-09T17:16:46Z)
- (ac 1) `python3 plugin/tests/run.py test_private_terms` → exit 0 · Ran 1 tests in 66.6s (1 jobs, 16 at a time; slowest: TrackedTree 0s; cpu 3.8 s); 2 more green in the cache / OK [ran] [tree 43c7895e60a1] [world 3c28630d6b] (2026-11-09T17:17:54Z)
- (ac 2) `python3 plugin/tests/run.py test_misses_why` → exit 0 · Ran 0 tests in 1.5s (0 jobs, 16 at a time; slowest: ; cpu 1.0 s); 23 more green in the cache / OK [ran] [tree 43c7895e60a1] [world 3c28630d6b] (2026-11-09T17:17:56Z)
- `python3 plugin/tests/run.py test_private_terms` → exit 0 · Ran 1 tests in 26.5s (1 jobs, 16 at a time; slowest: TrackedTree 0s; cpu 6.3 s); 2 more green in the cache / OK (start tree + this task's tests) [ran] [tree 43c7895e60a1] [world 3c28630d6b] (2026-11-09T17:18:26Z)
- `python3 plugin/tests/run.py test_private_terms` → exit 0 · Ran 0 tests in 2.4s (0 jobs, 16 at a time; slowest: ; cpu 1.9 s); 3 more green in the cache / OK [ran] [tree 43c7895e60a1] [world 3c28630d6b] (2026-11-09T17:18:26Z)
- (ac 1) `python3 plugin/tests/run.py test_private_terms` → exit 0 · reused: the same command passed on this tree and world at 2026-11-09T17:18:26Z [ran] [tree 43c7895e60a1] [world 3c28630d6b] (2026-11-09T17:18:31Z)
- (ac 2) `python3 plugin/tests/run.py test_misses_why` → exit 0 · reused: the same command passed on this tree and world at 2026-11-09T17:17:56Z [ran] [tree 43c7895e60a1] [world 3c28630d6b] (2026-11-09T17:18:31Z)
- (audit intent) `self: read the diff: test_private_terms.TrackedTree greps the checkout's tracked files (git grep -F -i -I -l, the needles in a 0600 temp file, never argv) for the longest literal part of each of the user's terms (helpers.PRIVATE_TERMS, read before the test state moves; CI: a made-up one), then confirms each hit with core.has_private and names files only; test_misses_why's remote target is a made-up login; both suites green` → the ship's refusal is answered (the term is gone from the tree, so fm ship's T-3999 path sends main one commit without it, no history rewrite) and the cause is caught earlier: the gate suite now fails on any tracked file that names a private term [tree 43c7895e60a1] (2026-11-09T17:18:31Z)
- (audit edge) `self: read the diff: test_private_terms.TrackedTree greps the checkout's tracked files (git grep -F -i -I -l, the needles in a 0600 temp file, never argv) for the longest literal part of each of the user's terms (helpers.PRIVATE_TERMS, read before the test state moves; CI: a made-up one), then confirms each hit with core.has_private and names files only; test_misses_why's remote target is a made-up login; both suites green` → no terms (CI): the made-up glob matches nothing; a host glob's needle is its longest literal part and has_private decides, so a near-miss word never fails it; binary files are skipped (-I); git grep exit 1 (no match) passes, 128 fails loudly [tree 43c7895e60a1] (2026-11-09T17:18:31Z)
- (audit adversary) `self: read the diff: test_private_terms.TrackedTree greps the checkout's tracked files (git grep -F -i -I -l, the needles in a 0600 temp file, never argv) for the longest literal part of each of the user's terms (helpers.PRIVATE_TERMS, read before the test state moves; CI: a made-up one), then confirms each hit with core.has_private and names files only; test_misses_why's remote target is a made-up login; both suites green` → the assertion lists file paths only, so a failing run never prints the term; the needles file is 0600 and deleted on close [tree 43c7895e60a1] (2026-11-09T17:18:31Z)
- (audit self) `self: read the diff: test_private_terms.TrackedTree greps the checkout's tracked files (git grep -F -i -I -l, the needles in a 0600 temp file, never argv) for the longest literal part of each of the user's terms (helpers.PRIVATE_TERMS, read before the test state moves; CI: a made-up one), then confirms each hit with core.has_private and names files only; test_misses_why's remote target is a made-up login; both suites green` → no findings [tree 43c7895e60a1] (2026-11-09T17:18:31Z)
## Log
- 2026-11-09T17:13:47Z created
- 2026-11-09T17:13:51Z set scope=['plugin/tests/test_private_terms.py', 'plugin/tests/test_misses_why.py', 'CHANGELOG.md']
- 2026-11-09T17:15:32Z lane: ~/.claude/foreman.lanes/T-4096 on foreman/T-4096
- 2026-11-09T17:15:39Z focused
- 2026-11-09T17:15:39Z predicted from its closes: 16 min, 1 attempt(s)
- 2026-11-09T17:22:37Z done
- 2026-11-09T17:22:43Z committed 11ff662e1 (1 file)
- 2026-11-09T18:06:42Z left out of a merge train: its merge turns the gates red: fm doctor; blamed: bisection, 1 probe(s) of the whole red gate
    WARN  unloaded skills      named in sessions, never loaded in 30 days: intake ×21, debug-test ×6; reword the description or retire it
    WARN  state size           foreman-4a056f 5807 MB (most in exam: 5019 MB; fm tidy --apply prunes graded exam runs' old work copies (14+ days, a newer run graded since)) > 200 MB: fm tidy --apply prunes and rolls the rest
    WARN  briefs               config-c6930b: STATE.md differs from the briefs (fm tidy --apply regenerates it); foreman-desktop-d33873: STATE.md differs from the briefs (fm tidy --apply regenerates it); foreman-improve-20260927-4cffe6: STATE.md differs from the briefs (fm tidy --apply regenerates it); gitter-588bc6: STATE.md differs from the briefs (fm tidy --apply regenerates it); jarvis-code-b7eb35: STATE.md differs from the briefs (fm tidy --apply regenerates it); jarvis-fa4d9b: STATE.md differs from the briefs (fm tidy --apply regenerates it); music-fndr-1bacd7: STATE.md differs from the briefs (fm tidy --apply regenerates it); nixie-40ed57: STATE.md differs from the briefs (fm tidy --apply regenerates it); six-to-four-7c1cc3: STATE.md differs from the briefs (fm tidy --apply regenerates it); six-to-four-print-9f6635: STATE.md differs from the briefs (fm tidy --apply regenerates it); trader-feebec: STATE.md differs from the briefs (fm tidy --apply regenerates it); volt-89d78b: STATE.md differs from the briefs (fm tidy --apply regenerates it)
    WARN  outcomes             69 shipped feature(s) never showed their outcome; oldest foreman-4a056f T-1410 (verb:vetoes, silent): sampo outcomes --silent
    WARN  views                views don't match the briefs in trader-feebec: fm doctor --fix regenerates them
    WARN  proof worlds         541 done task(s) proved in a world that moved since: T-1344 (python changed); T-1476 (python changed); T-2068 (python changed); T-2261 (python changed); T-2334 (python changed) …; rerun their checks
    WARN  flaky tests          test_check_paths.CheckSkip.test_another_tasks_red_first_test_is_skipped_and_named 86% (6 of 7; python3 plugin/tests/run.py); test_close_gates.CloseGates.test_a_close_that_breaks_a_linked_test_is_refused 86% (6 of 7; python3 plugin/tests/run.py); test_check_paths.CheckSkip.test_a_red_test_in_this_tasks_scope_still_runs 80% (8 of 10; python3 plugin/tests/run.py)
    WARN  usage burn           context per reply averages 252k over 13049 replies → sessions compact late: your settings set a 400k compact window (Sampo leaves your choice alone); /compact long sessions at task boundaries; 132 sessions replied in the same hour → each one multiplies usage: fm drive off in the ones nobody watches, or fm run one queue headless; weekly usage is on pace to run out 114 h before its reset → optional work already waits; fewer sessions, or the causes above; /usage names Claude Code's own causes, f applies them
    WARN  release age          579 unreleased CHANGELOG entries, 7 days since 1.2.51: fm release
    WARN  version skew         config-c6930b ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); gitter-588bc6 ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); trader-feebec ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); volt-89d78b ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …) — restart their sessions on the new Sampo
    WARN  statusline           checking a worktree of the installed checkout: statusLine is '~/.claude/foreman/plugin/hooks/statusline'
    WARN  rules symlink        checking a worktree of the installed checkout: ~/.claude/rules/foreman.md → ~/.claude/foreman/plugin/rules/foreman.md
    FAIL  hook latency         SessionStart p95 178.0ms > 150ms
    
    fm doctor: FAILED (64 pass, 14 warn, 1 fail)
- 2026-11-09T18:13:05Z land: parked: its merge turns the gates red: fm doctor; blamed: bisection, 1 probe(s) of the whole red gate
    WARN  unloaded skills      named in sessions, never loaded in 30 days: intake ×21, debug-test ×6; reword the description or retire it
    WARN  state size           foreman-4a056f 5807 MB (most in exam…
- 2026-11-09T21:18:51Z unparked: the land's park blamed it for fm doctor's SessionStart hook latency at load 30; its diff is tests only (T-4098 captures the false blame)
- 2026-11-09T21:34:13Z left out of a merge train: its merge turns the gates red: fm doctor; blamed: bisection, 1 probe(s) of the whole red gate
    WARN  unloaded skills      named in sessions, never loaded in 30 days: intake ×21, debug-test ×6; reword the description or retire it
    WARN  state size           foreman-4a056f 5805 MB (most in exam: 5019 MB; fm tidy --apply prunes graded exam runs' old work copies (14+ days, a newer run graded since)) > 200 MB: fm tidy --apply prunes and rolls the rest
    WARN  briefs               config-c6930b: STATE.md differs from the briefs (fm tidy --apply regenerates it); foreman-desktop-d33873: STATE.md differs from the briefs (fm tidy --apply regenerates it); foreman-improve-20260927-4cffe6: STATE.md differs from the briefs (fm tidy --apply regenerates it); gitter-588bc6: STATE.md differs from the briefs (fm tidy --apply regenerates it); jarvis-code-b7eb35: STATE.md differs from the briefs (fm tidy --apply regenerates it); jarvis-fa4d9b: STATE.md differs from the briefs (fm tidy --apply regenerates it); music-fndr-1bacd7: STATE.md differs from the briefs (fm tidy --apply regenerates it); nixie-40ed57: STATE.md differs from the briefs (fm tidy --apply regenerates it); six-to-four-7c1cc3: STATE.md differs from the briefs (fm tidy --apply regenerates it); six-to-four-print-9f6635: STATE.md differs from the briefs (fm tidy --apply regenerates it); trader-feebec: STATE.md differs from the briefs (fm tidy --apply regenerates it); volt-89d78b: STATE.md differs from the briefs (fm tidy --apply regenerates it)
    WARN  outcomes             69 shipped feature(s) never showed their outcome; oldest foreman-4a056f T-1410 (verb:vetoes, silent): sampo outcomes --silent
    WARN  views                views don't match the briefs in trader-feebec: fm doctor --fix regenerates them
    WARN  proof worlds         541 done task(s) proved in a world that moved since: T-1344 (python changed); T-1476 (python changed); T-2068 (python changed); T-2261 (python changed); T-2334 (python changed) …; rerun their checks
    WARN  flaky tests          test_check_paths.CheckSkip.test_another_tasks_red_first_test_is_skipped_and_named 86% (6 of 7; python3 plugin/tests/run.py); test_close_gates.CloseGates.test_a_close_that_breaks_a_linked_test_is_refused 86% (6 of 7; python3 plugin/tests/run.py); test_check_paths.CheckSkip.test_a_red_test_in_this_tasks_scope_still_runs 80% (8 of 10; python3 plugin/tests/run.py)
    WARN  usage burn           context per reply averages 242k over 12052 replies → sessions compact late: your settings set a 400k compact window (Sampo leaves your choice alone); /compact long sessions at task boundaries; 132 sessions replied in the same hour → each one multiplies usage: fm drive off in the ones nobody watches, or fm run one queue headless; weekly usage is on pace to run out 111 h before its reset → optional work already waits; fewer sessions, or the causes above; /usage names Claude Code's own causes, f applies them
    WARN  release age          579 unreleased CHANGELOG entries, 7 days since 1.2.51: fm release
    WARN  version skew         config-c6930b ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); gitter-588bc6 ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); trader-feebec ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); volt-89d78b ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …) — restart their sessions on the new Sampo
    WARN  statusline           checking a worktree of the installed checkout: statusLine is '~/.claude/foreman/plugin/hooks/statusline'
    WARN  rules symlink        checking a worktree of the installed checkout: ~/.claude/rules/foreman.md → ~/.claude/foreman/plugin/rules/foreman.md
    FAIL  hook latency         SessionStart p95 189.9ms > 150ms
    
    fm doctor: FAILED (64 pass, 14 warn, 1 fail)
- 2026-11-09T21:34:15Z land: parked: its merge turns the gates red: fm doctor; blamed: bisection, 1 probe(s) of the whole red gate
    WARN  unloaded skills      named in sessions, never loaded in 30 days: intake ×21, debug-test ×6; reword the description or retire it
    WARN  state size           foreman-4a056f 5805 MB (most in exam…
- 2026-11-09T22:37:49Z merged foreman/T-4096 in merge train
- 2026-11-09T22:37:51Z lane removed: ~/.claude/foreman.lanes/T-4096
- 2026-11-09T22:40:19Z verified: the full suite is green on 697cad987
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3999 [SECURITY M, done, 3 steps] SECURITY: a builder committed a private remote address (the JARVIS login) into plugin/tests/test_bus.py (T-3932, merge 117c0126); ever…
- T-3551 [SECURITY M, done, 3 steps] The genesis tower pushes site/genesis, site/cards and the stats file straight to the… — lesson: Every path that pushes to a public rem…
- T-3529 [SECURITY M, done, 3 steps] Private terms: the user's private domain names never reach the repo: sampo private add TERM (kept in state, outside git), the mirror e…
- decision 2026-11-07: T-3574: mirror file names holding the user's GitHub handle (T-2811, T-2846) are left as they are
- similar past tasks were M: consider --tier M
- similar finished tasks took 3–3 steps
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx
## Close fields
CHANGELOG: a test scans every tracked file for the user's private terms (sampo private), so a merge's gate run finds one before fm ship refuses it hours later; test_misses_why's remote uses a made-up login (T-4096)
TITLE: the tracked tree is scanned for private terms before any merge (T-4096)
LESSON: a privacy rule checked only at the last step (the push) lets the leak sit in history for hours and stalls every ship after it; check it where the code enters, at the gate
NUMBERS: 60 merges held from main for 9 h by one test line
DOCS: none: a test
## Measurements
60 merges held from main for 9 h by one test line
## Why not caught
only fm ship and the .sampo mirror scanned for private terms; tests checked two named files (models.py, the louhi profiles), never the whole tree
## Lessons
- a privacy rule checked only at the last step (the push) lets the leak sit in history for hours and stalls every ship after it; check it where the code enters, at the gate
## Files touched
- plugin/tests/test_misses_why.py
- plugin/tests/test_private_terms.py
