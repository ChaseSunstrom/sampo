"""md-word-counts's checker: the fenced blocks are blanked out of each file first, then the sections and words are counted
again, and the report must match exactly."""
import re

from cardkit import fail, read_input

FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
HEAD = re.compile(r"^ {0,3}#{1,6}(?=[ \t]|$)(.*)$")


def blank_fences(text):
    """The text's lines with every fenced block empty, by gen.py's rule: a fence closes on a line of only its own
    character, at least as many as opened it; one never closed runs to the end."""
    out, fence = [], None
    for raw in text.split("\n"):
        line = raw.rstrip("\r")
        opens = FENCE.match(line)
        if fence is not None:
            run = line.strip()
            if opens and set(run) == {fence[0]} and len(run) >= len(fence):
                fence = None
            out.append("")
        elif opens:
            fence = opens.group(1)
            out.append("")
        else:
            out.append(line)
    return out


inp = read_input()
facts, root, files = inp["facts"], inp["inputs"]["root"], sorted(inp["files"])
rows, md, skipped, total, sections = [], 0, 0, 0, 0
for rel in files:
    if not rel.lower().endswith(".md"):
        continue
    raw = open(rel, "rb").read()
    if b"\x00" in raw:
        skipped += 1
        continue
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        skipped += 1
        continue
    md += 1
    found = []  # [line, title, words]
    for n, line in enumerate(blank_fences(text), 1):
        h = HEAD.match(line)
        if h:
            title = re.sub(r"[ \t]+#+[ \t]*$", "", h.group(1).strip()).strip() or "(empty heading)"
            found.append([n, title, 0])
            continue
        count = sum(1 for tok in line.split() if re.search(r"[^\W_]", tok))
        if not found:
            found.append([1, "(before the first heading)", 0])
        found[-1][2] += count
    if found and found[0][1] == "(before the first heading)" and found[0][2] == 0:
        found = found[1:]
    for n, title, count in found:
        sections += 1
        total += count
        rows.append({"file": rel, "line": n, "heading": title[:80], "words": count})
if md == 0:
    fail(f"root {root!r} holds no Markdown file here (skipped {skipped} non-text): name a folder of .md files such as docs")
rows.sort(key=lambda r: (-r["words"], r["file"], r["line"]))
want = {"root": root, "md_files": md, "skipped_non_text": skipped, "sections": sections, "words_total": total,
        "rows": rows[:200], "omitted_rows": max(0, len(rows) - 200)}
if not isinstance(facts, dict):
    fail("the report isn't an object")
bad = sorted(k for k in want if facts.get(k) != want[k])
if bad:
    fail(f"the report differs from the Markdown files in {', '.join(bad)}; the files give "
         f"{str({k: want[k] for k in bad})[:400]}")
