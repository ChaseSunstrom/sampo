"""unused-deps: the dependencies a manifest in the scope declares that no source file in the scope imports or requires, with
the manifest, its line, the name and the section. Python by ast (regex when a file does not parse), JS/TS by import,
require and dynamic import, Go by import path (a // indirect requirement is not a direct use, so it is skipped), Ruby by
require (a gem is used by a require that starts with its name), Rust by use, extern crate and any path head such as
serde_json:: (a crate used only through a path counts). Tool-only packages (linters, test runners, build tools, type stubs)
are counted in left_out, not listed. A language with a manifest but no source in scope is not judged."""
import ast
import json
import os
import re
import tomllib

from cardkit import emit, fail, read_input

ROWS = 300  # rows the facts keep (the rest are counted in omitted)
LANG = {".py": "python", ".pyi": "python", ".js": "js", ".jsx": "js", ".mjs": "js", ".cjs": "js", ".ts": "js",
        ".tsx": "js", ".go": "go", ".rb": "ruby", ".rs": "rust"}
NEEDS = {"python": "pyproject.toml or requirements*.txt", "js": "package.json", "go": "go.mod", "ruby": "Gemfile",
         "rust": "Cargo.toml"}
PY_ALIAS = {"yaml": "pyyaml", "bs4": "beautifulsoup4", "pil": "pillow", "sklearn": "scikit-learn",
            "cv2": "opencv-python", "dateutil": "python-dateutil", "dotenv": "python-dotenv", "jwt": "pyjwt",
            "attr": "attrs", "magic": "python-magic", "serial": "pyserial", "usb": "pyusb", "crypto": "pycryptodome"}
PY_TOOLS = {"pytest", "pytest-cov", "pytest-xdist", "pytest-asyncio", "ruff", "black", "mypy", "flake8", "isort", "pylint",
            "pre-commit", "tox", "coverage", "build", "twine", "setuptools", "wheel", "pip", "bandit", "sphinx", "ipython",
            "pip-tools", "uv", "hatchling", "maturin"}
JS_TOOLS = {"eslint", "prettier", "typescript", "jest", "vitest", "vite", "webpack", "webpack-cli", "rollup", "esbuild",
            "tsx", "ts-node", "husky", "lint-staged", "nodemon", "concurrently", "playwright", "@playwright/test"}
RUBY_TOOLS = {"rake", "rspec", "rubocop", "bundler", "pry", "byebug", "guard"}
NODE_BUILTIN = {"assert", "async_hooks", "buffer", "child_process", "cluster", "console", "constants", "crypto",
                "dgram", "diagnostics_channel", "dns", "domain", "events", "fs", "http", "http2", "https", "inspector",
                "module", "net", "os", "path", "perf_hooks", "process", "punycode", "querystring", "readline", "repl",
                "stream", "string_decoder", "sys", "timers", "tls", "trace_events", "tty", "url", "util", "v8", "vm",
                "wasi", "worker_threads", "zlib", "test"}
QUOTED = re.compile(r"(?:from|import|require)\s*\(?\s*['\"]([^'\"\n]+)['\"]")
RUBY_REQ = re.compile(r"^[ \t]*require\s+['\"]([^'\"\n]+)['\"]")
RUST_USE = re.compile(r"^[ \t]*(?:pub\s+)?(?:use|extern\s+crate)\s+(?:::)?([A-Za-z_]\w*)")
RUST_HEAD = re.compile(r"\b([A-Za-z_]\w*)::")


def pep508_name(s):
    m = re.match(r"\s*([A-Za-z0-9][A-Za-z0-9._-]*)", s)
    return m.group(1) if m else None


def norm_py(n):
    return re.sub(r"[-_.]+", "-", n).lower()


def norm_gem(n):
    return re.sub(r"[-_/.]", "", n).lower()


