"""orphan-files: the source files of a scope that no other file in it imports, requires or uses by module name, or names by
its path, listed as orphan candidates. Python by ast (a regex when a file does not parse), JS/TS, Ruby and PHP by their
quoted require, import and use specifiers, Rust by its mod, use and crate paths, Java by its import lines. Entry points
(main, index, __main__, cli, a shebang, a bin or scripts folder, an __name__ == "__main__" block) and tests are left out
and counted. Go files are counted, not judged: a Go file needs no import from its own package. Every text file of the
scope counts as a referrer, tests included, and a path or module name that ends in a file's own path counts for it, so a
listed file is a candidate, not proof that nothing uses it."""
import ast
import os
import re

from cardkit import emit, fail, read_input

ROWS = 300  # orphan rows the facts keep (the rest are counted in omitted)
LANG = {".py": "python", ".pyi": "python", ".js": "js", ".jsx": "js", ".mjs": "js", ".cjs": "js", ".ts": "js",
        ".tsx": "js", ".rb": "ruby", ".rs": "rust", ".java": "java", ".php": "php", ".go": "go"}
JUDGED = {"python", "js", "ruby", "rust", "java", "php"}
ENTRY = {"main", "__main__", "index", "cli", "manage", "app", "server", "setup", "conftest", "__init__"}
ENTRY_DIRS = {"bin", "scripts"}
TEST_DIRS = {"tests", "test", "__tests__", "spec", "specs"}
TEST_NAME = re.compile(r"^test_.*\.py$|_test\.(py|rb|rs|go)$|_spec\.rb$|\.(test|spec)\.[jt]sx?$|Test\.(java|php)$")
QUOTED_REF = re.compile(r"(?:from|import|require|require_relative|include|include_once|require_once)\s*\(?\s*"
                        r"['\"]([^'\"\n]+)['\"]")
TOKEN = re.compile(r"[\w./\\-]+")
MAIN_BLOCK = re.compile(r"__name__\s*==\s*['\"]__main__['\"]")


def norm_spec(s):
    """A quoted specifier as a path: no leading ./, ../, / , @/ or ~/, no backslashes, no source extension."""
    s = s.replace("\\", "/")
    while True:
        t = re.sub(r"^(\.{1,2}|@|~)?/", "", s)
        if t == s:
            break
        s = t
    return re.sub(r"\.(?:m|c)?[jt]sx?$|\.rb$|\.php$|\.py[i]?$", "", s).strip("/")


def py_refs(tree):
    """The module paths a Python tree imports, as a/b paths: the module, and module/name for each from-imported name."""
    out = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            out.update(a.name.replace(".", "/") for a in node.names)
        elif isinstance(node, ast.ImportFrom):
            base = (node.module or "").replace(".", "/")
            if base:
                out.add(base)
            for a in node.names:
                if a.name != "*":
                    out.add(f"{base}/{a.name}" if base else a.name)
    return out


def keys(rel):
    """The paths a file answers to: its path without the extension, and its folder for an index or package file."""
    noext = os.path.splitext(rel)[0]
    out = {noext}
    if noext.rsplit("/", 1)[-1] in ("index", "__init__", "mod"):
        out.add(os.path.dirname(noext))
    return {k for k in out if k}


def suffixes(p):
    """p and every tail of it that starts after a slash: a/b/c gives a/b/c, b/c and c. Only the last 512 characters of a
    longer p, from its first whole name: the tails of a huge token would take all memory."""
    if len(p) > 512:
        p = p[-512:].partition("/")[2]
    parts = p.split("/")
    return {"/".join(parts[i:]) for i in range(len(parts))}


def is_entry(rel, text):
    parts = rel.split("/")
    return (os.path.splitext(parts[-1])[0] in ENTRY or any(p in ENTRY_DIRS for p in parts[:-1])
            or text.startswith("#!") or bool(MAIN_BLOCK.search(text)))


def is_test(rel):
    parts = rel.split("/")
    return any(p in TEST_DIRS for p in parts[:-1]) or bool(TEST_NAME.search(parts[-1]))


