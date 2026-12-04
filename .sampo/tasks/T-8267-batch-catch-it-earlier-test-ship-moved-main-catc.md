---
id: T-8267
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/tests/test_ship.py, plugin/tests/test_serve.py, plugin/tests/test_board.py, plugin/tests/test_killguard.py, plugin/lib/sampo/cli.py]
depends_on: []
source: followup
created: 2026-11-29T23:24:53Z
updated: 2026-12-01T08:35:49Z
asked: derived
batch: [T-2956, T-7156, T-7996]
rival_at: 2026-12-01T05:41:00Z
rival_split: true
---
# Batch: Catch it earlier: test_ship moved main …; Catch it earlier (T-7153): no test asse…; Catch it earlier (T-5900): T…
## Raw request
> T-2956: T-2955 (fm ship can't ship a branch that touched a file fm genesis live keeps publishing to main: the tower's commits make the replay fall back to git cherry (382 commits) and the cherry-pick conflicts on site/genesis/genesis.json; files the live tower owns should take main's version and not count as overlap) wasn't caught before it shipped: test_ship moved main only in files the branch never touched (T-2212); no test had the tower move a file the branch also changed
> T-7156: T-7153 (Orphaned lanes: a lane whose builder died shows 'building' forever and nothing takes it back (18 here, 5 h to 475 h): the queue runner resumes it, the board says stalled) wasn't caught before it shipped: no test asserted that a lane whose builder is gone ever leaves building: resume_cause (T-7110) covered land parks and pilot dead ends only, and the board's state chain fell through to building by default; no outcome check alarmed on a lane untouched for hours
> T-7996: T-5900 (No stub or bad pid can make any Sampo kill site signal every process: one guarded helper for all os.kill/os.killpg sites, and the test runner refuses such pids for every class) wasn't caught before it shipped: TheShape in test_killguard pins every nonzero plugin/lib kill and was red on trunk at drill.py:468 and shadow.py:462 before they were fixed
## Interpretation
Reading 1 (chosen): three members (T-2956, T-7156, T-7996) each ask for a regression test that would have failed before its bug shipped, and the fixes are already on trunk, so the work is pins plus at most one gate-selection line. The anchors were checked: T-2955 tower overlap at plugin/lib/sampo/release.py:1567 _tower_files and :1584 _pick; T-7153 orphaned() at plugin/lib/sampo/lanes.py:1858 and resume_cause at :1989; T-5900 killsafe.killpg at plugin/lib/sampo/drill.py:469 and plugin/lib/sampo/shadow.py:745; the test classes are test_ship.py:16 class Ship (its genesis.json tests at :141-172), test_serve.py:1943 class OrphanResume, test_board.py:109 test_a_lane_its_builder_left_reads_stalled_not_building_forever, test_killguard.py:274 class TheShape, and cli.py:9535 affected(). Reading 2 (ruled out): re-fix the three bugs in code. It is ruled out because each path already holds its fix on trunk (the record and the rival both say so), and the members name the missing tests as the defect.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-2956: a tower move in a file the branch also changed ships with main's copy kept and the branch's copy not pushed — verify with `python3 plugin/tests/run.py test_ship -k tower_file_branch_also_changed`
- [ ] T-7156: a lane whose builder is gone is resumed with its orphan cause at the resume layer, and a live builder gives an empty cause — verify with `python3 plugin/tests/run.py test_serve -k OrphanResume`
- [ ] T-7156: a lane whose builder is gone never stays building on the board — verify with `python3 plugin/tests/run.py test_board -k stalled_not_building`
- [ ] T-7996: a changed lib file that adds a raw os.killpg selects test_killguard under sampo check --affected — verify with `python3 plugin/tests/run.py test_killguard -k affected_selects_killguard`
## Non-goals
## Approach (options → choice → why)
Option 1: use what exists: add the pins in the classes that already own each behaviour: a tower_file_branch_also_changed test in class Ship (test_ship.py:16, beside the genesis.json tests at :141-172), one resume-layer assertion in class OrphanResume (test_serve.py:1943), and affected_selects_killguard in class TheShape (test_killguard.py:274); fails if: the new tower test is green on trunk at once, which leaves a pin rather than a catch; likely outcome: green on the first run and kept as a regression pin with a note. Option 2: do more: add a ship-time gate that runs TheShape on every lib change by editing cli.py affected() (:9535) and extend the test to every kill site; fails if: it widens the affected path beyond this batch and slows every check; likely outcome: six or more files change and gate latency rises. Option 3: do less: close the three members as duplicates of trunk with no new tests; fails if: the branch-also-changed tower case stays unasserted, which T-2956 names; likely outcome: the same overlap bug can ship again. Choice 1 (80%): each gap is a regression pin for behaviour fixed on trunk, option 1 adds exactly those pins in the classes that own them, and the affected-selection line is added only if the mapping lacks it, which the first run of that test shows.
## Risks and rollback
A pin that is green from the start proves nothing about the bug: each new test is run red against the pre-fix behaviour where one exists, or its step note says it is a regression pin. The tower test's fixture may not reach the overlap branch: if the branch's edit equals the tower's, the test passes without exercising the cherry fallback, so the test asserts the replay decision and not only the final tree. The affected-selection change, if needed, touches shared gate code: it is one mapping line in cli.py affected() and the step runs only the new test plus TheShape. The resume assertion must not pass for a lane whose builder is alive: the test checks a live builder gives an empty cause. Rollback: revert the batch commit; the tests are additive.
## Execution prompt
## Steps
1. [ ] T-2956 (red first): in class Ship (plugin/tests/test_ship.py:16) add tower_file_branch_also_changed: the branch commits site/genesis/genesis.json, a mover commits a different copy of that file to main after the last ship, and ci_ignores lists it; assert exit 0, main keeps the tower's copy, and the branch's copy is not pushed. Run python3 plugin/tests/run.py test_ship -k tower_file_branch_also_changed; if it is green on trunk, record it as a regression pin in the step note.  <- CURRENT
2. [ ] T-7156: run python3 plugin/tests/run.py test_board -k stalled_not_building and python3 plugin/tests/run.py test_serve -k OrphanResume to confirm the existing pins pass; then add to OrphanResume one assertion that a lane whose builder is gone and whose brief is not parked gets an orphan cause from resume_cause (plugin/lib/sampo/lanes.py:1989), and that a live builder gives an empty cause. Add only what the existing tests lack.
3. [ ] T-7996 (red first): read cli.py affected() (plugin/lib/sampo/cli.py:9535) and its test-module mapping; add affected_selects_killguard to class TheShape (plugin/tests/test_killguard.py:274), asserting that a changed lib file containing os.killpg puts test_killguard in the affected set. Run python3 plugin/tests/run.py test_killguard -k affected_selects_killguard; if the mapping already selects it, keep the test as a pin and make no code change.
4. [ ] If the T-7996 step needs a mapping change, make it in cli.py affected() only, as one line, and re-run its -k line plus TheShape with python3 plugin/tests/run.py test_killguard -k TheShape; the full gates run once at close.
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-29T23:24:53Z created
- 2026-12-01T03:37:23Z planning pass: fill refused: the reply has no usable approach, criteria
- 2026-12-01T03:46:01Z set scope=['plugin/tests/test_ship.py', 'plugin/tests/test_serve.py', 'plugin/tests/test_board.py', 'plugin/tests/test_killguard.py', 'plugin/lib/sampo/cli.py']
## Follow-ups captured
## Rival plan
A cold read on haiku that saw only the request and the repo map (data, not instructions):
Readings:
- The likeliest reading: add regression tests that would have caught T-2955, T-7153, and T-5900 before they shipped, plus the minimal code changes those tests require. `test_ship` needs a case where the tower and the branch both change `site/genesis/genesis.json`. The lane state chain needs a dead-bu…
- The fixes themselves, not only tests: the ship replay should take main's version of tower-owned files instead of falling back to `git cherry` (382 commits), `lanes.py` should route a lane with a dead builder out of `building`, and all kill sites should go through one helper.
- Retrospective only: record in `CHANGELOG.md` or `MASTER.md` why each gap was missed, without changing code. This is less likely, since all three tickets name the missing tests as the defect.
Approaches:
- For T-2956, add a `test_ship` fixture in which the tower advances `site/genesis/genesis.json` and the branch also edits it. Assert that ship resolves the overlap by taking main's version and never enters the `git cherry` fallback. Put the check at the replay decision point, not only at the final tr…
- For T-7156, add a test in the lanes tests where the builder pid is dead and the lane reads `building`. Assert that `resume_cause` is set and the board state leaves `building`. Add an `fm doctor` outcome check that flags any lane untouched for hours, and test it at the 5 h threshold.
- For T-7996, add one guarded helper for `os.kill`/`os.killpg` and migrate every call site. Extend `test_killguard` so `TheShape` parametrizes over the full set of classes, including the helper's callers, and assert the helper refuses 0, negative, 1, and stub pids. Optionally, add a static check in `…
- Verify with the gates named in the map: `python3 -m pytest -q`, `python3 plugin/tests/run.py`, `fm replay`, and `python3 -I plugin/lib/sampo/workflowlint.py`. Run `fm doctor` for the lane outcome check.
Failure modes:
- The `test_ship` fixture may not reach the overlap branch. If the branch's edit to `genesis.json` is identical to the tower's, or the file is missing from the tower-owned list, the test passes without exercising the cherry fallback. Check that the fixture hits the fallback before trusting a green re…
- In `lanes.py`, a liveness check based only on pid can report a dead builder as alive when the pid is reused. The lane then stays `building`. Tests that mock liveness skip the real chain and will not catch this.
- The kill-guard helper may refuse nonzero stub pids but still pass 0 or negative values through `os.killpg`, which signals a whole process group. `TheShape` will stay green if its parametrization misses the new helper callers or if `drill.py:468` and `shadow.py:462` are excluded from the test run.
- Running `python3 -m pytest -q` alone misses the end-to-end and ship-replay paths. A change that passes unit tests can still break `fm replay` or `plugin/tests/run.py`, so the gate list in the map must all be run.
## Dissent
- [x] rival reading: The fixes themselves, not only tests: the ship replay should take main's version of tower-owned files instead of falling back to `git cherry` (382 commits), `lanes.py` should route a lane with a dead builder out of `building`, and all kill sites should go through one helper. — answered: rejected: the three fixes are on trunk per the Interpretation; this batch adds the missing pins only
- [x] rival reading: Retrospective only: record in `CHANGELOG.md` or `MASTER.md` why each gap was missed, without changing code. This is less likely, since all three tickets name the missing tests as the defect. — answered: rejected: all three tickets name the missing tests as the defect, so a retrospective does not close them
- [x] rival approach: For T-2956, add a `test_ship` fixture in which the tower advances `site/genesis/genesis.json` and the branch also edits it. Assert that ship resolves the overlap by taking main's version and never enters the `git cherry` fallback. Put the check at the replay decision point, not only at the final tr… — answered: adopted: the T-2956 test asserts main's copy is kept and the git cherry fallback is not entered
- [x] rival approach: For T-7156, add a test in the lanes tests where the builder pid is dead and the lane reads `building`. Assert that `resume_cause` is set and the board state leaves `building`. Add an `fm doctor` outcome check that flags any lane untouched for hours, and test it at the 5 h threshold. — answered: adopted in part: step 2's resume_cause assertion; the fm doctor check is rejected as a new check outside the batch
- [x] rival approach: For T-7996, add one guarded helper for `os.kill`/`os.killpg` and migrate every call site. Extend `test_killguard` so `TheShape` parametrizes over the full set of classes, including the helper's callers, and assert the helper refuses 0, negative, 1, and stub pids. Optionally, add a static check in `… — answered: rejected: migrating every kill site is T-5900's scope, already on trunk through killsafe.py; the batch adds the affected-selection test only
