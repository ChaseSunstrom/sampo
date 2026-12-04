**Verdict:** changes needed (one MEDIUM, a T-4757 residual; the other items are unverified or LOW).

## lens: intent
- MEDIUM — plugin/lib/sampo/docs.py:375 — T-4757 is only fixed in `scan()`. The prove-docs rung still passes full `::` tokens to `_ignored`, so `src/gen_x.py::T::test_it` with `.gitignore` `src/gen_*.py` is reported "no such file". `git check-ignore` cannot match the `::` suffix. Reproducer by reading; the AC test (test_docsdrift.py:187) only covers `scan()` and does not catch this. Fix: `_ignored(root, list({path_part(t).rstrip("/") for t in toks if t not in ok}))`, then skip `t` when `path_part(t)` is in the result. Confidence: medium-high. Siblings: none found (grepped `_ignored(`, `check-ignore`; only docs.py:101 and :375).
- LOW — plugin/tests/test_moons_scale.py:1096 — the test is named `spent_list_bounded`, but it asserts only `_drawn` equals the draw ids. It does not check spent-title records past the cap. Fix: assert the spent id is also recorded. Confidence: medium. Siblings: none.

## lens: adversary: ok
All 10 Destructive-sink lines cleared by reading: kill_group ×3 (models.py:1431/1447/1452) pass through an int-pid guard; moonscale.py:1787 is an mkdtemp dir; moonscale.py:2085 uses a fullmatch name; risk.py:560/571/575/805 use `_path` with fixed names; rune.py:1382 has a SHAPE fullmatch plus realpath. Not run: test stubs.

## lens: edge: ok
No verified finding. `meaning_unproven` calls `bind` twice (recall.py:865/870); cost only.

## Acceptance criteria
- T-3818 real Feed idle: met by reading (test_feed.py:23 drives real `B.Feed`). The task-text "six vs nine" update is not in the diff: not verifiable.
- T-4373: met by reading (recall.py:865, test_recall.py:640). Not run.
- T-4751 forgive cheap: met by reading (test_risk.py:359). Not run.
- T-4757: partly met (see docs.py:375).
- T-4782: pre-existing test_run_lend.py:722, not in diff. Its name implies cleanup exists, which contradicts the "no cleanup" note: not verifiable.
- T-4800: pre-existing test_run_lend.py:478, not in diff. The helpers are in plugin/tests/run.py (~315-425), not lib: not verifiable.
- T-6451: met by reading for draws (moonscale.py:1951-2040); `spent` is still unbounded (moonscale.py:1987).

## Implicit decisions
- `_log_drawn` chunks by `LEDGER_LIST_CAP`, so one call can write many events, and a crash mid-chunk leaves a partial record.
- `meaning_unproven` excuses a clause on any Non-goals line with 2+ shared words.

## Not checked
Test runs (all AC commands are read-only here). Screenshots: none. Checklists file was not re-read after the summary.

Noticed:
- moonscale.py:1987 — `spent` list unbounded (T-6451 residual).
- recall.py:865/870 — `bind` runs twice per close.
- run.py:399-425 — snapshot helpers still rescan per call (T-4800 residual).
- T-4782 note says "no cleanup" but test_run_lend.py:722 implies cleanup: reconcile the note.
