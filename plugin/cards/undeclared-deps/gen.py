"""undeclared-deps: the third-party modules the source of a scope imports that no manifest in the scope declares, each with its
importing file and the line of its first import. Python by ast (a regex when a file does not parse; stdlib and the scope's
own modules left out), JS/TS by import, require and dynamic import (Node builtins, relative, alias and # paths left out),
Go by import path (the go.mod module paths left out), Ruby by require (a stdlib list left out), Rust by use and extern
crate (std, core, alloc and the scope's own mods left out). Manifests read: pyproject.toml, requirements*.txt, package.json,
go.mod, Gemfile, Cargo.toml. A language with no manifest in scope is not judged, and the facts say so."""
import ast
import json
import os
import re
import sys
import tomllib

from cardkit import emit, fail, read_input

ROWS = 300  # rows the facts keep (the rest are counted in omitted)
LANG = {".py": "python", ".pyi": "python", ".js": "js", ".jsx": "js", ".mjs": "js", ".cjs": "js", ".ts": "js",
        ".tsx": "js", ".go": "go", ".rb": "ruby", ".rs": "rust"}
NEEDS = {"python": "pyproject.toml or requirements*.txt", "js": "package.json", "go": "go.mod", "ruby": "Gemfile",
         "rust": "Cargo.toml"}
PY_STD = set(sys.stdlib_module_names) | {"__future__"}
PY_ALIAS = {"yaml": "pyyaml", "bs4": "beautifulsoup4", "pil": "pillow", "sklearn": "scikit-learn",
            "cv2": "opencv-python", "dateutil": "python-dateutil", "dotenv": "python-dotenv", "jwt": "pyjwt",
            "attr": "attrs", "magic": "python-magic", "serial": "pyserial", "usb": "pyusb", "crypto": "pycryptodome"}
NODE_BUILTIN = {"assert", "async_hooks", "buffer", "child_process", "cluster", "console", "constants", "crypto",
                "dgram", "diagnostics_channel", "dns", "domain", "events", "fs", "http", "http2", "https", "inspector",
                "module", "net", "os", "path", "perf_hooks", "process", "punycode", "querystring", "readline", "repl",
                "stream", "string_decoder", "sys", "timers", "tls", "trace_events", "tty", "url", "util", "v8", "vm",
                "wasi", "worker_threads", "zlib", "test"}
RUBY_STD = {"abbrev", "base64", "benchmark", "bigdecimal", "cgi", "coverage", "csv", "date", "delegate", "digest", "English",
            "erb", "etc", "fileutils", "find", "forwardable", "io", "ipaddr", "json", "logger", "matrix", "monitor", "net",
            "objspace", "open-uri", "open3", "optparse", "ostruct", "pathname", "pp", "prettyprint", "prime", "psych",
            "pstore", "racc", "rbconfig", "resolv", "ripper", "securerandom", "set", "shellwords", "singleton", "socket",
            "stringio", "tempfile", "time", "timeout", "tmpdir", "uri", "weakref", "yaml", "zlib", "rdoc"}
RUST_STD = {"std", "core", "alloc", "proc_macro", "test", "crate", "self", "super"}
QUOTED = re.compile(r"(?:from|import|require)\s*\(?\s*['\"]([^'\"\n]+)['\"]")
RUBY_REQ = re.compile(r"^[ \t]*require\s+['\"]([^'\"\n]+)['\"]")
RUST_USE = re.compile(r"^[ \t]*(?:pub\s+)?(?:use|extern\s+crate)\s+(?:::)?([A-Za-z_][\w]*)")
RUST_MOD = re.compile(r"\bmod\s+([A-Za-z_]\w*)\s*[;{]")


def pep508_name(s):
    m = re.match(r"\s*([A-Za-z0-9][A-Za-z0-9._-]*)", s)
    return m.group(1) if m else None


def norm_py(n):
    return re.sub(r"[-_.]+", "-", n).lower()


inp = read_input()
root, files = inp["inputs"]["root"], inp["files"]
if not files:
    fail(f"root {root!r} matches no file here: name a folder such as src, a glob such as src/*.py, or * for the whole tree")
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

