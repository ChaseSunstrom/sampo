---
id: T-5887
type: FEATURE
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-22T16:25:52Z
updated: 2026-11-26T00:10:15Z
asked: derived
builder_model: sonnet
base: ae42252a967396129684a9827c6142bac9b445a9
base_tree: bf1745c7d473165bbe0fb755c701e22f65c4cc37
predict_minutes: 4
predict_attempts: 1
plan0_at: 2026-11-22T16:26:29Z
plan0_scope: []
builder_returned: 2026-11-22T16:35:01Z
pilot_for: 2026-11-22T16:35:01Z
lane_stop: merged 2026-11-22T17:54:36Z
review_tree: cd3c1aa1344b
reviewed_tip: 8b450a3445e7ef6ebaaa1754ff05e5886d9cc898
ptier: small
ptier_why: claimed S
verified: strong
---
# Card requests come from the sessions' own repeated chores too: card grow mines sampo repeats --sequences (multi-call routines the main session and builders repeat), plan-gate refusals and guard false refusals as requests, so cards cover planning and ops, not only file utilities (92 cards, all file readers or art panels; 18 calls ever)
## Raw request
> Card requests come from the sessions' own repeated chores too: card grow mines sampo repeats --sequences (multi-call routines the main session and builders repeat), plan-gate refusals and guard false refusals as requests, so cards cover planning and ops, not only file utilities (92 cards, all file readers or art panels; 18 calls ever)
## Interpretation
User 2026-11-22: why no calling cards for planning and whatever, to cut Claude's tokens and turns. cardmine mines pick misses from local-model runs, so every request is a small file utility (css-*, json-*, md-*, py-*). T-3921 sampo repeats --sequences already ranks repeated multi-call routines from transcripts; plan-gate refusals (core plan gaps) and guard refusals are in the event log.
## Assumptions (confidence)
## Acceptance criteria
- [x] card grow's miner adds requests from sampo repeats --sequences (top routines with 3+ calls seen in 2+ sessions) and from repeated plan-gate refusal kinds, each request naming its source and count, deduped against existing cards and earlier requests — verify with `python3 plugin/tests/run.py test_cardmine -k Repeats`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] red tests with a fixture repeats output and plan-gap events
2. [x] extend cardmine to read both sources; cap per run; dedupe with cardauthor.covered
3. [x] doc row
## Resume here
## Docs impact
docs/map/files-lib-4.md (the `fmcardmine` row)
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_cardmine -k Repeats` → ✗ exit 1 · Ran 13 tests in 10.7s (1 jobs, 16 at a time; slowest: Repeats 0s; cpu 4.6 s; waited 6 s of 11 s wall for a slot (52%), 6 s summed over jobs) / FAILED (1 classes: test_cardmine.Repeats) [ran] [tree 73513bdd029e] [world c30dcdb9a4] (2026-11-22T16:28:45Z)
- (step 2) `python3 plugin/tests/run.py test_cardmine` → exit 0 · Ran 13 tests in 10.0s (1 jobs, 16 at a time; slowest: Repeats 0s; cpu 8.4 s); 30 more green in the cache / OK [ran] [tree 59616ee41e05] [world c30dcdb9a4] (2026-11-22T16:30:12Z)
- (ac 1) `python3 plugin/tests/run.py test_cardmine -k Repeats` → exit 0 · Ran 13 tests in 1.5s (1 jobs, 16 at a time; slowest: Repeats 0s; cpu 1.2 s) / OK [ran] [tree cd3c1aa1344b] [world c30dcdb9a4] (2026-11-22T16:34:30Z)
- (step 3) `python3 plugin/tests/run.py test_docs` → exit 0 · Ran 27 tests in 17.3s (8 jobs, 16 at a time; slowest: DocsProof 3s, TaskLifecycle 1s, BoardClose 1s; cpu 15.3 s); 99 more green in the cache / OK [ran] [tree cd3c1aa1344b] [world c30dcdb9a4] (2026-11-22T16:34:48Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree cd3c1aa1344b] (2026-11-25T23:54:08Z)
- (ac 1) `python3 plugin/tests/run.py test_cardmine -k Repeats` → exit 0 · Ran 13 tests in 1.6s (1 jobs, 16 at a time; slowest: Repeats 0s; cpu 1.2 s) / OK [ran] [tree 6966dd69def8] [world c30dcdb9a4] (2026-11-26T00:09:35Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 8b450a344)` → as recorded before the merge, after lane tip 8b450a344 [tree 6966dd69def8] (2026-11-26T00:09:35Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 8b450a344)` → as recorded before the merge, after lane tip 8b450a344 [tree 6966dd69def8] (2026-11-26T00:09:35Z)
## Log
- 2026-11-22T16:25:52Z created
- 2026-11-22T16:25:55Z set priority=urgent
- 2026-11-22T16:25:56Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5887.builder.md
- 2026-11-22T16:26:29Z focused
- 2026-11-22T16:26:29Z predicted from its closes: 4 min, 1 attempt(s)
- 2026-11-22T16:35:02Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T17:54:36Z merged worktree-agent-ad4c286f731c344bc in merge train
- 2026-11-26T00:09:47Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-26T00:09:56Z done
- 2026-11-26T00:09:56Z land: close commit pending
- 2026-11-26T00:10:10Z committed 4343f785d (1 file)
- 2026-11-26T00:10:14Z land: close committed
- 2026-11-26T00:10:15Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ad4c286f731c344bc
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5736 [FEATURE M, active, 3 steps] `sampo measure cpu-per-lane`: CPU core-minutes per merged lane each day, split by where…
- T-3921 [FEATURE M, done, 1 steps] T-3867 part 1: sampo repeats --sequences mines multi-call routines (3+ tool calls repeated across sessions, main and subagents) from th…
- T-4920 [FEATURE M, done, 2 steps] T-4838 part B: cardmine turns pick misses, failed bench scenarios, repeated fixes and repeated tool-call sequences into card requests —…
- decision 2026-11-04: T-2851 andon: 12's art ports through one repeatable transform (art colour tokens, easing tokens, generated classes, no-preference blocks, finite loo…
- similar past tasks were M: consider --tier M
## Close fields
CHANGELOG: card grow now mines the sessions' own repeated chores as card requests: `sampo repeats --sequences` routines, repeated plan-gate refusal kinds and forgiven guard refusals, each naming its source and count (T-5887).
TITLE: Card requests from repeated routines, plan-gate refusals and guard false refusals (T-5887)
LESSON: A miner that reads only one kind of record asks only for what that record shows; point it at the records of each kind of work, and add the missing event first when the work leaves none.
NUMBERS: none: the card count and call counts change only when `card grow` next runs.
DOCS: docs/map/files-lib-4.md (the `fmcardmine` row)
## Measurements
none: the card count and call counts change only when `card grow` next runs.
## Lessons
- A miner that reads only one kind of record asks only for what that record shows; point it at the records of each kind of work, and add the missing event first when the work leaves none.
## Files touched
- plugin/lib/sampo/cardmine.py
- plugin/tests/test_cardmine.py
