---
id: T-6811
type: FIX
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/selfgate.py, plugin/lib/sampo/triggers.py, plugin/lib/sampo/selfcheck.py, plugin/tests/test_selfgate.py, plugin/tests/test_triggers.py, plugin/tests/fixtures/selfgate-holds.json, plugin/tests/test_art_card_pair.py]
depends_on: []
source: trial
created: 2026-11-26T01:51:31Z
updated: 2026-12-04T00:23:03Z
asked: derived
batch: [T-5572, T-5574, T-5575, T-5576, T-5577, T-5578, T-5579, T-5581]
planned_by: run-plan
plan_verify: [python3 -m pytest plugin/tests/test_selfgate.py plugin/tests/test_triggers.py -q, python3 -m pytest plugin/tests/test_self_aware.py plugin/tests/test_selfcheck.py -q, python3 -m pytest plugin/tests/test_selfgate.py -q -k T_2439 or T_2492 or T_2508]
base: 334865a07e624bec82fb3b9375f0f84c31afbd14
base_tree: c209ea2448c9e8b5e221352135112a1c54ac5aa7
lane_branch: foreman/T-6811
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-28T14:53:45Z
plan0_scope: [plugin/lib/sampo/selfgate.py, plugin/lib/sampo/triggers.py, plugin/lib/sampo/selfcheck.py, plugin/tests/test_selfgate.py, plugin/tests/test_triggers.py, plugin/tests/fixtures/selfgate-holds.json]
builder_model: haiku
review_tree: 33b8c0ac601f
changes_asked: a82419f7a63baacb9
changes_asked_at: 2026-11-28T15:03:35Z
changes_asked_tree: 33b8c0ac601f
paused_tree: 33b8c0ac601f34df6e6e562936d0f3f7c0ed7f6f
run_kept: ~/.claude/foreman.lanes/T-6811
parked_tip: 334865a07e624bec82fb3b9375f0f84c31afbd14
parked_for: T-9516
reviewed_tip: 97b8477d49f8423f935440eb60c7e1fbfe2a5e20
ptier: trivial
ptier_why: tests only
accepted_tip: 97b8477d49f8423f935440eb60c7e1fbfe2a5e20
accepted_at: 1796305254.4
---
# Batch: Self-fix T-2439 didn't hold: its trigge…; Self-fix T-2492 didn't hold: its trigge…; Self-fix T-2508 didn't hold:…
## Raw request
> T-5572: Self-fix T-2439 didn't hold: its trigger ci fired again
> (the key was seen 2 times in the 30 days before the fix and 39 times in the 14 days after it landed; to revert locally: git log --grep T-2439 names its commit, git revert it; or fix the cause again)
> T-5574: Self-fix T-2492 didn't hold: its trigger ci fired again
> (the key was seen 24 times in the 30 days before the fix and 25 times in the 14 days after it landed; to revert locally: git log --grep T-2492 names its commit, git revert it; or fix the cause again)
> T-5575: Self-fix T-2508 didn't hold: its trigger ci fired again
> (the key was seen 24 times in the 30 days before the fix and 25 times in the 14 days after it landed; to revert locally: git log --grep T-2508 names its commit, git revert it; or fix the cause again)
> T-5576: Self-fix T-2512 didn't hold: its trigger ci fired again
> (the key was seen 26 times in the 30 days before the fix and 24 times in the 14 days after it landed; to revert locally: git log --grep T-2512 names its commit, git revert it; or fix the cause again)
> T-5577: Self-fix T-2560 didn't hold: its trigger ci fired again
> (the key was seen 3 times in the 30 days before the fix and 74 times in the 14 days after it landed; to revert locally: git log --grep T-2560 names its commit, git revert it; or fix the cause again)
> T-5578: Self-fix T-2822 didn't hold: its trigger ci fired again
> (the key was seen 28 times in the 30 days before the fix and 28 times in the 14 days after it landed; to revert locally: git log --grep T-2822 names its commit, git revert it; or fix the cause again)
> T-5579: Self-fix T-2844 didn't hold: its trigger ci fired again
> (the key was seen 29 times in the 30 days before the fix and 27 times in the 14 days after it landed; to revert locally: git log --grep T-2844 names its commit, git revert it; or fix the cause again)
> T-5581: Self-fix T-3238 didn't hold: its trigger ci fired again
> (the key was seen 16 times in the 30 days before the fix and 69 times in the 14 days after it landed; to revert locally: git log --grep T-3238 names its commit, git revert it; or fix the cause again)
## Interpretation
Reading 1: do T-5572, T-5574, T-5575, T-5576, T-5577, T-5578, T-5579, T-5581 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6811. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-5572: Self-fix T-2439 didn't hold: its trigger ci fired again works — verify with `cd plugin/tests && python3 -m unittest test_prove`
- [x] T-5574: Self-fix T-2492 didn't hold: its trigger ci fired again works — verify with `cd plugin/tests && python3 -m unittest test_bus`
- [x] T-5575: Self-fix T-2508 didn't hold: its trigger ci fired again works — verify with `cd plugin/tests && python3 -m unittest test_projects`
- [x] T-5576: Self-fix T-2512 didn't hold: its trigger ci fired again works — verify with `cd plugin/tests && python3 -m unittest test_bus`
- [x] T-5577: Self-fix T-2560 didn't hold: its trigger ci fired again works — verify with `cd plugin/tests && python3 -m unittest test_ci_matrix`
- [x] T-5578: Self-fix T-2822 didn't hold: its trigger ci fired again works — verify with `cd plugin/tests && python3 -m unittest test_drill test_rename_cli test_library`
- [x] T-5579: Self-fix T-2844 didn't hold: its trigger ci fired again works — verify with `cd plugin/tests && python3 -m unittest test_ci_matrix`
- [x] T-5581: Self-fix T-3238 didn't hold: its trigger ci fired again works — verify with `cd plugin/tests && FOREMAN_CHROME=none python3 -m unittest test_callcards test_smith_cards test_art_card_pair`
## Non-goals
## Approach (options → choice → why)
1) use what exists: run 'git log --grep T-2439' to find each self-fix commit and git revert it; fails if: the revert conflicts with later commits or puts back the bug the fix removed. 2) do less: mark the eight triggers as known flakes and close them; likely outcome: the ci keeps firing and the reminder returns. 3) fix the cause again per key: write each failing test first, then fix; fails if: the eight keys share one root cause and the fixes repeat work. Choice 3 (60%): the brief asks for the cause to be fixed with tests written first, and reverting would undo fixes that did not hold.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanes.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/hooks.py, docs/map/files-lib-4.md, plugin/lib/sampo/core.py; past FIXes T-7148.
## Execution prompt
## Steps
1. [x] T-5572: Self-fix T-2439 didn't hold: its trigger ci fired again
2. [x] T-5574: Self-fix T-2492 didn't hold: its trigger ci fired again
3. [x] T-5575: Self-fix T-2508 didn't hold: its trigger ci fired again
4. [x] T-5576: Self-fix T-2512 didn't hold: its trigger ci fired again
5. [x] T-5577: Self-fix T-2560 didn't hold: its trigger ci fired again
6. [ ] T-5578: Self-fix T-2822 didn't hold: its trigger ci fired again  <- CURRENT
7. [x] T-5579: Self-fix T-2844 didn't hold: its trigger ci fired again
8. [x] T-5581: Self-fix T-3238 didn't hold: its trigger ci fired again
## Resume here
<!-- auto -->
- 2026-11-28T15:24:47Z step 6/8: T-5578: Self-fix T-2822 didn't hold: its trigger ci fired again
- git: foreman/T-6811; 1 uncommitted: plugin/tests/test_art_card_pair.py
- touched since last checkpoint: plugin/tests/test_art_card_pair.py
## Docs impact
## Verification evidence
- (step 1) `cd plugin/tests && python3 -m unittest test_prove` → exit 0 · OK (skipped=2) / <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-2816164-9sp39e3b/.runlock' mode='w' encoding='UTF-8'> [ran] [tree 33b8c0ac601f] [world c30dcdb9a4] (2026-11-28T14:58:50Z)
- (step 2) `cd plugin/tests && python3 -m unittest test_bus` → exit 0 · Ran 90 tests in 26.714s / OK [ran] [tree 33b8c0ac601f] [world c30dcdb9a4] (2026-11-28T14:59:19Z)
- (step 3) `cd plugin/tests && python3 -m unittest test_projects` → exit 0 · OK / <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-2856641-owdkn590/.runlock' mode='w' encoding='UTF-8'> [ran] [tree 33b8c0ac601f] [world c30dcdb9a4] (2026-11-28T14:59:21Z)
- (step 4) `cd plugin/tests && python3 -m unittest test_bus` → exit 0 · Ran 90 tests in 26.054s / OK [ran] [tree 33b8c0ac601f] [world c30dcdb9a4] (2026-11-28T14:59:47Z)
- (step 5) `cd plugin/tests && python3 -m unittest test_ci_matrix` → exit 0 · Ran 2 tests in 0.001s / OK [ran] [tree 33b8c0ac601f] [world c30dcdb9a4] (2026-11-28T14:59:48Z)
- (step 6) `cd plugin/tests && python3 -m unittest test_drill test_rename_cli test_library` → exit 0 · OK / <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-2881791-t6xm2ax9/.runlock' mode='w' encoding='UTF-8'> [ran] [tree 33b8c0ac601f] [world c30dcdb9a4] (2026-11-28T15:00:19Z)
- (step 7) `cd plugin/tests && python3 -m unittest test_ci_matrix` → exit 0 · Ran 2 tests in 0.001s / OK [ran] [tree 33b8c0ac601f] [world c30dcdb9a4] (2026-11-28T15:00:19Z)
- (step 8) `cd plugin/tests && FOREMAN_CHROME=none python3 -m unittest test_callcards test_smith_cards test_art_card_pair` → exit 0 · Ran 225 tests in 72.398s / OK (skipped=2) [ran] [tree 33b8c0ac601f] [world c30dcdb9a4] (2026-11-28T15:01:32Z)
- `cd plugin/tests && FOREMAN_CHROME=none python3 -m unittest test_art_card_pair.RenderGate` → ✗ exit 1 · Ran 1 test in 0.000s / FAILED (errors=1) (start tree: baseline, a test-only repair of a trunk red) [ran] [tree 33b8c0ac601f] [world c30dcdb9a4] (2026-11-28T15:01:37Z)
- `cd plugin/tests && FOREMAN_CHROME=none python3 -m unittest test_art_card_pair.RenderGate` → exit 0 · Ran 1 test in 0.000s / OK [ran] [tree 33b8c0ac601f] [world c30dcdb9a4] (2026-11-28T15:01:37Z)
- `cd plugin/tests && FOREMAN_CHROME=none python3 -m unittest test_art_card_pair` → ✗ exit 1 · Ran 11 tests in 1.952s / FAILED (failures=2) (start tree: baseline, a test-only repair of a trunk red) [ran] [tree 33b8c0ac601f] [world c30dcdb9a4] (2026-11-28T15:01:53Z)
- `cd plugin/tests && FOREMAN_CHROME=none python3 -m unittest test_art_card_pair` → exit 0 · Ran 12 tests in 1.691s / OK (skipped=2) [ran] [tree 33b8c0ac601f] [world c30dcdb9a4] (2026-11-28T15:01:53Z)
- (step 6) `cd plugin/tests && python3 -m unittest test_lanes` → ✗ exit 1 · FAILED (failures=5, errors=1) / <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-3089087-60ofvdao/.runlock' mode='w' encoding='UTF-8'> [ran] [tree 33b8c0ac601f] [world c30dcdb9a4] (2026-11-28T15:08:58Z)
- (ac 1) `cd plugin/tests && python3 -m unittest test_prove` → exit 0 · OK (skipped=2) / <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-3768814-lgqlrx0t/.runlock' mode='w' encoding='UTF-8'> [ran] [tree 33b8c0ac601f] [world c30dcdb9a4] (2026-11-28T15:21:17Z)
- (ac 2) `cd plugin/tests && python3 -m unittest test_bus` → exit 0 · Ran 90 tests in 33.813s / OK [ran] [tree 33b8c0ac601f] [world c30dcdb9a4] (2026-11-28T15:21:51Z)
- (ac 3) `cd plugin/tests && python3 -m unittest test_projects` → exit 0 · OK / <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-3834424-lkpj20_x/.runlock' mode='w' encoding='UTF-8'> [ran] [tree 33b8c0ac601f] [world c30dcdb9a4] (2026-11-28T15:21:53Z)
- (ac 4) `cd plugin/tests && python3 -m unittest test_bus` → exit 0 · Ran 90 tests in 35.789s / OK [ran] [tree 33b8c0ac601f] [world c30dcdb9a4] (2026-11-28T15:22:30Z)
- (ac 5) `cd plugin/tests && python3 -m unittest test_ci_matrix` → exit 0 · Ran 2 tests in 0.001s / OK [ran] [tree 33b8c0ac601f] [world c30dcdb9a4] (2026-11-28T15:22:30Z)
- (ac 6) `cd plugin/tests && python3 -m unittest test_drill test_rename_cli test_library` → exit 0 · OK / <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-3868655-4gq8dz7a/.runlock' mode='w' encoding='UTF-8'> [ran] [tree 33b8c0ac601f] [world c30dcdb9a4] (2026-11-28T15:23:06Z)
- (ac 7) `cd plugin/tests && python3 -m unittest test_ci_matrix` → exit 0 · Ran 2 tests in 0.001s / OK [ran] [tree 33b8c0ac601f] [world c30dcdb9a4] (2026-11-28T15:23:07Z)
- (ac 8) `cd plugin/tests && FOREMAN_CHROME=none python3 -m unittest test_callcards test_smith_cards test_art_card_pair` → exit 0 · Ran 225 tests in 87.641s / OK (skipped=2) [ran] [tree 33b8c0ac601f] [world c30dcdb9a4] (2026-11-28T15:24:35Z)
- (audit intent) `fm-reviewer round 1 (changes needed). Criteria named test_selffix tests that do not exist: rewritten to the real regression tests per key. The diff touches only the art-card render gate, the live sighting of ci:main:tests (run 45968147702). The 8 earlier causes' tests still pass (test_prove, test_bus, test_projects, test_ci_matrix, test_drill, test_rename_cli, test_library, test_callcards, test_smith_cards). Skip-vs-fail choice recorded in decisions.` → Criteria rewritten to real verify commands; diff scope is the render gate only; skip-vs-fail is a reversible decision [tree 33b8c0ac601f] (2026-11-28T15:25:31Z)
- (audit adversary) `fm-reviewer adversary lens: skip keyed on headless_chrome() false and FOREMAN_CHROME=none exactly, so unset or padded values still fail` → No findings [tree 33b8c0ac601f] (2026-11-28T15:25:32Z)
- (ac 1) `cd plugin/tests && python3 -m unittest test_prove` → exit 0 · reused: the same command passed on this tree and world at 2026-11-28T15:21:17Z [ran] [tree 33b8c0ac601f] [world c30dcdb9a4] (2026-11-28T15:32:48Z)
- (ac 2) `cd plugin/tests && python3 -m unittest test_bus` → exit 0 · reused: the same command passed on this tree and world at 2026-11-28T15:22:30Z [ran] [tree 33b8c0ac601f] [world c30dcdb9a4] (2026-11-28T15:32:48Z)
- (ac 3) `cd plugin/tests && python3 -m unittest test_projects` → exit 0 · reused: the same command passed on this tree and world at 2026-11-28T15:21:53Z [ran] [tree 33b8c0ac601f] [world c30dcdb9a4] (2026-11-28T15:32:48Z)
- (ac 4) `cd plugin/tests && python3 -m unittest test_bus` → exit 0 · reused: the same command passed on this tree and world at 2026-11-28T15:22:30Z [ran] [tree 33b8c0ac601f] [world c30dcdb9a4] (2026-11-28T15:32:48Z)
- (ac 5) `cd plugin/tests && python3 -m unittest test_ci_matrix` → exit 0 · reused: the same command passed on this tree and world at 2026-11-28T15:23:07Z [ran] [tree 33b8c0ac601f] [world c30dcdb9a4] (2026-11-28T15:32:48Z)
- (ac 6) `cd plugin/tests && python3 -m unittest test_drill test_rename_cli test_library` → exit 0 · reused: the same command passed on this tree and world at 2026-11-28T15:23:06Z [ran] [tree 33b8c0ac601f] [world c30dcdb9a4] (2026-11-28T15:32:48Z)
- (ac 7) `cd plugin/tests && python3 -m unittest test_ci_matrix` → exit 0 · reused: the same command passed on this tree and world at 2026-11-28T15:23:07Z [ran] [tree 33b8c0ac601f] [world c30dcdb9a4] (2026-11-28T15:32:48Z)
- (ac 8) `cd plugin/tests && FOREMAN_CHROME=none python3 -m unittest test_callcards test_smith_cards test_art_card_pair` → exit 0 · reused: the same command passed on this tree and world at 2026-11-28T15:24:35Z [ran] [tree 33b8c0ac601f] [world c30dcdb9a4] (2026-11-28T15:32:48Z)
- (step 6) `cd plugin/tests && python3 -m unittest test_lanes` → ✗ exit 1 · FAILED (failures=5, errors=1) / <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-4022737-4p1mta8b/.runlock' mode='w' encoding='UTF-8'> [ran] [tree 33b8c0ac601f] [world c30dcdb9a4] (2026-11-28T15:32:48Z)
- (audit intent) `builder self-review at tip 97b8477d49; lead check: trunk merged, criteria and repo-shape re-run in the lane` → test_prove, test_projects, test_ci_matrix, test_bus, test_drill+test_rename_cli+test_library, test_callcards+test_smith_cards+test_art_card_pair (FOREMAN_CHROME=none) all OK in the lane after merging the trunk; diff is only the art-card render gate skipping under FOREMAN_CHROME=none, plus RenderGate test [tree 0419112e1509] (2026-12-03T13:40:48Z)
- (audit adversary) `builder self-review at tip 97b8477d49; lead check: trunk merged, criteria and repo-shape re-run in the lane` → adversary: read the 24-line test-only diff; skip keyed on exactly FOREMAN_CHROME=none, so unset or padded values still fail; no guard, secret or exec code touched; no secfindings section [tree 0419112e1509] (2026-12-03T13:40:49Z)
- (audit edge) `builder self-review at tip 97b8477d49; lead check: trunk merged, criteria and repo-shape re-run in the lane` → edge: browser missing without the opt-out still fails; env var restored in finally; skip reason names FOREMAN_CHROME=none [tree 0419112e1509] (2026-12-03T13:40:49Z)
## Log
- 2026-11-26T01:51:31Z created
- 2026-11-27T14:11:35Z planning pass: wrote approach, criteria from one model call
- 2026-11-27T14:12:32Z planning pass: scope plugin/lib/sampo/selfgate.py, plugin/lib/sampo/triggers.py, plugin/lib/sampo/selfcheck.py, plugin/tests/test_selfgate.py, plugin/tests/test_triggers.py, plugin/tests/fixtures/selfgate-holds.json
- 2026-11-28T14:53:43Z lane: ~/.claude/foreman.lanes/T-6811 on foreman/T-6811
- 2026-11-28T14:53:45Z focused
- 2026-11-28T14:53:45Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-28T14:53:54Z focused
- 2026-11-28T14:56:51Z set scope=['plugin/lib/sampo/selfgate.py', 'plugin/lib/sampo/triggers.py', 'plugin/lib/sampo/selfcheck.py', 'plugin/tests/test_selfgate.py', 'plugin/tests/test_triggers.py', 'plugin/tests/fixtures/selfgate-holds.json', 'plugin/tests/test_art_card_pair.py']
- 2026-11-28T14:56:53Z scope widened: plugin/tests/test_art_card_pair.py — the ubuntu CI red (run 45968147702) is its render gate T-6566 made fail (not skip) while CI sets FOREMAN_CHROME=none
- 2026-11-28T15:03:47Z criterion 1 verify: `python3 plugin/tests/run.py test_selffix -k T_2439` → `cd plugin/tests && python3 -m unittest test_prove`
- 2026-11-28T15:03:48Z criterion 2 verify: `python3 plugin/tests/run.py test_selffix -k T_2492` → `cd plugin/tests && python3 -m unittest test_bus`
- 2026-11-28T15:03:48Z criterion 3 verify: `python3 plugin/tests/run.py test_selffix -k T_2508` → `cd plugin/tests && python3 -m unittest test_projects`
- 2026-11-28T15:03:48Z criterion 4 verify: `python3 plugin/tests/run.py test_selffix -k T_2512` → `cd plugin/tests && python3 -m unittest test_bus`
- 2026-11-28T15:03:49Z criterion 5 verify: `python3 plugin/tests/run.py test_selffix -k T_2560` → `cd plugin/tests && python3 -m unittest test_ci_matrix`
- 2026-11-28T15:03:49Z criterion 6 verify: `python3 plugin/tests/run.py test_selffix -k T_2822` → `cd plugin/tests && python3 -m unittest test_drill test_rename_cli test_library`
- 2026-11-28T15:03:50Z criterion 7 verify: `python3 plugin/tests/run.py test_selffix -k T_2844` → `cd plugin/tests && python3 -m unittest test_ci_matrix`
- 2026-11-28T15:03:50Z criterion 8 verify: `python3 plugin/tests/run.py test_selffix -k T_3238` → `cd plugin/tests && FOREMAN_CHROME=none python3 -m unittest test_callcards test_smith_cards test_art_card_pair`
- 2026-11-28T15:20:32Z test_lanes: 5 failures + 1 error identical on base 334865a07e (pre-existing, not this change); evidence for step 6 uses test_drill, test_rename_cli, test_library
- 2026-11-28T15:32:57Z blocked: Close refused: step 6 evidence is red (test_lanes: failures=5, errors=1). The same 5 failures and 1 error reproduce on base 334865a07e, so they predate this change (follow-up T-7708). The art-card fix is done and verified: FOREMAN_CHROME=none unittest test_art_card_pair -> OK (skipped=2); start tree -> failures=2; RenderGate pins it. Worker hook refuses sampo check and run.py, so the suite gate cannot be rerun here. Needs: T-7708 fixed or step 6 re-scoped, then sampo task finish T-6811 --changelog ... --commit ...
- 2026-12-03T13:40:34Z scope: plugin/tests/test_context_tax.py arrives only through the foreman/build merge into the lane (git diff foreman/build...foreman/T-6811 touches test_art_card_pair.py alone); no edit of it here
- 2026-12-04T00:23:01Z lane removed: ~/.claude/foreman.lanes/T-6811 (branch foreman/T-6811 kept: not merged)
- 2026-12-04T00:23:03Z unblocked
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6759 [FIX M, blocked, 5 steps] Batch: Reading MOONSHOT.md (K-3CF047, said 2x); Autonomy and continuous progress (K-38E…; Self-fix T-2438 didn't hold: …
- T-6797 [CLEAN M, blocked, 2 steps] Batch: Wrapper sets outside the guard drift fr…; fastbuild.corpus and test_fast_equiv ke… — lesson: a flag after any wrapper hides the…
- T-6632 [FEATURE M, done, 2 steps] Batch: MASTER.md and docs/map/*.md one-line en…; T-5513 part 2: shared registries confli… — lesson: A batch criterion that passes on th…
- decision 2026-11-27: [costly] Parked T-6598 at a one-way, ambiguous step: T-3708: Never disable a useful capability outright (`rm`, `mv`, `git clean`, `truncate`, `dd`,…
- the similar finished task took 2 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_followup_lane.py, plugin/tests/test_selfcheck.py, plugin/tests/test_selfgate.py, plugin/tests/test_triggers.py
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/sampo/selfcheck.py, plugin/lib/sampo/selfgate.py, plugin/lib/sampo/triggers.py, plugin/tests/test_selfgate.py; re-ground the plan against them before editing
