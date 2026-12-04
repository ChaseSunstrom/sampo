# T-4906 review (one fm-reviewer pass, adversary focus)

Verdict: changes needed. Three findings, all verified against the code and fixed in 7e1362926.

1. MEDIUM, fixed: module-level aliases of writers were indexed as plain data names (sampo/home.py:42 `_move = os.replace`; lanes.py:29 and map.py:20 `_git = functools.partial(c._git, ...)`), so `from sampo import home as h; h._move(a, b)` passed. Fix: each module-level valued name is a function of its value; a callable named without a call counts as called; an instance of a class that writes is a writer. Tests: Index.test_a_name_holding_a_writer_is_a_writer, the real-tree test (home._move, lanes._git, map._git), Refused row for h._move.
2. LOW, fixed: `fm[a-z]+` missed the underscore twins fmlane_overlap and fmflake_forecast (in _FM_INTERNALS, _FROM_FM, _fm_target). Now `fm[a-z_]+`. Test: Index.test_an_underscore_twin_is_a_sampo_module.
3. LOW, fixed: only `import X` consulted import_writes; `from sampo.X import y` and `from sampo import X` now do too. Test: Index.test_every_import_form_meets_a_module_whose_import_writes.

Checked by the reviewer, not findings: the wide/gate split (parsed code is judged by the index whatever the gate); heredoc-written Sampo files run later; plain-method writers on instances (no pure factory found).

After the fixes: 596 guard tests green across every test_guard* module; index build 4.5 s cold, 4 ms warm; core's readers (fit, parse_ts, read_meta, find_brief, master_text) still safe.
