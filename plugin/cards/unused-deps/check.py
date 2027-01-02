"""unused-deps's checker: the scanned and skipped counts are recounted; each row must name a line of its manifest that holds
the dependency, must not be a tool-only package, and must have no import or require of it in the scope's source of its
language (the same import forms gen.py reads: a Python import, a quoted JS or Ruby require, a Go import path, a Rust use,
extern crate or path head). A use the report missed would fail here. Rows the report should have listed but did not
would pass here: the scope is not re-searched for dependencies it left out."""
import os
import re

from cardkit import fail, read_input

LANG = {".py": "python", ".pyi": "python", ".js": "js", ".jsx": "js", ".mjs": "js", ".cjs": "js", ".ts": "js",
        ".tsx": "js", ".go": "go", ".rb": "ruby", ".rs": "rust"}
PY_ALIAS = {"yaml": "pyyaml", "bs4": "beautifulsoup4", "pil": "pillow", "sklearn": "scikit-learn",
            "cv2": "opencv-python", "dateutil": "python-dateutil", "dotenv": "python-dotenv", "jwt": "pyjwt",
            "attr": "attrs", "magic": "python-magic", "serial": "pyserial", "usb": "pyusb", "crypto": "pycryptodome"}
TOOLS = {"pytest", "pytest-cov", "pytest-xdist", "pytest-asyncio", "ruff", "black", "mypy", "flake8", "isort", "pylint",
         "pre-commit", "tox", "coverage", "build", "twine", "setuptools", "wheel", "pip", "bandit", "sphinx", "ipython",
         "pip-tools", "uv", "hatchling", "maturin", "eslint", "prettier", "typescript", "jest", "vitest", "vite", "webpack",
         "webpack-cli", "rollup", "esbuild", "tsx", "ts-node", "husky", "lint-staged", "nodemon", "concurrently",
         "playwright", "@playwright/test", "rake", "rspec", "rubocop", "bundler", "pry", "byebug", "guard"}
QUOTED = re.compile(r"(?:from|import|require)\s*\(?\s*['\"]([^'\"\n]+)['\"]")
inp = read_input()
facts, files = inp["facts"], inp["files"]
if not isinstance(facts, dict) or not isinstance(facts.get("unused"), list):
    fail("the report isn't an object with an unused list")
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
src = {}
for rel, text in texts.items():
    lang = LANG.get(os.path.splitext(rel)[1].lower())
    if lang:
        src.setdefault(lang, []).append(text)


def py_used(name):
    n = re.sub(r"[-_.]+", "-", name).lower()
    names = {n.replace("-", "_"), n}
    names |= {k for k, v in PY_ALIAS.items() if re.sub(r"[-_.]+", "-", v).lower() == n}
    pat = re.compile(r"^[ \t]*(?:from|import)\s+(?:" + "|".join(re.escape(x) for x in names) + r")\b", re.M | re.I)
    return any(pat.search(t) for t in src.get("python", []))


def js_used(name):
    for t in src.get("js", []):
        for m in QUOTED.finditer(t):
            spec = m.group(1)
            if spec.startswith((".", "/", "#", "@/", "~/", "node:")):
                continue
            pkg = "/".join(spec.split("/")[:2]) if spec.startswith("@") else spec.split("/")[0]
            if pkg == name:
                return True
    return False


def go_used(name):
    pat = re.compile(r"\"" + re.escape(name) + r"(?:/[^\"]*)?\"")
    return any(pat.search(t) for t in src.get("go", []))


def ruby_used(name):
    n = re.sub(r"[-_/.]", "", name).lower()
    return any(re.sub(r"[-_/.]", "", m.group(1)).lower().startswith(n)
               for t in src.get("ruby", []) for m in re.finditer(r"^[ \t]*require\s+['\"]([^'\"\n]+)['\"]", t, re.M))


def rust_used(name):
    u = name.replace("-", "_")
    pat = re.compile(r"(?:^|[^\w])" + re.escape(u) + r"::|^[ \t]*(?:pub\s+)?(?:use|extern\s+crate)\s+(?:::)?"
                     + re.escape(u) + r"\b", re.M)
    return any(pat.search(t) for t in src.get("rust", []))


USED = {"python": py_used, "js": js_used, "go": go_used, "ruby": ruby_used, "rust": rust_used}
for row in facts["unused"]:
    rel, name, line, lang = row.get("manifest"), row.get("name"), row.get("line"), row.get("language")
    if rel not in texts or not isinstance(line, int) or not 1 <= line <= len(texts[rel].split("\n")):
        fail(f"{row!r} names no line of a scanned manifest")
    if not re.search(r"(?i)(?<![\w.\-/])" + re.escape(name) + r"(?![\w.\-/])", texts[rel].split("\n")[line - 1]):
        fail(f"{name!r} isn't on line {line} of {rel}")
    if name in TOOLS or name.startswith(("@types/", "eslint-", "@typescript-eslint/", "prettier-plugin")):
        fail(f"{name!r} is a tool-only package, which is left out")
    if lang not in src:
        fail(f"{lang} has no source in scope, so {name!r} can't be judged")
    if USED[lang](name):
        fail(f"{name!r} is imported or required in the {lang} source, so it is used")
