"""lock-versions-of's checker: each record must sit on the line it names, that line must hold the version, and the record's
context must name the package: the npm key above it, the yarn header above it, the TOML [[package]] block it is in, the
go.sum module on its line, or the Gemfile.lock spec on its line. For go.sum and Gemfile.lock every matching line is
recounted, so a missed record fails there; for the other formats a record the report missed would pass here."""
import os
import re

from cardkit import fail, read_input

KINDS = {"package-lock.json": "npm", "npm-shrinkwrap.json": "npm", "yarn.lock": "yarn", "poetry.lock": "poetry",
         "Cargo.lock": "cargo", "go.sum": "go", "Gemfile.lock": "gem"}
inp = read_input()
facts, lock, name, files = inp["facts"], inp["inputs"]["lock"], inp["inputs"]["name"], inp["files"]
if not isinstance(facts, dict) or not isinstance(facts.get("versions"), list):
    fail("the report isn't an object with a versions list")
kind = KINDS.get(os.path.basename(lock))
with open(files[0], "rb") as fh:
    lines = [x[:-1] if x.endswith("\r") else x for x in fh.read().decode("utf-8").split("\n")]
if facts.get("kind") != kind:
    fail(f"the report says kind {facts.get('kind')!r}; {lock} is {kind!r}")


def same_name(a, b):
    if kind == "poetry":
        return re.sub(r"[-_.]+", "-", a).lower() == re.sub(r"[-_.]+", "-", b).lower()
    return a == b


def toml_block_name(i):
    """The name of the [[package]] block that line i (1-based) is in, or None."""
    for j in range(i - 1, -1, -1):
        if lines[j] == "[[package]]":
            for k in range(j + 1, i):
                m = re.match(r'^name = "([^"]*)"\s*$', lines[k])
                if m:
                    return m.group(1)
            return None
    return None


def yarn_header_names(i):
    """The package names of the yarn entry header above line i (1-based)."""
    for j in range(i - 1, -1, -1):
        t = lines[j]
        if t and t[0] not in " #" and t.endswith(":"):
            names = []
            for d in t[:-1].split(","):
                d = d.strip().strip('"')
                at = d.find("@", 1)
                names.append(d[:at] if at > 0 else d)
            return names
    return []


for row in facts["versions"]:
    ver, line = row.get("version"), row.get("line")
    if not isinstance(line, int) or not 1 <= line <= len(lines) or ver not in lines[line - 1]:
        fail(f"{row!r}: line {line} doesn't hold the version {ver!r}")
    if kind == "go":
        if lines[line - 1].split()[0] != name:
            fail(f"line {line} is not a go.sum line of {name!r}")
    elif kind == "gem":
        if not re.match(r"^    " + re.escape(name) + r" \(", lines[line - 1]):
            fail(f"line {line} is not a Gemfile.lock spec of {name!r}")
    elif kind == "npm":
        if not any(re.match(r'^\s*"(?:[^"\n]*node_modules/)?' + re.escape(name) + r'"\s*:\s*\{', lines[j])
                   for j in range(max(0, line - 400), line)):
            fail(f"line {line} has no {name!r} entry above it")
    elif kind == "yarn":
        if not any(same_name(n, name) for n in yarn_header_names(line)):
            fail(f"line {line} has no {name!r} entry header above it")
    else:
        block = toml_block_name(line)
        if block is None or not same_name(block, name):
            fail(f"line {line} is not in a [[package]] block named {name!r}")

if kind == "go":
    want = sum(1 for t in lines if t.split() and len(t.split()) >= 2 and t.split()[0] == name)
    if want != facts.get("records"):
        fail(f"the lock holds {want} go.sum lines for {name!r}, the report says {facts.get('records')}")
if kind == "gem":
    want = sum(1 for t in lines if re.match(r"^    " + re.escape(name) + r" \(([^)]+)\)\s*$", t))
    if want != facts.get("records"):
        fail(f"the lock holds {want} specs for {name!r}, the report says {facts.get('records')}")
