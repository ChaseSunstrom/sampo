"""text-patch's checker: each file is its original with exactly the stated edits applied in order, and no file outside files
changed. The expected text is rebuilt here from the original, not read from the generator's output."""
import os

from cardkit import fail, orig, read_input, source

inp = read_input()
args = inp["inputs"]
files = [os.path.normpath(f) for f in args["files"]]
changed = {os.path.normpath(x) for x in inp["changed"]}
if inp["created"]:
    fail(f"the card created {inp['created']}: text-patch only edits existing files")
stray = sorted(changed - set(files))
if stray:
    fail(f"the card changed {stray[0]}, which isn't one of files")


def in_eol(s, nl):
    s = s.replace("\r\n", "\n")
    return s.replace("\n", nl) if nl == "\r\n" else s


originals = {rel: orig(inp, rel) for rel in files}
state = dict(originals)
for e in args["edits"]:
    rel = os.path.normpath(e["file"])
    t = state[rel]
    nl = "\r\n" if "\r\n" in originals[rel] else "\n"  # the original's line endings, as gen.py takes them
    if "old" in e:
        old, new = in_eol(e["old"], nl), in_eol(e["new"], nl)
        n = t.count(old)
        if not (n >= 1 if e.get("all") else n == e.get("count", 1)):
            fail(f"{rel}: old has {n} match(es), the call named {'all' if e.get('all') else e.get('count', 1)}")
        state[rel] = t.replace(old, new)
    elif "after" in e:
        anchor, lines = in_eol(e["after"], nl), in_eol(e["insert"], nl)
        if t.count(anchor) != 1:
            fail(f"{rel}: after has {t.count(anchor)} match(es), the call needs one")
        if not lines.endswith("\n"):
            lines += nl
        end = t.index(anchor) + len(anchor)
        cut = end - 1 if anchor.endswith("\n") else t.find("\n", end)
        if cut < 0:
            t += nl
            cut = len(t) - 1
        state[rel] = t[:cut + 1] + lines + t[cut + 1:]
    else:
        add = in_eol(e["append"], nl)
        if not add.endswith("\n"):
            add += nl
        if t and not t.endswith("\n"):
            t += nl
        state[rel] = t + add
for rel in files:
    if rel in changed:
        if source(rel) != state[rel]:
            fail(f"{rel} should be the original with the stated edits applied, and it is not")
    elif state[rel] != originals[rel]:
        fail(f"{rel} should have changed by the stated edits, and was not written")
