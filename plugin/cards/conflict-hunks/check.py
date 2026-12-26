"""conflict-hunks' checker, from a fresh regex count of each file's markers (not the generator's line scan): every marker
of each kind is a hunk's or an unpaired one's, and each hunk's lines hold the marker, label and span it says."""
import glob
import hashlib
import os
import re

from cardkit import fail, read_input

inp = read_input()
facts, pattern = inp["facts"], inp["inputs"].get("path") or "**/*"
if not isinstance(facts, dict) or not isinstance(facts.get("hunks"), list) or not isinstance(facts.get("unpaired"), list):
    fail("the hunk list isn't an object with hunks and unpaired lists")
names = sorted(p for p in glob.glob(pattern, recursive=True, include_hidden=True) if os.path.isfile(p) and ".git" not in p.split(os.sep))
texts, versions = {}, {}
conflicted = {h.get('file') for h in facts['hunks']}
for name in names:
    try:
        with open(name, encoding="utf-8", newline="") as f:
            raw = f.read()
        if name in conflicted:
            versions[name] = hashlib.sha256(os.fsencode(os.path.normpath(name)) + b"\0" + raw.encode("utf-8")).hexdigest()
        texts[name] = raw.replace("\r\n", "\n")
    except (UnicodeDecodeError, OSError):
        continue
if facts.get("scanned") != len(texts):
    fail(f"the hunks say {facts.get('scanned')} files were scanned; {pattern!r} has {len(texts)} text files")
RX = {"<<<<<<<": re.compile(r"^<{7}(?=[ \t]|$)", re.M), "|||||||": re.compile(r"^\|{7}(?=[ \t]|$)", re.M),
      "=======": re.compile(r"^={7}[ \t]*$", re.M), ">>>>>>>": re.compile(r"^>{7}(?=[ \t]|$)", re.M)}
DEFS = re.compile(r"^[ \t]*(?:async[ \t]+)?(?:def|class)[ \t]+([A-Za-z_]\w*)", re.M)

for name, text in texts.items():
    lines = text.split("\n")
    mine = [h for h in facts["hunks"] if h.get("file") == name]
    gone = [u for u in facts["unpaired"] if u.get("file") == name]
    for mk, rx in RX.items():
        have = len(rx.findall(text))
        hunks_with = sum(1 for h in mine if h.get("base")) if mk == "|||||||" else len(mine)
        un = sum(1 for u in gone if u.get("marker") == mk)
        if have != hunks_with + un:
            fail(f"{name} has {have} {mk} marker lines at column 0; its hunks and unpaired list account for {hunks_with + un}")
    for u in gone:
        ln = u.get("line")
        if not isinstance(ln, int) or not 1 <= ln <= len(lines) or not RX.get(u.get("marker"), RX["<<<<<<<"]).match(lines[ln - 1]):
            fail(f"unpaired {u.get('marker')!r} is said to be at line {ln}, which doesn't read as one in {name}")

positions = {}
for i, h in enumerate(facts["hunks"], 1):
    name = h.get("file")
    if name not in texts:
        fail(f"hunk {i} is in {name!r}, which the glob {pattern!r} doesn't match")
    text = texts[name]
    lines = text.split("\n")

    def at(k, lines=lines):
        return lines[k - 1] if isinstance(k, int) and 1 <= k <= len(lines) else ""
    if h.get("n") != i:
        fail(f"hunk {i} is numbered {h.get('n')}; the numbers must run 1 to {len(facts['hunks'])} in order")
    start, mid, end = h.get("start"), h.get("mid"), h.get("end")
    if not at(start).startswith("<" * 7) or at(start)[7:].strip() != h["ours"]["label"]:
        fail(f"hunk {i}: line {start} is {at(start)[:60]!r}, not an <<<<<<< marker labelled {h['ours']['label']!r}")
    base = h.get("base")
    stop = mid
    if base:
        bline = base["from"] - 1
        if not at(bline).startswith("|" * 7) or at(bline)[7:].strip() != base["label"]:
            fail(f"hunk {i}: line {bline} is {at(bline)[:60]!r}, not a ||||||| marker labelled {base['label']!r}")
        if base["to"] != mid - 1:
            fail(f"hunk {i}: the base span ends at {base['to']}, but the ======= line is {mid}")
        stop = bline
    if at(mid) != "=" * 7:
        fail(f"hunk {i}: line {mid} is {at(mid)[:60]!r}, not =======")
    if not at(end).startswith(">" * 7) or at(end)[7:].strip() != h["theirs"]["label"]:
        fail(f"hunk {i}: line {end} is {at(end)[:60]!r}, not a >>>>>>> marker labelled {h['theirs']['label']!r}")
    seq = [start] + ([stop] if base else []) + [mid, end]
    if any(a >= b for a, b in zip(seq, seq[1:])):
        fail(f"hunk {i}: its markers are out of order (start {start}, mid {mid}, end {end})")
    if (h["ours"]["from"], h["ours"]["to"]) != (start + 1, stop - 1):
        fail(f"hunk {i}: the ours span is {h['ours']['from']}-{h['ours']['to']}; its lines run {start + 1}-{stop - 1}")
    if (h["theirs"]["from"], h["theirs"]["to"]) != (mid + 1, end - 1):
        fail(f"hunk {i}: the theirs span is {h['theirs']['from']}-{h['theirs']['to']}; its lines run {mid + 1}-{end - 1}")
    previous, last_end = positions.get(name, (0, 0))
    if type(h.get("file_n")) is not int or h["file_n"] != previous + 1:
        fail(f"{name} needs consecutive file_n values from 1 for conflict-resolve")
    if type(start) is not int or type(end) is not int or start <= last_end:
        fail(f"{name} needs its hunks in file order without overlaps")
    positions[name] = previous + 1, end
    d = h.get("def")
    if d is not None:
        above = [m for m in DEFS.finditer(text) if m.group(1) == d and text.count("\n", 0, m.start()) + 1 < start]
        if not above:
            fail(f"hunk {i} is said to sit in def {d!r}, which the file has no such def or class above line {start}")

if facts.get("versions") != versions:
    fail("versions must identify exactly the scanned paths and bytes with paired conflicts")
