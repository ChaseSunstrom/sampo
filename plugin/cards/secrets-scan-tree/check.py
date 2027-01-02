"""secrets-scan-tree's checker: every hit is found again from the scanned files' lines, and no value is kept whole."""
import re

from cardkit import fail, read_input

HITS = 100  # the same bound as gen.py
NOT_A_VALUE = (r"(?!\$\{|\$\(|\{\{|<|\$(?-i:[A-Z_][A-Z0-9_]*)(?![^\s\"'`,;)])"
               r"|[A-Za-z][A-Za-z0-9+.-]{0,32}://[^\s\"'`@]{0,512}(?:[\"'`\s]|$))")
QUOTED = r"[^\s\"'`\x00-\x1f\x7f]"
BARE = r"[^\s\"'`()\[\]{}<>,;\x00-\x1f\x7f]"
BARE_END = r"(?=[\s\"'`,;)\]}]|$)"
ASSIGNMENT = (
    r"(?i)[A-Za-z0-9_-]{0,64}?(?:password|passwd|pwd|secret|token|api[_-]?key|access[_-]?key)"
    r"(?:[_-][A-Za-z0-9]{0,32})?[\"']?\s*[:=]\s*"
    r"(?:([\"'`])" + NOT_A_VALUE +
    r"(" + QUOTED + r"{12,511}(?=[\"'`\s]|$)|" + QUOTED + r"{8,11}(?=[\"'`]|$)|" + QUOTED + r"{512})"
    r"|" + NOT_A_VALUE + r"(?![A-Za-z_]\w{0,64}(?:\.[A-Za-z_]\w{0,64}){1,8}" + BARE_END + r")"
    r"(" + BARE + r"{12,511}" + BARE_END + r"|" + BARE + r"{512}))")
PATTERNS = [
    ("aws-access-key-id", r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b", True),
    ("github-token", r"\bgh[pousr]_[A-Za-z0-9]{36,255}\b", True),
    ("github-fine-grained-token", r"\bgithub_pat_[A-Za-z0-9_]{22,255}\b", True),
    ("slack-token", r"\bxox[abposr]-[A-Za-z0-9-]{10,}\b", True),
    ("private-key-header", r"-----BEGIN (?:[A-Z0-9]+ )*PRIVATE KEY-----", False),
    ("password-or-token-assignment", ASSIGNMENT, True),
]


def lines_of(data):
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
facts, root, files = inp["facts"], inp["inputs"]["root"], inp["files"]
hits, total, scanned, skipped = [], 0, 0, 0
for rel in files:
    with open(rel, "rb") as f:
        lines = lines_of(f.read())
    if lines is None:
        skipped += 1
        continue
    scanned += 1
    for n, line in enumerate(lines, 1):
        for name, pat, masked in PATTERNS:
            for m in re.finditer(pat, line):
                total += 1
                value = m.group(m.lastindex or 0) if masked else None
                if len(hits) < HITS:
                    shown = "" if value is None else \
                        f"{value[:4] if len(value) >= 16 else ''}...({len(value)} chars)"
                    hits.append({"file": rel, "line": n, "pattern": name, "masked": shown})
if not isinstance(facts, dict):
    fail("the report isn't an object")
want = {"root": root, "scanned": scanned, "skipped_binary": skipped, "patterns": [p[0] for p in PATTERNS],
        "hits": hits, "omitted_hits": total - len(hits)}
bad = sorted(k for k in want if facts.get(k) != want[k])
if bad:
    fail(f"the report differs from the scanned files in {', '.join(bad)}; the files give "
         f"{str({k: want[k] for k in bad})[:400]}")
