"""undeclared-deps's checker: the scanned and skipped counts are recounted; each row must name a line of its file that imports
the module, in its language, and the module must not be named in any manifest text of the scope (a word match, so a name
that a manifest mentions anywhere is taken as declared). A third-party import the report should have listed but did not
would pass here: the scope is not re-searched for missed modules, and the standard library lists are not re-checked."""
import json
import os
import re

from cardkit import fail, read_input

LANG = {".py": "python", ".pyi": "python", ".js": "js", ".jsx": "js", ".mjs": "js", ".cjs": "js", ".ts": "js",
        ".tsx": "js", ".go": "go", ".rb": "ruby", ".rs": "rust"}
MANIFEST_OF = {"python": ("pyproject.toml", "requirements"), "js": ("package.json",), "go": ("go.mod",),
               "ruby": ("Gemfile",), "rust": ("Cargo.toml",)}
PY_ALIAS = {"yaml": "pyyaml", "bs4": "beautifulsoup4", "pil": "pillow", "sklearn": "scikit-learn",
            "cv2": "opencv-python", "dateutil": "python-dateutil", "dotenv": "python-dotenv", "jwt": "pyjwt",
            "attr": "attrs", "magic": "python-magic", "serial": "pyserial", "usb": "pyusb", "crypto": "pycryptodome"}
IMPORT_LINE = {
    "python": r"^[ \t]*(?:from|import)\s+{m}\b",
    "js": r"""(?:from|import|require)\s*\(?\s*['"]{m}(?:/[^'"]*)?['"]""",
    "go": r"""['"]{m}(?:/[^'"]*)?['"]""",
    "ruby": r"^[ \t]*require\s+['\"]{m}""",
    "rust": r"^[ \t]*(?:pub\s+)?(?:use|extern\s+crate)\s+(?:::)?{m}\b",
}
inp = read_input()
facts, files = inp["facts"], inp["files"]
if not isinstance(facts, dict) or not isinstance(facts.get("undeclared"), list):
    fail("the report isn't an object with an undeclared list")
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
def cleaned(rel, text):
    """A manifest's text with its comments gone, so a name in a comment or after a URL's '#' is not a declaration."""
    base = rel.rsplit("/", 1)[-1]
    if base.startswith("requirements"):
        return "\n".join(x.split("#", 1)[0] for x in text.split("\n"))
    if base == "package.json":
        try:
            doc = json.loads(text)
        except ValueError:
            return ""
        keys = []
        for k in ("dependencies", "devDependencies", "optionalDependencies", "peerDependencies"):
            if isinstance(doc.get(k), dict):
                keys += list(doc[k])
        return "\n".join(f'"{k}"' for k in keys)
    return re.sub(r"(^|\s)(#|//)[^\n]*", "", text, flags=re.M)


manifest_text = {}
for rel, text in texts.items():
    base = rel.rsplit("/", 1)[-1]
    if base in ("pyproject.toml", "package.json", "go.mod", "Gemfile", "Cargo.toml") or (
            base.startswith("requirements") and base.endswith(".txt")):
        manifest_text[rel] = cleaned(rel, text)
for row in facts["undeclared"]:
    rel, mod, line, lang = row.get("file"), row.get("module"), row.get("line"), row.get("language")
    if rel not in texts or LANG.get(os.path.splitext(rel)[1].lower()) != lang or not isinstance(line, int):
        fail(f"{row!r} names no line of a scanned source file in its language")
    if not 1 <= line <= len(texts[rel].split("\n")):
        fail(f"{rel!r} has no line {line}")
    if not re.search(IMPORT_LINE[lang].format(m=re.escape(mod)), texts[rel].split("\n")[line - 1].replace("\r", "")):
        fail(f"line {line} of {rel!r} doesn't import {mod!r}")
    if not any(m.rsplit("/", 1)[-1] == x or (lang == "python" and m.rsplit("/", 1)[-1].startswith("requirements"))
               for m in manifest_text for x in MANIFEST_OF[lang]):
        fail(f"{lang} has no manifest in scope, so {rel!r} can't be judged")
    names = {mod, PY_ALIAS.get(mod.lower(), mod)} if lang == "python" else {mod}
    for name in names:
        pat = re.compile(r"(?i)(?<![\w.-])" + re.escape(name).replace(r"\-", "[-_.]") + r"(?![\w.-])")
        for m, text in manifest_text.items():
            base = m.rsplit("/", 1)[-1]
            same = (lang == "python" and (base == "pyproject.toml" or base.startswith("requirements"))
                    or lang == "js" and base == "package.json" or lang == "go" and base == "go.mod"
                    or lang == "ruby" and base == "Gemfile" or lang == "rust" and base == "Cargo.toml")
            if same and pat.search(text):
                fail(f"{mod!r} is named in {m!r}, so it is declared, not undeclared")
