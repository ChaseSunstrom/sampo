**Verdict:** changes needed. Two adversary findings are read from code only (not run), and the tests were not run.

## lens: adversary
- MEDIUM — plugin/lib/fmguard.py:742-782 — `_path_text` turns any unhandled piece (`chr()`, `os.getppid()`) into "N", so `open('/proc/%d/en' % os.getppid() + chr(118) + 'iron').read()` becomes `/proc/N/enNiron` and the leaf check misses `environ`. Fix: a computed piece in the leaf position should match as a wildcard, or refuse a /proc path whose leaf holds N. — confidence medium — siblings: not swept (callers of `_path_text` and `_proc_secret_text` not grepped)
- MEDIUM — plugin/lib/fmguard.py:7532-7534 — `_exec_ref` checks reach to builtins only on `e.func.value`, so `dict.get(vars(__builtins__), 'exec')(src)` returns False and the non-literal exec refusal is skipped. Fix: also test the call's arguments for builtins reach. Conditional: `_BY_NAME` (fmguard.py:3957-3958) lists `vars` and `__getattribute__`, and I did not confirm it refuses heredoc bodies first. — confidence low — siblings: `__getattribute__('exec')` and `attrgetter` forms, same branch

## lens: edge
- LOW — plugin/lib/fmguard.py:7243-7246 — any non-stdlib import is refused whenever `\bcd\b` appears anywhere in the command, including quoted text or an unrelated later step. Fix: refuse only when a `cd` precedes the python in the same chain. — confidence medium — siblings: none found

## lens: intent
- LOW — CHANGELOG.md:9 — long T-6625 work-log bullet; no plan step names CHANGELOG (recurring past nit). Fix: drop it or keep only the user-facing effect. — confidence high — siblings: none in diff

## lens: operator, maintainer — not reviewed beyond the CHANGELOG line.

**Acceptance criteria**
- T-3205 (`-k ExecOpen`): not verifiable; tests not run. The selector checks a test name, not the refusal.
- T-4740 (`-k ComputedPath`): not verifiable; the `/proc` join gap above is a computed-path case this may not cover.

**Implicit decisions**
- Non-literal `open` mode counts as a write.
- Bare non-stdlib imports go to the shadow check rather than being refused.
- Fused `-Wonce` is refused as core.
- `shelve` with no flag counts as a write.

**Not checked:** test runs; the guard run; `sys.stdlib_module_names` needs Python 3.10+; the `_BY_NAME`/`_DYNAMIC` sweep (deferred by the task log); the added AST work per Bash call (no measurement).

**Noticed:** `_path_text` and `_str_const` duplicate logic, and `_PY_FLAG`/`_PY_FLAG_LOOSE` duplicate each other (both already logged on the task).
