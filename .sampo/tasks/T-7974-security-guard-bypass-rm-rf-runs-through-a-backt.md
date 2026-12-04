---
id: T-7974
type: FIX
tier: M
status: planned
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-29T09:20:05Z
updated: 2026-12-04T00:44:49Z
asked: derived
inferred_deps: [T-3538]
inferred_why: T-3538: named in its request
---
# SECURITY: guard bypass: rm -rf ~ runs through a backtick inside an unquoted heredoc…
## Raw request
> SECURITY: guard bypass: rm -rf ~ runs through a backtick inside an unquoted heredoc body, through an arithmetic subscript a[`rm`] in $((x)), and through a cd DIR; python3 heredoc inside a backtick in $( ); fuzz seed 433 escapes, saved as open in plugin/tests/fixtures/guard_fuzz_escapes.txt; they reproduce on trunk d22abdf4c4 too (not caused by T-3538)
## Interpretation
Reading 1 (chosen): the three commands saved with an open mark in plugin/tests/fixtures/guard_fuzz_escapes.txt (lines 84-86: a backtick inside an unquoted cat heredoc body whose value feeds $((x)); an arithmetic subscript a[`rm ...`] held in a quoted value then evaluated by $((y)); a backtick body in a $( ) holding a cd/python3 heredoc then rm) each run rm -rf ~ in real bash while fmguard.check_bash returns no finding; fix the guard so each is blocked, then drop the open marks so the saved-escape test holds them closed. Reading 2 (ruled out): block only these three literal strings by text match, because the fuzzer finds the class (a substitution body reached through arithmetic evaluation or a heredoc inside a backtick), and a literal match leaves the next seed open.
## Assumptions (confidence)
## Acceptance criteria
- [ ] no saved fuzz escape is still open and every saved escape stays blocked in real bash, and the guard-vs-bash diff suite is green — verify with `! grep -q '^open ' plugin/tests/fixtures/guard_fuzz_escapes.txt && python3 plugin/tests/run.py test_guard_diff`
- [ ] the guard over-refusal and allow corpus stay green (no ordinary heredoc, backtick or arithmetic command newly refused) — verify with `python3 plugin/tests/run.py test_guard`
## Non-goals
## Approach (options → choice → why)
Option 1: extend the T-4934 arithmetic-value reader (_arith_values, _value_words, _blind_bodies, _value_heredocs in plugin/lib/fmguard.py) so a value built inside an unquoted heredoc body or inside a nested backtick/$( ) body is read, and a backtick body is run through check_bash with its own heredocs kept; likely outcome: all three blocked, moderate diff, risk of over-refusal on prose. Option 2: use-what-exists: only widen the existing _DEAD_HINT / _live_heredocs gates so the existing readers run on these shapes (the three miss because a cheap pre-test returns early or a heredoc body is dropped by _drop_data_heredocs before the value scan); likely outcome: smallest diff, blocks all three if the early-return is the only cause. Option 3: do-less: refuse any command that holds both an arithmetic evaluator and a backtick or $( ) inside a heredoc or quoted value; fails if: it over-refuses ordinary scripts and the guard over-refusal tests (test_guard*.py, guard_allow.jsonl) go red. Option 4: have the guard refuse every unquoted heredoc body with a backtick beside an arithmetic mark and rewrite the other two as separate rules; fails if: three rules means three fixes and the fuzz seed finds a fourth shape. Choice 2 (60%): probe each of the three with check_bash to find which early return or dropped heredoc hides it, widen that gate, fall back to option 1 only for a shape still open; keeps the diff small and the allow corpus green.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Reproduce: run check_bash on each of the three open rows (lines 84-86 of guard_fuzz_escapes.txt) and read which finding is missing; find where each one drops out (_DEAD_HINT early return, _drop_data_heredocs, _value_heredocs, _blind_bodies tails)  <- CURRENT
2. [ ] Test first: drop the open marks from the three rows so test_saved_fuzz_escapes_stay_blocked is red, and add a guard_cases.jsonl row or unit test for the class (backtick in unquoted heredoc body feeding $((x)); a[`rm`] subscript in a quoted value; a backtick body holding a heredoc) plus an allow row for a plain heredoc with a harmless backtick and $((x))
3. [ ] Fix in plugin/lib/fmguard.py the narrowest reader gate that hides each shape; keep the cost cheap-first (no new work on commands with no arithmetic mark)
4. [ ] Run test_guard_diff and the whole test_guard family plus FM_FUZZ_SEED=433 and two other seeds with FM_FUZZ_CASES=300; save any new escape open and capture it, never loosen a rule to pass
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-29T09:20:05Z created
- 2026-12-04T00:44:49Z lead 2026-12-03 18:45: lane brief refuses it as merged because T-3538's commit 04fbdac271 ends '(T-7974)'; trunk still has 3 open guard fuzz escapes (grep '^open ' guard_fuzz_escapes.txt = 3). Fix of the matcher is T-10594 (building); brief T-7974 right after it lands.
## Follow-ups captured
