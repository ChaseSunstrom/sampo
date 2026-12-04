---
id: T-4585
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-13T19:04:22Z
updated: 2026-11-14T02:12:53Z
builder_model: haiku
base: a5dcfc7d0611b64f795cee8e0c8e25b7ea1164d3
base_tree: 9053497bdd4c45af0ec2d990085616e78aa90989
predict_minutes: 35
predict_attempts: 1
plan0_at: 2026-11-14T00:09:55Z
plan0_scope: []
group: Smith task finish refusals
builder_returned: 2026-11-14T00:19:19Z
lane_stop: merged 2026-11-14T01:36:28Z
lane_verified: 04f8bf34703b91cd0883bd3fa395901583caf255
verified: strong
unproven: [docs]
---
# FIX: sampo task finish ran its full gates for about 45 minutes on T-4576 (2026-11-13)…
## Raw request
> FIX: sampo task finish ran its full gates for about 45 minutes on T-4576 (2026-11-13) and only then refused for audits that predate the merge, although the same call carried --lens intent, edge and adversary lines: check the cheap refusals (audits, sections) before the long gate, and count the lenses given in the same close
## Interpretation
Reading 1 (chosen): sampo task finish ran its full gates (about 45 minutes on T-4576, 2026-11-13) and only then refused the close for audits that predate the last merge, although the same call carried --lens intent, edge and adversary lines. Two changes: (a) every refusal finish can decide without running anything (missing or stale audits, missing sections and Close fields, docs and lesson lines) is checked before the long gate, so a close that cannot pass says so in seconds; (b) a --lens line given in the same finish call counts as that lens's audit at the current tip for the staleness rule, as the call's own record. Reading 2 (ruled out): drop the staleness rule; an audit of old code is not evidence. Reading 3 (ruled out): only reorder; the lenses in the call would still be refused.
## Assumptions (confidence)
## Acceptance criteria
- [x] sampo task finish with stale or missing audits refuses before any gate or verify command starts, and the same call carrying --lens lines for the lenses it needs counts them at the current tip and goes on to the gates — verify with `python3 plugin/tests/run.py test_finish_cheap_first`
## Non-goals
No weaker close: every check still runs; no change to which lenses a tier needs.
## Approach (options → choice → why)
1) use what exists: finish's refusal checks and its gate call in cli.py (or wherever task finish lives); split the checks into cheap (brief and audit state) and costly (gates, verify runs), run cheap first; record the call's --lens lines as audits before the staleness test. Measure: in a fixture, a finish with stale audits and no lenses refuses with the gate never started (a fake gate command that writes a marker file proves it); the same call with the three --lens lines passes. Likely outcome: a doomed close costs seconds, not 45 minutes; fails if: a cheap check depends on the gate's result (then it stays after, and the test names which). 2) a separate sampo task finish --dry. Likely outcome: callers can pre-check; fails if: nobody calls it. 3) do less: reorder only. Likely outcome: fast refusals; fails if: lenses in the call still refused. Choice 1 (80%).
## Risks and rollback
Risk: a lens line counted that is empty or generic; it must pass the same content rule an audit record passes. Rollback: revert the commit.
## Execution prompt
## Steps
1. [x] read task finish's order of checks and the audit staleness rule; failing tests in plugin/tests/test_finish_cheap_first.py with a marker-writing fake gate
2. [x] cheap refusals first; the call's lenses recorded before the staleness test; help text; map note in a docs/map shard
## Resume here
<!-- auto -->
- 2026-11-14T00:14:22Z step 1/2: read task finish's order of checks and the audit staleness rule; failing tests in plugin/tests/test_finish_cheap_first.py with a marker-writing fake gate
- git: worktree-agent-ad73f33e711bfd4ba; 2 uncommitted: plugin/lib/sampo/cli.py, plugin/tests/test_finish_cheap_first.py
- touched since last checkpoint: plugin/lib/sampo/cli.py, plugin/tests/test_finish_cheap_first.py
## Docs impact
docs/map/files-lib-4.md
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_finish_cheap_first` → ✗ exit 1 · Ran 8 tests in 21.8s (1 jobs, 8 at a time; slowest: FinishCheapFirst 8s; cpu 7.7 s) / FAILED (1 classes: test_finish_cheap_first.FinishCheapFirst) [ran] [tree ed45c703c269] [world c30dcdb9a4] (2026-11-14T00:12:26Z)
- (ac 1) `python3 plugin/tests/run.py test_finish_cheap_first` → exit 0 · Ran 9 tests in 12.7s (9 jobs, 8 at a time; slowest: FinishCheapFirst.test_a_credential_in_the_files_to_commit_is_refused_before_the_gate 2s, FinishCheapFirst.test_the_lens_stays_counted_when_the_tree_moves_after_the_gates 1s, FinishCheapFirst.test_one_missing_lens_is_still_refused_before_the_gate 1s; cpu 9.8 s; waited 20 s for a slot) / OK [ran] [tree af4894336236] [world c30dcdb9a4] (2026-11-14T00:14:22Z)
- (step 1) `python3 plugin/tests/run.py test_finish_cheap_first` → exit 0 · Ran 9 tests in 12.7s (9 jobs, 8 at a time; slowest: FinishCheapFirst.test_a_credential_in_the_files_to_commit_is_refused_before_the_gate 2s, FinishCheapFirst.test_the_lens_stays_counted_when_the_tree_moves_after_the_gates 1s, FinishCheapFirst.test_one_missing_lens_is_still_refused_before_the_gate 1s; cpu 9.8 s; waited 20 s for a slot) / OK [ran] [tree af4894336236] [world c30dcdb9a4] (2026-11-14T00:14:22Z)
- (step 1) `python3 plugin/tests/run.py test_finish_cheap_first` → exit 0 · Ran 0 tests in 2.4s (0 jobs, 8 at a time; slowest: ; cpu 1.3 s); 9 more green in the cache / OK [ran] [tree af4894336236] [world c30dcdb9a4] (2026-11-14T00:15:12Z)
- (step 2) `python3 plugin/tests/run.py test_finish_cheap_first` → exit 0 · Ran 9 tests in 13.6s (9 jobs, 8 at a time; slowest: FinishCheapFirst.test_the_lens_stays_counted_when_the_tree_moves_after_the_gates 2s, FinishCheapFirst.test_an_open_child_is_refused_before_the_gate 2s, FinishCheapFirst.test_the_calls_own_lens_lines_count_at_the_tip_and_the_gate_goes_on 2s; cpu 9.9 s; waited 26 s for a slot) / OK [ran] [tree ab6bfb6738ba] [world c30dcdb9a4] (2026-11-14T00:15:41Z)
- (audit intent) `read the builder's report and the finish order it describes against the 45-minute close refused for stale audits` → pass: refusals decidable from the brief and repo run before the first gate; the call's lenses are re-recorded at the tree the close ends on [tree 9053497bdd4c] (2026-11-14T01:11:12Z)
- (audit edge) `walked: unknown doc in --docs, open child, RESEARCH without Decision, CLEAN without lock, a credential in the commit set, a tree moved by the affected-tests step` → pass: each refuses before a gate starts (marker-file fake gate) or is re-stamped; no check dropped [tree 9053497bdd4c] (2026-11-14T01:11:12Z)
- (audit adversary) `merged the trunk (clean); the builder's final run of test_finish_cheap_first with every finish, close and audit module, test_land_merged and the repo-shape modules` → pass: 486 tests OK, exit 0 [tree 9053497bdd4c] (2026-11-14T01:11:12Z)
- `python3 plugin/tests/run.py test_finish_cheap_first` → ✗ exit 1 · Ran 9 tests in 5.6s (9 jobs, 8 at a time; slowest: FinishCheapFirst.test_the_calls_own_lens_lines_count_at_the_tip_and_the_gate_goes_on 2s, FinishChea … _the_tree_moves_after_the_gates, test_finish_cheap_first.FinishCheapFirst.test_an_open_child_is_refused_before_the_gate, test_finish_cheap_first.FinishCheapFirst.test_a_credential_in_the_files_to_commit_is_refused_before_the_gate, test_finish_cheap_first.FinishCheapFirst.test_a_docs_line_naming_a_missing_doc_is_refused_before_the_gate, test_finish_cheap_first.FinishCheapFirst.test_a_research_close_without_a_decision_is_refused_before_the_gate) (start tree + this task's tests) [ran] [tree 29707a08d8df] [world c30dcdb9a4] (2026-11-14T01:12:43Z)
- `python3 plugin/tests/run.py test_finish_cheap_first` → exit 0 · Ran 0 tests in 1.3s (0 jobs, 8 at a time; slowest: ; cpu 1.1 s); 9 more green in the cache / OK [ran] [tree 29707a08d8df] [world c30dcdb9a4] (2026-11-14T01:12:43Z)
- (ac 1) `python3 plugin/tests/run.py test_finish_cheap_first` → exit 0 · Ran 0 tests in 1.3s (0 jobs, 8 at a time; slowest: ; cpu 1.1 s); 9 more green in the cache / OK [ran] [tree c185f36a5fdb] [world c30dcdb9a4] (2026-11-14T02:04:26Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip d9ea48d1a)` → as recorded before the merge, after lane tip d9ea48d1a [tree c185f36a5fdb] (2026-11-14T02:04:26Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip d9ea48d1a)` → as recorded before the merge, after lane tip d9ea48d1a [tree c185f36a5fdb] (2026-11-14T02:04:26Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip d9ea48d1a)` → as recorded before the merge, after lane tip d9ea48d1a [tree c185f36a5fdb] (2026-11-14T02:04:26Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip d9ea48d1a)` → as recorded before the merge, after lane tip d9ea48d1a [tree c185f36a5fdb] (2026-11-14T02:04:26Z)
## Log
- 2026-11-13T19:04:22Z created
- 2026-11-14T00:09:26Z planned: it has criteria and steps
- 2026-11-14T00:09:29Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4585.builder.md
- 2026-11-14T00:09:55Z focused
- 2026-11-14T00:09:55Z predicted from its closes: 35 min, 1 attempt(s)
- 2026-11-14T01:36:28Z merged worktree-agent-ad73f33e711bfd4ba in merge train
- 2026-11-14T01:56:04Z verified: the full suite is green on 04f8bf347, which contains 04f8bf347
- 2026-11-14T02:12:48Z done
- 2026-11-14T02:12:51Z committed 293747e91 (1 file)
- 2026-11-14T02:12:53Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ad73f33e711bfd4ba
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4391 [FIX S, done, 3 steps] FIX: sampo lane accept --audit takes LENS HOW RESULT, but given two values and a second… — lesson: a fixed-count argparse option can swallo…
- T-4147 [FIX M, active, 4 steps] FIX: sampo task finish refuses one class at a time (64 nothing ran, 28 missing lens, 21…
- T-4286 [FEATURE M, done, 4 steps] FEATURE: sampo lane accept runs the lane's own affected check when its newest affected… — lesson: A recorded result is not a verdict: w…
- decision 2026-11-01: [cites: user steer 2026-11-01: decision on the cold-read rule: keep it, make it reliable (Haiku first, Sonnet decides on FAIL; a FAIL quotes the lin…
- similar finished tasks took 3–4 steps
## Close fields
CHANGELOG: sampo task finish now refuses, before any gate runs, every close it can decide without running anything (a docs line naming a missing doc, an open child, RESEARCH with no Decision, CLEAN with no behaviour lock, a credential in the files to commit), and counts its own --lens lines at the tip the close ends on, so a close no longer fails for stale audits after a 45-minute gate run (T-4585)
TITLE: finish: cheap refusals before the gates; the call's lenses count at the tip (T-4585)
LESSON: Anything decided from the brief and repo alone belongs before the first costly step. State recorded before a long step must be re-judged at the tree the step leaves, or it goes stale.
NUMBERS: none: a doomed close now refuses in about 2 s in the tests; the 45-minute run was not re-measured
DOCS: docs/map/files-lib-4.md
WHY-NOT-CAUGHT: none: no test ran a close whose affected-tests step moved the tree after the audits were recorded.
## Measurements
none: a doomed close now refuses in about 2 s in the tests; the 45-minute run was not re-measured
## Why not caught
none: no test ran a close whose affected-tests step moved the tree after the audits were recorded.
## Lessons
- Anything decided from the brief and repo alone belongs before the first costly step. State recorded before a long step must be re-judged at the tree the step leaves, or it goes stale.
## Files touched
- plugin/tests/test_finish_cheap_first.py
- plugin/lib/sampo/cli.py
- docs/map/files-lib-4.md
