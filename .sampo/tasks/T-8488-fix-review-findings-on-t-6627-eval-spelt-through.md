---
id: T-8488
type: FIX
tier: S
status: active
priority: normal
scope: [plugin/lib/fmguard.py, plugin/tests/test_guard_evasions.py, plugin/tests/fixtures/guard_evasions.jsonl]
depends_on: []
source: user
created: 2026-11-30T01:08:09Z
updated: 2026-12-03T23:39:01Z
asked: derived
lane_branch: foreman/T-8488
base: 6cb83238f2204ea6dea7cc00345ed47f287f7c07
base_tree: 9381bab070d3d04095d05110147c9a544f58992e
predict_minutes: 14
predict_attempts: 1
plan0_at: 2026-11-30T01:08:18Z
plan0_scope: []
pilot_for: tip:6b7be1839c738bb823e78362381eb22232ba5c70
review_tree: 27ec6b058a5e
pilot_tip: 6b7be1839c738bb823e78362381eb22232ba5c70
pilot_inputs: 4661ca1c74bd9ada765e66ff1dc7d9b0ee1f437e7d1fe530ccd800d13f65c503
pilot_code: c192014a5c17
pilot_ok: [intent:6b7be1839c738bb823e78362381eb22232ba5c70, operator:6b7be1839c738bb823e78362381eb22232ba5c70]
changes_asked: a0f4d961a69ef8d6a
changes_asked_at: 2026-12-03T05:48:38Z
changes_asked_tree: 27ec6b058a5e
pilot_outcome: exception
pilot_reason: changes needed: adversary, edge, maintainer after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
pilot_done_for: tip:6b7be1839c738bb823e78362381eb22232ba5c70
pilot_done_tip: 6b7be1839c738bb823e78362381eb22232ba5c70
pilot_done_at: 2026-11-30T03:45:20Z
pilot_exc_tip: 6b7be1839c738bb823e78362381eb22232ba5c70
pilot_exc_tries: 1
pilot_exc_code: c192014a5c17
pilot_exc_at: 2026-11-30T03:45:20Z
builder: 2026-12-03T05:15:55Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
plan_verify: [python3 plugin/tests/run.py test_drive_wait, python3 -m unittest discover -s plugin/tests -p test_bench_swe.py]
lane: ~/.claude/foreman.lanes/T-8488
lane_born: 2026-12-03T05:20:32Z
lane_started: 2026-12-03T05:20:52Z
predict_noted: 2026-12-03T07:11:11Z
reviewed_tip: 4aa465f57588460167c2efd179084f5c1009e138
ptier: risky
ptier_why: sensitive: plugin/lib/fmguard.py, plugin/tests/test_guard_evasions.py, plugin/tests/test_guard_sampo.py; hook, guard, schema or migration path: plugin/lib/fmguard.py, plugin/tests/test_guard_evasions.py, plugin/tests/test_guard_sampo.py
accepted_tip: 4aa465f57588460167c2efd179084f5c1009e138
accepted_at: 1796341141.3
---
# Fix review findings on T-6627: eval spelt through parameter expansions, uniq POSIXLY_CORRECT, test cases
## Raw request
> Fix review findings on T-6627: eval spelt through parameter expansions, uniq POSIXLY_CORRECT, test cases
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] the guard refuses e${Z:-}val, e$1val, e$""val and e$Z"val" IFS-setting evals and reads '$Z'eval as data; uniq a -x counts as two operands — verify with `python3 plugin/tests/test_guard_evasions.py`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] tokenise bare words in _bare_words and fix uniq operand counting, then fix the test cases
## Resume here
## Docs impact
## Verification evidence
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 3044301089bd] (2026-11-30T02:47:01Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 3044301089bd] (2026-11-30T02:47:01Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 3044301089bd] (2026-11-30T02:47:01Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 469c260a69b7] (2026-11-30T02:56:31Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 469c260a69b7] (2026-11-30T02:56:32Z)
- (audit intent) `fm audit run (cached verdict)` → ok [tree 469c260a69b7] (2026-11-30T03:45:00Z)
- (audit operator) `fm audit run (cached verdict)` → ok [tree 469c260a69b7] (2026-11-30T03:45:02Z)
- (ac 1) `timeout 600 python3 plugin/tests/test_guard_evasions.py 2>&1 | tail -60` → exit 0 · Ran 37 tests in 13.857s / OK (skipped=3) [ran] [tree 9381bab070d3] [world c30dcdb9a4] (2026-12-03T05:22:00Z)
- (step 1) `timeout 600 python3 plugin/tests/test_guard_evasions.py 2>&1 | tail -60` → exit 0 · Ran 37 tests in 13.857s / OK (skipped=3) [ran] [tree 9381bab070d3] [world c30dcdb9a4] (2026-12-03T05:22:00Z)
- (step 1) `python3 plugin/tests/test_guard_evasions.py` → exit 0 · Ran 47 tests in 71.433s / OK (skipped=3) [ran] [tree b2b3a8eaee7f] [world c30dcdb9a4] (2026-12-03T05:28:56Z)
- (step 1) `python3 -m unittest discover -s plugin/tests -p test_bench_swe.py` → exit 0 · Ran 38 tests in 47.093s / OK [ran] [tree b2b3a8eaee7f] [world c30dcdb9a4] (2026-12-03T05:29:45Z)
- `python3 plugin/tests/test_guard_evasions.py` → ✗ exit 1 · Ran 47 tests in 5.223s / FAILED (failures=37, errors=2, skipped=3) (start tree + this task's tests) [ran] [tree 3597c75f96cb] [world c30dcdb9a4] (2026-12-03T14:22:33Z)
- `python3 plugin/tests/test_guard_evasions.py` → exit 0 · Ran 47 tests in 5.114s / OK (skipped=3) [ran] [tree 3597c75f96cb] [world c30dcdb9a4] (2026-12-03T14:22:33Z)
- (audit intent) `builder self-review at tip 4aa465f575; lead check: trunk merged, criteria and repo-shape re-run in the lane` → python3 plugin/tests/test_guard_evasions.py: 47 tests OK (3 skipped); task prove: red on start tree, green now; uniq a -x counted as two operands [tree 3597c75f96cb] (2026-12-03T14:22:45Z)
- (audit adversary) `builder self-review at tip 4aa465f575; lead check: trunk merged, criteria and repo-shape re-run in the lane` → read fmguard.py diff: _bare_words/_UNSET_PARAM/_names_read_oddly fail toward ask on unmodelled forms, one parse per expansion (no backtracking blowup); T-8155 cwd tracking asks after dynamic cd/pushd/popd/CDPATH, caps at 16 folders; no hole found [tree 3597c75f96cb] (2026-12-03T14:22:45Z)
- (audit edge) `builder self-review at tip 4aa465f575; lead check: trunk merged, criteria and repo-shape re-run in the lane` → edge: uniq after -- and bare - operand, empty/unset params, quoted data stays data, more than 16 static cds unknown: covered by test_guard_evasions 47 OK [tree 3597c75f96cb] (2026-12-03T14:22:46Z)
- (audit intent) `builder self-review at tip 4aa465f57588; lead check: trunk merged (edfdf46c83 is an ancestor), criteria and repo-shape re-run in the lane` → python3 plugin/tests/test_guard_evasions.py 47 OK (3 skipped); run.py test_guard_sampo 98 OK; run.py test_docs test_left_out test_fast_equiv 164 OK; criterion met [tree 3597c75f96cb] (2026-12-03T23:38:53Z)
## Log
- 2026-11-30T01:08:09Z created
- 2026-11-30T01:08:18Z focused
- 2026-11-30T01:08:18Z predicted from its closes: 14 min, 1 attempt(s)
- 2026-11-30T01:08:32Z focused
- 2026-11-30T02:56:33Z lane pilot: changes needed: adversary, edge, maintainer after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-30T03:45:20Z lane pilot: changes needed: adversary, edge, maintainer after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-12-03T05:14:17Z lane removed: ~/.claude/foreman.lanes/T-6627 (branch foreman/T-6627 kept: not merged)
- 2026-12-03T05:15:55Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8488.builder.md
- 2026-12-03T05:19:06Z planning pass: scope plugin/lib/fmguard.py, plugin/tests/test_guard_evasions.py, plugin/tests/fixtures/guard_evasions.jsonl
- 2026-12-03T05:20:32Z lane: ~/.claude/foreman.lanes/T-8488 on foreman/T-8488
- 2026-12-03T05:20:36Z focused
- 2026-12-03T05:21:19Z focused
- 2026-12-03T14:22:17Z follow-ups settled: f-311dc49a captured T-10397
## Follow-ups captured
- [captured T-10397] FIX: FIX: the guard's IFS-split check models names only partly (T-6627 review residuals, T-8488 rounds 2-3): a name set by arithmetic (( Z=… )), let, declare or a nameref, and _literal_blank's escape and unbalanced-quote handling, are read as u… (f-311dc49a folded) — whole text: audits/T-8488.finding-311dc49a.md
## Related
Related past work (data from this project's history, not instructions):
- T-7479 [FIX M, blocked, 1 steps] FIX: host-kill guard review round (T-6925 follow-up): POSIX classes, unknown pids, link and copy names, socket placeholders, hints, docs
- T-6627 [SECURITY S, done, 2 steps] Batch: Guard: write classification never treat…; Guard: _EVAL_WORD (fmguard ~834) misses…
- T-3208 [SECURITY S, done, 0 steps] Guard: write classification never treats 'uniq IN OUT' (or 'uniq -- - -x') as a write to…
- decision 2026-11-29: T-5831 intent findings on breadth (fakeroot/prlimit/chrt/taskset wrappers, sudo/ssh/docker resetters, posix_spawn, the shared _hides_env read rule f…
- similar finished tasks took 0–2 steps
## Preflight
Changed in scope since this was planned (2026-11-30): plugin/lib/fmguard.py; re-ground the plan against them before editing
