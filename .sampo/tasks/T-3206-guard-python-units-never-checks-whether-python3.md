---
id: T-3206
type: SECURITY
tier: S
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-05T13:50:37Z
updated: 2026-12-03T07:42:38Z
---
# Guard: _python_units never checks whether python3 itself was redefined earlier in the…
## Raw request
> guard: _python_units never checks whether python3 itself was redefined earlier in the command (a shell function or PATH), which _python_c_units does
## Interpretation
Reading 1 (chosen): in plugin/lib/fmguard.py, _python_units (strict mode, used by _proved_writes, _quoted_paths, _computed_path_write, the interpreter write rule) trusts a `python3 - <<'EOF'` line as the real interpreter even when an earlier line of the same command redefined python3 (python3() { ...; }, function python3 {...}, alias python3=...), so the AST write proof reads a body that bash would feed to something else; _python_c_units already refuses on alias/function/python3() text, and the loose mode refuses on parens. Make the strict mode refuse the same way (no unit, so the coarse rule decides). Reading 2 (ruled out): also guard PATH or hash redefinition of python3 in strict mode: the task names only 'a shell function or PATH' as the gap that _python_c_units covers, and _python_c_units does not check PATH either, so it stays out of scope; _PRE_DENY already blocks a PATH= prefix on the python line itself.
## Assumptions (confidence)
## Acceptance criteria
- [ ] _python_units returns no unit for a python heredoc that follows a redefinition of python3 (function, name(), alias) on an earlier line, and still returns it for plain leads — verify with `python3 plugin/tests/run.py test_guard -k PythonUnitsRedefined`
- [ ] The existing heredoc-lead and over-refusal guard tests stay green — verify with `python3 plugin/tests/run.py test_guard_overrefusal`
## Non-goals
## Approach (options → choice → why)
Option 1: add a module regex _PY_REDEFINED (function python*, python*() , alias python*=, hash/enable are left) and, in _python_units, drop run (no unit) when it matches the earlier lines (seen, heredoc bodies are never in seen) for both strict and loose modes; likely outcome: strict redefinition forms yield no unit, plain forms and all existing tests unchanged. Option 2: use-what-exists: reuse _python_c_units's inline regex and _FILTER_REDEFINED on seen; likely outcome: _FILTER_REDEFINED has the \\b(head|tail..)\\s*\\( and a bare quote/backslash clause, so reusing it would refuse every earlier line holding a quote and over-refuse widely (breaks the T-3538 over-refusal tests). Option 3: do-less: only add the check in _proved_writes; fails if _quoted_paths, _computed_path_write and the other strict callers still trust the unit, so the gap stays open for them. Option 4: refuse in strict mode on any `(` in the earlier lines like the loose mode does; fails if ordinary `$(...)` and subshell lines before a python heredoc start refusing (over-refusal, T-3538/T-6668 tests go red). Choice 1 (85%): one narrow regex at the single point every caller shares, same wording as _python_c_units, no new over-refusal.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Test first: add class PythonUnitsRedefined(GuardCase) to plugin/tests/test_guard.py asserting g._python_units(cmd)[0] == [] for 'python3() { bash; }\npython3 - <<EOF', 'function python3 { bash; }\n...', 'alias python3=bash\n...', 'python3 () { bash; }\n...' (strict and loose=True), and == [body] for a plain 'cd x &&' lead and for a function named other than python (echo_python() {...}); run it red  <- CURRENT
2. [ ] Add _PY_REDEFINED regex next to _PY_LEAD in plugin/lib/fmguard.py and, in _python_units after run is computed, set run = None when it matches the text of the earlier lines (seen[:-1], delimiter quotes stripped via _DELIM_QUOTES)
3. [ ] Run the new class green, then test_guard_overrefusal and test_guard_evasions, and `sampo check --affected`
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_guard -k PythonUnitsRedefined` → ✗ exit 1 · run.py: no test matches test_guard with -k PythonUnitsRedefined [ran] [world c30dcdb9a4] (2026-12-03T07:42:38Z)
- (ac 2) `python3 plugin/tests/run.py test_guard_overrefusal` → ✗ exit 124 (timed out after 471.085s) · run.py: got a CPU slot after 75 s / timed out after 471.085s [ran] [world c30dcdb9a4] (2026-12-03T07:42:38Z)
## Log
- 2026-11-05T13:50:37Z created
## Follow-ups captured
