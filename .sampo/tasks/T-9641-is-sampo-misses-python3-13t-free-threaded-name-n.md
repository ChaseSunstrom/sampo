---
id: T-9641
type: SECURITY
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T18:54:41Z
updated: 2026-12-03T18:38:25Z
asked: derived
inferred_deps: [T-7914]
inferred_why: T-7914: named in its request
---
# _is_sampo misses python3.13t (free-threaded name not in _INTERP_NAMES/_PY_NAMES) and a…
## Raw request
> SECURITY: _is_sampo misses python3.13t (free-threaded name not in _INTERP_NAMES/_PY_NAMES) and a script named sampo.py (basename not in _SAMPO_PROGS): found in the T-7914 review
## Interpretation
Reading 1 (chosen): the guard's _is_sampo (plugin/lib/fmguard.py) must return True for a free-threaded or debug CPython name (python3.13t, python3.13td, python3-dbg) run on a Sampo script or module, and for a script whose basename is sampo.py or fm.py (python3 plugin/bin/sampo.py status), so the state-ask guard fires as it does for python3 sampo. Reading 2 (ruled out): also change sampo/cpu.py _is_sampo (the CPU-cap process matcher) because it shares a name; ruled out because it is a different check with different inputs (no guard ask hangs on it) and the finding names _INTERP_NAMES, _PY_NAMES and _SAMPO_PROGS, all in fmguard.py.
## Assumptions (confidence)
## Acceptance criteria
- [ ] _is_sampo is True for python3.13t, python3.13td and python3-dbg run on sampo (-m sampo, a sampo script) and for python3 on a script named sampo.py or fm.py, and stays False for python3.13t y.py and python3 notsampo.py — verify with `python3 plugin/tests/run.py test_guard_sampo.StateEnvAsk.test_is_sampo_reads_free_threaded_names_and_py_scripts`
- [ ] the whole guard suites still pass with the widened name sets — verify with `python3 plugin/tests/run.py test_guard_sampo test_guard`
## Non-goals
## Approach (options → choice → why)
Option 1: widen the three regexes in place (_INTERP_NAMES gets an optional t/d/-dbg suffix after the version digits, _PY_NAMES likewise) and make the program-name test strip a .py/.pyw suffix before comparing to _SAMPO_PROGS in the three places _is_sampo compares; likely outcome: a few lines, one shared helper _sampo_prog(basename). Option 2: use-what-exists: reuse the existing _py_args/_script_path parse and only add a normalising helper, leaving the regexes alone; likely outcome: fixes sampo.py but python3.13t still never matches _PY_NAMES or _STATE_INTERP, so half the finding stays open. Option 3: do-less: only add t to _PY_NAMES; fails if: _STATE_INTERP (built from _INTERP_NAMES) still misses python3.13t, the shell-table path in _is_sampo, and sampo.py is untouched. Option 4: replace the name regexes with a loose startswith('python') test; fails if: it matches pythonista-style or non-interpreter names and widens every other use of _INTERP_NAMES (line 3795 text scanner, 10803, 12085) past what the finding asks. Choice 1 (80%): the suffix is a bounded change at the single definition of each name set, so every user of the set (asks for run-name, ticks, interpreter text scan) gets the free-threaded name consistently, and a helper keeps the .py strip in one place; the whole guard suite is run to catch widening side effects.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Add a failing test test_is_sampo_reads_free_threaded_names_and_py_scripts to StateEnvAsk in plugin/tests/test_guard_sampo.py: True cases (python3.13t -m sampo, python3.13td plugin/bin/sampo status, python3-dbg -m sampo.cli, python3 plugin/bin/sampo.py status, python3 fm.py) and False cases (python3.13t y.py, python3 notsampo.py, python3.13t -c 1); run it red  <- CURRENT
2. [ ] In plugin/lib/fmguard.py widen _INTERP_NAMES and _PY_NAMES to take the free-threaded and debug suffixes (t, d, td, -dbg after the version) and add one helper that compares a script basename to _SAMPO_PROGS with a .py or .pyw suffix removed; use it at the four basename-in-_SAMPO_PROGS tests in _is_sampo
3. [ ] Run the new test green, then python3 plugin/tests/run.py test_guard_sampo test_guard to confirm no other guard case widened; add a CHANGELOG.md line; note in the log that T-9815 and T-8942 (python3.13t in _SHELLS) are the same class and close or capture them
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_guard_sampo.StateEnvAsk.test_is_sampo_reads_free_threaded_names_and_py_scripts` → ✗ exit 1 · run.py: no test matches test_guard_sampo.StateEnvAsk.test_is_sampo_reads_free_threaded_names_and_py_scripts [ran] [world c30dcdb9a4] (2026-12-03T18:38:25Z)
- (ac 2) `python3 plugin/tests/run.py test_guard_sampo test_guard` → ✗ exit 124 · not run class: test_guard_writer_index.Index.test_every_import_form_meets_a_module_whose_import_writes / run.py: stopped at its deadline [ran] [world c30dcdb9a4] (2026-12-03T18:38:25Z)
## Log
- 2026-12-01T18:54:41Z created
## Follow-ups captured
