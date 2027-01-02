"""unused-symbols's checker: the scanned and skipped counts are recounted; every listed row must sit on a line of its file that
opens that name at column 0 (or in a JS export list), and each listed name must occur in the scope only on its own
definition lines. A definition it failed to list would pass here: the scope is not re-searched for missed names."""
import os
import re
from collections import Counter

from cardkit import fail, read_input

WORD = re.compile(r"[A-Za-z_$][\w$]*")
LANG = {".py": "py", ".js": "js", ".jsx": "js", ".mjs": "js", ".cjs": "js", ".ts": "js", ".tsx": "js",
        ".go": "go", ".rs": "rust", ".java": "java", ".rb": "ruby", ".php": "php"}
inp = read_input()
facts, files = inp["facts"], inp["files"]
if not isinstance(facts, dict) or not isinstance(facts.get("unused"), list):
    fail("the report isn't an object with an unused list")
texts, total, scanned, skipped = {}, Counter(), 0, 0
for rel in files:
    with open(rel, "rb") as fh:
        data = fh.read()
    try:
        text = None if b"\x00" in data else data.decode("utf-8")
    except UnicodeDecodeError:
        text = None
    if text is None:
        skipped += 1
        continue
    scanned += 1
    lines = [x[:-1] if x.endswith("\r") else x for x in text.split("\n")]
    texts[rel] = lines
    for x in lines:
        total.update(WORD.findall(x))
if facts.get("scanned") != scanned or facts.get("skipped") != skipped:
    fail(f"the report says scanned {facts.get('scanned')} and skipped {facts.get('skipped')}; the files give "
         f"{scanned} and {skipped}")
own = Counter()
for row in facts["unused"]:
    rel, ln, name = row.get("file"), row.get("line"), row.get("name")
    if rel not in texts or not isinstance(ln, int) or not 1 <= ln <= len(texts[rel]):
        fail(f"row {row!r} names no line of a scanned file")
    line = texts[rel][ln - 1]
    lang = LANG.get(os.path.splitext(rel)[1].lower())
    if not re.search(r"(?<![\w$])" + re.escape(name) + r"(?![\w$])", line):
        fail(f"{name!r} isn't on line {ln} of {rel}")
    if lang in ("py", "go", "rust", "java", "ruby", "php") and re.match(r"\s", line):
        fail(f"{name!r} at line {ln} of {rel} is indented: only column-0 definitions are listed")
    own[name] += WORD.findall(line).count(name)
for row in facts["unused"]:
    name = row.get("name")
    if total[name] != own[name]:
        fail(f"{name!r} occurs {total[name]} times in the scope but {own[name]} of them are its listed definitions: "
             "it is used")
if len(facts["unused"]) > 300 or facts.get("omitted", 0) < 0:
    fail("the report keeps more rows than its 300-row bound")
