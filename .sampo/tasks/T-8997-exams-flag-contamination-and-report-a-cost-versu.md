---
id: T-8997
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-30T18:41:19Z
updated: 2026-12-03T07:07:38Z
asked: verbatim
---
# Exams flag contamination and report a cost-versus-pass front with always-valid intervals
## Raw request
> FEATURE: Exams flag contamination and report a cost-versus-pass front with always-valid intervals
> CONTEXT: The user, 2026-11-30: "super research/brainstorm how we can super improve the intelligence/quality of sampo, without increasing cost or reducing efficiency/performance, etc. to be way smarter than frontier models like opus and fable, with local models like [a 27B model on the LAN box], for example". Brainstorm T-8878 (research note brainstorm-20261130-intelligence): 444 ideas in 26 clusters, every cluster grounded in the code. A 27B model beats a frontier model only on narrow, checkable work, through verifiers, selection among samples, test-time compute spent where candidates disagree, and learning from the ledger; these tasks build those levers. Every task holds cost flat or lower and adds nothing to a train's or lane's critical path. Local models stay on shadow lanes and idle work under T-8197's duty cap until shadow parity and speed match.
> CONTEXT: Grounding: bench.py (about lines 1013, 1052, 1291), louhi.py (502, 790) and outcomes.py (179-230) score runs, but nothing checks whether an exam task's answer is reachable from recall, lessons or briefs the model sees; no scorecard shows the cost-versus-pass-rate front per role and setting; intervals assume a fixed sample size although runs are watched as they come in. Missing: (1) an exam task whose fix (or a near copy) appears in what the model is given is flagged and scored apart; (2) the scorecard draws the Pareto front of cost versus pass rate per role; (3) pass rates carry confidence sequences, so stopping a run early stays honest. This changes scoring code only: no Claude-model benchmark runs come from it (the user's rule).
> DONE-WHEN: an exam task whose fix appears in recall is flagged and scored apart :: python3 plugin/tests/run.py test_exam -k contamination
> DONE-WHEN: the scorecard lists the cost-versus-pass front :: python3 plugin/tests/run.py test_bench -k pareto
> DONE-WHEN: pass-rate intervals stay valid under early stopping :: python3 plugin/tests/run.py test_bench -k always_valid
## Interpretation
Reading 1 (chosen): three small pure scoring helpers, no model runs. (a) plugin/lib/sampo/examhard.py: contamination flag for a hard-exam pack, meaning the reference fix (added lines of reference vs start) or a near copy appears in the texts the model is given (recall, lessons, brief), and a score split that reports flagged packs apart from clean ones. (b) plugin/lib/sampo/bench.py scorecard() also lists the cost-versus-pass Pareto front over saved runs. (c) bench.py pass rates carry an always-valid confidence sequence. Reading 2 (ruled out): wiring live recall/lesson capture into every exam run and running new benchmarks, because the request says scoring code only and the user's rule bars Claude-model benchmark runs; callers pass the seen texts in.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a hard-exam pack whose reference fix (or a near copy) appears in the texts the model sees is flagged and scored apart from clean packs — verify with `python3 plugin/tests/run.py test_exam -k contamination`
- [ ] the bench scorecard lists the cost-versus-pass Pareto front (dominated points left out) — verify with `python3 plugin/tests/run.py test_bench -k pareto`
- [ ] pass-rate intervals are always-valid: they widen with fewer runs and cover the true rate at every stopping point in a simulated peek-every-run sequence — verify with `python3 plugin/tests/run.py test_bench -k always_valid`
## Non-goals
## Approach (options → choice → why)
Option 1: pure helpers examhard.contamination(pack_dir, seen_texts) using normalized added-line shingles plus difflib ratio for near copies, examhard.split_score(rows) separating flagged rows, bench.pareto_front(points) and bench.confidence_seq(hits, n, alpha) (Hoeffding radius with alpha_n = alpha/(n(n+1)), valid at every n by a union bound), scorecard() prints the front and the interval; likely outcome: three tests green, no run cost, small diff. Option 2: use-what-exists: reuse models.wilson_lower for the interval and no new helper; fails if early stopping is the point, because Wilson is fixed-n and its coverage breaks when peeking (the test checks a stopped run still covers). Option 3: do-less: only flag contamination and skip front and interval; fails if the second and third DONE-WHEN lines stay red. Option 4: mixture-boundary confidence sequence (Robbins) for tighter bounds; fails if complexity and float edge cases outweigh the gain at the sample sizes (tens of cases). Choice 1 (75%): simplest valid, testable pure code with no extra cost on any critical path.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Test first in plugin/tests/test_exam.py: class ExamContamination building a pack via the examhard fixtures (START/REFERENCE as in test_exam_hard_check.py); assert exact and near-copy (renamed variable) fix text in seen_texts flags it, unrelated text does not, and split_score reports flagged and clean rates apart; see red  <- CURRENT
2. [ ] Add examhard.reference_fix(pack_dir), contamination(pack_dir, seen_texts) and split_score(rows) (pure, no model call, bounded read via MAX_META); go green
3. [ ] Test first in plugin/tests/test_bench.py: BenchPareto (dominated points dropped, ties kept once, cost-ascending order) and BenchAlwaysValid (radius shrinks with n, wider than Wilson at n, a seeded simulation of peeking after every run never leaves the interval more than alpha of the time); see red
4. [ ] Add bench.pareto_front and bench.confidence_seq, and extend scorecard() to print the front per model and a pass interval, in both json and text output; go green
5. [ ] Run python3 plugin/tests/run.py test_bench test_exam, then sampo check --affected; note in the docs that no benchmark run is involved
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_exam -k contamination` → ✗ exit 1 · run.py: no test matches test_exam with -k contamination [ran] [world c30dcdb9a4] (2026-12-03T07:07:38Z)
- (ac 2) `python3 plugin/tests/run.py test_bench -k pareto` → ✗ exit 1 · run.py: no test matches test_bench with -k pareto [ran] [world c30dcdb9a4] (2026-12-03T07:07:38Z)
- (ac 3) `python3 plugin/tests/run.py test_bench -k always_valid` → ✗ exit 1 · run.py: no test matches test_bench with -k always_valid [ran] [world c30dcdb9a4] (2026-12-03T07:07:38Z)
## Log
- 2026-11-30T18:41:19Z created
## Follow-ups captured
