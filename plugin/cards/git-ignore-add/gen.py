"""git-ignore-add: append one pattern as the last line of the worktree's .gitignore (created when missing)."""
import os

from cardkit import eol, fail, read_input, save, source

pattern = read_input()["inputs"]["pattern"].strip()
if not pattern:
    fail("pattern is blank: name the path or glob git should ignore")
text = source(".gitignore") if os.path.exists(".gitignore") else ""
if pattern in [ln.strip() for ln in text.splitlines()]:
    fail(f".gitignore already lists {pattern!r}: nothing to add")
nl = eol(text) if text else "\n"
if text and not text.endswith(("\n", "\r")):
    text += nl
save(".gitignore", text + pattern + nl)
