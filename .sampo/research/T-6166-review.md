**Verdict:** changes needed. The five `_path_kept` sites do what the diff says for the write forms it names. The stated goal, that interpreter writes outside a lane are refused, still has escapes that the early gate at 7043-7045 lets through. Nothing was executed.

## lens: adversary

- HIGH — plugin/lib/fmguard.py:7043-7045 — Pre-existing gap, not in this diff. Without `_WRITE_API`/`_OPENER` text and without a proof, the function returns before the filter at 7064, so `confine` never applies. Escapes: `os.truncate(p,0)` (data loss), `os.symlink`/`os.link`, `os.mkdir`/`makedirs`/`rmdir`/`chmod`, `Path.mkdir`/`symlink_to`, `zipfile.ZipFile(p,'w')`, `io.FileIO(p,'w')`, `sqlite3.connect(p)`. Not covered by this change. Fix: let `ctx.confine` bypass the text gate so the writer table runs and `_path_kept` filters it. Confidence: medium. The caller at 10105 was not traced, so a bare `system` return may already refuse.
- HIGH — plugin/lib/fmguard.py:7043-7045 — Pre-existing gap. `os.open(p, os.O_WRONLY|os.O_TRUNC)` followed by `os.write`: `_WRITE_API` needs a quoted mode literal in the same call, so the `writes_flags` check (5931-5938) is never reached. Fix: add `os\.open\s*\(` to the text gate. Confidence: medium.
- MEDIUM — plugin/lib/fmguard.py:7300-7302 — Pre-existing gap. `os.system("echo x > /outside/f")` or `subprocess` with a shell redirect has no `_WRITE_API` text. `_PATH_LITERAL` skips strings with spaces, and only an inner double-quoted path reaches `_QUOTED`. Fix: pass interpreter shell strings through the shell-write classifier. Confidence: medium.

Covered by this change, by reading: open 'w'/'a'/'x'/'r+' (5929), write_text, shutil.*, os.replace/rename/remove/unlink, touch, and chdir to a literal outside path all reach 7064, 9591 or 9613 with `confine` added.

## Acceptance criteria
- Refused at the five sites for open w/a, write_text, shutil.copy, os.replace: met by reading, not run.
- Same writes inside the lane pass: not verifiable from the code.
- Read-only script naming those paths passes: not verifiable.
- Unconfined verdicts unchanged: met by reading (`_path_kept` returns `_GUARDED_BY_PATH` when `confine` is falsy, 3703-3705).
- `test_guard -k InterpreterConfine`: not run (read-only).

## Implicit decisions
- `confine` is the only category added, and only when `ctx.confine` is truthy.
- The text gate at 7043-7045 is left as the scope limit.
- Claude Code settings depend on `core` already being guarded.

## Not checked
Test suite; ruby paren-less `File.open`, node, perl and awk text paths; the 10105 caller's handling of the early `system` return; `ctx.confine` on unbriefed sessions (hooks.py:5125-5126).

**Noticed:** the gate at 7043-7045 could key on `ctx.confine` as its own task. The `os.truncate` entry in the system table (5632) is unreachable through the text gate, so it needs a test row.
