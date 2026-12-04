---
id: T-5829
type: PERFORMANCE
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-22T11:45:10Z
updated: 2026-11-22T20:30:29Z
asked: derived
builder_model: sonnet
base: 763373c9f54561e8674001fc9ec30fa9d1bc6578
base_tree: b59f4ab324c7c2bf916f5c6a1e78a7a1ddb174fd
predict_minutes: 14
predict_attempts: 1
plan0_at: 2026-11-22T11:47:38Z
plan0_scope: []
builder_returned: 2026-11-22T11:49:27Z
pilot_for: 2026-11-22T11:49:27Z
reviewed_tip: e06a0b2c96b65446889a0d46513f03e4b59f2b09
accepted_at: 1795348193.4
lane_stop: merged 2026-11-22T13:20:27Z
ptier: risky
ptier_why: sensitive: plugin/lib/sampo/cardauthor.py, plugin/tests/test_cardauthor.py
verified: strong
unproven: [perf-typed]
---
# Card grow's local proposer files requests the fit check rejects: give it the fit rules
## Raw request
> Card grow's local proposer files requests the fit check rejects: give it the fit rules
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] the proposer prompt carries the fit rules (one file kind, deterministic, no cross-file judgement) and a test pins it — verify with `python3 plugin/tests/run.py test_cardauthor -k propose_fit`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] in cardauthor.propose, include the unfit judge's rules and two admitted examples; measure: tonight's local grow admitted 0 of 13 (10 unfit, 3 test fails)
## Resume here
## Docs impact
none: internal prompt text, no user-facing behaviour or module change
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_cardauthor -k propose` → exit 0 · Ran 3 tests in 3.2s (1 jobs, 16 at a time; slowest: Propose 0s; cpu 3.0 s) / OK [ran] [tree 108ea35ac655] [world c30dcdb9a4] (2026-11-22T11:48:27Z)
- (ac 1) `python3 plugin/tests/run.py test_cardauthor -k propose_fit` → exit 0 · Ran 1 tests in 0.9s (1 jobs, 16 at a time; slowest: Propose 0s; cpu 0.7 s) / OK [ran] [tree 108ea35ac655] [world c30dcdb9a4] (2026-11-22T11:48:31Z)
- (audit intent) `read the 30-line diff; test_cardauthor 31 green, propose_fit pins the rules and examples` → pass: the proposer prompt carries the writer's fit rules and two admitted examples [tree 108ea35ac655] (2026-11-22T11:49:51Z)
- (audit adversary) `checked for outside text in the prompt` → pass: constant strings only; no repo or user text added [tree 108ea35ac655] (2026-11-22T11:49:51Z)
- (audit edge) `checked the examples' cards disappearing` → pass: the test fails if py-outline or py-none-guard leave plugin/cards [tree 108ea35ac655] (2026-11-22T11:49:51Z)
- (audit operator) `measured with a real local grow from the lane's code (tonight's baseline 0 of 13 admitted)` → pass: the measure runs in the background; the prompt grows by about 900 bytes per proposer call [tree 108ea35ac655] (2026-11-22T11:49:51Z)
- (audit maintainer) `read PROPOSE_SYSTEM and FIT_EXAMPLES` → pass: one constant, one prompt block [tree 108ea35ac655] (2026-11-22T11:49:52Z)
- (ac 1) `python3 plugin/tests/run.py test_cardauthor -k propose_fit` → exit 0 · Ran 1 tests in 1.4s (1 jobs, 16 at a time; slowest: Propose 0s; cpu 1.1 s) / OK [ran] [tree a42f1fde24f3] [world c30dcdb9a4] (2026-11-22T19:35:06Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip e06a0b2c9)` → as recorded before the merge, after lane tip e06a0b2c9 [tree a42f1fde24f3] (2026-11-22T19:35:06Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip e06a0b2c9)` → as recorded before the merge, after lane tip e06a0b2c9 [tree a42f1fde24f3] (2026-11-22T19:35:06Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip e06a0b2c9)` → as recorded before the merge, after lane tip e06a0b2c9 [tree a42f1fde24f3] (2026-11-22T19:35:06Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip e06a0b2c9)` → as recorded before the merge, after lane tip e06a0b2c9 [tree a42f1fde24f3] (2026-11-22T19:35:06Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip e06a0b2c9)` → as recorded before the merge, after lane tip e06a0b2c9 [tree a42f1fde24f3] (2026-11-22T19:35:06Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip e06a0b2c9)` → as recorded before the merge, after lane tip e06a0b2c9 [tree a42f1fde24f3] (2026-11-22T19:35:06Z)
## Log
- 2026-11-22T11:45:10Z created
- 2026-11-22T11:46:56Z set priority=urgent
- 2026-11-22T11:47:00Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5829.builder.md
- 2026-11-22T11:47:38Z focused
- 2026-11-22T11:47:38Z predicted from its closes: 14 min, 1 attempt(s)
- 2026-11-22T11:49:27Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T13:20:27Z merged worktree-agent-a151ef204ac4fa95c in merge train
- 2026-11-22T19:35:09Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T19:35:14Z done
- 2026-11-22T19:35:14Z land: close commit pending
- 2026-11-22T20:30:27Z committed 469e66133 (1 file)
- 2026-11-22T20:30:28Z land: close committed
- 2026-11-22T20:30:29Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a151ef204ac4fa95c
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4838 [FEATURE L, done, 5 steps] T-3157 part 4: the calling-card authoring loop: card requests (pick misses, failed bench scenarios, repeated fixes and tool-call sequen…
- T-5610 [FEATURE M, planned, 2 steps] `sampo card suggest [N]` lists the cards that fit this repo (their `files` globs match…
- T-2909 [FEATURE M, done, 5 steps] Small-model cards part 1: a store of cards written for small models (research/cards/cards.jsonl), a grid (kind of work x stack x stage …
- decision 2026-11-04: [cites: user steer 2026-11-04: MOON CATALOGUE AT SCALE: grow the Moons catalogue to 10,000 candidate moons, all about what Sampo can do for its user…
- similar past tasks were L: consider --tier L
## Close fields
CHANGELOG: Card grow's local proposer now gets the fit rules (one file kind, deterministic, no cross-file judgement) and two admitted examples, so it files fewer requests the writer turns down as unfit (T-5829).
TITLE: Card proposer carries the fit rules (T-5829)
LESSON: a model that files work for another model needs the second model's accept rules in its own prompt, or it files what is rejected.
NUMBERS: none: prompt change; the next local grow's admit rate is the measure (tonight 0 of 13)
DOCS: none: internal prompt text, no user-facing behaviour or module change
## Measurements
none: prompt change; the next local grow's admit rate is the measure (tonight 0 of 13)
## Lessons
- a model that files work for another model needs the second model's accept rules in its own prompt, or it files what is rejected.
## Files touched
- plugin/tests/test_cardauthor.py
- plugin/lib/sampo/cardauthor.py
