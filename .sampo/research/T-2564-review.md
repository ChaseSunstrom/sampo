**Verdict: changes needed.** I could only read files here (no Bash), so each finding is a hand trace of the code. None was executed, and I did not run the test.

## lens: false pass (Q1)
- MEDIUM — `workflowlint.py:319` (`value`) — The first line of a plain scalar is never checked for `: `. `- name: Run tests: unit` or `run: echo a: b` is read as a string. YAML rejects it ("mapping values are not allowed here") and so does GitHub. Only continuation lines are checked, at 325. Fix: raise YamlError when the first-line plain text has `: ` or ends with `:`, outside quotes. Add a test. Confidence: confirmed by trace.
- MEDIUM — `workflowlint.py:575-580` — The cycle walk follows only `nxt[0]`. For `a: needs [b, c]`, `b` with no needs, and `c: needs a`, the walk goes a→b and stops. The cycle a→c→a is missed, though the docstring promises cycle detection. Fix: use a DFS with a visiting set. The test at test_workflow_lint.py:135 covers only a two-job cycle. Confidence: confirmed.
- LOW — `workflowlint.py:273` — `- - a` reads as the string `"- a"`. Also, plain scalars starting with `@`, `%` or a backtick pass; YAML reserves those. Not in the current files.

## lens: false finding (Q2)
- MEDIUM — `workflowlint.py:572-573` with `567-573` — A `}}` with no `${{` is flagged in every non-`run` value. GitHub treats it as literal text. Examples: a `github-script` `script: |` containing `{a: {b: 1}}`, or `env: J: '{"a":{"b":1}}'`. Only `run` is exempt. test_workflow_lint.py:119 asserts the wrong behaviour. Fix: drop the stray check, or flag it only inside a `${{` that is open. Confidence: confirmed.
- MEDIUM — `workflowlint.py:372` — A file starting with `---` (valid YAML, GitHub accepts it) gets "expected 'key: value'" at line 1. `_KEY` can't match `---`. Fix: skip a leading `---` and a trailing `...` in `load`.
- MEDIUM — `workflowlint.py:454-461` (`_shell_ok`) — With no `shell:` set, `run` is always checked with bash. On a Windows runner (`runs-on: windows-latest`, or a matrix containing it) the default shell is pwsh, so `if ($x -eq 1) { … }` gets a false "bash -n" finding. Fix: return False when `runs-on` or a matrix os value contains `windows`.
- LOW — `workflowlint.py:345-354` — A folded `>` block joins more-indented lines with a space. YAML keeps those line breaks. A `run: >` containing `if …; then` / indented lines / `fi` gets a false bash error.
- LOW — `workflowlint.py:433-440` — `strategy: ${{ fromJSON(…) }}` is a `Str`, so `_matrix_keys` returns None and every `matrix.x` is flagged as "no strategy.matrix". Fix: return `"dynamic"` when `strategy` is a `Str`.
- LOW — Anchors, aliases and multi-line quoted scalars are reported as unreadable. This is documented, but GitHub accepts anchors now (2025), so each is a false finding once this is a gate.
- PLAUSIBLE LOW — Extglob patterns (`+(a|b)`) after `shopt -s extglob` fail under `bash -n`, because nothing is executed. This is a known limitation of `bash -n`; I did not run it.

## lens: bash -n (Q3)
- Workflow text is not executed. The call is `subprocess.run(["bash","-n"], input=script)` with a list argument and no shell (`workflowlint.py:466`). `bash -n` parses only, and `BASH_ENV` is not run under `-n`. `shell:` values other than bash or sh are skipped.
- The bounds are real per file. `MAX_BASH` is 200 blocks and `BASH_TIMEOUT` is 10 s, which kills the child; the worst case is about 2000 s per file. `MAX_BYTES` is 1 MB.
- LOW — `MAX_LINE` is 20,000 characters per line, not per file. The test at 225 only proves that a 30,000-character line is refused. A 19,999-space interior run before `_KEY` fails to match is quadratic. I did not measure it, and about 50 such lines fit in 1 MB. Fix: cap the sum of line lengths, or tighten `_KEY`.
- LOW — `workflowlint.py:537` — An expression whose body spans lines collapses to `EXPR`, so later bash line numbers in that block shift.

## Acceptance criteria
- "Two real files pass, each single-fault fixture named with file and line": met in the code, per test_workflow_lint.py:184-206 and 208-215. I did not run it.
- My hand trace of `pages.yml` and `test.yml` finds no false finding.

## Implicit decisions
- Hand-rolled YAML subset, with unreadable syntax reported as a finding.
- GitHub contexts are matched case-sensitively.
- A timeout counts as a finding.
- Files are read as utf-8 without BOM handling.

## Not checked
MASTER.md and map docs, `fmworkflowlint.py` (the wrapper), the other lenses, and actual execution.

**Noticed:** `uses: x@` (empty ref) passes the `@` check at `workflowlint.py:524`.
