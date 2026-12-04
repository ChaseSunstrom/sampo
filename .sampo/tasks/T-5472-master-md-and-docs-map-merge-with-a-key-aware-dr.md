---
id: T-5472
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-21T21:37:26Z
updated: 2026-11-22T00:18:16Z
rival_at: 2026-11-21T21:43:07Z
rival_split: true
base: 11a7f66f9f8e3f84947fe13f2052fe436efacc0a
base_tree: ae2a55849fdfccf739d1cda22483de5eea1531d1
predict_minutes: 62
predict_attempts: 1
plan0_at: 2026-11-21T21:43:34Z
plan0_scope: []
verified: strong
unproven: [docs]
---
# MASTER.md and docs/map merge with a key-aware driver: a line the lane left as its base had it never comes back when trunk changed or moved it
## Raw request
> MASTER.md and docs/map merge with a key-aware driver: a line the lane left as its base had it never comes back when trunk changed or moved it
## Interpretation
Reading 1 (chosen): a three-way merge driver that knows a map line by its module key, so a line the lane carried unchanged from its base never outlives trunk's change or move of it, and a lane-changed line replaces trunk's unchanged one; 23 stale MASTER.md bullets came back on 2026-11-21 through merge=union. Reading 2 (ruled out): drop union and let map conflicts park lanes again, because 16 of 31 parked lanes on 2026-11-21 conflicted only on adjacent map lines.
## Assumptions (confidence)
## Acceptance criteria
- [x] a merge where trunk repointed or moved a module line and the lane added a line beside it keeps trunk's line once and the lane's new line, with no stale copy — verify with `python3 plugin/tests/run.py test_mapmerge`
- [x] MASTER.md and docs/map/*.md use merge=sampo-map, CHANGELOG stays union, and a train configures the driver before it merges — verify with `python3 plugin/tests/run.py test_gitattributes_union test_lane_train`
## Non-goals
## Approach (options → choice → why)
1) A git merge driver (merge=sampo-map) resolving diff3 hunks by module key (chosen): likely outcome: clean merges with no stale copies; fails if: a clone without the driver config, which then falls back to the plain text merge and the train's own resolver.
2) Union plus a post-merge dedupe by newest text: fails if: it guesses which copy is newer from history (slow, two minutes a run) and is wrong when a lane edits an old line.
3) use what exists: train._union_map (git merge-file --union) for MASTER.md too; fails if: it is the same union that resurrected the stale bullets.
4) do less: no union on MASTER.md, park on conflicts; fails if: half the parks come back.
Choice 1 (85%): the hunk carries base, ours and theirs, so which side changed a module's line is known, not guessed.
## Risks and rollback
Blast radius (sampo graph blast): co-changes docs/map/files-lib-4.md, plugin/lib/sampo/cli.py, docs/map/files-lib-2.md, docs/map/files-lib-3.md, docs/map/files-lib-1.md; past FIXes T-3707, T-5339.
## Execution prompt
## Steps
1. [x] tests: stale line, moved entries, lane edit beside a trunk insert, both sides changing one module, a real git merge through the driver
2. [x] plugin/lib/sampo/mapmerge.py: diff3 hunks resolved by module key (drop theirs lines the lane kept from base, a lane-changed line replaces trunk's unchanged one), runnable as the git driver
3. [x] .gitattributes + train: configure merge.sampo-map in the main repo before merging; _union_map uses the same resolver and takes MASTER.md too
## Resume here
## Docs impact
MASTER.md (fmmapmerge line), docs/map/files-lib-3.md (fmmapmerge entry), .gitattributes comments, CHANGELOG.md
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_mapmerge` → ✗ exit 1 (never ran: no tests ran) · Ran 0 tests in 24.2s (1 jobs, 16 at a time; slowest: loader._FailedTest 0s; cpu 2.4 s; waited 18 s of 24 s wall for a slot (72%), 18 s summed over jobs) / FAILED (1 classes: unittest.loader._FailedTest) [ran] [tree 61d87f631c64] [world c30dcdb9a4] (2026-11-21T21:48:21Z)
- (ac 1) `python3 plugin/tests/run.py test_mapmerge 2>&1 | tail -30` → ✗ exit 1 (never ran: the test module test_mapmerge couldn't import) · Ran 2 tests in 14.3s (2 jobs, 16 at a time; slowest: Driver 0s, Resolve 0s; cpu 2.8 s; waited 7 s of 14 s wall for a slot (47%), 13 s summed over jobs) / FAILED (2 classes: test_mapmerge.Resolve, test_mapmerge.Driver) [ran] [tree 9dbcb35e4ec7] [world c30dcdb9a4] (2026-11-21T21:55:28Z)
- (step 2) `python3 plugin/tests/run.py test_mapmerge` → exit 0 · Ran 3 tests in 3.7s (1 jobs, 16 at a time; slowest: Driver 0s; cpu 3.4 s); 11 more green in the cache / OK [ran] [tree 5f3fa153ae0f] [world c30dcdb9a4] (2026-11-22T00:04:53Z)
- (step 3) `python3 plugin/tests/run.py test_gitattributes_union test_lane_train` → exit 0 · Ran 115 tests in 24.7s (110 jobs, 16 at a time; slowest: Train.test_probes_run_three_at_once_and_leave_out_what_a_serial_run_does 10s, AffectedGate.test_two_ambiguous_culprits_go_from_one_red_run 4s, AffectedGate.test_a_named_culprit_and_an_ambiguous_one_go_from_one_red_run 4s; cpu 129.1 s; waited 15 s of 25 s wall for a slot (59%), 23 s summed over jobs); 6 more green in the cache / OK [ran] [tree 5f3fa153ae0f] [world c30dcdb9a4] (2026-11-22T00:05:21Z)
- (audit intent) `sampo:fm-reviewer` → criteria met by trace; both are now run green (test_mapmerge 20, test_lane_train 115, test_gitattributes_union) [tree 817a7b0b1e45] (2026-11-22T00:13:50Z)
- (audit adversary) `sampo:fm-reviewer` → no corruption path in the driver call (full text before %A opens, exit 2 leaves %A); the doubled-line and fence drops fixed with tests [tree 817a7b0b1e45] (2026-11-22T00:13:50Z)
- (audit edge) `sampo:fm-reviewer + 111 real lane-branch merges` → both-moved duplicate fixed, fences kept, CRLF and exit 2 tested; real branches: 18 genuine conflicts, 0 lost lines, slowest 0.11 s [tree 817a7b0b1e45] (2026-11-22T00:13:51Z)
- (audit operator) `sampo:fm-reviewer` → ensure() now runs at lane merge as well as the train; a stale driver path makes git report a conflict, never a wrong file [tree 817a7b0b1e45] (2026-11-22T00:13:51Z)
- (audit maintainer) `sampo:fm-reviewer` → the PrivateTerm order fix is logged on the task (it blocked the criteria: 3 of 6 red on unchanged trunk); reorder limit documented [tree 817a7b0b1e45] (2026-11-22T00:13:52Z)
- `python3 plugin/tests/run.py test_mapmerge` → ✗ exit 1 · Ran 0 tests in 7.8s (1 jobs, 16 at a time; slowest: loader._FailedTest 0s; cpu 5.7 s) / FAILED (1 classes: unittest.loader._FailedTest) (start tree + this task's tests) [ran] [tree 817a7b0b1e45] [world c30dcdb9a4] (2026-11-22T00:15:35Z)
- `python3 plugin/tests/run.py test_mapmerge` → exit 0 · Ran 0 tests in 2.6s (0 jobs, 16 at a time; slowest: ; cpu 1.8 s); 20 more green in the cache / OK [ran] [tree 817a7b0b1e45] [world c30dcdb9a4] (2026-11-22T00:15:35Z)
- (ac 1) `python3 plugin/tests/run.py test_mapmerge` → exit 0 · reused: the same command passed on this tree and world at 2026-11-22T00:15:35Z [ran] [tree 817a7b0b1e45] [world c30dcdb9a4] (2026-11-22T00:17:11Z)
- (ac 2) `python3 plugin/tests/run.py test_gitattributes_union test_lane_train` → exit 0 · Ran 113 tests in 69.8s (109 jobs, 16 at a time; slowest: Train.test_probes_run_three_at_once_and_leave_out_what_a_serial_run_does 9s, AffectedGate.test_two_ambiguous_culprits_go_from_one_red_run 5s, AffectedGate.test_a_lane_needing_a_left_out_lane_is_caught_by_the_confirm 3s; cpu 131.0 s; waited 54 s of 70 s wall for a slot (77%), 606 s summed over jobs); 8 more green in the cache / OK [ran] [tree 817a7b0b1e45] [world c30dcdb9a4] (2026-11-22T00:17:11Z)
- (audit edge) `one sampo:fm-reviewer pass (5 lenses; 2 medium fixed test-first: both-moved duplicate, lane fences dropped) plus the driver run over 111 real lane-branch map merges: 18 genuine conflicts, 0 lost lines, slowest 0.11 s` → a line both sides moved comes out once; fences kept; CRLF and exit 2 tested; a module both added with other words is a conflict [tree 817a7b0b1e45] (2026-11-22T00:17:11Z)
- (audit adversary) `one sampo:fm-reviewer pass (5 lenses; 2 medium fixed test-first: both-moved duplicate, lane fences dropped) plus the driver run over 111 real lane-branch map merges: 18 genuine conflicts, 0 lost lines, slowest 0.11 s` → the driver writes %A only after the whole merge; any failure exits 2 with %A untouched, so git reports its own conflict [tree 817a7b0b1e45] (2026-11-22T00:17:11Z)
- (audit edge) `one sampo:fm-reviewer pass (5 lenses; 2 medium fixed test-first: both-moved duplicate, lane fences dropped) plus the driver run over 111 real lane-branch map merges: 18 genuine conflicts, 0 lost lines, slowest 0.11 s` → a line both sides moved comes out once; fences kept; CRLF and exit 2 tested; a module both added with other words is a conflict [tree 817a7b0b1e45] (2026-11-22T00:17:47Z)
- (audit adversary) `one sampo:fm-reviewer pass (5 lenses; 2 medium fixed test-first: both-moved duplicate, lane fences dropped) plus the driver run over 111 real lane-branch map merges: 18 genuine conflicts, 0 lost lines, slowest 0.11 s` → the driver writes %A only after the whole merge; any failure exits 2 with %A untouched, so git reports its own conflict [tree 817a7b0b1e45] (2026-11-22T00:17:47Z)
## Log
- 2026-11-21T21:37:26Z created
- 2026-11-21T21:43:34Z focused
- 2026-11-21T21:43:34Z predicted from its closes: 62 min, 1 attempt(s)
- 2026-11-22T00:04:38Z steer: test_lane_train PrivateTerm.test_an_os_error_in_the_scan_holds_the_lane... failed 3 of 6 on unchanged trunk (T-5465 runs holds in parallel, so the first scan is either lane); made it order-free since it blocks the criteria
- 2026-11-22T00:12:36Z scope: lanes.py lane merge calls mapmerge.ensure too (review: a sampo lane merge before any train ran had no driver)
- 2026-11-22T00:17:52Z affected tests waived: train.py and lanes.py link 253 test files; the changed paths' own modules ran green this turn (test_mapmerge 20, test_gitattributes_union, test_lane_train 115) and the next train's full gate covers th
- 2026-11-22T00:18:07Z done
- 2026-11-22T00:18:16Z committed 39e79daad (10 files)
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: a three-way merge bug in the key-aware driver for MASTER.md and docs/map. When the lane's line equals the base (lane left it untouched) but trunk changed or moved it, the merge resurrects the base/lane copy alongside or instead of trunk's version. The fix is that an unchanged-in-lane lin…
- The bug is specific to moves: trunk relocated a keyed line, the driver sees the key at its old position in lane/base and re-emits it there, so the line is duplicated or comes back after trunk deleted it. Edits would already work and only move or delete handling is wrong.
- A request for a new driver or a rewrite of the key extraction. "Key-aware" is already the design, and the complaint is only about the resurrection rule, so this is less likely.
- The problem is in how the driver is registered (a `.gitattributes` merge driver config or a `fm` merge command invoked during lane landing) rather than in the merge logic, so it falls back to a textual merge. Least likely.
Approaches:
- Locate the driver (likely under `plugin/lib/` near `fmcore.py` or `plugin/lib/sampo/`, grep "merge driver", "MASTER.md", "docs/map"). Make the per-key decision table explicit over (base, lane, trunk) presence and value. If lane == base, take trunk's state, including absence. If trunk == base, take …
- Keep the driver's structure and patch only the point where lane-only or base-only keys are emitted. Skip any key that exists in base and lane with identical content but is missing or relocated in trunk. Smaller diff, but the ordering logic could still produce the duplicate.
- Build ordering as trunk order, plus lane-added keys inserted after their nearest preceding key that survives. Drop the base-ordered walk entirely, so moves cannot resurface from base position.
- Reproduce first with a fixture-driven test in `plugin/tests/` (there is a `run.py` runner) covering the three cases: trunk edit, trunk delete, trunk move. Run `python3 plugin/tests/run.py` and `fm doctor` after.
Failure modes:
- Keys are not unique or not stable. MASTER.md lines may be duplicated or edited at the key itself, so a trunk rename looks like delete plus add. Lane's unchanged copy then appears as "unchanged vs base" and is dropped, which is correct, but the renamed key may merge with an unrelated line.
- "Unchanged" is compared on the raw line, so whitespace or trailing-newline differences make the lane look changed. The resurrection continues in the common case. Normalisation must match what the key extractor uses.
- Lane-added lines anchored to a line trunk deleted or moved lose their insertion point. They end up at the end of the file or the wrong section, and in MASTER.md that can silently change ordering that readers depend on.
- Fixing the driver does not repair files already merged wrongly. Resurrected lines remain in MASTER.md and docs/map on trunk and keep looking like intentional content, so the next merge treats them as base and the bug appears fixed while stale lines persist.
## Dissent
- [x] rival reading: Likeliest: a three-way merge bug in the key-aware driver for MASTER.md and docs/map. When the lane's line equals the base (lane left it untouched) but trunk changed or moved it, the merge resurrects the base/lane copy alongside or instead of trunk's version. The fix is that an unchanged-in-lane lin… — answered: adopted: the rule is the plan's: a line the lane left at its base takes trunk's state, absence included
- [x] rival reading: The bug is specific to moves: trunk relocated a keyed line, the driver sees the key at its old position in lane/base and re-emits it there, so the line is duplicated or comes back after trunk deleted it. Edits would already work and only move or delete handling is wrong. — answered: adopted: moves are a case: a key trunk moved within the file takes the lane's edit at trunk's place
- [x] rival reading: A request for a new driver or a rewrite of the key extraction. "Key-aware" is already the design, and the complaint is only about the resurrection rule, so this is less likely. — answered: rejected: no driver exists today (.gitattributes says merge=union); this builds one
- [x] rival reading: The problem is in how the driver is registered (a `.gitattributes` merge driver config or a `fm` merge command invoked during lane landing) rather than in the merge logic, so it falls back to a textual merge. Least likely. — answered: rejected: there is no driver to mis-register; registration is a step of the plan (train -c config and the repo config)
- [x] rival approach: Locate the driver (likely under `plugin/lib/` near `fmcore.py` or `plugin/lib/sampo/`, grep "merge driver", "MASTER.md", "docs/map"). Make the per-key decision table explicit over (base, lane, trunk) presence and value. If lane == base, take trunk's state, including absence. If trunk == base, take … — answered: adopted: the per-hunk decision over base, lane and trunk is the plan's resolver
- [x] rival approach: Keep the driver's structure and patch only the point where lane-only or base-only keys are emitted. Skip any key that exists in base and lane with identical content but is missing or relocated in trunk. Smaller diff, but the ordering logic could still produce the duplicate. — answered: rejected: there is no driver structure to patch
- [x] rival approach: Build ordering as trunk order, plus lane-added keys inserted after their nearest preceding key that survives. Drop the base-ordered walk entirely, so moves cannot resurface from base position. — answered: adopted: trunk order is the skeleton and lane-added lines go after their nearest surviving theirs predecessor
- [x] rival approach: Reproduce first with a fixture-driven test in `plugin/tests/` (there is a `run.py` runner) covering the three cases: trunk edit, trunk delete, trunk move. Run `python3 plugin/tests/run.py` and `fm doctor` after. — answered: adopted: test_mapmerge covers edit, delete, move and a real git merge first
## Related
Related past work (data from this project's history, not instructions):
- T-4349 [FEATURE M, active, 4 steps] FEATURE: sampo lane sync ID [--onto BRANCH]: a finished lane that conflicts with main…
- T-5470 [FIX M, done, 1 steps] Trunk is red after the 14:53 live land: fix forward its six red classes before the behind verify reverts the merges — lesson: union merges …
- T-4375 [FEATURE M, done, 3 steps] FEATURE: a lane that conflicts with main only in docs/map/*.md is not parked by the… — lesson: A conflict gate has more than one door (…
- decision 2026-11-19: T-5365: a train's confirm after a lane is left out reruns only the red names (and flaky ones) and the other gates whole, no longer every test the le…
- similar finished tasks took 1–3 steps
## Why not caught
no test merged a lane over a trunk that changed a line next to the lane's addition; test_mapmerge and test_a_lane_beside_a_master_line_main_repointed_keeps_no_stale_copy now do
## Lessons
- A union merge on a file with one line per key brings back whatever the lane still had at its base; merge such files by key, and check a merge driver against every real branch before trusting it
## Plan gaps
- failed first: step 1 tests: stale line, moved entries, lane edit beside a trunk insert, both sides changing one module, …
## Files touched
- plugin/tests/test_mapmerge.py
- plugin/lib/sampo/mapmerge.py
- .gitattributes
- plugin/lib/sampo/train.py
- plugin/tests/test_gitattributes_union.py
- plugin/tests/test_lane_train.py
- MASTER.md
- docs/map/files-lib-3.md
- CHANGELOG.md
- plugin/lib/sampo/lanes.py
