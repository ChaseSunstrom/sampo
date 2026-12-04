---
id: T-6159
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/workset.py, plugin/templates/brief.md, plugin/lib/sampo/cost.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py, plugin/tests/test_lane_brief.py, docs/map]
depends_on: []
source: user
created: 2026-11-23T04:05:16Z
updated: 2026-12-04T00:23:39Z
asked: verbatim
builder_model: haiku
base: 6cb83238f2204ea6dea7cc00345ed47f287f7c07
base_tree: 9381bab070d3d04095d05110147c9a544f58992e
predict_minutes: 40
predict_attempts: 1
plan0_at: 2026-11-23T04:38:00Z
plan0_scope: []
base_note: Calibration: this plan states Choice 75% where FEATURE M closes (863) held on the first finish 96% of the time: 21 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
pilot_for: tip:5d52887b97132a469d319c8e491b3b75a6053e68
review_tree: df7fe76344b8
pilot_tip: 5087351c5d26a4fd222fab8d6ddaad09cdd665a8
pilot_ok: [adversary:5087351c5d26a4fd222fab8d6ddaad09cdd665a8, edge:5087351c5d26a4fd222fab8d6ddaad09cdd665a8, operator:5087351c5d26a4fd222fab8d6ddaad09cdd665a8]
pilot_code: d9e014d6089a
lane_branch: foreman/T-6159
pilot_done_at: 2026-12-03T23:25:43Z
pilot_exc_tip: 5087351c5d26a4fd222fab8d6ddaad09cdd665a8
pilot_exc_tries: 4
pilot_started: 1795741666
resolves: [changes_asked@2026-11-27T01:07:46Z]
changes_asked: lane-pilot
changes_asked_at: 2026-11-27T22:38:24Z
changes_asked_tree: 54ab32786201
pilot_done_for: tip:5d52887b97132a469d319c8e491b3b75a6053e68
pilot_done_tip: 5d52887b97132a469d319c8e491b3b75a6053e68
pilot_outcome: accepted
pilot_reason: 
deferred_to: T-10593
deferred_tree: df7fe76344b8
run_kept: ~/.claude/foreman/.claude/worktrees/agent-a03bb6aa16d588695
reviewed_tip: 415eb2ad7ce4c26f79a58377e70d68099143f42e
ptier: risky
ptier_why: sensitive: sha1(
accepted_tip: 415eb2ad7ce4c26f79a58377e70d68099143f42e
accepted_at: 1796340338.5
parked_tip: 5087351c5d26a4fd222fab8d6ddaad09cdd665a8
parked_for: T-9489
plan_verify: [python3 -m unittest discover -s plugin/tests -p test_bench_swe.py, sampo research show brainstorm-20261130-intelligence]
lane_born: 2026-12-03T05:19:57Z
---
# The brief carries the code, not pointers. The working-set note's line ranges are…
## Raw request
> FEATURE: The brief carries the code, not pointers. The working-set note's line ranges are embedded as the exact code lines, capped at about 6k tokens in all, beside the verify commands' failure output on the base. A Read of an embedded range answers with one line ("lines A-B are in your brief") unless the file changed since. Measure reads per lane (43 today) and first-pass rate per class, and turn it off per class through workset.gate's shape when first-pass drops.
> CONTEXT: the user, 2026-11-22: "I don't want the cost improvements to mainly come from running just local models, but most things being automated, agents not having to do much, etc. so its just cheaper, and faster, etc. while still having better quality, problem solving, thinking (ahead as well)". Measured over 48 h, 146 builder lanes: 113 tool calls and 81 turns per lane. Per lane that is 31 Edits, 43 reads (29 shell, 14 Read), 12 runs of the builder's own tests, 3 runs of the standard scans, and about 14 Sampo bookkeeping calls (task evidence 5.6, sym 3, lease take 2.5, lane start 2, prove 1). Error rates: task evidence 9%, lease take 9%, Write 20% (95 report-file writes refused), and 161 calls to a Grep tool this Claude Code does not provide. On trunk, 15 test classes went red today through merges that passed their own checks (the WHY-NOT-CAUGHT lines of T-6129, T-6145 and T-6157). That cost 3 builder lanes and a refused ship.
> DONE-WHEN: a stub brief embeds its note's ranges as code within the cap, with the failure output; a Read of an embedded unchanged range gets the one-line answer, and a changed file reads normally :: python3 plugin/tests/run.py test_lanes -k BriefCarriesCode
## Interpretation
Builders make about 43 reads per lane (29 shell, 14 Read), many of them re-reading the ranges the working-set note already points at (workset.render prints 'Read: path:A-B (name)' lines). Reading 1 (chosen): render embeds each note range's exact code lines from the base, numbered as Read shows them and capped at about 6k tokens (24 kB) in all, ranges in the note's order, the last one cut at a line boundary with the cut said. They go beside the verify commands' failure output on the base, which T-6158 records. The lane stores which ranges it embedded and each file's blob at base. The PreToolUse Read hook answers a lane session's Read of a range wholly inside an embedded, unchanged range (the file's blob still equal to the base) with one line ('lines A-B of PATH are in your brief, unchanged since base') instead of the read; a changed file, a wider range or a non-lane session reads normally. Reads per lane and first-pass rate are recorded per class, and workset.gate's shape turns embedding off for a class when first-pass drops. Reading 2: embed whole files. Ruled out because files here run to 500-900 kB, and the cap would hold one hunk of one file.
## Assumptions (confidence)
## Acceptance criteria
- [ ] the brief carries the code, not pointers: a stub brief embeds its note's ranges as numbered code lines within the 24 kB cap (the last cut at a line boundary and said), beside the base failure output; a lane session's Read inside an embedded unchanged range gets the one-line answer; a changed file, a wider range and a non-lane session read normally; the Read check is one dict lookup and one blob compare cached per file mtime — verify with `python3 plugin/tests/run.py test_lanes -k BriefCarriesCode`
- [ ] reads per lane and first-pass rate are recorded per class with and without embedding, and a class whose first-pass drops more than 5 points over 20 lanes turns embedding off — verify with `python3 plugin/tests/run.py test_lanes -k BriefCarriesCodeGate`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: workset.explore and render, the note's checked ranges, T-6158's base failure output, hooks.py PreToolUse for Read (T-6125's context budget already intercepts Reads), explore_share for the reads measure, and workset.gate for the per-class switch. It fails if the embedded code is stale or the builder needs more context: only unchanged ranges are answered, any wider or changed read passes, and the gate turns it off when first-pass drops. 2) A summary of each range by a model. It fails because summaries lose the exact text the edits need, and it costs a model call. 3) Do less: embed without the Read answer. It fails because builders re-read anyway and the tokens are paid twice. Choice 1 (75%).
## Risks and rollback
Risk: stale embedded code misleads an edit; only ranges whose blob equals the base are answered, and Edit still reads the real file. Risk: brief size grows by up to 24 kB; it replaces the reads it saves, and the gate turns it off per class. Risk: the Read hook adds latency; one dict lookup and a cached blob compare. Rollback: revert; old briefs keep pointer lines.
Blast radius (sampo graph blast): co-changes docs/map/files-lib-8.md, plugin/tests/test_lane_brief.py, MASTER.md, plugin/lib/fmworkset.py, plugin/lib/sampo/cost.py.
## Execution prompt
## Steps
1. [ ] test-first: BriefCarriesCode and BriefCarriesCodeGate red on trunk  <- CURRENT
2. [ ] workset.render embeds numbered code within the cap; the lane stores the embedded ranges and base blobs; hooks.py PreToolUse answers an unchanged embedded Read with one line
3. [ ] per-class record and gate in workset.gate's shape, reads per lane in the readout; docs/map line
## Resume here
<!-- auto -->
- 2026-11-25T10:12:20Z step 1/3: test-first: BriefCarriesCode and BriefCarriesCodeGate red on trunk
- git: worktree-agent-a03bb6aa16d588695; 3 uncommitted: plugin/lib/sampo/hooks.py, plugin/lib/sampo/workset.py, plugin/tests/test_lanes.py
- touched since last checkpoint: plugin/tests/test_lanes.py, plugin/lib/sampo/workset.py, plugin/lib/sampo/hooks.py
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lanes -k BriefCarriesCode` → ✗ exit 1 · Ran 6 tests in 7.3s (2 jobs, 16 at a time; slowest: BriefCarriesCode 1s, BriefCarriesCodeGate 0s; cpu 5.7 s) / FAILED (2 classes: test_lanes.BriefCarriesCode, test_lanes.BriefCarriesCodeGate) [ran] [tree 341f5e0cd226] [world c30dcdb9a4] (2026-11-23T04:40:08Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k BriefCarriesCode` → exit 0 · Ran 6 tests in 5.5s (2 jobs, 16 at a time; slowest: BriefCarriesCode 1s, BriefCarriesCodeGate 0s; cpu 2.2 s) / OK [ran] [tree 71e753104bb1] [world c30dcdb9a4] [rewound] (2026-11-23T04:42:07Z)
- (step 3) `python3 plugin/tests/run.py test_lanes -k BriefCarriesCodeGate` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: BriefCarriesCodeGate 0s; cpu 1.3 s) / OK [ran] [tree e7b1111648fa] [world c30dcdb9a4] [rewound] (2026-11-23T04:42:36Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k BriefCarriesCode` → exit 0 · Ran 6 tests in 8.5s (2 jobs, 16 at a time; slowest: BriefCarriesCode 1s, BriefCarriesCodeGate 0s; cpu 2.0 s; waited 7 s of 8 s wall for a slot (78%), 9 s summed over jobs) / OK [ran] [tree e7b1111648fa] [world c30dcdb9a4] (2026-11-23T04:42:57Z)
- (step 4) `python3 plugin/tests/run.py test_lanes -k BriefCarriesCode` → ✗ exit 1 · Ran 9 tests in 8.7s (2 jobs, 16 at a time; slowest: BriefCarriesCode 1s, BriefCarriesCodeGate 0s; cpu 2.2 s; waited 6 s of 9 s wall for a slot (66%), 6 s summed over jobs) / FAILED (1 classes: test_lanes.BriefCarriesCode) [ran] [tree c8d1ae4fe0f3] [world c30dcdb9a4] (2026-11-23T04:45:47Z)
- (step 5) `python3 plugin/tests/run.py test_lanes -k BriefCarriesCode` → exit 0 · Ran 9 tests in 8.8s (2 jobs, 16 at a time; slowest: BriefCarriesCode 1s, BriefCarriesCodeGate 0s; cpu 2.3 s; waited 7 s of 9 s wall for a slot (80%), 11 s summed over jobs) / OK [ran] [tree f20a59ab42f1] [world c30dcdb9a4] (2026-11-23T04:46:21Z)
- (step 6) `python3 plugin/tests/run.py test_lanes -k BriefCarriesCodeGate` → exit 0 · Ran 1 tests in 2.2s (1 jobs, 16 at a time; slowest: BriefCarriesCodeGate 0s; cpu 1.2 s) / OK [ran] [tree f20a59ab42f1] [world c30dcdb9a4] (2026-11-23T04:46:41Z)
- (step 7) `python3 plugin/tests/run.py test_lanes -k BriefCarriesCode` → exit 0 · Ran 9 tests in 3.6s (2 jobs, 16 at a time; slowest: BriefCarriesCode 2s, BriefCarriesCodeGate 0s; cpu 2.1 s) / OK [ran] [tree f20a59ab42f1] [world c30dcdb9a4] (2026-11-23T04:47:30Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 270579c64b4e] (2026-11-25T09:23:57Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k BriefCarriesCode` → ✗ exit 1 · run.py: no test matches test_lanes with -k BriefCarriesCode; did you mean -k test_brief_carries_code? [ran] [world c30dcdb9a4] (2026-11-25T10:05:41Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k BriefCarriesCodeGate` → ✗ exit 1 · run.py: no test matches test_lanes with -k BriefCarriesCodeGate [ran] [world c30dcdb9a4] (2026-11-25T10:05:41Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k BriefCarriesCode` → ✗ exit 1 · Ran 19 tests in 12.5s (2 jobs, 16 at a time; slowest: BriefCarriesCode 3s, BriefCarriesCodeGate 0s; cpu 7.2 s) / FAILED (1 classes: test_lanes.BriefCarriesCode) [ran] [tree 53dd07d621f4] [world c30dcdb9a4] (2026-11-25T10:11:38Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k BriefCarriesCode` → ✗ exit 1 · Ran 19 tests in 6.6s (2 jobs, 16 at a time; slowest: BriefCarriesCode 2s, BriefCarriesCodeGate 0s; cpu 3.3 s) / FAILED (1 classes: test_lanes.BriefCarriesCode) [ran] [tree 323e162f6d74] [world c30dcdb9a4] (2026-11-25T10:13:06Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k BriefCarriesCode` → ✗ exit 1 · Ran 19 tests in 5.7s (2 jobs, 16 at a time; slowest: BriefCarriesCode 2s, BriefCarriesCodeGate 0s; cpu 3.0 s) / FAILED (1 classes: test_lanes.BriefCarriesCode) [ran] [tree 313b6d24895d] [world c30dcdb9a4] (2026-11-25T10:13:26Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k BriefCarriesCode` → exit 0 · Ran 19 tests in 4.5s (2 jobs, 16 at a time; slowest: BriefCarriesCode 2s, BriefCarriesCodeGate 0s; cpu 3.4 s) / OK [ran] [tree f48b6b49a1a0] [world c30dcdb9a4] (2026-11-25T10:14:23Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k BriefCarriesCodeGate` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: BriefCarriesCodeGate 0s; cpu 1.2 s) / OK [ran] [tree f48b6b49a1a0] [world c30dcdb9a4] (2026-11-25T10:14:28Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k BriefCarriesCode` → exit 0 · Ran 19 tests in 3.6s (2 jobs, 16 at a time; slowest: BriefCarriesCode 2s, BriefCarriesCodeGate 0s; cpu 3.1 s) / OK [ran] [tree 7f35b2bbc870] [world c30dcdb9a4] [rewound] (2026-11-25T10:14:39Z)
- (step 3) `python3 plugin/tests/run.py test_lanes -k BriefCarriesCodeGate` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: BriefCarriesCodeGate 0s; cpu 1.2 s) / OK [ran] [tree 7f35b2bbc870] [world c30dcdb9a4] [rewound] (2026-11-25T10:14:41Z)
- `python3 plugin/tests/run.py test_lanes -k BriefCarriesCode` → ✗ exit 1 · Ran 19 tests in 11.5s (2 jobs, 16 at a time; slowest: BriefCarriesCode 2s, BriefCarriesCodeGate 0s; cpu 7.6 s) / FAILED (2 classes: test_lanes.BriefCarriesCode, test_lanes.BriefCarriesCodeGate) (start tree + this task's tests) [ran] [tree 7f35b2bbc870] [world c30dcdb9a4] (2026-11-25T10:15:02Z)
- `python3 plugin/tests/run.py test_lanes -k BriefCarriesCode` → exit 0 · Ran 19 tests in 4.7s (2 jobs, 16 at a time; slowest: BriefCarriesCode 3s, BriefCarriesCodeGate 0s; cpu 3.1 s) / OK [ran] [tree 7f35b2bbc870] [world c30dcdb9a4] (2026-11-25T10:15:02Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 0d7260d1c92f] (2026-11-25T10:23:14Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 0d7260d1c92f] (2026-11-25T10:23:14Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 8c2c269fd6ba] (2026-11-25T11:09:53Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree cd6fd6d30c0c] (2026-11-25T11:19:33Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree cd6fd6d30c0c] (2026-11-25T19:15:20Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 533a1d6e7f03] (2026-11-25T19:54:37Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 533a1d6e7f03] (2026-11-25T19:54:38Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 7818e14ff290] (2026-11-25T20:01:48Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree 7818e14ff290] (2026-11-25T20:49:57Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree a2d32d803155] (2026-11-25T20:56:46Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree a2d32d803155] (2026-11-25T21:49:31Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 4fe3e3b2ae18] (2026-11-25T21:54:20Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 4fe3e3b2ae18] (2026-11-26T03:20:16Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree c590d14d4b1e] (2026-11-26T04:04:25Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree c590d14d4b1e] (2026-11-26T04:04:25Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 2d92d1071595] (2026-11-26T22:36:05Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 2d92d1071595] (2026-11-26T22:36:05Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 2d92d1071595] (2026-11-26T22:36:05Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 2d92d1071595] (2026-11-27T01:12:58Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 8d6fb2f0aec6] (2026-11-27T01:19:56Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 8d6fb2f0aec6] (2026-11-27T01:19:56Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree 8d6fb2f0aec6] (2026-11-27T01:20:20Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree 8d6fb2f0aec6] (2026-11-27T01:20:20Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 5959341b6757] (2026-11-27T05:34:50Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 5959341b6757] (2026-11-27T05:34:50Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree cc7bfc0bcfb2] (2026-11-27T08:36:56Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree cc7bfc0bcfb2] (2026-11-27T08:36:57Z)
- (audit intent) `fm audit run (findings deferred to T-7313)` → ok [tree cc7bfc0bcfb2] (2026-11-27T10:50:34Z)
- (audit edge) `fm audit run (findings deferred to T-7313)` → ok [tree cc7bfc0bcfb2] (2026-11-27T10:50:34Z)
- (audit operator) `fm audit run (findings deferred to T-7313)` → ok [tree cc7bfc0bcfb2] (2026-11-27T10:50:35Z)
- (audit intent) `fm audit run (findings deferred to T-7313)` → ok [tree cc7bfc0bcfb2] (2026-11-27T12:51:01Z)
- (audit edge) `fm audit run (findings deferred to T-7313)` → ok [tree cc7bfc0bcfb2] (2026-11-27T12:51:01Z)
- (audit operator) `fm audit run (findings deferred to T-7313)` → ok [tree cc7bfc0bcfb2] (2026-11-27T12:51:02Z)
- (audit intent) `fm audit run (findings deferred to T-7313)` → ok [tree cc7bfc0bcfb2] (2026-11-27T14:20:32Z)
- (audit edge) `fm audit run (findings deferred to T-7313)` → ok [tree cc7bfc0bcfb2] (2026-11-27T14:20:32Z)
- (audit operator) `fm audit run (findings deferred to T-7313)` → ok [tree cc7bfc0bcfb2] (2026-11-27T14:20:32Z)
- (audit intent) `fm audit run (findings deferred to T-7313)` → ok [tree cc7bfc0bcfb2] (2026-11-27T14:27:06Z)
- (audit edge) `fm audit run (findings deferred to T-7313)` → ok [tree cc7bfc0bcfb2] (2026-11-27T14:27:06Z)
- (audit operator) `fm audit run (findings deferred to T-7313)` → ok [tree cc7bfc0bcfb2] (2026-11-27T14:27:06Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree cc7bfc0bcfb2] (2026-11-27T16:12:47Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree cc7bfc0bcfb2] (2026-11-27T16:12:47Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree cc7bfc0bcfb2] (2026-11-27T16:12:48Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree cc7bfc0bcfb2] (2026-11-27T16:12:48Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree 54ab32786201] (2026-11-27T19:37:23Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 54ab32786201] (2026-11-27T19:37:28Z)
- (audit operator) `fm audit run (cached verdict)` → ok [tree 54ab32786201] (2026-11-27T19:37:37Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree 54ab32786201] (2026-11-27T19:37:42Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 54ab32786201] (2026-11-27T22:45:07Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 54ab32786201] (2026-11-27T22:45:07Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 54ab32786201] (2026-11-27T22:45:07Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 54ab32786201] (2026-11-28T02:08:48Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 54ab32786201] (2026-11-28T02:08:48Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 54ab32786201] (2026-11-28T02:08:49Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 54ab32786201] (2026-11-28T02:08:58Z)
- (audit intent) `fm audit run (findings deferred to T-7552)` → ok [tree 54ab32786201] (2026-11-28T02:08:59Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k BriefCarriesCode` → ✗ exit 1 · run.py: no test matches test_lanes with -k BriefCarriesCode; did you mean -k test_brief_carries_code? [ran] [world c30dcdb9a4] (2026-12-03T05:15:35Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k BriefCarriesCodeGate` → ✗ exit 1 · run.py: no test matches test_lanes with -k BriefCarriesCodeGate [ran] [world c30dcdb9a4] (2026-12-03T05:15:35Z)
- (ac 1) `cd ~/.claude/foreman.lanes/T-6159 && nice -n 15 python3 plugin/tests/run.py test_lanes -k BriefCarriesCode 2>&1 | tail -20` → exit 0 · Ran 35 tests in 23.1s (35 jobs, 16 at a time; slowest: BriefCarriesCode.test_the_production_gate_turns_embedding_off_for_a_class_whose_embedded_lanes_fail_first_pass 3s, BriefCarriesCode.test_a_class_whose_embedding_is_off_gets_the_note_as_pointers_and_an_empty_record 1s, BriefCarriesCode.test_the_brief_embeds_the_note_ranges_as_numbered_code_beside_the_note 1s; cpu 18.1 s; waited 19 s of 23 s wall for a slot (83%), 212 s summed over jobs; left free slots to others: a priority run 4 s of 23 s wall) / OK [ran] [tree d0c2a874e2a9] [world c30dcdb9a4] (2026-12-03T13:16:43Z)
- (audit intent) `builder self-review at tip 9e307c71df; lead check: trunk merged, criteria re-run in the lane` → python3 plugin/tests/run.py test_lanes -k BriefCarriesCode: 35 tests OK; -k BriefCarriesCodeGate: 1 OK; intent: embeds note ranges as numbered code within cap, one-line answer for unchanged ranges, per-class gate [tree d0c2a874e2a9] (2026-12-03T13:17:20Z)
- (audit adversary) `builder self-review at tip 9e307c71df; lead check: trunk merged, criteria re-run in the lane` → adversary: read hooks.py diff (_embedded_read/_mark/_span): runs after the Ward credential check, only the session's own lane, first Read passes, answer only when blob equals base; workset embed skips credential-like files and escapes control/format chars; no secfindings file [tree d0c2a874e2a9] (2026-12-03T13:17:20Z)
- (audit edge) `builder self-review at tip 9e307c71df; lead check: trunk merged, criteria re-run in the lane` → edge: symlinked lane realpath, wider range, changed file, non-lane session, empty range and BOM covered by the 35 BriefCarriesCode tests, all OK [tree d0c2a874e2a9] (2026-12-03T13:17:21Z)
- (audit operator) `builder self-review at tip 9e307c71df; lead check: trunk merged, criteria re-run in the lane` → operator: brief embed capped at EMBED_MAX, class gate turns embedding off, reads per lane recorded; tests OK [tree d0c2a874e2a9] (2026-12-03T13:17:21Z)
- (audit maintainer) `builder self-review at tip 9e307c71df; lead check: trunk merged, criteria re-run in the lane` → maintainer: scope held to workset/hooks/lanes/cost plus tests, docs map and CHANGELOG updated [tree d0c2a874e2a9] (2026-12-03T13:17:22Z)
- (ac 1) `cd ~/.claude/foreman.lanes/T-6159 && nice -n 15 python3 plugin/tests/run.py test_lanes -k BriefCarriesCode 2>&1 | tail -8` → exit 0 · Ran 35 tests in 24.9s (35 jobs, 16 at a time; slowest: BriefCarriesCode.test_the_production_gate_turns_embedding_off_for_a_class_whose_embedded_lanes_fail_first_pass 5s, BriefCarriesCode.test_a_class_whose_embedding_is_off_gets_the_note_as_pointers_and_an_empty_record 1s, BriefCarriesCode.test_the_brief_writes_the_record_the_hook_answers_from 1s; cpu 18.3 s; waited 19 s of 25 s wall for a slot (76%), 208 s summed over jobs; left free slots to others: a priority run 4 s of 25 s wall) / OK [ran] [tree be0d7b6e5772] [world c30dcdb9a4] (2026-12-03T21:38:27Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree be0d7b6e5772] (2026-12-03T23:06:14Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree be0d7b6e5772] (2026-12-03T23:06:15Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree df7fe76344b8] (2026-12-03T23:24:13Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree df7fe76344b8] (2026-12-03T23:24:17Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree df7fe76344b8] (2026-12-03T23:24:20Z)
- (audit intent) `fm audit run (findings deferred to T-10593)` → ok [tree df7fe76344b8] (2026-12-03T23:24:25Z)
- (audit operator) `fm audit run (findings deferred to T-10593)` → ok [tree df7fe76344b8] (2026-12-03T23:24:33Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k BriefCarriesCode` → ✗ exit 1 · run.py: no test matches test_lanes with -k BriefCarriesCode; did you mean -k test_brief_carries_code? [ran] [world c30dcdb9a4] (2026-12-04T00:23:39Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k BriefCarriesCodeGate` → ✗ exit 1 · run.py: no test matches test_lanes with -k BriefCarriesCodeGate [ran] [world c30dcdb9a4] (2026-12-04T00:23:39Z)
## Log
- 2026-11-23T04:05:16Z created
- 2026-11-23T04:37:45Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6159.builder.md
- 2026-11-23T04:38:00Z focused
- 2026-11-23T04:38:00Z predicted from its closes: 40 min, 1 attempt(s)
- 2026-11-23T04:44:24Z lane pilot: a git attributes file names a driver: .gitattributes sets merge=sampo-map, which the git config defines (git would run it in the pilot's own calls)
- 2026-11-23T04:47:41Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, lenses
- 2026-11-23T04:47:42Z lane pilot: a git attributes file names a driver: .gitattributes sets merge=sampo-map, which the git config defines (git would run it in the pilot's own calls)
- 2026-11-25T09:49:29Z lane pilot: reviewed at ba6e9dd289a0, changes needed: waiting for the builder's next commit
- 2026-11-25T10:04:39Z steer: round-2: never deny a ranged Read of an embedded range (Claude Code needs the Read before an Edit; a denied Read blocks the edit): let it through and only count it; carry each verify command's base failure output beside the embedded code (the HIGH); cap the embedded code at 8 KB per brief, nearest-to-the-failure ranges first; escape or skip paths with control characters; CHANGELOG and MASTER.md lines
- 2026-11-25T10:04:43Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-aa8622c647c4d0612 removed, work kept on worktree-agent-aa8622c647c4d0612 (forced: the pilot's review ended changes_asked after its fix round; the builder returned long ago (T-6305 class))
- 2026-11-25T10:05:46Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6159.builder.md
- 2026-11-25T10:05:49Z builder stopped: lane None removed (forced: the pilot's review ended changes_asked after its fix round; the builder returned long ago (T-6305 class))
- 2026-11-25T10:06:09Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a03bb6aa16d588695: its start point is now this checkout's (was ac31fc85a); work done in the other is not in this diff
- 2026-11-25T10:06:09Z focused
- 2026-11-25T10:25:47Z lane pilot: not awaiting a merge (still running, parked, or its last merge failed)
- 2026-11-25T12:25:21Z lane pilot: reviewed at f613f4698928, changes needed: waiting for the builder's next commit
- 2026-11-25T19:26:10Z lane pilot: not awaiting a merge (still running, parked, or its last merge failed)
- 2026-11-25T20:31:51Z lane pilot: reviewed at 87c0d84795e2, changes needed: waiting for the builder's next commit
- 2026-11-25T20:52:15Z lane pilot: not awaiting a merge (still running, parked, or its last merge failed)
- 2026-11-25T23:28:27Z lane pilot: reviewed at cb05aec30ab4, changes needed: waiting for the builder's next commit
- 2026-11-26T03:26:29Z lane pilot: not awaiting a merge (still running, parked, or its last merge failed)
- 2026-11-26T07:01:04Z lane pilot: reviewed at bd06f4fbd403, changes needed: waiting for the builder's next commit
- 2026-11-26T22:47:46Z lane pilot: reviewed at 70b049be50ad, changes needed: waiting for the builder's next commit
- 2026-11-26T23:46:26Z lane pilot: reviewed at 70b049be50ad, changes needed: waiting for the builder's next commit
- 2026-11-27T00:32:02Z lane pilot: reviewed at 70b049be50ad, changes needed: waiting for the builder's next commit
- 2026-11-27T01:14:05Z lane pilot: a headless agent resolved the changes the review asked for; it returns to the review
- 2026-11-27T01:22:36Z lane pilot: reviewed at 5087351c5d26, changes needed: waiting for the builder's next commit
- 2026-11-27T01:25:48Z lane pilot: reviewed at 5087351c5d26, changes needed: waiting for the builder's next commit
- 2026-11-27T04:24:54Z lane pilot: reviewed at 5087351c5d26, changes needed: waiting for the builder's next commit
- 2026-11-27T05:33:55Z lane pilot: reviewed at 5087351c5d26, changes needed: waiting for the builder's next commit
- 2026-11-27T19:26:21Z blocked: Red gate: RedFirst.test_a_test_that_arrives_after_the_brief_is_dropped fails ('ready' != 'late') in every full test_lanes run; the test calls brief() before job(), so no brief lands mid-job. That is T-6155's red-first code and test, outside this task; not verified at HEAD (guard blocked the baseline check). Uncommitted fixes kept in the worktree: BriefCarriesCode and BriefCarriesCodeGate pass; WorkingSetReads passes after embedded ranges drop their Read pointer (lanes.read_lines covered=) and the EXPLORER test reference is fixed. Needs T-6155's owner to fix the red-first test, then commit and finish.
- 2026-11-27T19:39:10Z lane pilot: changes needed: intent with no fix round run (the lane holds uncommitted work before the fix session (plugin/lib/sampo/cost.py): the fix commit would take it); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-28T02:09:04Z speed note: 1 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/workset.py: raw = subprocess.run(["git", "-C", root, "show", f"{base}:{rel}"], capture_outp… (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
- 2026-11-28T02:24:19Z left out of a merge train: its merge turns the repo-shape classes red (test_fast_equiv.Passthrough)
- 2026-11-28T02:24:20Z land: parked: its merge turns the repo-shape classes red (test_fast_equiv.Passthrough)
- 2026-11-30T06:55:23Z data: subagent Read outputs total 294.8M tokens (each subagent call starts at 55k); serve a ±40-line window plus the symbol's caller signatures, full reads on request; T-8685 (reuse inventory) and T-8686 (range history) in T-8690 add to the same brief part (brainstorm T-8623)
- 2026-12-03T05:13:00Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a03bb6aa16d588695 (branch worktree-agent-a03bb6aa16d588695 kept: not merged)
- 2026-12-03T05:14:03Z unblocked
- 2026-12-03T05:15:51Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6159.builder.md
- 2026-12-03T05:19:04Z planning pass: scope plugin/lib/sampo/workset.py, plugin/templates/brief.md
- 2026-12-03T05:19:57Z lane: ~/.claude/foreman.lanes/T-6159 on foreman/T-6159
- 2026-12-03T05:20:03Z focused
- 2026-12-03T05:20:33Z rewind: the working files (tree 9381bab070d3) are back to before the proof of step(s) 2, 3: reopened, their proofs kept as rewound
- 2026-12-03T05:21:57Z focused
- 2026-12-03T05:23:06Z set scope=['plugin/lib/sampo/workset.py', 'plugin/templates/brief.md', 'plugin/lib/sampo/cost.py', 'plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/lanes.py', 'plugin/tests/test_lanes.py', 'plugin/tests/test_lane_brief.py', 'docs/map']
- 2026-12-03T05:23:08Z scope: widened to cost.py, hooks.py, lanes.py, test_lanes.py, test_lane_brief.py, docs/map: the T-6159 implementation (16 commits on the old lineage, 067f4258fb..3d5da72097) touches these; replayed onto trunk with cherry-pick
- 2026-12-03T13:17:23Z speed note: 1 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/workset.py: raw = subprocess.run(["git", "-C", root, "show", f"{base}:{rel}"], capture_outp… (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
- 2026-12-03T23:24:56Z speed note: 1 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/workset.py: raw = subprocess.run(["git", "-C", root, "show", f"{base}:{rel}"], capture_outp… (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
- 2026-12-04T00:23:25Z lane removed: ~/.claude/foreman.lanes/T-6159 (branch foreman/T-6159 kept: not merged)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6162 [FIX S, active, 2 steps] Builders still try to write .fm-scratch/report.md (95 refused writes in 48 h, one wasted…
- T-6158 [FEATURE M, active, 3 steps] Sampo does a builder's bookkeeping, so the builder only reads, edits and runs tests. (1)…
- T-6160 [FIX M, active, 3 steps] Trunk red is stopped at the train, not found by the ship. A train runs, on its merged…
- decision 2026-11-01: [costly] [cites: user steer 2026-11-01: cross-cutting review, gap map redraw, lean substance, proof before presentation, sealed prediction and blind…
## Close fields
CHANGELOG: An embedded Read is answered from the record of the lane that holds the path, and the blob is hashed in process with no git subprocess on the hook path (T-6159)
TITLE: The embedded read answers from the holding lane, with no subprocess (T-6159)
LESSON: A hook that runs per tool call binds to the object the call names, not the session's own state, and never spawns a process to decide.
NUMBERS: _embedded_read per call: hit warm 25.0 µs, hit cold 98.1 µs, non-lane 1.2 µs (1000 calls, project lookup stubbed); PreToolUse p95 before → after: not measured
DOCS: none: no new module; the behavior is in the workset and hook code
LENSES: cost: ~98 µs per embedded Read cold, ~1 µs per non-lane Read; error: the hook is in try/except and logs, so it fails open to a normal read; races: a changed file hashes differently and reads normally; test: `test_the_hook_and_the_blob_never_call_a_subprocess` fails with the old `git hash-object` call; input: the path is untrusted, normalized, and only a LANE_ROOT match reaches the record.
