"""lock-manifest-drift: the dependencies a manifest declares that its lock does not satisfy. A pair is a manifest and the lock
in the same folder: package.json with package-lock.json (or npm-shrinkwrap.json), pyproject.toml with poetry.lock, Cargo.toml
with Cargo.lock, go.mod with go.sum. Problems: no lock entry for the name, or no locked version inside the declared range
(npm and Cargo semver ranges, Cargo's bare version a caret; PEP 440 specifiers and poetry's ^ and ~; Go's require is a
minimum that some h1 line of go.sum must meet). A dependency that is a git, path, url, tag or prerelease is not judged and
is counted under not_judged. A manifest with no lock beside it is listed under without_lock."""
import json
import os
import re
import tomllib

from cardkit import emit, fail, read_input

ROWS = 300  # drift rows the facts keep (the rest are counted in omitted)
MANIFEST = {"package.json": "npm", "pyproject.toml": "python", "Cargo.toml": "cargo", "go.mod": "go"}
LOCK_OF = {"npm": ("package-lock.json", "npm-shrinkwrap.json"), "python": ("poetry.lock",), "cargo": ("Cargo.lock",),
           "go": ("go.sum",)}


def parse_version(s):
    """A release version as a tuple of three ints (a leading v or = and build metadata go), or None for a prerelease,
    a tag or anything not numeric."""
    s = re.sub(r"^[v=]", "", s.strip()).split("+")[0]
    if not re.fullmatch(r"\d+(\.\d+){0,2}", s):
        return None
    nums = [int(x) for x in s.split(".")]
    return tuple(nums + [0] * (3 - len(nums)))


def bump(t, k):
    t = list(t)
    t[k] += 1
    for j in range(k + 1, 3):
        t[j] = 0
    return tuple(t)


def semver_groups(spec, bare_caret):
    """The OR-groups of AND-constraints an npm or Cargo range means: each constraint is (op, tuple), op one of eq ge gt lt
    le. A bare version is a caret in Cargo and exact-or-wildcard in npm. None when the text is not such a range."""
    groups = []
    for alt in spec.split("||"):
        cons = []
        for tok in re.split(r"[\s,]+", alt.strip()):
            if tok in ("", "*", "x", "X"):
                continue
            m = re.fullmatch(r"(\^|~>?|>=|<=|>|<|=)?\s*v?(\d+|[xX*])(?:\.(\d+|[xX*]))?(?:\.(\d+|[xX*]))?", tok)
            if not m:
                return None
            op = (m.group(1) or "").replace("~>", "~")
            nums = []
            for x in m.group(2, 3, 4):
                if x is None or x in "xX*":
                    break
                nums.append(int(x))
            n = len(nums)
            if n == 0:
                continue  # x or * in the major place: any version
            t = tuple(nums + [0] * (3 - n))
            if op == "" and bare_caret:
                op = "^"
            if op in ("", "="):
                if n == 3:
                    cons.append(("eq", t))
                else:
                    cons += [("ge", t), ("lt", bump(t, n - 1))]
            elif op == "^":
                k = next((i for i in range(n) if nums[i] != 0), n - 1)
                cons += [("ge", t), ("lt", bump(t, k))]
            elif op == "~":
                cons += [("ge", t), ("lt", bump(t, min(1, n - 1)))]
            elif op == ">=":
                cons.append(("ge", t))
            elif op == ">":
                cons.append(("gt", t))
            elif op == "<":
                cons.append(("lt", t))
            elif op == "<=":
                cons.append(("le", t) if n == 3 else ("lt", bump(t, n - 1)))
        groups.append(cons)
    return groups


def semver_ok(v, groups):
    ops = {"eq": lambda a, b: a == b, "ge": lambda a, b: a >= b, "gt": lambda a, b: a > b,
           "lt": lambda a, b: a < b, "le": lambda a, b: a <= b}
    return any(all(ops[op](v, t) for op, t in cons) for cons in groups)


def pep_groups(spec):
    """PEP 440 clauses joined by commas (one AND group): (op, release numbers) with prefix and notprefix for a wildcard.
    None when a clause is not one of these."""
    cons = []
    for tok in spec.split(","):
        tok = tok.strip()
        if not tok:
            continue
        m = re.fullmatch(r"(~=|==|!=|>=|<=|>|<)\s*(\d+(?:\.\d+)*)(\.\*)?", tok)
        if not m:
            return None
        nums = tuple(int(x) for x in m.group(2).split("."))
        op, wild = m.group(1), bool(m.group(3))
        if op == "==" and wild:
            cons.append(("prefix", nums))
        elif op == "!=" and wild:
            cons.append(("notprefix", nums))
        elif op == "~=":
            cons += [(">=", nums), ("prefix", nums[:-1])]
        else:
            cons.append((op, nums))
    return cons


