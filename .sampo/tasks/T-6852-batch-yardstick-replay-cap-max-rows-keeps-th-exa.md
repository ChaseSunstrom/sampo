---
id: T-6852
type: FEATURE
tier: M
status: blocked
priority: normal
scope: [plugin/lib/sampo/yardstick.py, plugin/lib/sampo/replay.py, plugin/lib/sampo/rune.py, plugin/tests/test_yardstick.py, plugin/tests/test_replay.py]
depends_on: []
source: discovered
created: 2026-11-26T01:51:53Z
updated: 2026-12-01T15:45:31Z
asked: derived
batch: [T-6455, T-6456]
planned_by: run-plan
plan_verify: [python3 -m pytest plugin/tests/test_yardstick.py plugin/tests/test_replay.py -q, python3 -m pytest plugin/tests/test_exam.py -q]
lane: ~/.claude/foreman.lanes/T-6852
lane_branch: foreman/T-6852
base: e8af6d6206d350d631a880f52dfed979928a021e
base_tree: 9d08cf8a235e4f6aa6d51819faa0bcbafb907949
predict_minutes: 25
predict_attempts: 1
plan0_at: 2026-11-28T05:10:28Z
plan0_scope: [plugin/lib/sampo/yardstick.py, plugin/lib/sampo/replay.py, plugin/lib/sampo/rune.py, plugin/tests/test_yardstick.py, plugin/tests/test_replay.py]
base_note: Calibration: this plan states Choice 70% where FEATURE M closes (909) held on the first finish 96% of the time: 26 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
lane_started: 2026-11-28T05:10:35Z
builder_model: haiku
paused_tree: b2db90ee35b324a369b0a0c460adbf12e6eb671d
run_kept: ~/.claude/foreman.lanes/T-6852
parked_tip: e8af6d6206d350d631a880f52dfed979928a021e
parked_for: T-9522
---
# Batch: Yardstick replay cap: MAX_ROWS keeps th…; Exam files named by tower (rune.py:49-5…
## Raw request
> T-6455: yardstick replay cap: MAX_ROWS keeps the first rows in source order (slug order for replay), not the newest; the comment says oldest files drop first
> T-6456: exam files named by tower (rune.py:49-50) are not read by the replay reader (_replay_rows)
## Interpretation
Reading 1: do T-6455, T-6456 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6852. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-6455: Yardstick replay cap: MAX_ROWS keeps the first rows in source order (slug order for replay), not the newest; the comment says oldest files drop first works — verify with `python3 plugin/tests/run.py test_yardstick -k ReplayCapKeepsNewest`
- [ ] T-6456: Exam files named by tower (rune.py:49-50) are not read by the replay reader (_replay_rows) works — verify with `python3 plugin/tests/run.py test_rune -k ReplayReadsTowerNamedExams`
## Non-goals
## Approach (options → choice → why)
1. use what exists: change the MAX_ROWS cap in the yardstick replay reader to keep the newest rows by file order, and point _replay_rows at the tower-named exam files that rune.py:49-50 writes; assumes a test_yardstick module exists, otherwise create it under plugin/tests; fails if: the replay reader has no file-ordering key to sort by. 2. do less: fix only T-6455 and leave the exam-file read path for a later task; likely outcome: the replay still ignores tower-named exams and T-6456 stays open. 3. one change set covering both members, with a red test for each written first; likely outcome: one reviewable diff touching the reader and the cap together. 4. rewrite the replay reader wholesale; fails if: existing replay callers depend on the old row order. Choice 3 (70%): both members sit in the same reader path, so one change set with two red tests is cheapest and each member closes on its own criterion.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_genesis.py, plugin/lib/sampo/moonscale.py, plugin/tests/test_moons_scale.py, docs/map/files-lib-4.md, MASTER.md.
## Execution prompt
## Steps
1. [x] T-6455: Yardstick replay cap: MAX_ROWS keeps the first rows in source order (slug order for…
2. [ ] T-6456: Exam files named by tower (rune.py:49-50) are not read by the replay reader (_replay_rows)  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_yardstick -k ReplayCapKeepsNewest` → exit 0 · Ran 2 tests in 1.8s (1 jobs, 16 at a time; slowest: ReplayCapKeepsNewest 0s; cpu 1.3 s) / OK [ran] [tree b2db90ee35b3] [world c30dcdb9a4] (2026-11-28T05:12:21Z)
- (step 2) `python3 plugin/tests/run.py test_rune -k ReplayReadsTowerNamedExams` → ✗ exit 1 · run.py: no test matches test_rune with -k ReplayReadsTowerNamedExams [ran] [tree b2db90ee35b3] [world c30dcdb9a4] (2026-11-28T05:12:24Z)
## Log
- 2026-11-26T01:51:53Z created
- 2026-11-27T14:22:29Z planning pass: wrote approach, criteria from one model call
- 2026-11-27T14:22:38Z planning pass: scope plugin/lib/sampo/yardstick.py, plugin/lib/sampo/replay.py, plugin/lib/sampo/rune.py, plugin/tests/test_yardstick.py, plugin/tests/test_replay.py
- 2026-11-28T05:10:26Z lane: ~/.claude/foreman.lanes/T-6852 on foreman/T-6852
- 2026-11-28T05:10:28Z focused
- 2026-11-28T05:10:28Z predicted from its closes: 25 min, 1 attempt(s)
- 2026-11-28T05:10:42Z focused
- 2026-11-28T05:12:53Z blocked: T-6456 can't be finished as written: _replay_rows does not exist in plugin/, there is no test_rune module and no ReplayReadsTowerNamedExams test; rune.py:49-50 is root()/home() and the tower exam readers already use home(p). T-6455 is green with no code change: two regression tests (ReplayCapKeepsNewest, uncommitted in plugin/tests/test_yardstick.py) pass on the base and fail when the sort order is flipped. Needs the intended replay reader named before step 2.
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6797 [CLEAN M, active, 2 steps] Batch: Wrapper sets outside the guard drift fr…; fastbuild.corpus and test_fast_equiv ke… — lesson: a flag after any wrapper hides the …
- T-6831 [PERFORMANCE M, active, 3 steps] Batch: Sampo task dissent resolve reprints eve…; A ship reruns the whole suite after eve…; A behind-verify sweep while … — lesson…
- T-6654 [FIX M, done, 4 steps] Batch: Work on CHANGELOG.md, plugin/lib/sampo/…; Work on CHANGELOG.md, plugin/lib/sampo/…; gap: plugin/lib/sampo/shade.…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- the similar finished task took 4 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_moons_scale.py, plugin/tests/test_rename_scan.py, plugin/tests/test_replay.py, plugin/tests/test_yardstick.py
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/sampo/replay.py, plugin/lib/sampo/rune.py; re-ground the plan against them before editing
