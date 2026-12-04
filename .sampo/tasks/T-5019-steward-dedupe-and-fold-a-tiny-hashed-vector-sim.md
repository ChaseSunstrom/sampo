---
id: T-5019
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-18T20:59:45Z
updated: 2026-11-29T20:50:12Z
builder_model: haiku
base: 91d6c91699e50cc4dc1a9b07e3f2feea4774b8a8
base_tree: 0ab6f6078ba0d104f4f3b22bacfc5291b4bbeabd
predict_minutes: 63
predict_attempts: 1
plan0_at: 2026-11-18T22:14:49Z
plan0_scope: []
reviewed_tip: 7ac496c163d2f6b89b55f0b298d9dd04322f9b98
lane_stop_tip: a4fbc908ffeedc79131b5eaef40a193a3b0d1c89
recoveries: [red_after_merge@2026-11-21T21:34:48Z]
lane_stop: merged 2026-11-22T08:00:18Z
review_tree: 0c0479b38607
accepted_at: 1795321723.4
verified: strong
unproven: [docs]
---
# Steward dedupe and fold: a tiny hashed-vector similarity to find duplicate and foldable tasks (slice of T-4315)
## Raw request
> Steward dedupe and fold: a tiny hashed-vector similarity to find duplicate and foldable tasks (slice of T-4315)
## Interpretation
Reading 1 (chosen): a pure-Python hashed word and bigram TF-IDF cosine over open task title and criteria text finding duplicate and fold candidates, as steward_dup.run for sampo steward dup. Reading 2 (ruled out): reusing playbooks.similar shingle Jaccard, because it works on playbook files, not tasks, and wants no training.
## Assumptions (confidence)
## Acceptance criteria
- [x] sampo steward dup lists open task pairs that are duplicates or foldable, from title+criteria text, no training needed — verify with `python3 plugin/tests/run.py test_steward_dup`
## Non-goals
## Approach (options → choice → why)
1) use what exists: playbooks.similar; likely outcome: file-oriented, awkward for tasks. 2) do less: exact title match; fails if: reworded duplicates slip through. 3) hashed TF-IDF cosine with two thresholds (duplicate, fold); fails if: long boilerplate dominates, mitigated by IDF. Choice 3 (85%): simple, millisecond, no training.
## Risks and rollback
## Execution prompt
## Steps
1. [x] plugin/lib/sampo/steward_dup.py: hashed word and bigram TF-IDF cosine over open tasks, thresholds for duplicate vs fold, run(p, args) returning rows; pure Python, bounded
2. [x] plugin/tests/test_steward_dup.py: planted duplicate and near pairs found, unrelated not, empty project fine, ms bound
## Resume here
## Docs impact
MASTER.md fmsteward_dup bullet; docs/map/files-lib-4.md fmsteward_dup entry
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_steward_dup` → ✗ exit 1 · Ran 19 tests in 8.7s (1 jobs, 8 at a time; slowest: Dup 2s; cpu 5.5 s) / FAILED (1 classes: test_steward_dup.Dup) [ran] [tree 655c2bbf6b45] [world c30dcdb9a4] (2026-11-18T22:17:03Z)
- (ac 1) `python3 plugin/tests/run.py test_steward_dup` → exit 0 · Ran 19 tests in 14.1s (1 jobs, 8 at a time; slowest: Dup 2s; cpu 6.5 s) / OK [ran] [tree c29d59be553a] [world c30dcdb9a4] (2026-11-18T22:17:32Z)
- (step 2) `python3 plugin/tests/run.py test_steward_dup` → exit 0 · Ran 19 tests in 14.1s (1 jobs, 8 at a time; slowest: Dup 2s; cpu 6.5 s) / OK [ran] [tree c29d59be553a] [world c30dcdb9a4] (2026-11-18T22:17:32Z)
- (step 1) `python3 plugin/tests/run.py test_steward_dup` → exit 0 · Ran 0 tests in 3.5s (0 jobs, 8 at a time; slowest: ; cpu 2.4 s); 19 more green in the cache / OK [ran] [tree 46a327eba48e] [world c30dcdb9a4] (2026-11-18T22:18:02Z)
- (step 2) `python3 plugin/tests/run.py test_steward_dup` → exit 0 · Ran 0 tests in 4.4s (0 jobs, 8 at a time; slowest: ; cpu 2.5 s); 19 more green in the cache / OK [ran] [tree 46a327eba48e] [world c30dcdb9a4] (2026-11-18T22:18:10Z)
- (step 2) `python3 plugin/tests/run.py test_steward_dup` → exit 0 · Ran 27 tests in 13.0s (1 jobs, 8 at a time; slowest: Dup 1s; cpu 6.1 s) / OK [ran] [tree 6b019eb4d412] [world c30dcdb9a4] (2026-11-18T23:04:30Z)
- (step 1) `python3 plugin/tests/run.py test_steward_dup` → exit 0 · Ran 0 tests in 2.5s (0 jobs, 8 at a time; slowest: ; cpu 1.7 s); 27 more green in the cache / OK [ran] [tree 6b019eb4d412] [world c30dcdb9a4] (2026-11-18T23:07:41Z)
- (audit intent) `fm-reviewer 2026-11-19: Read the criterion, steward_dup.py, cli.py registration and test_steward_dup.py; checked c.OPEN, strip_verify, load_briefs, Brief.acceptance, cli.out and UsageError exist in the lane.` → Met: `sampo steward dup` lists open-task duplicate and fold pairs from title and criteria with no training, and test_steward_dup covers planted duplicate, fold, unrelated, empty, dependency and bound cases (27 tests green per the task log). [tree 6b019eb4d412] (2026-11-19T12:54:36Z)
- (audit edge) `fm-reviewer 2026-11-19: Walked find/vectors/similar/run for empty, one-task, untitled, huge-criterion, many-criteria, bad-threshold and corrupt-state inputs.` → Handled well (clips, deadline, MAX_POST, validated flags, no-rows cases); only small nits remain: a swallowed load error reads as a clean result, and a task with very many criteria is tokenized in full before the token clip. [tree 6b019eb4d412] (2026-11-19T12:54:36Z)
- (audit adversary) `fm-reviewer 2026-11-19: Looked for writes, shell or model calls, path or secret reads, and what the printed output carries.` → Read-only and pure Python with no subprocess or model call; it prints only the project's own task titles and ids, so no leak or guard bypass found. [tree 6b019eb4d412] (2026-11-19T12:54:36Z)
- (audit operator) `fm-reviewer 2026-11-19: Costed one run: up to 1500 tasks times about 800 grams plus the pairing under a 3 s budget; checked it is a manual verb and on no hook path.` → Not on a hot path and used by hand, bounded to about 3 s for pairing plus a vector build that is outside the deadline; the 400-task test bound is 2 s, so no usage burn. [tree 6b019eb4d412] (2026-11-19T12:54:36Z)
- (audit intent) `the lane's own changed lines (git diff -U0 | git patch-id --stable) are unchanged by today's trunk merge, so the build-time fm-reviewer intent pass covers it: Read the criterion, steward_dup.py, cli.py registration and test_steward_dup.py; checked c.OPEN, strip_verify, load_briefs, Brief.acceptance,` → Met: `sampo steward dup` lists open-task duplicate and fold pairs from title and criteria with no training, and test_steward_dup covers planted duplicate, fold, unrelated, empty, dependency and bound cases (27 tests green per the task log). [tree 014e8209b4c3] (2026-11-19T16:53:28Z)
- (audit adversary) `the lane's own changed lines (git diff -U0 | git patch-id --stable) are unchanged by today's trunk merge, so the build-time fm-reviewer adversary pass covers it: Looked for writes, shell or model calls, path or secret reads, and what the printed output carries.` → Read-only and pure Python with no subprocess or model call; it prints only the project's own task titles and ids, so no leak or guard bypass found. [tree 014e8209b4c3] (2026-11-19T16:53:28Z)
- (audit edge) `the lane's own changed lines (git diff -U0 | git patch-id --stable) are unchanged by today's trunk merge, so the build-time fm-reviewer edge pass covers it: Walked find/vectors/similar/run for empty, one-task, untitled, huge-criterion, many-criteria, bad-threshold and corrupt-state inputs.` → Handled well (clips, deadline, MAX_POST, validated flags, no-rows cases); only small nits remain: a swallowed load error reads as a clean result, and a task with very many criteria is tokenized in full before the token clip. [tree 014e8209b4c3] (2026-11-19T16:53:28Z)
- (audit operator) `the lane's own changed lines (git diff -U0 | git patch-id --stable) are unchanged by today's trunk merge, so the build-time fm-reviewer operator pass covers it: Costed one run: up to 1500 tasks times about 800 grams plus the pairing under a 3 s budget; checked it is a manual verb and on no hook path` → Not on a hot path and used by hand, bounded to about 3 s for pairing plus a vector build that is outside the deadline; the 400-task test bound is 2 s, so no usage burn. [tree 014e8209b4c3] (2026-11-19T16:53:28Z)
- (audit maintainer) `the lane's own changed lines (git diff -U0 | git patch-id --stable) are unchanged by today's trunk merge, so the build-time fm-reviewer maintainer pass covers it: Checked which tests fail without each behaviour. Computed the deadline test by hand (n=50, cap=17, all shared buckets dropped). Searched` → Changes needed. The deadline test is vacuous, and nothing tests MAX_TASKS, the token clip in find, or the limit error path. The 2.0 s ceiling is not scaled with helpers.cpu_scale. c.strip_verify is duplicated by _VERIFY, and a third stemmer is added where recall.stem and ideas._stem exist. Redundant [tree 014e8209b4c3] (2026-11-19T16:53:28Z)
- (ac 1) `python3 plugin/tests/run.py test_steward_dup` → exit 0 · Ran 27 tests in 22.3s (1 jobs, 16 at a time; slowest: Dup 2s; cpu 11.5 s) / OK [ran] [tree b6980e5937a1] [world c30dcdb9a4] (2026-11-21T21:36:56Z)
- (audit intent) `fm-reviewer (Sonnet) reviewed the merge's net change (merge^1..merge) on trunk foreman/build on 2026-11-21, five lenses, after a recovery builder redid the lane` → approve with nits: LOWs: corrupt store reads as no duplicates (steward_dup.py:196), tokenizing before the clip and an uncapped pair accumulator (:78, :116), a third stemmer (:40) [tree c24ff3b0c7e3] (2026-11-22T03:18:02Z)
- (audit adversary) `fm-reviewer (Sonnet) reviewed the merge's net change (merge^1..merge) on trunk foreman/build on 2026-11-21, five lenses, after a recovery builder redid the lane` → approve with nits: LOWs: corrupt store reads as no duplicates (steward_dup.py:196), tokenizing before the clip and an uncapped pair accumulator (:78, :116), a third stemmer (:40) [tree c24ff3b0c7e3] (2026-11-22T03:18:02Z)
- (audit edge) `fm-reviewer (Sonnet) reviewed the merge's net change (merge^1..merge) on trunk foreman/build on 2026-11-21, five lenses, after a recovery builder redid the lane` → approve with nits: LOWs: corrupt store reads as no duplicates (steward_dup.py:196), tokenizing before the clip and an uncapped pair accumulator (:78, :116), a third stemmer (:40) [tree c24ff3b0c7e3] (2026-11-22T03:18:02Z)
- (audit operator) `fm-reviewer (Sonnet) reviewed the merge's net change (merge^1..merge) on trunk foreman/build on 2026-11-21, five lenses, after a recovery builder redid the lane` → approve with nits: LOWs: corrupt store reads as no duplicates (steward_dup.py:196), tokenizing before the clip and an uncapped pair accumulator (:78, :116), a third stemmer (:40) [tree c24ff3b0c7e3] (2026-11-22T03:18:03Z)
- (audit maintainer) `fm-reviewer (Sonnet) reviewed the merge's net change (merge^1..merge) on trunk foreman/build on 2026-11-21, five lenses, after a recovery builder redid the lane` → approve with nits: LOWs: corrupt store reads as no duplicates (steward_dup.py:196), tokenizing before the clip and an uncapped pair accumulator (:78, :116), a third stemmer (:40) [tree c24ff3b0c7e3] (2026-11-22T03:18:03Z)
- (audit intent) `sampo:fm-reviewer a7bcaffc5db879e40` → approve with nits, 1 finding [tree 0c0479b38607] (2026-11-22T04:08:05Z)
- (audit adversary) `sampo:fm-reviewer a7bcaffc5db879e40` → approve with nits, 0 findings [tree 0c0479b38607] (2026-11-22T04:08:05Z)
- (audit operator) `sampo:fm-reviewer a7bcaffc5db879e40` → approve with nits, 0 findings [tree 0c0479b38607] (2026-11-22T04:08:05Z)
- (audit intent) `fm-reviewer (Sonnet) read the task's own hunks of the merged diff on 2026-11-21, read-only; findings spot-read by the lead` → approve with nits: MEDIUM fold direction is symmetric cosine shown as newer into older (steward_dup.py:231) [tree 8d6088ac117c] (2026-11-22T04:09:52Z)
- (audit adversary) `fm-reviewer (Sonnet) read the task's own hunks of the merged diff on 2026-11-21, read-only; findings spot-read by the lead` → approve: titles are sanitised; nothing from task text reaches a shell, path or prompt [tree 8d6088ac117c] (2026-11-22T04:09:52Z)
- (audit edge) `fm-reviewer (Sonnet) read the task's own hunks of the merged diff on 2026-11-21, read-only; findings spot-read by the lead` → → changes needed: MEDIUM corrupt or unreadable briefs print 'no duplicate or foldable open tasks' instead of a warning (steward_dup.py:257) [tree 8d6088ac117c] (2026-11-22T04:09:53Z)
- (audit operator) `fm-reviewer (Sonnet) read the task's own hunks of the merged diff on 2026-11-21, read-only; findings spot-read by the lead` → approve: on-demand and bounded; docs and file map updated [tree 8d6088ac117c] (2026-11-22T04:09:53Z)
- (audit maintainer) `fm-reviewer (Sonnet) read the task's own hunks of the merged diff on 2026-11-21, read-only; findings spot-read by the lead` → approve with nits: a wall-clock test, a throwaway list in cmd_dup, an epsilon at --dup 1 [tree 8d6088ac117c] (2026-11-22T04:09:54Z)
- (ac 1) `cd ~/.claude/foreman/.claude/worktrees/agent-a97a80aa2ee2fda16 && nice -n 10 timeout 400 python3 plugin/tests/run.py test_steward_dup 2>&1 | grep -E '^(FAIL|ERROR|Ran|OK|FAILED)|AssertionError' | head -30` → ✗ exit 1 · Ran 31 tests in 36.4s (1 jobs, 16 at a time; slowest: Dup 2s; cpu 4.1 s; waited 23 s of 36 s wall for a slot (63%), 23 s summed over jobs) / FAILED (1 classes: test_steward_dup.Dup) [ran] [tree e5b3098f01e3] [world c30dcdb9a4] (2026-11-22T04:16:17Z)
- (ac 1) `cd ~/.claude/foreman/.claude/worktrees/agent-a97a80aa2ee2fda16 && nice -n 10 timeout 400 python3 plugin/tests/run.py test_steward_dup 2>&1 | grep -E '^(FAIL|ERROR|Ran|OK|FAILED)|AssertionError|Error' | head -30` → exit 0 · Ran 31 tests in 37.3s (1 jobs, 16 at a time; slowest: Dup 2s; cpu 8.0 s) / OK [ran] [tree b5736b2d9250] [world c30dcdb9a4] (2026-11-22T04:17:40Z)
- (audit intent) `fm-reviewer (Sonnet) read the review-fix commit on the kept lane against the original findings on 2026-11-21, read-only` → approve: unreadable briefs counted and printed; CorruptState propagates [tree af1b7de252a3] (2026-11-22T04:28:41Z)
- (audit adversary) `fm-reviewer (Sonnet) read the review-fix commit on the kept lane against the original findings on 2026-11-21, read-only` → approve [tree af1b7de252a3] (2026-11-22T04:28:42Z)
- (audit edge) `fm-reviewer (Sonnet) read the review-fix commit on the kept lane against the original findings on 2026-11-21, read-only` → approve with nits: LOW --fold 1 floors on the unrounded score [tree af1b7de252a3] (2026-11-22T04:28:42Z)
- (audit operator) `fm-reviewer (Sonnet) read the review-fix commit on the kept lane against the original findings on 2026-11-21, read-only` → approve [tree af1b7de252a3] (2026-11-22T04:28:42Z)
- (audit maintainer) `fm-reviewer (Sonnet) read the review-fix commit on the kept lane against the original findings on 2026-11-21, read-only` → approve with nits: LOW the containment docstring overstates a subset's score [tree af1b7de252a3] (2026-11-22T04:28:42Z)
- (ac 1) `python3 plugin/tests/run.py test_steward_dup` → exit 0 · Ran 31 tests in 16.3s (1 jobs, 16 at a time; slowest: Dup 1s; cpu 7.6 s) / OK [ran] [tree 02d3651ea22d] [world c30dcdb9a4] (2026-11-22T08:40:59Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7ac496c16)` → as recorded before the merge, after lane tip 7ac496c16 [tree 02d3651ea22d] (2026-11-22T08:40:59Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7ac496c16)` → as recorded before the merge, after lane tip 7ac496c16 [tree 02d3651ea22d] (2026-11-22T08:40:59Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7ac496c16)` → as recorded before the merge, after lane tip 7ac496c16 [tree 02d3651ea22d] (2026-11-22T08:40:59Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7ac496c16)` → as recorded before the merge, after lane tip 7ac496c16 [tree 02d3651ea22d] (2026-11-22T08:40:59Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7ac496c16)` → as recorded before the merge, after lane tip 7ac496c16 [tree 02d3651ea22d] (2026-11-22T08:40:59Z)
## Log
- 2026-11-18T20:59:45Z created
- 2026-11-18T21:00:21Z criterion 1 verify: `placeholder` → `python3 plugin/tests/run.py test_steward_dup`
- 2026-11-18T22:14:35Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5019.builder.md
- 2026-11-18T22:14:49Z focused
- 2026-11-18T22:14:49Z predicted from its closes: 63 min, 1 attempt(s)
- 2026-11-18T22:49:21Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-19T12:54:34Z review nit (LOW) plugin/lib/sampo/steward_dup.py:254: run() catches OSError/ValueError/CorruptState from load_briefs and returns [], and load_briefs is called with errors=None (so unreadable briefs are skipped silently). cmd_dup then prints 'no duplicate or foldable open tasks', which falsely reassures when the tasks could not be read. Fix: Pass errors=[] to c.load_briefs, put the count of unreadable briefs into info, and have cmd_dup print a note such as 'N task file(s) could not be read'; let CorruptState surface as a one-line message instead of an empty result.
- 2026-11-19T12:54:34Z review nit (LOW) plugin/lib/sampo/steward_dup.py:125: text_of clips each criterion to MAX_CLIP but not the number of criteria, and counts() tokenizes the whole text before applying [:MAX_TOKENS] (line 136). A task with thousands of criteria is fully regexed and tokenized, and vectors() has no deadline, so BUDGET_S does not bound this phase. Fix: Stop appending parts once the joined text passes about MAX_TOKENS*12 characters, or tokenize incrementally and break at MAX_TOKENS.
- 2026-11-19T12:54:34Z review nit (LOW) plugin/lib/sampo/steward_dup.py:190: The accumulator acc grows with every co-bucketed pair, with at most 200 ids per bucket and a deadline checked only between buckets. An adversarial or very homogeneous backlog could build a very large dict within the 3 s budget (memory, not time). Fix: Cap len(acc) (for example stop at 2 million pairs and set timed_out), or skip pairs whose two tasks were already seen in more than N buckets.
- 2026-11-19T12:54:35Z review nit (LOW) plugin/lib/sampo/cli.py:9934: This registers the `steward` verb with choices=['dup'] while sibling tasks T-5012 and T-5015 (steward core, stall watch) are active in other lanes and will want the same verb; a merge conflict or a double registration is likely. The docs note says a test pins one registration, but that only catches it after the merge. Fix: Coordinate with the sibling lanes: land one `steward` registration with a dispatcher and have each slice add its action to choices. Expect a manual cli.py merge.
- 2026-11-19T12:54:35Z review nit (LOW) docs/map/files-lib-4.md:21: The map entry says the real run's top fold rows were all same-template auto-captured tasks. That is a known false-positive class (shared template text still pairs tasks at 0.45 or above on this project), but no test or note targets it. Fix: Add a template-aware test or a tracked follow-up task, or raise FOLD for tasks whose text is mostly shared boilerplate.
- 2026-11-19T16:53:29Z check started on a4fbc908f (pid 1029696, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-5019.log)
- 2026-11-19T16:53:29Z shape queued: 3 lanes' repo-shape modules run at once in this project (T-4947); they start when one ends
- 2026-11-19T17:18:13Z repo-shape modules green on a4fbc908f: the check runs the rest without the classes
- 2026-11-19T17:18:13Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-21T21:22:32Z land: parked: takes docs/map/files-lib-4.md (91221 bytes) over its 90000-byte cap with the lanes merged before it: move its map line to a docs/map file with room (sampo selfcheck names them)
- 2026-11-21T21:34:48Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/wf_05dc49f2-a01-25 removed, work kept on worktree-wf_05dc49f2-a01-25 — recovery 1 of 2: red after merge
- 2026-11-21T21:34:50Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5019.builder.md
- 2026-11-21T21:36:11Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a97a80aa2ee2fda16: its start point is now this checkout's (was fdf50b3b0); work done in the other is not in this diff
- 2026-11-21T21:36:11Z focused
- 2026-11-22T02:28:17Z merged worktree-agent-a97a80aa2ee2fda16 in merge train
- 2026-11-22T08:00:18Z merged worktree-agent-a97a80aa2ee2fda16 in merge train
- 2026-11-22T08:41:05Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T08:41:36Z done
- 2026-11-22T08:41:36Z land: close commit pending
- 2026-11-22T08:41:54Z committed ae6c58acc (2 files)
- 2026-11-22T08:41:58Z land: close committed
- 2026-11-22T08:41:59Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a97a80aa2ee2fda16
- 2026-11-29T20:17:27Z not reverted for test_design_lint.Site, test_docs.PluginFiles, test_docs.Skills, test_kalevala_landed.Landed, test_map_room.MapRoom, test_panels_term.Look, test_panels_term.Width, test_readme_claims.ReadmeClaims, 4 left out: already fail on 6fe936842's first parent (trunk-red)
- 2026-11-29T20:50:12Z settled: test_docexamples.DocExamples pass on 97711ef67; the revert of 6fe936842 did not apply and none is needed (fixed forward)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5012 [FEATURE M, active, 2 steps] Steward core: a tiny CPU classifier for task type and tier that works on a new project at once (slice of T-4315)
- T-5015 [FEATURE M, active, 2 steps] Steward stall watch: a tiny detector over the event stream for stalled work (slice of T-4315)
- T-2869 [FEATURE M, done, 2 steps] Moonscale part 2: the funnel over candidates, cheapest first (exact then embedding dedupe through a new models.embed on the OpenAI embe…
- decision 2026-11-11: T-4229: 'that AI architecture' read as three earlier asks taken together (reasoning layer 11-04, tiny steward model 11-10, council and orchestrators…
- the similar finished task took 2 steps
## Close fields
CHANGELOG: `sampo.steward_dup` finds duplicate and foldable open tasks with a hashed word and bigram TF-IDF cosine over title and criteria, no training, bounded to milliseconds, and never pairs a task with its dependency (T-5019)
TITLE: Steward dedupe and fold: hashed TF-IDF similarity over open tasks (T-5019)
LESSON: A similarity finder needs a rule for pairs that look alike on purpose, such as a task and its dependency or shared boilerplate, or it will flag them as duplicates.
NUMBERS: none: a new read-only finder with no baseline; the test bounds 400 tasks to under 2 s.
DOCS: MASTER.md fmsteward_dup bullet; docs/map/files-lib-4.md fmsteward_dup entry
## Measurements
none: a new read-only finder with no baseline; the test bounds 400 tasks to under 2 s.
## Lessons
- A similarity finder needs a rule for pairs that look alike on purpose, such as a task and its dependency or shared boilerplate, or it will flag them as duplicates.
## Files touched
- plugin/lib/sampo/steward_dup.py
- plugin/tests/test_steward_dup.py
- plugin/lib/fmsteward_dup.py
- MASTER.md
- docs/map/files-lib-4.md
