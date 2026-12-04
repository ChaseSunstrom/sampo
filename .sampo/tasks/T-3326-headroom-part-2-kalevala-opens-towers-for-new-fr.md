---
id: T-3326
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/kalevala.py, plugin/tests/test_kalevala.py, plugin/lib/sampo/moonscale.py, docs/map/files-lib-2.md]
depends_on: []
source: followup
created: 2026-11-06T04:31:23Z
updated: 2026-11-22T03:28:20Z
base: 11a7f66f9f8e3f84947fe13f2052fe436efacc0a
base_tree: 1fa622173f77df8ae61ce312aba8cb3ef73f9bb1
lane_stop: merged 2026-11-22T00:04:59Z
lane_verified: fcf195762e09cdcdc5d423c0eaab6218d93d0943
verified: strong
unproven: [red]
---
# Headroom part 2: Kalevala opens towers for new Frame areas, at most 2 a generation, each an act with an undo
## Raw request
> Headroom part 2: Kalevala opens towers for new Frame areas, at most 2 a generation, each an act with an undo
## Interpretation
Reading 1: a tower per new Frame area: aspects(p) in plugin/lib/sampo/kalevala.py also lists the root Frame's grown areas and capabilities (rune.frame / rune.all_caps, kinds in rune.FRAME_KINDS), and gen() opens towers for any aspect that has none, at most BIRTHS_MAX=2 a generation. start() is the only place that opens towers today.
Reading 2: keep towers fixed and let a person add one with a `kalevala add` verb. Ruled out: the task says Kalevala opens them, and a person step is what Headroom removes.
Chosen: Reading 1. Two facts the steps miss: rune.init takes its own lock, so the open loop must run outside gen()'s `with c.lock(p.dir)`; and kalevala.py imports moonscale at the top, so moonscale.SAMPO_AREAS cannot import kalevala.FIXED at module level without a cycle. Fold the other way: moonscale keeps the tuple (or reads kalevala.FIXED inside sampo_areas() lazily), and kalevala.FIXED is the single definition.
## Assumptions (confidence)
## Acceptance criteria
- [x] aspects() includes the root Frame's grown areas and capabilities (rune.grow, T-2188); gen() opens a tower for each aspect with none, at most BIRTHS_MAX=2 per generation, each logged as a 'birth' act with undo 'sampo kalevala pause NAME'; moonscale.SAMPO_AREAS reads kalevala.FIXED instead of a copy — verify with `python3 plugin/tests/run.py test_kalevala`
## Non-goals
## Approach (options → choice → why)
A complete version has: aspects() including grown Frame areas and capabilities, gen() opening up to 2 new towers outside its lock, each logged through _act(p, "birth", name, reason, undo="sampo kalevala pause NAME"), one copy of the fixed three areas, and a test for the cap carrying over to the next generation.
1) Births through the Frame: add the Frame's "area" and "capability" entries (rune.frame(p), checked by rune.grow's cold read and evidence) to aspects(); factor start()'s loop into _open(p, limit=None) returning the opened names; gen() calls _open(p, BIRTHS_MAX) before it takes its lock, writes a "birth" act per tower with the pause undo, then builds its tower set from tower_rows as now; SAMPO_AREAS becomes `FIXED` via a lazy read in moonscale.sampo_areas(). likely outcome: new Frame areas get towers without a person, with their checks already done; fails if: start() must still open all aspects at once (no cap), so _open needs a limit argument start() leaves off.
2) Use what exists: kalevala.start(p) is already idempotent (skips names in load(p)["towers"]), so have the loop or night job call start() before each gen. likely outcome: no new code in gen(); fails if: no cap of 2 and no birth act or undo, so criterion one is half met.
3) Births straight from headroom proposals. likely outcome: more towers; fails if: it skips the Frame's evidence and cold read in rune.grow.
Choice 1 (80%): the Frame already holds evidence and a cold read; _open reuses start()'s body (option 2) with a cap and an act added.
## Risks and rollback
## Execution prompt
## Steps
1. [x] test: a Frame area added after start opens one tower at the next gen, with its act and undo; a third birth waits a generation
2. [x] move start's open loop into _open and call it from gen()
3. [x] fold SAMPO_AREAS into FIXED
## Resume here
## Docs impact
docs/map/files-lib-2.md (fmkalevala: aspects, grown, _open, _births)
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_kalevala -k KalevalaBirths` → red as expected (exit 1) · Ran 5 tests in 1.7s (1 jobs, 8 at a time; slowest: KalevalaBirths 1s; cpu 1.5 s) / FAILED (1 classes: test_kalevala.KalevalaBirths) [ran] [tree 249c835b7bf1] [world c30dcdb9a4] (2026-11-18T10:05:58Z)
- (ac 1) `python3 plugin/tests/run.py test_kalevala` → exit 0 · Ran 11 tests in 13.6s (3 jobs, 8 at a time; slowest: KalevalaGen 3s, KalevalaLive 1s, RestartUndoHasNoRm 0s; cpu 7.8 s); 82 more green in the cache / OK [ran] [tree ffca8d1381a0] [world c30dcdb9a4] (2026-11-18T10:10:53Z)
- (step 2) `python3 plugin/tests/run.py test_kalevala -k KalevalaBirths -k KalevalaStart -k KalevalaGen` → exit 0 · Ran 17 tests in 3.4s (3 jobs, 8 at a time; slowest: KalevalaStart 2s, KalevalaGen 2s, KalevalaBirths 1s; cpu 3.1 s) / OK [ran] [tree ffca8d1381a0] [world c30dcdb9a4] (2026-11-18T10:10:57Z)
- (step 3) `python3 plugin/tests/run.py test_kalevala -k sampo_grid test_moons_scale test_docs` → ✗ exit 1 · run.py: no test matches test_docs with -k sampo_grid [ran] [tree ffca8d1381a0] [world c30dcdb9a4] (2026-11-18T10:10:59Z)
- (audit intent) `read the criterion against the diff: grown areas and capabilities in aspects, at most 2 births a gen with a birth act and pause undo, SAMPO_AREAS folded into FIXED` → met: grown() reads the root Frame (logged entries only), _births caps at BIRTHS_MAX before gen's lock, acts carry undo 'sampo kalevala pause NAME'; moonscale reads kalevala.FIXED lazily (no import cycle) [tree 290b073c8269] (2026-11-18T10:10:59Z)
- (audit edge) `a refused gen (parent not selected), an unsealed root gen-0, a hand-added Frame entry, a surface entry, a third birth, start after births` → held: refused gen opens nothing (test), unsealed root returns no births and gen raises as before, hand edits and other kinds never open (test), the third waits a gen (test), start still opens all (test) [tree 290b073c8269] (2026-11-18T10:11:00Z)
- (audit adversary) `could a birth run twice for one gen (two gen calls racing) or open a tower whose name collides with a fixed one?` → held: names already in the manifest are skipped and _open re-reads the manifest per aspect; a racing second gen is refused by the parent-select rule once the first sets gen n; a grown name equal to a fixed aspect maps to the same tower name and is skipped (first aspect keeps a name) [tree 290b073c8269] (2026-11-18T10:11:00Z)
- (step 3) `python3 plugin/tests/run.py test_moons_scale test_docs test_kalevala` → exit 0 · Ran 84 tests in 7.5s (15 jobs, 8 at a time; slowest: Site 2s, KeepGrow 1s, KalevalaGen 1s; cpu 13.2 s); 247 more green in the cache / OK [ran] [tree ffca8d1381a0] [world c30dcdb9a4] (2026-11-18T10:12:46Z)
- (audit intent) `read the criterion against the diff at 422ae5569: grown areas and capabilities in aspects, at most 2 births a gen with a birth act and pause undo, SAMPO_AREAS folded into FIXED` → met: grown() reads the root Frame (logged entries only), _births caps at BIRTHS_MAX before gen's lock, acts carry undo 'sampo kalevala pause NAME'; moonscale reads kalevala.FIXED lazily [tree ffca8d1381a0] (2026-11-18T10:20:54Z)
- (audit edge) `a refused gen, an unsealed root, a hand-added Frame entry, a surface entry, a third birth, start after births` → held: refused gen opens nothing, unsealed root gives no births, hand edits and other kinds never open, the third waits a gen, start still opens all (KalevalaBirths) [tree ffca8d1381a0] (2026-11-18T10:20:54Z)
- (audit adversary) `two gen calls racing, a grown name equal to a fixed aspect` → held: names in the manifest are skipped and _open re-reads it per aspect; the second gen is refused by the parent-select rule; a colliding name maps to the same tower and is skipped [tree ffca8d1381a0] (2026-11-18T10:20:55Z)
- (ac 1) `python3 plugin/tests/run.py test_kalevala` → exit 0 · Ran 102 tests in 280.8s (11 jobs, 4 at a time; slowest: KalevalaStep 18s, KalevalaFleet 5s, KalevalaWatch 4s; cpu 19.6 s; waited 273 s of 281 s wall for a slot (97%), 1057 s summed over jobs); 1 more green in the cache / OK [ran] [tree 2122fdb2aaca] [world c30dcdb9a4] (2026-11-21T00:23:26Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 422ae5569)` → as recorded before the merge, after lane tip 422ae5569 [tree 2122fdb2aaca] (2026-11-21T00:23:26Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 422ae5569)` → as recorded before the merge, after lane tip 422ae5569 [tree 2122fdb2aaca] (2026-11-21T00:23:26Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 422ae5569)` → as recorded before the merge, after lane tip 422ae5569 [tree 2122fdb2aaca] (2026-11-21T00:23:26Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 422ae5569)` → as recorded before the merge, after lane tip 422ae5569 [tree 06bffca56ea3] (2026-11-21T02:37:59Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 422ae5569)` → as recorded before the merge, after lane tip 422ae5569 [tree 06bffca56ea3] (2026-11-21T02:37:59Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 422ae5569)` → as recorded before the merge, after lane tip 422ae5569 [tree 06bffca56ea3] (2026-11-21T02:37:59Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 422ae5569)` → as recorded before the merge, after lane tip 422ae5569 [tree 0b70e804d684] (2026-11-21T08:54:34Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 422ae5569)` → as recorded before the merge, after lane tip 422ae5569 [tree 0b70e804d684] (2026-11-21T08:54:34Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 422ae5569)` → as recorded before the merge, after lane tip 422ae5569 [tree 0b70e804d684] (2026-11-21T08:54:34Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 422ae5569)` → as recorded before the merge, after lane tip 422ae5569 [tree a469b0f3d3f6] (2026-11-21T12:40:12Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 422ae5569)` → as recorded before the merge, after lane tip 422ae5569 [tree a469b0f3d3f6] (2026-11-21T12:40:12Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 422ae5569)` → as recorded before the merge, after lane tip 422ae5569 [tree a469b0f3d3f6] (2026-11-21T12:40:12Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 422ae5569)` → as recorded before the merge, after lane tip 422ae5569 [tree 0dacfaf039ec] (2026-11-21T14:39:50Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 422ae5569)` → as recorded before the merge, after lane tip 422ae5569 [tree 0dacfaf039ec] (2026-11-21T14:39:50Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 422ae5569)` → as recorded before the merge, after lane tip 422ae5569 [tree 0dacfaf039ec] (2026-11-21T14:39:50Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 422ae5569)` → as recorded before the merge, after lane tip 422ae5569 [tree 3d7b8b33805f] (2026-11-22T03:28:02Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 422ae5569)` → as recorded before the merge, after lane tip 422ae5569 [tree 3d7b8b33805f] (2026-11-22T03:28:02Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 422ae5569)` → as recorded before the merge, after lane tip 422ae5569 [tree 3d7b8b33805f] (2026-11-22T03:28:02Z)
## Log
- 2026-11-06T04:31:23Z created
- 2026-11-18T10:04:40Z lane: ~/.claude/foreman.lanes/T-3326 on foreman/T-3326
- 2026-11-18T10:05:58Z start point recorded late (no focus had kept one): its diff starts at 598919e
- 2026-11-19T12:23:31Z merged foreman/T-3326 in merge train
- 2026-11-19T12:28:12Z land: close refused: T-3326 not finished, nothing ran: 1 thing missing; edited outside scope [plugin/lib/sampo/kalevala.py, plugin/tests/test_kalevala.py, plugin/lib/sampo/moonscale.py]: docs/map/files-lib-2.md; widen it (sampo task set T-3326 scope=…) or say why after your last edit of docs/map/files-lib-2.md (sampo task log T-3326 "scope: <why>"; a reason logged before an edit doesn't cover it); its lane is kept @ c68144dc371e 422ae5569 23d9d1270dda
- 2026-11-19T14:37:37Z land --merged: left active: T-3326 not finished, nothing ran: 1 thing missing; edited outside scope [plugin/lib/sampo/kalevala.py, plugin/tests/test_kalevala.py, plugin/lib/sampo/moonscale.py]: docs/map/files-lib-2.md; widen it (sampo task set T-3326 scope=…) or say why after your last edit of docs/map/files-lib-2.md (sampo t…
- 2026-11-19T16:29:22Z verified: the full suite is green on 787233b4a, which contains fcf195762
- 2026-11-19T16:37:25Z land: close refused: T-3326 not finished, nothing ran: 1 thing missing; edited outside scope [plugin/lib/sampo/kalevala.py, plugin/tests/test_kalevala.py, plugin/lib/sampo/moonscale.py]: docs/map/files-lib-2.md; widen it (sampo task set T-3326 scope=…) or say why after your last edit of docs/map/files-lib-2.md (sampo task log T-3326 "scope: <why>"; a reason logged before an edit doesn't cover it); its lane is kept @ c68144dc371e 422ae5569 74b9c0b6ba61
- 2026-11-19T17:41:03Z land --merged: left active: T-3326 not finished, nothing ran: 1 thing missing; edited outside scope [plugin/lib/sampo/kalevala.py, plugin/tests/test_kalevala.py, plugin/lib/sampo/moonscale.py]: docs/map/files-lib-2.md; widen it (sampo task set T-3326 scope=…) or say why after your last edit of docs/map/files-lib-2.md (sampo t…
- 2026-11-19T18:08:47Z set scope=['plugin/lib/sampo/kalevala.py', 'plugin/tests/test_kalevala.py', 'plugin/lib/sampo/moonscale.py', 'docs/map/files-lib-2.md']
- 2026-11-19T18:08:48Z scope: widened to docs/map/files-lib-2.md, where its merged lane updated the map entries of its own modules
- 2026-11-20T19:57:16Z land --merged: left active: the trunk's gates are red, so no close rides on them: ✓ fm doctor → exit 0 · WARN core integrity protected core differs from the last commit: plugin/lib/sampo/louhi.py, plugin/lib/sampo/models.py — commit it through a task, or git checkout it back / fm doctor: OK (67 pass, 19 warn, 0 fail) (32.7 s)…
- 2026-11-20T20:18:17Z land: close refused: T-3326 not finished, nothing ran: 1 thing missing; T-3326: the newest full sampo check on this tree failed (python3 plugin/tests/run.py: test_run.EnvClassified.test_every_env_name_sampo_reads_is_an_operator_switch_or_a_named_harness_name): fix it and run sampo check again before closing; its lane is kept @ c68144dc371e 422ae5569 4b96c957ba4d
- 2026-11-21T00:23:34Z land: close refused: T-3326 not finished: the linked tests are too many to run in a close (affected set is 207 of 614 test files (4429 of 7685 recorded s, 58%): the full check covers it); the next full gate (a train or sampo check) covers this tree: finish again after it, or waive on the record: --skip-affected "<why>"; its lane is kept @ 7e4ac6a18907 422ae5569 ca937f17fdc3
- 2026-11-21T02:38:11Z land: close refused: T-3326 not finished: the linked tests are too many to run in a close (affected set is 207 of 618 test files (3920 of 7188 recorded s, 55%): the full check covers it); the next full gate (a train or sampo check) covers this tree: finish again after it, or waive on the record: --skip-affected "<why>"; its lane is kept @ 63042891e862 422ae5569 a7e6000aa72a
- 2026-11-21T08:55:00Z land: close refused: T-3326 not finished: the linked tests are too many to run in a close (affected set is 207 of 619 test files (3767 of 7075 recorded s, 53%): the full check covers it); the next full gate (a train or sampo check) covers this tree: finish again after it, or waive on the record: --skip-affected "<why>"; its lane is kept @ fea0c4082c7c 422ae5569 56ca7d691116
- 2026-11-21T12:40:29Z land: close refused: T-3326 not finished: the linked tests are too many to run in a close (affected set is 209 of 622 test files (4040 of 7337 recorded s, 55%): the full check covers it); the next full gate (a train or sampo check) covers this tree: finish again after it, or waive on the record: --skip-affected "<why>"; its lane is kept @ ababcf5c5107 422ae5569 acaf1c110d3d
- 2026-11-21T14:40:07Z land: close refused: T-3326 not finished: the linked tests are too many to run in a close (affected set is 209 of 622 test files (3997 of 7073 recorded s, 57%): the full check covers it); the next full gate (a train or sampo check) covers this tree: finish again after it, or waive on the record: --skip-affected "<why>"; its lane is kept @ b703ca1ec46f 422ae5569 1eef0fbf88b2
- 2026-11-22T00:04:59Z merged foreman/T-3326 in merge train
- 2026-11-22T00:36:59Z land --merged: left active: the trunk's gates are red, so no close rides on them: gate lock held by sampo check (pid 19982); waiting; sampo check: the load is sustained (39.2 over 5 minutes, 16 CPUs); going ahead, with a longer timeout
- 2026-11-22T01:29:25Z land: close refused: T-3326 not finished, nothing ran: 1 thing missing; edited outside scope [plugin/lib/sampo/kalevala.py, plugin/tests/test_kalevala.py, plugin/lib/sampo/moonscale.py, docs/map/files-lib-2.md]: plugin/lib/sampo/modelup.py, plugin/tests/test_moons_scale.py; widen it (sampo task set T-3326 scope=…) or say why after your last edit of plugin/lib/sampo/modelup.py (sampo task log T-3326 "scope: <why>"; a … @ b703ca1ec46f 422ae5569 826b50054b00
- 2026-11-22T02:16:24Z land: close refused: T-3326 not finished, nothing ran: 2 things missing; T-3326: the newest full sampo check on this tree failed (python3 plugin/tests/bench_hooks.py --runs 20): fix it and run sampo check again before closing; edited outside scope [plugin/lib/sampo/kalevala.py, plugin/tests/test_kalevala.py, plugin/lib/sampo/moonscale.py, docs/map/files-lib-2.md]: .gitignore, plugin/lib/sampo/modelup.py, plugin/tests… @ b703ca1ec46f 422ae5569 c17377dad809
- 2026-11-22T02:35:28Z land: close refused: T-3326 not finished, nothing ran: 1 thing missing; edited outside scope [plugin/lib/sampo/kalevala.py, plugin/tests/test_kalevala.py, plugin/lib/sampo/moonscale.py, docs/map/files-lib-2.md]: .gitignore, plugin/lib/sampo/modelup.py, plugin/tests/test_moons_scale.py; widen it (sampo task set T-3326 scope=…) or say why after your last edit of .gitignore (sampo task log T-3326 "scope: <why>"; a reaso… @ b703ca1ec46f 422ae5569 022bffa543a5
- 2026-11-22T03:21:24Z land: close refused: T-3326 not finished, nothing ran: 1 thing missing; edited outside scope [plugin/lib/sampo/kalevala.py, plugin/tests/test_kalevala.py, plugin/lib/sampo/moonscale.py, docs/map/files-lib-2.md]: .gitignore, plugin/lib/sampo/modelup.py, plugin/tests/test_moons_scale.py; widen it (sampo task set T-3326 scope=…) or say why after your last edit of .gitignore (sampo task log T-3326 "scope: <why>"; a reaso… @ b703ca1ec46f 422ae5569 d4a88b1f9ff1
- 2026-11-22T03:27:39Z scope: .gitignore, plugin/lib/sampo/modelup.py and plugin/tests/test_moons_scale.py were touched in the lane and carry no net change in merge fcf195762 (its diff is kalevala.py, moonscale.py, test_kalevala.py and the map line), reviewed in its audits
- 2026-11-22T03:28:06Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T03:28:13Z done
- 2026-11-22T03:28:18Z committed abd3e8734 (1 file)
- 2026-11-22T03:28:20Z lane removed: ~/.claude/foreman.lanes/T-3326
## Follow-ups captured
## Close fields
CHANGELOG: Kalevala opens towers by itself for the areas and capabilities Genesis grows in the root Frame: at most 2 a generation, each logged as a birth act whose undo pauses the tower, never for a hand-edited Frame entry or while the parent generation waits for its select;
TITLE: Kalevala opens towers for new Frame areas (T-3326)
LESSON: A loop that only one verb ran (start's open loop) becomes reusable by giving it a limit and returning what it did; the cap, the act and the precondition stay with the new caller.
NUMBERS: BIRTHS_MAX = 2 a generation; 5 new tests (KalevalaBirths), 93 kalevala tests green
DOCS: docs/map/files-lib-2.md (fmkalevala: aspects, grown, _open, _births)
## Measurements
BIRTHS_MAX = 2 a generation; 5 new tests (KalevalaBirths), 93 kalevala tests green
## Lessons
- A loop that only one verb ran (start's open loop) becomes reusable by giving it a limit and returning what it did; the cap, the act and the precondition stay with the new caller.
## Files touched
- .gitignore
- plugin/lib/sampo/modelup.py
- plugin/lib/sampo/moonscale.py
- plugin/tests/test_moons_scale.py
