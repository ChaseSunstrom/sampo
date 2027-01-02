"""md-broken-file-links: relative file links and image paths in the Markdown files of a scope whose target is missing.
A target is judged only when it would have been in the scope had it existed (it matches the root glob): a target outside
that scope is counted as not judged, since the card cannot see those files. Web addresses, anchors and mail links are
left out; a target that climbs out of the worktree is not judged."""
import fnmatch
import posixpath
import re
import urllib.parse

from cardkit import emit, fail, read_input, time_limit

BROKEN_CAP = 100  # broken links the facts keep (the rest are counted in omitted_broken)
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
CODE_SPAN = re.compile(r"`+[^`]*`+")
INLINE_LINK = re.compile(r"\]\(\s*(?:<([^<>]*)>|([^)\s]*))(?:\s+(?:\"[^\"]*\"|'[^']*'|\([^)]*\)))?\s*\)")
REF_DEF = re.compile(r"^ {0,3}\[[^\]]+\]:\s*<?([^\s>]+)")
SCHEME = re.compile(r"^[A-Za-z][A-Za-z0-9+.-]*:")


def md_lines(text):
    """(line number, text) of each line outside fenced code, with inline code spans blanked."""
    out, fence = [], None
    for n, raw in enumerate(text.split("\n"), 1):
        line = raw[:-1] if raw.endswith("\r") else raw
        m = FENCE.match(line)
        if fence is not None:
            if m and m.group(1)[0] == fence[0] and len(m.group(1)) >= len(fence) and line.strip() == m.group(1):
                fence = None
            continue
        if m:
            fence = m.group(1)
            continue
        out.append((n, CODE_SPAN.sub(lambda s: " " * len(s.group(0)), line)))
    return out


inp = read_input()
root, files = inp["inputs"]["root"], sorted(inp["files"])
if not files:
    fail(f"root {root!r} matches no file here: name a folder such as docs, a glob such as docs/*.md, or * for the tree")
have = set(files)
dirs = set()
for rel in files:
    parts = rel.split("/")
    dirs.update("/".join(parts[:i]) for i in range(1, len(parts)))


def in_scope(target):
    return fnmatch.fnmatchcase(target, root) or fnmatch.fnmatchcase(target, root + "/*")


def resolve(dest, md_rel):
    """The worktree path a link names, or None when the link is not a file link (web, anchor, mail, empty)."""
    dest = urllib.parse.unquote(dest)
    if not dest or dest.startswith("#") or SCHEME.match(dest) or dest.startswith("//"):
        return None
    path = dest.split("#", 1)[0].split("?", 1)[0]
    if not path:
        return None
    if path.startswith("/"):
        return posixpath.normpath(path.lstrip("/"))
    return posixpath.normpath(posixpath.join(posixpath.dirname(md_rel), path))


time_limit(20, f"the scan of {root!r} ran past 20 s (a very long line of brackets takes it); name fewer or smaller files")
broken, broken_total, judged, unjudged, external, md_files, skipped = [], 0, 0, 0, 0, 0, 0
for rel in files:
    if not rel.lower().endswith(".md"):
        continue
    with open(rel, "rb") as f:
        data = f.read()
    if b"\x00" in data:
        skipped += 1
        continue
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        skipped += 1
        continue
    md_files += 1
    for n, line in md_lines(text):
        dests = [m.group(1) if m.group(1) is not None else m.group(2) for m in INLINE_LINK.finditer(line)]
        d = REF_DEF.match(line)
        if d:
            dests.append(d.group(1))
        for dest in dests:
            if dest and SCHEME.match(dest):
                external += 1
                continue
            target = resolve(dest, rel)
            if target is None:
                continue
            if target == ".." or target.startswith("../"):
                unjudged += 1
                continue
            judged += 1
            if target == "." or target in have or target in dirs:
                continue
            if in_scope(target):
                broken_total += 1
                if len(broken) < BROKEN_CAP:
                    broken.append({"file": rel, "line": n, "target": urllib.parse.unquote(dest)[:200]})
            else:
                unjudged += 1
                judged -= 1
if md_files == 0:
    fail(f"root {root!r} holds no Markdown file here (skipped {skipped} non-text): name a folder of .md files such as docs")
emit({
    "root": root, "md_files": md_files, "skipped_non_text": skipped, "links_judged": judged,
    "broken": broken, "omitted_broken": broken_total - len(broken), "not_judged": unjudged,
    "external": external,
})