def find_line(text, name):
    """The first line that names the dependency (a word match), or 1 when no line does."""
    pat = re.compile(r"(?i)(?<![\w.\-/])" + re.escape(name) + r"(?![\w.\-/])")
    for i, line in enumerate(text.split("\n"), 1):
        if pat.search(line):
            return i
    return 1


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

# the declared dependencies: (language, name, manifest, section, line)
decls, manifests, unreadable = [], [], []
for rel, text in sorted(texts.items()):
    base = rel.rsplit("/", 1)[-1]
    found = []  # (language, name, section)
    if base == "pyproject.toml":
        try:
            doc = tomllib.loads(text)
        except tomllib.TOMLDecodeError:
            unreadable.append(rel)
            continue
        proj, poetry = doc.get("project", {}), doc.get("tool", {}).get("poetry", {})
        for x in proj.get("dependencies", []):
            found.append(("python", pep508_name(x), "project.dependencies"))
        for g, v in proj.get("optional-dependencies", {}).items():
            found += [("python", pep508_name(x), f"project.optional-dependencies.{g}") for x in v]
        for g, v in doc.get("dependency-groups", {}).items():
            found += [("python", pep508_name(x), f"dependency-groups.{g}") for x in v if isinstance(x, str)]
        for n in poetry.get("dependencies", {}):
            if n.lower() != "python":
                found.append(("python", n, "tool.poetry.dependencies"))
        found += [("python", n, "tool.poetry.dev-dependencies") for n in poetry.get("dev-dependencies", {})]
        for g, body in poetry.get("group", {}).items():
            found += [("python", n, f"tool.poetry.group.{g}.dependencies") for n in body.get("dependencies", {})]
        manifests.append(rel)
    elif base.startswith("requirements") and base.endswith(".txt"):
        for line in text.split("\n"):
            s = line.split("#", 1)[0].strip()
            if s and not s.startswith("-") and "://" not in s and pep508_name(s):
                found.append(("python", pep508_name(s), base))
        manifests.append(rel)
    elif base == "package.json":
        try:
            doc = json.loads(text)
        except ValueError:
            unreadable.append(rel)
            continue
        for k in ("dependencies", "devDependencies", "optionalDependencies", "peerDependencies"):
            if isinstance(doc.get(k), dict):
                found += [("js", n, k) for n in doc[k]]
        manifests.append(rel)
    elif base == "go.mod":
        in_block = False
        for line in text.split("\n"):
            s = line.strip()
            if s == "require (":
                in_block = True
                continue
            if in_block and s == ")":
                in_block = False
                continue
            body = s[len("require "):] if s.startswith("require ") and not in_block else s if in_block else None
            if body and "// indirect" not in body and body.split():
                found.append(("go", body.split()[0], "require"))
        manifests.append(rel)
    elif base == "Gemfile":
        found += [("ruby", n, "gem") for n in re.findall(r"^[ \t]*gem\s+['\"]([^'\"]+)['\"]", text, re.M)]
        manifests.append(rel)
    elif base == "Cargo.toml":
        try:
            doc = tomllib.loads(text)
        except tomllib.TOMLDecodeError:
            unreadable.append(rel)
            continue
        for k in ("dependencies", "dev-dependencies", "build-dependencies"):
            found += [("rust", n, k) for n in doc.get(k, {})]
        for t, body in doc.get("target", {}).items():
            for k in ("dependencies", "dev-dependencies", "build-dependencies"):
                found += [("rust", n, f"target.{t}.{k}") for n in body.get(k, {})]
        manifests.append(rel)
    for lang, name, section in found:
        if name:
            decls.append((lang, name, rel, section, find_line(text, name)))

