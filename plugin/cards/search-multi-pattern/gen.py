"""search-multi-pattern: the lines each regular expression matches in the scanned files, per file, with the first hit."""
import re
import signal
import time

from cardkit import emit, fail, read_input

TIME_S = 3  # seconds one regex may run over one file before the call is refused
SCAN_S = 40  # seconds the whole scan may take before the call is refused
BY_FILE = 30  # per-file rows a pattern's facts keep (the rest are counted in omitted_files)
TEXT = 200  # characters of a first hit's line that the facts keep


class Slow(Exception):
    pass


def _alarm(signum, frame):
    raise Slow()


signal.signal(signal.SIGALRM, _alarm)


def lines_of(data):
    """The lines of a UTF-8 text file without their line breaks (a CRLF's \\r too); None for a binary or non-UTF-8 one."""
    if b"\x00" in data:
        return None
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        return None
    parts = text.split("\n")
    if parts[-1] == "":
        parts.pop()
    return [p[:-1] if p.endswith("\r") else p for p in parts]


inp = read_input()
path, pats, files = inp["inputs"]["path"], inp["inputs"]["patterns"], inp["files"]
if not files:
    fail(f"{path} matches no file here: a path outside the worktree, a link or a credential file isn't searched")
compiled = []
for p in pats:
    try:
        compiled.append((p, re.compile(p)))
    except re.error as e:
        fail(f"pattern {p!r} isn't a valid regular expression: {e.msg}")

stats = [{"lines": 0, "by_file": [], "first": None} for _ in compiled]
started = time.monotonic()
searched = skipped = 0
for rel in files:
    if time.monotonic() - started > SCAN_S:
        fail(f"the search passed {SCAN_S} s before {rel}; name fewer files")
    with open(rel, "rb") as f:
        lines = lines_of(f.read())
    if lines is None:
        skipped += 1
        continue
    searched += 1
    for (p, rx), st in zip(compiled, stats):
        hit, first = 0, None
        signal.setitimer(signal.ITIMER_REAL, TIME_S)
        try:
            for n, line in enumerate(lines, 1):
                if rx.search(line):
                    hit += 1
                    if first is None:
                        first = n
        except Slow:
            fail(f"pattern {p!r} ran past {TIME_S} s on {rel}: its regular expression is too slow")
        finally:
            signal.setitimer(signal.ITIMER_REAL, 0)
        if hit:
            st["lines"] += hit
            st["by_file"].append({"file": rel, "lines": hit, "line": first})
            if st["first"] is None:
                st["first"] = {"file": rel, "line": first, "text": lines[first - 1][:TEXT]}

emit({
    "path": path,
    "searched": searched,
    "skipped_binary": skipped,
    "patterns": [{"pattern": p, "lines": st["lines"], "files": len(st["by_file"]), "first": st["first"],
                  "by_file": st["by_file"][:BY_FILE], "omitted_files": max(0, len(st["by_file"]) - BY_FILE)}
                 for (p, _), st in zip(compiled, stats)],
})
