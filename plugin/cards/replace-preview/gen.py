"""replace-preview: every change a regular-expression replacement would make in the files of a scope, as one unified diff
with the count per file. Nothing is written. The pattern runs over each whole file under a time limit, so a pattern
that backtracks for long is refused rather than left to hang."""
import difflib
import re
import signal
import time

from cardkit import emit, fail, read_input

TIME_S = 3  # seconds one file's replacement may run before the call is refused
SCAN_S = 40  # seconds the whole preview may take before the call is refused
DIFF_LINES = 400  # diff lines the facts keep (the count is exact)
FILES = 100  # changed files the by_file list keeps


class Slow(Exception):
    pass


def _alarm(signum, frame):
    raise Slow()


signal.signal(signal.SIGALRM, _alarm)


def pieces(text):
    """The lines of a text, each with its own line break (a CRLF stays with its line)."""
    return re.findall(r"[^\n]*\n|[^\n]+$", text)


inp = read_input()
pattern, replacement, root, files = inp["inputs"]["pattern"], inp["inputs"]["replacement"], inp["inputs"]["root"], \
    sorted(inp["files"])
if not files:
    fail(f"root {root!r} matches no file here: name a folder such as src, a glob such as src/*.py, or * for the tree")
try:
    rx = re.compile(pattern)
except re.error as e:
    fail(f"pattern {pattern!r} isn't a valid regular expression: {e.msg}")
started = time.monotonic()
diff, diff_total, by_file, changes, changed, scanned, skipped = [], 0, [], 0, 0, 0, 0
for rel in files:
    if time.monotonic() - started > SCAN_S:
        fail(f"the preview passed {SCAN_S} s before {rel}; name fewer files")
    with open(rel, "rb") as f:
        data = f.read()
    if b"\x00" in data:
        skipped += 1
        continue
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        skipped += 1
        continue
    scanned += 1
    signal.setitimer(signal.ITIMER_REAL, TIME_S)
    try:
        new, count = rx.subn(replacement, text)
    except Slow:
        fail(f"pattern {pattern!r} ran past {TIME_S} s on {rel}: its regular expression is too slow")
    except re.error as e:
        fail(f"replacement {replacement!r} doesn't fit pattern {pattern!r}: {e}")
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
    if not count:
        continue
    changes += count
    by_file.append({"file": rel, "replacements": count})
    if new == text:
        continue
    if len(new) > 4 << 20:  # twice the largest file a card takes in: the diff of more takes too long and too much
        fail(f"the replacement grows {rel} past 4 MB of text; narrow the pattern or shorten the replacement")
    changed += 1
    for line in difflib.unified_diff(pieces(text), pieces(new), fromfile="a/" + rel, tofile="b/" + rel, n=1):
        if not line.endswith("\n"):
            line += "\n\\ No newline at end of file\n"
        diff_total += 1
        if len(diff) < DIFF_LINES:
            diff.append(line)
emit({
    "pattern": pattern, "replacement": replacement, "root": root, "written": False,
    "scanned": scanned, "skipped_non_text": skipped, "files_changed": changed, "replacements": changes,
    "by_file": by_file[:FILES], "omitted_files": max(0, len(by_file) - FILES),
    "diff": "".join(diff), "diff_lines": diff_total, "omitted_diff_lines": diff_total - len(diff),
})
