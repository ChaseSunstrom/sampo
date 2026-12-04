---
id: T-5830
type: FIX
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-22T11:46:45Z
updated: 2026-11-22T20:30:31Z
asked: derived
builder_model: sonnet
base: 763373c9f54561e8674001fc9ec30fa9d1bc6578
base_tree: b59f4ab324c7c2bf916f5c6a1e78a7a1ddb174fd
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-22T11:47:42Z
plan0_scope: []
builder_returned: 2026-11-22T11:51:10Z
pilot_for: 2026-11-22T11:51:10Z
reviewed_tip: 58fa86fec1d7fe281f68ecb35cee3be602c30029
accepted_at: 1795348290.2
lane_stop: merged 2026-11-22T13:20:27Z
ptier: small
ptier_why: claimed S
verified: strong
---
# sampo task split partitions other lanes' worktree copies (.claude/worktrees/...) into the parts
## Raw request
> sampo task split partitions other lanes' worktree copies (.claude/worktrees/...) into the parts
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] split reads only repo paths, never .claude/worktrees copies — verify with `python3 plugin/tests/run.py test_task_split -k worktree`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] filter .claude/worktrees/ paths out of the graph pack read-set the split uses; seen tonight on T-5768, T-5495, T-5767 dry runs
## Resume here
## Docs impact
none: the split's behaviour is unchanged for repo files and the docstring already says it splits the task's files
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_task_split -k worktree` → ✗ exit 1 · Ran 1 tests in 5.6s (1 jobs, 16 at a time; slowest: Copies 1s; cpu 4.7 s) / FAILED (1 classes: test_task_split.Copies) [ran] [tree 2dc7b8daffa5] [world c30dcdb9a4] (2026-11-22T11:49:13Z)
- (step 1) `python3 plugin/tests/run.py test_task_split -k worktree` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: Copies 0s; cpu 1.3 s) / OK [ran] [tree 3a827ce6e37d] [world c30dcdb9a4] (2026-11-22T11:49:26Z)
- (step 1) `python3 plugin/tests/run.py test_split test_graph test_task_split` → exit 0 · Ran 6 tests in 17.0s (6 jobs, 16 at a time; slowest: AuditPrep 1s, Warned 1s, Pack 1s; cpu 15.8 s); 24 more green in the cache / OK [ran] [tree 3a827ce6e37d] [world c30dcdb9a4] (2026-11-22T11:50:14Z)
- `python3 plugin/tests/run.py test_task_split -k worktree` → ✗ exit 1 · Ran 1 tests in 6.2s (1 jobs, 16 at a time; slowest: Copies 1s; cpu 5.5 s) / FAILED (1 classes: test_task_split.Copies) (start tree + this task's tests) [ran] [tree 3a827ce6e37d] [world c30dcdb9a4] (2026-11-22T11:50:26Z)
- `python3 plugin/tests/run.py test_task_split -k worktree` → exit 0 · Ran 1 tests in 2.0s (1 jobs, 16 at a time; slowest: Copies 1s; cpu 1.4 s) / OK [ran] [tree 3a827ce6e37d] [world c30dcdb9a4] (2026-11-22T11:50:26Z)
- (audit intent) `read the 10-line split.py diff; test_task_split -k worktree red then green (task prove)` → pass: worktree copies are filtered before the cut at 12, so the parts hold repo files [tree 3a827ce6e37d] (2026-11-22T11:51:27Z)
- (audit adversary) `checked a repo path that merely contains 'worktrees'` → pass: matches only /.claude/worktrees/ as a path segment run [tree 3a827ce6e37d] (2026-11-22T11:51:28Z)
- (audit edge) `checked an explicit --files worktree path` → pass: left as explicit input; graph's source edges filed as a follow-up [tree 3a827ce6e37d] (2026-11-22T11:51:28Z)
- (audit operator) `checked cost of top=10**6` → pass: pack already ranks every reachable file; test_split, test_graph 30 green [tree 3a827ce6e37d] (2026-11-22T11:51:28Z)
- (audit maintainer) `read _worktree_copy` → pass: one helper with a docstring naming the task [tree 3a827ce6e37d] (2026-11-22T11:51:28Z)
- (ac 1) `python3 plugin/tests/run.py test_task_split -k worktree` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: Copies 0s; cpu 1.3 s) / OK [ran] [tree a42f1fde24f3] [world c30dcdb9a4] (2026-11-22T19:35:38Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 58fa86fec)` → as recorded before the merge, after lane tip 58fa86fec [tree a42f1fde24f3] (2026-11-22T19:35:38Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 58fa86fec)` → as recorded before the merge, after lane tip 58fa86fec [tree a42f1fde24f3] (2026-11-22T19:35:38Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 58fa86fec)` → as recorded before the merge, after lane tip 58fa86fec [tree a42f1fde24f3] (2026-11-22T19:35:38Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 58fa86fec)` → as recorded before the merge, after lane tip 58fa86fec [tree a42f1fde24f3] (2026-11-22T19:35:38Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 58fa86fec)` → as recorded before the merge, after lane tip 58fa86fec [tree a42f1fde24f3] (2026-11-22T19:35:38Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 58fa86fec)` → as recorded before the merge, after lane tip 58fa86fec [tree a42f1fde24f3] (2026-11-22T19:35:38Z)
## Log
- 2026-11-22T11:46:45Z created
- 2026-11-22T11:46:58Z set priority=urgent
- 2026-11-22T11:47:01Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5830.builder.md
- 2026-11-22T11:47:42Z focused
- 2026-11-22T11:47:42Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-22T11:51:10Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T13:20:27Z merged worktree-agent-a6d9467ce84c8d774 in merge train
- 2026-11-22T19:35:40Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T19:35:46Z done
- 2026-11-22T19:35:46Z land: close commit pending
- 2026-11-22T20:30:30Z committed f17d854cc (1 file)
- 2026-11-22T20:30:31Z land: close committed
- 2026-11-22T20:30:31Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a6d9467ce84c8d774
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4951 [FIX M, done, 3 steps] A Rust lane that sets CARGO_TARGET_DIR to its own worktree builds a second copy beside… — lesson: A setting written where git won't ignore …
- T-2746 [FEATURE M, done, 3 steps] sampo migrate: move ~/.claude/foreman and its siblings (foreman.draft, foreman.evolve, foreman.lanes) to ~/.claude/sampo once, leave sy…
- T-4222 [FEATURE M, done, 4 steps] big tiers part C1 (T-4219): a big task's integration branch, children's lanes cut from it, and the wave launch — lesson: A new state ma…
- decision 2026-11-14: [costly] Parked T-4654 at a one-way, ambiguous step: delete the *.pyc files under the lane worktrees (.claude/worktrees and ~/.claude/foreman.lanes)…
## Close fields
CHANGELOG: `fm task split` no longer makes a lane's worktree copy under .claude/worktrees/ one of a task's parts, so a split reads only the repo's own files (T-5830).
TITLE: fm task split drops lanes' worktree copies from the parts (T-5830)
LESSON: A read-set built from the ledger must filter the paths the ledger records under the root, since a worktree copy lives inside the root.
NUMBERS: none: a correctness fix with a red-to-green test, no timed metric
DOCS: none: the split's behaviour is unchanged for repo files and the docstring already says it splits the task's files
## Measurements
none: a correctness fix with a red-to-green test, no timed metric
## Lessons
- A read-set built from the ledger must filter the paths the ledger records under the root, since a worktree copy lives inside the root.
## Plan gaps
- failed first: step 1 filter .claude/worktrees/ paths out of the graph pack read-set the split uses; seen tonight on T-57…
## Files touched
- plugin/tests/test_task_split.py
- plugin/lib/sampo/split.py
