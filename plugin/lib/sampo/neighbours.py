"""Links between the user's own projects (B11): one uses another's words, or keeps a copy of its file. No manifest names such a
link, so each is declared in the machine's state (neighbours.json, a list) and never in a repository: it names private projects.

  {"up": ROOT, "down": ROOT, "kind": "text", "up_files": [...], "down_files": [...], "words": [["in down", "in up"], ...]}
      a word that down's files still hold must have its partner in up's files
  {"up": ROOT, "down": ROOT, "kind": "copy", "up_files": [ONE], "down_files": [ONE], "own": [N, M]}
      but for the N lines the copying takes away and the M it adds, both files hold the same lines

outsideeyes reads the links of the project it sweeps, at either end. It only reads files: no test of another project runs and
nothing is written there. What can't be read is "unknown", never "broken"."""
import collections
import glob
import json
import os

from sampo import core as c

FILE = "neighbours.json"
BYTES = 8 << 20  # read of one file
SHOWN = 3


def declared():
    """The declared links; a missing or damaged file gives none."""
    try:
        with open(os.path.join(c.state_dir(), FILE), encoding="utf-8") as f:
            rows = json.load(f)
    except (OSError, ValueError):
        return []
    return [r for r in rows if isinstance(r, dict)] if isinstance(rows, list) else []


def _text(root, files):
    """The files' text in one piece; LookupError names the first pattern that finds none."""
    out = []
    for rel in files:
        if os.path.isabs(rel) or ".." in rel.split("/"):
            raise LookupError(f"{rel} is no path inside its project")
        found = sorted(glob.glob(os.path.join(glob.escape(root), rel)))
        if not found:
            raise LookupError(f"{rel} is not there")
        for path in found:
            with c.open_regular(path) as f:
                out.append(f.read(BYTES).decode("utf-8", "replace"))
    return "\n".join(out)


def _lines(text):
    return collections.Counter(x for x in map(str.strip, text.splitlines()) if x)


def check(link):
    """(state, reason) of one link: ok, broken or unknown."""
    try:
        up, down = _text(link["up"], link["up_files"]), _text(link["down"], link["down_files"])
        there, here = " and ".join(link["up_files"]), " and ".join(link["down_files"])
        if link["kind"] == "text":
            gone = [a for a, b in link["words"] if a in down and b not in up]
            return ("broken", f"{here} still name {', '.join(gone[:SHOWN])}, which {there} no longer has") if gone else ("ok", "")
        if link["kind"] == "copy":
            lost, own = (_lines(up) - _lines(down)).total() - link["own"][0], (_lines(down) - _lines(up)).total() - link["own"][1]
            if own > 0:
                return "broken", (f"{here} has {own} line(s) that {there} lacks: the next copy would take them away")
            return ("broken", f"{there} has {lost} line(s) that its copy {here} lacks") if lost > 0 else ("ok", "")
        return "unknown", f"no such kind of link: {link['kind']}"
    except (OSError, LookupError, TypeError, ValueError) as e:
        return "unknown", c.fit(c.plain(str(e)), 120)


def _private(root):
    p = c.find_project(root, create=False)
    return bool(p and c.read_meta(p).get("sensitive"))


def of(p):
    """{links, unknown, broken: [{key, with, why}]} of the links that have p at one end. A sensitive project at the other end is
    left out: no task of p may name it."""
    root, out = os.path.realpath(p.root), {"links": 0, "unknown": 0, "broken": []}
    for link in declared():
        ends = [os.path.realpath(str(link.get(k) or "")) for k in ("up", "down")]
        if root not in ends or not all(map(os.path.isabs, (str(link.get(k) or "") for k in ("up", "down")))):
            continue
        other = ends[1] if ends[0] == root else ends[0]
        if _private(other):
            continue
        state, why = check(link)
        out["links"] += 1
        out["unknown"] += state == "unknown"
        if state == "broken":
            names = [os.path.basename(x) for x in ends]
            out["broken"].append({"key": "-".join((*names, link["kind"])), "with": os.path.basename(other),
                                  "why": f"{names[1]} uses {names[0]}: {why}"})
    return out
