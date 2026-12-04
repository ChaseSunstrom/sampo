---
id: T-8993
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-30T18:41:19Z
updated: 2026-12-03T07:21:35Z
asked: verbatim
inferred_deps: [T-3761, T-8895, T-8896, T-8917]
inferred_why: T-3761: named in its request; T-8895: named in its request; T-8896: named in its request; T-8917: named in its request
---
# Clean ledger labels, score predictions against outcomes, and rank recall by what…
## Raw request
> FEATURE: Clean ledger labels, score predictions against outcomes, and rank recall by what builders used
> CONTEXT: The user, 2026-11-30: "super research/brainstorm how we can super improve the intelligence/quality of sampo, without increasing cost or reducing efficiency/performance, etc. to be way smarter than frontier models like opus and fable, with local models like [a 27B model on the LAN box], for example". Brainstorm T-8878 (research note brainstorm-20261130-intelligence): 444 ideas in 26 clusters, every cluster grounded in the code. A 27B model beats a frontier model only on narrow, checkable work, through verifiers, selection among samples, test-time compute spent where candidates disagree, and learning from the ledger; these tasks build those levers. Every task holds cost flat or lower and adds nothing to a train's or lane's critical path. Local models stay on shadow lanes and idle work under T-8197's duty cap until shadow parity and speed match.
> CONTEXT: Grounding: verifier.py's labelled rows mix bench, exam and test-fixture closes with real ones; outcomes.py (about line 1161) and cli.py's outcomes.predict (5904) predict, but nothing scores the predicted fix-round count against the real one; recall.py (230, 307) ranks by a 180-day half-life with no use signal; friction.py (779); lessons carry no confidence. Missing: (1) every ledger row carries its source, and bench, exam and fixture rows never train or score the verifier or outcomes models; (2) each lane logs its predicted fix rounds beside the actual, and a report shows the error by tier; (3) each recalled item in a brief carries an id, the close records which ids the builder cited or used, and recall ranks by use as well as age; (4) a lesson's confidence rises when a lane that applied it passes first time and falls when it does not. Related: T-3761 (semantic retrieval), T-8917 (compound learnings), T-8895 and T-8896 (predicted cost and first-pass order).
> DONE-WHEN: bench, exam and fixture rows are left out of the verifier's training rows :: python3 plugin/tests/run.py test_verifier -k label_source
> DONE-WHEN: a lane's predicted and actual fix rounds are logged and the error reported :: python3 plugin/tests/run.py test_outcomes -k fix_round_prediction
> DONE-WHEN: recall ranks an item the builders used above an equally old unused one :: python3 plugin/tests/run.py test_recall -k used_items
## Interpretation
Reading 1 (chosen): the three DONE-WHEN levers, each small and off every critical path: (a) lake rows carry a prov.kind (real, bench, exam, fixture) and verifier.labelled drops the non-real ones from training and scoring; (b) each close logs the fix rounds a lane actually ran beside the median predicted for its type and tier, and outcomes reports the error by tier; (c) a close records which recalled ids (the brief's Related section) the builder cited elsewhere in the brief, and recall.recall multiplies a brief hit's score by a small use boost on top of the 180-day age decay. Reading 2 (ruled out): also item (4), lesson confidence rising and falling with first-pass lanes, and an outcomes-model filter: no DONE-WHEN names them, T-8917 and T-8896 own the neighbouring ground, so item 4 is captured as a follow-up. Reading 3 (ruled out): semantic retrieval (T-3761) is L-sized.
## Assumptions (confidence)
## Acceptance criteria
- [ ] bench, exam and fixture rows are left out of the verifier's training rows — verify with `python3 plugin/tests/run.py test_verifier -k label_source`
- [ ] a lane's predicted and actual fix rounds are logged and the error reported by tier — verify with `python3 plugin/tests/run.py test_outcomes -k fix_round_prediction`
- [ ] recall ranks an item the builders used above an equally old unused one — verify with `python3 plugin/tests/run.py test_recall -k used_items`
## Non-goals
## Approach (options → choice → why)
Option 1: classify in lake._project_rows from the project path markers (.fm-scratch, /smoke, claude-ops/) or a brief meta source of bench, exam, fixture or smoke, write it to row['prov']['kind'], verifier.labelled skips kind != real (rows with no kind count as real); outcomes.record_close stores fix_rounds and predict_fix_rounds from the closes.jsonl median (5 samples minimum, like predict()); recall.used_ids(b) reads the Related ids cited in other sections, cli's task_done logs them and bumps a small recall_used.json counter in the project dir, recall() multiplies by 1 + 0.15*min(n,4). likely outcome: three tests green, no new ledger scan, no hot-path cost, about 120 lines. Option 2: use-what-exists: reuse the lesson_shown events and c.ledger_events for the use count; likely outcome: shown is not used, and a ledger scan per recall costs more than a counter file. Option 3: do-less: only tag rows and report errors, no recall boost; fails if: the third DONE-WHEN (used above unused) stays red. Option 4: classify by tempdir path; fails if: every test project lives in a tempdir, so the lake and verifier tests would lose all their rows. Choice 1 (80%): the smallest change that turns all three DONE-WHEN commands green with no extra work on a lane's or train's path.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Test first in plugin/tests/test_verifier.py: test_label_source_leaves_out_bench_exam_fixture (rows built with row() plus prov kind bench, exam and fixture; labelled() and train() ignore them, a row with no kind still counts) and a lake export check that a project path under .fm-scratch gets prov.kind fixture. Red today. Then add kind classification in plugin/lib/sampo/lake.py _project_rows and the filter in plugin/lib/sampo/verifier.py labelled().  <- CURRENT
2. [ ] Test first in plugin/tests/test_outcomes.py class Predictions: test_fix_round_prediction_is_logged_beside_the_actual_and_reported_by_tier (seed closes with fix_rounds via record_close, finish a task whose ledger holds two lane-pilot changes_asked events, assert task_done carries predict_fix_rounds and fix_rounds and that the calibration report lists the mean error per tier). Red today. Then in plugin/lib/sampo/outcomes.py add fix_rounds to the record_close row keys, predict_fix_rounds(p, typ, tier) as a median with a 5-sample minimum, and fix_round_rows(p) plus a report line appended to the calibration lines; in plugin/lib/sampo/cli.py near the task_done logged block count the task's lane-pilot changes_asked events and log both numbers.
3. [ ] Test first in plugin/tests/test_recall.py: test_used_items_rank_above_an_equally_old_unused_one (two finished briefs with the same words and age, one id in recall_used.json; recall() puts it first; a brief with a Related id cited in its Approach text records that id at close). Red today. Then add recall.used_ids(b), recall.note_used(p, ids) (atomic small counter file in the project dir) and the 1 + 0.15*min(n,4) factor in recall() beside act(kind, extra); call note_used from the cli close path.
4. [ ] Run the three criteria commands plus python3 plugin/tests/run.py test_lake test_verifier test_outcomes test_recall, then sampo check --affected. Capture item 4 (lesson confidence from first-pass lanes) as a follow-up with sampo capture --source discovered.
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_verifier -k label_source` → ✗ exit 1 · run.py: no test matches test_verifier with -k label_source [ran] [world c30dcdb9a4] (2026-12-03T07:21:35Z)
- (ac 2) `python3 plugin/tests/run.py test_outcomes -k fix_round_prediction` → ✗ exit 1 · run.py: no test matches test_outcomes with -k fix_round_prediction [ran] [world c30dcdb9a4] (2026-12-03T07:21:35Z)
- (ac 3) `python3 plugin/tests/run.py test_recall -k used_items` → ✗ exit 1 · run.py: no test matches test_recall with -k used_items [ran] [world c30dcdb9a4] (2026-12-03T07:21:35Z)
## Log
- 2026-11-30T18:41:19Z created
## Follow-ups captured
