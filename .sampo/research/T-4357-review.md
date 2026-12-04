## Verdict
Changes needed. The table fixes the false-loop case, but it opens three ways for a real loop to escape. The CHANGELOG criterion is also unmet. I read the code only and ran no tests. The worktree is `~/.claude/foreman/.claude/worktrees/agent-a7e15ac01c9471778`.

## lens: adversary
None. `key` is a 12-hex sha1 of arguments already logged in `target` and `detail`. The journal and event paths go through `redact_obj` (`smith.py:1063,1106`). The `args[:200]` in the loop_break note is the model's own text.

## lens: edge
- MEDIUM — `smith.py:2635,2639` — a run whose output differs by noise is never a repeat, because a changed output hash resets `n` to 1. Triggers: pytest's "failed in 0.03s", the `pytest-N` tmp-path counter in tracebacks, unittest's "Ran 1 test in 0.00Ns", timestamps. A model re-running one failing test with no edit never reaches 3, so the breaker never fires and louhi never counts a loop (`moved` is True each time). Reproducer: the test at `test_code.py` `…output_differs_each_time_is_no_loop` with `cmd="python3 -c 'import random;print(random.random());raise SystemExit(1)'"` gives `breaks == 0`; that test asserts the hole. Fix: hash a normalised output (digits and hex runs collapsed, or exit code plus the first failing line). — confidence high from the code path.
- MEDIUM — `smith.py:2614-2616` — only `edit` and `write` count as changing; `card` does not, and cards can change files (`cards_note`, `smith.py:1888`). Scenario: read calc.py, an applied fix-card, read calc.py, read calc.py. That is three identical reads across a change, and the table never cleared. That is the same false loop this task removes. Fix: for `card`, compare `tree()` before and after, as for a non-guided run. — confidence high.
- MEDIUM — `smith.py:2614` — an edit and its exact reverse, each applied, clear the table every time: A→B, B→A forever. The old (edit, file) rule broke this; nothing does now. Run, explore-budget and carry checks don't catch it either: `advance()` resets `explored` on every applied edit, and `carry_check` runs only at the turn cap. Reproducer: three pairs of `edit old=X new=Y` / `edit old=Y new=X`; no test covers it. Fix: clear only when the post-edit digest is new this step, as `record()` already does with `seen`.
- LOW — `smith.py:2632` — the key is not canonical: `calc.py` vs `./calc.py`, `read(path)` vs `read(path, start=1)`, whitespace in `cmd`, and extra model-added fields such as `why` or `thought` all give distinct keys. Rotating the spelling escapes the breaker. Fix: key on the action's known arguments, with defaults filled in and the path resolved.
- LOW — `smith.py:2223` — `self.third` holds one entry. If two keys reach 3 in one multi-call turn, the first is lost in Smith, but louhi still counts both.

Table lifetime: it resets per step (`smith.py:2118`) and on `--resume`. louhi follows `moved`, not its own window, so the two agree. `carry_check` keys differently and only runs at the cap; I found no wrong end or prolongation beyond the revert loop above.

## lens: operator
- LOW — `smith.py:2605` — a non-guided `run` now calls `tree()` twice, which is two `git status -uall`. Before, a cloud run did none. This is slow in a repo with a large untracked tree. Fix: reuse the tree `act` already takes, or compare only the output when the tree is large.

## lens: maintainer
- MEDIUM — `smith.py:225-231` — the `EVENTS` catalog line for `action` omits `key` and `moved`, and its header says "The TUI reads only these". Fix: add both fields to the line.
- LOW — `smith.py:2620` — the event's `moved` means "send was new", while `record()`'s `moved` (`smith.py:1507,1533`) means progress. Fix: rename the event field, for example `fresh`.
- LOW — `test_code.py` — there are no tests for the revert cycle or the card-change case, and the timestamp test locks in the noise gap.

## Acceptance criteria
1. Met in code by reading; the `true_repeat` tests were not run. Edits, reads and edit+run cycles are not repeats. The note names what was the same and since which turn.
2. Met by reading; the `loop_key` tests were not run. `key` and `moved` are emitted, the "coarse key" mark exists in text and JSON, and the other `classes` consumers tolerate the new field.
3. Not met. `T-4357` appears in no `CHANGELOG.md` in the worktree, and no old and new counts for s8-042 and s8-045 appear in the diff.

Request versus criteria: the user also asked that a repeat hand the model "the one fact it lacked" (the failing output, the file text, the criterion). The note only says what was the same and since which turn. The request also asked for the broken scenario's cause and a fresh seed-8 run with a repeat. The diff does none of that.

## Implicit decisions
- The key is the sha1 of the canonicalised JSON arguments, truncated to 12 hex.
- `moved` means "new send".
- The coarse mark is per class, set when any stream fell back to the old rule.
- Runs compare raw output, with no normalisation.
- `SCHEMA` is not bumped for the new fields.

## Not checked
Test execution, the real s8 event logs, and `smithbench` readers other than via grep.

**Noticed:** `docs/map/ops-3.md` and `SCAFFOLDS` name `Session.*` while the class is `Run`; check that an alias exists.
