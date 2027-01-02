"""secrets-scan-tree: key-shaped secrets in the text files of a scope, each hit with its file, line and pattern name, the value masked."""
import re

from cardkit import emit, fail, read_input

HITS = 100  # hits the facts keep (the rest are counted in omitted_hits)
NOT_SCANNED = ("files whose names look like credentials (.env, .netrc, keys, .ssh, .aws and the like) are never "
               "passed to a card, so they are not in this scan")
# A value is any printable run with no space and no quote. Not a value: a placeholder, or a URL with no password.
NOT_A_VALUE = (r"(?!\$\{|\$\(|\{\{|<|\$(?-i:[A-Z_][A-Z0-9_]*)(?![^\s\"'`,;)])"
               r"|[A-Za-z][A-Za-z0-9+.-]{0,32}://[^\s\"'`@]{0,512}(?:[\"'`\s]|$))")
QUOTED = r"[^\s\"'`\x00-\x1f\x7f]"
BARE = r"[^\s\"'`()\[\]{}<>,;\x00-\x1f\x7f]"  # with no quotes around it, a bracket is code
BARE_END = r"(?=[\s\"'`,;)\]}]|$)"
# Every run is bounded, so a run of keyword= pairs costs the same at each keyword.
ASSIGNMENT = (
    r"(?i)[A-Za-z0-9_-]{0,64}?(?:password|passwd|pwd|secret|token|api[_-]?key|access[_-]?key)"
    r"(?:[_-][A-Za-z0-9]{0,32})?[\"']?\s*[:=]\s*"
    # quoted: 8 characters are enough when the quote closes them, 12 when more text follows
    r"(?:([\"'`])" + NOT_A_VALUE +
    r"(" + QUOTED + r"{12,511}(?=[\"'`\s]|$)|" + QUOTED + r"{8,11}(?=[\"'`]|$)|" + QUOTED + r"{512})"
    # bare: 12 characters, and a dotted name (settings.API_KEY) is code too
    r"|" + NOT_A_VALUE + r"(?![A-Za-z_]\w{0,64}(?:\.[A-Za-z_]\w{0,64}){1,8}" + BARE_END + r")"
    r"(" + BARE + r"{12,511}" + BARE_END + r"|" + BARE + r"{512}))")
# (name, pattern, whether a value is masked: the last group that matched, else the whole match)
PATTERNS = [
    ("aws-access-key-id", re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b"), True),
    ("github-token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{36,255}\b"), True),
    ("github-fine-grained-token", re.compile(r"\bgithub_pat_[A-Za-z0-9_]{22,255}\b"), True),
    ("slack-token", re.compile(r"\bxox[abposr]-[A-Za-z0-9-]{10,}\b"), True),
    ("private-key-header", re.compile(r"-----BEGIN (?:[A-Z0-9]+ )*PRIVATE KEY-----"), False),
    ("password-or-token-assignment", re.compile(ASSIGNMENT), True),
]


def mask(value):
    """The length, and the first four characters only of a value of 16 or more: a short value shows nothing of itself."""
    return "" if value is None else f"{value[:4] if len(value) >= 16 else ''}...({len(value)} chars)"


def lines_of(data):
    """The lines of a UTF-8 text file without their line breaks; None for a binary or non-UTF-8 one."""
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
root, files = inp["inputs"]["root"], inp["files"]
if not files:
    fail(f"root {root!r} matches no file here: name a folder such as src, a glob such as src/*.py, or * for the tree")
hits, total, scanned, skipped = [], 0, 0, 0
for rel in files:
    with open(rel, "rb") as f:
        lines = lines_of(f.read())
    if lines is None:
        skipped += 1
        continue
    scanned += 1
    for n, line in enumerate(lines, 1):
        for name, rx, masked in PATTERNS:  # the whole line: a cap let a key past column 4000 read as clean
            for m in rx.finditer(line):
                total += 1
                if len(hits) < HITS:
                    hits.append({"file": rel, "line": n, "pattern": name,
                                 "masked": mask(m.group(m.lastindex or 0) if masked else None)})
emit({
    "root": root, "scanned": scanned, "skipped_binary": skipped, "patterns": [p[0] for p in PATTERNS],
    "hits": hits, "omitted_hits": total - len(hits), "not_scanned": NOT_SCANNED,
})
