"""lock-manifest-drift's checker: the scanned and skipped counts are recounted; each pair must be a manifest and the lock in its
own folder that both exist; each drift row must name a manifest line that holds the dependency and its declared range, and
its lock must agree with the problem: 'no lock entry' means the name is not in that lock (npm's node_modules key, the
TOML name, the go.sum module), and an 'outside range' or 'below the minimum' row must show its locked version in the lock.
The range arithmetic is not repeated here, so a wrong 'outside range' verdict on a version that is in the lock would pass."""
import os
import re

from cardkit import fail, read_input

LOCK_OF = {"package.json": ("package-lock.json", "npm-shrinkwrap.json"), "pyproject.toml": ("poetry.lock",),
           "Cargo.toml": ("Cargo.lock",), "go.mod": ("go.sum",)}
ECO = {"package.json": "npm", "pyproject.toml": "python", "Cargo.toml": "cargo", "go.mod": "go"}
inp = read_input()
facts, files = inp["facts"], inp["files"]
if not isinstance(facts, dict) or not isinstance(facts.get("drift"), list):
    fail("the report isn't an object with a drift list")
texts, scanned, skipped = {}, 0, 0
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
    texts[rel] = text
if facts.get("scanned") != scanned or facts.get("skipped") != skipped:
    fail(f"the report says scanned {facts.get('scanned')} and skipped {facts.get('skipped')}; the files give "
         f"{scanned} and {skipped}")
def lock_for(m):
    """The lock that governs manifest m: the first of its ecosystem's lock names in its folder or the nearest above it."""
    folder = os.path.dirname(m)
    while True:
        for x in LOCK_OF[m.rsplit("/", 1)[-1]]:
            p = os.path.join(folder, x) if folder else x
            if p in texts:
                return p
        if not folder:
            return None
        folder = os.path.dirname(folder)


for pair in facts.get("pairs", []):
    m, lock = pair.get("manifest"), pair.get("lock")
    lf, mf = os.path.dirname(lock or ""), os.path.dirname(m or "")
    if m not in texts or lock not in texts or lock_for(m) != lock or not (lf == "" or mf == lf or mf.startswith(lf + "/")):
        fail(f"{pair!r} is not a manifest with the lock that governs it")
for row in facts["drift"]:
    m, name, line, eco = row.get("manifest"), row.get("name"), row.get("line"), row.get("ecosystem")
    base = m.rsplit("/", 1)[-1] if m else ""
    if m not in texts or ECO.get(base) != eco or not isinstance(line, int) or not 1 <= line <= len(texts[m].split("\n")):
        fail(f"{row!r} names no line of a scanned manifest of its ecosystem")
    if not re.search(r"(?i)(?<![\w.\-/])" + re.escape(name) + r"(?![\w.\-/])", texts[m].split("\n")[line - 1]):
        fail(f"{name!r} isn't on line {line} of {m}")
    lock = lock_for(m)
    if lock is None:
        fail(f"{m} has no lock beside it, so its rows can't be drift")
    lt = texts[lock]
    problem = row.get("problem")
    if problem == "no lock entry":
        if eco == "npm" and ('"node_modules/' + name + '"' in lt or re.search(r'^    "' + re.escape(name) + r'"\s*:\s*\{', lt, re.M)):
            fail(f"{name!r} has a top-level entry in {lock}")
        if eco == "cargo" and re.search(r'^name = "' + re.escape(name) + r'"', lt, re.M):
            fail(f"{name!r} is a package name in {lock}")
        if eco == "python" and any(re.sub(r"[-_.]+", "-", n).lower() == re.sub(r"[-_.]+", "-", name).lower()
                                   for n in re.findall(r'^name = "([^"]*)"', lt, re.M)):
            fail(f"{name!r} is a package name in {lock}")
        for x in lt.split("\n"):
            parts = x.split()
            if eco == "go" and len(parts) >= 2 and parts[0] == name and not parts[1].endswith("/go.mod"):
                fail(f"{name!r} has a go.sum h1 line in {lock}")
    else:
        for v in (row.get("locked") or "").split(", "):
            if not v or v not in lt:
                fail(f"locked version {v!r} of {name!r} isn't in {lock}")
