## Re-check of T-4292 at d166f28d4: changes still needed

I read the code only and ran nothing, so none of the cases below were executed.

**Round-1 findings**

1. **Missing-file waiver: closed for file paths, still open otherwise, and the guard is forgeable (HIGH).**
   - Closed: smith.py:906-912 refuses a waiver when the criterion fails on a missing, extension-bearing or slashed path.
   - Still open: `_pathish` (smith.py:814) skips targets that are a bare directory (`pytest tests`), a glob (`tests/test_*.py`) or a dotted module (`python3 -m unittest test_foo`). No target is extracted, so the (smith.py:906) check never fires.
   - Concrete case: `python3 -m unittest test_foo`, where `test_foo` imports a `foo` that was never written. The output is "ModuleNotFoundError: No module named 'foo'". The probe `python3 -m unittest foo` has the same signature and shares `unittest`. It is not refused and the criterion is waived.
   - The glob case works the same way: a probe on `nope/test_*.py` gets the same signature once paths are cut to their last component.
2. **Quote check bypass: still open (HIGH).**
   - Closed: `_SUBST` (smith.py:913) stops `$(…)` and backticks.
   - Open: the quote check at smith.py:788 is a substring test on the probe text. A probe that ends with a tiny program defeats it, for example `python3 -m pytest --version >/dev/null; python3 -c "import sys; print('ERROR: assertion'+' failed: x'); sys.exit(1)"`. Walking the rules: `_programs` (smith.py:736-768) takes the union of all parts, so it contains `pytest` and the shared-tool rule passes. The exit code is 1. The printed line equals one in the criterion's own output, and the text never holds it whole.
   - This works for any failure that is not a missing path, such as a stub that asserts. Fix: allow one simple command only (no `;`, `&&`, `|`) and refuse inline `-c` or `-e` interpreters.
3. **Typed waive from the CLI: partly closed, still open (HIGH).**
   - Closed: `waive_ac` now re-checks for a red run and a matching signature (core.py:3741, 3760-3774; `red_ran_line` at 3746).
   - Open: the env marker is only guarded by a string match on Bash commands (smith.py:2051, `tool == "Bash"` only). The `Write` tool is not scanned (smith.py:3093).
   - Walk-through: the model writes `w.sh` containing `FM_CODE_WAIVE=T-1:1 python3 plugin/bin/sampo task ac T-1 waive 1 --evidence x "<failing line copied from the output>"`, then runs `bash w.sh`. The Bash guard sees neither string. A split such as `FM_CODE_$X` also gets past the regex. The model needs no probe, and the copied line satisfies the signature check. The builder's own test at test_smith_unprovable.py:311 shows the shell can reach the CLI.
   - Fix: call `waive_ac` in-process, or use a per-call nonce the model's shell never sees.
4. **fm's "Not verified" list: closed.** cli.py:1059-1073 drops waived criteria from `own` and tags them "(waived, not provable here)".
5. **Probe-budget reset: closed.** Refused probes are journaled and replayed (smith.py:9546-9548), and the 2-waiver cap now includes the brief's waivers (smith.py:3171). A `--restart` still resets `waive_tries` (smith.py:1851), which is LOW.
6. **`_cant_fail` gaps: closed** for `&&` chains, `/bin/true`, `test 1`, `[ 1 ]` and `python3 -c pass` (smith.py:619-706).

**New attempts**

- **(a) Stub target:** a stub that exists passes `lexists` (smith.py:908), so it is not caught. `make test` with no recipe is refused only by accident. "No rule to make target" matches no `_ERROR_LINE` word, so the "no failure on record" refusal fires. A stub recipe that prints "Error 1" and a matching probe are not stopped.
- **(b) Other ways to set the marker:** a script file works (see finding 3), and so does an `export` split across commands. A python `os.environ` line only works from a written file.
- **(c) `_never_fails` forms that still pass:**
  - `sh -c true`, `(exit 0)` (any "(" returns False at smith.py:686), `python3 -c "print(1)"` (`_PY_NOOP` needs a quoted argument), `test -e .` (two operands), and `false && exit 1 || exit 0` (exempted by `_EXITS_NONZERO`).
  - `ls` and `git status` can fail, so accepting them is right.
  - These forms matter little; `sh -c` and subshells are the only ones worth adding.
  - Wrong refusal: `set -o pipefail; pytest | tail` is refused (smith.py:704) although it can fail. This is a low-impact false positive, and the old regex refused the same plain pipe.
- **Criterion 3:** not met as worded. The `true` refusal runs only in `_piece` (smith.py:8416) and in repairs (smith.py:9027, where `change=True`). The plan's own criteria go through `check_plan` with `change` falsy, which is whenever the run is not small-model with a change request (smith.py:6951-6953, 7933). A `true` verify on a FIX or FEATURE plan still passes there.

Noticed: none new.
