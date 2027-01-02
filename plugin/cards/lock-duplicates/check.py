"""lock-duplicates's checker: the Cargo.lock is parsed again here, the duplicated names and their dependents are worked out
from it, and the report must equal that answer (the package count, the duplicated count, and each name's versions with
their lines and dependents, the first ROWS names in full)."""
import re

from cardkit import fail, read_input

ROWS, USERS = 100, 20
inp = read_input()
facts, files = inp["facts"], inp["files"]
if not isinstance(facts, dict) or not isinstance(facts.get("names"), list):
    fail("the report isn't an object with a names list")
with open(files[0], "rb") as fh:
    text = fh.read().decode("utf-8")
lines = [x[:-1] if x.endswith("\r") else x for x in text.split("\n")]


def dep(t):
    parts = t.split(" ")
    return (parts[0], parts[1] if len(parts) > 1 and parts[1][:1].isdigit() else None)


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
        else:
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
    m = re.match(r'^name = "([^"]*)"\s*$', line)
    if m:
        cur["name"] = m.group(1)
    m = re.match(r'^version = "([^"]*)"\s*$', line)
    if m:
        cur["version"], cur["line"] = m.group(1), i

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
                continue
            dv = next(iter(by_name[dn]))
        users.setdefault((dn, dv), {})[f"{p['name']} {p['version']}"] = True
want = []
for name in sorted(n for n, vs in by_name.items() if len(vs) > 1):
    vers = []
    for ver, line in sorted(by_name[name].items(), key=lambda kv: kv[1]):
        who = list(users.get((name, ver), {}))
        vers.append({"version": ver, "line": line, "used_by": who[:USERS], "used_by_count": len(who)})
    want.append({"name": name, "versions": vers})
if facts.get("packages") != len(pkgs) or facts.get("duplicated") != len(want):
    fail(f"the report says {facts.get('packages')} packages and {facts.get('duplicated')} duplicated; the lock gives "
         f"{len(pkgs)} and {len(want)}")
if facts["names"] != want[:ROWS]:
    got = {x.get("name") for x in facts["names"]}
    missing = sorted(x["name"] for x in want[:ROWS] if x["name"] not in got)
    fail(f"the names differ from the lock: missing {missing[:5]}, or a version, line or dependent differs")
