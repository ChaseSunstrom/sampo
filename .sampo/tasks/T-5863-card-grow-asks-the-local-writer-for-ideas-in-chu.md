---
id: T-5863
type: FIX
tier: S
status: done
priority: urgent
scope: [plugin/lib/sampo/worksgrow.py, plugin/lib/sampo/ideas.py, plugin/workflows/ideas.js, plugin/tests/test_ideas.py, plugin/tests/test_works_grow.py]
depends_on: []
source: user
created: 2026-11-22T14:49:50Z
updated: 2026-11-27T11:24:32Z
asked: derived
builder_model: haiku
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-22T15:14:12Z
plan0_scope: []
pilot_for: 2026-11-27T10:38:55Z
ptier: risky
ptier_why: sensitive: plugin/lib/sampo/cardauthor.py, plugin/tests/test_cardauthor.py
recoveries: [red_after_merge@2026-11-22T18:59:12Z, run_unfinished@2026-11-27T10:09:34Z]
plan_verify: [python3 plugin/tests/test_works_grow.py, python3 plugin/tests/test_ideas.py]
base: 615ba0f020fcd82a86e9df9dbb68d0a0593761c2
base_tree: 6b2ed21e832fcb73583bf58caf94db1ce36b1514
review_tree: 6dfa7f1ecf84
pilot_started: 1795775553
resolves: [uncommitted@2026-11-27T10:05:16Z, changes_asked@2026-11-27T10:32:34Z]
builder_returned: 2026-11-27T10:38:55Z
returned_tip: 01e316c76aee1150a51f2c69579bd32f49ff4a48
run_kept: ~/.claude/foreman.lanes/T-5863
pilot_tip: 47191b9b559a8e343343c96e77024435b89d569b
pilot_code: d49b21196a3c
pilot_ok: [intent:47191b9b559a8e343343c96e77024435b89d569b, edge:47191b9b559a8e343343c96e77024435b89d569b, operator:47191b9b559a8e343343c96e77024435b89d569b, maintainer:47191b9b559a8e343343c96e77024435b89d569b]
pilot_reason: 
pilot_done_at: 2026-11-27T10:48:05Z
pilot_exc_tip: 47191b9b559a8e343343c96e77024435b89d569b
pilot_exc_tries: 1
pilot_done_for: 2026-11-27T10:38:55Z
pilot_done_tip: 01e316c76aee1150a51f2c69579bd32f49ff4a48
pilot_outcome: accepted
reviewed_tip: 8b6733a79ab706cdf95765d91d6e7031d86ca057
accepted_tip: 8b6733a79ab706cdf95765d91d6e7031d86ca057
accepted_at: 1795776481.3
deferred_to: T-7305
deferred_tree: 6dfa7f1ecf84
lane_stop: merged 2026-11-27T11:23:48Z
verified: strong
---
# card grow asks the local writer for ideas in chunks of 5 and says why a round proposed none (batch 30 proposed 0 in one call, no reason)
## Raw request
> card grow asks the local writer for ideas in chunks of 5 and says why a round proposed none (batch 30 proposed 0 in one call, no reason)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] card grow --batch 30 with a writer that answers only small asks still proposes ideas, and a proposal call that yields nothing names its cause — verify with `python3 plugin/tests/run.py test_cardauthor -k grow_chunks`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] red test with a stub writer that returns [] for asks over 5 ideas
2. [x] chunk the ideas ask; record an empty or unparsable answer as a dropped reason
## Resume here
<!-- auto -->
- 2026-11-27T10:03:36Z steps 2/2 done
- git: foreman/T-5863; 0 uncommitted
## Docs impact
none: no user-facing doc describes the ideas ask size.
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_cardauthor -k grow_chunks` → ✗ exit 1 · Ran 3 tests in 11.4s (1 jobs, 16 at a time; slowest: Propose 1s; cpu 4.8 s) / FAILED (1 classes: test_cardauthor.Propose) [ran] [tree d52ef293f727] [world c30dcdb9a4] (2026-11-22T15:15:27Z)
- (step 1) `python3 plugin/tests/run.py test_cardauthor -k grow_chunks` → ✗ exit 1 · Ran 3 tests in 3.3s (1 jobs, 16 at a time; slowest: Propose 0s; cpu 1.4 s) / FAILED (1 classes: test_cardauthor.Propose) [ran] [tree d52ef293f727] [world c30dcdb9a4] (2026-11-22T15:15:34Z)
- (step 2) `python3 plugin/tests/run.py test_cardauthor -k grow_chunks` → exit 0 · Ran 3 tests in 2.0s (1 jobs, 16 at a time; slowest: Propose 0s; cpu 1.4 s) / OK [ran] [tree 046333889425] [world c30dcdb9a4] [rewound] (2026-11-22T15:16:56Z)
- `python3 plugin/tests/run.py test_cardauthor -k grow_chunks` → ✗ exit 1 · Ran 3 tests in 7.2s (1 jobs, 16 at a time; slowest: Propose 0s; cpu 5.4 s) / FAILED (1 classes: test_cardauthor.Propose) (start tree + this task's tests) [ran] [tree 046333889425] [world c30dcdb9a4] (2026-11-22T15:17:46Z)
- `python3 plugin/tests/run.py test_cardauthor -k grow_chunks` → exit 0 · Ran 3 tests in 2.0s (1 jobs, 16 at a time; slowest: Propose 0s; cpu 1.4 s) / OK [ran] [tree 046333889425] [world c30dcdb9a4] (2026-11-22T15:17:46Z)
- (audit intent) `builder: test_cardauthor -k grow_chunks 3 OK (red first, task prove red then green), test_cardauthor 30 OK, test_left_out test_docs OK, EnvClassified OK` → pass: card grow asks the local writer in chunks of 5 (tonight batch 30 proposed 0, batch 5 proposed 4-5); an empty or unparsable reply names its reason [tree 046333889425] (2026-11-22T15:18:58Z)
- (audit adversary) `read grow's chunk loop` → pass: bounded by ceil(want/5) chunks, stops at the first empty one, keeps one call for authoring [tree 046333889425] (2026-11-22T15:18:59Z)
- (audit edge) `checked an empty list, an unparsable reply, a spent budget` → pass: each leaves a drop reason in the grow line [tree 046333889425] (2026-11-22T15:18:59Z)
- (audit operator) `multiplied calls` → pass: at most one extra local call per 5 ideas; free local writer [tree 046333889425] (2026-11-22T15:18:59Z)
- (audit maintainer) `read IDEA_CHUNK and the merged drop counts` → pass: one constant, drop samples merged across chunks [tree 046333889425] (2026-11-22T15:18:59Z)
- (step 1) `python3 plugin/tests/run.py test_cardauthor -k grow_chunks` → ✗ exit 1 · Ran 3 tests in 6.6s (1 jobs, 16 at a time; slowest: Propose 0s; cpu 6.0 s) / FAILED (1 classes: test_cardauthor.Propose) (start tree + this task's tests) [ran] [tree 964e0286b9de] [world c30dcdb9a4] (2026-11-27T09:59:46Z)
- (step 1) `python3 plugin/tests/run.py test_cardauthor -k grow_chunks` → exit 0 · Ran 3 tests in 1.6s (1 jobs, 16 at a time; slowest: Propose 0s; cpu 1.3 s) / OK [ran] [tree 964e0286b9de] [world c30dcdb9a4] (2026-11-27T09:59:46Z)
- (step 2) `python3 plugin/tests/run.py test_cardauthor` → exit 0 · Ran 36 tests in 10.2s (6 jobs, 16 at a time; slowest: Grow 2s, Author 2s, Gate 1s; cpu 12.2 s; left free slots to others: a priority run 1 s of 10 s wall) / OK [ran] [tree 964e0286b9de] [world c30dcdb9a4] (2026-11-27T09:59:59Z)
- (step 1) `python3 plugin/tests/run.py test_cardauthor -k grow_chunks` → exit 0 · Ran 3 tests in 1.6s (1 jobs, 16 at a time; slowest: Propose 0s; cpu 1.3 s) / OK [ran] [tree 964e0286b9de] [world c30dcdb9a4] (2026-11-27T10:00:02Z)
- (step 1) `python3 plugin/tests/run.py test_cardauthor -k grow_chunks` → ✗ exit 1 · Ran 3 tests in 7.0s (1 jobs, 16 at a time; slowest: Propose 0s; cpu 6.3 s) / FAILED (1 classes: test_cardauthor.Propose) (start tree + this task's tests) [ran] [tree f81b9dbec402] [world c30dcdb9a4] (2026-11-27T10:08:32Z)
- (step 1) `python3 plugin/tests/run.py test_cardauthor -k grow_chunks` → exit 0 · Ran 3 tests in 1.7s (1 jobs, 16 at a time; slowest: Propose 0s; cpu 1.4 s) / OK [ran] [tree f81b9dbec402] [world c30dcdb9a4] (2026-11-27T10:08:32Z)
- (step 2) `python3 plugin/tests/run.py test_cardauthor` → exit 0 · Ran 0 tests in 5.2s (0 jobs, 16 at a time; slowest: ; cpu 4.7 s); 38 more green in the cache / OK [ran] [tree f81b9dbec402] [world c30dcdb9a4] (2026-11-27T10:08:38Z)
- (ac 1) `python3 plugin/tests/run.py test_cardauthor -k grow_chunks` → exit 0 · Ran 3 tests in 1.7s (1 jobs, 16 at a time; slowest: Propose 0s; cpu 1.4 s) / OK [ran] [tree f81b9dbec402] [world c30dcdb9a4] (2026-11-27T10:08:41Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree f81b9dbec402] (2026-11-27T10:11:52Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree f81b9dbec402] (2026-11-27T10:11:53Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree f81b9dbec402] (2026-11-27T10:11:53Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 41f58430be00] (2026-11-27T10:16:22Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 41f58430be00] (2026-11-27T10:16:25Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 41f58430be00] (2026-11-27T10:16:27Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 41f58430be00] (2026-11-27T10:16:28Z)
- (audit self) `read the cardauthor diff at 47191b9b5: IDEA_CHUNK/CATALOGUE_CAP bound the prompt, unparsable and empty replies are now counted drops, reply text passes c.plain` → no issue; the fm-reviewer note T-5863-review's two findings are fixed red-first in 47191b9b5 [tree 41f58430be00] (2026-11-27T10:32:22Z)
- (audit adversary) `a writer reply is untrusted: checked every reply-derived string (request, why, drop sample text and reason) goes through c.plain and c.fit before storage` → no issue: all four paths sanitised and capped [tree 41f58430be00] (2026-11-27T10:32:23Z)
- (audit edge) `empty requests list, non-dict reply, catalogue over 60 cards (joinmore cut)` → no issue: each is a counted drop or a bounded list [tree 41f58430be00] (2026-11-27T10:32:23Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 1d6046dc15c1] (2026-11-27T10:43:04Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 1d6046dc15c1] (2026-11-27T10:43:04Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 1d6046dc15c1] (2026-11-27T10:43:05Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 6dfa7f1ecf84] (2026-11-27T10:47:38Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 6dfa7f1ecf84] (2026-11-27T10:47:39Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 6dfa7f1ecf84] (2026-11-27T10:47:40Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 6dfa7f1ecf84] (2026-11-27T10:47:41Z)
- (audit intent) `fm audit run (findings deferred to T-7305)` → ok [tree 6dfa7f1ecf84] (2026-11-27T10:47:42Z)
- (ac 1) `python3 plugin/tests/run.py test_cardauthor -k grow_chunks` → exit 0 · Ran 3 tests in 2.2s (1 jobs, 16 at a time; slowest: Propose 0s; cpu 1.7 s) / OK [ran] [tree 471f57ab5bbd] [world c30dcdb9a4] (2026-11-27T11:24:08Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 8b6733a79)` → as recorded before the merge, after lane tip 8b6733a79 [tree 471f57ab5bbd] (2026-11-27T11:24:08Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 8b6733a79)` → as recorded before the merge, after lane tip 8b6733a79 [tree 471f57ab5bbd] (2026-11-27T11:24:08Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 8b6733a79)` → as recorded before the merge, after lane tip 8b6733a79 [tree 471f57ab5bbd] (2026-11-27T11:24:08Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 8b6733a79)` → as recorded before the merge, after lane tip 8b6733a79 [tree 471f57ab5bbd] (2026-11-27T11:24:08Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 8b6733a79)` → as recorded before the merge, after lane tip 8b6733a79 [tree 471f57ab5bbd] (2026-11-27T11:24:08Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 8b6733a79)` → as recorded before the merge, after lane tip 8b6733a79 [tree 471f57ab5bbd] (2026-11-27T11:24:08Z)
## Log
- 2026-11-22T14:49:50Z created
- 2026-11-22T15:13:47Z set priority=urgent
- 2026-11-22T15:13:49Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5863.builder.md
- 2026-11-22T15:14:12Z focused
- 2026-11-22T15:14:12Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-22T15:18:05Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-22T16:05:31Z left out of a merge train: its merge turns the repo-shape classes red (test_fast_equiv.Passthrough)
- 2026-11-22T16:05:33Z land: parked: its merge turns the repo-shape classes red (test_fast_equiv.Passthrough)
- 2026-11-22T18:59:12Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a4b0e4c437bd9672b removed, work kept on worktree-agent-a4b0e4c437bd9672b — recovery 1 of 2: red after merge
- 2026-11-22T18:59:13Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5863.builder.md
- 2026-11-27T09:58:38Z planning pass: scope plugin/lib/sampo/worksgrow.py, plugin/lib/sampo/ideas.py, plugin/workflows/ideas.js, plugin/tests/test_ideas.py, plugin/tests/test_works_grow.py
- 2026-11-27T09:58:44Z lane: ~/.claude/foreman.lanes/T-5863 on foreman/T-5863
- 2026-11-27T09:58:45Z focused
- 2026-11-27T09:58:51Z rewind: the working files (tree e5e22c170122) are back to before the proof of step(s) 2: reopened, their proofs kept as rewound
- 2026-11-27T10:08:13Z lane pilot: a headless agent resolved the stopped lane; it returns to the review
- 2026-11-27T10:08:18Z scope: plugin/lib/sampo/cardauthor.py and plugin/tests/test_cardauthor.py hold the chunked ideas ask (the criterion's own test is in test_cardauthor), not in the listed worksgrow/ideas files; the criterion names them
- 2026-11-27T10:09:23Z review handoff: fm-reviewer pass done (research T-5863-review); findings fixed red-first: mine error erasure (test_grow_keeps_the_mine_error_...), reply text plain (test_dropped_samples_...); intent/edge/operator/maintainer lenses as in the research note; committed 15de1a30f; close from the main checkout: sampo task audit T-5863 <lens> ..., then sampo task finish T-5863
- 2026-11-27T10:16:30Z lane pilot: changes needed: adversary after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-27T10:29:46Z lane pilot: reviewed at 47191b9b559a, changes needed: waiting for the builder's next commit
- 2026-11-27T10:38:55Z lane pilot: a headless agent resolved the changes the review asked for; it returns to the review
- 2026-11-27T11:23:48Z merged foreman/T-5863 in merge train
- 2026-11-27T11:23:52Z scope: widened by the lane diff reviewed and merged at tip 8b6733a79 (land)
- 2026-11-27T11:24:13Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-27T11:24:19Z done
- 2026-11-27T11:24:19Z land: close commit pending
- 2026-11-27T11:24:31Z committed bd3965c65 (1 file)
- 2026-11-27T11:24:32Z land: close committed
- 2026-11-27T11:24:32Z lane removed: ~/.claude/foreman.lanes/T-5863
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- decision 2026-11-05: T-2994: grow UI cards on with --batch 2 toward 6,500 so most of the 3,840 UI cells hold a card (today 660 cells, 17%), writer Haiku
- T-3310 [FEATURE M, done, 4 steps] Moons: more and better ideas per hour: parallel generators on every endpoint (local GPU, Jarvis, Haiku), anti-repetition prompts, a kil…
- T-5829 [PERFORMANCE S, active, 1 steps] Card grow's local proposer files requests the fit check rejects: give it the fit rules
- research brainstorm-2026-11-11: Source: `sampo ideas --model local --rounds 4` on the pack with this session's findings; 412 distinct titles (ideas.md in research/brains…
- similar past tasks were M: consider --tier M
- the similar finished task took 4 steps
## Close fields
CHANGELOG: `card grow` asks the local writer for ideas in chunks of 5 instead of one call for the whole batch, and a proposal call that yields nothing now names its cause (empty list or unparsable reply) in the grow line (T-5863).
TITLE: card grow asks for ideas in chunks of 5 and says why a round proposed none (T-5863)
LESSON: Don't ask a small local model for a long list in one call: chunk the ask to the size it answers, and make every empty or unparsable answer leave a named reason so a zero is never silent.
NUMBERS: none: behaviour fix, no metric measured (tests use a fake writer).
DOCS: none: no user-facing doc describes the ideas ask size.
WHY-NOT-CAUGHT: none: no test ran grow with a writer that handles only small asks, and an empty proposal reply left no drop reason; the new `grow_chunks` tests cover both.
## Preflight
Changed in scope since this was planned (2026-11-22): plugin/lib/sampo/ideas.py; re-ground the plan against them before editing
## Measurements
none: behaviour fix, no metric measured (tests use a fake writer).
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Why not caught
none: no test ran grow with a writer that handles only small asks, and an empty proposal reply left no drop reason; the new `grow_chunks` tests cover both.
## Lessons
- Don't ask a small local model for a long list in one call: chunk the ask to the size it answers, and make every empty or unparsable answer leave a named reason so a zero is never silent.
## Files touched
- plugin/lib/sampo/cardauthor.py
- plugin/tests/test_cardauthor.py
