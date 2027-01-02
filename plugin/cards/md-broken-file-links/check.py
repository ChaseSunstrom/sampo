"""md-broken-file-links's checker: every broken link is found again from the Markdown text, and the counts agree."""
import fnmatch
import posixpath
import re
import urllib.parse

from cardkit import fail, read_input

INLINE_LINK = re.compile(r"\]\(\s*(?:<([^<>]*)>|([^)\s]*))(?:\s+(?:\"[^\"]*\"|'[^']*'|\([^)]*\)))?\s*\)")
DEF = re.compile(r"^ {0,3}\[[^\]]+\]:\s*<?([^\s>]+)")
SCHEME = re.compile(r"^[A-Za-z][A-Za-z0-9+.-]*:")
CODE = re.compile(r"`+[^`]*`+")


def visible(text):
    """Lines of the text outside fenced blocks, as (number, line), code spans blanked."""
    out, fence = [], ""
    for n, raw in enumerate(text.split("\n"), 1):
        line = raw[:-1] if raw.endswith("\r") else raw
        s = line.lstrip(" ")
        indented = len(line) - len(s) <= 3
        if fence:
            t = s.rstrip()
            if indented and t and set(t) == {fence[0]} and len(t) >= len(fence):
                fence = ""
            continue
        if indented and s[:3] in ("```", "~~~"):
            fence = s[:len(s) - len(s.lstrip(s[0]))]
            continue
        out.append((n, CODE.sub(lambda m: " " * len(m.group(0)), line)))
    return out


inp = read_input()
facts, root, files = inp["facts"], inp["inputs"]["root"], sorted(inp["files"])
have = set(files)
dirs = {"/".join(f.split("/")[:i]) for f in files for i in range(1, f.count("/") + 1)}


def scoped(t):
    return fnmatch.fnmatchcase(t, root) or fnmatch.fnmatchcase(t, root + "/*")


broken, total, judged, unjudged, external, md, skipped = [], 0, 0, 0, 0, 0, 0
for rel in files:
    if not rel.lower().endswith(".md"):
        continue
    raw = open(rel, "rb").read()
    try:
        if b"\x00" in raw:
            raise ValueError
        text = raw.decode("utf-8")
    except ValueError:
        skipped += 1
        continue
    md += 1
    for n, line in visible(text):
        dests = [m.group(1) if m.group(1) is not None else m.group(2) for m in INLINE_LINK.finditer(line)]
        dests += [m.group(1) for m in [DEF.match(line)] if m]
        for dest in dests:
            if not dest:
                continue
            if SCHEME.match(dest) or dest.startswith("//"):
                external += 1
                continue
            plain = urllib.parse.unquote(dest)
            path = plain.split("#")[0].split("?")[0]
            if not path or path.startswith("#"):
                continue
            t = posixpath.normpath(path.lstrip("/")) if path.startswith("/") \
                else posixpath.normpath(posixpath.join(posixpath.dirname(rel), path))
            if t == ".." or t.startswith("../"):
                unjudged += 1
                continue
            if t == "." or t in have or t in dirs:
                judged += 1
            elif scoped(t):
                judged += 1
                total += 1
                if len(broken) < 100:
                    broken.append({"file": rel, "line": n, "target": plain[:200]})
            else:
                unjudged += 1
if md == 0:
    fail(f"root {root!r} holds no Markdown file here (skipped {skipped} non-text): name a folder of .md files such as docs")
want = {"root": root, "md_files": md, "skipped_non_text": skipped, "links_judged": judged, "broken": broken,
        "omitted_broken": total - len(broken), "not_judged": unjudged, "external": external}
if not isinstance(facts, dict):
    fail("the report isn't an object")
bad = sorted(k for k in want if facts.get(k) != want[k])
if bad:
    fail(f"the report differs from the Markdown files in {', '.join(bad)}; the files give "
         f"{str({k: want[k] for k in bad})[:400]}")
