---
id: T-9277
type: FIX
tier: S
status: planned
priority: normal
scope: []
depends_on: [T-6817]
source: user
created: 2026-12-01T06:04:00Z
updated: 2026-12-03T19:11:18Z
asked: verbatim
---
# FIX: scanlocal skips git-quoted diff paths (+++ "b/...") silently, so those files get no…
## Raw request
> FIX: scanlocal skips git-quoted diff paths (+++ "b/...") silently, so those files get no local read; unquote the path or say it was skipped (T-5650 review, maintainer LOW).
## Interpretation
Reading 1 (chosen): in scanlocal.changed_lines, a diff header whose path git quotes (for a name with a space, a quote, a backslash or a non-ASCII byte: +++ "b/dir/na\303\257ve.py") is dropped without a word, so that file gets no local read; unquote it (C-style escapes, octal bytes decoded as UTF-8) so the file is read, and say so when a path still cannot be used. Reading 2 (ruled out): only print a skipped notice and leave quoted paths unread, because the request says unquote the path OR say it was skipped and unquoting fixes the cause while the notice covers the rest. Note: scanlocal.py lives on the T-6817 lane (foreman/T-6817), not yet on foreman/build, so this lands after T-6817.
## Assumptions (confidence)
## Acceptance criteria
- [ ] changed_lines returns the new-side lines for a git-quoted header (+++ "b/dir/a b.py" and an octal-escaped non-ASCII name) — verify with `python3 -m pytest plugin/tests/test_audit.py -k QuotedDiffPath -x -q`
- [ ] a header it cannot decode is reported as skipped, not dropped silently — verify with `python3 -m pytest plugin/tests/test_audit.py -k QuotedDiffPathSkipped -x -q`
## Non-goals
## Approach (options → choice → why)
Option 1: a small unquote helper in scanlocal.py (strip the quotes, decode backslash escapes and octal bytes as UTF-8), used when the header starts with +++ "b/; likely outcome: the file is read, one helper of ~12 lines, one test class. Option 2: use-what-exists: shlex.split or ast.literal_eval on the quoted header; likely outcome: wrong on octal bytes (literal_eval reads them as latin-1 code points) and unsafe-looking, so rejected. Option 3: do-less: only log a skipped path; fails if the criterion is that the file gets its local read. Option 4: ask git for -z output (no quoting) in the caller; fails if the diff text is handed in from a stored review diff, which carries no -z form. Choice 1 (80%): a pure helper keeps the one parser, with a skipped-path note for a header it still cannot decode.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Wait for T-6817 to land on foreman/build (scanlocal.py is only on its lane); then write the failing QuotedDiffPath tests in plugin/tests/test_audit.py (a spaced name, an octal-escaped name, a bad escape)  <- CURRENT
2. [ ] Add an unquote helper to plugin/lib/sampo/scanlocal.py and use it in changed_lines for +++ "b/ headers; return skipped paths so the caller can say so
3. [ ] Run the audit tests and sampo check --affected; close with a CHANGELOG line
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-01T06:04:00Z created
- 2026-12-03T19:11:06Z set depends_on=['T-6817']
- 2026-12-03T19:11:07Z set tier=S
## Follow-ups captured
