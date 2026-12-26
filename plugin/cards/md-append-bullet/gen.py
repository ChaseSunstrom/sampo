"""md-append-bullet: append '- TEXT' as the last bullet of the section under one heading (before the next heading
of any level). Headings inside fenced code blocks don't count."""
import difflib
import re
import sys

from cardkit import eol, fail, read_input, save, source

HEADING = re.compile(r"(#{1,6})[ \t]+(.*?)[ \t]*#*[ \t]*$")


def headings(lines, target):
    """Headings and matching top-level bullets outside code fences."""
    out, bullets, fence = [], set(), None
    for i, ln in enumerate(lines):
        s = ln.strip()
        if s.startswith(("```", "~~~")):
            mark = s[:3]
            fence = None if fence == mark else (fence or mark)
            continue
        m = None if fence else HEADING.match(ln.rstrip("\r\n"))
        if m:
            out.append((i, m.group(2).strip()))
        elif not fence and ln.rstrip() == target:
            bullets.add(i)
    return out, bullets


inp = read_input()["inputs"]
path, want, bullet = inp["path"], inp["heading"].strip(), inp["text"].strip()
text = source(path)
nl = eol(text)
lines = text.splitlines(keepends=True)
if not bullet:
    fail("the bullet needs text")
heads, bullets = headings(lines, "- " + bullet)
found = [i for i, title in heads if title == want]
if not found:
    titles = [title for _, title in heads]
    near = difflib.get_close_matches(want, titles, n=1, cutoff=0.0)
    fail(f"{path} has no heading {want!r}" + (f": did you mean {near[0]!r}?" if near else " (it has none)"))
if len(found) > 1:
    fail(f"{path} has {len(found)} headings {want!r}: name the section some other way")
at = found[0]
end = next((i for i, _ in heads if i > at), len(lines))
if any(at < i < end for i in bullets):
    sys.exit(0)
last = max([i for i in range(at + 1, end) if lines[i].strip()], default=None)
if last is None:  # an empty section: a blank line, then the bullet, right under the heading
    pos, block = at + 1, [nl, f"- {bullet}{nl}"]
else:
    pos, block = last + 1, [f"- {bullet}{nl}"]
if not lines[pos - 1].endswith(("\n", "\r")):
    lines[pos - 1] += nl
lines[pos:pos] = block
save(path, "".join(lines))