def pep_ok(v, cons):
    def pad(a, n):
        return a + (0,) * (n - len(a))
    for op, t in cons:
        n = max(len(v), len(t))
        a, b = pad(v, n), pad(t, n)
        if op == "prefix":
            ok = v[:len(t)] == t
        elif op == "notprefix":
            ok = v[:len(t)] != t
        else:
            ok = {"==": a == b, ">=": a >= b, ">": a > b, "<": a < b, "<=": a <= b}[op]
        if not ok:
            return False
    return True


def pep_release(s):
    return tuple(int(x) for x in s.split(".")) if re.fullmatch(r"\d+(\.\d+)*", s) else None


def pep503(s):
    return re.sub(r"[-_.]+", "-", s).lower()


def find_line(text, name):
    pat = re.compile(r"(?i)(?<![\w.\-/])" + re.escape(name) + r"(?![\w.\-/])")
    for i, line in enumerate(text.split("\n"), 1):
        if pat.search(line):
            return i
    return 1


def read_npm(text):
    doc = json.loads(text)
    out = []
    for k in ("dependencies", "devDependencies", "optionalDependencies"):
        for name, spec in (doc.get(k) or {}).items():
            out.append({"row": name, "key": name, "spec": spec, "engine": "semver", "why": None})
    for d in out:
        spec = str(d["spec"]).strip() or "*"
        d["spec"] = spec
        if re.match(r"^(file:|link:|workspace:|git|https?:|github:|npm:|[\w.-]+/[\w.-]+$)", spec):
            d["why"] = "not a semver range"
        else:
            d["groups"] = semver_groups(spec, bare_caret=False)
            if d["groups"] is None:
                d["why"] = "not a semver range"
    return out


def read_pyproject(text):
    doc = tomllib.loads(text)
    out = []
    for x in doc.get("project", {}).get("dependencies", []):
        m = re.match(r"^\s*([A-Za-z0-9][A-Za-z0-9._-]*)\s*(?:\[[^\]]*\])?\s*(.*)$", x)
        if m:
            rest = m.group(2).split(";")[0].strip().strip("()").strip()
            out.append({"row": m.group(1), "key": pep503(m.group(1)), "spec": rest or "*", "engine": "pep"})
    poetry = doc.get("tool", {}).get("poetry", {}).get("dependencies", {})
    for name, v in poetry.items():
        if name.lower() == "python":
            continue
        if isinstance(v, dict):
            v = v.get("version")
            if v is None:
                out.append({"row": name, "key": pep503(name), "spec": None, "engine": "pep", "why": "no version"})
                continue
        out.append({"row": name, "key": pep503(name), "spec": str(v).strip(), "engine": "poetry"})
    for d in out:
        if d.get("why"):
            continue
        spec = d["spec"]
        if "@" in spec or "://" in spec:
            d["why"] = "url dependency"
        elif d["engine"] == "poetry" and (spec.startswith(("^", "~")) and not spec.startswith("~=")):
            d["engine"], d["groups"] = "semver", semver_groups(spec, bare_caret=True)
            if d["groups"] is None:
                d["why"] = "not a version range"
        elif spec == "*":
            d["engine"], d["cons"] = "pep", []
        else:
            if d["engine"] == "poetry" and re.fullmatch(r"\d[\w.*]*", spec):
                spec = "==" + spec
            d["cons"] = pep_groups(spec)
            if d["cons"] is None:
                d["why"] = "not a PEP 440 specifier"
    return out


def read_cargo(text):
    doc = tomllib.loads(text)
    out = []
    tables = [doc.get(k, {}) for k in ("dependencies", "dev-dependencies", "build-dependencies")]
    for t in doc.get("target", {}).values():
        tables += [t.get(k, {}) for k in ("dependencies", "dev-dependencies", "build-dependencies")]
    for table in tables:
        for name, v in table.items():
            if isinstance(v, dict):
                if "version" not in v:
                    out.append({"row": name, "key": v.get("package", name), "spec": None, "why": "no version"})
                    continue
                out.append({"row": name, "key": v.get("package", name), "spec": str(v["version"])})
            else:
                out.append({"row": name, "key": v.get("package", name) if isinstance(v, dict) else name,
                            "spec": str(v)})
    for d in out:
        if d.get("why"):
            continue
        d["engine"] = "semver"
        d["groups"] = semver_groups(d["spec"].strip() or "*", bare_caret=True)
        if d["groups"] is None:
            d["why"] = "not a version range"
    return out


def read_gomod(text):
    out, block = [], False
    for i, line in enumerate(text.split("\n"), 1):
        s = line.split("//", 1)[0].strip()
        if s == "require (":
            block = True
            continue
        if block and s == ")":
            block = False
            continue
        body = s[len("require "):] if s.startswith("require ") else (s if block else "")
        parts = body.split()
        if len(parts) >= 2:
            out.append({"row": parts[0], "key": parts[0], "spec": parts[1], "engine": "min", "line": i,
                        "why": None if parse_version(parts[1]) else "a prerelease minimum"})
    return out


