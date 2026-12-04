---
id: T-3940
type: FIX
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-08T16:48:05Z
updated: 2026-11-09T10:03:05Z
builder_model: haiku
base: ba0d43dec7c686cf1743798c39f288a174b24a56
base_tree: 5c36e2e359fd83ebd66b4be2fa170da15b142de4
predict_minutes: 18
predict_attempts: 1
plan0_at: 2026-11-08T17:06:29Z
plan0_scope: []
builder_returned: 2026-11-08T17:09:29Z
lane_stop: merged 2026-11-08T18:11:06Z
lane_verified: 9f7f14899e55aebbaff4b05616d5ce4a5d3949e9
inferred_deps: [T-3929]
inferred_why: T-3929: named in its request
group: task close diffs judged against lane
verified: strong
unproven: [meaning]
---
# Sampo task prove ignores a task's lane: before the merge it runs on the main checkout…
## Raw request
> sampo task prove ignores a task's lane: before the merge it runs on the main checkout (cli.py ~2665: smap.changed(p.root, base) and the green run use p.root), finds 0 test files and says 'passes without the change too' (T-3929, 2026-11-08); builders can't run it in the lane either, so every FIX lands unproven and joins the hand-close backlog. When the task's lane worktree exists and its branch isn't merged, prove reads the changed tests from the lane and runs green there
## Interpretation
Reading A (chosen): prove's 'current tree' becomes the lane worktree while the change lives only there (b.meta lane exists, branch not an ancestor of HEAD). Reading B: the land runs prove itself at merge. Rejected for now: the land would need each task's test command; A lets the session prove before landing, which also catches a bad test before the train.
## Assumptions (confidence)
## Acceptance criteria
- [x] for a task whose lane worktree exists and whose branch isn't merged, sampo task prove takes the changed test files from the lane and runs the green side in the lane (red still on the start tree plus those tests); a merged or laneless task proves as today — verify with `python3 plugin/tests/run.py test_prove_lane`
## Non-goals
## Approach (options → choice → why)
1. Do less: refuse prove with a clear message while the lane is unmerged. Fails if: FIXes still land unproven. Likely outcome: honest but the backlog stays. 2. Chosen: in the prove command (cli.py ~2645-2715) pick root = lane path when the lane exists and git merge-base --is-ancestor lane_branch HEAD fails; smap.changed and the green run use that root. Fails if: a lane with uncommitted work proves code not in its commit: use the lane's committed HEAD only (refuse a dirty lane). Likely outcome: about 10 lines plus one test class. 3. Use what exists: lanes.py already resolves b.meta lane/lane_branch for race and merge; reuse that lookup. Likely outcome: no new helper. Choice 2 (85%): small, grounded.
## Risks and rollback
## Execution prompt
## Steps
1. [x] red: plugin/tests/test_prove_lane.py: a task with an unmerged lane holding a new test proves red→green; a merged lane proves from the main tree
2. [x] fix in cli.py's prove: root from the lane when unmerged, refuse a dirty lane
3. [x] nice -n 10 python3 plugin/tests/run.py test_prove_lane test_prove_steer test_hunks test_verify_strength, then commit
## Resume here
## Docs impact
none: internal behaviour fix; the verb's usage text is unchanged
## Verification evidence
- (audit self) `read e516c944f's diff of task_prove: root moves to the lane only when merge-base --is-ancestor returns exactly 1 (unmerged), a dirty lane is refused, bad refs (128) and missing dirs fall back to p.root; test_prove_lane covers unmerged red→green, dirty refusal, merged fallback; 39 tests OK in the lane` → pass: a squash-merged lane still proves in the lane (harmless: same change); lane tree id is what evidence records [tree cb2ac1283a5c] (2026-11-08T17:10:35Z)
- `python3 plugin/tests/run.py test_prove_lane` → ✗ exit 1 · Ran 3 tests in 13.7s (1 jobs, 16 at a time; slowest: ProveLane 1s; cpu 4.5 s) / FAILED (1 classes: test_prove_lane.ProveLane) (start tree + this task's tests) [ran] [tree 8043ebc781c3] [world 3c28630d6b] (2026-11-09T09:55:02Z)
- `python3 plugin/tests/run.py test_prove_lane` → exit 0 · Ran 3 tests in 12.6s (1 jobs, 16 at a time; slowest: ProveLane 1s; cpu 3.3 s) / OK [ran] [tree 8043ebc781c3] [world 3c28630d6b] (2026-11-09T09:55:02Z)
- (ac 1) `python3 plugin/tests/run.py test_prove_lane` → exit 0 · Ran 0 tests in 0.9s (0 jobs, 16 at a time; slowest: ; cpu 0.7 s); 3 more green in the cache / OK [ran] [tree 654a6faa20fb] [world 3c28630d6b] (2026-11-09T10:02:50Z)
- (step 1) `python3 plugin/tests/run.py test_prove_lane` → exit 0 · Ran 0 tests in 0.9s (0 jobs, 16 at a time; slowest: ; cpu 0.7 s); 3 more green in the cache / OK [ran] [tree 654a6faa20fb] [world 3c28630d6b] (2026-11-09T10:02:50Z)
- (step 2) `python3 plugin/tests/run.py test_prove_lane` → exit 0 · Ran 0 tests in 0.9s (0 jobs, 16 at a time; slowest: ; cpu 0.7 s); 3 more green in the cache / OK [ran] [tree 654a6faa20fb] [world 3c28630d6b] (2026-11-09T10:02:50Z)
- (step 3) `python3 plugin/tests/run.py test_prove_lane` → exit 0 · Ran 0 tests in 0.9s (0 jobs, 16 at a time; slowest: ; cpu 0.7 s); 3 more green in the cache / OK [ran] [tree 654a6faa20fb] [world 3c28630d6b] (2026-11-09T10:02:50Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip e516c944f)` → as recorded before the merge, after lane tip e516c944f [tree 654a6faa20fb] (2026-11-09T10:02:50Z)
## Log
- 2026-11-08T16:48:05Z created
- 2026-11-08T16:48:21Z planned: it has criteria and steps
- 2026-11-08T16:48:22Z set priority=urgent
- 2026-11-08T17:06:18Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3940.builder.md
- 2026-11-08T17:06:29Z focused
- 2026-11-08T17:06:29Z predicted from its closes: 18 min, 1 attempt(s)
- 2026-11-08T17:09:29Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-08T18:11:06Z merged worktree-agent-aa4692fdd2929f69b in merge train
- 2026-11-08T18:12:23Z verified: the full suite is green on 525e41615, which contains 9f7f14899
- 2026-11-08T20:52:07Z land: close refused: T-3940 not finished, nothing ran:; no red→green proof: sampo task prove T-3940 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-3940 --run "<test cmd>", both times), or say why there is none (sampo task set T-3940 --section "Regression test" --text "none: <why>"); its lane is kept @ a893b5097c8e e516c944f
- 2026-11-09T02:57:41Z land: close refused: T-3940 not finished, nothing ran:; no red→green proof: sampo task prove T-3940 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-3940 --run "<test cmd>", both times), or say why there is none (sampo task set T-3940 --section "Regression test" --text "none: <why>"); its lane is kept @ a893b5097c8e e516c944f
- 2026-11-09T09:30:56Z land: close refused: T-3940 not finished, nothing ran:; no red→green proof: sampo task prove T-3940 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-3940 --run "<test cmd>", both times), or say why there is none (sampo task set T-3940 --section "Regression test" --text "none: <why>"); its lane is kept @ a893b5097c8e e516c944f
- 2026-11-09T10:02:59Z done
- 2026-11-09T10:03:02Z committed 8c31ea490 (1 file)
- 2026-11-09T10:03:05Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-aa4692fdd2929f69b
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3726 [FIX S, done, 1 steps] Restore the 37 files a reboot left empty in the main checkout (Sampo's cli.py, core.py, the live page, tests: everything the last train mer…
- T-3696 [PERFORMANCE S, active, 4 steps] Sampo check --affected in a lane diffs from the task's start commit (cli.affected:…
- T-3537 [FIX M, done, 3 steps] The Ward refused merging the build branch into a lane from inside that lane 5 times… — lesson: An exemption that trusts where a git command…
- decision 2026-11-08: [costly] Parked T-3926 at a one-way, ambiguous step: implement sampo safe / safe off (cli verb reusing serve.panic_stop and c.set_panic; land/train …
- similar finished tasks took 1–3 steps
## Close fields
CHANGELOG: `sampo task prove` reads the changed tests from the task's unmerged lane and runs the green side there, refusing a lane with uncommitted work, so builders' FIXes no longer land unproven (T-3940).
TITLE: prove runs in the task's unmerged lane (T-3940)
LESSON: a command that tests "the current tree" must ask where the change lives, since a task's change may be only in its lane's branch.
NUMBERS: none: no metric moves
DOCS: none: internal behaviour fix; the verb's usage text is unchanged
## Measurements
none: no metric moves
## Lessons
- a command that tests "the current tree" must ask where the change lives, since a task's change may be only in its lane's branch.
## Files touched
- plugin/tests/test_prove_lane.py
- plugin/lib/sampo/cli.py
