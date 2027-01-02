"""replace-preview's checker: the replacement is run again over each scanned file, and the diff, counts and files must match."""
import difflib
import re

from cardkit import fail, read_input

inp = read_input()
facts, pattern, replacement, root, files = (inp["facts"], inp["inputs"]["pattern"], inp["inputs"]["replacement"],
                                            inp["inputs"]["root"], sorted(inp["files"]))
if not isinstance(facts, dict):
    fail("the report isn't an object")
rx = re.compile(pattern)


def lines_of(text):
    out, cur = [], ""
    for ch in text:
        cur += ch
        if ch == "\n":
            out.append(cur)
            cur = ""
    if cur:
        out.append(cur)
    return out


diff, diff_total, by_file, changes, changed, scanned, skipped = [], 0, [], 0, 0, 0, 0
for rel in files:
    raw = open(rel, "rb").read()
    if b"\x00" in raw:
        skipped += 1
        continue
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        skipped += 1
        continue
    scanned += 1
    new, count = rx.subn(replacement, text)
    if not count:
        continue
    changes += count
    by_file.append({"file": rel, "replacements": count})
    if new == text:
        continue
    changed += 1
    for line in difflib.unified_diff(lines_of(text), lines_of(new), fromfile="a/" + rel, tofile="b/" + rel, n=1):
        if not line.endswith("\n"):
            line += "\n\\ No newline at end of file\n"
        diff_total += 1
        if len(diff) < 400:
            diff.append(line)
want = {
    "pattern": pattern, "replacement": replacement, "root": root, "written": False, "scanned": scanned,
    "skipped_non_text": skipped, "files_changed": changed, "replacements": changes,
    "by_file": by_file[:100], "omitted_files": max(0, len(by_file) - 100),
    "diff": "".join(diff), "diff_lines": diff_total, "omitted_diff_lines": diff_total - len(diff),
}
bad = sorted(k for k in want if facts.get(k) != want[k])
if bad:
    fail(f"the preview differs from the files in {', '.join(bad)}; the files give "
         f"{str({k: want[k] for k in bad})[:400]}")
