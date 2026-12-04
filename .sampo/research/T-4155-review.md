**Verdict: return to builder.** The venv fix misses the path that produced the original message. `_gate_lines` also misidentifies the suite gate, and it says "skipped" where the full check may still run the gate.

## lens: changes

- **should-fix (blocker for T-4150)** — `cli.py:2104-2123` vs `7141`. The message "the linked tests couldn't run here (a module is missing)" is printed only by `_close_affected` (2123). That function still runs `c.run_command(p.root, cmd, timeout, env=_skip_env(skip))` at 2106 and 2108 with no `_venv_env`. Sequence: a project whose modules live only in `.venv` runs `sampo task finish`, and the close uses the PATH python, so it prints the same message as before. The change patches only `_check_affected`. `release._affected_first` (release.py:652), the train probe (train.py:469-475) and `ambient.py:72` also skip it. Fix: apply `_venv_env` in `_close_affected` and `_affected_first`, ideally through one helper. The ambient run is worth a look too. Add a close-path test.
- **should-fix** — `cli.py:7129` (`_gate_lines(p, cmd, changed)`). `suite_gate` expects the template (see its other caller at 2025), but `cmd` is the filled command (`pytest -q tests/a.py …`, and `a && b` when there are several groups). `_argv` of that never equals the gate, so `suite` is always None. Sequence: gate `python3 -m pytest -q` with the default template is listed as "no paths declared, it runs in the full check; map it: sampo check paths N". That nudges the user to path-map the suite gate. Fix: pass `meta.get("affected")` (or `template`), and test with a real suite gate. `GateSkip` uses `true {tests}`, which no gate matches.
- **should-fix** — `cli.py:7089-7098`, with the doc line in the diff. "skipped: nothing under X changed in this task" and "the full check will skip it" are not what `_paths_unchanged` (6449-6472) does. The full check skips only if the gate's last run passed, is under 12 h old, has the same env, and nothing under its paths changed since that pass. With no prior pass or a stale one, the full check runs the gate. The report is wrong in both directions. Fix: word it "may be skipped (needs a recent pass)", or reuse `_paths_unchanged`.
- **should-fix** — `cli.py:6540-6551` (lane fallback). A lane uses the main checkout's `.venv`. A src-layout project with an editable install in that venv imports main's source, not the lane's. Sequence: a lane edits `src/pkg/x.py`, the affected tests import `/main/src/pkg` and pass, and the lane's break goes unverified. Before this change it failed loudly. The output only says "python from the project's .venv". Fix: name the main checkout's venv in the output and JSON, and for a Python template prepend the lane root to `PYTHONPATH`.
- **should-fix** — `docs.py:438-441`. `git ls-files` lists tracked files that are deleted on disk, and the basename match is not limited to docs the task touched. Sequence: a docs impact of `CHANGELOG.md` where only `vendor/x/CHANGELOG.md` is tracked, or `docs/verification.md` was `rm`'d, is "taken as" that path. `gone` empties, so docs-impact goes green on a doc that is absent or untouched. Fix: require `os.path.exists` on the match, and preferably that it appears in the task's diff. The two-match block is tested (test_docsdrift:397).
- **nit** — `cli.py:7121-7124`. A deleted test is dropped, but the output calls it "can't run … run their own suite" (`odd` includes it). The drop is said, with the wrong reason. Fix: name deleted files separately.
- **nit** — `cli.py:7130-7131`. `except Exception: gates = []` hides a failure, and an empty list reads as "no gates". Fix: record `gates_error` or print to stderr.
- **nit** — `cli.py:6963-6964`. In lock mode the slice to `LOCK_MODULES` happens before `build` drops deleted files, so they take slots. `lock["linked"]` counts them too.
- **nit** — `cli.py:7089-7093`. The gate command and globs are not bounded with `c.fit`, and `changed` is git-root-relative while `_paths_unchanged` converts to `p.root`-relative (6468).
- **nit** — `cli.py:6540-6551`. Windows `Scripts` is unsupported. A foreign active `VIRTUAL_ENV` suppresses the project's venv. Sampo's own repo has no guard against a `.venv` (none exists now), and no test covers that.

## Your questions, answered
- **Deleted tests (1):** no real test is dropped by the file check. The diff uses `--no-renames`, so renames, copies and R<100 come in as the new name through `own`. Train and ship build their worktrees from the tip.
- **Trust (2):** no new class of untrusted code runs. The template already runs the tree's tests, and nothing here touches `--yes-run`. A lane-planted `.venv/bin/python3` is untracked and invisible in the diff, which is a low residual risk. A dangling symlink is skipped, because `isfile` is false for it.
- **Cost:** negligible. It adds one `git rev-parse` in a lane.

## Acceptance criteria
- Deleted and renamed tests: met.
- The project's own interpreter: not met for the close, ship and ambient paths.
- Pytest ids and bare doc names: met, with the false-green caveat above.
- Gate-skip report: not met as worded, because of the suite_gate and wording issues.

**Not checked:** I ran no commands, so the editable-install and `suite_gate` findings come from reading the code.

**Noticed:** `docs.py:98-101` `_ignored` is keyed on the full `::` id while findings now use the file part, so ignore entries may no longer match. Worth a test.
