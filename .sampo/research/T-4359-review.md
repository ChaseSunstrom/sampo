**Verdict: changes needed.** Two runs that are not the same arm can still be matched, and a fall can be hidden when the two sides graded different counts. I could not run anything, so every finding comes from reading the code, with the triggering input named.

## lens: intent / adversary / edge (pressure points 1-6)

- HIGH — `plugin/lib/sampo/louhi.py:5150-5154` (`_set_key`, `arm_of` at 5037) — The arm in the match key is `arm_of`, which returns "" for any `--reason` other than off or native. `smith.REASONS` (`smith.py:68`) also has state, budget, bias and schema. Planner, `--small` and `--request` are not in the key at all, though `think_pair` (5067) treats all three as different arms. Failing input: grade `smith --model M --reason state` on run A, then `--reason budget` (or `--small`, or a different `--request`) on run B of the same seed. Both give seed, model, arm "", split and ids the same, so B is compared with A and a "fell" or "rose" is reported across arms. Fix: add `reason`/`thinking` verbatim, `planner`, `small` and `request` to `_set_key` (the T-3974 comment at 5010 says planner and small are what tell the arm apart).
- MEDIUM — `louhi.py:5150-5154` — `author` (self or child) and the generator code are not in the key, but the tower line carries `author` (5021). `draw()` (`louhi.py:497-519`) builds ids from seed, kind and language only, so `--author child` writes different goal/resume keys under the same ids. Failing input: `exam gen --seed 8` with `--author self`, then with `--author child`. The ids hash is equal, so they are compared. Fix: add `author` to the key.
- MEDIUM — `louhi.py:5173-5195` (fell test at 5192) and 5265 — "Fell" and the diff compare raw `fixed`, not fixed against fixable. Scenarios that errored in grading (`safe()` returns `ungraded`, 4950) are still in `answered`, so the ids hash is unchanged but `fixable` shrinks. Failing input: the earlier run had goal 12/16 (75%) with some scenarios ungraded, and the new run has goal 13/24 (54%). The tool prints "+1" and no fall. The row also prints "was 12/24", using the new run's `fixable` for the old count (5265). Fix: compare `fixable` too, and refuse or flag the comparison when it differs; compare the rate.
- MEDIUM — `louhi.py:5176` — The loop runs over the new run's `by_kind`. A kind whose scenarios all went ungraded is absent from `by_kind`, so it is silently skipped, which is a real fall to zero with no line. (The grade still exits 1 through `ungraded`, but the comparison says nothing.) Fix: iterate the union of both sides' kinds and report a missing one as fell to "not graded".
- MEDIUM — `louhi.py:5187` with `gen` (line 5019) — The spread is the range of the earlier matched runs, which are matched by seed, model, arm, split and ids only. `gen` (the code generation) is stored on the line but never matched, so "repeats on one code" is not true. Failing input: earlier runs of 18 (before a change) and 6 (after it), and a new run of 17. Against 6 the diff is +11 and the text says "within the spread of 12", so a code effect reads as noise. Fix: take the spread only from lines with the same `gen`, or say the spread mixes code.
- LOW — `louhi.py:5558` with 5559 — With `--model X --against BAD`, `cmd_exam` writes the permanent `model` stamp before `grade()` raises the refusal. The tower line is not written, but a file is. Fix: validate `--against` before the stamp, or pass the stamp into `grade`.
- LOW — `louhi.py:5220`, 5024 — `compare_grade` is advisory but has no guard, unlike `keep_think_arm` (5026-5030). A malformed tower line with a list in `"run"` raises `TypeError` at `runs.add`. That aborts the grade before `exam_line`, so the line is lost and `exam run`, `night` and `genesis` calls fail. Fix: catch `(TypeError, ValueError)` around the non-`against` path.
- LOW — `louhi.py:5187` — Two repeats with identical fixed give spread 0, so any diff of 1 prints "larger than the spread of 0". That is a thin basis for "larger".

## Other observations
- Items (4) and (6) hold: the scorecard branch keeps its 0.8 default (5581), `args.bar` has no other readers, and a grade with no comparable line gives no fall, so `--bar` behaves as before. Old lines are never matched (their `seed` is None) and are counted and named in the "nothing to compare with" text (5233-5240). A regrade of the same run counts once.
- No test covers a different planner, `--small`, `--request` or `--reason state` arm, or a differing `fixable`.

## Acceptance criteria
- Criterion 1, nothing-to-compare line: met for the tested cases. The match-key gap above means "same arm" is not guaranteed.
- Criterion 2, fell first and exit 1 under `--bar`: met, `fixed` against `fixed` only (see the `fixable` finding).
- Criterion 3, spread: met as coded, but not honest across code generations.
- Criterion 4, suites green: not verifiable here.
- Criterion 5, `--against` refusal naming the difference: met for seed, ids, arm and model; it does not cover planner, small, request, author or the other reason values.

## Implicit decisions
- Match is on exact equality of seed, model, arm, split and ids hash (a sha1 truncated to 12 hex characters).
- "Newest" means file order, not the `at` field.
- A run counts once, by its newest line with `by_kind`.
- A fall is defined as fewer fixed, not a lower rate.
- `--bar X` only enables the fall check and its value is not used.
- `whole` is stored as 0 or 1 per scenario.

## Not checked
Test execution, the `docs/map` text beyond the diff, and `_doc` read cost.

**Noticed:** none.