# the manifests: what each language declares, and the names the scope's own code owns
declared = {k: set() for k in NEEDS}
manifests, unreadable = [], []
go_mods, rust_own = set(), set()
for rel, text in sorted(texts.items()):
    base = rel.rsplit("/", 1)[-1]
    if base == "pyproject.toml":
        manifests.append(rel)
        try:
            doc = tomllib.loads(text)
        except tomllib.TOMLDecodeError:
            unreadable.append(rel)
            continue
        proj, poetry = doc.get("project", {}), doc.get("tool", {}).get("poetry", {})
        specs = list(proj.get("dependencies", []))
        for v in proj.get("optional-dependencies", {}).values():
            specs += v
        for v in doc.get("dependency-groups", {}).values():
            specs += [x for x in v if isinstance(x, str)]
        names = [x for x in specs if isinstance(x, str)]
        names += [n for n in poetry.get("dependencies", {}) if n.lower() != "python"]
        names += list(poetry.get("dev-dependencies", {}))
        for g in poetry.get("group", {}).values():
            names += list(g.get("dependencies", {}))
        declared["python"] |= {norm_py(pep508_name(x) or "") for x in names if pep508_name(x)}
    elif base.startswith("requirements") and base.endswith(".txt"):
        manifests.append(rel)
        for line in text.split("\n"):
            line = line.split("#", 1)[0].strip()
            if line and not line.startswith("-") and "://" not in line and pep508_name(line):
                declared["python"].add(norm_py(pep508_name(line)))
    elif base == "package.json":
        manifests.append(rel)
        try:
            doc = json.loads(text)
        except ValueError:
            unreadable.append(rel)
            continue
        for k in ("dependencies", "devDependencies", "optionalDependencies", "peerDependencies"):
            if isinstance(doc.get(k), dict):
                declared["js"].update(doc[k])
    elif base == "go.mod":
        manifests.append(rel)
        in_block = False
        for line in text.split("\n"):
            s = line.split("//", 1)[0].strip()
            if s.startswith("module "):
                go_mods.add(s.split()[1].strip('"'))
            elif s == "require (":
                in_block = True
            elif in_block and s == ")":
                in_block = False
            elif in_block and s:
                declared["go"].add(s.split()[0])
            elif s.startswith("require "):
                declared["go"].add(s.split()[1])
    elif base == "Gemfile":
        manifests.append(rel)
        declared["ruby"] |= set(re.findall(r"^[ \t]*gem\s+['\"]([^'\"]+)['\"]", text, re.M))
    elif base == "Cargo.toml":
        manifests.append(rel)
        try:
            doc = tomllib.loads(text)
        except tomllib.TOMLDecodeError:
            unreadable.append(rel)
            continue
        tables = [doc.get(k, {}) for k in ("dependencies", "dev-dependencies", "build-dependencies")]
        tables.append(doc.get("workspace", {}).get("dependencies", {}))
        for tgt in doc.get("target", {}).values():
            tables += [tgt.get(k, {}) for k in ("dependencies", "dev-dependencies", "build-dependencies")]
        for t in tables:
            declared["rust"] |= {k.replace("-", "_") for k in t}
        if isinstance(doc.get("package"), dict) and doc["package"].get("name"):
            rust_own.add(doc["package"]["name"].replace("-", "_"))

# the names the scope's own code answers to, so they are not third-party
own = {k: set() for k in NEEDS}
for rel, text in texts.items():
    lang = LANG.get(os.path.splitext(rel)[1].lower())
    parts = rel.split("/")
    if lang == "python":
        own["python"].update(parts[:-1] + [os.path.splitext(parts[-1])[0]])
    elif lang == "js":
        own["js"].update(parts[:-1])
    elif lang == "ruby":
        own["ruby"].update(parts[:-1] + [os.path.splitext(parts[-1])[0]])
    elif lang == "rust":
        own["rust"].update(parts[:-1] + [os.path.splitext(parts[-1])[0]])
        own["rust"].update(m.replace("-", "_") for m in RUST_MOD.findall(text))
own["rust"] |= rust_own

present ={LANG[os.path.splitext(rel)[1].lower()] for rel in texts if os.path.splitext(rel)[1].lower() in LANG}
manifest_for = {"python": ("pyproject.toml", "requirements"), "js": ("package.json",), "go": ("go.mod",),
                "ruby": ("Gemfile",), "rust": ("Cargo.toml",)}
