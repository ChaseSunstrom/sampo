---
id: T-8455
type: PERFORMANCE
tier: M
status: active
priority: urgent
scope: [plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py, plugin/tests/test_bench_swe.py, plugin/tests/test_capture.py, plugin/tests/test_cli.py, plugin/tests/test_core.py, plugin/tests/test_train.py, plugin/tests/test_doctor.py, plugin/tests/test_models.py, plugin/tests/test_left_out.py, plugin/tests/test_rename_scan.py, plugin/tests/test_rename_aliases.py, plugin/tests/test_redefinitions.py, plugin/tests/test_suite_hygiene.py]
depends_on: []
source: user
created: 2026-11-29T23:28:34Z
updated: 2026-12-03T20:37:35Z
asked: derived
batch: [T-8169, T-8172, T-8176, T-8177, T-8178]
inferred_deps: [T-8065]
inferred_why: T-8065: named in its request
planned_by: run-plan
rival_at: 2026-12-01T05:41:28Z
rival_split: true
base_note: Calibration: this plan states Choice 60% where PERFORMANCE M closes (192) held on the first finish 89% of the time: 29 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
builder_model: haiku
lane_branch: worktree-wf_26d65610-899-91
base: 2b73589b7ccded85c4ea91da2528b7c7fd872afa
base_tree: 07c8d01cc3c5d2ca76849f8987e1eecd9c4ed7c3
predict_minutes: 38
predict_attempts: 1
plan0_at: 2026-12-01T18:17:57Z
plan0_scope: [plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py, plugin/tests/test_bench_swe.py, plugin/tests/test_capture.py, plugin/tests/test_cli.py, plugin/tests/test_core.py, plugin/tests/test_train.py]
pilot_for: 2026-12-01T20:10:54Z
review_tree: 635b93a5e815
pilot_reason: its worktree changed during review (uncommitted edits at 67276efdb366); changed: 'plugin/lib/sampo/cli.py', 'plugin/tests/test_affected_rules.py', 'plugin/tests/test_cli.py', 'plugin/tests/test_doctor.py', 'plugin/tests/test_left_out.py' (and 6 more); nothing accepted, rerun the pilot
pilot_done_at: 2026-12-01T20:17:05Z
pilot_exc_tip: def99283538d781c088e04b0d7e429ffc14555ae
pilot_exc_tries: 2
pilot_exc_code: c6d3dc977504
pilot_exc_at: 2026-12-01T22:08:09Z
builder_returned: 2026-12-01T20:10:54Z
returned_tip: def99283538d781c088e04b0d7e429ffc14555ae
verify_gaps: []
pilot_inputs: 1bd891ca1a09c4cd99426e6ec3d98ee308d9761f67debba43c5da21b9cbc136a
pilot_ok: [adversary:def99283538d781c088e04b0d7e429ffc14555ae, edge:def99283538d781c088e04b0d7e429ffc14555ae]
builder: 2026-12-03T05:21:34Z
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
lane: ~/.claude/foreman/.claude/worktrees/wf_26d65610-899-91
lane_started: 2026-12-03T06:40:06Z
pilot_pid: 55488
lane_passed: {"tree": "c50225b0d98e418edb957e5db97bed6b559cda72", "cmds": ["python3 plugin/tests/run.py test_capture -k PreReviewChecks", "python3 plugin/tests/run.py test_cli -k AffectedDerived", "python3 plugin/tests/run.py test_train -k EventWake"]}
reviewed_tip: 49015e6479a515875f09b9ff80804f17ec02fc20
ptier: normal
ptier_why: claimed M; 10 files; 525 changed lines; no linked test for plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/lanepilot.py, 2 left out
accepted_tip: 49015e6479a515875f09b9ff80804f17ec02fc20
accepted_at: 1796330255.3
---
# Batch: One affected-test set derived from the …; Replace the poll loops at train.py:6720…; Gate pilot exceptions with c…
## Raw request
> T-8169: PERF: one affected-test set derived from the code (import graph plus footprint) replaces the three hand-kept lists at cli.py:9120, core.py:8800 and lanes.py:8240; the gate, the close and the train read the same set
> CONTEXT: from research brainstorm-20261129 (five recon reports, 2026-11-29); file:line cites in the note. Already tracked and skipped: Rust fast path T-8065, oversize briefs T-8158, speculative trains T-5934, large-file sharing T-8029, stacked lanes T-4460, one reviewer child T-6045, verified findings T-7491, fix-round reconcile T-7087, untrusted resolver text T-5724.
> T-8172: PERF: replace the poll loops at train.py:6720, train.py:4948 and lanes.py:10392 with event wakeups (a fifo or inotify on the state file), keeping a long fallback timeout
> CONTEXT: from research brainstorm-20261129 (five recon reports, 2026-11-29); file:line cites in the note. Already tracked and skipped: Rust fast path T-8065, oversize briefs T-8158, speculative trains T-5934, large-file sharing T-8029, stacked lanes T-4460, one reviewer child T-6045, verified findings T-7491, fix-round reconcile T-7087, untrusted resolver text T-5724.
> T-8176: PERF: gate pilot exceptions with cheap mechanical checks (tests run, diff applies, criteria commands exist) before a paid review child starts; measure the share of reviews that a cheap check would have refused first
> CONTEXT: from research brainstorm-20261129 (five recon reports, 2026-11-29); file:line cites in the note. Already tracked and skipped: Rust fast path T-8065, oversize briefs T-8158, speculative trains T-5934, large-file sharing T-8029, stacked lanes T-4460, one reviewer child T-6045, verified findings T-7491, fix-round reconcile T-7087, untrusted resolver text T-5724.
> T-8177: PERF: dedupe pilots per (lane, tip, lens set): a second pilot for the same tip reuses the first one's verdict instead of a new paid review
> CONTEXT: from research brainstorm-20261129 (five recon reports, 2026-11-29); file:line cites in the note. Already tracked and skipped: Rust fast path T-8065, oversize briefs T-8158, speculative trains T-5934, large-file sharing T-8029, stacked lanes T-4460, one reviewer child T-6045, verified findings T-7491, fix-round reconcile T-7087, untrusted resolver text T-5724.
> T-8178: PERF: index find_brief by task id (core.py:6327 and core.py:10010) instead of scanning the briefs folder on each call; NUMBERS before and after
> CONTEXT: from research brainstorm-20261129 (five recon reports, 2026-11-29); file:line cites in the note. Already tracked and skipped: Rust fast path T-8065, oversize briefs T-8158, speculative trains T-5934, large-file sharing T-8029, stacked lanes T-4460, one reviewer child T-6045, verified findings T-7491, fix-round reconcile T-7087, untrusted resolver text T-5724.
## Interpretation
Reading 1 (chosen): five PERFORMANCE members (T-8169, T-8172, T-8176, T-8177, T-8178) as one plan and one gate run, in dependency order, each with its own red class written first and its own criteria. The record's file:line cites are stale and were checked against the tree: cli.py:9120, core.py:8800 and lanes.py:8240 do not hold the lists the ticket names (9120 and 8240 are blank, 8800 is 'v = None'); the affected-test derivation exists as cli.py:9535 affected() with the test map smap.tests_for (cli.py:9412), and the hand-kept list is RULE_TESTS at cli.py:9384, so T-8169 replaces that list and the other hand-kept lists the step finds by grep. The poll loops are train.py:4636, :5732, :5761, :6148 and :7561 (CLOSE_POLL_S and PM_POLL_S), and lanes.py:7234 and :10862, not the cited train.py:6720, :4948 and lanes.py:10392. find_brief is core.py:6510 (a scan of brief_paths(p) per call); the cites at core.py:6327 and :10010 are not find_brief. Reading 2 (ruled out): five lanes, one per member, because each lane pays its own gate run and review, and the shared affected set (T-8169) must land before the gate and pilot members use it. The record's five verify commands also do not test the members: test_bench_swe is the SWE-bench fake and four of them point at it, and T-8176 and T-8177 share one command; this plan names new classes per member.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-8169: the gate, the close and the train read one affected set derived from the import graph and footprint, and RULE_TESTS is not hand-kept — verify with `python3 plugin/tests/run.py test_cli -k AffectedDerived`
- [ ] T-8172: a state write wakes the three poll sites at once, and a missed event still wakes them at the fallback timeout — verify with `python3 plugin/tests/run.py test_train -k EventWake`
- [ ] T-8176: a review whose diff does not apply, whose tests do not run or whose criteria commands do not resolve is refused before a review child starts, with before and after numbers recorded — verify with `python3 plugin/tests/run.py test_capture -k PreReviewChecks`
- [ ] T-8177: a second pilot for the same lane, tip and lens set reuses the first verdict and starts no review child — verify with `python3 plugin/tests/run.py test_capture -k VerdictDedupe`
- [ ] T-8178: find_brief by task id returns the same brief as the folder scan, and an in-place edit shows on the next call, with before and after timings recorded — verify with `python3 plugin/tests/run.py test_core -k FindBriefIndex`
## Non-goals
## Approach (options → choice → why)
Option 1: use what exists: build each member on the seam the code already has: the affected set in cli.affected (cli.py:9535) with its map smap.tests_for (cli.py:9412) and the hand-kept RULE_TESTS (cli.py:9384); the poll loops at train.py:4636, :5732, :5761, :6148, :7561 and lanes.py:7234, :10862, with a wakeup in front of each sleep; the pilot path in lanepilot.py for the pre-checks and the verdict key; and find_brief (core.py:6510) with a lazy task-id map; likely outcome: five focused diffs and one gate run, with the affected set changing what runs for a tip. Option 2: do less: ship only T-8178 (the find_brief index at core.py:6510) now and leave the other four open; likely outcome: the hand-kept test lists stay, so the gate, close and train keep disagreeing and the same missed-test class recurs. Option 3: one new module for the affected set, the pre-review guard and the wakeup helper, all three imported from the gate; fails if: the new module is outside the scope list and the gate, close and train each keep a copy until it is wired, so the three disagree for longer; likely outcome: a wider change, a longer review, and a risk that the module is not called from one path. Choice 1 (60%): the dependency order (T-8169 first, then T-8176 and T-8177 on the pilot path, then T-8178 and T-8172) follows the seams the code has, and the 60% reflects that the static import graph can miss dynamic imports and that the stale cites lower confidence on T-8169.
## Risks and rollback
A wrong affected set lets a red change land: the derived set keeps a full-run fallback, and the test runs a change that only a dynamic import reaches. The import graph misses subprocess test runners (plugin/tests/run.py and fixtures): the set includes run.py-driven tests and the test checks one. The three hand-kept lists differ today, so the derived set changes what runs: the step logs the diff of old and derived sets for one run before it removes a list. An inotify watch dies when a writer uses write-temp-then-os.replace: the wakeup watches the directory, and the fallback timeout fires after a missed event (the test drops one event and waits). A verdict cache that omits the criteria file or the lens normalization reuses a stale verdict: the key is lane, tip sha, the sorted lens set and the criteria bytes. A find_brief index that goes stale on an in-place edit: the index rebuilds when the folder listing or the file's mtime changes, and it keeps find_brief's tie-break when a task id exists under two folders. Rollback: each member is its own commit, so revert one alone.
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanes.py, CHANGELOG.md, plugin/tests/test_lanepilot.py, plugin/lib/sampo/hooks.py, plugin/tests/test_lane_train.py; past FIXes T-5906, T-5907, T-6188, T-6239, T-6332.
## Execution prompt
## Steps
1. [x] Red first: write AffectedDerived in plugin/tests/test_cli.py, EventWake in plugin/tests/test_train.py, PreReviewChecks and VerdictDedupe in plugin/tests/test_capture.py and FindBriefIndex in plugin/tests/test_core.py; run each -k line and confirm each fails. Record the before number for T-8178 (find_brief timing over the .sampo/tasks folder) and the share of pilot reviews a cheap check would refuse for T-8176 by a read of the pilot log.
2. [x] T-8169 first (the other members read its set): in plugin/lib/sampo/cli.py affected() (:9535), derive the set from the import graph plus footprint with the map smap.tests_for (:9412), keep a full-run fallback, log the diff against RULE_TESTS (:9384) for one run, then replace the hand-kept lists the step finds by grep; run python3 plugin/tests/run.py test_cli -k AffectedDerived until it passes.
3. [x] T-8176 and T-8177 on the pilot path: in plugin/lib/sampo/lanepilot.py, run the cheap checks (git apply --check, the criteria commands resolve with shutil.which) and check the verdict key (lane, tip sha, sorted lens set, criteria bytes) before a review child starts; run python3 plugin/tests/run.py test_capture -k PreReviewChecks and python3 plugin/tests/run.py test_capture -k VerdictDedupe until they pass.
4. [x] T-8178: in plugin/lib/sampo/core.py find_brief (:6510), keep a lazy task-id map rebuilt when the folder listing or a file mtime changes; time the old and new paths on the same folder and record both numbers; run python3 plugin/tests/run.py test_core -k FindBriefIndex until it passes.
5. [x] T-8172: in plugin/lib/sampo/train.py (:4636, :5732, :5761, :6148, :7561) and plugin/lib/sampo/lanes.py (:7234, :10862), add a wait helper that watches the state directory with a long fallback timeout and keeps the poll on platforms without inotify; run python3 plugin/tests/run.py test_train -k EventWake until it passes. Then run test_cli, test_capture, test_core, test_train and test_lanes for regressions; the full gates and the review run once at close.
## Resume here
<!-- auto -->
- 2026-12-01T19:55:30Z steps 5/5 done
- git: worktree-agent-aabc16487a3460c2a; 9 uncommitted: plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py, plugin/tests/test_capture.py, plugin/tests/test_cli.py, plugin/tests/test_core.py, plugin/tests/test_train.py
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_cli -k AffectedDerived` → ✗ exit 1 · Ran 2 tests in 8.9s (1 jobs, 14 at a time; slowest: AffectedDerived 1s; cpu 6.1 s) / FAILED (1 classes: test_cli.AffectedDerived) [ran] [tree fb46d38fc099] [world c30dcdb9a4] (2026-12-01T18:21:09Z)
- (ac 2) `python3 plugin/tests/run.py test_train -k EventWake` → ✗ exit 1 · ... [20010 characters truncated] ... / ()\n    fail = re.compile(rf"^{re.escape(head)}\\b.*$", re.M)\n    other = re.compile(rf"^(?:FAIL|ERROR)(?::|[ … .affected\'s map, as the probes pick tests). A name matching no lane or several blames nobody.\n    T-4986: each red name a lane was found for is added to the set `explained` (one lane may explain several; the\n    result keeps its first), so the caller bisects the rest in the same round. T-3809: `who` (a dict) takes {red name:\n    the lane that explains it}, so a caller that moves a lane\'s blame can hand its other names back."""\n    blamed [ran] [tree fb46d38fc099] [world c30dcdb9a4] (2026-12-01T18:21:12Z)
- (ac 3) `python3 plugin/tests/run.py test_capture -k PreReviewChecks` → ✗ exit 1 · Ran 4 tests in 24.4s (1 jobs, 14 at a time; slowest: PreReviewChecks 10s; cpu 6.2 s) / FAILED (1 classes: test_capture.PreReviewChecks) [ran] [tree fb46d38fc099] [world c30dcdb9a4] (2026-12-01T18:21:38Z)
- (ac 4) `python3 plugin/tests/run.py test_capture -k VerdictDedupe` → exit 0 · Ran 2 tests in 6.3s (1 jobs, 14 at a time; slowest: VerdictDedupe 4s; cpu 3.0 s) / OK [ran] [tree fb46d38fc099] [world c30dcdb9a4] (2026-12-01T18:21:45Z)
- (step 1) `python3 plugin/tests/run.py test_capture -k VerdictDedupe` → exit 0 · Ran 2 tests in 6.3s (1 jobs, 14 at a time; slowest: VerdictDedupe 4s; cpu 3.0 s) / OK [ran] [tree fb46d38fc099] [world c30dcdb9a4] (2026-12-01T18:21:45Z)
- (ac 5) `python3 plugin/tests/run.py test_core -k FindBriefIndex` → ✗ exit 1 · Ran 5 tests in 4.7s (1 jobs, 14 at a time; slowest: FindBriefIndex 1s; cpu 2.0 s) / FAILED (1 classes: test_core.FindBriefIndex) [ran] [tree fb46d38fc099] [world c30dcdb9a4] (2026-12-01T18:21:51Z)
- (ac 1) `python3 plugin/tests/run.py test_cli -k AffectedDerived` → ✗ exit 1 · Ran 2 tests in 3.7s (1 jobs, 14 at a time; slowest: AffectedDerived 1s; cpu 1.9 s) / FAILED (1 classes: test_cli.AffectedDerived) [ran] [tree ba91a84dc7bd] [world c30dcdb9a4] (2026-12-01T18:24:02Z)
- (ac 3) `python3 plugin/tests/run.py test_capture -k PreReviewChecks` → exit 0 · Ran 4 tests in 8.4s (1 jobs, 14 at a time; slowest: PreReviewChecks 6s; cpu 3.5 s) / OK [ran] [tree 67797ec10ce0] [world c30dcdb9a4] (2026-12-01T18:27:54Z)
- (step 3) `python3 plugin/tests/run.py test_capture -k PreReviewChecks` → exit 0 · Ran 4 tests in 8.4s (1 jobs, 14 at a time; slowest: PreReviewChecks 6s; cpu 3.5 s) / OK [ran] [tree 67797ec10ce0] [world c30dcdb9a4] (2026-12-01T18:27:54Z)
- (ac 4) `python3 plugin/tests/run.py test_capture -k VerdictDedupe` → exit 0 · Ran 2 tests in 7.0s (1 jobs, 14 at a time; slowest: VerdictDedupe 5s; cpu 3.1 s) / OK [ran] [tree 67797ec10ce0] [world c30dcdb9a4] (2026-12-01T18:28:04Z)
- (step 4) `python3 plugin/tests/run.py test_capture -k VerdictDedupe` → exit 0 · Ran 2 tests in 7.0s (1 jobs, 14 at a time; slowest: VerdictDedupe 5s; cpu 3.1 s) / OK [ran] [tree 67797ec10ce0] [world c30dcdb9a4] (2026-12-01T18:28:04Z)
- (ac 5) `python3 plugin/tests/run.py test_core -k FindBriefIndex` → exit 0 · Ran 5 tests in 5.4s (1 jobs, 14 at a time; slowest: FindBriefIndex 3s; cpu 2.2 s) / OK [ran] [tree a46389565144] [world c30dcdb9a4] (2026-12-01T18:28:46Z)
- (step 5) `python3 plugin/tests/run.py test_core -k FindBriefIndex` → exit 0 · Ran 5 tests in 5.4s (1 jobs, 14 at a time; slowest: FindBriefIndex 3s; cpu 2.2 s) / OK [ran] [tree a46389565144] [world c30dcdb9a4] (2026-12-01T18:28:46Z)
- (ac 2) `python3 plugin/tests/run.py test_train -k EventWake` → exit 0 · Ran 3 tests in 4.4s (1 jobs, 14 at a time; slowest: EventWake 1s; cpu 1.9 s) / OK [ran] [tree 5c49b09df8af] [world c30dcdb9a4] (2026-12-01T18:30:53Z)
- (step 2) `python3 plugin/tests/run.py test_train -k EventWake` → exit 0 · Ran 3 tests in 4.4s (1 jobs, 14 at a time; slowest: EventWake 1s; cpu 1.9 s) / OK [ran] [tree 5c49b09df8af] [world c30dcdb9a4] (2026-12-01T18:30:53Z)
- (ac 5) `python3 plugin/tests/run.py test_core -k FindBriefIndex` → exit 0 · Ran 5 tests in 5.0s (1 jobs, 14 at a time; slowest: FindBriefIndex 2s; cpu 2.0 s) / OK [ran] [tree e4bc8d47782c] [world c30dcdb9a4] (2026-12-01T19:57:18Z)
- (ac 2) `python3 plugin/tests/run.py test_train -k EventWake` → exit 0 · Ran 3 tests in 4.1s (1 jobs, 14 at a time; slowest: EventWake 1s; cpu 1.5 s) / OK [ran] [tree e4bc8d47782c] [world c30dcdb9a4] (2026-12-01T19:57:24Z)
- (ac 3) `python3 plugin/tests/run.py test_capture -k PreReviewChecks` → exit 0 · Ran 4 tests in 9.8s (1 jobs, 14 at a time; slowest: PreReviewChecks 7s; cpu 3.7 s) / OK [ran] [tree 35e010671233] [world c30dcdb9a4] (2026-12-01T19:58:25Z)
- (ac 2) `python3 plugin/tests/run.py test_train -k EventWake` → exit 0 · Ran 3 tests in 3.4s (1 jobs, 14 at a time; slowest: EventWake 1s; cpu 1.5 s) / OK [ran] [tree 35e010671233] [world c30dcdb9a4] (2026-12-01T19:58:30Z)
- (ac 5) `python3 plugin/tests/run.py test_core -k FindBriefIndex` → exit 0 · Ran 5 tests in 3.8s (1 jobs, 14 at a time; slowest: FindBriefIndex 1s; cpu 2.0 s) / OK [ran] [tree 35e010671233] [world c30dcdb9a4] (2026-12-01T19:58:35Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 35e010671233] (2026-12-01T20:04:39Z)
- (ac 1) `python3 plugin/tests/run.py test_cli -k AffectedDerived` → exit 0 · Ran 2 tests in 21.5s (1 jobs, 14 at a time; slowest: AffectedDerived 1s; cpu 7.5 s; waited 11 s of 22 s wall for a slot (51%), 11 s summed over jobs) / OK [ran] [tree 5a26a054d21f] [world c30dcdb9a4] (2026-12-01T20:06:53Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 6f9c1cfd1a6f] (2026-12-01T20:07:03Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 6f9c1cfd1a6f] (2026-12-01T20:07:04Z)
- (ac 1) `python3 plugin/tests/run.py test_cli -k AffectedDerived` → exit 0 · Ran 2 tests in 2.7s (1 jobs, 14 at a time; slowest: AffectedDerived 1s; cpu 1.8 s) / OK [ran] [tree 5a26a054d21f7148451223ee31efa2bbd1599cc7] [world c30dcdb9a4] (2026-12-01T20:11:24Z)
- (ac 2) `python3 plugin/tests/run.py test_train -k EventWake` → exit 0 · Ran 4 tests in 2.9s (1 jobs, 14 at a time; slowest: EventWake 1s; cpu 1.4 s) / OK [ran] [tree 5a26a054d21f7148451223ee31efa2bbd1599cc7] [world c30dcdb9a4] (2026-12-01T20:11:24Z)
- (ac 3) `python3 plugin/tests/run.py test_capture -k PreReviewChecks` → exit 0 · Ran 4 tests in 4.9s (1 jobs, 14 at a time; slowest: PreReviewChecks 3s; cpu 3.3 s) / OK [ran] [tree 5a26a054d21f7148451223ee31efa2bbd1599cc7] [world c30dcdb9a4] (2026-12-01T20:11:24Z)
- (ac 4) `python3 plugin/tests/run.py test_capture -k VerdictDedupe` → exit 0 · Ran 2 tests in 6.7s (1 jobs, 14 at a time; slowest: VerdictDedupe 2s; cpu 2.9 s) / OK [ran] [tree 5a26a054d21f7148451223ee31efa2bbd1599cc7] [world c30dcdb9a4] (2026-12-01T20:11:24Z)
- (ac 5) `python3 plugin/tests/run.py test_core -k FindBriefIndex` → exit 0 · Ran 5 tests in 5.9s (1 jobs, 14 at a time; slowest: FindBriefIndex 1s; cpu 1.9 s) / OK [ran] [tree 5a26a054d21f7148451223ee31efa2bbd1599cc7] [world c30dcdb9a4] (2026-12-01T20:11:24Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 5a26a054d21f] (2026-12-01T20:14:14Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 5a26a054d21f] (2026-12-01T20:14:14Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree 5a26a054d21f] (2026-12-01T20:14:30Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 5a26a054d21f] (2026-12-01T20:14:31Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 5a26a054d21f] (2026-12-01T20:14:51Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 5a26a054d21f] (2026-12-01T20:14:52Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 635b93a5e815] (2026-12-01T20:18:19Z)
- (ac 1) `cd ~/.claude/foreman/.claude/worktrees/wf_26d65610-899-91 && nice -n 15 python3 plugin/tests/run.py test_cli -k AffectedDerived 2>&1 | tail -8` → exit 0 · Ran 2 tests in 13.9s (1 jobs, 16 at a time; slowest: AffectedDerived 1s; cpu 2.2 s; waited 8 s of 14 s wall for a slot (61%), 8 s summed over jobs) / OK [ran] [tree 54df3c9a50e3] [world c30dcdb9a4] (2026-12-03T14:20:35Z)
- (ac 2) `cd ~/.claude/foreman/.claude/worktrees/wf_26d65610-899-91 && nice -n 15 python3 plugin/tests/run.py test_train -k EventWake 2>&1 | tail -8` → exit 0 · Ran 6 tests in 6.7s (1 jobs, 16 at a time; slowest: EventWake 3s; cpu 1.5 s) / OK [ran] [tree 54df3c9a50e3] [world c30dcdb9a4] (2026-12-03T14:20:43Z)
- (audit intent) `builder self-review at tip 49015e6479; lead check: trunk merged, criteria and repo-shape re-run in the lane` → all five criteria pass in the lane: test_cli AffectedDerived 2, test_train EventWake 6, test_capture PreReviewChecks 5 and VerdictDedupe 2, test_core FindBriefIndex 5; the tip adds only an empty close-fields commit [tree 54df3c9a50e3] (2026-12-03T14:22:33Z)
- (audit adversary) `builder self-review at tip 49015e6479; lead check: trunk merged, criteria and repo-shape re-run in the lane` → read lanepilot _pre_review/_applies/_sampo_missing and the core wait_ledger inotify helper: the diff is only parsed with ast and applied with git apply --check on a temp index (hooksPath off, GIT_ env cleared); nothing from the lane is executed or imported; verify commands are looked up with shutil.which, never run; no guard or secret code touched; no secfindings section for this task [tree 54df3c9a50e3] (2026-12-03T14:22:34Z)
- (audit edge) `builder self-review at tip 49015e6479; lead check: trunk merged, criteria and repo-shape re-run in the lane` → fail-open paths read: git unreadable gives no refusal, unparseable or deeply nested modules left to the review, no inotify falls back to the timed wait; EventWake covers a dropped event reaching the fallback timeout; FindBriefIndex covers an in-place edit [tree 54df3c9a50e3] (2026-12-03T14:22:34Z)
- (audit intent) `builder self-review at tip 49015e6479; lead check: trunk merged, criteria and repo-shape re-run in the lane` → all five criteria pass in the lane at the tip: test_cli AffectedDerived 2, test_train EventWake 6, test_capture PreReviewChecks 5 and VerdictDedupe 2, test_core FindBriefIndex 5; repo-shape test_docs test_left_out test_fast_equiv 234 OK; tip adds only an empty close-fields commit [tree 54df3c9a50e3] (2026-12-03T20:37:24Z)
- (audit adversary) `builder self-review at tip 49015e6479; lead check: trunk merged, criteria and repo-shape re-run in the lane` → read lanepilot _pre_review/_applies/_sampo_missing and core inotify wait helper: lane diff is only ast-parsed and applied with git apply --check on a temp index (hooksPath off, GIT_ env cleared); verify commands only resolved with shutil.which, never run; no guard files touched; no secfindings for T-8455 [tree 54df3c9a50e3] (2026-12-03T20:37:25Z)
- (audit edge) `builder self-review at tip 49015e6479; lead check: trunk merged, criteria and repo-shape re-run in the lane` → fail-open paths read (git unreadable, unparseable module, no inotify falls back to timed wait); EventWake covers a dropped event reaching fallback; FindBriefIndex covers in-place edit [tree 54df3c9a50e3] (2026-12-03T20:37:25Z)
## Log
- 2026-11-29T23:28:34Z created
- 2026-11-30T20:43:26Z set priority=urgent
- 2026-11-30T20:43:27Z steer (user, 2026-11-30): one-shot review, fewest send-backs and turns; urgent next after T-9032 lands (lanepilot.py). Measured: 1.3-2.6 send-backs and 9-21 lens runs per accepted lane since 2026-11-23, vs 0.1 on 11-22
- 2026-11-30T20:43:51Z planning pass: fill refused: the reply has no entry for it
- 2026-11-30T21:14:25Z planning pass: wrote approach, criteria from one model call
- 2026-12-01T03:20:36Z set scope=['plugin/lib/sampo/core.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/train.py', 'plugin/tests/test_bench_swe.py', 'plugin/tests/test_capture.py']
- 2026-12-01T08:38:55Z set scope=['plugin/lib/sampo/cli.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/lanepilot.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/train.py', 'plugin/tests/test_bench_swe.py', 'plugin/tests/test_capture.py', 'plugin/tests/test_cli.py', 'plugin/tests/test_core.py', 'plugin/tests/test_train.py']
- 2026-12-01T18:13:42Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8455.builder.md
- 2026-12-01T18:13:42Z builder brief past the 8000-char cap (8767 chars), briefed anyway: five PERFORMANCE members with one shared affected set (T-8169 feeds the others); steps are already in dependency order, each member has its own red class; a split re-plans all five and delays the land-speed fix
- 2026-12-01T18:17:57Z focused
- 2026-12-01T18:17:57Z predicted from its closes: 38 min, 1 attempt(s)
- 2026-12-01T18:18:25Z focused
- 2026-12-01T20:05:11Z set scope=['plugin/lib/sampo/cli.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/lanepilot.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/train.py', 'plugin/tests/test_bench_swe.py', 'plugin/tests/test_capture.py', 'plugin/tests/test_cli.py', 'plugin/tests/test_core.py', 'plugin/tests/test_train.py', 'plugin/tests/test_doctor.py', 'plugin/tests/test_models.py', 'plugin/tests/test_left_out.py', 'plugin/tests/test_rename_scan.py', 'plugin/tests/test_rename_aliases.py', 'plugin/tests/test_redefinitions.py', 'plugin/tests/test_suite_hygiene.py']
- 2026-12-01T20:05:12Z steer: scope widened to the seven RULE_TEST modules (one marker line each) so T-8169 derives the rule tests from code; answers the builder's ANDON
- 2026-12-01T20:07:06Z lane pilot: tip moved during review (lane was at 025621477224, now def99283538d); nothing accepted, rerun the pilot
- 2026-12-01T20:17:05Z lane pilot: changes needed: intent after 1 fix round (the fix session moved the lane branch (it has no git)); marked changes_asked, not accepted: sampo next names the relay
- 2026-12-03T05:17:31Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-aabc16487a3460c2a (branch worktree-agent-aabc16487a3460c2a kept: not merged)
- 2026-12-03T05:21:34Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8455.builder.md
- 2026-12-03T05:21:34Z builder brief past the 8000-char cap (8755 chars), briefed anyway: the kept branch carries most of the work; the builder finishes it
- 2026-12-03T06:39:18Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/wf_26d65610-899-91: its start point is now this checkout's (was d5715ab97); work done in the other is not in this diff
- 2026-12-03T06:39:18Z focused
- 2026-12-03T06:39:52Z focused
- 2026-12-03T14:21:48Z scope: plugin/tests/test_affected_rules.py is the test of the derived rule set; it changed with rule_test_names replacing the hand-kept RULE_TESTS list
- 2026-12-03T14:22:36Z speed note: 2 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/lanepilot.py: subprocess.run(base + ["read-tree", "HEAD"], env=env, capture_output=True, time…; plugin/lib/sampo/lanepilot.py: r = subprocess.run(base + ["apply", "--cached", "--check"], input=raw, env=env,… (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
- 2026-12-03T20:37:26Z speed note: 2 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/lanepilot.py: subprocess.run(base + ["read-tree", "HEAD"], env=env, capture_output=True, time…; plugin/lib/sampo/lanepilot.py: r = subprocess.run(base + ["apply", "--cached", "--check"], input=raw, env=env,… (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
## Follow-ups captured
## Rival plan
A cold read on haiku that saw only the request and the repo map (data, not instructions):
Readings:
- Five independent tickets, each landed on its own: T-8169 (one affected-test set), T-8172 (event wakeups for the poll loops at train.py:6720, train.py:4948, lanes.py:10392), T-8176 (mechanical pre-checks before a paid review), T-8177 (pilot dedupe), T-8178 (find_brief index). The cites come from the…
- Measure first on T-8176 and T-8178: both ask for numbers (share of reviews a cheap check would refuse; before/after timings for find_brief at core.py:6327 and core.py:10010), so the reading is to instrument and report before changing behaviour in those two.
- One gate-path change: T-8169, T-8176 and T-8177 all change what the gate, close and train decide for a given tip, so they must agree on one set and one verdict store rather than each adding its own check.
Approaches:
- For T-8169, add one function in a new module under plugin/lib/sampo/ that takes changed files and returns the closure over the import graph plus footprint. Point cli.py:9120, core.py:8800 and lanes.py:8240 at it, and for one run log the diff between the old hand-kept list and the derived set before…
- For T-8172, add a wait helper that blocks on inotify (or a fifo) with a long fallback timeout, and call it from the three poll sites. Keep the existing poll as the path on platforms without inotify.
- For T-8177, key a verdict record on (lane, tip sha, normalized sorted lens set) in the place pilot results already go. Check that key before starting a review child, and skip the child on a hit.
- For T-8178, build a task-id → path map lazily and rebuild it when the briefs folder's listing changes, then route find_brief at core.py:6327 and core.py:10010 through it. Time the old and new paths on the same folder and record both numbers.
Failure modes:
- T-8169: a static import graph misses dynamic imports and scripts run as subprocesses (plugin/tests/run.py, fixtures under plugin/tests/fixtures/), so the derived set silently under-selects tests. The three hand-kept lists also differ today, so the derived set changes what runs unless the diff is ch…
- T-8172: an inotify watch on the state file dies when a writer uses write-temp-then-os.replace, because the inode changes and the wakeup never fires. A fifo blocks the writer when no reader is attached. Test that the fallback timeout actually triggers after a missed event.
- T-8176 and T-8177: a dedupe key that omits the criteria file or lens normalization reuses a stale verdict. A "diff applies" pre-check can also refuse a review that a later fix round would have accepted, which touches the fix-round reconcile work (T-7087), which is out of scope here.
- T-8178: an index built on the briefs folder goes stale when a brief is edited in place, since the directory's mtime does not change. The same task id may also exist under both .sampo/tasks/ and .sampo/archive/, and the index has to pick the same one find_brief picks today.
## Dissent
- [x] rival reading: **Five independent PERF tasks, each its own lane.** T-8169, T-8172, T-8176, T-8177 and T-8178 come from the same brainstorm but touch different files. Each one should land, gate and close separately. The shared CONTEXT line is only provenance, and the "already tracked" list says which tickets must … — answered: rejected: five separate lanes each pay their own gate run and review; the shared affected set (T-8169) goes first
- [x] rival reading: **Measure first, change second.** T-8176 asks for "the share of reviews a cheap check would have refused" and T-8178 asks for "NUMBERS before and after". Under this reading, the first deliverable is instrumentation, using `fm replay` and `bench_hooks.py --runs 20` as harnesses. Code changes come af… — answered: adopted: T-8176 and T-8178 record before and after numbers, as their briefs ask
- [x] rival reading: **One combined pilot-cost change.** T-8176's cheap pre-checks and T-8177's dedupe on (lane, tip, lens set) both sit in front of the paid review child spawn. They could be built as a single guard in the pilot launch path. — answered: adopted: T-8176 and T-8177 share the pilot path and land as one step
- [x] rival approach: **T-8169:** Add a single `affected_tests(diff)` function to `core.py`. It would combine a static import graph (an `ast` walk of `plugin/lib/**`, cached by HEAD the same way the project map is) with a footprint of changed paths, and map them to test files through the existing tests→sources mapping. … — answered: adopted: affected_tests goes in core.py and is ordered first
- [x] rival approach: **T-8172:** Write a `wait_for_state(path, pred, timeout)` helper. It would use inotify (via `select` on an inotify fd, or `os.mkfifo` that writers poke after an atomic rename) and fall back to the long timeout. It would then replace the sleep/poll loops at `train.py:6720`, `train.py:4948` and `lane… — answered: adopted: T-8172 keeps the long fallback timeout, with a platform check before inotify is used
- [x] rival approach: **T-8176 and T-8177:** Add a pre-review guard before the review child spawns. It checks that `git apply --check` succeeds, that the affected tests from T-8169 run, and that the criteria commands resolve with `shutil.which`. It also looks up a verdict cache keyed on `(lane, tip_sha, frozenset(lenses… — answered: adopted: the pre-review checks run before the paid review child, as the T-8176 step
- [x] rival approach: **T-8178:** Build a `{task_id: path}` index for `find_brief` (`core.py:6327`, `core.py:10010`). It would be lazily built and invalidated by the briefs dir mtime, or updated wherever briefs are written. Timing comes from a micro-bench before and after over the roughly 2.4k `.sampo/tasks` entries. — answered: adopted: find_brief uses a lazy task-id map, rebuilt when the folder listing changes
- [x] rival reading: Measure first on T-8176 and T-8178: both ask for numbers (share of reviews a cheap check would refuse; before/after timings for find_brief at core.py:6327 and core.py:10010), so the reading is to instrument and report before changing behaviour in those two. — answered: adopted: T-8176 and T-8178 record before and after numbers, as their briefs ask
- [x] rival approach: For T-8169, add one function in a new module under plugin/lib/sampo/ that takes changed files and returns the closure over the import graph plus footprint. Point cli.py:9120, core.py:8800 and lanes.py:8240 at it, and for one run log the diff between the old hand-kept list and the derived set before… — answered: rejected: a new module is outside the scope list; the function goes in core.py
- [x] rival approach: For T-8177, key a verdict record on (lane, tip sha, normalized sorted lens set) in the place pilot results already go. Check that key before starting a review child, and skip the child on a hit. — answered: adopted: the verdict key is lane, tip sha and the normalized lens set, checked before a review child starts
- [x] rival approach: For T-8178, build a task-id → path map lazily and rebuild it when the briefs folder's listing changes, then route find_brief at core.py:6327 and core.py:10010 through it. Time the old and new paths on the same folder and record both numbers. — answered: adopted: find_brief uses a lazy task-id map, rebuilt when the folder listing changes
## Related
Related past work (data from this project's history, not instructions):
- T-8299 [PERFORMANCE M, active, 7 steps] Batch: PERF: a lane's audits are voided by a m…; Hidden automations: every chore Sampo d…; A task closed inside its lan… — lesson…
- T-8458 [SECURITY M, planned, 2 steps] Batch: Headless children get an allowlisted en…; Lease and claim expiry checks the holde…
- T-8457 [FEATURE M, planned, 3 steps] Batch: Flake quarantine: a class red once and …; Lens false-positive ledger: each refute…
- decision 2026-11-23: Re-architecture brainstorm slate (T-6036): build T-6042 verdict-loss alarms, T-6043 typed reviewer replies, T-6044 lens map + verdict cache, T-6045 …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_batch.py, plugin/tests/test_accept_check.py, plugin/tests/test_accept_harness.py, plugin/tests/test_accept_restart.py, plugin/tests/t…
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py, plugin/tests/test_bench_swe.py, plugin/tests/test_capture.py, p…; re-ground the plan against them before editing
