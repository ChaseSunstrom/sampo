---
id: T-8457
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/train.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/lensledger.py, plugin/lib/sampo/cost.py, plugin/lib/sampo/core.py, plugin/lib/sampo/release.py, plugin/tests/test_train.py, plugin/tests/test_audit.py, plugin/tests/test_train_flaky.py, MASTER.md]
depends_on: []
source: user
created: 2026-11-29T23:28:36Z
updated: 2026-12-03T05:13:25Z
asked: derived
batch: [T-8171, T-8179]
inferred_deps: [T-8065]
inferred_why: T-8065: named in its request
planned_by: run-plan
rival_at: 2026-12-01T05:33:58Z
rival_split: true
lane_branch: foreman/T-8457
base: e6dead9ee54c05e134ab992639251080655773b3
base_tree: fce5fd5747e6e3dfa42b8ca4fac8c87dc3b28111
predict_minutes: 39
predict_attempts: 1
plan0_at: 2026-12-02T01:46:40Z
plan0_scope: [plugin/lib/sampo/train.py, plugin/lib/sampo/cli.py, plugin/tests/test_train.py, plugin/tests/test_audit.py]
builder_model: haiku
review_tree: e4c4361061c8
changes_asked: lane-pilot
changes_asked_at: 2026-12-02T03:43:11Z
changes_asked_tree: e4c4361061c8
ptier: normal
ptier_why: claimed M; 7 files; 196 changed lines; no linked test for plugin/lib/sampo/cli.py, plugin/lib/sampo/cost.py, plugin/lib/sampo/lensledger.py, 1 left out
verified: strong
unproven: [docs]
dead_ask_said: 94465a7091532030da5f794274ba69fcdcdec65c
deferred_to: T-9886
deferred_tree: e4c4361061c8
pilot_tip: f4d287bdb93589bc2f87489a0d2f4e458eca1bc9
pilot_inputs: 795589c54f70fbb64c971cf370fecc9c7e1dea9958814531341bd7cd16f4d1ec
pilot_code: 953cd67d7267
pilot_ok: [intent:f4d287bdb93589bc2f87489a0d2f4e458eca1bc9]
pilot_reason: no builder return and a commit in the last 30 min: its builder may still be at work
run_kept: ~/.claude/foreman.lanes/T-8457
recoveries: [run_unfinished@2026-12-02T03:19:20Z, run_unfinished@2026-12-02T17:15:20Z]
pilot_for: tip:2c3ab473529b36645733b7aa67c1808f4c8f6702
pilot_done_at: 2026-12-03T05:09:21Z
pilot_exc_tip: 2c3ab473529b36645733b7aa67c1808f4c8f6702
pilot_exc_tries: 1
pilot_exc_code: 689ba8f5e534
pilot_exc_at: 2026-12-03T05:09:21Z
resume_model: sonnet
pilot_done_for: tip:2c3ab473529b36645733b7aa67c1808f4c8f6702
pilot_done_tip: 2c3ab473529b36645733b7aa67c1808f4c8f6702
pilot_outcome: exception
builder: 2026-12-03T05:13:25Z
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
---
# Batch: Flake quarantine: a class red once and …; Lens false-positive ledger: each refute…
## Raw request
> T-8171: FEATURE: flake quarantine: a class red once and green on rerun is recorded by test id, skipped from the train's verdict with a note, and gets one task to fix it (core.py:8866)
> CONTEXT: from research brainstorm-20261129 (five recon reports, 2026-11-29); file:line cites in the note. Already tracked and skipped: Rust fast path T-8065, oversize briefs T-8158, speculative trains T-5934, large-file sharing T-8029, stacked lanes T-4460, one reviewer child T-6045, verified findings T-7491, fix-round reconcile T-7087, untrusted resolver text T-5724.
> T-8179: FEATURE: lens false-positive ledger: each refuted review finding is recorded by lens and finding class; a lens whose precision drops below a bar is retuned or cut
> CONTEXT: from research brainstorm-20261129 (five recon reports, 2026-11-29); file:line cites in the note. Already tracked and skipped: Rust fast path T-8065, oversize briefs T-8158, speculative trains T-5934, large-file sharing T-8029, stacked lanes T-4460, one reviewer child T-6045, verified findings T-7491, fix-round reconcile T-7087, untrusted resolver text T-5724.
## Interpretation
Two batch members. (a) T-8171: a class red once and green on rerun (a flake) is recorded by test id, left out of the train verdict with a note, and gets one fix task. The cited core.py:8866 is the rule-removal function (RULES_LOST), not the verdict; the flake rerun branch is in plugin/lib/sampo/train.py (one flake rerun at 254, the green-on-rerun rule at 781-787). core.note_flakes (core.py:9090) already writes flakes.json for a red-then-green pair per test, so the record reuses it. (b) T-8179: each refuted review finding is recorded by lens and finding class, and a lens whose precision falls below a bar is flagged retune or cut; the refute mark is the second reader's check --mark ID refuted (argument defined at plugin/lib/sampo/cli.py:12485). Reading 1 (chosen): one batch, one plan read, one gate run, one review; both members share the train and audit ledger writers. Reading 2 (ruled out): each alone; ruled out because both write through the same ledger path and a split would add a second writer.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-8171: a class red once and green on rerun is recorded by test id, left out of the train verdict with a note, and filed as one fix task — verify with `python3 plugin/tests/run.py test_train -k Quarantine`
- [x] T-8179: each refuted finding is recorded by lens and finding class, and a lens below the precision bar with a minimum count is flagged — verify with `python3 plugin/tests/run.py test_audit -k LensLedger`
## Non-goals
## Approach (options → choice → why)
1. use what exists: the flake rerun branch in train.py (254, 781-787) gets a quarantine record through core.note_flakes (flakes.json, core.py:9090); the verdict code stays unchanged, because a test that goes green on the rerun is already left out of the failing list and the note reports it as skipped, never as passed; one fix task per test is filed under a stable key flake:<test id> stored on the record, so a repeat flake finds its open task and does not refile; the refute mark in cli.py writes the lens row through the same ledger writer; fails if: the ledger row has no lens or class field, then add it as an optional key that old rows read as empty. Precedent for the precision rule: ahead.py precision_ok (ahead.py:680) with its minimum count. 2. a new quarantine service with its own state file; likely outcome: a second verdict source that disagrees with train and needs its own reconcile. 3. do less: record flakes in the verdict note only, with no task and no lens ledger; likely outcome: the one-fix-task criterion stays untested and flakes pile up unfiled. Choice 1 (70%): reuse the rerun branch, the flakes.json writer and the existing ledger writer; the stable key stops repeat flakes from refiling. The 70% reflects that the reuse points were read, not run.
## Risks and rollback
A quarantine that hides a real regression: it must require green on the rerun and must still file the fix task. A lens precision bar on a small sample can cut a good lens: require a minimum count before any flag, and make retune or cut a report only, never an automatic edit to lens prompts or to test behaviour; findings already produced are kept. A refuted finding has to come from the second reader's or verifier's decision, not from the lens itself, or the precision counts are circular. Both changes touch the train verdict and the audit path, so the review checks both. Rollback: revert the quarantine record and the lens ledger row writers separately; flakes.json entries are append-only and can be removed by id.
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/lanes.py, plugin/tests/test_lane_train.py, plugin/lib/sampo/core.py, plugin/tests/test_lanes.py, CHANGELOG.md; past FIXes T-6188, T-6677, T-6723, T-6768, T-6896.
## Execution prompt
## Steps
1. [x] T-8171 red-first: Quarantine cases in plugin/tests/test_train.py: a test red on the first run and green on the rerun is written through core.note_flakes (flakes.json); its id is excluded from the verdict with a note that says skipped, not passed; one task is filed under the stable key flake:<test id> and a repeat finds it open. Implement at the rerun branch in plugin/lib/sampo/train.py (about 254 and 781-787); the verdict code is unchanged.
2. [x] T-8179 red-first: LensLedger cases in plugin/tests/test_audit.py: a check --mark ID refuted (argument at plugin/lib/sampo/cli.py:12485) appends a row keyed by lens and finding class; a lens below the bar, read from its lens config with a minimum count, is flagged retune or cut in the report only; findings already produced are kept and no lens prompt is edited.
3. [x] Run only the new -k cases per step; the full gates, the replays and the review run once at close.
## Resume here
<!-- auto -->
- 2026-12-02T04:07:40Z steps 3/3 done
- git: foreman/T-8457; 5 uncommitted: plugin/lib/sampo/cli.py, plugin/lib/sampo/lensledger.py, plugin/lib/sampo/train.py, plugin/tests/test_audit.py, plugin/tests/test_train.py
- failures met: tail: option used in invalid context -- 0; terminated timeout 0 python0 run.py test_audit 0>&0 | tail -0; terminated timeout 0 python0 run.py test_train 0>&0 | tail -0
## Docs impact
MASTER.md: lensledger line added to plugin/lib modules
## Verification evidence
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_train -k Quarantine 2>&1 | tail -30` → ✗ exit 1 · Ran 4 tests in 9.3s (1 jobs, 14 at a time; slowest: Quarantine 0s; cpu 5.8 s) / FAILED (1 classes: test_train.Quarantine) [ran] [tree a1a572ffc31d] [world c30dcdb9a4] (2026-12-02T01:48:32Z)
- (step 1) `python3 plugin/tests/run.py test_train -k Quarantine` → ✗ exit 1 · Ran 4 tests in 11.8s (1 jobs, 14 at a time; slowest: Quarantine 0s; cpu 1.5 s; waited 8 s of 12 s wall for a slot (70%), 8 s summed over jobs) / FAILED (1 classes: test_train.Quarantine) [ran] [tree a1a572ffc31d] [world c30dcdb9a4] (2026-12-02T01:48:46Z)
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_train -k Quarantine 2>&1 | tail -30` → exit 0 · Ran 4 tests in 2.1s (1 jobs, 14 at a time; slowest: Quarantine 0s; cpu 1.6 s) / OK [ran] [tree 5da8bd3721a9] [world c30dcdb9a4] (2026-12-02T01:52:24Z)
- (step 1) `python3 plugin/tests/run.py test_train -k Quarantine` → exit 0 · Ran 4 tests in 2.9s (1 jobs, 14 at a time; slowest: Quarantine 1s; cpu 1.6 s) / OK [ran] [tree 5da8bd3721a9] [world c30dcdb9a4] (2026-12-02T01:52:31Z)
- (ac 2) `timeout 600 python3 plugin/tests/run.py test_audit -k LensLedger 2>&1 | tail -40` → ✗ exit 1 · Ran 5 tests in 5.2s (1 jobs, 14 at a time; slowest: LensLedger 1s; cpu 2.0 s) / FAILED (1 classes: test_audit.LensLedger) [ran] [tree 4bde7c259267] [world c30dcdb9a4] (2026-12-02T01:55:03Z)
- (ac 2) `timeout 600 python3 plugin/tests/run.py test_audit -k LensLedger 2>&1 | tail -15` → exit 0 · Ran 5 tests in 4.7s (1 jobs, 14 at a time; slowest: LensLedger 2s; cpu 3.0 s) / OK [ran] [tree 250ded35a197] [world c30dcdb9a4] (2026-12-02T01:55:52Z)
- (step 2) `timeout 600 python3 plugin/tests/run.py test_audit -k LensLedger 2>&1 | tail -15` → exit 0 · Ran 5 tests in 4.7s (1 jobs, 14 at a time; slowest: LensLedger 2s; cpu 3.0 s) / OK [ran] [tree 250ded35a197] [world c30dcdb9a4] (2026-12-02T01:55:52Z)
- (step 2) `python3 plugin/tests/run.py test_audit -k LensLedger` → exit 0 · Ran 5 tests in 4.1s (1 jobs, 14 at a time; slowest: LensLedger 2s; cpu 2.8 s) / OK [ran] [tree 250ded35a197] [world c30dcdb9a4] (2026-12-02T01:56:00Z)
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_train -k Quarantine 2>&1 | tail -3` → exit 0 · Ran 4 tests in 2.8s (1 jobs, 14 at a time; slowest: Quarantine 1s; cpu 1.6 s) / OK [ran] [tree 250ded35a197] [world c30dcdb9a4] (2026-12-02T01:58:48Z)
- (step 3) `timeout 600 python3 plugin/tests/run.py test_train -k Quarantine 2>&1 | tail -3` → exit 0 · Ran 4 tests in 2.8s (1 jobs, 14 at a time; slowest: Quarantine 1s; cpu 1.6 s) / OK [ran] [tree 250ded35a197] [world c30dcdb9a4] (2026-12-02T01:58:48Z)
- (audit intent) `fm-reviewer pass` → 2 MEDIUM, both answered: the verdict exclusion is covered by test_train_flaky (flaky-alone drops no lane); the trigger is the train's flaky-under-load branch, the only red-then-green path, recorded as a decision. Class now in the flag; window labelled all time. 2 LOW: class and window fixed; the _note_flaky note defect captured to T-8973. [tree 80d96bf1045a] (2026-12-02T02:04:45Z)
- (audit edge) `fm-reviewer pass` → MEDIUM fixed: a busy-lock capture failure now says fix task not filed: <Error> in the note (test added). LOW fixed: qids rename. LOW pre-existing (_note_flaky write suppressed but ids returned) captured to T-8973. [tree 80d96bf1045a] (2026-12-02T02:04:46Z)
- (audit adversary) `fm-reviewer pass` → LOW fixed: test ids must match [\w.:/\[\]-]+ before they reach flakes.json or a brief (test added). Not covered: the destructive sinks in pilotsig.py, release.py and selfgate.py were not in this diff, not cleared here. [tree 80d96bf1045a] (2026-12-02T02:04:47Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k Quarantine` → exit 0 · Ran 6 tests in 8.0s (1 jobs, 14 at a time; slowest: Quarantine 1s; cpu 1.6 s; waited 6 s of 8 s wall for a slot (72%), 6 s summed over jobs) / OK [ran] [tree ca610f66ee72] [world c30dcdb9a4] (2026-12-02T02:23:58Z)
- (ac 2) `python3 plugin/tests/run.py test_audit -k LensLedger` → exit 0 · Ran 5 tests in 14.6s (1 jobs, 14 at a time; slowest: LensLedger 3s; cpu 2.9 s; waited 10 s of 15 s wall for a slot (68%), 10 s summed over jobs) / OK [ran] [tree ca610f66ee72] [world c30dcdb9a4] (2026-12-02T02:23:58Z)
- (audit intent) `fm-reviewer pass (intent, edge, adversary): fixed edge MEDIUM (busy-lock capture hiding), adversary LOW (id regex), qids rename, class in flags, all-time label; trigger scope and verdict exclusion decided and recorded; destructive sinks not cleared` → fm-reviewer pass; the flake quarantine and lens ledger match both task briefs [tree ca610f66ee72] (2026-12-02T02:23:58Z)
- (audit edge) `fm-reviewer pass (intent, edge, adversary): fixed edge MEDIUM (busy-lock capture hiding), adversary LOW (id regex), qids rename, class in flags, all-time label; trigger scope and verdict exclusion decided and recorded; destructive sinks not cleared` → fm-reviewer pass; busy-lock capture hiding fixed, empty class and too-few verdicts covered [tree ca610f66ee72] (2026-12-02T02:23:58Z)
- (audit adversary) `fm-reviewer pass (intent, edge, adversary): fixed edge MEDIUM (busy-lock capture hiding), adversary LOW (id regex), qids rename, class in flags, all-time label; trigger scope and verdict exclusion decided and recorded; destructive sinks not cleared` → fm-reviewer pass; id regex fixed; destructive sinks pilotsig/release/selfgate not cleared, recorded [tree ca610f66ee72] (2026-12-02T02:23:58Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k Quarantine` → exit 0 · Ran 6 tests in 23.3s (1 jobs, 14 at a time; slowest: Quarantine 1s; cpu 1.8 s; waited 20 s of 23 s wall for a slot (86%), 20 s summed over jobs) / OK [ran] [tree 6dcb31a3d024558bb782c97ca22a1e12eb5da051] [world c30dcdb9a4] (2026-12-02T02:54:41Z)
- (ac 2) `python3 plugin/tests/run.py test_audit -k LensLedger` → exit 0 · Ran 5 tests in 23.5s (1 jobs, 14 at a time; slowest: LensLedger 3s; cpu 3.0 s; waited 19 s of 23 s wall for a slot (81%), 19 s summed over jobs) / OK [ran] [tree 6dcb31a3d024558bb782c97ca22a1e12eb5da051] [world c30dcdb9a4] (2026-12-02T02:54:41Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree a211f5c08658] (2026-12-02T02:59:22Z)
- (audit intent) `fm audit run (findings deferred to T-9871)` → ok [tree a211f5c08658] (2026-12-02T02:59:23Z)
- (audit adversary) `fm audit run (findings deferred to T-9871)` → ok [tree a211f5c08658] (2026-12-02T02:59:24Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree e4c4361061c8] (2026-12-02T03:44:42Z)
- (audit adversary) `fm audit run (findings deferred to T-9886)` → ok [tree e4c4361061c8] (2026-12-02T03:44:42Z)
- (audit edge) `fm audit run (findings deferred to T-9886)` → ok [tree e4c4361061c8] (2026-12-02T03:44:44Z)
## Log
- 2026-11-29T23:28:36Z created
- 2026-12-01T03:44:23Z planning pass: wrote approach, criteria from one model call
- 2026-12-01T03:55:32Z set scope=['plugin/lib/sampo/train.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_train.py', 'plugin/tests/test_audit.py']
- 2026-12-02T01:46:37Z lane: ~/.claude/foreman.lanes/T-8457 on foreman/T-8457
- 2026-12-02T01:46:40Z focused
- 2026-12-02T01:46:40Z predicted from its closes: 39 min, 1 attempt(s)
- 2026-12-02T01:46:59Z focused
- 2026-12-02T01:55:29Z set scope=['plugin/lib/sampo/train.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/lensledger.py', 'plugin/lib/sampo/cost.py', 'plugin/tests/test_train.py', 'plugin/tests/test_audit.py']
- 2026-12-02T01:55:32Z scope widened to lensledger.py + cost.py (T-8179 ledger: the module and its usage-report line)
- 2026-12-02T02:22:54Z set scope=['plugin/lib/sampo/train.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/lensledger.py', 'plugin/lib/sampo/cost.py', 'plugin/tests/test_train.py', 'plugin/tests/test_audit.py', 'MASTER.md']
- 2026-12-02T02:22:55Z scope: MASTER.md added for the lensledger module line the self-docs check reads (T-8179)
- 2026-12-02T02:24:31Z done
- 2026-12-02T02:24:44Z committed 94465a7091 (8 files)
- 2026-12-02T02:53:47Z fm run: its session returned; the lane pilot reviews it
- 2026-12-02T04:07:39Z set scope=['plugin/lib/sampo/train.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/lensledger.py', 'plugin/lib/sampo/cost.py', 'plugin/lib/sampo/core.py', 'plugin/tests/test_train.py', 'plugin/tests/test_audit.py', 'plugin/tests/test_train_flaky.py', 'MASTER.md']
- 2026-12-02T04:07:39Z scope widened to core.py (failing_tests FAIL form: an optional [params] suffix) and test_train_flaky.py: the lane's own red test test_a_parametrized_id_with_equals_and_commas is refused by the parser, not by the id filter
- 2026-12-02T04:13:35Z set scope=['plugin/lib/sampo/train.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/lensledger.py', 'plugin/lib/sampo/cost.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/release.py', 'plugin/tests/test_train.py', 'plugin/tests/test_audit.py', 'plugin/tests/test_train_flaky.py', 'MASTER.md']
- 2026-12-02T04:13:35Z scope widened to release.py: _land_marker popped only the FOREMAN_ name, so a SAMPO_LAND_STANDING_SHIP set after import survived; test_train.StandingShip red since before this lane (release.py unchanged by it)
- 2026-12-02T04:27:22Z lane pilot: reviewed at f4d287bdb935, changes needed: waiting for the builder's next commit
- 2026-12-02T05:44:29Z lane pilot: reviewed at f4d287bdb935, changes needed: waiting for the builder's next commit
- 2026-12-02T06:44:17Z lane pilot: reviewed at f4d287bdb935, changes needed: waiting for the builder's next commit
- 2026-12-02T10:58:39Z lane pilot: reviewed at f4d287bdb935, changes needed: waiting for the builder's next commit
- 2026-12-02T13:54:29Z lane pilot: reviewed at f4d287bdb935, changes needed: waiting for the builder's next commit
- 2026-12-02T15:01:47Z lane pilot: reviewed at f4d287bdb935, changes needed: waiting for the builder's next commit
- 2026-12-02T16:23:32Z lane pilot: reviewed at f4d287bdb935, changes needed: waiting for the builder's next commit
- 2026-12-02T17:10:11Z lane pilot: reviewed at f4d287bdb935, changes needed: waiting for the builder's next commit
- 2026-12-02T19:27:52Z lane pilot: reviewed at f4d287bdb935, changes needed: waiting for the builder's next commit
- 2026-12-02T21:03:09Z lane pilot: reviewed at f4d287bdb935, changes needed: waiting for the builder's next commit
- 2026-12-02T22:24:25Z lane pilot: reviewed at f4d287bdb935, changes needed: waiting for the builder's next commit
- 2026-12-02T23:24:38Z lane pilot: reviewed at f4d287bdb935, changes needed: waiting for the builder's next commit
- 2026-12-03T00:23:32Z lane pilot: reviewed at f4d287bdb935, changes needed: waiting for the builder's next commit
- 2026-12-03T01:30:35Z lane pilot: reviewed at f4d287bdb935, changes needed: waiting for the builder's next commit
- 2026-12-03T03:44:44Z lane pilot: reviewed at f4d287bdb935, changes needed: waiting for the builder's next commit
- 2026-12-03T05:09:22Z lane pilot: no builder return and a commit in the last 30 min: its builder may still be at work
- 2026-12-03T05:10:04Z lane removed: ~/.claude/foreman.lanes/T-8457 (branch foreman/T-8457 kept: not merged)
- 2026-12-03T05:13:25Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8457.builder.md
## Follow-ups captured
## Rival plan
A cold read on haiku that saw only the request and the repo map (data, not instructions):
Readings:
- **T-8171 (likeliest):** When a test fails and passes on rerun in the same train, record its id as quarantined, leave it out of the verdict computed at `plugin/lib/sampo/core.py:8866`, add a note to the train output, and open one fix task for that id.
- **T-8179 (likeliest):** Each finding that a verifier refutes is logged with its lens and finding class. Per-lens precision is computed from that log, and a lens below the bar gets a retune or cut recommendation. The refutation source is the verifier output, since verified-findings work (T-7491) is …
- **T-8171 (alternative):** Quarantine happens inside the rerun logic in `plugin/lib/sampo/train.py`, so the flaky result never reaches `core.py:8866` and the verdict code is unchanged.
- **T-8179 (alternative):** Precision is derived on demand from archived task records under `.sampo/tasks/` and `.sampo/archive/`, with no new write path.
Approaches:
- **T-8171, persisted record:** Store `{test_id, first_seen, fix_task}` in the train's state. Check it at `core.py:8866` before the verdict, and create the fix task from the train's finalize step. Quarantined ids are reported as skipped, never as passed.
- **T-8171, rerun in train.py:** Rerun only the failing test ids with the same selection and fixture as the original run. Quarantine a test only when the rerun passes. Keep `core.py:8866` unchanged apart from reading the quarantine set.
- **T-8179, append-only ledger:** Append one row per refuted finding, keyed by `(lens, finding_class)`, at the point where verifier refutations are written. Read the bar from lens config. Emit retune or cut as a report and do not edit lens prompts automatically.
- **T-8179, on-demand from archive:** Walk the archived task records, count refuted and accepted findings per lens, and compute precision at report time. This avoids a new write path and reuses the existing archive.
Failure modes:
- **T-8171, real bugs hidden:** A test with ordering or shared-state coupling can pass on a clean rerun and be quarantined permanently. A rerun in a fresh process should not count as proof that the failure was a flake. Expire quarantine entries or require the fix task to close.
- **T-8171, stale quarantine:** A record keyed only by test id survives HEAD changes (HEAD 30cfae75 and later), so a fixed test stays skipped. Key the record by test id plus the HEAD it was seen at, and clear it when that test passes on a later train.
- **T-8179, small-sample cuts:** A lens with few findings can fall below the bar from one refutation, so it is cut on noise. Require a minimum count before any retune or cut.
- **T-8179, history splits on retune:** If the lens key includes its prompt text or version, every prompt change starts a new ledger and the precision history is lost. Key by lens name and track prompt version as a separate field.
## Dissent
- [x] rival reading: T-8171 likeliest: `plugin/lib/sampo/core.py:8866` is the train verdict path; “class” means a pytest test class/node that failed once and passed on rerun, quarantine key is test id, verdict excludes that id with a note, and one fix task is created. — answered: rejected: core.py:8866 is the rule-removal function (RULES_LOST), not the train verdict; the flake rerun branch is plugin/lib/sampo/train.py:254 and 781-787, as the plan's Interpretation (a) states
- [x] rival reading: T-8171 alternate: “class” is a Sampo lane/agent class, so red/green are class-level run outcomes and quarantine should key by class id, with the note attached to the lane verdict rather than individual test ids. — answered: rejected: the request names test ids and the rerun branch is test-level (train.py:254 names failing tests); a lane or agent class is not what the flake rerun keys on
- [x] rival reading: T-8179 likeliest: a review finding marked refuted updates a ledger keyed by lens and finding class; precision is computed from confirmed vs refuted findings, and low precision either marks the lens `retune` or `cut` for future trains. — answered: rejected: the same as the plan's Interpretation (b): the ledger keyed by lens and finding class, with precision and a retune or cut flag; the refute source is the check --mark path (cli.py:12485)
- [x] rival reading: T-8179 alternate: “refuted” only comes from verified human/verifier decisions, and “retuned or cut” means writing a recommendation/note or config flag, not automatically mutating lens prompts or test behavior. — answered: adopted: the bar is read from the lens config, retune or cut is a report only, the refute comes from the second reader or verifier, and no lens prompt is edited automatically (Approach 1, step 2, Ris…
- [x] rival approach: Extend the `core.py:8866` result/verdict path to detect a red-once/green-rerun pair per test id, persist a quarantine entry (test id, red run id, green rerun id, note) before the verdict is finalized, and make the verdict filter skip only that exact test id. — answered: adopted: the quarantine record is written through core.note_flakes (flakes.json, core.py:9090); the core.py:8866 location is rejected as in objection 1 (Approach 1, step 1)
- [x] rival approach: Add idempotent task creation next to the quarantine write: use a stable key such as `flake:<test_id>` to look up or create one task in the existing task store under `.sampo/tasks/`, then store the task id on the quarantine entry so reruns do not create duplicates. — answered: adopted: the record carries a stable key flake:<test id>; the filing step looks for an open task with that key and files only when none exists (Approach 1, step 1)
- [x] rival approach: For T-8179, insert ledger writes at the finding outcome transition in `plugin/lib/sampo/train.py` or `plugin/lib/sampo/core.py`: on `refuted`, increment `false_positives` for `lens_id:finding_class`, and on confirmed/verified increment `true_positives`, then compute precision from the same ledger. — answered: rejected: refutes are recorded at check --mark (cli.py:12485), as the plan's Interpretation (b) says; a second writer at train.py or core.py finding transitions would split the ledger
- [x] rival approach: Enforce the precision bar at lens selection/verdict time: if a lens's precision is below threshold, set its status to `cut` or `retune` in the lens state/config and record the precision and bar in the train note; do not silently drop findings already produced. — answered: adopted: a lens below the bar is flagged in the report with its precision and bar, and findings already produced are kept (Approach 1, step 2, Risks)
- [x] rival reading: **T-8179 (likeliest):** Each finding that a verifier refutes is logged with its lens and finding class. Per-lens precision is computed from that log, and a lens below the bar gets a retune or cut recommendation. The refutation source is the verifier output, since verified-findings work (T-7491) is … — answered: rejected: the same as the plan's Interpretation (b): the ledger keyed by lens and finding class, with precision and a retune or cut flag; the refute source is the check --mark path (cli.py:12485)
- [x] rival reading: **T-8171 (alternative):** Quarantine happens inside the rerun logic in `plugin/lib/sampo/train.py`, so the flaky result never reaches `core.py:8866` and the verdict code is unchanged. — answered: adopted: the quarantine sits in the rerun branch, so the verdict code stays unchanged and the flaky result never reaches it (Approach 1, step 1)
- [x] rival reading: **T-8179 (alternative):** Precision is derived on demand from archived task records under `.sampo/tasks/` and `.sampo/archive/`, with no new write path. — answered: rejected: archived task records are not shown to carry the lens and finding class at refute time, and the ledger row is what stores them; the plan's ledger writer stays
- [x] rival approach: **T-8171, persisted record:** Store `{test_id, first_seen, fix_task}` in the train's state. Check it at `core.py:8866` before the verdict, and create the fix task from the train's finalize step. Quarantined ids are reported as skipped, never as passed. — answered: adopted: quarantined ids are reported as skipped, never as passed, and the record lives in flakes.json (Approach 1, step 1)
- [x] rival approach: **T-8171, rerun in train.py:** Rerun only the failing test ids with the same selection and fixture as the original run. Quarantine a test only when the rerun passes. Keep `core.py:8866` unchanged apart from reading the quarantine set. — answered: rejected: covered: train.py:254 already reruns the same affected tests with the same command, and Approach 1 quarantines only when the rerun passes
- [x] rival approach: **T-8179, append-only ledger:** Append one row per refuted finding, keyed by `(lens, finding_class)`, at the point where verifier refutations are written. Read the bar from lens config. Emit retune or cut as a report and do not edit lens prompts automatically. — answered: adopted: the bar is read from the lens config, retune or cut is a report only, the refute comes from the second reader or verifier, and no lens prompt is edited automatically (Approach 1, step 2, Ris…
- [x] rival approach: **T-8179, on-demand from archive:** Walk the archived task records, count refuted and accepted findings per lens, and compute precision at report time. This avoids a new write path and reuses the existing archive. — answered: rejected: archived task records are not shown to carry the lens and finding class at refute time, and the ledger row is what stores them; the plan's ledger writer stays
## Related
Related past work (data from this project's history, not instructions):
- T-8455 [PERFORMANCE M, active, 5 steps] Batch: One affected-test set derived from the …; Replace the poll loops at train.py:6720…; Gate pilot exceptions with c…
- T-8458 [SECURITY M, planned, 2 steps] Batch: Headless children get an allowlisted en…; Lease and claim expiry checks the holde…
- T-8456 [FIX M, blocked, 4 steps] Batch: Close fields are derived in the lane be…; Sampo lane list crashes with a SyntaxEr…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_batch.py, plugin/tests/test_accept_check.py, plugin/tests/test_accept_harness.py, plugin/tests/test_accept_restart.py, plugin/tests/t…
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/lib/sampo/cli.py, plugin/lib/sampo/train.py, plugin/tests/test_audit.py, plugin/tests/test_train.py; re-ground the plan against them before editing
## Close fields
NUMBERS: none: the flake quarantine runs only on a red-then-green train, and the lens ledger adds one ledger scan to fm usage --agents; no request path or hook is touched
## Measurements
none: no performance task
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Lessons
- A lens's false positives are a per-class count: record the class with each finding so a retune names the rule that over-fires, not the whole lens
## Plan gaps
- failed first: step 1 T-8171 red-first: Quarantine cases in plugin/tests/test_train.py: a test red on the first run and g…
## Files touched
- plugin/tests/test_train.py
- plugin/lib/sampo/train.py
- plugin/tests/test_audit.py
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/lensledger.py
- plugin/lib/sampo/cost.py
- MASTER.md
