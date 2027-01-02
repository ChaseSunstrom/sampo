"""lock-versions-of: every version of one named package that a lockfile records, each with the line that records it and the
kind of record it sits in. package-lock.json and npm-shrinkwrap.json: each node_modules entry of that name, nested ones
too (v1's dependencies tree included); yarn.lock: classic and berry entries; poetry.lock: names compared as PEP 503 names;
Cargo.lock: [[package]] blocks; go.sum: each h1 and go.mod line; Gemfile.lock: each resolved spec. A name the lock does not
hold gives an empty list."""
import os
import re

from cardkit import emit, fail, read_input

ROWS = 200  # records the facts keep (the rest are counted in omitted)
KINDS = {"package-lock.json": "npm", "npm-shrinkwrap.json": "npm", "yarn.lock": "yarn", "poetry.lock": "poetry",
         "Cargo.lock": "cargo", "go.sum": "go", "Gemfile.lock": "gem"}


def indent(s):
    return len(s) - len(s.lstrip(" "))


def npm(lines, name):
    key = re.compile(r'^(\s*)"((?:[^"\n]*node_modules/)?' + re.escape(name) + r')"\s*:\s*\{')
    out = []
    for i, line in enumerate(lines):
        m = key.match(line)
        if not m:
            continue
        ind = len(m.group(1))
        for j in range(i + 1, len(lines)):
            t = lines[j]
            if t.strip() and indent(t) <= ind:
                break  # the entry's closing brace
            vm = re.match(r'^(\s*)"version"\s*:\s*"([^"]+)"', t)
            if vm and len(vm.group(1)) == ind + 2:
                out.append({"version": vm.group(2), "line": j + 1, "record": m.group(2)})
                break
    return out


def yarn(lines, name):
    out = []
    for i, line in enumerate(lines):
        head = line.rstrip()
        if not head or head[0] in " #" or not head.endswith(":"):
            continue
        names = []
        for d in head[:-1].split(","):
            d = d.strip().strip('"')
            at = d.find("@", 1)
            names.append(d[:at] if at > 0 else d)
        if name not in names:
            continue
        for j in range(i + 1, len(lines)):
            t = lines[j]
            if t and not t.startswith(" "):
                break  # the next entry
            vm = re.match(r'^\s+version:?\s+"?([^"\s]+)"?\s*$', t)
            if vm:
                out.append({"version": vm.group(1), "line": j + 1, "record": head[:-1].strip('"')})
                break
    return out


def toml_packages(lines, name, same):
    """Each [[package]] block of a TOML lock: its name and version, read at the start of the line only (a dependency
    list's quoted names are indented, so they are not read as a package's name)."""
    out, cur = [], None

    def flush():
        if cur and cur.get("name") is not None and same(cur["name"]) and cur.get("version") is not None:
            out.append({"version": cur["version"], "line": cur["line"], "record": "package"})

    for i, line in enumerate(lines, 1):
        if line == "[[package]]":
            flush()
            cur = {}
            continue
        if cur is None:
            continue
        nm = re.match(r'^name = "([^"]*)"\s*$', line)
        if nm:
            cur["name"] = nm.group(1)
        vm = re.match(r'^version = "([^"]*)"\s*$', line)
        if vm:
            cur["version"], cur["line"] = vm.group(1), i
    flush()
    return out


def gosum(lines, name):
    out = []
    for i, line in enumerate(lines, 1):
        parts = line.split()
        if len(parts) >= 2 and parts[0] == name:
            if parts[1].endswith("/go.mod"):
                out.append({"version": parts[1][:-len("/go.mod")], "line": i, "record": "go.mod"})
            else:
                out.append({"version": parts[1], "line": i, "record": "h1"})
    return out


def gem(lines, name):
    pat = re.compile(r"^    " + re.escape(name) + r" \(([^)]+)\)\s*$")
    out = []
    for i, line in enumerate(lines, 1):
        m = pat.match(line)
        if m:
            out.append({"version": m.group(1), "line": i, "record": "spec"})
    return out


def pep503(s):
    return re.sub(r"[-_.]+", "-", s).lower()


inp = read_input()
lock, name, files = inp["inputs"]["lock"], inp["inputs"]["name"], inp["files"]
if not files:
    fail(f"{lock} matches no file here: name a lockfile in the worktree")
kind = KINDS.get(os.path.basename(lock))
if kind is None:
    fail(f"{lock} isn't a lockfile this reads: package-lock.json, npm-shrinkwrap.json, yarn.lock, poetry.lock, "
         "Cargo.lock, go.sum or Gemfile.lock")
with open(files[0], "rb") as fh:
    data = fh.read()
try:
    text = data.decode("utf-8")
except UnicodeDecodeError:
    fail(f"{lock} isn't UTF-8 text")
lines = [x[:-1] if x.endswith("\r") else x for x in text.split("\n")]
if kind == "npm":
    out = npm(lines, name)
elif kind == "yarn":
    out = yarn(lines, name)
elif kind == "poetry":
    out = toml_packages(lines, name, lambda n: pep503(n) == pep503(name))
elif kind == "cargo":
    out = toml_packages(lines, name, lambda n: n == name)
elif kind == "go":
    out = gosum(lines, name)
else:
    out = gem(lines, name)
emit({"lock": lock, "kind": kind, "name": name, "versions": out[:ROWS], "records": len(out),
      "distinct": len({r["version"] for r in out}), "omitted": max(0, len(out) - ROWS)})
