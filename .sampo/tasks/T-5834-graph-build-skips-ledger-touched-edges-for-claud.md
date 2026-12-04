---
id: T-5834
type: FIX
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-22T11:51:32Z
updated: 2026-11-22T20:30:36Z
asked: derived
builder_model: sonnet
base: 6cf53e3bf2d8cf4622d58e1f4533d81ebf8241b7
base_tree: 432b2845adb4d32b6fb0074ea60e60daa5ab003a
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-22T11:51:54Z
plan0_scope: []
builder_returned: 2026-11-22T11:53:33Z
pilot_for: 2026-11-22T11:53:33Z
reviewed_tip: 64c80cae85e2c693f372bb86f51af80485dc81d6
accepted_at: 1795348464.1
lane_stop: merged 2026-11-22T14:04:46Z
ptier: small
ptier_why: claimed S
verified: strong
---
# graph build skips ledger touched edges for .claude/worktrees/ copies (pack, blast and split all see them)
## Raw request
> graph build skips ledger touched edges for .claude/worktrees/ copies (pack, blast and split all see them)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] graph._build adds no node or edge for a path under .claude/worktrees/ — verify with `python3 plugin/tests/run.py test_graph -k worktree_copy`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] filter at graph._build (the source) using split._worktree_copy's rule; rebuild drops old edges
## Resume here
## Docs impact
none: internal graph build rule
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_graph -k worktree_copy` → exit 0 · Ran 2 tests in 1.5s (1 jobs, 16 at a time; slowest: WorktreeCopy 1s; cpu 1.3 s) / OK [ran] [tree 24085cc12c46] [world c30dcdb9a4] (2026-11-22T11:52:31Z)
- `python3 plugin/tests/run.py test_graph -k worktree_copy` → ✗ exit 1 · Ran 2 tests in 10.5s (1 jobs, 16 at a time; slowest: WorktreeCopy 1s; cpu 4.8 s) / FAILED (1 classes: test_graph.WorktreeCopy) (start tree + this task's tests) [ran] [tree 24085cc12c46] [world c30dcdb9a4] (2026-11-22T11:52:46Z)
- `python3 plugin/tests/run.py test_graph -k worktree_copy` → exit 0 · Ran 2 tests in 2.7s (1 jobs, 16 at a time; slowest: WorktreeCopy 1s; cpu 1.6 s) / OK [ran] [tree 24085cc12c46] [world c30dcdb9a4] (2026-11-22T11:52:46Z)
- (audit intent) `read graph._build diff; test_graph -k worktree_copy red then green (task prove); test_graph 22 green` → pass: ledger touched events, ls-files and map test edges skip .claude/worktrees/ copies at the source [tree 24085cc12c46] (2026-11-22T11:54:22Z)
- (audit adversary) `checked absolute vs relative ledger paths` → pass: the rule runs after the path is made repo-relative [tree 24085cc12c46] (2026-11-22T11:54:22Z)
- (audit edge) `checked an old graph with copy edges` → pass: the graph rebuilds when the ledger grows; a planted copy edge is dropped [tree 24085cc12c46] (2026-11-22T11:54:22Z)
- (audit operator) `checked cost` → pass: one substring check per path; test_left_out, test_docs, EnvClassified green [tree 24085cc12c46] (2026-11-22T11:54:22Z)
- (audit maintainer) `read the local _worktree_copy` → pass: same rule as split's T-5830 helper, defined locally, no cross-import [tree 24085cc12c46] (2026-11-22T11:54:22Z)
- (ac 1) `python3 plugin/tests/run.py test_graph -k worktree_copy` → exit 0 · Ran 2 tests in 2.1s (1 jobs, 16 at a time; slowest: WorktreeCopy 1s; cpu 1.6 s) / OK [ran] [tree a42f1fde24f3] [world c30dcdb9a4] (2026-11-22T19:36:44Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 64c80cae8)` → as recorded before the merge, after lane tip 64c80cae8 [tree a42f1fde24f3] (2026-11-22T19:36:44Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 64c80cae8)` → as recorded before the merge, after lane tip 64c80cae8 [tree a42f1fde24f3] (2026-11-22T19:36:44Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 64c80cae8)` → as recorded before the merge, after lane tip 64c80cae8 [tree a42f1fde24f3] (2026-11-22T19:36:44Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 64c80cae8)` → as recorded before the merge, after lane tip 64c80cae8 [tree a42f1fde24f3] (2026-11-22T19:36:44Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 64c80cae8)` → as recorded before the merge, after lane tip 64c80cae8 [tree a42f1fde24f3] (2026-11-22T19:36:44Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 64c80cae8)` → as recorded before the merge, after lane tip 64c80cae8 [tree a42f1fde24f3] (2026-11-22T19:36:44Z)
## Log
- 2026-11-22T11:51:32Z created
- 2026-11-22T11:51:38Z set priority=urgent
- 2026-11-22T11:51:41Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5834.builder.md
- 2026-11-22T11:51:54Z focused
- 2026-11-22T11:51:54Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-22T11:53:33Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-22T14:04:46Z merged worktree-agent-a6efd265df926dfc2 in merge train
- 2026-11-22T19:36:46Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T19:36:52Z done
- 2026-11-22T19:36:52Z land: close commit pending
- 2026-11-22T20:30:35Z committed f58e8a89e (1 file)
- 2026-11-22T20:30:36Z land: close committed
- 2026-11-22T20:30:36Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a6efd265df926dfc2
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-0707 [FEATURE M, done, 4 steps] Frontier 07 — Knowledge graph — lesson: Retrieval for a new task works best through past tasks: words match titles far better than path…
- T-5830 [FIX S, active, 1 steps] sampo task split partitions other lanes' worktree copies (.claude/worktrees/...) into the parts
- T-5683 [PERFORMANCE M, active, 4 steps] Per-lens reviewer pack: sampo audit prep gives each review lens only the non-test diff…
- decision 2026-11-11: T-4171 brainstorm: build order is T-4181 (meter), T-4188 (concerns ledger), T-4189, T-4185, T-4190, then local best-of-N and the cut; built or dupli…
- similar past tasks were M: consider --tier M
- the similar finished task took 4 steps
## Close fields
CHANGELOG: The graph build no longer turns the hooks' touched events for builders' .claude/worktrees/ copies into nodes and edges, so pack, blast and split stop seeing them (T-5834).
TITLE: graph build skips .claude/worktrees/ copies (T-5834)
LESSON: filter a derived-data pollutant where the data is built, not in each reader that trips on it.
NUMBERS: none: a filter, no metric
DOCS: none: internal graph build rule
WHY-NOT-CAUGHT: none: the graph build had no test with an absolute touched path under .claude/worktrees/
## Measurements
none: a filter, no metric
## Why not caught
none: the graph build had no test with an absolute touched path under .claude/worktrees/
## Lessons
- filter a derived-data pollutant where the data is built, not in each reader that trips on it.
## Files touched
- plugin/tests/test_graph.py
- plugin/lib/sampo/graph.py
