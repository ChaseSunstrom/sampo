**Verdict: return to builder.** I read the code only and ran no tests. Findings 1–4 are should-fix and 5–9 are nits. I found no blocker, because the run-time publish guard still blocks a real publish without a grant.

## lens: adversary / edge / operator

- SHOULD-FIX — core.py:4863 (`_tests_only` 4887-4905) — A prose one-way step with no path or command is waived when the verify commands are tests and an S plan states no scope. Trigger: S plan, AC `pytest -k x`, step "add the test, then publish the package to the registry" or "deploy to prod". `_RUNS_ONE_WAY_RE` is a deny-list. It misses `make deploy`, `kubectl apply`, `terraform apply`, `git -C x push`, `gh pr merge`, `rsync --delete` and `shutil.rmtree`. The close check sees only git file changes, so a publish leaves a test-only diff and passes. Fix: require positive evidence (a step that names a test path, or a stated scope), and treat the deny-list as a floor, not the verdict. — high
- SHOULD-FIX — core.py:4901, `_TEST_CMD` 4884 — Verify commands are never checked against `_RUNS_ONE_WAY_RE`, and `_TEST_CMD` is an unanchored search. `sampo ship --tag pytest` and `git push origin HEAD:pytest` count as test runs. The splitter handles `&&`, `;` and `||` but not `|`, a single `&`, a newline or `$(…)`, so `pytest -k x | sampo ship` passes. Fix: run `_RUNS_ONE_WAY_RE` over every verify part and anchor or tokenize `_TEST_CMD`. — high
- SHOULD-FIX — cli.py:4396-4399 — Re-focusing an active task recomputes the waiver and pops `tests_only` if the plan has changed (a step or scope added after focus). That erases the close-time claim, and the gate is skipped for active tasks, so nothing re-holds the plan. Fix: keep an existing record on re-focus, or only add to it. — medium
- SHOULD-FIX (performance) — cli.py:2604-2605 — `set(_theirs(p, b, mine))` is rebuilt inside the comprehension for every file. Each call reads the ledger, so the cost is files × ledger scan on every finish of a task with the waiver recorded. Fix: compute the set once before the loop. — high
- NIT — cli.py:938-970, 1625 — `_tests_only_gaps` runs only in `_task_finish`. `sampo task done` calls `_scope_gaps` but not this check, so closing through `done` skips it. Tasks focused before this change have no `tests_only` record and are never checked. The check also fails open when there is no git root or base. Fix: add it to the `done` path. — medium
- NIT — core.py:4714-4720 — A real option marker that follows `;` or `,` is dropped when a later sentence-start marker of the same number exists. Trigger: "1) a, fails if: x; 2) b; fails if: y; 3) c. Steps: 1) red test. 2) code." Options 2 and 3 merge, and the gate reports 2 options, so it refuses falsely. — medium
- NIT — core.py:4708-4709 — For the "Option B" style the strong flag is always False, so the dedupe never applies there. A "see Option B" mid-sentence behaves as before. — medium
- NIT — cli.py:2603-2604 — The close compares against `task_base` with no `lane_base` or merged-lane span, as `_task_files` (cli.py:2372) does. A lane that caught up with main may count main's non-test files as the task's own, which costs a false rival read. — low
- NIT — core.py:4883 vs 5439 — `_TEST_PATH` lacks `.spec.`, which `TESTISH` has, and both accept any file under `tests/`. `plugin/tests/../lib/x.py` also matches because the search is unanchored. — medium
- NIT — core.py:4909 — The `_ANY_PATH` lookbehind never detects `/abs` or `~/x` paths, and its extension list omits `.rs`, `.go` and `.parquet`. Doors cover only paths that exist on disk. — medium
- NIT — core.py:4703 — `rfind` and `lead` now run for every match before the cheap number filter, so a long single line with many markers is quadratic. The impact is low. — low

## Acceptance criteria
- Option splitter and quoted openings: met on the code path, but nit 5 is a false-refusal case.
- Test-only fix not held on title words: met, but the plan-time waiver rests on word lists (findings 1 and 2).
- Close refuses once, `second rival` or `FOREMAN_NO_RIVAL` clears it: met for `finish`. Not met for `task done`.
- Other criteria: not verifiable, because the brief did not list them.

## Implicit decisions
- Refusals quote 6-word openings and show at most 8 options.
- S plans may omit scope.
- The meta key is `tests_only`.
- The deny-list regex and the `_ANY_PATH` extension list decide what counts as a path.
- Anything under `tests/` counts as a test.

## Not checked
Tests were not run. I did not read the tests other than `test_plan_gate_reads.py` and `test_close_one_view.py`. I did not review docs/map.

**Noticed:**
- `task done` skips the finish-only safe_gaps, so the close-time gaps need one shared list.
- A gap text containing " :: " is still misparsed by `rpartition(" :: ")` (a past nit).