# what the source uses, per language
used = {k: set() for k in NEEDS}
src_langs = set()
parsed_by_regex = []
for rel, text in texts.items():
    lang = LANG.get(os.path.splitext(rel)[1].lower())
    if lang is None:
        continue
    src_langs.add(lang)
    if lang == "python":
        try:
            names = []
            for node in ast.walk(ast.parse(text, filename=rel)):
                if isinstance(node, ast.Import):
                    names += [a.name.split(".")[0] for a in node.names]
                elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
                    names.append(node.module.split(".")[0])
        except (SyntaxError, ValueError):
            parsed_by_regex.append(rel)
            names = re.findall(r"^[ \t]*(?:from|import)\s+([A-Za-z_]\w*)", text, re.M)
        for n in names:
            used["python"].add(norm_py(n))
            if n.lower() in PY_ALIAS:
                used["python"].add(norm_py(PY_ALIAS[n.lower()]))
    elif lang == "js":
        for m in QUOTED.finditer(text):
            spec = m.group(1)
            if spec.startswith((".", "/", "#", "@/", "~/", "node:")) or ":" in spec.split("/")[0]:
                continue
            pkg = "/".join(spec.split("/")[:2]) if spec.startswith("@") else spec.split("/")[0]
            if pkg not in NODE_BUILTIN:
                used["js"].add(pkg)
    elif lang == "go":
        block = False
        for line in text.split("\n"):
            s = line.strip()
            if s == "import (":
                block = True
                continue
            if block and s == ")":
                block = False
                continue
            m = re.match(r"^(?:import\s+)?(?:[\w.]+\s+)?\"([^\"]+)\"", s) if (block or s.startswith("import ")) else None
            if m:
                used["go"].add(m.group(1))
    elif lang == "ruby":
        for line in text.split("\n"):
            m = RUBY_REQ.match(line)
            if m:
                used["ruby"].add(m.group(1))
    elif lang == "rust":
        for line in text.split("\n"):
            m = RUST_USE.match(line)
            if m:
                used["rust"].add(m.group(1).replace("-", "_"))
        used["rust"] |= {h.replace("-", "_") for h in RUST_HEAD.findall(text)}


def is_used(lang, name):
    if lang == "python":
        return norm_py(name) in used["python"]
    if lang == "js":
        return name in used["js"]
    if lang == "go":
        return any(p == name or p.startswith(name + "/") for p in used["go"])
    if lang == "ruby":
        return any(norm_gem(r.split("/")[0]) == norm_gem(name) or norm_gem(r).startswith(norm_gem(name))
                   for r in used["ruby"])
    return name.replace("-", "_") in used["rust"]


def is_tool(lang, name):
    if lang == "python":
        return norm_py(name) in PY_TOOLS
    if lang == "js":
        return name in JS_TOOLS or name.startswith(("@types/", "eslint-", "@typescript-eslint/", "prettier-plugin"))
    if lang == "ruby":
        return name in RUBY_TOOLS
    return False


MANIFEST_LANG = {"pyproject.toml": "python", "package.json": "js", "go.mod": "go", "Gemfile": "ruby", "Cargo.toml": "rust"}
manifest_langs = set()
for m in manifests:
    base = m.rsplit("/", 1)[-1]
    manifest_langs.add("python" if base.startswith("requirements") else MANIFEST_LANG[base])
judged = sorted(src_langs & manifest_langs)
not_judged = {l: f"no {NEEDS[l]} in scope" for l in sorted(src_langs - manifest_langs)}
not_judged.update({l: "no source files in scope" for l in sorted(manifest_langs - src_langs)})
left = {"tool": 0}
unused = []
for lang, name, rel, section, line in sorted(decls, key=lambda d: (d[2], d[4])):
    if lang not in judged:
        continue
    if is_used(lang, name):
        continue
    if is_tool(lang, name):
        left["tool"] += 1
        continue
    unused.append({"manifest": rel, "line": line, "name": name, "section": section, "language": lang})
emit({"root": root, "scanned": scanned, "skipped": skipped, "manifests": manifests, "unreadable": unreadable,
      "judged": judged, "not_judged": not_judged, "declared": len(decls), "left_out": left,
      "parsed_by_regex": parsed_by_regex[:20], "unused": unused[:ROWS], "omitted": max(0, len(unused) - ROWS)})
