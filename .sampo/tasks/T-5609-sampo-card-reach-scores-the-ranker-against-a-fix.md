---
id: T-5609
type: FEATURE
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-22T06:07:16Z
updated: 2026-11-22T20:30:04Z
builder_model: sonnet
base: 5d98f2aaf8180c24b3f45abdfcdd82a234ac68c4
base_tree: 13acb7d4a03abc4cf4d1e5f23eae367a45bfbd57
predict_minutes: 63
predict_attempts: 1
plan0_at: 2026-11-22T06:30:44Z
plan0_scope: []
review_tree: f97ca461c89a
builder_returned: 2026-11-22T07:12:45Z
reviewed_tip: a99d864ed5562685aeb8fc15ee29758f35486960
accepted_at: 1795356593.8
lane_stop_tip: aa27c28cb5ab30919dc48dafc8c54a7273d15556
recoveries: [merge_conflict@2026-11-22T08:50:08Z]
pilot_for: 2026-11-22T07:12:45Z
lane_stop: merged 2026-11-22T15:10:09Z
ptier: normal
ptier_why: claimed M; 5 files; 210 changed lines; no linked test for .fm-scratch/resolve_map.py, plugin/lib/sampo/callcards.py, plugin/lib/sampo/cli.py
verified: strong
unproven: [docs]
---
# `sampo card reach` scores the ranker against a fixed set (each card's own examples, held…
## Raw request
> FEATURE: `sampo card reach` scores the ranker against a fixed set (each card's own examples, held out one at a time, plus the filed pick misses) and prints hit-at-1, hit-at-3 and the cards no phrasing reaches, so a description or ranker change cannot lower the number unseen
> CONTEXT: the user 2026-11-22: "read all of your past tool calls and turns and all of the other sessions too, and see how we can automate as much as possible with cards, hooks, etc. So you dont get fed unnecessary context and waste turns, same with builders" and "I want to hit the pedal to the metal". Mined in ~/.cache/claude-ops/automation-lead.md and automation-sessions.md (savings in input-equivalent tokens a day; the lead spends ~31M a day, kith ~166M).
> CONTEXT: rank (callcards.py:1723) is an idf cosine over each card's name, purpose and examples (scorer :1702, _card_text :1698) floored at LEXICAL_FLOOR 0.15 and reordered by call_stats pass rates (T-4919), with no rows yet so lexical only; scorer's own comment says an embedding ranker replaces it where a local embedder answers. Misses with their text and top scores are filed to state/callcards/requests.jsonl (callcards.py:1739; 35 of its 92 rows carry text) and nothing replays them: grep for reach, hit-at-k or replay in callcards.py finds none. Leakage trap: an example is part of its own card's text, so scoring examples against the full deck is trivially 100%: drop the asked example from its card first.
> CONTEXT: tier S
> DONE-WHEN: `sampo card reach --json` returns hit_at_1, hit_at_3 and an `unreached` list over the held-out examples, and the same input gives the same output twice :: python3 plugin/tests/run.py test_callcards -k reach
## Interpretation
Reading 1 (chosen): 'sampo card reach [--json]' measures the lexical ranker only. For each card with examples and each example E, it removes E from that card's own text, builds the idf scorer over the deck so changed (scorer, callcards.py:1702, gets an optional found= deck so a caller can pass the modified copy; today it reads cards(root) itself), scores E, orders by (-score, name) with no call_stats reorder (rank's pass-rate step at callcards.py:1730 would make the number depend on the probe rows in calls.jsonl), and counts a hit at k when the asked card is in the top k and its score is at or over LEXICAL_FLOOR (callcards.py:61), so a card under the floor counts as missed exactly as pick would say no_card. Output: {n, hit_at_1, hit_at_3, unreached: [cards none of whose examples hit at 3], no_examples: [...], misses: {n, now_fit}} where misses are the filed pick misses (cardauthor.requests, cardauthor.py:114; rows carry text and no expected card), counted as now_fit when today's deck reaches them at the floor. Same input, same output: no clock, no ledger, sorted ties. Reading 2 (ruled out): scoring the examples against the full deck, which the leakage trap makes 100% by construction (an example is part of its own card's text), and an embedding ranker (callcards.py:1702 comment) which is a later task.
## Assumptions (confidence)
## Acceptance criteria
- [x] 'sampo card reach --json' returns hit_at_1, hit_at_3 and an unreached list over the held-out examples, and the same input gives the same output twice and does not change when calls.jsonl rows are added — verify with `python3 plugin/tests/run.py test_callcards -k reach`
## Non-goals
No ranker or description change, no embedding ranker, no use of the call ledger, no card authoring from unreached cards, no gate that fails a build on a lower number (the number is printed first; a gate is a later task).
## Approach (options → choice → why)
Options. 1) leave-one-example-out over the existing lexical scorer, with scorer(root, found=None) the only change to existing code. Fails if: the number moves with calls.jsonl (test writes ledger rows and asserts equal output), differs between two runs, or hit_at_1 is 1.0 on a deck of look-alike cards (a test with two near-twin cards proves held-out text matters). 2) score every example against the full deck. Fails if: it is trivially 100% (the card's own text holds the example). 3) use what exists: replay pick over the filed misses only (cardauthor.requests). Fails if: a miss has no expected card, so it yields no hit rate. 4) do less: print per-card top-3 for a human. Fails if: a ranker or description change still cannot be compared as one number. Choice 1 (86%): measurable, deterministic and a 15-line change; cost is 73 cards x about 5 examples = under 400 scorer builds, each a tokenise of the deck, so the builder times one run and reports seconds in the evidence.
## Risks and rollback
## Execution prompt
## Steps
1. [x] RED first in test_callcards.py: reach tests (keys present, determinism, ledger-independence, a held-out example not scoring 100% on twin cards, a card with no examples listed under no_examples)
2. [x] callcards.py: scorer(root=None, found=None); reach(root) per the Interpretation; cmd_card act reach (text and --json); cli.py:9833 action choices; report the measured hit_at_1 and hit_at_3 for the machine's deck and the run seconds in the evidence
## Resume here
<!-- auto -->
- 2026-11-22T07:11:59Z step 1/2: RED first in test_callcards.py: reach tests (keys present, determinism, ledger-independence, a held-out example not scoring 100% on twin cards, a card with no examples listed under no_examples)
- git: worktree-agent-af6d8bf3b1e91ef64; 3 uncommitted: docs/map/files-lib-4.md, plugin/lib/sampo/callcards.py, plugin/tests/test_callcards.py
- touched since last checkpoint: docs/map/files-lib-4.md
## Docs impact
docs/map/files-lib-4.md (fmcallcards line lists reach [--json]; trimmed two phrases to stay under the 2000-character read limit).
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_callcards -k reach` → ✗ exit 1 · Ran 11 tests in 45.0s (3 jobs, 16 at a time; slowest: Reach 1s, Confinement.test_no_signal_or_ptrace_reaches_another_process_even_without_landlock_scoping 0s, Confinement.test_no_limit_priority_or_sigio_owner_reaches_another_process 0s; cpu 5.7 s; waited 37 s of 45 s wall for a slot (83%), 58 s summed over jobs) / FAILED (1 classes: test_callcards.Reach) [ran] [tree 7fa54687c84b] [world c30dcdb9a4] (2026-11-22T06:34:14Z)
- (step 2) `python3 plugin/tests/run.py test_callcards -k reach` → ✗ exit 1 · Ran 11 tests in 9.0s (3 jobs, 16 at a time; slowest: Reach 3s, Confinement.test_no_signal_or_ptrace_reaches_another_process_even_without_landlock_scoping 1s, Confinement.test_no_limit_priority_or_sigio_owner_reaches_another_process 0s; cpu 3.3 s) / FAILED (1 classes: test_callcards.Reach) [ran] [tree 2765b6d2ac80] [world c30dcdb9a4] (2026-11-22T06:35:16Z)
- (step 2) `python3 plugin/tests/run.py test_callcards -k reach` → exit 0 · Ran 12 tests in 15.6s (3 jobs, 16 at a time; slowest: Reach 2s, Confinement.test_no_limit_priority_or_sigio_owner_reaches_another_process 1s, Confinement.test_no_signal_or_ptrace_reaches_another_process_even_without_landlock_scoping 1s; cpu 2.8 s; waited 11 s of 16 s wall for a slot (73%), 17 s summed over jobs) / OK [ran] [tree 677b3748fbf1] [world c30dcdb9a4] (2026-11-22T06:36:28Z)
- (step 2) `python3 plugin/tests/run.py test_callcards -k reach` → exit 0 · Ran 12 tests in 6.6s (3 jobs, 16 at a time; slowest: Reach 2s, Confinement.test_no_signal_or_ptrace_reaches_another_process_even_without_landlock_scoping 0s, Confinement.test_no_limit_priority_or_sigio_owner_reaches_another_process 0s; cpu 2.7 s) / OK [ran] [tree ee7e65b66238] [world c30dcdb9a4] (2026-11-22T06:37:24Z)
- (step 2) `python3 plugin/tests/run.py test_callcards` → exit 0 · Ran 127 tests in 144.5s (48 jobs, 16 at a time; slowest: Apply 5s, Confinement.test_a_process_left_behind_cant_change_the_checked_output 3s, ModelStep 3s; cpu 33.0 s; waited 129 s of 145 s wall for a slot (89%), 1299 s summed over jobs) / OK [ran] [tree ee7e65b66238] [world c30dcdb9a4] (2026-11-22T06:39:57Z)
- (step 2) `python3 plugin/tests/run.py test_cardauthor` → exit 0 · Ran 30 tests in 118.3s (19 jobs, 16 at a time; slowest: Gate 2s, Author.test_author_keeps_a_rejected_request_with_its_reason_and_last_draft 2s, Grow.test_grow_authors_pending_requests_most_repeated_first_in_batches 1s; cpu 19.6 s; waited 95 s of 118 s wall for a slot (81%), 752 s summed over jobs) / OK [ran] [tree ee7e65b66238] [world c30dcdb9a4] (2026-11-22T06:42:07Z)
- (step 3) `python3 plugin/tests/run.py test_docs -k MapShards` → exit 0 · Ran 4 tests in 4.0s (1 jobs, 16 at a time; slowest: MapShards 0s; cpu 1.1 s) / OK [ran] [tree f97ca461c89a] [world c30dcdb9a4] (2026-11-22T06:46:43Z)
- (step 4) `python3 plugin/tests/run.py test_callcards -k Reach` → exit 0 · Ran 12 tests in 3.4s (1 jobs, 16 at a time; slowest: Reach 2s; cpu 2.1 s) / OK [ran] [tree 856c2d14f1a3] [world c30dcdb9a4] (2026-11-22T07:10:18Z)
- (step 5) `python3 plugin/tests/run.py test_callcards` → exit 0 · Ran 33 tests in 15.3s (2 jobs, 16 at a time; slowest: Chain 5s, CallStats 1s; cpu 12.0 s); 96 more green in the cache / OK [ran] [tree 856c2d14f1a3] [world c30dcdb9a4] (2026-11-22T07:10:40Z)
- (step 6) `python3 plugin/tests/run.py test_docs` → exit 0 · Ran 35 tests in 76.3s (11 jobs, 16 at a time; slowest: DocsProof 4s, TaskLifecycle 1s, BoardClose 1s; cpu 20.7 s; waited 56 s of 76 s wall for a slot (74%), 218 s summed over jobs); 87 more green in the cache; joined 1 (2 tests green in a run beside this one) / OK [ran] [tree 856c2d14f1a3] [world c30dcdb9a4] (2026-11-22T07:11:58Z)
- (audit intent) `re-read criteria against round-1 fix aa27c28cb` → sampo card reach: held-out hit@1 0.76, hit@3 0.89 on the real deck [tree 856c2d14f1a3] (2026-11-22T07:13:53Z)
- (audit adversary) `checked the vacuous test` → two cards share a probe with opposite pass rates; a mutant reading call_stats turns it red [tree 856c2d14f1a3] (2026-11-22T07:13:53Z)
- (audit edge) `walked new tests` → common-word miss not counted; duplicated example held out by value [tree 856c2d14f1a3] (2026-11-22T07:13:54Z)
- (audit operator) `read the reach output` → misses now judged at COVER_FLOOR 0.5 [tree 856c2d14f1a3] (2026-11-22T07:13:54Z)
- (audit maintainer) `read _lexical_order` → one ordering shared by rank and reach; docs duplicate removed [tree 856c2d14f1a3] (2026-11-22T07:13:54Z)
- (ac 1) `python3 plugin/tests/run.py test_callcards -k reach` → exit 0 · Ran 15 tests in 3.3s (4 jobs, 16 at a time; slowest: Reach 2s, Confinement.test_no_limit_priority_or_sigio_owner_reaches_another_process 0s, Help 0s; cpu 2.9 s) / OK [ran] [tree a672eb7c0049] [world c30dcdb9a4] (2026-11-22T14:09:13Z)
- (audit intent) `recovery merged the accepted branch (aa27c28cb) onto trunk's _index/scorer refactor; test_callcards -k reach 15 OK; test_callcards test_cardauthor 179 OK; shape trio green` → pass: card reach holds examples out by value, shares the lexical order, counts a filed miss as reachable only at COVER_FLOOR [tree a672eb7c0049] (2026-11-22T14:09:51Z)
- (audit adversary) `checked example and request text` → pass: only tokenised, no path taken from them [tree a672eb7c0049] (2026-11-22T14:09:51Z)
- (audit edge) `checked an empty deck and a missing requests file` → pass: None rates, follows cards() and requests(), fails closed [tree a672eb7c0049] (2026-11-22T14:09:51Z)
- (audit operator) `checked cost` → pass: about 0.8 s, read-only, on request [tree a672eb7c0049] (2026-11-22T14:09:52Z)
- (audit maintainer) `read _index, scorer, _lexical_order, reach` → pass: found= added to both, rank and reach share the order; stale fmsteward_dup copy dropped [tree a672eb7c0049] (2026-11-22T14:09:52Z)
- (ac 1) `python3 plugin/tests/run.py test_callcards -k reach` → exit 0 · Ran 15 tests in 1.9s (4 jobs, 16 at a time; slowest: Reach 1s, Confinement.test_no_limit_priority_or_sigio_owner_reaches_another_process 0s, Confinement.test_no_signal_or_ptrace_reaches_another_process_even_without_landlock_scoping 0s; cpu 2.3 s) / OK [ran] [tree 236116c24401] [world c30dcdb9a4] (2026-11-22T18:30:17Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a99d864ed)` → as recorded before the merge, after lane tip a99d864ed [tree 236116c24401] (2026-11-22T18:30:17Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a99d864ed)` → as recorded before the merge, after lane tip a99d864ed [tree 236116c24401] (2026-11-22T18:30:17Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a99d864ed)` → as recorded before the merge, after lane tip a99d864ed [tree 236116c24401] (2026-11-22T18:30:17Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a99d864ed)` → as recorded before the merge, after lane tip a99d864ed [tree 236116c24401] (2026-11-22T18:30:17Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a99d864ed)` → as recorded before the merge, after lane tip a99d864ed [tree 236116c24401] (2026-11-22T18:30:17Z)
## Log
- 2026-11-22T06:07:16Z created
- 2026-11-22T06:27:04Z planned: it has criteria and steps
- 2026-11-22T06:29:37Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5609.builder.md
- 2026-11-22T06:30:44Z focused
- 2026-11-22T06:30:44Z predicted from its closes: 63 min, 1 attempt(s)
- 2026-11-22T06:48:43Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T07:12:46Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-22T08:22:23Z land: parked: conflicts with an earlier lane in the train: docs/map/files-lib-4.md, plugin/lib/sampo/callcards.py, plugin/lib/sampo/cli.py
- 2026-11-22T08:50:08Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-af6d8bf3b1e91ef64 removed, work kept on worktree-agent-af6d8bf3b1e91ef64 — recovery 1 of 2: merge conflict
- 2026-11-22T14:04:45Z set priority=urgent
- 2026-11-22T14:04:48Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5609.builder.md
- 2026-11-22T14:05:38Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a46a0e8e48dbea6ec: its start point is now this checkout's (was 19f47b5ba); work done in the other is not in this diff
- 2026-11-22T14:05:38Z focused
- 2026-11-22T14:09:27Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-22T15:10:09Z merged worktree-agent-a46a0e8e48dbea6ec in merge train
- 2026-11-22T18:30:23Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T18:30:29Z done
- 2026-11-22T18:30:29Z land: close commit pending
- 2026-11-22T20:30:02Z committed 2909f33bc (1 file)
- 2026-11-22T20:30:03Z land: close committed
- 2026-11-22T20:30:04Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a46a0e8e48dbea6ec
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5606 [PERFORMANCE M, planned, 2 steps] `sampo card list` and `--json` stop printing the whole deck: the default is the 12 cards…
- T-5603 [FEATURE M, active, 3 steps] `sampo mcp` serves card_find and card_call (read cards only) so a Claude Code session…
- T-5613 [FEATURE M, planned, 3 steps] Every row in calls.jsonl carries where the call came from (cli, smith, bench, test,…
- decision 2026-11-01: [costly] [cites: user steer 2026-11-01: cross-cutting review, gap map redraw, lean substance, proof before presentation, sealed prediction and blind…
## Close fields
CHANGELOG: sampo card reach scores the lexical ranker on each card's own examples held out one at a time, with hit_at_1, hit_at_3 and unreached cards (T-5609).
TITLE: sampo card reach: how often the ranker finds each card from its own examples (T-5609)
LESSON: a card's example is part of its own card text, so score it only against the deck with that example removed.
NUMBERS: real deck: hit_at_1 0.76 and hit_at_3 0.89 over 292 held-out examples, 0.83 s wall (sampo card reach, measured on this machine).
DOCS: docs/map/files-lib-4.md (fmcallcards line lists reach [--json]; trimmed two phrases to stay under the 2000-character read limit).
## Measurements
real deck: hit_at_1 0.76 and hit_at_3 0.89 over 292 held-out examples, 0.83 s wall (sampo card reach, measured on this machine).
## Lessons
- a card's example is part of its own card text, so score it only against the deck with that example removed.
## Plan gaps
- failed first: step 1 RED first in test_callcards.py: reach tests (keys present, determinism, ledger-independence, a held…
- failed first: step 2 callcards.py: scorer(root=None, found=None); reach(root) per the Interpretation; cmd_card act reach…
## Files touched
- plugin/tests/test_callcards.py
- plugin/lib/sampo/callcards.py
- plugin/lib/sampo/cli.py
- docs/map/files-lib-4.md
- .fm-scratch/resolve_map.py
