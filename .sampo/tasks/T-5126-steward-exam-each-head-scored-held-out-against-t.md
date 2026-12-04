---
id: T-5126
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/steward_exam.py, plugin/lib/fmsteward_exam.py, plugin/lib/sampo/louhi.py, plugin/tests/test_steward_exam.py]
depends_on: [T-5120, T-5121, T-5124, T-5012]
source: user
created: 2026-11-19T06:10:47Z
updated: 2026-11-28T08:22:28Z
parent: T-4315
big_key: exam
big_sig: da30507e
harness_plan: big
batched_in: T-6684
---
# Steward exam: each head scored held out against the rule it replaces on the existing model bench, live only when it wins
## Raw request
> Child exam of T-4315 (The steward): Steward exam: each head scored held out against the rule it replaces on the existing model bench, live only when it wins
## Interpretation
T-4315's Design, the interfaces this child touches:
- reuses, not rebuilt: T-2976 (done) the leave-one-project-out bench in plugin/lib/sampo/louhi.py: loo_models(p, rows, contestants) with a per-row path baseline, _gate (bootstrap lower bound over held-out projects, no project worse) and m-run ids that models.EXAM_RUN matches; steward_exam.py enters the steward heads as contestants of that bench (T-4109 asks for exactly this) instead of writing a second exam
## Assumptions (confidence)
## Acceptance criteria
- [ ] sampo steward exam scores every head through louhi.loo_models (a steward contestant, each row path the rule it replaces) plus a time-split arm and a cold-start arm (a held-out project first 20 tasks), writes bench rows with backend steward and a steward_exam ledger event with held-out score, rule score and p50 ms per head, and --adopt writes a model-live decision row for steward-USE citing the m-run id (models.live then holds) only for a head that louhi._gate adopts and that beats its rule on the time split; a losing head gets none — verify with `python3 plugin/tests/run.py test_steward_exam`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] plugin/lib/sampo/louhi.py: loo_models takes the uses and the label key per use (defaults BENCH_USES and type or tier, today's callers unchanged)  <- CURRENT
2. [ ] plugin/lib/sampo/steward_exam.py: rows from steward_labels over lake.projects() with the rule per use as path (core.guess_tier, the steward keyword priors, find.precision, the lens floor), the time-split and cold-start arms, run(p, args) with --adopt through models._set_state
3. [ ] plugin/tests/test_steward_exam.py: planted lake with a head that wins and one that loses; only the winner gets a decision row and models.live holds for it alone
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:10:47Z created
- 2026-11-19T06:18:18Z set depends_on=['T-5120', 'T-5121', 'T-5124', 'T-5012']
- 2026-11-26T01:50:24Z batched into T-6684
## Follow-ups captured
- [ ] CLEAN: louhi computed-path unlinks (plugin/lib/sampo/louhi.py:3017 os.unlink(join(dst, rel)): an absolute rel escapes dst; :3343 os.unlink(tool)) need an under-the-root check (pre-existing, found in T-5037's audit) (f-007f840c discovered)
- [ ] FEATURE: louhi.py has 10 pre-existing rmtree, unlink and kill_group sinks reached from test_lane_brief.py that nobody has cleared; a task to audit them is worth opening (f-71913c67 discovered)