def lock_npm(text):
    doc = json.loads(text)
    out = {}
    if isinstance(doc.get("packages"), dict):
        for k, v in doc["packages"].items():
            if k.startswith("node_modules/") and k.count("node_modules/") == 1 and isinstance(v, dict) and v.get("version"):
                out.setdefault(k[len("node_modules/"):], []).append(v["version"])
    elif isinstance(doc.get("dependencies"), dict):
        for k, v in doc["dependencies"].items():
            if isinstance(v, dict) and v.get("version"):
                out.setdefault(k, []).append(v["version"])
    return out


def lock_toml(text, key):
    out = {}
    for p in tomllib.loads(text).get("package", []):
        out.setdefault(key(p["name"]), []).append(p["version"])
    return out


def lock_gosum(text):
    out = {}
    for line in text.split("\n"):
        parts = line.split()
        if len(parts) >= 2 and not parts[1].endswith("/go.mod"):
            out.setdefault(parts[0], []).append(parts[1])
    return out


READ = {"npm": read_npm, "python": read_pyproject, "cargo": read_cargo, "go": read_gomod}
inp = read_input()
root, files = inp["inputs"]["root"], inp["files"]
if not files:
    fail(f"root {root!r} matches no file here: name a folder such as services/api, or * for the whole tree")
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
lock_at = {}
for rel in texts:
    base, folder = rel.rsplit("/", 1)[-1], os.path.dirname(rel)
    for eco, names in LOCK_OF.items():
        if base in names:
            lock_at[(folder, eco)] = rel

def lock_for(rel, eco):
    """The lock that governs a manifest: the one in its folder, or in the nearest folder above it (a workspace's lock)."""
    folder = os.path.dirname(rel)
    while True:
        if (folder, eco) in lock_at:
            return lock_at[(folder, eco)]
        if not folder:
            return None
        folder = os.path.dirname(folder)


pairs, without_lock, unreadable = [], [], []
checked, ok, not_judged, drift = 0, 0, {}, []
for rel in sorted(texts):
    eco = MANIFEST.get(rel.rsplit("/", 1)[-1])
    if eco is None:
        continue
    lock = lock_for(rel, eco)
    if lock is None:
        without_lock.append(rel)
        continue
    try:
        deps = READ[eco](texts[rel])
    except (ValueError, tomllib.TOMLDecodeError):
        unreadable.append(rel)
        continue
    try:
        if eco == "npm":
            locked = lock_npm(texts[lock])
        elif eco == "python":
            locked = lock_toml(texts[lock], pep503)
        elif eco == "cargo":
            locked = lock_toml(texts[lock], lambda n: n)
        else:
            locked = lock_gosum(texts[lock])
    except (ValueError, tomllib.TOMLDecodeError):
        unreadable.append(lock)
        continue
    pairs.append({"manifest": rel, "lock": lock})
    for d in deps:
        if d.get("why"):
            not_judged[d["why"]] = not_judged.get(d["why"], 0) + 1
            continue
        versions = locked.get(d["key"], [])
        checked += 1
        row = {"ecosystem": eco, "manifest": rel, "line": find_line(texts[rel], d["row"]), "name": d["row"],
               "declared": d["spec"], "locked": ", ".join(versions) or None}
        if not versions:
            drift.append(dict(row, problem="no lock entry"))
            continue
        if d["engine"] == "min":
            vs = [v for v in (parse_version(x) for x in versions) if v is not None]
            if not vs:
                not_judged["a prerelease locked version"] = not_judged.get("a prerelease locked version", 0) + 1
                checked -= 1
            elif any(v >= parse_version(d["spec"]) for v in vs):
                ok += 1
            else:
                drift.append(dict(row, problem="locked version below the go.mod minimum"))
            continue
        if d["engine"] == "semver":
            vs = [v for v in (parse_version(x) for x in versions) if v is not None]
            inside = any(semver_ok(v, d["groups"]) for v in vs)
        else:
            vs = [v for v in (pep_release(x) for x in versions) if v is not None]
            if not vs:
                not_judged["a prerelease locked version"] = not_judged.get("a prerelease locked version", 0) + 1
                checked -= 1
                continue
            inside = any(pep_ok(v, d["cons"]) for v in vs)
        if inside:
            ok += 1
        else:
            drift.append(dict(row, problem="locked version outside range"))

emit({"root": root, "scanned": scanned, "skipped": skipped, "pairs": pairs, "without_lock": without_lock,
      "unreadable": unreadable, "checked": checked, "ok": ok, "not_judged": not_judged, "drift": drift[:ROWS],
      "omitted": max(0, len(drift) - ROWS)})