inp = read_input()
root, files = inp["inputs"]["root"], inp["files"]
if not files:
    fail(f"root {root!r} matches no file here: name a folder such as src, a glob such as src/*.py, or * for the whole tree")
texts, lang_of, by_regex = {}, {}, []
for rel in files:
    with open(rel, "rb") as fh:
        data = fh.read()
    try:
        text = None if b"\x00" in data else data.decode("utf-8")
    except UnicodeDecodeError:
        text = None
    if text is not None:
        texts[rel] = text
        lang_of[rel] = LANG.get(os.path.splitext(rel)[1].lower())
scanned, skipped = len(texts), len(files) - len(texts)

# what each source file refers to: module paths, and folders named by a Java wildcard import
refs_by, dir_refs_by = {}, {}
for rel, text in texts.items():
    lang, r, d = lang_of[rel], set(), set()
    if lang == "python":
        try:
            r = py_refs(ast.parse(text, filename=rel))
        except (SyntaxError, ValueError):
            by_regex.append(rel)
            r = {x.replace(".", "/") for x in re.findall(r"^[ \t]*(?:from|import)\s+([A-Za-z_][\w.]*)", text, re.M)}
    elif lang == "java":
        for m in re.finditer(r"^[ \t]*import\s+(?:static\s+)?([\w.]+?)(\.\*)?\s*;", text, re.M):
            (d if m.group(2) else r).add(m.group(1).replace(".", "/"))
    elif lang == "rust":
        for m in re.finditer(r"^[ \t]*(?:pub(?:\([^)]*\))?[ \t]+)?(?:mod|use|extern)\b[^;\n]*", text, re.M):
            r.update(re.findall(r"[A-Za-z_]\w*", m.group(0)))
        r.update(re.findall(r"\b(?:crate|super|self)::(\w+)", text))
    elif lang == "php":
        r.update(x.replace("\\", "/") for x in re.findall(r"^[ \t]*use\s+([\w\\]+)", text, re.M))
        r.update(norm_spec(x) for x in QUOTED_REF.findall(text))
    elif lang in ("js", "ruby"):
        r.update(norm_spec(x) for x in QUOTED_REF.findall(text))
    if lang in JUDGED:
        refs_by[rel], dir_refs_by[rel] = {x for x in r if x}, {x for x in d if x}

# a suffix index: each path a file answers to, and each tail of it, names that file
judged = [rel for rel in texts if lang_of[rel] in JUDGED]
by_ref, by_dir = {}, {}
for rel in judged:
    for k in keys(rel):
        for s in suffixes(k):
            by_ref.setdefault(s, set()).add(rel)
    folder = os.path.dirname(os.path.splitext(rel)[0])
    for s in (suffixes(folder) if folder else ()):
        by_dir.setdefault(s, set()).add(rel)
all_rels = set(texts)
referenced = set()
for x, text in texts.items():
    for r in refs_by.get(x, ()):
        referenced |= {c for c in by_ref.get(r, ()) if c != x}
    for d in dir_refs_by.get(x, ()):
        referenced |= {c for c in by_dir.get(d, ()) if c != x}
    # a token of the text that ends in a file's path names it, however it is written (./, ../ or a prefix)
    for tok in set(TOKEN.findall(text)):
        t = re.sub(r"^(\.\.?/|/)+", "", tok.replace("\\", "/"))
        referenced |= {s for s in suffixes(t) if s in all_rels and s != x}

left = {"entry": 0, "tests": 0, "go": 0}
candidates = []
for rel in sorted(texts):
    lang = lang_of[rel]
    if lang is None:
        continue
    if lang == "go":
        left["go"] += 1
    elif is_entry(rel, texts[rel]):
        left["entry"] += 1
    elif is_test(rel):
        left["tests"] += 1
    else:
        candidates.append(rel)
orphans = [{"file": rel, "language": lang_of[rel]} for rel in candidates if rel not in referenced]
emit({"root": root, "scanned": scanned, "skipped": skipped, "source_files": sum(1 for v in lang_of.values() if v),
      "judged": len(candidates), "orphans": orphans[:ROWS], "omitted": max(0, len(orphans) - ROWS),
      "left_out": left, "parsed_by_regex": by_regex[:20]})
