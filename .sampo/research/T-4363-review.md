**Verdict: changes needed.** None of the findings is HIGH. The bounds hold, but the number and `non_goals` routes let a clause through the gate with no check behind it.

Nothing was run: this session had read-only tools. The scenarios below come from reading the code, not from executing it.

## lens: intent, adversary, edge, maintainer
- MEDIUM — smith.py:4552-4555 — Any number 1..n is accepted and the clause is prefixed onto that criterion. The gate then passes (word overlap), and `recall.bind` (recall.py:817-825) counts the clause as proven once criterion k is green. Scenario: for "decide what that takes" the model answers `1`. The clause now sits on "app.py helpers are complete…" and the close receipt shows no `meaning unproven` label. A `none` does show that label, because `meaning_unproven` ignores Non-goals. Numbers are not bounded per request; before this change each clause needed a new check that fails now. — Fix: treat a number as unreadable unless criterion k's own text shares at least one stem with the clause. Cap the number of clauses mapped without a new check. — confidence high
- MEDIUM — smith.py:4623-4625 with 4531 — `plan["non_goals"]` from a planner's JSON reply is written to the brief with no bound or type check. The gate line itself says "or name it under Non-goals" (core.py:4501) and is quoted to the planner in the JSON fallback. Scenario: the re-plan returns `"non_goals": ["<clause A>", "<clause B>"]`, so every clause is excused with no `none` cap. `"non_goals": 5` raises TypeError at `list(5)` or in the join. `"non_goals": "text"` becomes one line per character. — Fix: pop the key from planner replies, or keep only a list of strings and apply the one-`none` cap in `_make_task`. — confidence high
- LOW — smith.py:4545-4549 — The question lists no numbered criteria, so the model has to count entries in its own JSON array. A miscount silently attaches the clause to the wrong criterion. After the field-by-field ladder the plan is not in JSON form at all. — Fix: list the criteria as "1. text" in the question. — high
- LOW — smith.py:4504-4507, 4515 — A reply like "2 of them cover it", "1 and 3", "1, 2" or "-1" is read as criterion 1 or 2, because any text after the digit is accepted. For `0`, all following lines are joined, so "0\nNone cover it.\nwhat :: check\nHope this helps" gives a verify of `check Hope this helps`. That fails now, so `_plan_problem` accepts it, and it can never pass. — Fix: take only the line containing `::`, and treat extra digits or prose after a number as unreadable. — high
- LOW — smith.py:4510 — `int(word)` on a run of more than 4300 digits raises ValueError (Python 3.11+, and 3.10.7+). `except m.ModelError` (4589) does not catch it. A small model stuck repeating "0000…" is the likely trigger. Reproducer: `python3 -c "int('9'*4301)"`. — Fix: use `\d{1,3}` in the regex. — PLAUSIBLE, since I did not check what catches it above `_replan`.
- LOW — smith.py:4557 — The fixed Non-goals wording carries the stems noth/own/crite/decis. The gate's echo test (recall.py:843) needs only two shared stems. A clause such as "write up the decision criteria", named in a later round after another clause got `none`, counts as covered with no criterion. — Fix: keep the boilerplate to stop-words, or use `bare` alone. — medium
- LOW — smith.py:4542 — The bound counts `recall.clauses(run.request)`, but `bind` drops CONTEXT: lines (recall.py:807). Scenario: "fix add, and keep the tests as they are\nCONTEXT: calc.py is in the root" counts as 2 clauses, so `none` is accepted for the only real clause. — Fix: strip CONTEXT: lines before counting. — medium
- LOW — test_smith_small.py:347 — No `_plan` hunk exists. `_plan_problem` already runs on ladder plans at smith.py:4214, so this test probably passes at base b20c0160e (not run). Nothing tests the `task set` failure branch (smith.py:4626-4628). — Fix: run the ladder test at base; add a `task set` failure test. — PLAUSIBLE

**Lens results.** Injection: none found. A clause containing ` :: ` is harmless because `split_verify` uses `rpartition`, and a clause containing `::` fails `check_plan`, which falls back. The Non-goals text starts with `"- "`, so argparse reads it as a value. Repair rounds: bounded, with at most about 40 asks against about 20 before, and every CodeError path leaves the refused task in place. test_code.py: the three edited tests still pin the refusal being quoted in the re-plan, task T-0001 being dropped or kept, and "proves nothing".

## Acceptance criteria
- Criterion 1: met by the code and tests (not run).
- Criterion 2: the first half was already true at smith.py:4214; the second half is met.
- Criterion 3: not verifiable without running.

## Implicit decisions
- The mapping question comes before the JSON re-plan.
- Clause text is cut to 70 characters by the gate and used as-is as the criterion prefix.
- Only M tier gets Non-goals.
- `task set` failures end the run unless the output contains "refused".

## Not checked
Test execution, and the top-level exception handler.

**Noticed:** `meaning_unproven` (recall.py:829) ignores Non-goals while `unchecked_clauses` honours them, so a clause the plan excused is labelled unproven at close.
