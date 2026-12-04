---
id: T-4834
type: SECURITY
tier: S
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-16T22:45:55Z
updated: 2026-12-03T07:53:40Z
---
# Fmguard _RUNS_IT (the piped-stdin inline-code gate, fmguard.py ~1303) still uses bare…
## Raw request
> fmguard _RUNS_IT (the piped-stdin inline-code gate, fmguard.py ~1303) still uses bare call words with a quote lookaround, so getattr(os,'system')(…) on code read from stdin passes it; give it T-4827's call shape where that doesn't refuse json.load(sys.stdin)
## Interpretation
Reading 1 (chosen): in plugin/lib/fmguard.py, _inline_runs_stdin (the piped-stdin inline-code gate, non-sh branch ~line 3013) tests code with _RUNS_IT, whose bare call words carry a quote lookaround, so getattr(os,'system')(sys.stdin.read()) (quoted call word) is not seen as running stdin; add T-4827's quoted-call shape (a quoted word holding exec/spawn/system/popen/Popen, then ] or ), then '(') to that gate only, keeping json.load(sys.stdin) (also via getattr(json,'load') or __import__('json')) allowed. Reading 2 (ruled out): reuse the whole _RUNS_IT_INSTALLER pattern in the gate, because its comment (fmguard.py ~2899) says the wider list (bare getattr, __import__, import_module, any '.exec' word) refuses json.load(sys.stdin) reads for no reason.
## Assumptions (confidence)
## Acceptance criteria
- [ ] _inline_runs_stdin('py', ...) returns True for getattr(os,'system')(sys.stdin.read()), os.__dict__['system'](sys.stdin.read()) and perl/ruby quoted call shapes, and still False for json.load(sys.stdin), getattr(json,'load')(sys.stdin) and __import__('json').load(sys.stdin) — verify with `python3 plugin/tests/run.py test_guard -k test_piped_stdin_gate_reads_quoted_call_shapes`
- [ ] the whole guard suite stays green (no new false blocks on data-reading python -c pipes, e.g. the json.load rows in PipeShell and PipeShellHint) — verify with `python3 plugin/tests/run.py test_guard`
## Non-goals
## Approach (options → choice → why)
Option 1: add a small lazy pattern _RUNS_IT_QUOTED_CALL (the quoted-call-word line of _RUNS_IT_INSTALLER: ['"](?=\w*(?:exec|spawn|system|popen|Popen))\w*['"]\s*[\])]\s*\() and OR it into the non-sh return of _inline_runs_stdin; likely outcome: closes the getattr/__dict__ bypass, no new false blocks on data readers, linear (one lookahead per quoted word). Option 2: use-what-exists: import _RUNS_IT_INSTALLER wholesale; likely outcome: refuses getattr(json,'load')(sys.stdin) and __import__('json').load(sys.stdin) reads, the very regression the task says to avoid. Option 3: do-less: leave it, because the stdin code also names sys.stdin; fails if: getattr(os,'system')(sys.stdin.read()) stays unblocked (the reported bypass). Option 4: add bare getattr( to _RUNS_IT; fails if: it refuses getattr(json,'load')(sys.stdin) data reads. Choice 1 (85%): smallest change that names exactly the missing shape and keeps data readers through.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Test first: in plugin/tests/test_guard.py add test_piped_stdin_gate_reads_quoted_call_shapes beside test_json_piped_into_proved_python_is_data, calling g._inline_runs_stdin('py', code, False) on the helper itself (a whole-command row can hit another rule first, as in T-4827 round 5-6 tests): True rows getattr(os,'system')(sys.stdin.read()), getattr(__import__('os'),'system')(sys.stdin.read()), os.__dict__['system'](sys.stdin.read()); False rows json.load(sys.stdin), getattr(json,'load')(sys.stdin), __import__('json').load(sys.stdin); run it, confirm red on the True rows  <- CURRENT
2. [ ] In plugin/lib/fmguard.py add _RUNS_IT_QUOTED_CALL next to _RUNS_IT (reuse the quoted-call-word alternative from _RUNS_IT_INSTALLER, one shared fragment, no copy) and make _inline_runs_stdin's non-sh branch `(_RUNS_IT.search(code) or _RUNS_IT_QUOTED_CALL.search(code)) and (loops or _STDIN_WORD.search(code))`; update the ~2899 comment that says the gate is not covered
3. [ ] Run the new test green, then python3 plugin/tests/run.py test_guard in full and sampo check --affected; add a line with a one-sentence note on the linear-time lookahead to the long-word test if the shared fragment is long
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_guard -k test_piped_stdin_gate_reads_quoted_call_shapes` → ✗ exit 1 · run.py: no test matches test_guard with -k test_piped_stdin_gate_reads_quoted_call_shapes [ran] [world c30dcdb9a4] (2026-12-03T07:53:40Z)
- (ac 2) `python3 plugin/tests/run.py test_guard` → ✗ exit 124 (timed out after 280.228s) · run.py: waiting for a CPU slot, 5 s / timed out after 280.228s [ran] [world c30dcdb9a4] (2026-12-03T07:53:40Z)
## Log
- 2026-11-16T22:45:55Z created
## Follow-ups captured