have = {lang: any(m.rsplit("/", 1)[-1] == x or (lang == "python" and m.rsplit("/", 1)[-1].startswith("requirements"))
                  for m in manifests for x in manifest_for[lang]) for lang in NEEDS}
judged = {lang for lang in present if have[lang]}
not_judged = {lang: f"no {NEEDS[lang]} in scope" for lang in sorted(present - judged)}


def declares(lang, name):
    if lang == "python":
        cands = {norm_py(name)}
        if name.lower() in PY_ALIAS:
            cands.add(norm_py(PY_ALIAS[name.lower()]))
        return bool(cands & declared["python"])
    if lang == "ruby":
        return any(d == name or d.replace("-", "/").split("/")[0] == name or d.replace("-", "_") == name
                   for d in declared["ruby"])
    if lang == "go":
        return any(name == d or name.startswith(d + "/") for d in declared["go"])
    return name in declared[lang]


def third_party_go(path):
    first = path.split("/")[0]
    return "." in first and not any(path == m or path.startswith(m + "/") for m in go_mods)


found = {}  # (language, module, file) -> the line of its first import there


def record(lang, mod, rel, line):
    key = (lang, mod, rel)
    if key not in found or line < found[key]:
        found[key] = line


py_by_regex = []
for rel, text in texts.items():
    lang = LANG.get(os.path.splitext(rel)[1].lower())
    if lang not in judged:
        continue
    if lang == "python":
        try:
            tree = ast.parse(text, filename=rel)
            pairs = []
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    pairs += [(a.name.split(".")[0], node.lineno) for a in node.names]
                elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
                    pairs.append((node.module.split(".")[0], node.lineno))
        except (SyntaxError, ValueError):
            py_by_regex.append(rel)
            pairs = [(m.group(1).split(".")[0], i) for i, line in enumerate(text.split("\n"), 1)
                     for m in [re.match(r"\s*(?:from|import)\s+([A-Za-z_][\w.]*)", line)] if m]
        for mod, line in pairs:
            if mod not in PY_STD and mod not in own["python"] and not declares("python", mod):
                record("python", mod, rel, line)
        continue
    lines = text.split("\n")
    for i, line in enumerate(lines, 1):
        if lang == "js":
            for m in QUOTED.finditer(line):
                spec = m.group(1)
                if spec.startswith((".", "/", "#", "@/", "~/", "node:")) or ":" in spec.split("/")[0]:
                    continue
                mod = "/".join(spec.split("/")[:2]) if spec.startswith("@") else spec.split("/")[0]
                if mod in NODE_BUILTIN or mod.split("/")[0] in own["js"]:
                    continue
                if not declares("js", mod):
                    record("js", mod, rel, i)
        elif lang == "ruby":
            m = RUBY_REQ.match(line)
            if m:
                mod = m.group(1).split("/")[0]
                if mod not in RUBY_STD and mod not in own["ruby"] and not declares("ruby", mod):
                    record("ruby", mod, rel, i)
        elif lang == "rust":
            m = RUST_USE.match(line)
            if m:
                mod = m.group(1).replace("-", "_")
                if mod not in RUST_STD and mod not in own["rust"] and not declares("rust", mod):
                    record("rust", mod, rel, i)
    if lang == "go":
        block = False
        for i, line in enumerate(lines, 1):
            s = line.strip()
            if s == "import (":
                block = True
                continue
            if block and s == ")":
                block = False
                continue
            m = re.match(r"^(?:import\s+)?(?:[\w.]+\s+)?\"([^\"]+)\"", s) if (block or s.startswith("import ")) else None
            if m and third_party_go(m.group(1)) and not declares("go", m.group(1)):
                record("go", m.group(1), rel, i)

rows = [{"module": mod, "file": rel, "line": line, "language": lang}
        for (lang, mod, rel), line in sorted(found.items())]
emit({"root": root, "scanned": scanned, "skipped": skipped, "manifests": manifests, "unreadable": unreadable,
      "judged": sorted(judged), "not_judged": not_judged, "parsed_by_regex": py_by_regex[:20],
      "undeclared": rows[:ROWS], "omitted": max(0, len(rows) - ROWS)})
