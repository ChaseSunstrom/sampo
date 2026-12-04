---
id: T-6026
type: PERFORMANCE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-22T23:35:46Z
updated: 2026-11-23T00:33:20Z
asked: derived
builder_model: sonnet
base: 132df34c49a2dcc6f6c75b5671900273a9477a18
base_tree: 79880b3e9c745b3afa945b0a2b882ff11fb44277
predict_minutes: 20
predict_attempts: 1
plan0_at: 2026-11-22T23:58:22Z
plan0_scope: []
pilot_for: 2026-11-23T00:20:28Z
pilot_done_for: 2026-11-23T00:20:28Z
pilot_done_tip: 4ed42b600574b1bdc20a4cdc8f04e530d81de991
pilot_outcome: changes
builder_returned: 2026-11-23T00:20:28Z
review_tree: e9f4f4e2fe30
pilot_tip: 4ed42b600574b1bdc20a4cdc8f04e530d81de991
reviewed_tip: 4ed42b600574b1bdc20a4cdc8f04e530d81de991
ptier: small
ptier_why: claimed S
accepted_tip: 4ed42b600574b1bdc20a4cdc8f04e530d81de991
accepted_at: 1795393513.4
lane_stop: merged 2026-11-23T00:32:47Z
verified: strong
unproven: [docs, meaning, perf-typed]
---
# PERF: the close refuses a docs-impact line that names a bare file name ('planning.md',…
## Raw request
> PERF: the close refuses a docs-impact line that names a bare file name ('planning.md', 'references/audit.md', 'fm-reproducer.md') and already prints the one real match with a '?': resolve it to that path when exactly one file matches, and record the resolved path; three tasks were left for a hand close by this alone at 17:35
## Interpretation
The close refuses a docs-impact line naming a bare file name ('planning.md', 'references/audit.md', 'fm-reproducer.md') even when it already prints the one real match with a '?'; three tasks were left for a hand close by this alone at 17:35. Reading 1 (chosen): when exactly one tracked file matches the bare name (or the path suffix), the close resolves it, records the resolved path in the brief and goes on; zero or several matches still refuse, naming them. Reading 2: accept any bare name unchecked; ruled out, docs-impact must name a real file.
## Assumptions (confidence)
## Acceptance criteria
- [x] a docs-impact line naming a bare file name or path suffix with exactly one tracked match is resolved to that path, recorded in the brief, and the close goes on; zero or several matches refuse and name the candidates — verify with `python3 plugin/tests/run.py test_docsdrift -k DocsImpactResolve`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: the close's docs-impact check already finds the match it prints with '?'; resolve on a single match (git ls-files suffix match), rewrite the brief's Docs impact line to the full path and log it. 2) Fuzzy-match on basename similarity. fails if: wrong file silently chosen. 3) Do less: better message only. fails if: the hand closes remain. Choice 1 (85%).
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first: one match resolved and recorded, none refused, two refused with both named; find the module that tests the docs-impact close check (grep plugin/tests) and fix the verify with sampo task ac ID edit 1 --verify if not test_close
2. [x] resolve the single match in the close's docs-impact check
## Resume here
<!-- auto -->
- 2026-11-23T00:13:39Z step 1/2: test-first: one match resolved and recorded, none refused, two refused with both named; find the module that tests the docs-impact close check (grep plugin/tests) and fix the verify with sampo task ac ID edit 1 --verify if not test_close
- git: worktree-agent-a3dab8ffdae1e4923; 1 uncommitted: ANDON.md
- touched since last checkpoint: plugin/lib/sampo/cli.py, plugin/lib/sampo/docs.py, plugin/tests/test_docsdrift.py, docs/map/ops-5.md, ANDON.md
## Docs impact
docs/map/ops-5.md (the T-4148 line)
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_close -k DocsImpactResolve` → ✗ exit 1 · run.py: no test matches test_close with -k DocsImpactResolve [ran] [tree 10f6cf353777] [world c30dcdb9a4] (2026-11-22T23:59:36Z)
- (step 1) `python3 plugin/tests/run.py test_docsdrift -k DocsImpactResolve` → ✗ exit 1 · Ran 8 tests in 3.0s (1 jobs, 16 at a time; slowest: DocsImpactResolve 1s; cpu 1.4 s) / FAILED (1 classes: test_docsdrift.DocsImpactResolve) [ran] [tree 43192a0c3b99] [world c30dcdb9a4] (2026-11-23T00:00:54Z)
- (ac 1) `python3 plugin/tests/run.py test_docsdrift -k DocsImpactResolve` → exit 0 · Ran 8 tests in 2.5s (1 jobs, 16 at a time; slowest: DocsImpactResolve 1s; cpu 1.4 s) / OK [ran] [tree 80e335a71167] [world c30dcdb9a4] (2026-11-23T00:01:26Z)
- (ac 1) `python3 plugin/tests/run.py test_docsdrift -k DocsImpactResolve` → exit 0 · Ran 9 tests in 3.9s (1 jobs, 16 at a time; slowest: DocsImpactResolve 2s; cpu 2.4 s) / OK [ran] [tree 9fedf0290204] [world c30dcdb9a4] (2026-11-23T00:02:11Z)
- (step 2) `python3 plugin/tests/run.py test_docsdrift test_round_i test_finish_refusal_round test_close_gates test_hand_close_covered test_cli` → exit 0 · Ran 15 tests in 38.6s (13 jobs, 16 at a time; slowest: Journey 3s, Sample 2s, GenesisStep 1s; cpu 29.3 s); 298 more green in the cache / OK [ran] [tree 9fedf0290204] [world c30dcdb9a4] (2026-11-23T00:07:02Z)
- (step 2) `python3 plugin/tests/run.py test_docsdrift test_round_i test_finish_refusal_round test_close_gates test_hand_close_covered test_cli` → exit 0 · Ran 262 tests in 178.3s (175 jobs, 16 at a time; slowest: TaskLifecycle 21s, PostMergeProof.test_post_merge_proof_is_for_the_exact_names_command_only 12s, PostMergeProof.test_post_merge_red_pending_running_or_reverted_proves_nothing 8s; cpu 210.8 s; waited 144 s of 178 s wall for a slot (81%), 1970 s summed over jobs; left free slots to others: a priority run 5 s of 178 s wall); 52 more green in the cache / OK · files changed during the run [ran] [tree 1cd2336e9831] [world c30dcdb9a4] (2026-11-23T00:13:14Z)
- (step 2) `python3 plugin/tests/run.py test_docsdrift test_close_gates test_hand_close_covered test_finish_refusal_round` → exit 0 · Ran 0 tests in 12.6s (0 jobs, 16 at a time; slowest: ; cpu 11.3 s); 98 more green in the cache / OK [ran] [tree e9f4f4e2fe30] [world c30dcdb9a4] (2026-11-23T00:19:33Z)
- (ac 1) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_docsdrift -k DocsImpactResolve` → exit 0 · Ran 11 tests in 14.8s (1 jobs, 16 at a time; slowest: DocsImpactResolve 3s; cpu 2.8 s; waited 10 s of 15 s wall for a slot (70%), 10 s summed over jobs) / OK [ran] [tree e9f4f4e2fe30] [world c30dcdb9a4] (2026-11-23T00:20:10Z)
- (audit self) `pilot self lens read the fix-round tip 4ed42b600` → 4 LOW only: ambiguous one-touched/one-untouched match refusing is the intended fail-closed rule; non-ASCII names, .md inside a longer token and duplicated test helpers captured as a follow-up [tree e9f4f4e2fe30] (2026-11-23T00:25:11Z)
- (ac 1) `python3 plugin/tests/run.py test_docsdrift -k DocsImpactResolve` → exit 0 · Ran 11 tests in 4.1s (1 jobs, 16 at a time; slowest: DocsImpactResolve 3s; cpu 2.6 s) / OK [ran] [tree 261ce7a8aa68] [world c30dcdb9a4] (2026-11-23T00:33:06Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 4ed42b600)` → as recorded before the merge, after lane tip 4ed42b600 [tree 261ce7a8aa68] (2026-11-23T00:33:06Z)
## Log
- 2026-11-22T23:35:46Z created
- 2026-11-22T23:56:28Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6026.builder.md
- 2026-11-22T23:58:22Z focused
- 2026-11-22T23:58:22Z predicted from its closes: 20 min, 1 attempt(s)
- 2026-11-23T00:00:55Z criterion 1 verify: `python3 plugin/tests/run.py test_close -k DocsImpactResolve` → `python3 plugin/tests/run.py test_docsdrift -k DocsImpactResolve`
- 2026-11-23T00:14:30Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, lenses
- 2026-11-23T00:14:32Z lane pilot: not awaiting a merge (still running, parked, or its last merge failed)
- 2026-11-23T00:20:28Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-23T00:32:47Z merged worktree-agent-a3dab8ffdae1e4923 in merge train
- 2026-11-23T00:33:10Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-23T00:33:13Z done
- 2026-11-23T00:33:13Z land: close commit pending
- 2026-11-23T00:33:20Z committed 38fcd6cd2 (1 file)
- 2026-11-23T00:33:20Z land: close committed
- 2026-11-23T00:33:20Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a3dab8ffdae1e4923
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5715 [PERFORMANCE M, active, 3 steps] Close and accept audits read the process tier
- T-4487 [FIX M, done, 3 steps] Every lane the land merged on 2026-11-12 was left for a hand close for 'audit missing:… — lesson: A check that predicts a later gate must r…
- T-4606 [FIX M, done, 1 steps] Sampo task audit run from inside a lane worktree printed only 'Next: sampo next' and… — lesson: A refusal's last line is the one a pipe or …
- decision 2026-11-14: [confidence: 90%] Snapshot before a one-way step: reproduce the refused close for a lane-built CLEAN task; failing tests in plugin/tests/test_lane_b…
- similar past tasks were M: consider --tier M
- similar finished tasks took 1–3 steps
## Close fields
CHANGELOG: The close resolves a docs-impact bare file name or path suffix to its one doc the task touched and writes that path into the brief, so such a lane no longer waits for a hand close (T-6026).
TITLE: PERF: the close takes the one touched doc a bare name or path suffix names (T-6026)
LESSON: A check that prints the one match it found must act on that answer, and a 'changed by this task' test must count the lane's own commits, not only the diff against HEAD.
NUMBERS: none: a refusal count needs the lane's close log, which this lane does not measure
DOCS: docs/map/ops-5.md (the T-4148 line)
LENSES: cost: per close, the same git calls plus one task_base cat-file pair, small across ~100 agents; error: a git failure refuses (fails closed), a non-hex base falls back to HEAD; races: the check runs before the lock and the write reuses that text; test: the DocsImpactResolve bare-name test (fails on the HEAD-based touched check); input: impact text is matched only against tracked paths, and the base must be hex.
## Measurements
none: a refusal count needs the lane's close log, which this lane does not measure
## Lessons
- A check that prints the one match it found must act on that answer, and a 'changed by this task' test must count the lane's own commits, not only the diff against HEAD.
## Plan gaps
- failed first: step 1 test-first: one match resolved and recorded, none refused, two refused with both named; find the mo…
## Files touched
- plugin/tests/test_docsdrift.py
- plugin/lib/sampo/docs.py
- plugin/lib/sampo/cli.py
- docs/map/ops-5.md
- ANDON.md
