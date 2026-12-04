---
id: T-3890
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-08T07:20:06Z
updated: 2026-11-08T20:49:36Z
base: ba0d43dec7c686cf1743798c39f288a174b24a56
base_tree: 5c36e2e359fd83ebd66b4be2fa170da15b142de4
predict_minutes: 8
predict_attempts: 1
plan0_at: 2026-11-08T07:20:31Z
plan0_scope: []
lane_stop: merged 2026-11-08T18:11:06Z
lane_verified: 1f2c9164647fddd660280691dff97d27a55a0890
verified: ok
unproven: [meaning, tui-unshot, typed]
---
# Ward: a lane worktree's .git is a file, so a project under /opt or /srv (a checkout…
## Raw request
> Ward: a lane worktree's .git is a file, so a project under /opt or /srv (a checkout whose lanes sit in .claude/worktrees) read as the system's folder and every lane edit was refused; the system-folder exemption checks that .git exists, not that it is a folder (fixed by hand on the JARVIS box as its T-0553, upstream it with its test)
## Interpretation
Reading 1 (chosen): a git checkout under /opt or /srv is exempt from the system-folder rule when its .git exists, file or folder, so a lane worktree there (its .git is a file pointing at the main repo) is a checkout too. Reading 2 (ruled out): exempt any path under a folder holding .claude/worktrees; looser than the rule needs, and a planted folder could claim it.
## Assumptions (confidence)
## Acceptance criteria
- [x] a lane worktree under /opt (its .git a file) is a checkout for the system-folder rule, and another path under /opt still is the system's — verify with `python3 plugin/tests/run.py -k test_a_worktree_under_opt_is_a_checkout`
## Non-goals
## Approach (options → choice → why)
1) do less: leave the JARVIS box's local diff in place. likely outcome: JARVIS works, every other install with a project under /opt still refuses its lane edits, and the next update must re-apply the diff by hand. fails if: anyone else hits it.
2) os.path.exists on project_root/.git (the JARVIS diff). likely outcome: worktree lanes under /opt work; fails if: a planted .git file under /opt/x makes /opt/x look like a checkout, but a folder .git did that already, so no new trust.
3) Ask git (rev-parse --show-toplevel) for the checkout. likely outcome: exact; fails if: a git process per guarded path costs the guard's latency budget.

