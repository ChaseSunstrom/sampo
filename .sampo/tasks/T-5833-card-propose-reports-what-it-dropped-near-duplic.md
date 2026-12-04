---
id: T-5833
type: FIX
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-22T11:50:27Z
updated: 2026-11-22T20:30:33Z
asked: derived
builder_model: haiku
base: e43bde7865840d98cc78516faf7bb420f8064b6e
base_tree: fec5fd02c4f6fce23214f073c1a292c41371017c
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-22T11:50:47Z
plan0_scope: []
builder_returned: 2026-11-22T11:55:00Z
pilot_for: 2026-11-22T11:55:00Z
reviewed_tip: 0e20976104520f0482b5460b03906beab7dfabb3
accepted_at: 1795356033.7
lane_stop: merged 2026-11-22T14:22:34Z
lane_stop_tip: f56b88b8169f2aba4573c772ed187758a076983d
ptier: risky
ptier_why: sensitive: plugin/lib/sampo/cardauthor.py, plugin/tests/test_cardauthor.py
verified: strong
---
# card propose reports what it dropped (near-duplicate, bad JSON, too short) instead of a bare 'proposed 0'
## Raw request
> card propose reports what it dropped (near-duplicate, bad JSON, too short) instead of a bare 'proposed 0'
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] grow's result names the drop counts by reason — verify with `python3 plugin/tests/run.py test_cardauthor -k propose_drops`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] count near/short/shape drops in cardauthor.propose and print them in grow_line; tonight two local runs said 'proposed 0; 1 writer call' with no reason
## Resume here
## Docs impact
none: grow_line output only, no documented format
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_cardauthor -k propose_drops` → exit 0 · Ran 2 tests in 1.0s (1 jobs, 16 at a time; slowest: Propose 0s; cpu 0.8 s) / OK [ran] [tree 0aa20603cde4] [world c30dcdb9a4] (2026-11-22T11:54:07Z)
- `python3 plugin/tests/run.py test_cardauthor -k propose_drops` → ✗ exit 1 · Ran 2 tests in 4.0s (1 jobs, 16 at a time; slowest: Propose 0s; cpu 3.8 s) / FAILED (1 classes: test_cardauthor.Propose) (start tree + this task's tests) [ran] [tree 0aa20603cde4] [world c30dcdb9a4] (2026-11-22T11:54:14Z)
- `python3 plugin/tests/run.py test_cardauthor -k propose_drops` → exit 0 · Ran 2 tests in 1.1s (1 jobs, 16 at a time; slowest: Propose 0s; cpu 0.9 s) / OK [ran] [tree 0aa20603cde4] [world c30dcdb9a4] (2026-11-22T11:54:14Z)
- (audit intent) `test_cardauthor -k propose_drops red then green (task prove); module 32 green` → pass: grow names its drops by reason (shape, short, near) with up to 3 samples [tree 0aa20603cde4] (2026-11-22T11:58:10Z)
- (audit adversary) `checked the model's reply text reaching the terminal` → pass: samples cut to 120 chars, printed only, never filed or run [tree 0aa20603cde4] (2026-11-22T11:58:10Z)
- (audit edge) `checked a non-dict reply` → pass: still reported through the error field [tree 0aa20603cde4] (2026-11-22T11:58:11Z)
- (audit operator) `checked the --json output` → pass: dropped and dropped_samples carried; the line stays bounded [tree 0aa20603cde4] (2026-11-22T11:58:11Z)
- (audit maintainer) `read propose, grow, grow_line` → pass: counters beside the existing filters, no threshold changed [tree 0aa20603cde4] (2026-11-22T11:58:11Z)
- (ac 1) `python3 plugin/tests/run.py test_cardauthor -k propose_drops` → exit 0 · Ran 2 tests in 2.1s (1 jobs, 16 at a time; slowest: Propose 1s; cpu 1.3 s) / OK [ran] [tree 19a690b32efa] [world c30dcdb9a4] (2026-11-22T13:57:12Z)
- (audit intent) `test_cardauthor -k propose_drops red then green (task prove); module 32 green; recovery merge kept both test_cardauthor sides (T-5829 fit rules + drops), module 33 green, shape trio green` → pass: grow names its drops by reason (shape, short, near) with up to 3 samples [tree 19a690b32efa] (2026-11-22T14:00:31Z)
- (audit adversary) `checked the model's reply text reaching the terminal` → pass: samples cut to 120 chars, printed only, never filed or run [tree 19a690b32efa] (2026-11-22T14:00:31Z)
- (audit edge) `checked a non-dict reply` → pass: still reported through the error field [tree 19a690b32efa] (2026-11-22T14:00:31Z)
- (audit operator) `checked the --json output` → pass: dropped and dropped_samples carried; the line stays bounded [tree 19a690b32efa] (2026-11-22T14:00:31Z)
- (audit maintainer) `read propose, grow, grow_line` → pass: counters beside the existing filters, no threshold changed [tree 19a690b32efa] (2026-11-22T14:00:32Z)
- (ac 1) `python3 plugin/tests/run.py test_cardauthor -k propose_drops` → exit 0 · Ran 2 tests in 1.5s (1 jobs, 16 at a time; slowest: Propose 0s; cpu 1.2 s) / OK [ran] [tree a42f1fde24f3] [world c30dcdb9a4] (2026-11-22T19:36:10Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 0e2097610)` → as recorded before the merge, after lane tip 0e2097610 [tree a42f1fde24f3] (2026-11-22T19:36:10Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 0e2097610)` → as recorded before the merge, after lane tip 0e2097610 [tree a42f1fde24f3] (2026-11-22T19:36:10Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 0e2097610)` → as recorded before the merge, after lane tip 0e2097610 [tree a42f1fde24f3] (2026-11-22T19:36:10Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 0e2097610)` → as recorded before the merge, after lane tip 0e2097610 [tree a42f1fde24f3] (2026-11-22T19:36:10Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 0e2097610)` → as recorded before the merge, after lane tip 0e2097610 [tree a42f1fde24f3] (2026-11-22T19:36:10Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 0e2097610)` → as recorded before the merge, after lane tip 0e2097610 [tree a42f1fde24f3] (2026-11-22T19:36:10Z)
## Log
- 2026-11-22T11:50:27Z created
- 2026-11-22T11:50:34Z set priority=urgent
- 2026-11-22T11:50:36Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5833.builder.md
- 2026-11-22T11:50:47Z focused
- 2026-11-22T11:50:47Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-22T11:55:01Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T13:55:46Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a36279805e505541c removed, work kept on worktree-agent-a36279805e505541c (forced: accepted lane parked by the running land at 07:20 on a trunk conflict; its builder returned hours ago; recover cannot see the park until the land ends (T-5852))
- 2026-11-22T13:55:50Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5833.builder.md
- 2026-11-22T13:56:14Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a4d772d332eae7399: its start point is now this checkout's (was d74b8bb3e); work done in the other is not in this diff
- 2026-11-22T13:56:14Z focused
- 2026-11-22T13:58:38Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught, lenses)
- 2026-11-22T14:05:44Z land: parked: conflicts with foreman/build: plugin/tests/test_cardauthor.py
- 2026-11-22T14:22:34Z merged worktree-agent-a4d772d332eae7399 in merge train
- 2026-11-22T19:36:13Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T19:36:19Z done
- 2026-11-22T19:36:19Z land: close commit pending
- 2026-11-22T20:30:32Z committed 33ec99bad (1 file)
- 2026-11-22T20:30:33Z land: close committed
- 2026-11-22T20:30:33Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a4d772d332eae7399
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- playbook Write CLAUDE.md, rules and skill descriptions that cost little and get followed (fm playbooks show context/instruction-files)
- T-5608 [FEATURE M, active, 2 steps] `sampo card help NAME` prints the card's call line from its card.json schema (keys,…
- T-4743 [FIX M, done, 1 steps] The 'discovered' trigger floods a project's inbox: in kith 335 filed, 179 still open, 61… — lesson: a filing rule that keys on type splits …
- decision 2026-11-16: [costly] T-4758 (unread scripts refused) stays out of the trunk until the guard's script parse is near-linear: its builder measured 1.9 s CPU at 4.7…
- similar past tasks were M: consider --tier M
- the similar finished task took 1 steps
## Close fields
CHANGELOG: sampo card grow now names the proposals it dropped (near-duplicate, too short, bad shape) with counts and up to three sample texts, instead of a bare 'proposed 0' (T-5833).
TITLE: card propose reports its drops by reason (T-5833)
LESSON: a filter that silently discards must count and sample what it drops, or a zero result cannot be told from a broken threshold.
NUMBERS: none: a reporting change
DOCS: none: grow_line output only, no documented format
## Measurements
none: a reporting change
## Lessons
- a filter that silently discards must count and sample what it drops, or a zero result cannot be told from a broken threshold.
## Files touched
- plugin/tests/test_cardauthor.py
- .fm-scratch/edit.json
- plugin/lib/sampo/cardauthor.py
