"""lock-duplicates: the packages a Cargo.lock records at more than one version, each version with the line that records it and
the packages that depend on it. Cargo writes a dependency with its version only when the name is ambiguous, so a bare name
in a dependency list is the one version of that name; a dependency with a version is that version. Only Cargo.lock is
read: the other lock formats do not say which version each dependent takes."""
import os
import re

from cardkit import emit, fail, read_input

ROWS = 100  # names the facts keep (the rest are counted in omitted)
USERS = 20  # dependents a version's row keeps (the rest are counted in used_by_count)


def parse(lines):
    """[{name, version, line, deps: [(name, version or None)]}] for each [[package]] block of a Cargo.lock."""
    pkgs, cur, in_deps = [], None, False
    for i, line in enumerate(lines, 1):
        if line == "[[package]]":
            cur, in_deps = {"name": None, "version": None, "line": None, "deps": []}, False
            pkgs.append(cur)
            continue
        if cur is None:
            continue
        if in_deps:
            if line.startswith("]"):
                in_deps = False
                continue
            m = re.match(r'^\s*"([^"]+)",?\s*$', line)
            if m:
                cur["deps"].append(dep(m.group(1)))
            continue
        if line.startswith("dependencies = ["):
            if line.rstrip().endswith("]"):
                cur["deps"] += [dep(x) for x in re.findall(r'"([^"]+)"', line)]
            else:
                in_deps = True
            continue
        nm = re.match(r'^name = "([^"]*)"\s*$', line)
        if nm:
            cur["name"] = nm.group(1)
        vm = re.match(r'^version = "([^"]*)"\s*$', line)
        if vm:
            cur["version"], cur["line"] = vm.group(1), i
    return pkgs


def dep(text):
    """A dependency entry: 'name', or 'name version' or 'name version (source)' when the name is ambiguous."""
    parts = text.split(" ")
    ver = parts[1] if len(parts) > 1 and parts[1][:1].isdigit() else None
    return (parts[0], ver)


def analyse(pkgs):
    """(duplicated names, each as {name, versions: [{version, line, used_by, used_by_count}]}, in name order)."""
    by_name = {}
    for p in pkgs:
        if p["name"] and p["version"]:
            by_name.setdefault(p["name"], {}).setdefault(p["version"], p["line"])
    users = {}
    for p in pkgs:
        if not (p["name"] and p["version"]):
            continue
        for dn, dv in p["deps"]:
            if dn not in by_name:
                continue
            if dv is None:
                if len(by_name[dn]) != 1:
                    continue  # ambiguous: Cargo writes the version, so a bare name is the only version
                dv = next(iter(by_name[dn]))
            users.setdefault((dn, dv), {})[f"{p['name']} {p['version']}"] = True
    names = []
    for name in sorted(n for n, vs in by_name.items() if len(vs) > 1):
        versions = []
        for ver, line in sorted(by_name[name].items(), key=lambda kv: kv[1]):
            who = list(users.get((name, ver), {}))
            versions.append({"version": ver, "line": line, "used_by": who[:USERS], "used_by_count": len(who)})
        names.append({"name": name, "versions": versions})
    return names


inp = read_input()
lock, files = inp["inputs"]["lock"], inp["files"]
if not files:
    fail(f"{lock} matches no file here: name a Cargo.lock in the worktree")
if os.path.basename(lock) != "Cargo.lock":
    fail(f"lock-duplicates reads Cargo.lock; {lock} isn't one")
with open(files[0], "rb") as fh:
    data = fh.read()
try:
    text = data.decode("utf-8")
except UnicodeDecodeError:
    fail(f"{lock} isn't UTF-8 text")
lines = [x[:-1] if x.endswith("\r") else x for x in text.split("\n")]
pkgs = parse(lines)
names = analyse(pkgs)
emit({"lock": lock, "kind": "cargo", "packages": len(pkgs), "duplicated": len(names), "names": names[:ROWS],
      "omitted": max(0, len(names) - ROWS)})