Choice 2 (90%): the same trust the folder test gave, and no process; its test came with the JARVIS diff.
## Risks and rollback
## Execution prompt
## Steps
1. [x] the failing test from the JARVIS diff
2. [x] exists instead of isdir in fmguard._system_path; gates, guard replay
## Resume here
## Docs impact
none: a guard rule's reading, no docs name it
## Verification evidence
- (step 1) `python3 plugin/tests/run.py -k test_a_worktree_under_opt_is_a_checkout` → ✗ exit 1 · Ran 1 tests in 92.4s (1 jobs, 16 at a time; slowest: WorktreeUnderSystemFolder 0s) / FAILED (1 classes: test_guard.WorktreeUnderSystemFolder) [ran] [tree 756926ce780e] [world 3c28630d6b] (2026-11-08T07:22:13Z)
- (step 2) `python3 plugin/tests/run.py test_guard` → exit 0 · Ran 43 tests in 5.6s (18 jobs, 16 at a time; slowest: SnapshotForms 2s, Hook 1s, RuleIds 0s); 360 more green in the cache / OK [ran] [tree 75a641b425b2] [world 3c28630d6b] (2026-11-08T07:23:24Z)
- (ac 1) `python3 plugin/tests/run.py -k test_a_worktree_under_opt_is_a_checkout` → OK (2026-11-08T07:23:24Z)
- `python3 plugin/tests/run.py -k test_a_worktree_under_opt_is_a_checkout` → ✗ exit 1 · Ran 1 tests in 12.9s (1 jobs, 16 at a time; slowest: WorktreeUnderSystemFolder 0s) / FAILED (1 classes: test_guard.WorktreeUnderSystemFolder) (start tree + this task's tests) [ran] [tree 75a641b425b2] [world 3c28630d6b] (2026-11-08T07:59:19Z)
- `python3 plugin/tests/run.py -k test_a_worktree_under_opt_is_a_checkout` → exit 0 · Ran 1 tests in 8.4s (1 jobs, 16 at a time; slowest: WorktreeUnderSystemFolder 0s) / OK [ran] [tree 75a641b425b2] [world 3c28630d6b] (2026-11-08T07:59:19Z)
- (step 1) `python3 plugin/tests/run.py -k test_a_worktree_under_opt_is_a_checkout` → exit 0 · Ran 1 tests in 16.0s (1 jobs, 16 at a time; slowest: WorktreeUnderSystemFolder 0s) / OK [ran] [tree 75a641b425b2] [world 3c28630d6b] (2026-11-08T07:59:35Z)
- (audit intent) `test first: the worktree-under-/opt test failed on the start tree, passes now; the box ran the same diff for hours` → lanes of the JARVIS project at /opt/jarvis were refused as system writes because a worktree's .git is a file; they are checkouts now [tree 28df9776f1d4] (2026-11-08T07:59:57Z)
- (audit adversary) `test first: the worktree-under-/opt test failed on the start tree, passes now; the box ran the same diff for hours` → a path under /opt with no .git at all still reads as the system's (the test's second half); a .git symlink or file only counts as the folder's own checkout marker, as a folder did before [tree 28df9776f1d4] (2026-11-08T07:59:57Z)
- (audit edge) `test first: the worktree-under-/opt test failed on the start tree, passes now; the box ran the same diff for hours` → nested worktrees and a bare .git file pointing elsewhere still resolve to project_root, the rule reads only existence [tree 28df9776f1d4] (2026-11-08T07:59:57Z)
- (audit self) `test first: the worktree-under-/opt test failed on the start tree, passes now; the box ran the same diff for hours` → no findings [tree 28df9776f1d4] (2026-11-08T07:59:57Z)
- (audit intent) `read the diff against the JARVIS refusal: lanes of /opt/jarvis were refused as system writes because a worktree's .git is a file` → no issues [tree 28df9776f1d4] (2026-11-08T08:06:44Z)
- (audit adversary) `a path under /opt with no .git still reads as the system's (the test's second half); only existence of .git at project_root counts, as the folder did before` → no issues [tree 28df9776f1d4] (2026-11-08T08:06:45Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip f993b7d4e)` → as recorded before the merge, after lane tip f993b7d4e [tree 30f814d81a7d] (2026-11-08T20:49:23Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip f993b7d4e)` → as recorded before the merge, after lane tip f993b7d4e [tree 30f814d81a7d] (2026-11-08T20:49:23Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip f993b7d4e)` → as recorded before the merge, after lane tip f993b7d4e [tree 30f814d81a7d] (2026-11-08T20:49:23Z)
## Log
- 2026-11-08T07:20:06Z created
- 2026-11-08T07:20:19Z planned: it has criteria and steps
- 2026-11-08T07:20:23Z lane: ~/.claude/foreman.lanes/T-3890 on foreman/T-3890
- 2026-11-08T07:20:31Z focused
- 2026-11-08T07:20:31Z predicted from its closes: 8 min, 1 attempt(s)
- 2026-11-08T08:06:45Z release-check test fails here only on the T-3892 whole-file secret scan (fmguard.py fixtures); fixed in T-3897, which lands first in the same train
- 2026-11-08T18:11:06Z merged foreman/T-3890 in merge train
- 2026-11-08T18:12:23Z verified: the full suite is green on 525e41615, which contains 1f2c91646
- 2026-11-08T20:49:29Z done
- 2026-11-08T20:49:32Z committed 80045d16a (1 file)
- 2026-11-08T20:49:36Z lane removed: ~/.claude/foreman.lanes/T-3890
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3537 [FIX M, done, 3 steps] The Ward refused merging the build branch into a lane from inside that lane 5 times… — lesson: An exemption that trusts where a git command…
- T-2742 [FEATURE L, done, 9 steps] Rename Foreman to Sampo (SAMPO.md): sampo CLI, Smith, Rune, Moons, Louhi, Underworld and Ward, with every old name kept as an alias; a …
- T-3704 [FIX M, active, 1 steps] Agents never need rm for Sampo's own bookkeeping, and doctor names the prompts Claude Code itself will raise: a hook allow can't override…
- decision 2026-11-07: T-3602: a red train blames the lane whose diff changed the file the failure output names first (rule a), before the lane that changed the failing te…
## Close fields
CHANGELOG: A project checked out as a git worktree under a system folder such as /opt (its .git is a file, not a folder) is now treated as a checkout, so the Ward no longer refuses edits in its lanes as writes to the system (T-3890).
TITLE: A worktree under a system folder is a checkout, not the system's folder (T-3890)
DOCS: none: a guard rule's reading, no docs name it
## Plan gaps
- failed first: step 1 the failing test from the JARVIS diff
## Files touched
- CHANGELOG.md
- DESIGN.md
- demo/figures/chart-closed-dark.svg
- demo/figures/chart-closed-light.svg
- demo/figures/chart-tests-dark.svg
- demo/figures/chart-tests-light.svg
- demo/figures/data.json
- demo/figures/features-dark.svg
- demo/figures/features-light.svg
- demo/figures/quick-start-dark.svg
- demo/figures/quick-start-light.svg
- demo/figures/what-it-does-dark.svg
- demo/figures/what-it-does-light.svg
- demo/live.cast
- demo/live.mp4
- demo/live.svg
- docs/assets/diagrams/kalevala-dark.svg
- docs/assets/diagrams/kalevala-light.svg
- docs/assets/diagrams/kalevala.json
- docs/assets/diagrams/loop-dark.svg
- docs/assets/diagrams/loop-light.svg
- docs/assets/diagrams/loop.json
- docs/assets/diagrams/merge-train-dark.svg
- docs/assets/diagrams/merge-train-light.svg
- docs/assets/diagrams/merge-train.json
- docs/assets/screens/board-dark.png
- docs/assets/screens/board-light.png
- docs/assets/screens/claude-code.png
- docs/assets/screens/smith-tui-dark.svg
- docs/assets/screens/smith-tui-light.svg
