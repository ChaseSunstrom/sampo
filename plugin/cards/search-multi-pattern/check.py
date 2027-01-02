"""search-multi-pattern's checker: each count, first hit and file row is recounted here from the scanned files."""
import json
import re
import signal

from cardkit import fail, read_input

TIME_S, BY_FILE, TEXT = 3, 30, 200  # the same bounds as gen.py


class Slow(Exception):
    pass


def _alarm(signum, frame):
    raise Slow()


signal.signal(signal.SIGALRM, _alarm)


def lines_of(data):
    """Lines by the same rule as gen.py: split on LF, one CR before each LF dropped, binary files set aside."""
    if b"\x00" in data:
        return None
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        return None
    out = [x[:-1] if x.endswith("\r") else x for x in text.split("\n")]
    if out[-1] == "":
        out.pop()
    return out


inp = read_input()
facts, pats, files = inp["facts"], inp["inputs"]["patterns"], inp["files"]
if not isinstance(facts, dict) or not isinstance(facts.get("patterns"), list) or len(facts["patterns"]) != len(pats):
    fail("the report isn't an object with one entry for each pattern")
rxs = [re.compile(p) for p in pats]
per = [{"lines": 0, "by_file": [], "first": None} for _ in pats]
searched = skipped = 0
for rel in files:
    with open(rel, "rb") as f:
        lines = lines_of(f.read())
    if lines is None:
        skipped += 1
        continue
    searched += 1
    for rx, st in zip(rxs, per):
        signal.setitimer(signal.ITIMER_REAL, TIME_S)
        try:
            hits = [n for n, line in enumerate(lines, 1) if rx.search(line)]
        except Slow:
            fail(f"pattern {rx.pattern!r} ran past {TIME_S} s on {rel}")
        finally:
            signal.setitimer(signal.ITIMER_REAL, 0)
        if hits:
            st["lines"] += len(hits)
            st["by_file"].append({"file": rel, "lines": len(hits), "line": hits[0]})
            if st["first"] is None:
                st["first"] = {"file": rel, "line": hits[0], "text": lines[hits[0] - 1][:TEXT]}

if facts.get("path") != inp["inputs"].get("path", "**/*") or facts.get("searched") != searched \
        or facts.get("skipped_binary") != skipped:
    fail(f"the report says searched {facts.get('searched')} and skipped {facts.get('skipped_binary')}; "
         f"the scanned files give {searched} and {skipped}")
for p, st, got in zip(pats, per, facts["patterns"]):
    want = {"pattern": p, "lines": st["lines"], "files": len(st["by_file"]), "first": st["first"],
            "by_file": st["by_file"][:BY_FILE], "omitted_files": max(0, len(st["by_file"]) - BY_FILE)}
    if got != want:
        bad = sorted(k for k in set(want) | set(got) if got.get(k) != want.get(k))
        fail(f"pattern {p!r}: {', '.join(bad)} differ; the files give {json.dumps(want)[:300]}")
