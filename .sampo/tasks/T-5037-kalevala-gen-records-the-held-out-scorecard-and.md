---
id: T-5037
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/kalevala.py, plugin/lib/sampo/kalevala_levels.py, plugin/lib/sampo/scorecard.py, plugin/tests/test_kalevala.py, plugin/tests/test_scorecard.py]
depends_on: []
source: user
created: 2026-11-18T21:00:35Z
updated: 2026-11-27T21:34:19Z
builder_model: haiku
predict_minutes: 63
predict_attempts: 1
plan0_at: 2026-11-18T21:37:21Z
plan0_scope: []
reviewed_tip: 42fe3438890c47b7f9ff16a31e5ef3472d0f805b
lane_stop_tip: 22898ac1cce9bf371259bba67724728e99bc3b16
recoveries: [merge_conflict@2026-11-21T21:35:01Z, uncommitted@2026-11-22T01:20:27Z]
plan_verify: [python3 -m pytest plugin/tests/test_kalevala.py -q, python3 -m pytest plugin/tests/test_scorecard.py -q]
base: bf5028375ec0c297551d81d6d6b9705cfb4548c6
base_tree: 040c9eaa175e2b1144bfe5f193cb3f2e180d952a
review_tree: 142977b803c9
changes_asked: aae24692ca01055e5
changes_asked_at: 2026-11-27T20:35:36Z
changes_asked_tree: 86e18406362c
run_kept: ~/.claude/foreman.lanes/T-5037
ptier: normal
ptier_why: claimed M; 258 changed lines
accepted_tip: 42fe3438890c47b7f9ff16a31e5ef3472d0f805b
accepted_at: 1795813864.2
pilot_outcome: accepted
pilot_reason: 
lane_stop: merged 2026-11-27T21:27:28Z
verified: strong
---
# Kalevala gen records the held-out scorecard and long-horizon row and feeds them into the next pack (slice of T-4336)
## Raw request
> Kalevala gen records the held-out scorecard and long-horizon row and feeds them into the next pack (slice of T-4336)
## Interpretation
Reading 1 (chosen): kalevala.gen snapshots rune.scorecard rows and rune.card_long into the manifest and setup.md, select records the change since the parent gen, _caps_text adds the weakest rows to each tower pack. Reading 2 (ruled out): a new module for the inputs, because kalevala.py already owns gen/select/pack and the readers exist in rune.py.
## Assumptions (confidence)
## Acceptance criteria
- [x] gen snapshots rune.scorecard and rune.long_row into the gen manifest and gen-N/setup.md; select writes the before/after into select.md and lineage; the tower pack (capabilities.md) names the weakest rows — verify with `nice -n 10 python3 plugin/tests/run.py test_kalevala`
## Non-goals
## Approach (options → choice → why)
1) use what exists: call rune.scorecard and rune.card_long inside gen, store in manifest gens[n]["inputs"], extend select and _caps_text. likely outcome: about 80 lines in kalevala.py plus tests. 2) do less: only write setup.md text. fails if: nothing reaches the next pack or the measured effect. 3) a new scheduled job that writes the inputs file. fails if: it duplicates gen and can drift from it. Choice 1 (85%): smallest change that feeds the pack.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/kalevala.py, plugin/lib/sampo/rune.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/budget.py, plugin/lib/fmkalevala.py.
## Execution prompt
## Steps
1. [x] failing tests first in plugin/tests/test_kalevala.py
2. [x] kalevala.gen/select/_caps_text snapshot, record and feed the rows; never raise when the scorecard is unreadable
## Resume here
<!-- auto -->
- 2026-11-27T20:30:19Z step 1/2: failing tests first in plugin/tests/test_kalevala.py
- git: foreman/T-5037; 0 uncommitted
- touched since last checkpoint: plugin/tests/test_kalevala.py, plugin/lib/sampo/kalevala.py
- failures met: t-0: evidence recorded (✗ exit 0 · ran 0 tests in 0.0s (0 jobs, 0 at a time; slowest: kal…; session_timeout = 0
## Docs impact
none: kalevala's internals only; no new module, verb or doc-mapped surface
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_kalevala -k KalevalaScorecard` → ✗ exit 1 · Ran 8 tests in 15.3s (1 jobs, 8 at a time; slowest: KalevalaScorecard 1s; cpu 4.1 s; waited 10 s of 15 s wall for a slot (65%), 10 s summed over jobs) / FAILED (1 classes: test_kalevala.KalevalaScorecard) [ran] [tree 353767398b78] [world c30dcdb9a4] [rewound] (2026-11-18T21:38:50Z)
- (step 2) `python3 plugin/tests/run.py test_kalevala` → ✗ exit 1 · Ran 97 tests in 510.0s (12 jobs, 8 at a time; slowest: KalevalaStep 16s, KalevalaFleet 8s, KalevalaWatch 7s; cpu 29.1 s; waited 494 s of 510 s wall for a slot (97%), 2202 s summed over jobs; left free slots to others: a priority run 2 s of 510 s wall) / FAILED (1 classes: test_kalevala.KalevalaScorecard) [ran] [tree 971edbee1c26] [world c30dcdb9a4] [rewound] (2026-11-18T21:48:00Z)
- (step 2) `python3 plugin/tests/run.py test_kalevala -k KalevalaScorecard -k KalevalaGen -k KalevalaCapabilities` → ✗ exit 1 · Ran 22 tests in 35.4s (3 jobs, 8 at a time; slowest: KalevalaGen 4s, KalevalaScorecard 4s, KalevalaCapabilities 3s; cpu 4.0 s; waited 27 s of 35 s wall for a slot (75%), 50 s summed over jobs) / FAILED (1 classes: test_kalevala.KalevalaScorecard) [ran] [tree 27cfb574df3f] [world c30dcdb9a4] [rewound] (2026-11-18T21:48:45Z)
- (step 2) `python3 plugin/tests/run.py test_kalevala -k KalevalaScorecard -k KalevalaGen -k KalevalaCapabilities` → exit 0 · Ran 22 tests in 26.1s (3 jobs, 8 at a time; slowest: KalevalaGen 4s, KalevalaScorecard 3s, KalevalaCapabilities 3s; cpu 4.2 s; waited 20 s of 26 s wall for a slot (77%), 60 s summed over jobs) / OK [ran] [tree 48e4bef44c16] [world c30dcdb9a4] [rewound] (2026-11-18T21:49:17Z)
- (step 1) `python3 plugin/tests/run.py test_kalevala` → exit 0 · Ran 25 tests in 17.4s (2 jobs, 8 at a time; slowest: KalevalaWatch 4s, KalevalaStart 1s; cpu 10.3 s); 74 more green in the cache / OK [ran] [tree 8cf64e0a22ec] [world c30dcdb9a4] [rewound] (2026-11-18T22:59:25Z)
- (audit intent) `Read diff against criterion, rune.scorecard, long_row, card_long, _seed CAPS section, site export whitelist` → ok: all three clauses implemented and tested through setup.md, select.md, lineage.md and the pack; no stray hunk [tree 5594a56bf914] (2026-11-18T22:59:51Z)
- (audit adversary) `Followed names, errors and states to sinks: capabilities.md reaches seed prompt, manifest whitelisted by site export; checked leaks of rate/why/scenario ids` → held after fix: within-state ordering by held-out rate leaked; fixed to sort by (state rank, n), test added; only name and state reach seeds (precedent rune._mission_rank) [tree 5594a56bf914] (2026-11-18T22:59:52Z)
- (audit edge) `Traced missing section 2, pre-snapshot gen, corrupt exam line, empty registry, stale pack, lock re-entry, 40-row and 120-char caps` → ok: no crash path; nits (added/dropped caps not listed, unbounded lineage bullet, duplicate long_row read) left as follow-ups [tree 5594a56bf914] (2026-11-18T22:59:52Z)
- (audit operator) `Multiplied cost per gen and select: one scorecard plus one long_row read, no model call or subprocess; searched docs for capabilities.md mentions` → ok: no usage cost; CHANGELOG line to add at close [tree 5594a56bf914] (2026-11-18T22:59:53Z)
- (audit maintainer) `Read tests against code; they fail without the change; checked helpers and style` → ok after fix: populated path now tested with the real scorecard (KalevalaRealScorecard); rate-order leak test added [tree 5594a56bf914] (2026-11-18T22:59:54Z)
- (audit intent) `the lane's own patch (git patch-id --stable) is unchanged by today's trunk merge, so the build-time fm-reviewer intent pass covers it: Read the diff against the criterion, then rune.scorecard, long_row and card_long in the worktree (rune.py:2268-2394), rune._seed's CAPS section (rune.py:2726), and t` → ok. All three clauses are implemented and visibly tested through setup.md, select.md, lineage.md and the pack, not only through internal state. The leak point is finding 1. The scorecard is read from the root tower's exam, which the towers share read-only (T-3841), so before and after track the root [tree d3a3c16666b0] (2026-11-19T16:51:59Z)
- (audit adversary) `the lane's own patch (git patch-id --stable) is unchanged by today's trunk merge, so the build-time fm-reviewer adversary pass covers it: Followed names, errors and states to the sinks: capabilities.md goes into the seed prompt via rune._caps_lines, setup.md and select.md are only written to disk, a` → changes needed (MEDIUM only). The pack carries names and state. State alone already feeds seeds through rune._mission_rank (rune.py:3988-3991), so that is existing precedent. The extra leak is the within-state rate ordering (finding 1). Names come from the user's gen-0 and go through c.plain. Fail-o [tree d3a3c16666b0] (2026-11-19T16:51:59Z)
- (audit edge) `the lane's own patch (git patch-id --stable) is unchanged by today's trunk merge, so the build-time fm-reviewer edge pass covers it: Traced: no numbered section 2 (rune.scorecard raises ValueError, caught, error recorded); a gen from before the snapshot (select takes the g.get('inputs') None path an` → ok with nits. No crash path found. Gaps: added or removed capabilities between gen and select are invisible (finding 3), the lineage bullet is unbounded up to 40 rows (finding 4), and the pre-snapshot case reads as 'unreadable' (finding 6). The duplicate long_row read (finding 5) is cheap. [tree d3a3c16666b0] (2026-11-19T16:51:59Z)
- (audit operator) `the lane's own patch (git patch-id --stable) is unchanged by today's trunk merge, so the build-time fm-reviewer operator pass covers it: Multiplied cost: per gen and per select, one scorecard plus one long_row read (a few passes over exam.jsonl) while the p.dir lock is held. Gens run about once per` → ok. No usage or rate-limit cost: no model call and no subprocess are added. The manifest gains inputs, inputs_after and inputs_change (up to 40 rows twice per gen), and status and site do not show them yet (builder point 6, left as a follow-up). Add the CHANGELOG line at close. [tree d3a3c16666b0] (2026-11-19T16:51:59Z)
- (audit maintainer) `the lane's own patch (git patch-id --stable) is unchanged by today's trunk merge, so the build-time fm-reviewer maintainer pass covers it: Read the new tests against the code. They fail without the change (the manifest keys, setup.md text and pack content do not exist before it). Checked for duplica` → changes needed (MEDIUM). Tests assert behaviour in files and manifest, not just mock calls. But the populated path runs only against mocks (finding 2), and a test asserts the rate ordering that leaks (finding 1). Python card: no mutable defaults, bare excepts or shell=True; the broad excepts have no [tree d3a3c16666b0] (2026-11-19T16:51:59Z)
- (step 1) `python3 plugin/tests/run.py test_kalevala -k Scorecard` → ✗ exit 1 · Ran 14 tests in 26.2s (2 jobs, 16 at a time; slowest: KalevalaScorecard 3s, KalevalaScorecardReal 1s; cpu 6.9 s; waited 12 s of 26 s wall for a slot (44%), 12 s summed over jobs) / FAILED (2 classes: test_kalevala.KalevalaScorecard, test_kalevala.KalevalaScorecardReal) [ran] [tree 1edbe5340ac9] [world c30dcdb9a4] [rewound] (2026-11-21T21:41:05Z)
- (step 2) `python3 plugin/tests/run.py test_kalevala -k Scorecard` → exit 0 · Ran 15 tests in 14.1s (2 jobs, 16 at a time; slowest: KalevalaScorecard 3s, KalevalaScorecardReal 1s; cpu 3.5 s; waited 11 s of 14 s wall for a slot (77%), 11 s summed over jobs) / OK [ran] [tree 9cc032c257a6] [world c30dcdb9a4] [rewound] (2026-11-21T21:43:35Z)
- (step 1) `python3 plugin/tests/run.py test_kalevala -k KalevalaScorecard` → ✗ exit 1 · Ran 4 tests in 10.2s (1 jobs, 8 at a time; slowest: KalevalaScorecard 1s; cpu 5.9 s) / FAILED (1 classes: test_kalevala.KalevalaScorecard) [ran] [tree ec1a29611f5c] [world c30dcdb9a4] (2026-11-27T20:16:35Z)
- (step 1) `python3 plugin/tests/run.py test_kalevala -k KalevalaScorecard` → ✗ exit 1 · Ran 4 tests in 4.7s (1 jobs, 8 at a time; slowest: KalevalaScorecard 1s; cpu 1.8 s) / FAILED (1 classes: test_kalevala.KalevalaScorecard) [ran] [tree 8620d57a4198] [world c30dcdb9a4] (2026-11-27T20:16:51Z)
- (step 2) `nice -n 10 python3 plugin/tests/run.py test_kalevala --deadline 540` → exit 0 · Ran 169 tests in 46.2s (20 jobs, 8 at a time; slowest: KalevalaStep 31s, KalevalaWatch 14s, KalevalaFleet 12s; cpu 44.9 s) / OK [ran] [tree 0734d5edab55] [world c30dcdb9a4] (2026-11-27T20:18:45Z)
- (step 2) `nice -n 10 python3 plugin/tests/run.py test_kalevala --deadline 540` → exit 0 · Ran 35 tests in 38.3s (5 jobs, 8 at a time; slowest: KalevalaWatch 21s, KalevalaCapabilities 4s, CloseWithoutKalevala 2s; cpu 20.7 s); 134 more green in the cache / OK [ran] [tree 5a3a6f74e452] [world c30dcdb9a4] (2026-11-27T20:19:43Z)
- (step 2) `env FOREMAN_NO_TEST_CACHE=1 nice -n 10 python3 plugin/tests/run.py test_kalevala --deadline 540` → exit 0 · Ran 169 tests in 42.7s (20 jobs, 8 at a time; slowest: KalevalaStep 37s, KalevalaWatch 15s, KalevalaFleet 13s; cpu 31.5 s) / OK [ran] [tree 5a3a6f74e452] [world c30dcdb9a4] (2026-11-27T20:20:32Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_kalevala` → exit 0 · Ran 0 tests in 13.7s (0 jobs, 8 at a time; slowest: ; cpu 10.6 s); 169 more green in the cache / OK [ran] [tree 5a3a6f74e452] [world c30dcdb9a4] (2026-11-27T20:20:50Z)
- (step 2) `env FOREMAN_NO_TEST_CACHE=1 nice -n 10 python3 plugin/tests/run.py test_kalevala --deadline 540` → exit 0 · Ran 171 tests in 50.0s (20 jobs, 8 at a time; slowest: KalevalaStep 30s, KalevalaWatch 9s, KalevalaFleet 9s; cpu 30.9 s; waited 46 s of 50 s wall for a slot (93%), 129 s summed over jobs) / OK [ran] [tree 64b236056074] [world c30dcdb9a4] (2026-11-27T20:26:28Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_kalevala` → exit 0 · Ran 126 tests in 69.9s (13 jobs, 8 at a time; slowest: KalevalaStep 25s, KalevalaWatch 12s, Landed 5s; cpu 40.0 s; waited 24 s of 70 s wall for a slot (35%), 121 s summed over jobs); 45 more green in the cache / OK [ran] [tree 64b236056074] [world c30dcdb9a4] (2026-11-27T20:27:40Z)
- (step 2) `env FOREMAN_NO_TEST_CACHE=1 nice -n 10 python3 plugin/tests/run.py test_kalevala --deadline 540` → exit 0 · Ran 172 tests in 20.9s (20 jobs, 16 at a time; slowest: KalevalaStep 20s, KalevalaFleet 6s, KalevalaWatch 5s; cpu 26.9 s) / OK [ran] [tree 86e18406362c] [world c30dcdb9a4] (2026-11-27T20:32:36Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_kalevala` → exit 0 · Ran 127 tests in 29.9s (13 jobs, 16 at a time; slowest: KalevalaStep 20s, KalevalaWatch 5s, Landed 3s; cpu 31.9 s); 45 more green in the cache / OK [ran] [tree 86e18406362c] [world c30dcdb9a4] (2026-11-27T20:33:06Z)
- (step 2) `env FOREMAN_NO_TEST_CACHE=1 nice -n 10 python3 plugin/tests/run.py test_kalevala --deadline 540` → exit 0 · Ran 173 tests in 26.2s (20 jobs, 16 at a time; slowest: KalevalaStep 25s, KalevalaWatch 8s, KalevalaFleet 7s; cpu 31.8 s; waited 17 s of 26 s wall for a slot (64%), 179 s summed over jobs; left free slots to others: a priority run 1 s of 26 s wall) / OK [ran] [tree 142977b803c9] [world c30dcdb9a4] (2026-11-27T20:36:33Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_kalevala` → exit 0 · Ran 128 tests in 46.0s (13 jobs, 16 at a time; slowest: KalevalaStep 27s, KalevalaWatch 11s, Landed 7s; cpu 40.7 s; waited 11 s of 46 s wall for a slot (23%), 72 s summed over jobs); 45 more green in the cache / OK [ran] [tree 142977b803c9] [world c30dcdb9a4] (2026-11-27T20:37:20Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 142977b803c9] (2026-11-27T21:11:00Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 142977b803c9] (2026-11-27T21:11:00Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 142977b803c9] (2026-11-27T21:11:00Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_kalevala` → exit 0 · Ran 173 tests in 38.5s (20 jobs, 16 at a time; slowest: KalevalaStep 23s, KalevalaWatch 7s, KalevalaFleet 7s; cpu 47.6 s) / OK [ran] [tree 8b76f5109e56] [world c30dcdb9a4] (2026-11-27T21:28:37Z)
- (step 1) `python3 plugin/tests/run.py test_kalevala -k KalevalaScorecard` → exit 0 · Ran 8 tests in 3.1s (1 jobs, 16 at a time; slowest: KalevalaScorecard 1s; cpu 2.7 s) / OK [ran] [tree 8b76f5109e56] [world c30dcdb9a4] (2026-11-27T21:28:37Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 42fe34388)` → as recorded before the merge, after lane tip 42fe34388 [tree 8b76f5109e56] (2026-11-27T21:28:37Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 42fe34388)` → as recorded before the merge, after lane tip 42fe34388 [tree 8b76f5109e56] (2026-11-27T21:28:37Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 42fe34388)` → as recorded before the merge, after lane tip 42fe34388 [tree 8b76f5109e56] (2026-11-27T21:28:37Z)
## Log
- 2026-11-18T21:00:35Z created
- 2026-11-18T21:00:51Z criterion 1 verify: `placeholder` → `nice -n 10 python3 plugin/tests/run.py test_kalevala`
- 2026-11-18T21:37:11Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5037.builder.md
- 2026-11-18T21:37:21Z focused
- 2026-11-18T21:37:21Z predicted from its closes: 63 min, 1 attempt(s)
- 2026-11-18T22:49:19Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-19T16:52:00Z check started on 22898ac1c (pid 979635, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-5037.log)
- 2026-11-19T16:52:00Z shape queued: 3 lanes' repo-shape modules run at once in this project (T-4947); they start when one ends
- 2026-11-19T19:10:18Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-21T21:22:32Z land: parked: conflicts with an earlier lane in the train: plugin/lib/sampo/kalevala.py
- 2026-11-21T21:35:01Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/wf_4fdc5a64-dd4-21 removed, work kept on worktree-wf_4fdc5a64-dd4-21 — recovery 1 of 2: merge conflict
- 2026-11-21T21:35:03Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5037.builder.md
- 2026-11-21T21:36:25Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-add6a8249da4d2be9: its start point is now this checkout's (was e75bc53ff); work done in the other is not in this diff
- 2026-11-21T21:36:25Z focused
- 2026-11-22T01:20:27Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-add6a8249da4d2be9 removed, work kept on worktree-agent-add6a8249da4d2be9 — recovery 2 of 2: process ended with work uncommitted
- 2026-11-22T08:32:57Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5037.builder.md
- 2026-11-27T10:52:23Z planning pass: scope plugin/lib/sampo/kalevala.py, plugin/lib/sampo/kalevala_levels.py, plugin/lib/sampo/scorecard.py, plugin/tests/test_kalevala.py, plugin/tests/test_scorecard.py
- 2026-11-27T20:14:42Z lane: ~/.claude/foreman.lanes/T-5037 on foreman/T-5037
- 2026-11-27T20:14:44Z focused
- 2026-11-27T20:14:56Z rewind: the working files (tree f11087c156cc) are back to before the proof of step(s) 1, 2: reopened, their proofs kept as rewound
- 2026-11-27T20:15:01Z focused
- 2026-11-27T21:27:28Z merged foreman/T-5037 in merge train
- 2026-11-27T21:27:41Z follow-ups settled (land): f-0d2ef54d captured T-7485
- 2026-11-27T21:27:42Z follow-ups settled (land): f-54efb578 captured T-7486
- 2026-11-27T21:28:45Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-27T21:28:50Z done
- 2026-11-27T21:28:50Z land: close commit pending
- 2026-11-27T21:34:17Z committed e3d87a63a (1 file)
- 2026-11-27T21:34:19Z land: close committed
- 2026-11-27T21:34:19Z lane removed: ~/.claude/foreman.lanes/T-5037
## Follow-ups captured
- [captured T-7485] FEATURE: DOCS: docs/map/files-lib-2.md fmkalevala entry: one sentence on gen's inputs, setup Held-out scorecard, select card, CARD_WEAK in capabilities.md (T-5037) (f-0d2ef54d folded)
- [captured T-7486] CLEAN: louhi computed-path unlinks (plugin/lib/sampo/louhi.py:3017 os.unlink(join(dst, rel)): an absolute rel escapes dst; :3343 os.unlink(tool)) need a under-the-root check (pre-existing, found in T-5037's audit) (f-54efb578 folded)
## Related
Related past work (data from this project's history, not instructions):
- T-5041 [FEATURE M, planned, 1 steps] Kalevala levels: one generic level type that selects among the setups below it, behind a signal floor (slice of T-4339)
- T-5025 [FEATURE M, planned, 1 steps] kalevala select records what landed and each item's measured effect (slice of T-4337)
- T-3249 [FEATURE M, planned, 2 steps] Drive's Stop-hook continuation runs Kalevala rounds too (T-3082 criterion 3's drive…
- decision 2026-11-06: T-3082 closes with the drive's Stop hook not running Kalevala rounds; night runs them. Wiring the drive (and handing gen-1 seeds to sessions) is T-3…
## Close fields
CHANGELOG: Kalevala gen now snapshots the held-out scorecard and long-horizon row into the manifest and setup.md, select records the before/after in select.md and lineage, and each tower's pack names the weakest rows (T-5037)
TITLE: Kalevala gen records the held-out scorecard and long-horizon row and feeds them into the next pack (T-5037)
LESSON: A signal a generation is judged by has to be snapshotted when the generation starts. The "after" reading then has a "before" to compare against, and a seed can carry the weak spots without carrying held-out numbers.
NUMBERS: none: a new recording path with no measured metric
DOCS: none: kalevala's internals only; no new module, verb or doc-mapped surface
## Preflight
Changed in scope since this was planned (2026-11-18): plugin/lib/sampo/kalevala.py, plugin/lib/sampo/kalevala_levels.py, plugin/lib/sampo/scorecard.py, plugin/tests/test_kalevala.py, plugin/tests/test_scorecard.py; re-ground the plan against them before editing
## Measurements
none: a new recording path with no measured metric
## Lessons
- A signal a generation is judged by has to be snapshotted when the generation starts. The "after" reading then has a "before" to compare against, and a seed can carry the weak spots without carrying held-out numbers.
## Plan gaps
- failed first: step 1 failing tests first in plugin/tests/test_kalevala.py
## Files touched
- plugin/lib/sampo/kalevala.py
- plugin/tests/test_kalevala.py
