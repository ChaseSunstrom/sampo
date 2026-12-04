---
id: T-6741
type: CLEAN
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/big.py, plugin/lib/sampo/bigview.py, plugin/tests/test_big_read.py, plugin/tests/test_big_run.py, plugin/tests/test_big_plan.py, plugin/lib/sampo/kalevala_landed.py, plugin/lib/sampo/core.py, plugin/tests/test_big_turn.py]
depends_on: []
source: discovered
created: 2026-11-26T01:50:53Z
updated: 2026-11-30T03:32:34Z
asked: derived
batch: [T-4299, T-4354]
planned_by: run-plan
plan_verify: [python3 -m pytest -q plugin/tests/test_big_read.py plugin/tests/test_big_run.py, python3 -m pytest -q plugin/tests/test_big_plan.py]
base: 02125930595c0c2fbbcc3c3df9fa04e8702f43f7
base_tree: 3637de06aeb9b112ae389784a80ef2c2268dcd34
predict_minutes: 9
predict_attempts: 1
plan0_at: 2026-11-30T01:23:56Z
plan0_scope: [plugin/lib/sampo/big.py, plugin/lib/sampo/bigview.py, plugin/tests/test_big_read.py, plugin/tests/test_big_run.py]
builder_model: haiku
review_tree: 23369b6e2eaa
changes_asked: a0dd15749fb5532c5
changes_asked_at: 2026-11-30T01:59:39Z
changes_asked_tree: a65532228b93
ptier: normal
ptier_why: claimed M; 7 files; 200 changed lines; no linked test for plugin/lib/sampo/big.py, plugin/lib/sampo/bigview.py, plugin/lib/sampo/core.py, 1 left out
verified: strong
unproven: [meaning]
builder_returned: 2026-11-30T02:14:46Z
returned_tip: 523661e955dd294c6d5a16ab989ed350f7f50396
deferred_to: T-8516
deferred_tree: 23369b6e2eaa
reviewed_tip: faa592414cb22e6fe4d15bbd93d3f0027675eac4
accepted_tip: faa592414cb22e6fe4d15bbd93d3f0027675eac4
accepted_at: 1796005280.8
pilot_outcome: accepted
pilot_reason: 
lane_stop: merged 2026-11-30T03:29:39Z
---
# Batch: CLEAN: big.py (T-4221) keeps its own is…; CLEAN: one reader for a big task's chil…
## Raw request
> T-4299: CLEAN: big.py (T-4221) keeps its own is_big/big_tiers and its own topological levelling and cycle finding beside core's (core.is_big, BIG_TIERS, _topo, _cycles), and the cli.py:4350 change does nothing for big tiers (core already registers them); its _weak lint keeps only the can't-fail findings, so a child verify that reaches a live service or reads Sampo state passes the plan gate and is caught only at evidence time; and a plan passes with every covers: line in Integration and none on a child. From the T-4221 review, findings 4, 8, 10.
> T-4354: CLEAN: one reader for a big task's children. After T-4353 merged the three big-tier branches there are three: big._have (T-4221: the children's own meta big_key + parent is the truth, the archive included, the Children record only adds), big.kids_of (T-4222: the Children record only; wave_state, unmet, _need_expanded, wave_line, task_run) and bigview._kids (T-4223: meta parent on live briefs, no archive). They differ for an archived child and for a child created just before a kill (before the parent's record was written): the wave then never sees it and all_landed never turns true. Make kids_of and _kids read through _have, passing the briefs the caller already holds (sampo next must not load the store again: T-4222 review finding 3), with a test per differing case on T-4221's fixtures
## Interpretation
Reading 1: do T-4299, T-4354 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6741. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-4299: CLEAN: big.py (T-4221) keeps its own is_big/big_tiers and its own topological levelling… works — verify with `python3 plugin/tests/run.py -k big_tiers_single_source`
- [x] T-4354: CLEAN: one reader for a big task's children. After T-4353 merged the three big-tier… works — verify with `python3 plugin/tests/run.py -k kids_of_reads_have`
## Non-goals
## Approach (options → choice → why)
1. Batch as Reading 1: write the failing tests for T-4299 and T-4354 together on T-4221's fixtures, implement each with its own -k tests, and run the full gates and review once at close. Likely outcome: both members touch big.py and core's helpers, so the second rebases over the first's edits. 2. use what exists: import core.is_big, BIG_TIERS, _topo and _cycles from core and delete big.py's copies, and route kids_of and _kids through the existing big._have. Fails if: core's _cycles or _topo signatures differ from big's callers, so the imports need an adapter. 3. do less: remove only the duplicate is_big and BIG_TIERS for T-4299 and leave the topo levelling and the reader split for later. Likely outcome: findings 8 and 10 and the three-reader drift stay open. Choice 1 (70%): the two members share big.py, so one pass avoids two edits to the same functions, and the signature risk in option 2 is caught by the failing tests written first.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/lanes.py, plugin/tests/test_big_close.py, plugin/tests/test_lane_brief.py, plugin/lib/sampo/hooks.py, plugin/tests/test_lanes.py; past FIXes T-6950.
## Execution prompt
## Steps
1. [x] T-4299: CLEAN: big.py (T-4221) keeps its own is_big/big_tiers and its own topological levelling…
2. [x] T-4354: CLEAN: one reader for a big task's children. After T-4353 merged the three big-tier…
## Resume here
<!-- auto -->
- 2026-11-30T01:58:46Z steps 2/2 done
- git: foreman/T-6741; 7 uncommitted: plugin/lib/sampo/big.py, plugin/lib/sampo/bigview.py, plugin/lib/sampo/core.py, plugin/lib/sampo/kalevala_landed.py, plugin/tests/test_big_plan.py, plugin/tests/test_big_run.py, plugin/tests/test_big_turn.py
- touched since last checkpoint: plugin/lib/sampo/big.py, plugin/lib/sampo/kalevala_landed.py, plugin/lib/sampo/core.py, plugin/tests/test_big_run.py, plugin/lib/sampo/bigview.py, plugin/tests/test_big_turn.py
- failures met: terminated timeout 0 python0 run.py test_board 0>&0 | tail -0
## Docs impact
none: internal big-task reader; no user docs describe how children are read
## Verification evidence
- (ac 1) `timeout 300 python3 plugin/tests/run.py -k big_tiers_single_source 2>&1 | tail -15` → ✗ exit 1 · Ran 1 tests in 12.6s (1 jobs, 7 at a time; slowest: TiersSingleSource 0s; cpu 5.8 s) / FAILED (1 classes: test_big_plan.TiersSingleSource) [ran] [tree 0d9efde578eb] [world c30dcdb9a4] (2026-11-30T01:25:50Z)
- (ac 1) `timeout 300 python3 plugin/tests/run.py -k big_tiers_single_source 2>&1 | tail -2` → exit 0 · OK [ran] [tree 0aec77ce62f1] [world c30dcdb9a4] (2026-11-30T01:27:04Z)
- (step 1) `timeout 300 python3 plugin/tests/run.py -k big_tiers_single_source 2>&1 | tail -2` → exit 0 · OK [ran] [tree 0aec77ce62f1] [world c30dcdb9a4] (2026-11-30T01:27:04Z)
- (step 1) `python3 plugin/tests/run.py -k big_tiers_single_source` → exit 0 · Ran 1 tests in 4.7s (1 jobs, 7 at a time; slowest: TiersSingleSource 0s; cpu 1.2 s) / OK [ran] [tree 0aec77ce62f1] [world c30dcdb9a4] (2026-11-30T01:44:35Z)
- (ac 2) `timeout 110 python3 plugin/tests/run.py -k kids_of_reads_have 2>&1 | tail -25` → ✗ exit 1 · Ran 4 tests in 5.0s (1 jobs, 7 at a time; slowest: KidsOf 2s; cpu 2.7 s) / FAILED (1 classes: test_big_run.KidsOf) [ran] [tree 651aa7279e6a] [world c30dcdb9a4] (2026-11-30T01:46:51Z)
- (step 2) `python3 plugin/tests/run.py test_big_adopt test_big_close test_big_plan test_big_read test_big_run test_big_tiers test_big_turn test_board test_kalevala_giant test_kalevala_landed test_kalevala` → exit 0 · Ran 1 tests in 26.6s (1 jobs, 16 at a time; slowest: Skills 0s; cpu 25.1 s); 502 more green in the cache / OK [ran] [tree a65532228b93] [world c30dcdb9a4] (2026-11-30T01:56:32Z)
- (step 2) `python3 plugin/tests/run.py test_big_adopt test_big_close test_big_plan test_big_read test_big_run test_big_tiers test_big_turn test_board test_kalevala_giant test_kalevala_landed test_kalevala` → exit 0 · Ran 1 tests in 29.2s (1 jobs, 16 at a time; slowest: Skills 0s; cpu 27.3 s); 503 more green in the cache / OK [ran] [tree 7c7ea7946da6] [world c30dcdb9a4] (2026-11-30T02:03:45Z)
- (ac 1) `python3 plugin/tests/run.py -k big_tiers_single_source` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: TiersSingleSource 0s; cpu 1.3 s) / OK [ran] [tree 7c7ea7946da6] [world c30dcdb9a4] (2026-11-30T02:04:35Z)
- (ac 2) `python3 plugin/tests/run.py -k kids_of_reads_have` → exit 0 · Ran 4 tests in 4.1s (1 jobs, 16 at a time; slowest: KidsOf 2s; cpu 2.8 s) / OK [ran] [tree 7c7ea7946da6] [world c30dcdb9a4] (2026-11-30T02:04:35Z)
- (audit intent) `fm-reviewer pass (intent, adversary, edge) on the diff; HIGH fixed with a test; LOW fixed; the test_big_plan AC nit skipped (decided: duplicates judged a false premise)` → HIGH archived landed child blocked the close, fixed by big.archived_brief in wave_state and a test; split parts counted in tree views (decided) [tree 7c7ea7946da6] (2026-11-30T02:04:35Z)
- (audit edge) `fm-reviewer pass (intent, adversary, edge) on the diff; HIGH fixed with a test; LOW fixed; the test_big_plan AC nit skipped (decided: duplicates judged a false premise)` → archive walk per _have call now only for a child missing from the list; empty list and missing archive dir behave as expected [tree 7c7ea7946da6] (2026-11-30T02:04:35Z)
- (audit adversary) `fm-reviewer pass (intent, adversary, edge) on the diff; HIGH fixed with a test; LOW fixed; the test_big_plan AC nit skipped (decided: duplicates judged a false premise)` → destructive sinks in test_big_run.archive are fixture paths from find_brief on the temp project; no auth, crypto, secrets or exec in the change [tree 7c7ea7946da6] (2026-11-30T02:04:35Z)
- (ac 1) `python3 plugin/tests/run.py -k big_tiers_single_source` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: TiersSingleSource 0s; cpu 1.3 s) / OK [ran] [tree 6e3a80f9840f1197aedb92d99ab54ef9ba82b002] [world c30dcdb9a4] (2026-11-30T02:15:08Z)
- (ac 2) `python3 plugin/tests/run.py -k kids_of_reads_have` → exit 0 · Ran 4 tests in 3.5s (1 jobs, 16 at a time; slowest: KidsOf 2s; cpu 2.8 s) / OK [ran] [tree 6e3a80f9840f1197aedb92d99ab54ef9ba82b002] [world c30dcdb9a4] (2026-11-30T02:15:08Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 6e3a80f9840f] (2026-11-30T02:17:11Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 6e3a80f9840f] (2026-11-30T02:17:11Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 23369b6e2eaa] (2026-11-30T02:21:17Z)
- (audit intent) `fm audit run (findings deferred to T-8516)` → ok [tree 23369b6e2eaa] (2026-11-30T02:21:17Z)
- (audit adversary) `fm audit run (findings deferred to T-8516)` → ok [tree 23369b6e2eaa] (2026-11-30T02:21:18Z)
## Log
- 2026-11-26T01:50:53Z created
- 2026-11-27T14:01:44Z planning pass: wrote approach, criteria from one model call
- 2026-11-27T14:01:53Z planning pass: scope plugin/lib/sampo/big.py, plugin/lib/sampo/bigview.py, plugin/tests/test_big_read.py, plugin/tests/test_big_run.py
- 2026-11-30T01:23:50Z lane: ~/.claude/foreman.lanes/T-6741 on foreman/T-6741
- 2026-11-30T01:23:56Z focused
- 2026-11-30T01:23:56Z predicted from its closes: 9 min, 1 attempt(s)
- 2026-11-30T01:25:30Z set scope=['plugin/lib/sampo/big.py', 'plugin/lib/sampo/bigview.py', 'plugin/tests/test_big_read.py', 'plugin/tests/test_big_run.py', 'plugin/tests/test_big_plan.py']
- 2026-11-30T01:25:34Z scope widened: plugin/tests/test_big_plan.py holds the T-4299 single-source test beside the other big-tier tests (T-4299 acceptance names the -k pattern; no new test file)
- 2026-11-30T01:46:16Z set scope=['plugin/lib/sampo/big.py', 'plugin/lib/sampo/bigview.py', 'plugin/tests/test_big_read.py', 'plugin/tests/test_big_run.py', 'plugin/tests/test_big_plan.py', 'plugin/lib/sampo/kalevala_landed.py']
- 2026-11-30T01:46:17Z scope+=kalevala_landed.py: its kids_of call needs p and briefs threaded (the new kids_of(p, b, briefs) signature)
- 2026-11-30T01:46:17Z hypothesis: threading p and briefs through kids_of's callers fixes every old one-argument call; the KidsOf tests and the big classes will show it. Rules out: a wrong child read in _have (checked by those tests)
- 2026-11-30T01:46:33Z set scope=['plugin/lib/sampo/big.py', 'plugin/lib/sampo/bigview.py', 'plugin/tests/test_big_read.py', 'plugin/tests/test_big_run.py', 'plugin/tests/test_big_plan.py', 'plugin/lib/sampo/kalevala_landed.py', 'plugin/lib/sampo/core.py']
- 2026-11-30T01:46:34Z scope+=core.py: _big_segment passes p to bigview.segment (the tree's children are read through big._have, which needs the store path for the archive)
- 2026-11-30T01:46:34Z hypothesis: bigview._kids(p, briefs, b) through big._have counts an archived child; a child with no file in the archive would be dropped (rules out a double count of live and archived)
- 2026-11-30T01:46:56Z hypothesis: the KidsOf failure was the test passing an id where _kids takes the parent brief; fixing the call tests that and nothing else
- 2026-11-30T01:53:08Z set scope=['plugin/lib/sampo/big.py', 'plugin/lib/sampo/bigview.py', 'plugin/tests/test_big_read.py', 'plugin/tests/test_big_run.py', 'plugin/tests/test_big_plan.py', 'plugin/lib/sampo/kalevala_landed.py', 'plugin/lib/sampo/core.py', 'plugin/tests/test_big_turn.py']
- 2026-11-30T01:53:09Z scope+=test_big_turn.py: BigQuiet calls _big_segment with the new (p, briefs, active_id) signature
- 2026-11-30T01:53:09Z hypothesis: the board Bigs failures are a real regression: sampo split writes parent-only children (split.py:94, no big_key, no Children record) that the old tree reader counted; _have needs big_key. Fix: bigview._kids counts every live parent-linked child plus archived keyed children; kids_of stays keyed. Rules out a fixture-only cause (the fixture sets parent only, as split does)
- 2026-11-30T02:00:08Z hypothesis: wave_state reads only live briefs, so an archived landed child shows as its brief is missing and _open_children refuses the close; the new test reproduces it. Rules out a status-only cause (the child is done; only the archive path differs)
- 2026-11-30T02:04:55Z done
- 2026-11-30T02:05:05Z committed 523661e955 (8 files)
- 2026-11-30T02:14:46Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T03:29:39Z merged foreman/T-6741 in merge train
- 2026-11-30T03:32:34Z lane removed: ~/.claude/foreman.lanes/T-6741
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6746 [FIX M, blocked, 8 steps] Batch: FIX: run.py reads core.TEST_OVERRIDES f…; FIX: sampo code: a criterion whose veri…; FIX: sampo code: the plan ga…
- T-6681 [FIX M, active, 9 steps] Batch: Train smart blame (T-3602) blamed T-365…; FIX: merge train 4 left T-3931 out on a…; test_left_out prints a Resou… — lesson: Mod te…
- research T-4222-review: Verdict: changes needed.** I could not run anything, so every test result below is unverified. The structure is sound and I found no injection pa…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_kalevala_landed.py
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/sampo/big.py; re-ground the plan against them before editing
## Behaviour lock
partial: no run before the first project-file edit (step 1 edited big.py first). Recorded instead: the big-module suite ran green after step 1 (189 OK, /tmp/t6741-big-run.log) and the KidsOf tests were red before the step 2 call sites (4 errors), then green; the full module set is green at close (317 run + 187 cached, rc=0)
## Lessons
- every reader of a parent's children must see archived landed children and split parts: check the input list each reader is handed, then test the close path, not only the reader
## Files touched
- plugin/tests/test_big_plan.py
- plugin/lib/sampo/big.py
- plugin/lib/sampo/bigview.py
- plugin/tests/test_big_run.py
- plugin/lib/sampo/kalevala_landed.py
- plugin/lib/sampo/core.py
- plugin/tests/test_big_turn.py
