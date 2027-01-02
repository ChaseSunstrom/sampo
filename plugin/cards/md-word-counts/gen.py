"""md-word-counts: the words under each heading of the Markdown files of a scope, the heading line and fenced code blocks
left out, sections listed from most to fewest words. A word is a whitespace-separated token with a letter or a digit.
A section runs to the next heading of any level, so a parent heading counts only its own text. Text before the first
heading is listed as a section only when it has words."""
import re

from cardkit import emit, fail, read_input

ROWS = 200  # sections the facts keep, the most words first (the totals are exact)
TITLE = 80  # characters of a heading the facts keep
HEADING = re.compile(r"^ {0,3}(#{1,6})(?=[ \t]|$)(.*)$")
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
WORD = re.compile(r"[^\W_]")


def sections_of(text):
    """[(line, heading, words)] of one file's text, in file order; the first entry is the text before any heading."""
    out, fence = [], None
    line_no, title, start, words = 1, "", 1, 0
    for n, raw in enumerate(text.split("\n"), 1):
        line = raw[:-1] if raw.endswith("\r") else raw
        if fence is not None:
            run = line.strip()
            if FENCE.match(line) and run and set(run) == {fence[0]} and len(run) >= len(fence):
                fence = None
            continue
        fm = FENCE.match(line)
        if fm:
            fence = fm.group(1)
            continue
        hm = HEADING.match(line)
        if hm:
            if title or words:
                out.append((start, title or "(before the first heading)", words))
            title = re.sub(r"[ \t]+#+[ \t]*$", "", hm.group(2).strip()).strip() or "(empty heading)"
            start, words = n, 0
            continue
        words += sum(1 for tok in line.split() if WORD.search(tok))
    if title or words:
        out.append((start, title or "(before the first heading)", words))
    return out


inp = read_input()
root, files = inp["inputs"]["root"], sorted(inp["files"])
if not files:
    fail(f"root {root!r} matches no file here: name a folder such as docs, a glob such as docs/*.md, or * for the tree")
rows, md_files, skipped, total_words, sections = [], 0, 0, 0, 0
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
    for line_no, title, count in sections_of(text):
        sections += 1
        total_words += count
        rows.append({"file": rel, "line": line_no, "heading": title[:TITLE], "words": count})
if md_files == 0:
    fail(f"root {root!r} holds no Markdown file here (skipped {skipped} non-text): name a folder of .md files such as docs")
rows.sort(key=lambda r: (-r["words"], r["file"], r["line"]))
emit({
    "root": root, "md_files": md_files, "skipped_non_text": skipped, "sections": sections,
    "words_total": total_words, "rows": rows[:ROWS], "omitted_rows": max(0, len(rows) - ROWS),
})
