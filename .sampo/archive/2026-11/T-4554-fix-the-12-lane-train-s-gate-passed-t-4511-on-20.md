---
id: T-4554
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-13T08:34:23Z
updated: 2026-11-14T02:43:31Z
builder_model: haiku
base: 35feb19aa1fd6c545afa477a677583c66a0c8acd
base_tree: d8b8c0e40e7f31af0d1fb671dedc2610ef7422f9
predict_minutes: 40
predict_attempts: 1
plan0_at: 2026-11-13T14:38:43Z
plan0_scope: []
builder_returned: 2026-11-13T14:46:11Z
lane_stop: merged 2026-11-13T15:56:34Z
lane_verified: 686e4ba10f014c1da615a4067daac65f4da396a0
group: T-4511 revert and missed gate
verified: strong
unproven: [docs, meaning]
---
# FIX: the 12-lane train's gate passed T-4511 on 2026-11-13 although…
## Raw request
> FIX: the 12-lane train's gate passed T-4511 on 2026-11-13 although test_sampo_spelling.Spelling is red with it (a hook refusal that says fm); the post-merge verify found it 72 minutes later and reverted. Find why the train's gate did not run or did not fail that class (affected selection for hooks.py, a cached green, or a retry), and make the gate run the classes the post-merge verify runs
## Interpretation
Reading 1 (chosen): the train's gate runs the tests affected by the merged lanes' files, and for T-4511 (hooks.py, fm-builder.md, a new test) that selection did not include test_sampo_spelling, whose Spelling class drives the hook and reads its refusal text; the post-merge full suite found it 72 minutes later and reverted. Find by reading the selection for that diff why the class was left out (the test reaches hooks.py through the hook subprocess, not an import) and close that hole for tests that run the hook or the CLI as a subprocess. Reading 2 (ruled out): run the full suite in every train; it is the 40-minute cost the affected gate exists to avoid. Reading 3 (possible, to rule out first): the class was selected and served green from the cache; the builder checks this before building.
## Assumptions (confidence)
## Acceptance criteria
- [x] for the diff of merge b58282bb5 the affected selection includes test_sampo_spelling, with the cause of the 2026-11-13 miss stated in the brief's log (selection or cache), and the count of selected modules for that diff before and after is reported — verify with `python3 plugin/tests/run.py test_affected_subprocess`
## Non-goals
No full suite in every train; no fixed list that copies test names; the post-merge verify is unchanged.
## Approach (options → choice → why)
1) use what exists: the affected selection (sampo check --affected; test_affected_rules, test_affected_symbols, test_affected_hubs) already has hub rules for files many tests reach indirectly; reproduce the selection for the diff of b58282bb5 (git diff b58282bb5^1 b58282bb5), see whether test_sampo_spelling is in it, and add the missing reach (a test that runs hooks/hook or bin/sampo as a subprocess is affected by the hook and CLI modules) as a rule with a test on that exact diff. Likely outcome: the class is selected for that diff; fails if: the cause was a cached green, then fix the cache key instead. 2) always add a fixed list of cross-cutting modules to every gate. Likely outcome: this case is caught; fails if: the next cross-cutting test is not on the list. 3) the train runs the full suite when hooks.py changes. Likely outcome: caught; fails if: hooks.py changes in most trains, so most trains pay 40 minutes. 4) do less: only record the miss in the lessons. Likely outcome: nothing changes; fails if: it recurs, which a revert shows it does. Choice 1 (80%): it finds the real cause first and uses the selection's own rule mechanism.
## Risks and rollback
Risk: the new reach selects many more modules for every hooks.py change and slows gates; measure the module count for the T-4511 diff before and after and report it. Rollback: revert the commit.
## Execution prompt
## Steps
1. [x] reproduce: compute the affected selection for git diff b58282bb5^1 b58282bb5 and log whether test_sampo_spelling is in it and why not; failing test plugin/tests/test_affected_subprocess.py on that diff's file list
2. [x] the fix at the cause found (selection reach or cache key), counts before and after, map entry in the docs/map shard
## Resume here
## Docs impact
docs/map/ops-1.md ("Affected by the cache" line)
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_affected_subprocess` → ✗ exit 1 · Ran 3 tests in 3.7s (1 jobs, 8 at a time; slowest: AffectedSubprocess 1s; cpu 1.6 s) / FAILED (1 classes: test_affected_subprocess.AffectedSubprocess) [ran] [tree eb65f5d5f0c2] [world c30dcdb9a4] (2026-11-13T14:42:06Z)
- (step 2) `python3 plugin/tests/run.py test_affected_subprocess` → exit 0 · Ran 0 tests in 2.7s (0 jobs, 8 at a time; slowest: ; cpu 1.4 s); 3 more green in the cache / OK [ran] [tree 3274db59210f] [world c30dcdb9a4] (2026-11-13T14:45:57Z)
- (audit intent) `read the builder's report for commit ff71f067b: the cause was reproduced before the fix` → the 2026-11-13 miss was the selection, not a cached green: ran_tests dropped a class record with no function keys as old-format, and test_sampo_spelling.Spelling runs the hook in a child the recorder cannot follow, so its record has the files and '*' but no function. A record holding '*' now counts; one with neither still adds nothing [tree cd4641654021] (2026-11-13T14:48:32Z)
- (audit edge) `asked about a record with neither a function key nor '*', a missing cache, and a broad change` → the T-3711 guard stands for the first; no cache returns nothing as before; a broad change selects about 30 more classes. Six classes with neither key still add nothing and are captured [tree cd4641654021] (2026-11-13T14:48:33Z)
- (audit adversary) `asked how far the evidence goes` → for the files of merge b58282bb5 the selection goes from 303 to 319 test modules and includes test_sampo_spelling, measured with the real run cache; the committed test uses records shaped from the observed one, not the real cache. The builder ran test_affected_subprocess, test_affected_rules, test_affected_symbols, test_affected_hubs, test_suite_hygiene, test_selfcheck and the shape modules at ff71f067b: 380 tests run, 226 more green in the cache, OK [tree cd4641654021] (2026-11-13T14:48:33Z)
- (ac 1) `python3 plugin/tests/run.py test_affected_subprocess` → exit 0 · Ran 3 tests in 8.0s (1 jobs, 8 at a time; slowest: AffectedSubprocess 1s; cpu 4.3 s) / OK [ran] [tree 215220be765f] [world c30dcdb9a4] (2026-11-14T02:42:52Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip ff71f067b)` → as recorded before the merge, after lane tip ff71f067b [tree 215220be765f] (2026-11-14T02:42:52Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip ff71f067b)` → as recorded before the merge, after lane tip ff71f067b [tree 215220be765f] (2026-11-14T02:42:52Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip ff71f067b)` → as recorded before the merge, after lane tip ff71f067b [tree 215220be765f] (2026-11-14T02:42:52Z)
## Log
- 2026-11-13T08:34:23Z created
- 2026-11-13T14:38:19Z planned: it has criteria and steps
- 2026-11-13T14:38:24Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4554.builder.md
- 2026-11-13T14:38:43Z focused
- 2026-11-13T14:38:43Z predicted from its closes: 40 min, 1 attempt(s)
- 2026-11-13T15:56:34Z merged worktree-agent-a72f695274233c315 in merge train
- 2026-11-13T16:01:16Z verified: the full suite is green on 686e4ba10, which contains 686e4ba10
- 2026-11-14T01:09:36Z land --merged: left active: no close fields on its brief (its builder's report had no CHANGELOG line)
- 2026-11-14T02:43:18Z done
- 2026-11-14T02:43:26Z committed c1a1986a5 (1 file)
- 2026-11-14T02:43:31Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a72f695274233c315
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3544 [PERFORMANCE M, done, 3 steps] Merge trains test only what changed: the gate runs the tests affected by the batch's merged changes (plus the rule tests), the full…
- T-3757 [FIX M, done, 4 steps] Performance stays fixed: a CPU regression gate on every merge. The user asked why CPU is… — lesson: A fix that cuts a cost stays fixed only…
- T-3770 [PERFORMANCE M, done, 2 steps] Merge trains spend most of their time re-running tests: the 2026-11-07 16:02 train took… — lesson: When a later change makes an ear…
- decision 2026-11-06: Post-merge suite paused for the serial landing run: its auto-revert reverted T-3410 (0cad059e5, a MASTER.md bullet) on load-only failures (CheckSkip…
## Close fields
CHANGELOG: The affected selection now also picks tests whose run record holds the whole tree and no function (the hook or CLI run in a child the recorder can't follow), so the train's gate selects test_sampo_spelling for a hooks.py change like T-4511's (T-4554).
TITLE: ran_tests counts a class run in an unfollowed child, so the train gate selects test_sampo_spelling (T-4554)
LESSON: A filter that drops "old-format" records must be checked against new records that look the same; a test whose code runs in a child the recorder can't follow leaves no function keys, and only a replay of the missed diff shows the filter dropping it.
NUMBERS: test modules `ran_tests` selects for merge b58282bb5: 303 → 319, with test_sampo_spelling included (the real run cache, probe script)
DOCS: docs/map/ops-1.md ("Affected by the cache" line)
WHY-NOT-CAUGHT: none: nothing replayed a past merge's diff against the cache's selection, and the T-3711 test only covered records with no `*`.
## Measurements
test modules `ran_tests` selects for merge b58282bb5: 303 → 319, with test_sampo_spelling included (the real run cache, probe script)
## Why not caught
none: nothing replayed a past merge's diff against the cache's selection, and the T-3711 test only covered records with no `*`.
## Lessons
- A filter that drops "old-format" records must be checked against new records that look the same; a test whose code runs in a child the recorder can't follow leaves no function keys, and only a replay of the missed diff shows the filter dropping it.
## Plan gaps
- failed first: step 1 reproduce: compute the affected selection for git diff b58282bb5^1 b58282bb5 and log whether test_s…
## Files touched
- .fm-scratch/probe.py
- .fm-scratch/probe2.py
- .fm-scratch/probe3.py
- .fm-scratch/probe4.py
- .fm-scratch/probe5.py
- plugin/tests/test_affected_subprocess.py
- plugin/lib/sampo/map.py
- docs/map/ops-1.md
