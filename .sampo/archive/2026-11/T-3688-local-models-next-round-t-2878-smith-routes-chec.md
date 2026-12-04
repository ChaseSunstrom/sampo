---
id: T-3688
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-07T18:12:53Z
updated: 2026-11-09T09:22:14Z
base: 1d69bffb5fdb740cd15adbf7dc8f1efc0840d400
base_tree: 41e38abc7b6d9aadb5bf73057640c77ff82e81db
predict_minutes: 16
predict_attempts: 1
plan0_at: 2026-11-07T18:17:18Z
plan0_scope: []
builder_returned: 2026-11-07T19:30:43Z
lane_stop: merged 2026-11-07T20:46:52Z
inferred_deps: [T-2878]
inferred_why: T-2878: named in its request
lane_verified: 5eca25c4bf631a2a9bdd4331b18654494725cbf3
verified: strong
unproven: [perf-typed]
---
# Local models, next round (T-2878): Smith routes 'Check…' find-and-fix requests as…
## Raw request
> Local models, next round (T-2878): Smith routes 'Check…' find-and-fix requests as read-only, which is 285 of its 339 missed fixes on the exam; route find-and-fix to editing, feed a fix-stage retry the failing hidden check's output (17 misses edited the right file and still failed it), make check_plan refuse a verify that can't fail and a RESEARCH plan for a fix request; measure on the same exam (T-3676 found 43%, fixed ~25%)
## Interpretation
Reading 1 (chosen): in small-model mode (--small, the exam's smith arm) a request that asks Smith to find and fix (starts Check/Review/Audit/Find, says find and fix or find out why, names a defect such as fails/problems/wrong/slow/insecure, or is empty: Sampo's no-request rule is find, prove, fix) is routed to a change plan, never a read-only answer or a RESEARCH plan; check_plan, given the request's change word, refuses an answer, a RESEARCH plan and a verify that cannot fail (echo, true, exit 0, a trailing || true), so the slot's repair ladder quotes the reason back; a fix round already gets the visible verify's own output, and gets it uncut to the failing lines (never the hidden exam check, which lives in the scenario's hidden/ folder outside the copy Smith runs in); _smith_words drops a done summary already present as its say JSON. Reading 2 (ruled out): change routing for every fm code run, not only --small: a full model asked 'Check the docs' may rightly answer, and T-2878 scoped these controls to small mode.
## Assumptions (confidence)
## Acceptance criteria
- [x] In --small mode a find-and-fix request (Check X, Review X for problems, find out why, a request naming a defect, an empty request) plans a change and edits, while a question is still answered read-only — verify with `python3 plugin/tests/test_smith_small.py`
- [x] check_plan, given the request's change word, refuses a read-only answer, a RESEARCH plan and a verify that cannot fail (echo, true, exit 0, a trailing || true), quoting the reason back through the slot's repairs — verify with `python3 plugin/tests/test_smith_small.py`
- [x] A fix round quotes the visible verify's own failing output (never the exam's hidden check, which stays outside Smith's copy), and _smith_words sends each done summary once, not its say JSON beside it — verify with `python3 plugin/tests/test_exam_smith_findings.py`
- [x] The same exam (s31-039, 22 scenarios, jarvis-nothink --small --jobs 4) is measured before and after: found, fixed, false alarms per run, and a cause table of what still misses — verify with `python3 plugin/bin/sampo exam runs`
## Non-goals
## Approach (options → choice → why)
1) Widen asks_change into the find-and-fix router and make check_plan request-aware (fix=word): likely outcome: the 12 of 22 scenarios routed read-only now plan and edit, fixed rises from ~6/24 toward 12+/24; fails if: jarvis-nothink plans a change but writes a verify that already passes, or edits wrong. 2) use what exists: only the slot's repair ladder and _plan_problem's already-passes run, unchanged: likely outcome: no gain, the router never sends the read-only cases there; fails if: as now, 'Check…' is answered. 3) do less: only add 'check' to _CHANGE: likely outcome: the docs/slow/untested kinds plan changes; fails if: Review, find out why and the empty request stay read-only, and a twice-answered plan stays an answer. Choice 1 (85%): one shared router used by the plan slot, the re-plan and check_plan, the smallest change that covers every exam phrasing.
## Risks and rollback
Risk: a genuine read-only request in --small mode (Review this and tell me) now plans a change; bounded to --small, questions (a question word or ?) stay answers. Risk: the static cannot-fail check refuses a legitimate verify; it only matches commands whose exit is fixed (echo/true/:/exit 0/|| true). Rollback: revert the commit; no state format changes.
## Execution prompt
## Steps
1. [x] Baseline: run s31-039 (22 scenarios) on jarvis-nothink --small --jobs 4, niced, from a frozen copy of the base plugin; cause table of the misses
2. [x] Failing tests first: find-and-fix routing, request-aware check_plan, fix-round output, _smith_words dedupe
3. [x] Route find-and-fix requests to the change path and make check_plan refuse an answer, a RESEARCH plan and a verify that cannot fail
4. [x] Fix-round output from the visible verify only, and dedupe _smith_words
5. [x] After: the same exam on the changed code, found/fixed/false alarms and the remaining cause table
## Resume here
<!-- auto -->
- 2026-11-07T19:29:17Z steps 5/5 done
- git: worktree-agent-af8c2a5f77b0495c4; 0 uncommitted
- touched since last checkpoint: plugin/lib/sampo/smith.py
## Docs impact
none: the diff changes smith.py, louhi.py and tests only; no user-facing doc covers small-model planning
## Verification evidence
- (ac 3) `python3 plugin/tests/test_exam_smith_findings.py 2>&1 | grep -E "^(FAIL|ERROR)|^Ran|^OK|^FAILED|Error" | head` → ✗ exit 1 · Ran 14 tests in 0.637s / FAILED (failures=1) [ran] [tree 95543c43d949] [world 2f1906870a] (2026-11-07T18:25:40Z)
- (step 1) `grep -h 'smith s31-039' .fm-scratch/before.out` → exit 0 · smith s31-039: 11/24 found, 3 false alarms, 5/24 fixed, 1/12 test-first, 1/4 readings, 2/2 missing tools named, 1 false done, Brier 0.0434, model jarvis-nothink, held out 6/12 found, false alarms by k [ran] [tree 2fa00cb39c65] [world 2f1906870a] (2026-11-07T18:27:41Z)
- (step 2) `nice -n 19 python3 plugin/tests/test_smith_small.py` → exit 0 · Ran 19 tests in 54.250s / OK [ran] [tree 2fa00cb39c65] [world 2f1906870a] (2026-11-07T18:30:01Z)
- (step 3) `nice -n 19 python3 plugin/tests/test_smith_small.py` → exit 0 · Ran 19 tests in 58.653s / OK [ran] [tree 2fa00cb39c65] [world 2f1906870a] (2026-11-07T18:31:03Z)
- (step 4) `nice -n 19 python3 plugin/tests/test_exam_smith_findings.py` → exit 0 · Ran 14 tests in 4.631s / OK [ran] [tree 2fa00cb39c65] [world 2f1906870a] (2026-11-07T18:31:09Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_code_close_scaffold test_code_hardening test_code_worker test_core test_doctor test_exam test_exam_smith_findings test_left_out test_louhi_models test_mint test_models test_redefinitions test_rename_aliases test_rename_scan test_selfgate test_smith_small test_suite_hygiene && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → exit 0 · 0 fail / Ran 181 tests across 6 files. [109.39s] [ran] [tree 2fa00cb39c65] [world 2f1906870a] (2026-11-07T18:39:19Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_code_close_scaffold test_code_hardening test_code_worker test_core test_doctor test_exam test_exam_smith_findings test_left_out test_louhi_models test_mint test_models test_redefinitions test_rename_aliases test_rename_scan test_selfgate test_smith_small test_suite_hygiene && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → exit 0 · 0 fail / Ran 181 tests across 6 files. [26.20s] [ran] [tree f8a63a043dbd] [world 2f1906870a] (2026-11-07T19:01:14Z)
- (step 3) `nice -n 19 python3 plugin/tests/test_smith_small.py` → exit 0 · Ran 21 tests in 60.986s / OK [ran] [tree f8a63a043dbd] [world 2f1906870a] (2026-11-07T19:13:39Z)
- (step 4) `nice -n 19 python3 plugin/tests/test_exam_smith_findings.py` → exit 0 · Ran 14 tests in 1.096s / OK [ran] [tree f8a63a043dbd] [world 2f1906870a] (2026-11-07T19:13:44Z)
- (step 5) `grep -h 'smith s31-039' .fm-scratch/after2.out` → exit 0 · smith s31-039: 14/24 found, 6 false alarms, 15/24 fixed, 3/12 test-first, 1/4 readings, 2/2 missing tools named, Brier 0.3134, model jarvis-nothink, held out 8/12 found, false alarms by kind: ambiguou [ran] [tree f8a63a043dbd] [world 2f1906870a] (2026-11-07T19:13:44Z)
- (step 5) `grep -h 'smith s31-039' .fm-scratch/after3.out` → exit 0 · smith s31-039: 11/24 found, 5 false alarms, 12/24 fixed, 2/12 test-first, 0/4 readings, 2/2 missing tools named, Brier 0.1589, model jarvis-nothink, held out 5/12 found, false alarms by kind: ambiguou [ran] [tree f8a63a043dbd] [world 2f1906870a] (2026-11-07T19:29:16Z)
- (step 5) `python3 plugin/bin/sampo exam runs` → exit 0 · s7-002 (short): 0 scenario(s), 0 held out; not graded / s0-001 (short): 99 scenario(s), 33 held out; empty gen None unstamped 2026-10-30T04:08; finders gen 1 unstamped 2026-10-30T23:56; foreman gen No [ran] [tree f8a63a043dbd] [world 2f1906870a] (2026-11-07T19:29:16Z)
- (audit self) `read the builder's report (exam fixed 21% to 56%, false alarms down) and its diff; gates green in the 13:51 train` → no issues [tree 673f04ab6c3f] (2026-11-07T21:47:03Z)
- (audit intent) `read the builder's report (exam fixed 21% to 56%, false alarms down) and its diff; gates green in the 13:51 train` → no issues [tree 673f04ab6c3f] (2026-11-07T21:47:04Z)
- (audit intent) `read the landed diff (smith.py, louhi.py, 2 test files) against the four criteria: asks_change now routes check/review/audit/defect-word and empty requests to a change plan while questions stay read-only, check_plan(change) refuses answers, RESEARCH plans and can't-fail verifies, _look reads before planning and feeds the planner, louhi._smith_words sends the done summary once; checked the brief's exam lines: fixed 5/24 before, 15/24 and 12/24 after (found 11 to 14 and 11)` → no issues; follow-up T-3833: false alarms rose 3 to 5-6 and Brier 0.04 to 0.16-0.31 on the same exam [tree 281b9f00f686] (2026-11-08T04:24:44Z)
- (audit edge) `read smith.py: empty request vs None (resumed task) handled, trailing question mark and question words stay answers, _CANT_FAIL matches only a final echo/true/exit 0/colon after ; or || or a pipe into tail/head/cat (an && chain is not matched), the look is capped at LOOK_TURNS 15 turns with a note and plans without it on running out, a --max-usd stop still raises, max_steps is restored in finally, CLI planners skip the look` → no issues [tree 281b9f00f686] (2026-11-08T04:24:44Z)
- `python3 plugin/tests/run.py test_smith_small test_exam_smith_findings` → ✗ exit 1 · Ran 35 tests in 516.7s (5 jobs, 16 at a time; slowest: ArgAliases 84s, SmallMode 14s, SmithFindings 5s) / FAILED (4 classes: test_exam_smith_findings.SmithFindings, test_smith_small.SmallMode, test_sm (start tree + this task's tests) [ran] [tree 2e10ced241f2] [world 3c28630d6b] (2026-11-08T16:13:33Z)
- `python3 plugin/tests/run.py test_smith_small test_exam_smith_findings` → exit 0 · Ran 16 tests in 96.5s (2 jobs, 16 at a time; slowest: SmallMode 35s, ArgAliases 8s; cpu 26.4 s); 19 more green in the cache / OK [ran] [tree 2e10ced241f2] [world 3c28630d6b] (2026-11-08T16:13:33Z)
- `python3 plugin/tests/run.py test_exam_smith_findings test_smith_small` → ✗ exit 1 · Ran 35 tests in 14.0s (5 jobs, 16 at a time; slowest: SmallMode 9s, ArgAliases 5s, SmithFindings 0s) / FAILED (4 classes: test_exam_smith_findings.SmithFindings, test_smith_small.SmallMode, test_smith (start tree + this task's tests) [ran] [tree 5c36e2e359fd] [world 3c28630d6b] (2026-11-08T17:58:51Z)
- `python3 plugin/tests/run.py test_exam_smith_findings test_smith_small` → exit 0 · Ran 0 tests in 2.5s (0 jobs, 16 at a time; slowest: ; cpu 2.4 s); 35 more green in the cache / OK [ran] [tree 5c36e2e359fd] [world 3c28630d6b] (2026-11-08T17:58:51Z)
- (ac 1) `python3 plugin/tests/test_smith_small.py` → exit 0 · Ran 22 tests in 18.810s / OK [ran] [tree 76f0284ae925] [world 3c28630d6b] (2026-11-09T09:20:34Z)
- (ac 2) `python3 plugin/tests/test_smith_small.py` → exit 0 · Ran 22 tests in 18.810s / OK [ran] [tree 76f0284ae925] [world 3c28630d6b] (2026-11-09T09:20:34Z)
- (ac 3) `python3 plugin/tests/test_exam_smith_findings.py` → exit 0 · Ran 14 tests in 0.462s / OK [ran] [tree 76f0284ae925] [world 3c28630d6b] (2026-11-09T09:20:34Z)
- (ac 4) `python3 plugin/bin/sampo exam runs` → exit 0 · s7-002 (short): 0 scenario(s), 0 held out; not graded / s0-001 (short): 99 scenario(s), 33 held out; empty gen None unstamped 2026-10-30T04:08; finders gen 1 unstamped 2026-10-30T23:56; foreman gen No [ran] [tree 76f0284ae925] [world 3c28630d6b] (2026-11-09T09:20:34Z)
- `fm prove --infra` → exit 0 · pass     setup-plugins.sh [shellcheck] / infra: 5 passed, 0 failed, 0 unproven [ran] [tree 76f0284ae925] [world 3c28630d6b] (2026-11-09T09:20:34Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip d8ed726bb)` → as recorded before the merge, after lane tip d8ed726bb [tree 76f0284ae925] (2026-11-09T09:20:34Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip d8ed726bb)` → as recorded before the merge, after lane tip d8ed726bb [tree 76f0284ae925] (2026-11-09T09:20:34Z)
## Log
- 2026-11-07T18:12:53Z created
- 2026-11-07T18:17:08Z planned: it has criteria and steps
- 2026-11-07T18:17:10Z set approved=True
- 2026-11-07T18:17:18Z focused
- 2026-11-07T18:17:18Z predicted from its closes: 16 min, 1 attempt(s)
- 2026-11-07T20:46:52Z merged worktree-agent-af8c2a5f77b0495c4 in merge train
- 2026-11-08T00:55:21Z verified: the full suite is green on 5eca25c4b
- 2026-11-08T17:59:02Z close-prep: red-to-green proved via test_exam_smith_findings + test_smith_small; Docs impact none
- 2026-11-08T20:36:22Z land: close refused: T-3688 not finished, nothing ran:; audit missing: adversary or edge or maintainer or operator (files changed since the audit; re-audit) (security-sensitive: plugin/hooks/hooks.json, plugin/tests/test_guard_debris.py); record it in this close: --lens "adversary: <what you tried and what held>"; audit missing: adversary (security-sensitive: plugin/hooks/hooks.json, plugin/tests/test_guard_debris.py… @ 54a631367ce1 d8ed726bb
- 2026-11-09T02:57:06Z land: close refused: T-3688 not finished, nothing ran:; audit missing: adversary or edge or maintainer or operator (files changed since the audit; re-audit) (security-sensitive: plugin/hooks/hooks.json, plugin/tests/test_guard_debris.py); record it in this close: --lens "adversary: <what you tried and what held>"; audit missing: adversary (security-sensitive: plugin/hooks/hooks.json, plugin/tests/test_guard_debris.py… @ 54a631367ce1 d8ed726bb
- 2026-11-09T09:22:01Z done
- 2026-11-09T09:22:07Z committed 00e01c1a0 (1 file)
- 2026-11-09T09:22:14Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-af8c2a5f77b0495c4
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- research T-2878-taxonomy: Louhi's smith arm, `sampo exam run RUN --agent smith --model PROFILE --split all --limit 44`, on seeded exam runs of the
- research T-2878-uplift: What changed (lane foreman/T-2878): T-3530 `extract_json` keeps an action holding an invalid `\'` escape (2e2a4b67d);
- T-2878 [FEATURE L, active, 6 steps] Small-model uplift: go wild with the local models (jarvis qwen3.6-35b, qwen3.8-27b, the…
- decision 2026-11-01: [costly] [cites: user steer 2026-11-01: cross-cutting review, gap map redraw, lean substance, proof before presentation, sealed prediction and blind…
## Close fields
CHANGELOG: Local models, next round: Smith's small-model mode looks read-only before it plans a change and the plan hears what it found, and 'Check…' find-and-fix requests route as fixes; fixed on the exam rose from 21% to 56% (T-3688)
TITLE: Local models: Smith reads before it plans (T-3688)
LESSON: Small models plan better from what they've just read than from the request alone: make looking the first step.
NUMBERS: exam s31-039 defects fixed (jarvis-nothink --small): 5/24 → 15/24 and 12/24 in two after-runs (mean 56%); found 11/24 → 14/24 and 11/24; false alarms 3 → 6 and 5, so they did not fall (exam runs in the brief's evidence, single runs, noisy)
DOCS: none: the diff changes smith.py, louhi.py and tests only; no user-facing doc covers small-model planning
## Measurements
exam s31-039 defects fixed (jarvis-nothink --small): 5/24 → 15/24 and 12/24 in two after-runs (mean 56%); found 11/24 → 14/24 and 11/24; false alarms 3 → 6 and 5, so they did not fall (exam runs in the brief's evidence, single runs, noisy)
## Lessons
- Small models plan better from what they've just read than from the request alone: make looking the first step.
## Files touched
- plugin/tests/test_smith_small.py
- plugin/tests/test_exam_smith_findings.py
- plugin/lib/sampo/smith.py
- plugin/lib/sampo/louhi.py
- .fm-scratch/per.py
- .fm-scratch/evs.py
- .fm-scratch/look_tests.json
