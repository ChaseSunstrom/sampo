"""orphan-files's checker: the scanned and skipped counts are recounted; each listed orphan must be a scanned source file of
a judged language that is neither an entry point nor a test, and no other file of the scope may name it: by a token that
ends in its path, by a Python import whose module path ends in it, or by a quoted JS, Ruby or PHP specifier that does.
A file the report should have listed but did not would pass here: the scope is not re-searched for missed orphans."""
import os
import re

from cardkit import fail, read_input

LANG = {".py": "python", ".pyi": "python", ".js": "js", ".jsx": "js", ".mjs": "js", ".cjs": "js", ".ts": "js",
        ".tsx": "js", ".rb": "ruby", ".rs": "rust", ".java": "java", ".php": "php", ".go": "go"}
ENTRY = {"main", "__main__", "index", "cli", "manage", "app", "server", "setup", "conftest", "__init__"}
ENTRY_DIRS = {"bin", "scripts"}
TEST_DIRS = {"tests", "test", "__tests__", "spec", "specs"}
TEST_NAME = re.compile(r"^test_.*\.py$|_test\.(py|rb|rs|go)$|_spec\.rb$|\.(test|spec)\.[jt]sx?$|Test\.(java|php)$")
QUOTED_REF = re.compile(r"(?:from|import|require|require_relative|include|include_once|require_once)\s*\(?\s*"
                        r"['\"]([^'\"\n]+)['\"]")
TOKEN = re.compile(r"[\w./\\-]+")
PY_IMPORT = re.compile(r"^[ \t]*(?:from|import)\s+([A-Za-z_][\w.]*)", re.M)


def norm_spec(s):
    s = s.replace("\\", "/")
    while True:
        t = re.sub(r"^(\.{1,2}|@|~)?/", "", s)
        if t == s:
            break
        s = t
    return re.sub(r"\.(?:m|c)?[jt]sx?$|\.rb$|\.php$|\.py[i]?$", "", s).strip("/")


def tails(p):
    """p and every tail of it that starts after a slash, of its last 512 characters only (gen.py's bound)."""
    if len(p) > 512:
        p = p[-512:].partition("/")[2]
    parts = p.split("/")
    return {"/".join(parts[i:]) for i in range(len(parts))}


inp = read_input()
facts, files = inp["facts"], inp["files"]
if not isinstance(facts, dict) or not isinstance(facts.get("orphans"), list):
    fail("the report isn't an object with an orphans list")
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
# each file is read once: which listed orphan another file names by path, and which one it imports or requires
listed = {row.get("file") for row in facts["orphans"]}
by_key = {}  # a tail of a listed file's key (its path without extension, its folder for an index) -> the listed files
for rel in listed & set(texts):
    noext = os.path.splitext(rel)[0]
    folder = os.path.dirname(noext) if noext.rsplit("/", 1)[-1] in ("index", "__init__", "mod") else ""
    for key in filter(None, (noext, folder)):
        for tail in tails(key):
            by_key.setdefault(tail, set()).add(rel)
named, imported = {}, {}
for other, text in texts.items():
    for tok in set(TOKEN.findall(text)):
        t = re.sub(r"^(\.\.?/|/)+", "", tok.replace("\\", "/"))
        for rel in tails(t) & listed:
            if rel != other:
                named[rel] = other
    lang = LANG.get(os.path.splitext(other)[1].lower())
    if lang == "python":
        refs = {x.replace(".", "/") for x in PY_IMPORT.findall(text)}
    elif lang in ("js", "ruby", "php"):
        refs = {norm_spec(x) for x in QUOTED_REF.findall(text)}
    else:
        refs = set()
    for r in refs:
        for rel in by_key.get(r, ()):
            if rel != other:
                imported[rel] = other
for row in facts["orphans"]:
    rel = row.get("file")
    ext = os.path.splitext(rel or "")[1].lower()
    if rel not in texts or LANG.get(ext) in (None, "go"):
        fail(f"{rel!r} is not a scanned source file that is judged (Go files are not)")
    if row.get("language") != LANG[ext]:
        fail(f"{rel!r} is listed as {row.get('language')!r}")
    parts = rel.split("/")
    stem = os.path.splitext(parts[-1])[0]
    if stem in ENTRY or any(p in ENTRY_DIRS for p in parts[:-1]) or texts[rel].startswith("#!") \
            or re.search(r"__name__\s*==\s*['\"]__main__['\"]", texts[rel]) or any(p in TEST_DIRS for p in parts[:-1]) \
            or TEST_NAME.search(parts[-1]):
        fail(f"{rel!r} is an entry point or a test, which are left out")
    if rel in named:
        fail(f"{rel!r} is named by path in {named[rel]!r}: it is not an orphan")
    if rel in imported:
        fail(f"{rel!r} is imported or required by {imported[rel]!r}: it is not an orphan")
if len(facts["orphans"]) > 300:
    fail("the report keeps more orphan rows than its 300-row bound")
