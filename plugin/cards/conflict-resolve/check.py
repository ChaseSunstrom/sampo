"""conflict-resolve's checker: the file is the original with exactly the chosen side (or replacement) in each named hunk, and
the hunks it names as left still carry their markers. The hunks are re-read here with a regex, not the generator's scan."""
import re

from cardkit import fail, orig, read_input, source

inp = read_input()
args = inp["inputs"]
path = args["path"]
if inp["changed"] != [path] or inp["created"]:
    fail(f"the card changed {inp['changed'] + inp['created']}, not just {path}")
old, new = orig(inp, path), source(path)
nl = "\r\n" if "\r\n" in old else "\n"
HUNK = re.compile(r"^<{7}(?=[ \t\r]|$)[^\n]*\n(.*?)(?:^\|{7}(?=[ \t\r]|$)[^\n]*\n.*?)?^={7}(?=[ \t\r]|$)[^\n]*\n(.*?)^>{7}(?=[ \t\r]|$)[^\n]*(?:\n|\Z)",
                  re.S | re.M)
named = {h["n"]: (h["take"], h.get("text")) for h in args.get("hunks", [])}
default = args.get("take")


def side(take, ours, theirs, text):
    if take == "ours":
        return ours
    if take == "theirs":
        return theirs
    if take == "both":
        return ours + theirs
    if take == "both_reversed":
        return theirs + ours
    t = (text or "").replace("\r\n", "\n")
    if t.endswith("\n"):
        t = t[:-1]
    return "".join(x + nl for x in t.split("\n")) if text else ""


want, pos, left = "", 0, 0
for k, m in enumerate(HUNK.finditer(old), 1):
    want += old[pos:m.start()]
    pos = m.end()
    take, text = named.get(k, (default, None))
    if take is None:
        left += 1
        want += m.group(0)
    else:
        want += side(take, m.group(1), m.group(2), text)
want += old[pos:]
markers = sum(1 for ln in new.split("\n") if re.match(r"(?:<{7}|>{7})(?=[ \t\r]|$)", ln))  # a bare ======= is also a setext underline: not counted
if want != new:
    fail(f"{path} should be the original with the chosen sides and {left} hunk(s) left, and it is not "
         f"({markers} marker line(s) in it)")
if left == 0 and markers:  # the user's guarantee: a fully resolved file holds no conflict marker, stray ones included
    fail(f"{path} has no hunk left to keep, yet {markers} marker line(s) remain in it")
