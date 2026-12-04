**Verdict:** approve with nits. The one change, moving `import unicodedata` into `_decoded`, is safe. Its comment is wrong, and the acceptance criteria are not verifiable from this diff.

## lens: intent: ok
- No findings. The 20-line diff does none of what the criteria name. That behaviour sits in base code and tests (test_guard_sampo.py:811, 871-889, 1288).

## lens: adversary: ok
- No findings. `_decoded` (fmguard.py:9036-9041) catches the KeyError and ValueError that `lookup`, `chr` and `int` can raise. The move adds no module-load exposure.

## lens: edge: ok
- No findings. `unicodedata` is stdlib, and the function-local import cannot fail where the module-level one did not.

## lens: operator: ok
- No findings. No install, hook, settings or doc change. The import is moved off module load, but there are no before/after numbers.

## lens: maintainer: changes needed
- LOW — plugin/lib/fmguard.py:9031 — the comment "the hook's PreToolUse path never reads an escape" is false. hooks.py:6420 (Bash PreToolUse) → fmguard.py:8492 → 8817 → 8885 → 9127 → 9049 → 9042 reaches `_decoded` for any worktree file that differs from the guard's copy — fix: "only a runner check reads an escape (_same_runner, 8822)" — confidence high — siblings: none found (grepped "PreToolUse path never|never reads an escape")

**Acceptance criteria:** all four are not verifiable here: no shell, so `python3 plugin/tests/run.py test_guard_sampo` was not run. Covering tests exist at test_guard_sampo.py:811-817, 871-889, 1111-1126 and 1288-1290.

**Implicit decisions:**
- `unicodedata` is imported at call time in `_decoded` (fmguard.py:9031), not at module top.
- Lone surrogates from `\uD800`-`\uDFFF` are accepted (9038-9039).
- Unknown `\N{...}` names and out-of-range code points stay as written (9040-9041).

**Not checked:**
- The test run and the performance lens (not named; no timings recorded).
- The worktree's uncommitted ` M plugin/lib/fmguard.py` is outside the reviewed branch diff.
- The base diff was not reproduced.
- Past nits: `_HOME_ENV_IN_CODE` is gone. The other nit lines are outside this diff.

**Noticed:** fmguard.py:9038-9039 can produce lone surrogates whose downstream encoding (block messages, `_user_calls` keys) was not traced. This is a lead, not a finding.

**Noticed:** none beyond the lead above.
