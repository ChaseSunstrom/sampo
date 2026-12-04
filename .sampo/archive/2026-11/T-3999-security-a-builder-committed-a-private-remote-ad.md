---
id: T-3999
type: SECURITY
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-08T20:18:15Z
updated: 2026-11-08T21:31:57Z
base: b9fd56321c020770d4b43da7b03b7e0352921934
base_tree: 54305b6155c1cbe56fcb3b10aac91c8bf04c98b9
predict_minutes: 16
predict_attempts: 1
plan0_at: 2026-11-08T20:24:45Z
plan0_scope: []
verified: strong
unproven: [docs]
lane_stop: merged 2026-11-08T21:27:56Z
lane_verified: 7b6990fbd4782d15c3be65191002619236d20d02
---
# SECURITY: a builder committed a private remote address (the JARVIS login) into plugin/tests/test_bus.py (T-3932, merge 117c0126); every sampo ship since is refused, and nothing caught it before 47 commits built on it
## Raw request
> SECURITY: a builder committed a private remote address (the JARVIS login) into plugin/tests/test_bus.py (T-3932, merge 117c0126); every sampo ship since is refused, and nothing caught it before 47 commits built on it
## Interpretation
Reading 1: redact the one leaked test line and unblock ship. Reading 2: also stop the next leak where it is cheap to fix, in its lane, since the ship found this one only after 47 commits built on it. Taking reading 2: the user asked that nothing private reach the repo or its history.
## Assumptions (confidence)
## Acceptance criteria
- [x] a lane whose commits add a private term or a secrets-file value is refused at merge, naming the commit and file, never the term — verify with `python3 plugin/tests/run.py test_lanes.Lanes.test_a_lane_whose_commits_add_a_private_term_is_refused_at_merge_naming_where`
- [x] sampo ship sends a pick range whose private term a later commit removed as one commit with the clean tree, and still refuses when the tree to push holds one — verify with `python3 plugin/tests/run.py test_ship`
- [x] test_bus.py uses made-up remote addresses — verify with `python3 plugin/tests/run.py test_bus`
## Non-goals
## Approach (options → choice → why)
1) Rewrite foreman/build from 117c0126 on and rebase every lane based after it; fails if: any in-flight lane touches test_bus.py or any merge's settled conflict replays differently (47 commits, merges). 2) use what exists: release._private_hits already scans picks and tip; reuse it at lane merge and in ship, adding only a squash when the tree to push is clean; fails if: main moves during the ship test and the re-pick replays the separate picks (handled: re-pick the one commit). 3) do less: a hand-made squash commit shipped by name, then SHIPPED moved by hand; fails if: the next ship sees SHIPPED off the branch and offers 5,000 commits again. Choice 2 (85%): no history rewrite, no lane conflicts, and the check moves to where a fix is an amend.
## Risks and rollback
## Execution prompt
## Steps
1. [x] redact test_bus.py to made-up addresses
2. [x] lane merge: refuse a lane whose own commits add a private term (release._private_hits on the lane's commits and files)
3. [x] ship: squash the picks into one commit when only earlier commits held a term; re-pick that one commit if main moves
## Resume here
## Docs impact
README.md private line, docs/map/ops-1.md private terms entry, CHANGELOG.md
## Verification evidence
- `python3 plugin/tests/run.py test_lanes.Lanes.test_a_lane_whose_commits_add_a_private_term_is_refused_at_merge_naming_where test_ship.Ship.test_a_term_a_later_commit_removed_ships_as_one_commit_with_the_clean_tree` → ✗ exit 1 · Ran 2 tests in 3.8s (2 jobs, 16 at a time; slowest: Ship 0s, Lanes 0s; cpu 3.7 s) / FAILED (2 classes: test_lanes.Lanes, test_ship.Ship) (start tree + this task's tests) [ran] [tree 4c419cf3f9de] [world 3c28630d6b] (2026-11-08T20:24:56Z)
- `python3 plugin/tests/run.py test_lanes.Lanes.test_a_lane_whose_commits_add_a_private_term_is_refused_at_merge_naming_where test_ship.Ship.test_a_term_a_later_commit_removed_ships_as_one_commit_with_the_clean_tree` → exit 0 · Ran 0 tests in 1.4s (0 jobs, 16 at a time; slowest: ; cpu 1.2 s); 129 more green in the cache / OK [ran] [tree 4c419cf3f9de] [world 3c28630d6b] (2026-11-08T20:24:56Z)
- (step 1) `python3 plugin/tests/run.py test_bus` → exit 0 · Ran 9 tests in 6.6s (2 jobs, 16 at a time; slowest: Approvals 3s, Watch 3s; cpu 4.6 s); 22 more green in the cache / OK [ran] [tree cc667036ded9] [world 3c28630d6b] (2026-11-08T20:27:14Z)
- (step 2) `python3 plugin/tests/run.py test_lanes test_lane_land` → exit 0 · Ran 125 tests in 9.7s (116 jobs, 16 at a time; slowest: ProbeDown 3s, SelfChangeGate.test_only_the_users_yes_after_the_refusal_passes_never_a_decision 2s, Lanes.test_another_lanes_merge_of_a_proved_fi [ran] [tree cc667036ded9] [world 3c28630d6b] (2026-11-08T20:27:24Z)
- (step 3) `python3 plugin/tests/run.py test_ship test_release` → exit 0 · Ran 75 tests in 10.2s (68 jobs, 16 at a time; slowest: Land 6s, BoardVerbs 5s, ReleaseProof 3s; cpu 60.8 s); 45 more green in the cache / OK [ran] [tree cc667036ded9] [world 3c28630d6b] (2026-11-08T20:27:34Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes.Lanes.test_a_lane_whose_commits_add_a_private_term_is_refused_at_merge_naming_where` → exit 0 · Ran 0 tests in 1.4s (0 jobs, 16 at a time; slowest: ; cpu 1.3 s); 67 more green in the cache / OK [ran] [tree cc667036ded9] [world 3c28630d6b] (2026-11-08T20:27:36Z)
- (ac 2) `python3 plugin/tests/run.py test_ship` → exit 0 · Ran 0 tests in 0.9s (0 jobs, 16 at a time; slowest: ; cpu 0.7 s); 90 more green in the cache / OK [ran] [tree cc667036ded9] [world 3c28630d6b] (2026-11-08T20:27:38Z)
- (ac 3) `python3 plugin/tests/run.py test_bus` → exit 0 · Ran 1 tests in 4.3s (1 jobs, 16 at a time; slowest: Approvals 3s; cpu 1.1 s); 30 more green in the cache / OK [ran] [tree cc667036ded9] [world 3c28630d6b] (2026-11-08T20:27:42Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes.Lanes.test_a_lane_whose_commits_add_a_private_term_is_refused_at_merge_naming_where` → exit 0 · reused: the same command passed on this tree and world at 2026-11-08T20:27:36Z [ran] [tree cc667036ded9] [world 3c28630d6b] (2026-11-08T20:27:59Z)
- (ac 2) `python3 plugin/tests/run.py test_ship` → exit 0 · reused: the same command passed on this tree and world at 2026-11-08T20:27:38Z [ran] [tree cc667036ded9] [world 3c28630d6b] (2026-11-08T20:27:59Z)
- (ac 3) `python3 plugin/tests/run.py test_bus` → exit 0 · reused: the same command passed on this tree and world at 2026-11-08T20:27:42Z [ran] [tree cc667036ded9] [world 3c28630d6b] (2026-11-08T20:27:59Z)
- (audit adversary) `self review in the main thread (the budget gate refused a reviewer subagent): read the diff per lens, ran test_lanes, test_lane_land, test_ship, test_release, test_bus, test_private_terms, test_genesis and the docs tests` → the squash runs only when the tree to push holds no term; its own message lists only subjects of commits that held none, and the one commit is scanned again (message, added lines, tree) before the suite, and re-picked alone if main moves, so no pushed commit can carry a term; the lane scan names shas and files, never the term [tree cc667036ded9] (2026-11-08T20:27:59Z)
- (audit edge) `self review in the main thread (the budget gate refused a reviewer subagent): read the diff per lens, ran test_lanes, test_lane_land, test_ship, test_release, test_bus, test_private_terms, test_genesis and the docs tests` → a lane based on the leaked tree that edits test_bus.py is refused until it merges the redaction, since its tip still holds the line; lanes that leave the file alone are judged only on their own files; with no private terms set the scan returns before any git call [tree cc667036ded9] (2026-11-08T20:27:59Z)
- (audit intent) `self review in the main thread (the budget gate refused a reviewer subagent): read the diff per lens, ran test_lanes, test_lane_land, test_ship, test_release, test_bus, test_private_terms, test_genesis and the docs tests` → the user wants nothing private in the repo or its history; main never receives the leaked commit, the next leak stops in its lane, and shipping resumes without rewriting the branch every lane is based on [tree cc667036ded9] (2026-11-08T20:27:59Z)
- (audit adversary) `read the squash and the lane scan for any path that pushes or merges a term` → none: the one commit is rescanned, the lane scan names shas and files only [tree cc667036ded9] (2026-11-08T20:31:03Z)
## Log
- 2026-11-08T20:18:15Z created
- 2026-11-08T20:18:24Z set priority=urgent
- 2026-11-08T20:19:17Z lane: ~/.claude/foreman.lanes/T-3999 on foreman/T-3999
- 2026-11-08T20:23:22Z criterion 1 verify: `python3 plugin/tests/run.py test_lane_land` → `python3 plugin/tests/run.py test_lanes.Lanes.test_a_lane_whose_commits_add_a_private_term_is_refused_at_merge_naming_where`
- 2026-11-08T20:24:45Z focused
- 2026-11-08T20:24:45Z predicted from its closes: 16 min, 1 attempt(s)
- 2026-11-08T20:30:43Z done
- 2026-11-08T20:30:47Z committed d914cbeef (3 files)
- 2026-11-08T21:27:56Z merged foreman/T-3999 in merge train
- 2026-11-08T21:28:00Z lane removed: ~/.claude/foreman.lanes/T-3999
- 2026-11-08T21:31:57Z verified: the full suite is green on ef69471fa, which contains 7b6990fbd
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3222 [FEATURE L, done, 5 steps] Network and filesystem sandboxing as a Sampo feature: one sampo sandbox verb that turns… — lesson: running the whole suite inside the n…
- T-3551 [SECURITY M, done, 3 steps] The genesis tower pushes site/genesis, site/cards and the stats file straight to the… — lesson: Every path that pushes to a public rem…
- T-3529 [SECURITY M, done, 3 steps] Private terms: the user's private domain names never reach the repo: sampo private add TERM (kept in state, outside git), the mirror e…
- decision 2026-11-03: [revisited: keep going with everything else] [cites: user steer 2026-11-03: make sure to keep going with everything else when done] [check: python3 …
## Why not caught
the private scan ran only in sampo ship; lane merge never ran it, so the builder's commit landed on foreman/build unseen
## Lessons
- A check that runs only at the last gate turns a one-line fix into a history problem: the ship found the leak after 47 commits built on it. Run the same scan where the fix is still an amend (the lane merge), and give the last gate a way through that keeps its property (one clean commit) instead of a dead end
## Files touched
- CHANGELOG.md
- README.md
- docs/map/ops-1.md
