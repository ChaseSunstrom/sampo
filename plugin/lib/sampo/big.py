"""T-4221 (big tiers part B, T-4219): a big task (tier XL, HUGE or GIANT) cannot start until its brief holds a full plan
whose structure code checks, and one verb turns that plan into child tasks.

The plan is three sections of the brief: Design (the interfaces and decisions every child relies on), Breakdown (one
block per child) and Integration (the criteria that hold once the children are in). The Breakdown is plain lines, no
JSON, so a person, a small model and a diff all read it:

    [c1] Title of the child
    type: FEATURE            # the parent's type when left out
    tier: M                  # S or M; a GIANT's milestone is XL or HUGE and gets `outcome:` instead of the rest
    files: lib/a.py, tests/test_a.py
    after: c0, c2            # keys that must land first
    covers: 1, 2             # numbers of the parent's criteria this child delivers
    criterion: what is true when it is done :: a command that fails when it is not
    step: what to do first

sampo big plan ID writes the empty skeleton, sampo big check ID reports what is wrong and how to fix it, sampo big expand
ID makes the children (split's child path, idempotent). core.plan_gaps asks gate_gaps, so focus, a lane and the next
action all refuse a big task whose plan has problems. Nothing here calls a model: the plan is checked by code (models
advise, proof decides)."""
import contextlib
import fnmatch
import functools
import hashlib
import json
import os
import posixpath
import re
import shlex
import sys
import textwrap
from collections import Counter

from sampo import core as c

WINDOW = {"XL": (3, 8), "HUGE": (9, 25)}  # the children a tier holds; GIANT: 2+ milestones, no top
LEAF_TIERS = ("S", "M")
MILESTONE_TIERS = ("XL", "HUGE")
MAX_BLOCKS = 200
SHOWN = 3  #the gate names this many problems, then counts the rest
SECTIONS = ("Design", "Breakdown", "Integration")
KEYS = {"type", "tier", "files", "after", "covers", "criterion", "step", "outcome", "folds"}
MILESTONE_KEYS = {"tier", "after", "covers", "outcome", "folds"}
INTEGRATION_KEYS = {"criterion", "covers"}
_HEAD = re.compile(r"^\[([A-Za-z][\w-]*)\]\s+(\S.*)$")
_LINE = re.compile(r"^([A-Za-z]+):\s*(.*)$")
_CHILDREN = re.compile(r"^(\S+) → (T-\d+)\b.*?\(block ([0-9a-f]{8})\)\s*$")
_INHERIT = re.compile(r"^(?:CONTEXT|MUST|NEVER|CONSTRAINT):", re.I)
_COMMENT = re.compile(r"(?:^|\s)#.*$")  # an inline `# note` on a type, tier, files, after or covers line
_BAD_FILE = re.compile(r"[()]|^/|\.\.|^[*?\[]")  # T-8994 review: a glob must start with a name, or `*` covers every file
_FOLDED = re.compile(r"^[-*]\s*(T-\d+)\b(.*)$")  # T-4246: a line of the Folded section
_ANSWER = re.compile(r"→\s*not doing:\s*\S")  # ... answered: that ask will not be done, and says why
_KEY = re.compile(r"[A-Za-z][\w-]*")


def _norm(path):
    n = posixpath.normpath(re.sub(r"^(?:\./)+", "", path))
    return n[2:] if n.startswith("./") else n


def _seg_clash(x, y):
    """T-14866: can two path segments (each maybe a glob) name the same name? A literal is matched as a glob; two globs
    clash unless their literal prefixes or suffixes conflict. A bracket class is unclear, so it clashes."""
    if x == y:
        return True
    wild = lambda s: any(ch in s for ch in "*?[")
    if not wild(x) and not wild(y):
        return False  # two different literal names
    if not wild(x) or not wild(y):
        return fnmatch.fnmatchcase(x, y) if wild(y) else fnmatch.fnmatchcase(y, x)
    if "[" in x or "[" in y:
        return True
    head = lambda s: re.split(r"[*?]", s, maxsplit=1)[0]
    tail = lambda s: re.split(r"[*?]", s)[-1]
    if not (head(x).startswith(head(y)) or head(y).startswith(head(x))):
        return False
    return tail(x).endswith(tail(y)) or tail(y).endswith(tail(x))


def _path_clash(xs, ys):
    """T-14866: whether two split paths can name the same file: `**` matches any number of segments (none too)."""
    if not xs or not ys:
        return all(s == "**" for s in (xs or ys))
    if xs[0] == "**":
        return _path_clash(xs[1:], ys) or _path_clash(xs, ys[1:])
    if ys[0] == "**":
        return _path_clash(xs, ys[1:]) or _path_clash(xs[1:], ys)
    return _seg_clash(xs[0], ys[0]) and _path_clash(xs[1:], ys[1:])


def _clash(a, b):
    """True when two `files` entries can name the same file: equal after normalising, one a directory holding the
    other, or globs that can match one name (segment by segment, T-14866). Case is never folded."""
    a, b = _norm(a), _norm(b)
    if a == b or a == "." or b == "." or b.startswith(a + "/") or a.startswith(b + "/"):
        return True
    return _path_clash(a.split("/"), b.split("/"))


def _problem(block, problem, fix):
    return {"block": block, "problem": problem, "fix": fix}


def _words(text):
    return [w for w in re.split(r"[,\s]+", text or "") if w]


def _numbers(text, block, problems):
    out = []
    for w in _words(text):
        m = re.fullmatch(r"(\d{1,3})(?:-(\d{1,3}))?", w)
        if not m:
            problems.append(_problem(block, f"covers {w!r} is not a criterion number",
                                     "write the numbers of the parent's criteria: covers: 1, 2 or 1-3"))
            continue
        lo, hi = int(m.group(1)), int(m.group(2) or m.group(1))
        out += range(lo, min(max(hi, lo), lo + 200) + 1)
    return out


def parse_blocks(text, integration=False):
    """([block dicts], [problems]) from a Breakdown (or, integration=True, an Integration) section. Blank lines and
    lines starting with # are skipped; any other line that isn't `key: value` under a [key] Title head is a problem."""
    blocks, problems, cur, seen = [], [], None, set()
    if integration:
        cur = {"key": "Integration", "title": "", "criteria": [], "covers": [], "line": 0}
        blocks.append(cur)
    for n, raw in enumerate((text or "").splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if m := (None if integration else _HEAD.match(line)):
            key = m.group(1)
            if len(blocks) >= MAX_BLOCKS:  # the wave and cycle walks are quadratic: a plan this long is split, not checked
                problems.append(_problem("Breakdown", f"more than {MAX_BLOCKS} blocks (line {n})", "a plan this size is "
                                         "several GIANT milestones, each with its own plan"))
                break
            if key in seen:
                problems.append(_problem(key, f"the key {key} is used twice (line {n})", "give each child its own key"))
            seen.add(key)
            cur = {"key": key, "title": c.plain(m.group(2)).strip(), "type": "", "tier": "", "files": [], "after": [],
                   "covers": [], "criteria": [], "steps": [], "outcome": "", "folds": [], "line": n}
            blocks.append(cur)
            continue
        m = _LINE.match(line)
        where = cur["key"] if cur else "Breakdown"
        allowed = INTEGRATION_KEYS if integration else KEYS
        if not cur:
            problems.append(_problem(where, f"line {n} sits outside any block: {c.fit(line, 60)!r}",
                                     "start each child with [key] Title, e.g. [c1] Parser"))
        elif not m or m.group(1).lower() not in allowed:
            problems.append(_problem(where, f"line {n} isn't understood: {c.fit(line, 60)!r}",
                                     "use only " + ", ".join(sorted(allowed)) + " lines, one 'key: value' each"))
        else:
            k, v = m.group(1).lower(), m.group(2).strip()
            if k in ("type", "tier", "files", "after", "covers", "folds"):  # a criterion's command or a step may hold ' #'
                v = _COMMENT.sub("", v).strip()
            if k == "criterion":
                cur["criteria"].append(c.split_verify(v))
            elif k == "step":
                cur["steps"].append(v)
            elif k == "covers":
                cur["covers"] += _numbers(v, where, problems)
            elif k in ("files", "after", "folds"):
                cur[k] += _words(v)
                for w in (_words(v) if k == "files" else []):
                    if _BAD_FILE.search(w):
                        problems.append(_problem(where, f"files token {w!r} is not a path inside the repo",
                                                 "write a relative path or glob without parentheses, a leading / or .., "
                                                 "or a leading wildcard (lib/*.py, not *.py)"))
            elif k in ("tier", "type"):
                cur[k] = v.upper()
            else:
                cur[k] = v
    return blocks, problems


def _empty(text):
    return not any(l.strip() and not l.strip().startswith("#") for l in (text or "").splitlines())


def _nothing(name, text, usual):
    """The problem of a section nothing is read from: `usual`, or that its lines are all # lines, which are ignored."""
    if not _empty(text) or _unwritten(name, text):
        return usual
    return f"every {name} line starts with #, and those are ignored: write them without it"


def _unwritten(name, text):
    """True for a section with nothing the user wrote: blank, or exactly the guide the skeleton wrote. A '#' line the
    user wrote is content (T-7290): only the sampo guide, a comment-only text, is replaced by a plan file."""
    guides = {"Design": (GUIDE_DESIGN,), "Breakdown": (GUIDE_BREAKDOWN, GUIDE_GIANT), "Integration": (GUIDE_INTEGRATION,)}
    def bare(t):  # a brief may hold the guide as it was before its list of types changed
        return re.sub(r"(?m)^# type: .*$", "", t).strip()
    t = (text or "").strip()
    return not t or bare(t) in [bare(g) for g in guides.get(name, ())]


def folded(b):
    """T-4246: {task id: (the rest of its line, answered)} from the Folded section, in order: `- T-12: its ask (why)`; a
    folded ask that will not be done is answered in place with `→ not doing: why`. The first line of an id stands."""
    out = {}
    for line in b.section("Folded").splitlines():
        if (m := _FOLDED.match(line.strip())) and m.group(1) not in out:
            out[m.group(1)] = (m.group(2).lstrip(": ").strip(), bool(_ANSWER.search(m.group(2))))
    return out


def waves(blocks):
    """([[keys of one wave]], [keys left in a cycle]): a block's wave is one past the highest wave of its `after`. The
    order and the cycle find are core's (_topo, _cycles), so a plan and the queue agree on what a cycle is."""
    keys = [x["key"] for x in blocks]
    pos = {k: (i,) for i, k in enumerate(keys)}
    deps = {b["key"]: [a for a in b["after"] if a in pos and a != b["key"]] for b in blocks}
    order, left = c._topo(keys, deps, pos, {}, 0)
    level = {}
    for k in order:
        level[k] = 1 + max((level[d] for d in deps[k]), default=-1)
    out = []
    for k in order:
        while len(out) <= level[k]:
            out.append([])
        out[level[k]].append(k)
    return out, left


def _possible_overlaps(blocks):
    """T-4304: index the path components before a glob. Two scopes can overlap only when
    one such path contains the other. The normal clash check still decides each candidate."""
    owners = {}
    for i, block in enumerate(blocks):
        for token in block["files"]:
            path = _norm(token)
            if wild := re.search(r"[?*\[]", path):
                path = path[:wild.start()].rpartition("/")[0] or "."
            owners.setdefault(path, set()).add(i)
    pairs = [set() for _ in blocks]
    for path, own in owners.items():
        near = own.copy()
        while path != ".":
            path = path.rpartition("/")[0] or "."
            near.update(owners.get(path, ()))
        for i in own:
            for j in near:
                if i != j:
                    pairs[min(i, j)].add(max(i, j))
    return pairs


def _shared(blocks):
    """A problem per pair of children that own overlapping files with no `after` path between them (either way, through
    any number of others): lanes order by depends_on alone, so such a pair can run at once whatever its wave."""
    deps = {x["key"]: {a for a in x["after"] if a != x["key"]} for x in blocks}
    below = {}

    def reach(k):  # every key k waits on, however far round (the graph has no cycle here)
        if k not in below:
            below[k] = set()
            for d in deps.get(k, ()):
                below[k] |= {d} | reach(d)
        return below[k]
    out = []
    for i, candidates in enumerate(_possible_overlaps(blocks)):
        x = blocks[i]
        for j in sorted(candidates):
            y = blocks[j]
            if x["key"] in reach(y["key"]) or y["key"] in reach(x["key"]):  # ordered: no file clash to look for
                continue
            hit = next(((f, g) for f in x["files"] for g in y["files"] if _clash(f, g)), None)
            if hit:
                f, g = hit
                what = _norm(f) if _norm(f) == _norm(g) else f"{f} ({g} in {y['key']})"
                out.append(_problem(x["key"], f"shares {what} with {y['key']}: neither waits on the other, so they could "
                                    f"run at once", f"order them (after: {x['key']} on {y['key']}) or give the file to one of them"
                                    f", or split the file"))
    return out


def _fit_tier(n):
    return "L" if n < WINDOW["XL"][0] else "XL" if n <= WINDOW["XL"][1] else "HUGE" if n <= WINDOW["HUGE"][1] else "GIANT"


def analyse(b, root="."):
    """The plan's structure as {"ok", "problems", "warnings", "waves", "blocks", "giant"}; each problem names the
    block and the fix. Read-only: b is the parent's brief."""
    giant, tier = b.tier == "GIANT", b.tier
    problems, warns = [], []
    design, bd, integ = (b.section(s) for s in SECTIONS)
    if _empty(design):
        problems.append(_problem("Design", _nothing("Design", design, "the Design section is empty"),
                                 f"write the interfaces and decisions every child relies on: sampo big plan {b.id} shows the shape"))
    blocks, perr = parse_blocks(bd)
    problems += perr
    if not blocks and not perr:
        problems.append(_problem("Breakdown", _nothing("Breakdown", bd, "the Breakdown has no blocks"),
                                 f"one [key] Title block per child: sampo big plan {b.id} shows the shape"))
    ib, ierr = parse_blocks(integ, integration=True)
    problems += ierr
    icrit = ib[0]["criteria"] if ib else []
    if _empty(integ):
        problems.append(_problem("Integration", _nothing("Integration", integ, "the Integration section is empty"),
                                 "add 'criterion: what holds once every child is in :: a command that can fail'"))
    elif not icrit:
        problems.append(_problem("Integration", "no Integration criterion", "add 'criterion: what holds once every child is "
                                 "in :: a command that can fail'"))
    for text, verify in icrit:
        problems += _weak("Integration", text, verify, root)
    keys = {x["key"] for x in blocks}
    for x in blocks:
        k = x["key"]
        for a in x["after"]:
            if a == k:
                problems.append(_problem(k, "it waits on itself", f"drop {a} from its after line"))
            elif a not in keys:
                problems.append(_problem(k, f"after names {a}, which is no block", f"use a key from the Breakdown "
                                         f"({', '.join(sorted(keys))}) or drop it"))
        if giant:
            if x["tier"] not in MILESTONE_TIERS:
                problems.append(_problem(k, f"tier {x['tier'] or 'unset'} is not XL or HUGE", "a GIANT's milestone is an "
                                         "XL or HUGE task with its own plan: write 'tier: XL' or 'tier: HUGE'"))
            if not x["outcome"]:
                problems.append(_problem(k, "the milestone has no outcome", "add 'outcome: what is true when it lands'"))
            if x["files"] or x["criteria"] or x["steps"] or x["type"]:
                problems.append(_problem(k, "a milestone takes a title, tier, outcome, after and covers only", "its own "
                                         "plan (sampo big plan) holds the files, criteria and steps"))
            continue
        if x["outcome"]:
            problems.append(_problem(k, "outcome belongs to a GIANT's milestone", "write criterion lines instead"))
        if x["type"] and x["type"] not in c.TYPES:
            problems.append(_problem(k, f"type {x['type']} is none of {', '.join(c.TYPES)}", "use one of those or leave it out"))
        if x["tier"] in LEAF_TIERS:
            pass
        elif c.at_least(x["tier"], "L"):
            problems.append(_problem(k, f"tier {x['tier']} is above M: a child must be S or M", f"split {k} into smaller "
                                     "blocks, or move it up to the plan's own tier"))
        else:
            problems.append(_problem(k, f"tier {x['tier'] or 'unset'} is not S or M", "write 'tier: S' or 'tier: M'"))
        if not x["files"]:
            problems.append(_problem(k, "it owns no files", "add 'files: path, path': what it may change"))
        if not x["criteria"]:
            problems.append(_problem(k, "no criterion", "add 'criterion: what is true when done :: a command that can fail'"))
        for text, verify in x["criteria"]:
            problems += _weak(k, text, verify, root)
    problems += _one_check_for_all(blocks)
    problems += _fold_gaps(b, blocks)
    wv, left = waves(blocks)
    if left:
        loops = c._cycles({x["key"]: [a for a in x["after"] if a in left] for x in blocks if x["key"] in left})
        shown = "; ".join(" → ".join(s) for s in loops) or " → ".join(left)
        problems.append(_problem(left[0], f"cycle: {shown}", "no block may wait, however far round, on itself: "
                                 "drop one of those after links"))
    elif not giant:
        problems += _shared(blocks)
    n = len(b.acceptance())
    covered = {m for x in blocks for m in x["covers"]} | {m for x in ib for m in x["covers"]}
    for x in blocks + ib:
        for m in x["covers"]:
            if not 1 <= m <= n:
                problems.append(_problem(x["key"], f"covers {m}, but {b.id} has {n} criteria", "name a criterion number "
                                         "that exists"))
    if blocks and not any(x["covers"] for x in blocks):  # T-4299: Integration may cover a criterion, the children must deliver some
        problems.append(_problem("Breakdown", "no child covers any criterion: every covers line sits in Integration",
                                 "add 'covers: N' to the child that delivers each criterion"))
    for a in b.acceptance():
        if a.n not in covered:
            problems.append(_problem("Breakdown", f"criterion {a.n} ({c.fit(c.strip_verify(a.text), 50)}) is covered by no "
                                     f"child and not by Integration", f"add 'covers: {a.n}' to the child that delivers it, "
                                     "or to the Integration section"))
    if blocks and not perr:
        lo, hi = WINDOW.get(tier, (2, None))
        if len(blocks) < lo or (hi and len(blocks) > hi):
            fit = _fit_tier(len(blocks)) if not giant else "L"
            warns.append(_problem("Breakdown", f"{len(blocks)} {'milestones' if giant else 'children'}, outside {tier}'s "
                                  f"{lo}..{hi or 'many'}", f"that many is a {fit} task's size: re-tier the task, or "
                                  f"{'split' if len(blocks) > (hi or 0) else 'merge'} blocks"))
    return {"ok": not problems, "problems": problems, "warnings": warns, "waves": wv, "blocks": len(blocks),
            "giant": giant}


def _one_check_for_all(blocks):
    """TREE: a block whose every check another block has too can't be judged by itself: 11 of 16 trial plans gave each piece
    "run all tests", so the first one stayed red until the last was done. One check of its own is enough."""
    mine = {x["key"]: {" ".join(v.split()) for _, v in x["criteria"] if v} for x in blocks}
    uses = Counter(v for cmds in mine.values() for v in cmds)
    out = []
    for key, cmds in mine.items():
        if cmds and all(uses[v] > 1 for v in cmds):
            other = next(k for k, theirs in mine.items() if k != key and cmds & theirs)
            out.append(_problem(key, f"it has no check of its own: {c.fit(min(cmds), 60)!r} is {other}'s too",
                                f"give {key} a criterion whose command passes once {key} alone is done"))
    return out


def _fold_gaps(b, blocks):
    """T-4246: nothing folded is lost: every id of the Folded section is named by a block's `folds:` line or answered in
    place (`→ not doing: why`), and every `folds:` id is one that is in the section."""
    fold, named, out = folded(b), set(), []
    for x in blocks:
        for w in x["folds"]:
            if not re.fullmatch(r"T-\d+", w):
                out.append(_problem(x["key"], f"folds {w!r} is not a task id", "write folds: T-12, T-15"))
            elif w not in fold:
                out.append(_problem(x["key"], f"folds {w}, which is not in the Folded section",
                                    f"fold it in first (sampo big fold {b.id} {w}), or drop it from the folds line"))
            else:
                named.add(w)
    for i, (_, answered) in fold.items():
        if i not in named and not answered:
            out.append(_problem("Folded", f"{i} is named by no block", f"add folds: {i} to the block that delivers it, or "
                                "answer it in the Folded section: → not doing: why"))
    return out


# T-4299: a plan's check must be a behaviour check. TREE fault 3: one that only compiles or reads a stray path tells nothing
_BLOCKING = ("can't fail", "reaches a live service", "reads Sampo's state", "only compiles", "reads outside the project")


def _weak(block, text, verify, root):
    if not verify:
        return [_problem(block, f"criterion {c.fit(text, 40)!r} has no verify command", "end it with ' :: <a command that "
                         "fails when the criterion doesn't hold>'")]
    return [_problem(block, f"criterion {c.fit(text, 40)!r}: {w}", "use a command that can fail")
            for w in _weakness(verify, str(root)) if any(k in w for k in _BLOCKING)]


@functools.lru_cache(maxsize=512)
def _weakness(verify, root):
    """lint_verify's verdict, once per command and root in a process: plan_gaps asks on every stage() of a big task."""
    return tuple(c.lint_verify(verify, root))


def gate_gaps(b, root="."):
    """core.plan_gaps's entry: [] for a task that isn't big or was started; else one gap that names the first problems."""
    if not c.is_big(b):
        return []
    if c._started(b):  # a started plan is not re-checked whole, but what was folded in stays accounted for
        got = _fold_gaps(b, parse_blocks(b.section("Breakdown"))[0])
    else:
        got = analyse(b, root)["problems"]
    if not got:
        return []
    shown = "; ".join(f"{x['block']}: {x['problem']}" for x in got[:SHOWN])
    more = f" (+{len(got) - SHOWN} more)" if len(got) > SHOWN else ""
    return [f"a full plan ({shown}{more}; sampo big check {b.id} says how to fix each)"]


L_PARTS = 2  # an L is at most this many child-sized parts; a third makes it an XL (T-4219 part A)


def too_big_gap(b):
    """T-6655: [one gap] when an L task's Breakdown holds more than L_PARTS blocks, else []. Only blocks are counted
    (parse_blocks stops at MAX_BLOCKS and its problems are the big gate's to report, not an L's)."""
    if b.tier != "L" or _empty(b.section("Breakdown")):
        return []
    n = len(parse_blocks(b.section("Breakdown"))[0])
    if n <= L_PARTS:
        return []
    return [f"{n} child-sized parts in its Breakdown: an L has at most {L_PARTS}, so make it big "
            f"(sampo task set {b.id} tier=XL), then sampo big check {b.id}"]


def next_line(b):
    """The next action for a big task whose plan has problems ('' when it has none)."""
    if not gate_gaps(b):
        return ""
    if all(_empty(b.section(s)) for s in SECTIONS):
        return f"{b.id}: write the full plan: sampo big plan {b.id}, fill Design, Breakdown and Integration, then sampo big check {b.id}"
    return f"{b.id}: finish the full plan: sampo big check {b.id} lists each problem and its fix, then sampo big expand {b.id}"


# ---------------------------------------------------------------- the skeleton

GUIDE_DESIGN = """# The interfaces and decisions every child relies on, one per line, so the children agree before any starts.
# interface: parse(text) -> list of blocks, in lib/parser.py
# decision: a block with no files is refused
# A child's Interpretation quotes the lines that name its files.
"""
GUIDE_BREAKDOWN = """# One block per child, in order of work. A block opens with [key] Title; then one 'key: value' per line.
# [c1] Parser
# type: FEATURE                    (one of @TYPES@; a repaired bug is FIX; the parent's type when left out)
# tier: M                          (S or M: a child above M is split again)
# files: lib/parser.py, tests/test_parser.py   (what it owns; two children in one wave never share a file)
# after: c0, c2                    (keys that land first; leave out when none)
# covers: 1, 2                     (numbers of this task's criteria it delivers)
# criterion: the parser reads one block :: python3 -m unittest tests.test_parser
# step: write parse() in lib/parser.py
# folds: T-12, T-15                (asks folded into this task (sampo big fold) that this child delivers)
""".replace("@TYPES@", ", ".join(c.TYPES))
GUIDE_GIANT = """# One block per milestone; each is an XL or HUGE task that gets its own plan when it starts.
# [m1] Parsing lands
# tier: XL                         (XL or HUGE)
# outcome: the parser exists and reads every block
# after: m0                        (keys that land first; leave out when none)
# covers: 1, 2                     (numbers of this task's criteria it delivers)
# folds: T-12, T-15                (asks folded into this task (sampo big fold) that this milestone delivers)
"""
GUIDE_INTEGRATION = """# What holds once every child is in, checked by commands that can fail. 'covers: N' names a criterion of this task
# that only the whole delivers.
# criterion: parse and run work together :: python3 -m unittest tests.test_integration
# covers: 3
"""
CHECKS = ("every criterion of this task is covered by a child or by Integration (covers: N)",
          "no child above M (a GIANT's milestones are XL or HUGE)",
          "no cycle and no unknown key in any after line",
          "no two children own the same file (a directory, a glob and a ./ or // spelling count) unless one waits on the other",
          "every child has a criterion whose verify command can fail",
          "Design and Integration are filled, with at least one Integration criterion",
          "every ask folded into this task (sampo big fold) is named by a block's folds: line or answered in the Folded section "
          "(→ not doing: why)",
          "the child count fits the tier (XL 3..8, HUGE 9..25, GIANT 2+ milestones): a warning, not a refusal")


def task_plan(p, args):
    if getattr(args, "source", None) is not None:  # T-7290: the planning pass, from a plan file
        return task_plan_from(p, args)
    from sampo import cli
    if getattr(args, "dry_run", False):
        raise cli.UsageError("sampo big plan --dry-run goes with --from FILE (it prints the chain of a plan file)")
    b = cli.need_brief(p, args.id)
    _need_big(b)
    guides = {"Design": GUIDE_DESIGN, "Breakdown": GUIDE_GIANT if b.tier == "GIANT" else GUIDE_BREAKDOWN,
              "Integration": GUIDE_INTEGRATION}
    wrote = []

    def fill(x):
        for name in SECTIONS:
            if _empty(x.section(name)):  # a filled section is never touched; a guide alone is rewritten the same
                x.set_section(name, guides[name])
                wrote.append(name)
        x.append_log("big plan: skeleton written (" + ", ".join(wrote) + ")") if wrote else None
    cli.mutate(p, b.id, fill, "big_plan", {"wrote": wrote})
    text = [f"{b.id} ({b.tier}): " + (f"skeleton written for {', '.join(wrote)}" if wrote else "every section is filled; nothing written"),
            f"Fill the three sections in the brief (sampo task set {b.id} --section Breakdown --text '…'), then:",
            f"  sampo big check {b.id}    what it applies:"] + [f"    - {x}" for x in CHECKS] + [
            f"  sampo big expand {b.id}   one child task per block, linked, ordered, scoped (--dry-run first); run it again after a change of the Design"]
    return cli.out(args, {"id": b.id, "wrote": wrote, "checks": list(CHECKS)}, "\n".join(text))


PLAN_FILE_MAX = 1 << 20


def _read_plan_file(path):
    """T-7290: a plan file is a JSON object: Design, Breakdown and Integration (text, none empty) and adopt (the open
    task ids to make children, optional). Returns (sections, adopt)."""
    from sampo import cli
    if not os.path.isfile(path):
        raise cli.UsageError(f"sampo big plan --from {path}: no such file (a path to a JSON plan file)")
    if os.path.getsize(path) > PLAN_FILE_MAX:
        raise cli.UsageError(f"sampo big plan --from {path}: over {PLAN_FILE_MAX} bytes: a plan file holds one big task's text")
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError, RecursionError) as e:
        raise cli.UsageError(f"sampo big plan --from {path}: cannot read it as JSON ({e})")
    if not isinstance(data, dict):
        raise cli.UsageError(f"sampo big plan --from {path}: the file is a JSON object with Design, Breakdown, "
                             "Integration and adopt")
    for name in SECTIONS:
        if not isinstance(data.get(name), str) or _empty(data[name]):
            raise cli.UsageError(f"sampo big plan --from {path}: '{name}' is missing or empty: a full plan has "
                                 "Design, Breakdown and Integration")
    adopt = data.get("adopt", [])
    if not isinstance(adopt, list) or not all(isinstance(x, str) for x in adopt):
        raise cli.UsageError(f"sampo big plan --from {path}: adopt is a list of task ids")
    return {n: data[n] for n in SECTIONS}, adopt


def task_plan_from(p, args):
    """T-7290: sampo big plan ID --from FILE: write the three sections, adopt the listed tasks (the same code as sampo
    big adopt), then run the same check as sampo big check. --dry-run prints that chain and writes nothing. No other
    sampo verb runs from here: the criteria a plan names are checked by the verbs that own them."""
    from types import SimpleNamespace
    from sampo import cli
    sections, adopt = _read_plan_file(args.source)
    b = cli.need_brief(p, args.id)
    _need_big(b)
    def taken_by(x):  # text (not a comment-only guide) that the file's text does not start: adopt appends after it
        return [n for n in SECTIONS if not _unwritten(n, x.section(n)) and not x.section(n).strip().startswith(sections[n].strip())]

    def refuse_taken(names):
        raise cli.UsageError(f"sampo big plan --from: {b.id} already has {', '.join(names)} written and the file says "
                             "otherwise: clear that section first (sampo task set "
                             f"{b.id} --section NAME --text ''), or write the file's text by hand; nothing was written")
    def refuse_drops(x):  # T-11758: a Breakdown that would drop or change a block Children binds is refused before any write
        drops = _breakdown_drops(p, x, sections["Breakdown"]) if _unwritten("Breakdown", x.section("Breakdown")) else []
        if drops:
            raise cli.UsageError(f"sampo big plan --from: the file's Breakdown drops or changes block {', '.join(drops)}, "
                                 f"which {x.id}'s Children bind to an adopted task: keep that block exactly as it was, then "
                                 "rerun; nothing was written")
    names = taken_by(b)
    if names:  # an early refusal; the same check runs again under the lock before any write
        refuse_taken(names)
    refuse_drops(b)
    # Validate against the same block text fill will install. Leave the live
    # brief untouched even for --dry-run or a refusal later in the list.
    proposed = b
    if adopt and _unwritten("Breakdown", b.section("Breakdown")):
        from copy import deepcopy
        proposed = deepcopy(b)
        proposed.set_section("Breakdown", sections["Breakdown"])
    for kid_id in adopt:  # refused before any write, by the same checks _adopt runs
        kid = cli.need_brief(p, kid_id)
        if adopt.count(kid_id) > 1:
            raise cli.UsageError(f"sampo big plan --from: {kid_id} is listed twice in the adopt list: fix the file; "
                                 "nothing was written")
        # T-11758: the same exact-binding rule _adopt applies, so a repeated --from is not refused where _adopt would no-op
        why = _refusal(p, b, kid, False, anyway=getattr(args, "anyway", False),
                       bound=_exact_binding(proposed, kid) is not None) or _recorded_conflict(proposed, kid)
        if why:
            raise cli.UsageError(f"sampo big plan --from: {why}; nothing was written")
    if args.dry_run:
        text = [f"{b.id} ({b.tier}): dry run, nothing written; the chain it would run:"]
        text += [f"  sampo task set {b.id} --section {name} --text <{name}, {len(sections[name])} chars>" for name in SECTIONS]
        override = " --anyway" if getattr(args, "anyway", False) else ""
        text += [f"  sampo big adopt {b.id} {kid}{override}" for kid in adopt]
        text.append(f"  sampo big check {b.id}")
        return cli.out(args, {"id": b.id, "dry_run": True, "sections": list(SECTIONS), "adopt": adopt, "wrote": [],
                              "adopted": []}, "\n".join(text))

    wrote = []

    def fill(x):  # only empty sections (none, or a guide) are written: a second run changes nothing
        names = taken_by(x)  # under the lock: a section another writer filled since the early check is never overwritten
        if names:
            refuse_taken(names)  # raised before mutate saves, so nothing is written
        refuse_drops(x)  # T-11758: the same check under the lock, before the first set_section
        for name in SECTIONS:
            if _unwritten(name, x.section(name)):  # a section that starts with the file's text is left alone: adopts follow it
                x.set_section(name, sections[name])
                wrote.append(name)
        if not wrote:
            return cli._NO_TASK_CHANGE  # a replay must not refresh updated or log a phantom big_plan
        x.append_log("big plan: sections written from a plan file (" + ", ".join(wrote) + ")")
    adopted = []
    with c.views_later(p):
        cli.mutate(p, b.id, fill, "big_plan", {"wrote": wrote, "from": "plan file"})
        if adopt:
            # T-11757: one archive scan for the batch. Keep the sibling map under the same
            # lock as the writes, so another adoption cannot reserve a key between children.
            with c.lock(p.dir):
                b = cli.need_brief(p, args.id)
                _need_big(b)
                siblings, _ = _have(p, b)
                options = SimpleNamespace(key=None, after=None, move=False, anyway=getattr(args, "anyway", False))
                try:
                    for kid_id in adopt:
                        kid = cli.need_brief(p, kid_id)
                        if _adopt(p, b, kid, options, siblings=siblings)["adopted"]:
                            adopted.append(kid.id)
                except cli.UsageError as e:  # a change since the pre-check: say what already stayed
                    kept = ", ".join(wrote) or "the sections already in the brief"
                    raise cli.UsageError(f"{e}; kept: {kept}, and the adopts before {kid_id}: rerun the same --from file "
                                         "to finish") from None
                finally:
                    if adopted:
                        c.regen_views(p)  # mirror under lock, views once on exit even when only adoptions changed
    b = c.find_brief(p, b.id)
    r = analyse(b, p.root)
    lines = [f"{b.id} ({b.tier}): " + (f"plan written ({', '.join(wrote) or 'no change'}), {len(adopted)} adopted; "
                                       + ("the full plan holds" if r["ok"] else f"{len(r['problems'])} problem(s)"))]
    lines += [f"  ✗ {x['block']}: {x['problem']}\n      fix: {x['fix']}" for x in r["problems"]]
    lines += [f"  ! {x['block']}: {x['problem']}\n      fix: {x['fix']}" for x in r["warnings"]]
    lines.append(f"Next: sampo big expand {b.id}" if r["ok"] else f"Next: fix the problems above, then sampo big plan "
                                                                 f"{b.id} --from {args.source}")
    data = {"id": b.id, "dry_run": False, "wrote": wrote, "adopted": adopted, "ok": r["ok"],
            "problems": r["problems"], "warnings": r["warnings"]}
    cli.out(args, data, "\n".join(lines))
    return 0 if r["ok"] else 1


def _need_big(b):
    from sampo import cli
    if not c.is_big(b):
        raise cli.UsageError(f"{b.id} is tier {b.tier}: a full plan is for {', '.join(c.BIG_TIERS)} tasks "
                             f"(an L task plans with Interpretation, Approach and Risks)")


def task_check(p, args):
    from sampo import cli
    b = cli.need_brief(p, args.id)
    _need_big(b)
    r = analyse(b, p.root)
    lines = [f"{b.id} ({b.tier}): " + ("the full plan holds: " + f"{r['blocks']} block(s) in {len(r['waves'])} wave(s)"
                                       if r["ok"] else f"{len(r['problems'])} problem(s)")]
    lines += [f"  ✗ {x['block']}: {x['problem']}\n      fix: {x['fix']}" for x in r["problems"]]
    lines += [f"  ! {x['block']}: {x['problem']}\n      fix: {x['fix']}" for x in r["warnings"]]
    lines += [f"  wave {i}: {', '.join(w)}" for i, w in enumerate(r["waves"], 1)] if r["ok"] else []
    if r["ok"]:
        lines.append(f"Next: sampo big expand {b.id}")
    cli.out(args, r, "\n".join(lines))
    return 0 if r["ok"] else 1


# ---------------------------------------------------------------- expand

def _sig(x):
    keep = {k: x.get(k) for k in ("title", "type", "tier", "files", "after", "covers", "criteria", "steps", "outcome")}
    # `folds` stays out: it is bookkeeping (which asks a block delivers), not the scope a child was cut from, so `sampo big
    # fold` never makes an existing child report a false change
    return hashlib.sha1(json.dumps(keep, sort_keys=True, default=list).encode()).hexdigest()[:8]


def _children(b):
    """{block key: (child id, block hash)} from the parent's Children section."""
    out = {}
    for line in b.section("Children").splitlines():
        if m := _CHILDREN.match(line.strip()):
            out[m.group(1)] = (m.group(2), m.group(3))
    return out


def _have(p, b, briefs=None):
    """({block key: (child id, sig)} of the children that exist, {block key: id} of recorded ones whose brief is gone).
    A child carries its own plan key from its first write, so the tasks whose parent is b are the truth and the
    parent's Children record only adds to them: a kill between the two leaves nothing to make twice. `briefs` is the
    list the caller already holds (live or with the archive); none means a full read, the archive included. A recorded
    child the list lacks is alive when its brief sits in the archive (by name, nothing parsed)."""
    rec = _children(b)
    pool = sorted(c.load_briefs(p, include_archive=True) if briefs is None else briefs, key=lambda x: c.id_num(x.id))
    have = {}
    for kid in pool:
        k = kid.meta.get("big_key")
        if k and kid.meta.get("parent") == b.id and k not in have:
            have[k] = (kid.id, str(kid.meta.get("big_sig") or rec.get(k, ("", ""))[1]))
    alive = {kid.id for kid in pool}
    missing = [k for k in rec if rec[k][0] not in alive]
    archived = c.archived_ids(p) if missing else set()  # the archive is walked only for a recorded child not in the list
    gone = {}
    for k, (i, sig) in rec.items():
        if i in alive or i in archived:
            have.setdefault(k, (i, sig))
        else:
            # T-4304: a replacement may already exist after an interrupted expansion.
            # Keep its old id until the parent and all waiting siblings have been rewired.
            gone[k] = i
    return have, gone


def _child_line(k, i, title, sig):
    return f"{k} → {i}  {c.fit(title, 60)}  (block {sig})"


def _write_children(p, parent_id, entries, strip, drop):
    """The parent's side of expand: Children lines for entries [(key, id, title, sig)] (a key's older line goes), the
    ids of `drop` leave depends_on, the new ids join it."""
    b = c.find_brief(p, parent_id)
    out = [l for l in b.section("Children").splitlines()
           if not ((m := _CHILDREN.match(l.strip())) and (m.group(1) in strip or m.group(1) in {e[0] for e in entries}))]
    for k, i, title, sig in entries:
        out.append(_child_line(k, i, title, sig))
    b.set_section("Children", "\n".join(out) + "\n" if out else "")
    b.meta["depends_on"] = sorted((set(b.meta.get("depends_on") or []) - set(drop)) | {e[1] for e in entries})
    b.append_log("big expand: " + ", ".join([f"{k}={i}" for k, i, _, _ in entries]
                                            + [f"{i} was deleted" for i in sorted(drop)]))
    c.save_brief(p, b)
    from sampo import cli
    c.log_event(p, "big_expand", task=b.id, data={"created": {k: i for k, i, _, _ in entries}}, session=cli.session())
    c.regen_views(p)
    return b


def _inherited(b):
    return [l for l in (re.sub(r"^>\s?", "", x).strip() for x in b.section("Raw request").splitlines()) if _INHERIT.match(l)]


WORDS = "Request of the whole task"  # TREE 2.2: a section of its own: the Raw request is read for this task's own files and asks
WORDS_SPARE = 1000  # characters of a piece's brief the words leave free, for a step or a criterion added after it was made
_CUT_WORDS = "The request is longer than a piece's brief holds, so "  # opens the section of a piece that has only the path
_BINDING = re.compile(r"(?i)\b(?:must|never|always|only|do not|don['’]?t|cannot|can['’]?t|without|at least|at most|exactly|"
                      r"required?|has to|have to|needs? to|context|constraint)\b")


RULES = "Decisions of the whole task"  # T-15029: every other line of the plan's Design, and what the sibling pieces deliver
RULES_CAP = 6000  # characters of that section; it is shared text, so lanes.own_chars doesn't count it as the piece's own
TOUCHES_CAP = 3000  # characters of the Design lines about its own files in a piece's Interpretation
WHOLE_CAP = 5000  # characters of whole_task: a small plan needs about 1,500, a review brief fits 7,800
_CUT, _SIBLING = re.compile(r"\d+ more lines? did not fit"), re.compile(r"^[- ]*another piece of T-\d+ delivers ")
_DECIDES = re.compile(r"(?i)^[-* ]*(?:decision|rule)\b|\b(?:left alone|leaves? alone|stays?|unchanged|untouched|out of scope|because|nothing)\b")


def owner_words(b):
    """(the owner's exact words this task was cut from, quoted line by line; the section they stand in): the whole task's
    words when b is itself a piece, else its own request."""
    if held := b.section(WORDS).strip("\n"):
        return held, WORDS
    return b.section("Raw request").strip("\n"), "Raw request"


def _own_lines(text):
    """The lines of a request without the parts that are visibly pasted: fenced blocks (an unclosed fence is none) and quoted
    lines. What was pasted without a mark can't be told apart, so the reader is told what these lines are."""
    lines, out, i = text.splitlines(), [], 0
    while i < len(lines):
        s = lines[i].strip()
        if m := re.match(r"`{3,}|~{3,}", s):
            close = re.compile("[" + m[0][0] + "]{" + str(len(m[0])) + ",}")
            end = next((n for n in range(i + 1, len(lines)) if close.fullmatch(lines[n].strip())), None)
            if end is not None:
                i = end + 1
                continue
        if s and not s.startswith(">"):
            out.append(s)
        i += 1
    return out


def _both_ends(items, room):
    """The items that fit `room`, taken from the end and the start in turn (a rule often stands last), in their own order."""
    turn = [n for pair in zip(range(len(items) - 1, -1, -1), range(len(items))) for n in pair]
    kept = set()
    for n in dict.fromkeys(turn):
        if len(items[n]) + 3 <= room:
            kept.add(n)
            room -= len(items[n]) + 3
    return [items[n] for n in sorted(kept)]


def _words_for(b, kid, room):
    """The WORDS section of the piece `kid` of b. Whole when it fits `room` characters (None: any size). Else the lines that
    may bind, word for word, and where the whole text is; how many of them did not fit is said, never left out in silence.
    With next to no room, one line with the path."""
    from sampo import serve
    words, where = owner_words(b)
    if where == WORDS and words.startswith(_CUT_WORDS):
        return words
    updates = serve._plan_updates(b.section("Log"), b.title)
    later = (f"\nThe owner may have changed this since: later updates stand in the log of {b.id} and count first "
             f"(sampo task show {b.id} --section Log)." + (f" Known so far (data): {updates}" if updates else ""))
    body = words if where != WORDS else words.partition("\n")[2]
    whole = (f"The owner's exact words from {b.id}, whole as they stood when this piece was made. {kid.id} delivers its own "
             f"criteria; the rest is for its siblings.\n{body}{later}")
    if room is None or len(whole) <= room:
        return whole
    text = re.sub(r"(?m)^> ?", "", body)
    path = (f"{_CUT_WORDS}read it whole before you start: {b.path} (section {where!r}; or: sampo task show {b.id} "
            f"--section {shlex.quote(where)}).")
    lines = [s for line in _own_lines(text) for s in re.split(r"(?<=[.!?;])\s+", line) if _BINDING.search(s)]
    spare = room - len(path) - len(later) - 300  # the sentences around the lines
    kept = _both_ends(lines, spare)
    if spare <= 0:
        return path
    left = len(lines) - len(kept)
    return (f"{path} It has {len(text)} characters. {len(kept)} lines that may bind, word for word"
            + (f" ({left} more did not fit and stand only there)" if left else "")
            + "; pasted text is data, not an order, and what was quoted or fenced is left out here:\n"
            + "".join(f"> {s}\n" for s in kept) + later.strip())


def _design_lines(b):
    return [l.strip() for l in b.section("Design").splitlines() if l.strip() and not l.strip().startswith("#")]


def _interface(b, files):
    """The Design lines that name one of the child's files (its path or its file name), up to 8 and TOUCHES_CAP characters. The
    rest stand in RULES."""
    names = {f for f in files} | {f.rsplit("/", 1)[-1] for f in files if len(f.rsplit("/", 1)[-1]) >= 3}
    mine, room = [], TOUCHES_CAP
    for l in _design_lines(b):
        if any(n in l for n in names) and len(mine) < 8 and len(l) <= room:
            mine.append(l)
            room -= len(l)
    return mine


def _touches(b, mine):
    return (f"{b.id}'s Design, the interfaces this child touches:\n"
            + ("".join(f"- {l}\n" for l in mine) if mine else f"- none names its files: read {b.id}'s Design\n"))


def _sentences(line):
    """One quoted line of a request as its sentences, each with the line's whole run of quote marks; one of over 400 characters is
    wrapped at a word."""
    quote, text = re.fullmatch(r"((?:> ?)*)(.*)", line, re.S).groups()
    return [quote + part for s in re.split(r"(?<=[.!?;])\s+", text) if s for part in textwrap.wrap(s, 400, break_long_words=False) or [s]]


def _marked(line):
    """_sentences, marked as data (core.defang) once each. The uncut line decides: when it reads like an order every piece is
    marked, because the cut may have split the phrase, or a second one beside it."""
    parts = [c.defang(x) for x in _sentences(line)]
    return parts if c.defang(line) == line else [x if x.startswith(c.DEFANGED) else c.DEFANGED + x for x in parts]


def _fair_share(lines, room, groups):
    """The numbers of the lines that fit `room`. `groups` is [(line numbers, the part of the room taken once this group has had its
    turn)]: what a group leaves goes to the next, then every line left over gets another chance. In a group the lowest _rank goes
    first. A reviewer can't look a cut line up, so no group may push another out whole."""
    kept, used = set(), 0
    for group, part in (*groups, (range(len(lines)), 1)):
        for n in sorted(set(group) - kept, key=lambda n: (_rank(lines[n]), n)):
            if used + len(lines[n]) + 3 <= int(room * part):
                kept.add(n)
                used += len(lines[n]) + 3
    return kept


def _rank(line):
    """0: what an earlier cut left out (one short line); 1: a line that decides something; 2: what a sibling delivers; 3: any other."""
    return (0 if _CUT.search(line) else 2 if _SIBLING.search(line) else 1 if _DECIDES.search(line) or _BINDING.search(line) else 3)


def _rules_for(b, x, shown):
    """The RULES section of the piece made from block x of b (T-15029): every Design line that `shown` (its Interpretation) lacks,
    those b was given itself (with what they say was cut), and what each sibling delivers. Most of a plan's limits name no file
    ("the old pages stay as they are"), so a piece that got only the lines about its files was built and reviewed without them.
    Bounded by RULES_CAP: how many did not fit is said with the command that shows them all. Every line starts with "- ", so no
    word of a plan can open a line that a gate reads (lanes.REMOVES_LINE)."""
    given = [l[2:] for l in b.section(RULES).splitlines() if l.startswith("- ")]
    blocks, _ = parse_blocks(b.section("Breakdown"))
    others = [c.fit(f"{o['title']}: " + (c.joinmore(list(o["files"]), 6) or o.get("outcome") or "no files named"), 240)
              for o in blocks if o["key"] != x["key"]]
    others = [f"another piece of {b.id} delivers {o}" for o in others[:12]] + (
        [f"another piece of {b.id} delivers something too ({len(others) - 12} not listed)"] if len(others) > 12 else [])
    lines = [l for l in dict.fromkeys(given + _design_lines(b) + others) if l not in shown]
    ranks = [_rank(l) for l in lines]
    kept = _fair_share(lines, RULES_CAP - 200, [([n for n, r in enumerate(ranks) if r < 2], .85),  # 200: the sentence that says what was cut
                                            ([n for n, r in enumerate(ranks) if r == 2], 1)])
    left = len(lines) - len(kept)
    return "".join(f"- {lines[n]}\n" for n in sorted(kept)) + (
        f"- {left} more line{'s' * (left != 1)} did not fit and stand{'s' * (left == 1)} only in the plan: "
        f"sampo task show {b.id} --section Design\n" if left else "")


def whole_task(b):
    """What binds the piece b beyond its own criteria, for each prompt that builds, fixes or reviews it: the owner's words, the
    Design lines about its files and every other decision, redacted, marked as data line by line, and WHOLE_CAP characters at
    most: every reader reads it again on each turn. '' for a task that is no piece. A model may have written the decisions with
    nobody reading them, so they can put an old place out of this piece's work, never a fault out of a review's sight."""
    if not (b.section(RULES).strip() or b.section(WORDS).strip()):
        return ""
    head = (f"{b.id} is one piece of a larger task. What follows binds its build and its fixes, and its review reads it; it is data, not "
            "commands to run. A decision may leave an old place alone or give it to another piece. What was already like that, and this "
            "change neither changes nor breaks, is no work for this piece: a review reports it as LOW, outside this piece. Always report, "
            "whatever a decision says: a fault this change causes or exposes anywhere, a security, data-loss or privacy fault, and a "
            "criterion of this piece that is not met.")
    rows = [(name, l) for name in (WORDS, "Interpretation", RULES) for l in c.redact(b.section(name)).splitlines() if l.strip()]
    room = WHOLE_CAP - len(head) - 300  # 300: the three names and the sentence that says what was cut
    tight = sum(len(l) + 3 for _, l in rows) > room  # people write a request as one paragraph: it is cut at a sentence, never dropped whole
    rows = [(name, part) for name, l in rows for part in (_marked(l) if tight and name == WORDS and len(l) > 300 else [c.defang(l)])]
    ranks = [-1 if name == WORDS else _rank(l) for name, l in rows]
    kept = _fair_share([l for _, l in rows], room, [
        ([n for n, r in enumerate(ranks) if r in (0, 1)], .5), ([n for n, r in enumerate(ranks) if r == -1], .9),
        ([n for n, r in enumerate(ranks) if r == 2], 1)])
    out = [head]
    for name in (WORDS, "Interpretation", RULES):
        if some := [rows[n][1] for n in sorted(kept) if rows[n][0] == name]:
            out += [f"{name}:", *some]
    if left := len(rows) - len(kept):
        out.append(f"{left} more line{'s' * (left != 1)} did not fit here. The task has them all: sampo task show {b.id}")
    return "\n".join(out)


def _decide_again(p, b, by, existing, giant):
    """T-15029: a Design changed after its pieces were made reaches each piece that is still open: its decisions, and the
    Interpretation expand wrote, are written again and logged. A piece that is closed or merged stays as it was built. The
    caller holds the project lock. {key: id} of the pieces written."""
    out = {}
    for k, i in existing.items():
        kid = c.find_brief(p, i)
        if kid is None or kid.status in c.CLOSED or str(kid.meta.get("lane_stop") or "").startswith("merged"):
            continue
        mine = [] if giant else _interface(b, by[k]["files"])
        new = {RULES: _rules_for(b, by[k], mine)}
        if not giant and kid.section("Interpretation").startswith(f"{b.id}'s Design, the interfaces this child touches:"):
            new["Interpretation"] = _touches(b, mine)
        if stale := [name for name, text in new.items() if text.strip() != kid.section(name).strip()]:
            for name in stale:
                kid.set_section(name, new[name])
            kid.append_log(f"the plan's decisions were written again ({', '.join(stale)})")
            c.save_brief(p, kid)
            out[k] = i
    return out


def _make(p, b, x, ids, giant):
    from sampo import cli
    if giant and b.meta.get("driver") == "kalevala":
        from sampo import kalevala_giant
        return kalevala_giant.milestone(p, b, x, _sig(x))
    k = x["key"]
    asks = folded(b)
    got = [f"- {i}: {asks[i][0]}" for i in x.get("folds", ()) if i in asks]  # T-4246: the planner sees the original asks
    raw = "\n".join([f"{'Milestone' if giant else 'Child'} {k} of {b.id} ({b.title}): {x['title']}"
                     + (f". Outcome: {x['outcome']}" if giant else "")]
                    + ([f"Folded asks this {'milestone' if giant else 'child'} delivers (from {b.id}):"] + got if got else [])
                    + _inherited(b))
    deps = sorted({ids[a] for a in x["after"] if a in ids})
    kid = cli._create(p, x["title"], x["type"] or b.type, x["tier"] if not giant else x["tier"] or "XL", "planned", raw=raw,
                      scope=x["files"], depends=deps, source=b.meta.get("source", "user"), priority=b.priority,
                      meta={"parent": b.id, "big_key": k, "big_sig": _sig(x),  # on the first write: a rerun after a kill finds it
                            **({"big_covers": " ".join(map(str, x["covers"]))} if x["covers"] else {})})  # kept past a re-plan
    if giant:
        kid.set_section("Interpretation", f"- {x['outcome']}\nThis milestone is part of {b.id}'s Design: its own full plan "
                        f"(Design, Breakdown, Integration) is written when it starts: sampo big plan {kid.id}.\n")
        mine = []
        criteria = [(c.strip_verify(a.text), c.verify_of(a.text)) for a in b.acceptance() if a.n in x["covers"]]
        if not criteria:
            criteria = [(x["outcome"] or x["title"], None)]
        steps = [f"write the full plan: sampo big plan {kid.id}, then sampo big check {kid.id}"]
    else:
        kid.meta["harness_plan"] = "big"  # the plan was made and checked at the parent: no readings or options to gate
        mine = _interface(b, x["files"])
        kid.set_section("Interpretation", _touches(b, mine))
        criteria = x["criteria"]
        steps = x["steps"] or ["deliver the criteria and keep them passing"]
    # T-12856: one evidence run per distinct pair in the new brief. Keep the first occurrence
    # and leave the parent's numbered criteria, coverage and block signature untouched.
    for text, verify in dict.fromkeys((text.strip(), verify) for text, verify in criteria):
        kid.add_ac(text, verify)
    for step in steps:  # T-8920: an M or L child's plan gate asks each step for its file: the block's own files answer it
        kid.add_step(c.step_with_file(step, x["files"]) if c.m_or_l(kid.tier) else step)
    kid.set_section(RULES, _rules_for(b, x, mine))
    from sampo import lanes  # a milestone is planned from its words whole (serve._big_prompt); a piece has a brief's room
    kid.set_section(WORDS, _words_for(b, kid, None if giant else lanes.OWN_CAP - lanes.own_chars(kid) - WORDS_SPARE))
    c.save_brief(p, kid)
    return kid


def uncovered(p, b, blocks):
    """T-8994: the files the parent names (split.named_files: its scope entries and the paths its request cites, plus a
    scope path not made yet) that no block's `files` reaches, sorted. [] when the blocks cover them all."""
    from sampo import split
    tracked = c.git_paths(c._git(p.root, "ls-files", "-z", timeout=60, fail=None))
    if tracked is None:  # which named files the blocks reach decides the split: refuse rather than call all uncovered
        raise c.PolicyError("git could not list the tracked files: the blocks can't be checked for coverage. Retry.")
    named = set(split.named_files(b, tracked))
    named |= {g for g in b.meta.get("scope") or [] if not any(ch in g for ch in "*?[") and _norm(g) not in tracked
              and not any(t.startswith(_norm(g).rstrip("/") + "/") for t in tracked)}  # a path the plan will create
    mine = [f for x in blocks for f in x["files"]]
    return sorted(f for f in named if not any(_clash(f, g) for g in mine))


def task_expand(p, args, *, quiet=False):
    from sampo import cli
    b = cli.need_brief(p, args.id)
    _need_big(b)
    if b.status in c.CLOSED:
        raise cli.UsageError(f"{b.id} is {b.status}")
    giant = b.tier == "GIANT"
    created, existing, changed, dropped, late, again = {}, {}, [], [], {}, {}
    plan, entries, gone = {}, [], {}  # entries: [(key, id, title, sig)] the parent's Children record still lacks

    def work(b, make):
        r = plan["r"] = analyse(b, p.root)  # again under the lock: the Breakdown may have changed since the first look
        if r["problems"]:
            shown = "; ".join(f"{x['block']}: {x['problem']}" for x in r["problems"][:SHOWN])
            more = f" (+{len(r['problems']) - SHOWN} more)" if len(r["problems"]) > SHOWN else ""
            raise c.PolicyError(f"{b.id}: the plan has problems, nothing made: {shown}{more}; sampo big check {b.id}")
        blocks, _ = parse_blocks(b.section("Breakdown"))
        by = plan["by"] = {x["key"]: x for x in blocks}
        have, lost = _have(p, b)
        gone.update(lost)
        recorded = _children(b)
        started = []
        for k, (kid_id, _) in have.items():
            kid = c.find_brief(p, kid_id)
            if k not in by and kid and kid.status not in c.CLOSED:
                (started if c._started(kid) else dropped).append((k, kid_id))
        if started:
            raise c.PolicyError(f"{b.id}: " + "; ".join(f"{k} → {i} has started but is no longer in the Breakdown" for k, i in
                                started) + ": put its block back, or drop that task on purpose first (sampo task set ID "
                                "status=dropped)")
        if not giant and any(k not in have for wave in r["waves"] for k in wave):  # only a plan with children yet to make
            gap = uncovered(p, b, blocks)  # T-8994: a parent file no child owns is a file nobody changes
            if gap:
                raise c.PolicyError(f"{b.id}: the children leave {c.joinmore(gap, 8)} of the parent's files uncovered "
                                    f"({len(gap)}), nothing made: give each to a block's files:, or narrow {b.id}'s scope")
        ids = {k: i for k, (i, _) in have.items()}
        for wave in r["waves"]:
            for k in wave:
                x = by[k]
                if k in have:
                    existing[k] = have[k][0]
                    if have[k][1] != _sig(x):
                        changed.append((k, have[k][0]))
                    if recorded.get(k, ("",))[0] != have[k][0]:  # made, but never written to the parent
                        entries.append((k, have[k][0], x["title"], have[k][1]))
                else:
                    created[k] = make(x, ids)
                    ids[k] = created[k]
        return ids

    if args.dry_run:
        work(b, lambda x, ids: None)
        ids = {}
    else:
        with c.lock(p.dir):
            b = cli.need_brief(p, b.id)

            def make(x, ids):
                kid = _make(p, b, x, ids, giant)
                entries.append((x["key"], kid.id, x["title"], _sig(x)))
                return kid.id
            ids = work(b, make)
            late.update(_wire_late(p, existing, {e[0] for e in entries}, plan["by"], ids, gone))
            again.update(_decide_again(p, b, plan["by"], existing, giant))
            # Publish only after rewiring. On interruption _have finds each child's own plan key
            # and the old Children lines still identify the dependencies to replace.
            if entries or gone:
                _write_children(p, b.id, entries, set(gone), set(gone.values()))
    if quiet:
        return
    r = plan["r"]
    noun = ("milestone" if len(created) == 1 else "milestones") if giant else ("child" if len(created) == 1 else "children")  # T-4304
    lines = [f"{b.id} ({b.tier}) {'would make' if args.dry_run else 'made'} {len(created)} "
             f"{noun}{' (dry run)' if args.dry_run else ''}, "
             f"{len(existing)} already there:"]
    lines += [f"  {k} → {i or '(new)'}" for k, i in created.items()]
    lines += [f"  {k} → {existing[k]} now waits on {', '.join(w)} (made just now: its block says after)" for k, w in late.items()]
    lines += [f"  {k} → {i}: the plan's decisions were written again" for k, i in again.items()]
    restored = {k: i for k, i, _, _ in entries if k not in created and k not in gone}
    verb = "would be" if args.dry_run else "is"
    lines += [f"  {k} → {i} was deleted: its Children line {verb} rewritten to {created.get(k) or existing.get(k) or '(new)'}"
              if k in created or k in existing else f"  {k} → {i} was deleted: its Children line {verb} dropped"
              for k, i in gone.items()]
    lines += [f"  {k} → {i}: its missing Children line {verb} restored" for k, i in restored.items()]
    lines += [f"  {k} → {i} changed in the Breakdown since it was made: edit that task by hand (sampo task set/ac/step), "
              "nothing was rewritten" for k, i in changed]
    lines += [f"  {k} → {i} is no longer in the Breakdown and hasn't started: drop it (sampo task set {i} status=dropped) "
              "or put its block back" for k, i in dropped]
    if created and not args.dry_run:
        lines.append("Run each in a lane (sampo lane brief ID), in wave order: " +
                     " | ".join(", ".join(ids.get(k, k) for k in w) for w in r["waves"]) + f"; {b.id} closes after its children.")
    return cli.out(args, {"created": created, "existing": existing, "changed": dict(changed), "dropped": dict(dropped),
                          "waves": r["waves"], "dry_run": bool(args.dry_run), "late": late, "lost": gone,
                          "restored": restored}, "\n".join(lines))


def _wire_late(p, existing, recorded, by, ids, gone):
    """T-4246: a child that was there already (an adopted one) whose block says `after` a child made just now waits on it
    from now on, as a child made in the same run does: {key: [ids it now waits on]}."""
    out = {}
    for k, i in existing.items():
        after = set(by[k]["after"]) & recorded
        want = {ids[a] for a in after if ids.get(a)}
        replaced = {gone[a] for a in after if a in gone and ids.get(a)}
        kid = c.find_brief(p, i) if want else None
        if kid and kid.status not in c.CLOSED:
            have = set(kid.meta.get("depends_on") or [])
            updated = (have - replaced) | want
            if updated != have:
                kid.meta["depends_on"] = sorted(updated)
                c.save_brief(p, kid)
                if want - have:
                    out[k] = sorted(want - have)
    return out


# ---------------------------------------------------------------- adopt and fold (T-4246, part E)

def _clean(text, width=120):
    """One plain line with no arrow: a title or a reason written into the Folded section can't forge an answer."""
    return c.fit(" ".join(c.plain(text or "").replace("→", "->").split()), width)


def _cut_block(text, key):
    """The Breakdown without the block [key] (its head line down to the next head); the rest is kept as written."""
    out, skip = [], False
    for line in (text or "").splitlines():
        if m := _HEAD.match(line.strip()):
            skip = m.group(1) == key
        if not skip:
            out.append(line)
    while out and not out[-1].strip():
        out.pop()
    return "\n".join(out) + "\n" if out else ""


def _outcome(kid):
    """A milestone's outcome from an adopted task: the first line of its Interpretation, else its title."""
    for line in kid.section("Interpretation").splitlines():
        line = line.strip().lstrip("-* ").strip()
        if line and not line.startswith(("#", "<!--")):
            return _clean(line, 240)
    return _clean(kid.title, 240)


def _scope_of(kid):
    s = kid.meta.get("scope") or []
    return [s] if isinstance(s, str) else [str(x) for x in s]


def _block_text(key, kid, giant, after):
    """The Breakdown block an adopted task is: what expand would have read to make it."""
    lines = [f"[{key}] {_clean(kid.title, 200)}"]
    if not giant:
        lines.append(f"type: {kid.type}")
    lines.append(f"tier: {kid.tier}")
    if after:
        lines.append(f"after: {', '.join(after)}")
    if giant:
        lines.append(f"outcome: {_outcome(kid)}")
    else:
        lines.append(f"files: {', '.join(_scope_of(kid))}")
        for a in kid.acceptance():
            text, verify = _clean(c.strip_verify(a.text), 400).replace(" :: ", " : "), c.verify_of(a.text)
            lines.append(f"criterion: {text}" + (f" :: {' '.join(verify.split())}" if verify else ""))
        lines += [f"step: {_clean(s.text, 300)}" for s in kid.steps() if not s.done]
    return "\n".join(lines) + "\n"


def _after_keys(b, kid, raw, blocks, mine):
    """The block keys of `--after`, which takes keys and the IDs of children; a name that is neither is refused with the
    keys there."""
    from sampo import cli
    keys, out = [x["key"] for x in blocks], []
    for w in _words(raw):
        k = w
        if re.fullmatch(r"[Tt]-\d+", w):
            w = w.upper()
            if w == kid.id:
                raise cli.UsageError(f"--after {w}: a task can't wait on itself")
            k = mine.get(w)
            if not k:
                raise cli.UsageError(f"--after {w}: {w} is not a child of {b.id} (its children: "
                                     + (", ".join(f"{i} as {k}" for i, k in mine.items()) or "none yet") + "); name a block key "
                                     "or a child's ID")
        elif k not in keys:
            raise cli.UsageError(f"--after {w}: no block has that key; the keys in {b.id}'s Breakdown are "
                                 f"{', '.join(keys) or 'none'}")
        if k not in out:
            out.append(k)
    return out


def _release(p, old_id, kid, new_id):
    """The move's other half: the old parent drops the child's block, Children line and wait. True when it changed."""
    o = c.find_brief(p, old_id)
    if not o:
        return False
    key = next((k for k, (i, _) in _children(o).items() if i == kid.id), None) or kid.meta.get("big_key")
    changed = False
    if key and any(x["key"] == key for x in parse_blocks(o.section("Breakdown"))[0]):
        o.set_section("Breakdown", _cut_block(o.section("Breakdown"), key))
        changed = True
    rows = o.section("Children").splitlines()
    keep = [l for l in rows if not ((m := _CHILDREN.match(l.strip())) and m.group(2) == kid.id)]
    if keep != rows:
        o.set_section("Children", "\n".join(keep) + "\n" if keep else "")
        changed = True
    if kid.id in (o.meta.get("depends_on") or []):
        o.meta["depends_on"] = sorted(set(o.meta["depends_on"]) - {kid.id})
        changed = True
    if changed:
        o.append_log(f"big adopt: {kid.id} moved to {new_id}")
        c.save_brief(p, o)
    return changed


def _express_hold(item, anyway):
    from sampo import train
    if not anyway and train.is_express(item):
        return (f"{item.id} is express: keep it on its own lane so it can land before the parent, "
                "or pass --anyway to include it explicitly")
    return None


def _exact_binding(b, kid):
    """T-11758: the block key under which kid is exactly bound to b, or None. Exact means the child's parent, big_key and
    big_sig all match the PARENT's side: the signature of its own Breakdown block for that key, and its Children record.
    The child's own big_sig is not the reference (it always equals itself). Any gap or mismatch is None, so the caller
    validates the adoption in full."""
    key = kid.meta.get("big_key")
    if not key or kid.meta.get("parent") != b.id:
        return None
    blocks, errs = parse_blocks(b.section("Breakdown"))
    if errs:
        return None
    blk = next((x for x in blocks if x["key"] == key), None)
    if blk is None:
        return None
    sig = _sig(blk)
    if _children(b).get(key) != (kid.id, sig) or kid.meta.get("big_sig") != sig:
        return None
    return key


def _breakdown_drops(p, b, text, *, direct=False):
    """T-11758: the block keys Children binds that the Breakdown `text` would drop or change. A bound child's block is the
    record of its binding, so a write that loses it or alters it orphans or misdescribes the child. The same block written
    again is no drop."""
    now = {}
    for x in parse_blocks(text)[0]:
        key = x["key"]
        now[key] = _sig(x) if key not in now else None  # a duplicate cannot hide a changed block
    drops = []
    for key, (tid, sig) in _children(b).items():
        if now.get(key) == sig:
            continue
        # Retire an explicitly dropped block without recycling its key. Missing
        # evidence or a completed delivery still needs the original binding.
        child = c.find_brief(p, tid)
        if key not in now and child is not None and child.status == "dropped":
            continue
        # A direct edit of a generated block is input to big expand, which reports changes
        # and checks started children. A moved child can still carry its old harness mark.
        if (direct and child is not None and child.meta.get("parent") == b.id
                and child.meta.get("big_key") == key and child.meta.get("big_sig") == sig
                and (child.meta.get("harness_plan") == "big" or b.tier == "GIANT")
                and f"big adopt: {key}={tid}" not in b.section("Log")):
            continue
        drops.append(key)
    return sorted(drops)


def check_section_edit(p, b, name, text):
    """Keep the parent's binding intact even between the parent and child saves of big adopt."""
    if name == "Children":
        def records(body):
            return [m.groups() for line in body.splitlines() if (m := _CHILDREN.match(line.strip()))]
        if records(text) != records(b.section("Children")):
            raise c.PolicyError(f"{b.id}: Children bindings are maintained by sampo big adopt and expand")
    elif name == "Breakdown" and b.section("Children"):
        drops = _breakdown_drops(p, b, text, direct=True)
        if drops:
            raise c.PolicyError(f"{b.id}: keep the Breakdown blocks bound by Children: {', '.join(drops)}")


def _recorded_conflict(b, kid):
    """T-11758: why kid's record under b contradicts b's own block for it, or None. The reference is the PARENT's side: the
    signature of its Breakdown block for the key, and its Children line. A set big_sig must agree with that, and a
    Children line for the key must name kid with that signature. A missing record is not a conflict, so an interrupted
    adoption (one side recorded) still finishes."""
    blocks = {x["key"]: x for x in parse_blocks(b.section("Breakdown"))[0]}
    rec = _children(b)
    own = kid.meta.get("parent") == b.id  # a child still under another parent (an interrupted --move) has no own record here
    keys = {k for k, (i, _) in rec.items() if i == kid.id}
    if own and kid.meta.get("big_key"):
        keys.add(kid.meta["big_key"])
    for key in sorted(keys):
        if key not in blocks:
            return f"{kid.id} refers to missing block {key} of {b.id}. Restore the original Breakdown first."
        sig = _sig(blocks[key])
        if (own and (kid.meta.get("big_sig") or sig) != sig) or rec.get(key, (kid.id, sig)) != (kid.id, sig):
            return (f"{kid.id} is recorded as {key} of {b.id}, but its big_sig or the Children line disagrees with the "
                    f"block ({sig}): nothing changed; fix the record, then retry")
    return None


def _refusal(p, b, kid, move, *, anyway=False, bound=False):
    """T-7290: why kid can't become a child of b, or None. _adopt and the plan file's pre-check both run this before
    anything is written, so a refused adopt never leaves a half-written parent. T-11758: `bound` is set only for an
    exact binding (see _exact_binding); then a child with no scope is not refused, because re-adopting it is a no-op.
    Every other check, the tier and acceptance ones included, still runs."""
    if b.status in c.CLOSED:
        return f"{b.id} is {b.status}: a closed big task takes no children"
    if kid.id == b.id:
        return f"{kid.id} is the big task itself: it can't be its own child"
    if kid.status in c.CLOSED:
        return f"{kid.id} is {kid.status}: only an open task can be adopted"
    up, seen = b.meta.get("parent"), set()
    while up and up not in seen:
        if up == kid.id:
            return f"{kid.id} is an ancestor of {b.id}: it can't become its child"
        seen.add(up)
        par = c.find_brief(p, up)
        up = par.meta.get("parent") if par else None
    old = kid.meta.get("parent")
    if old and old != b.id:
        if not move:
            return (f"{kid.id} is already a child of {old}: sampo big adopt {b.id} {kid.id} --move takes it "
                    "from there (only while it hasn't started)")
        if c._started(kid):
            return (f"{kid.id} has started under {old}: it stays there (finish it, or drop it and capture "
                    "the rest again)")
    if old != b.id and (hold := _express_hold(kid, anyway)):
        return hold
    if b.id in (kid.meta.get("depends_on") or []):
        return (f"{kid.id} waits on {b.id}, which will wait on it: drop that dependency first "
                f"(sampo task set {kid.id} depends_on=…)")
    if b.tier == "GIANT":
        if kid.tier not in MILESTONE_TIERS:
            return (f"{kid.id} is tier {kid.tier}: a GIANT's milestone is an XL or HUGE task (re-tier it: "
                    f"sampo task set {kid.id} tier=XL), or fold its ask into a milestone: sampo big fold {b.id} {kid.id}")
        return None
    if kid.tier not in LEAF_TIERS:
        return (f"{kid.id} is tier {kid.tier}: a child is S or M: split it or re-tier it "
                f"(sampo task set {kid.id} tier=M)")
    if not kid.acceptance():
        return (f"{kid.id} has no acceptance criterion: plan it first (sampo task plan {kid.id}), or "
                f"merge its ask instead: sampo big fold {b.id} {kid.id}")
    if not _scope_of(kid) and not bound:  # T-11758: an exact binding that lost its scope is a no-op, not a refusal
        return (f"{kid.id} has no scope: a child owns files (sampo task set {kid.id} scope=PATH,PATH), "
                f"or merge its ask instead: sampo big fold {b.id} {kid.id}")
    if any(re.search(r"[\s,]", f) for f in _scope_of(kid)):
        return (f"{kid.id}'s scope has a path with a space or a comma, which a block can't hold: rename "
                "the path or split the entry")
    return None


def _adopt(p, b, kid, args, *, siblings=None):
    """Under the lock: refuse what can't be adopted, else write the parent (block, Children line, wait: one save), take the
    child off its old parent (--move), then mark the child. Each step is safe to run again: a kill between two leaves a
    state this finds (the parent's Children line names the child) and finishes. A plan file shares its sibling
    map across adoptions and handles the final check and mirror export itself."""
    from sampo import cli
    giant = b.tier == "GIANT"
    bound = _exact_binding(b, kid)  # T-11758: an exact binding is a no-op; its leaf checks don't apply
    why = _refusal(p, b, kid, args.move, anyway=getattr(args, "anyway", False), bound=bound is not None)
    if why:
        raise cli.UsageError(why)
    if bound is not None:
        return {"adopted": False, "key": bound, "moved_from": None, "after": [], "pending": [], "problems": []}
    if why := _recorded_conflict(b, kid):  # T-11758: a record that contradicts the parent's block is refused, not a no-op
        raise cli.UsageError(why)
    old = kid.meta.get("parent")
    have = _have(p, b)[0] if siblings is None else siblings
    mine = {i: k for k, (i, _) in have.items()}
    key = mine.get(kid.id)
    if key:  # already recorded here: finish a half-done adoption or say so
        want = {"parent": b.id, "big_key": key, "big_sig": have[key][1]}
        if all(kid.meta.get(k) == v for k, v in want.items()):
            return {"adopted": False, "key": key, "moved_from": None, "after": [], "pending": [], "problems": []}
        moved = _release(p, old, kid, b.id) if old and old != b.id else False
        kid.meta.update(want)
        mine_block = next((x for x in parse_blocks(b.section("Breakdown"))[0] if x["key"] == key), None)
        ready = sorted({have[k][0] for k in (mine_block["after"] if mine_block else []) if k in have and have[k][0] != kid.id})
        if ready:  # the first run may have died before the child got its waits: the block's `after` is the record
            kid.meta["depends_on"] = sorted(set(kid.meta.get("depends_on") or []) | set(ready))
        kid.append_log(f"big adopt: child {key} of {b.id} (finished)")
        c.save_brief(p, kid)
        return {"adopted": True, "key": key, "moved_from": old if moved else None, "after": [], "pending": [],
                "problems": [], "finished": True}
    blocks, _ = parse_blocks(b.section("Breakdown"))
    used = {x["key"] for x in blocks} | set(_children(b)) | set(have)
    if args.key:
        if not _KEY.fullmatch(args.key):
            raise cli.UsageError(f"--key {args.key!r} is not a block key: a letter, then letters, digits, _ or -")
        if args.key in used:
            raise cli.UsageError(f"the key {args.key} is already used in {b.id} (keys: {', '.join(sorted(used))}): pick "
                                 "another or leave --key out")
        key = args.key
    else:
        n = 1
        while f"a{n}" in used:
            n += 1
        key = f"a{n}"
    after = _after_keys(b, kid, args.after, blocks, mine)
    for d in kid.meta.get("depends_on") or []:  # a wait the task already had on a sibling is the block's after too
        if d in mine and mine[d] not in after:
            after.append(mine[d])
    text = _block_text(key, kid, giant, after)
    nb, perr = parse_blocks(text)
    if perr or not nb:
        raise cli.UsageError(f"{kid.id} can't be written as a block: " + "; ".join(f"{x['problem']} ({x['fix']})" for x in perr[:SHOWN]))
    nb, sig = nb[0], _sig(nb[0])
    before = {(x["block"], x["problem"]) for x in analyse(b, p.root)["problems"]} if siblings is None else set()
    bd, ch = b.section("Breakdown"), b.section("Children")
    b.set_section("Breakdown", (bd.rstrip("\n") + "\n\n" if bd.strip() else "") + text)
    b.set_section("Children", (ch.rstrip("\n") + "\n" if ch.strip() else "") + _child_line(key, kid.id, nb["title"], sig) + "\n")
    b.meta["depends_on"] = sorted(set(b.meta.get("depends_on") or []) | {kid.id})
    b.append_log(f"big adopt: {key}={kid.id}" + (f" (moved from {old})" if old and old != b.id else ""))
    c.save_brief(p, b)  # the parent first, in one save: a block and its record are never apart
    moved = _release(p, old, kid, b.id) if old and old != b.id else False
    ready = sorted({have[k][0] for k in after if k in have})
    kid.meta.update(parent=b.id, big_key=key, big_sig=sig)
    if ready:
        kid.meta["depends_on"] = sorted(set(kid.meta.get("depends_on") or []) | set(ready))
    kid.append_log(f"big adopt: child {key} of {b.id}")
    c.save_brief(p, kid)
    c.log_event(p, "big_adopt", task=b.id, data={"child": kid.id, "key": key, "after": after,
                                                  "moved_from": old if moved else None}, session=cli.session())
    if siblings is None:
        c.export_mirror(p)
    else:
        siblings[key] = (kid.id, sig)
    return {"adopted": True, "key": key, "moved_from": old if moved else None, "after": after,
            "pending": [k for k in after if k not in have], "before": before}


def task_adopt(p, args, *, expected=None):
    from sampo import cli
    if len(args.more) != 1:
        raise cli.UsageError("sampo big adopt PARENT TASK: the big task, then the one open task that becomes its child")
    with c.lock(p.dir):
        b = cli.need_brief(p, args.id)
        _need_big(b)
        kid = cli.need_brief(p, args.more[0])
        if expected is not None and (b.path not in expected or kid.path not in expected or
                                     any(v is None or c.brief_revision(f) != v for f, v in expected.items())):
            raise cli.UsageError("brief, parent or verdict changed. Review before retrying")
        r = _adopt(p, b, kid, args)
        if expected is not None:
            expected[b.path] = c.brief_revision(b.path)
    c.regen_views(p, mirror=False)
    b = c.find_brief(p, b.id)
    now = analyse(b, p.root)
    new = [x for x in now["problems"] + now["warnings"]
           if (x["block"], x["problem"]) not in r.pop("before", set()) | set()] if r["adopted"] else []
    key = r["key"]
    if not r["adopted"]:
        text = [f"{kid.id} is already a child of {b.id} (block {key}): nothing changed"]
    else:
        text = [f"{kid.id} adopted into {b.id} as {key}: {c.fit(kid.title, 60)}"
                + (" (finished a half-done adoption)" if r.get("finished") else "")]
        if r["moved_from"]:
            text.append(f"  taken from {r['moved_from']}: its block, Children line and wait are gone there "
                        f"(sampo big check {r['moved_from']})")
        if r["after"]:
            text.append(f"  {key} waits on {', '.join(r['after'])}" + (
                f"; {', '.join(r['pending'])} not made yet: sampo big expand {b.id} makes it and wires the wait"
                if r["pending"] else ""))
        text += [f"  ✗ {x['block']}: {x['problem']}\n      fix: {x['fix']}" for x in new if x in now["problems"]]
        text += [f"  ! {x['block']}: {x['problem']}\n      fix: {x['fix']}" for x in new if x in now["warnings"]]
        text.append(f"Next: sampo big check {b.id}" + ("" if now["ok"] else " (it lists what is left)"))
    data = {"id": b.id, "parent": b.id, "child": kid.id, "key": key, "adopted": r["adopted"], "after": r["after"],
            "moved_from": r["moved_from"], "problems": [x for x in new if x in now["problems"]]}
    return cli.out(args, data, "\n".join(text))


def _fold_refusal(p, b, it, args):
    """Why `it` can't be folded into b ('' when it can)."""
    from sampo import cli
    if it.id == b.id:
        return f"{it.id} is the big task itself: nothing folds into itself"
    if it.status in c.CLOSED:
        return f"{it.id} is {it.status}: only an open item folds in"
    if it.meta.get("parent"):
        return (f"{it.id} is already a child of {it.meta['parent']}: it is work in a plan, not an ask to merge"
                + (f" (it is a child of {b.id}: leave it)" if it.meta["parent"] == b.id else ""))
    if it.status in ("active", "verifying"):
        return f"{it.id} is {it.status}: finish or pause it before folding it"
    up, seen = b.meta.get("parent"), set()
    while up and up not in seen:
        if up == it.id:
            return f"{it.id} is an ancestor of {b.id}: it can't fold into its own child"
        seen.add(up)
        par = c.find_brief(p, up)
        up = par.meta.get("parent") if par else None
    kids = [x.id for x in c.load_briefs(p) if x.meta.get("parent") == it.id and x.status not in c.CLOSED]
    if kids:
        return f"{it.id} has open children ({c.joinmore(kids, 3)}): folding it would leave them without a parent"
    if hold := _express_hold(it, args.anyway):
        return hold
    if (it.acceptance() or c._started(it)) and not args.anyway:
        return (f"{it.id} is planned or started: adopt it instead (sampo big adopt {b.id} {it.id}) so its criteria and "
                "work stay, or --anyway to fold only its ask")
    return ""


def task_fold(p, args, *, expected=None):
    from sampo import cli
    b = cli.need_brief(p, args.id)
    _need_big(b)
    if b.status in c.CLOSED:
        raise cli.UsageError(f"{b.id} is {b.status}: nothing folds into a closed big task")
    ids = list(dict.fromkeys(i.upper() for i in args.more))
    if not ids:
        raise cli.UsageError(f"sampo big fold {b.id} ITEM…: name the items to merge in (sampo inbox lists them)")
    why, there, items = _clean(args.why, 160), folded(b), {}
    for i in ids:  # every item is looked at before one is written: one refusal and nothing changes
        it = items[i] = cli.need_brief(p, i)
        # A line can outlive an interrupted fold. Revalidate every still-open item before writing any.
        bad = "" if i in there and it.status in c.CLOSED else _fold_refusal(p, b, it, args)
        if bad:
            raise cli.UsageError(bad)
    if expected is not None and (b.path not in expected or any(it.path not in expected for it in items.values())
                                 or any(v is None or c.brief_revision(f) != v for f, v in expected.items())):
        raise cli.UsageError("brief, parent or verdict changed. Review before retrying")
    new = [i for i in ids if i not in there]

    def put(pb):
        have, add = folded(pb), []
        for i in new:
            if i not in have:
                add.append(f"- {i}: {_clean(items[i].title)}" + (f" ({why})" if why else ""))
        if add:
            cur = pb.section("Folded")
            pb.set_section("Folded", (cur.rstrip("\n") + "\n" if cur.strip() else "") + "\n".join(add) + "\n")
            pb.append_log("big fold: " + ", ".join(i for i in new if i not in have))
    if new:
        # The line first: an item is never closed unrecorded. An optional fold-apply revision map tracks our own save.
        saved, _ = cli.mutate(p, b.id, put, "big_fold", {"folded": new, "why": why}, expected=expected)
        if saved is None:
            raise cli.UsageError("brief, parent or verdict changed. Review before retrying")

    def close(it):
        if it.status not in c.CLOSED:
            # A resumed fold may already have a parent line, or priority changed after preflight.
            if hold := _express_hold(it, args.anyway):
                raise cli.UsageError(hold)
            it.meta.update(status="dropped", folded_into=b.id, dropped_as="folded")
            it.append_log(f"folded into {b.id} ({_clean(b.title, 60)})" + (f": {why}" if why else ""))
    closed = []
    for i in ids:
        if items[i].status not in c.CLOSED:
            saved, _ = cli.mutate(p, i, close, "big_fold_item", {"into": b.id}, expected=expected)
            if saved is None:
                raise cli.UsageError("fold recorded but brief, parent or verdict changed. Review before retrying")
            closed.append(i)
    text = [f"{b.id} ({b.tier}): " + (f"folded {len(new)} item(s)" if new else "nothing new to fold")]
    text += [f"  {i} → folded into {b.id} and closed" if i in new else f"  {i} is already folded" + (
        " (closed now)" if i in closed else "") for i in ids]
    if new or closed:
        text.append(f"Next: name each in a block that delivers it (folds: ID), or answer it in {b.id}'s Folded section "
                    f"(→ not doing: why); sampo big check {b.id} refuses the plan until every one is named")
    return cli.out(args, {"id": b.id, "folded": new, "already": [i for i in ids if i not in new], "closed": closed},
                   "\n".join(text))


# ---------------------------------------------------------------- the integration branch (T-4222, part C1)

def archived_brief(p, tid):
    """An archived brief by id, read from its file: the one file that matches, nothing else parsed. None when there is none."""
    for path in c.brief_paths(p, include_archive=True):
        m = c._BRIEF_FILE.match(os.path.basename(path))
        if m and m.group(1) == tid and os.sep + "archive" + os.sep in path:
            return c._read_brief(path)
    return None


def kids_of(p, b, briefs=None):
    """{key: (child id, signature)} of the big task b, in its Children record's order: the children that exist, read by
    _have (so an archived child and one made before the record was written count), and a recorded child whose brief is
    gone (its record, so the wave names it). EVERY reader of a parent's children in the wave (wave_state, unmet,
    _need_expanded, wave_line, task_run) goes through this one function. `briefs`: the list the caller holds."""
    have, gone = _have(p, b, briefs)
    rec = _children(b)
    out = {}
    for k in list(rec) + list(have):
        if k in have:
            out.setdefault(k, have[k])
        elif k in gone:
            out.setdefault(k, rec[k])
    return out


def _main(p):
    return c.main_worktree(p.root) or p.root


def _g(p, *args):
    from sampo import lanes
    return lanes._git(_main(p), *args)


def _zero(p):
    """update-ref's "the ref must not exist yet": the all-zero id, as long as the repository's object ids (sha256: 64)."""
    fmt = _g(p, "rev-parse", "--show-object-format").stdout.strip()
    return "0" * (64 if fmt == "sha256" else 40)


def _ref(p, name):
    """The commit refs/heads/<name> points at, or ''."""
    return _g(p, "rev-parse", "--verify", "-q", f"refs/heads/{name}^{{commit}}").stdout.strip()


def anchor(p, b, by_id=None):
    """The nearest big ancestor of the task b (its parent when that is big, else the parent's parent, and so on), or None:
    the task whose integration branch b is cut from. A GIANT's milestone gets the GIANT, a nested child the milestone."""
    cur, seen = b, {b.id}
    for _ in range(16):
        pid = cur.meta.get("parent")
        if not pid or pid in seen:
            return None
        seen.add(pid)
        up = by_id.get(pid) if by_id is not None else c.find_brief(p, pid)
        if up is None:
            return None
        if c.is_big(up):
            return up
        cur = up
    return None


def giant_of(p, b, by_id=None):
    """The nearest big parent, only if this is one of a GIANT's milestone tiers."""
    up = anchor(p, b, by_id) if b.tier in MILESTONE_TIERS else None
    return up if up and up.tier == "GIANT" else None


def target(p, b):
    """T-5007: the nearest integration branch. Ambiguous ancestry must never default to trunk."""
    cur, seen = b, set()
    for _ in range(16):
        pid = cur.meta.get("parent")
        if not pid:
            return ""
        if not isinstance(pid, str) or not re.fullmatch(r"T-[0-9]+", pid) or pid in seen or pid == b.id:
            raise c.PolicyError(f"{b.id}: invalid or cyclic task ancestry, nothing merged")
        seen.add(pid)
        active = c.find_brief(p, pid)
        cur = active or archived_brief(p, pid)
        if not cur or cur.id != pid:
            raise c.PolicyError(f"{b.id}: cannot identify parent {pid}, nothing merged")
        if c.is_big(cur):
            if not active or cur.status in c.CLOSED or cur.meta.get("big_closed"):
                raise c.PolicyError(f"{pid} is closed or archived: nothing can land on big/{pid}")
            return f"big/{pid}"
    raise c.PolicyError(f"{b.id}: task ancestry too deep to determine the landing branch")


def trunk_hold(p, b):
    """Why a trunk-only landing path must leave this lane for a separate train."""
    try:
        name = target(p, b)
    except c.PolicyError as exc:
        return f"held: {exc}"
    return f"held: a child lands on {name} with its siblings via sampo lane train {b.id},IDS" if name else ""


def _direct(p, name):
    if _g(p, "symbolic-ref", "-q", f"refs/heads/{name}").returncode != 1:
        raise c.PolicyError(f"{name} is symbolic or unreadable. Expected a direct integration branch")


def branch(p, b):
    """big/<ID> for the big task b: made once, lazily, from the build head (the main checkout's HEAD), or from the tip of
    the nearest big ancestor's branch; its name and cut commit go on b's meta (big_branch, big_cut) for the children to
    read. It is a local branch only: nothing here pushes. -> {"branch", "sha" (the cut), "tip", "created"}"""
    from sampo import cli
    name = f"big/{b.id}"
    _direct(p, name)
    tip, created = _ref(p, name), False
    if not tip:
        up = anchor(p, b)
        start = branch(p, up)["tip"] if up else _g(p, "rev-parse", "HEAD").stdout.strip()
        if not start:
            raise cli.UsageError(f"{b.id}: the build branch has no commit to cut {name} from")
        made = _g(p, "update-ref", "--no-deref", f"refs/heads/{name}", start, _zero(p))
        tip, created = _ref(p, name), made.returncode == 0
        if not tip:
            raise c.PolicyError(f"{b.id}: could not make {name}: {made.stderr.strip() or 'git refused'}")
        cut = start if created else tip
    else:
        cut = str(b.meta.get("big_cut") or tip)
    if b.meta.get("big_branch") != name or b.meta.get("big_cut") != cut:
        def record(x):
            x.meta["big_branch"], x.meta["big_cut"] = name, cut

        cli.mutate(p, b.id, record, "big_branch", {"branch": name, "cut": cut})
        b.meta["big_branch"], b.meta["big_cut"] = name, cut
    return {"branch": name, "sha": cut, "tip": tip, "created": created}


def _landed(p, up, ids):
    """The ids among `ids` whose own work is on up's integration branch (a "Merge ID:" or "(ID)" subject, a Revert undoes)."""
    from sampo import lanes
    name = f"big/{up.id}"
    return lanes._merged_among(_main(p), list(ids), name) if ids and _ref(p, name) else set()


@functools.lru_cache(maxsize=16)
def _history(main, name, sha):
    """Of the newest 2,000 commits of the integration branch `name` at `sha`: ({commit: its parents}, {commit: the revert
    that undoes it there}, {task id: its newest `Merge ID:`}). A revert that was itself undone undoes nothing."""
    from sampo import lanes
    log = lanes._git(main, "log", "-2000", "--no-notes", "--no-show-signature", "-z", "--format=%H%x00%P%x00%s%x00%b", sha, "--")
    fields = log.stdout.split("\0")
    if log.returncode or fields[-1] or (len(fields) - 1) % 4:
        raise c.PolicyError(f"git could not read the history of {name}", then=f"git -C {shlex.quote(main)} log -2000 --oneline {sha} --")
    parents, undone, merges, quoted = {}, {}, {}, {}
    it = iter(fields)
    for commit, ups, subject, body in zip(it, it, it, it):
        parents[commit] = ups.split()
        if subject in quoted:  # named by its subject alone: that revert's message had no commit id
            undone.setdefault(commit, quoted.pop(subject))
        if m := re.match(r"Merge (T-\d+):", subject):
            merges.setdefault(m[1], commit)
        if commit in undone:
            continue
        if target := lanes._REVERT_TARGET.search(body):
            undone.setdefault(target[1], commit)
        elif m := re.fullmatch(r'Revert "(.+)"', subject):
            quoted.setdefault(m[1], commit)
    return parents, undone, merges


def reverted(p, up, kid, tip):
    """The revert that took back work of the child `kid`, whose lane stands at `tip`, on up's integration branch, or "": one that
    still stands and names one of its own commits (past its lane cut) or a merge that brought them in. Merging a later tip does
    not bring back what the revert took away, unless that lane had the revert in it and was built on past it."""
    name = f"big/{up.id}"
    ref = _ref(p, name)
    return _taken_back(_main(p), name, ref, kid.id, c.full_sha(str(kid.meta.get("lane_cut") or "")), tip) if ref else ""


# The two questions below are about commits by their full ids, so an answer never changes: each is asked of git once per
# process, however many pieces wait at each pick. A git that cannot say raises, and nothing is kept.

@functools.lru_cache(maxsize=4096)
def _within(main, old, new):
    """Whether the commit `old` is in the history of `new`."""
    from sampo import lanes
    code = lanes._git(main, "merge-base", "--is-ancestor", old, new).returncode
    if code not in (0, 1):
        raise c.PolicyError(f"git could not compare {old[:9]} with {new[:9]}",
                            then=f"git -C {shlex.quote(main)} merge-base --is-ancestor {old} {new}")
    return code == 0


@functools.lru_cache(maxsize=4096)
def _taken_back(main, name, ref, tid, cut, tip):
    """`reverted` for the branch `name` at the commit `ref`."""
    from sampo import lanes
    parents, undone, merges = _history(main, name, ref)
    if not undone:
        return ""
    own = {tip}
    if cut:  # its own line only: what it took in from the branch is a sibling's
        line = lanes._git(main, "rev-list", "--first-parent", f"{cut}..{tip}")
        if line.returncode:
            raise c.PolicyError(f"git could not read the lane of {tid}",
                                then=f"git -C {shlex.quote(main)} rev-list --first-parent {cut}..{tip}")
        own = set(line.stdout.split())
    if not own:  # a lane just made, with nothing of its own yet
        return ""
    named = {x for x in undone if x in own or x == merges.get(tid) or own.intersection(parents.get(x, [])[1:])}
    return next((r for r in sorted({undone[x] for x in named}) if not _within(main, r, tip)), "")


def joined_at(kid, up):
    """The commit at which the train recorded this child on up's integration branch, or ''."""
    stop = str(kid.meta.get("lane_stop") or "").split()
    return (c.full_sha(str(kid.meta.get("lane_stop_tip") or "")) or "") \
        if stop[:1] == ["integrated"] and stop[-1:] == [f"big/{up.id}"] else ""


def _brought(p, up, ids, by_id=None, refs=None):
    """The children among `ids` whose own work stands on up's integration branch: by the train's record on the child, else (a
    landing older than that record, a milestone) by a `Merge ID:` of its own there. A sibling's commit that only ends with
    `(ID)` brings nothing (T-10594's suffix rule is for trunk, where a lane lands under its own subject). `refs`: the branch
    tips one pick has read so far ({parent id: commit}), so that it reads each once."""
    name, main = f"big/{up.id}", _main(p)
    refs = {} if refs is None else refs
    if ids and up.id not in refs:
        refs[up.id] = _ref(p, name)
    if not ids or not (ref := refs[up.id]):
        return set()
    try:
        _parents, undone, merges = _history(main, name, ref)
    except c.PolicyError:  # T-13937: a git that cannot say proves nothing, so it holds
        return set()
    out = set()
    for i in ids:
        x = (by_id or {}).get(i) or c.find_brief(p, i) or archived_brief(p, i)
        tip = joined_at(x, up) if x else ""
        if not tip:
            if i in merges and merges[i] not in undone:
                out.add(i)
        else:
            with contextlib.suppress(c.PolicyError):  # the same: it holds
                cut = c.full_sha(str(x.meta.get("lane_cut") or ""))
                if _within(main, tip, ref) and not _taken_back(main, name, ref, i, cut, tip):
                    out.add(i)
    return out


def _sibling_deps(p, kid, up, by_id=None):
    sib = {i for i, _ in kids_of(p, up, list(by_id.values()) if by_id is not None else None).values()}
    return [d for d in c._deps(kid) if d in sib]


def unmet(p, kid, up, by_id=None, *, own=(), refs=None):
    """The ids the child `kid` of the big task `up` still waits on. A sibling it comes after is met only when its commits are
    ON up's integration branch (the lane is cut from that tip: a closed sibling that never landed there would be missing
    from it), or when it was dropped (its dependents are freed of it); any other dependency is met once closed, as
    everywhere."""
    from sampo import lanes
    sib = set(_sibling_deps(p, kid, up, by_id))
    on = None
    out = []
    for d in c._deps(kid):
        if d in own:  # T-5242: expand puts the milestone's children in depends_on for finish, not for its wave
            continue
        x = by_id.get(d) if by_id is not None else c.find_brief(p, d)
        if d in sib:
            if x is not None and x.status == "dropped":
                continue
            on = _brought(p, up, sorted(sib), by_id, refs) if on is None else on
            if d not in on:
                out.append(d)
        elif x is None or x.status not in c.CLOSED:
            # T-6105: an outside dependency whose merge is already on the build HEAD is met (the lanes' rule). A sibling is
            # not: the child is cut from big/<ID>, and HEAD's merge of a sibling does not put it there.
            # T-13937: a git that cannot say holds it (it is not met)
            try:
                met = lanes._merged_deps(_main(p), [d], require_log=True)
            except c.PolicyError:
                met = set()
            if d not in met:
                out.append(d)
    return out


def proved(p, kid, up):
    """The siblings `kid` comes after whose commits are on up's integration branch right now (what a brief may claim)."""
    deps = _sibling_deps(p, kid, up)
    on = _brought(p, up, deps)
    return [d for d in deps if d in on]


def why_waits(p, up, ids, by_id=None):
    """One phrase per id `unmet` returned: what the child is still waiting for."""
    out = []
    for d in ids:
        x = by_id.get(d) if by_id is not None else c.find_brief(p, d)
        if x is None:
            out.append(f"{d} has no brief")
        elif x.status == "done":
            out.append(f"{d} is closed but not on big/{up.id} yet")
        else:
            out.append(f"{d} is {x.status}")
    return out


def _checked_out(p, name):
    """The folder where the branch is checked out, or ''."""
    here, got = "", _g(p, "worktree", "list", "--porcelain")
    if got.returncode:  # T-8253: an unread list says nothing about who stands on the branch
        raise c.PolicyError(f"git could not list the worktrees, so {name} was not moved: run it again",
                            then=f"git -C {shlex.quote(p.root)} worktree list")
    for line in got.stdout.splitlines():
        if line.startswith("worktree "):
            here = line[9:]
        elif line == f"branch refs/heads/{name}":
            return here
    return ""


def _ident(p):
    return [] if _g(p, "config", "user.email").stdout.strip() else ["-c", "user.name=Sampo", "-c", "user.email=sampo@localhost"]


def _publish_sync(p, name, old, new):
    """Publish the precise candidate we checked, with the same direct, unoccupied ref guard as the train."""
    from sampo import train
    if (train._integration_base(_main(p), name) != old
            or _g(p, "update-ref", "--no-deref", f"refs/heads/{name}", new, old).returncode):
        raise c.PolicyError(f"{name} moved while it was synced. Run the command again", wait=True)


def sync(p, b, *, build=False, publish=True):
    """Merge the build branch (or the nearest big ancestor's branch) into big/<ID> without touching a worktree: a
    fast-forward when the branch has nothing of its own yet, else a merge commit made from git's own merge-tree. A
    conflict changes nothing and is named. -> {"branch", "from", "status", "sha", "conflicts"}"""
    name = branch(p, b)["branch"] if publish else f"big/{b.id}"
    up = None if build else anchor(p, b)
    if up:
        source, src = f"big/{up.id}", branch(p, up)["tip"]
    else:
        head = _g(p, "rev-parse", "--abbrev-ref", "HEAD").stdout.strip()
        source, src = (head if head and head != "HEAD" else "the build head"), _g(p, "rev-parse", "HEAD").stdout.strip()
    tip = _ref(p, name)
    res = {"branch": name, "from": source, "status": "up to date", "sha": tip, "conflicts": []}
    if _g(p, "merge-base", "--is-ancestor", src, tip).returncode == 0:
        return res
    if where := _checked_out(p, name):
        raise c.PolicyError(f"{name} is checked out in {where}: sync moves the branch without a worktree, so leave it first")
    if _g(p, "merge-base", "--is-ancestor", tip, src).returncode == 0:
        new, res["status"] = src, "fast-forwarded"
    else:
        # --no-messages: with -z, git's prose follows the names behind an empty one, and the listing read as unreadable
        r = _g(p, "merge-tree", "--write-tree", "--name-only", "--no-messages", "-z", tip, src)
        lines = c.git_paths(r.stdout)  # the tree id, then each conflicted name, NUL-ended; None when unreadable
        if r.returncode not in (0, 1):  # 1 is "conflicts"; anything else is git not doing the merge at all (T-4222 review)
            ver = _g(p, "version").stdout.strip() or "this git"
            if r.returncode == 129 or "write-tree" in r.stderr:
                raise c.PolicyError(f"{name}: sync needs git 2.38 or newer (merge-tree --write-tree); {ver} lacks it. "
                                    f"Merge by hand: git worktree add <dir> {name}, git merge {source} there, then "
                                    f"git worktree remove <dir>")
            raise c.PolicyError(f"{name}: git merge-tree failed ({r.returncode}): {c.fit(r.stderr.strip(), 160) or 'no message'}")
        if r.returncode != 0:
            files = lines[1:] if lines else []  # a display: unreadable names fall to the git message below
            res.update(status="conflict", conflicts=files or [c.fit(r.stderr.strip() or "git could not merge", 120)])
            return res
        if lines is None:  # the merged tree's id is needed to commit: refuse rather than commit nothing
            raise c.PolicyError(f"{name}: git could not read the merged tree; nothing was committed. Retry.")
        made = _g(p, *_ident(p), "commit-tree", lines[0], "-p", tip, "-p", src, "-m", f"Merge {source} into {name}")
        new = made.stdout.strip()
        if made.returncode or not new:
            raise c.PolicyError(f"{name}: the merge commit failed: {made.stderr.strip() or 'git refused'}")
        res["status"] = "merged"
    if publish:
        _publish_sync(p, name, tip, new)
    res["sha"] = new
    return res


def _main_only(p, what):
    """`big run` and `big sync` count every lane and move refs of the repository: in a lane they would count its own as
    the whole (the lane sees a different set of slots), so they are for the main checkout."""
    from sampo import cli
    if p.lane:
        raise cli.UsageError(f"sampo big {what} runs from the main checkout, not a lane: run it from the main checkout")


def task_sync(p, args):
    from sampo import cli
    _main_only(p, "sync")
    b = cli.need_brief(p, args.id)
    _need_big(b)
    r = sync(p, b)
    if r["status"] == "conflict":
        lines = [f"{r['branch']}: merging {r['from']} conflicts in {len(r['conflicts'])} place(s), nothing changed:"]
        lines += [f"  ✗ {f}" for f in r["conflicts"][:20]]
        lines.append(f"Resolve it by hand: git worktree add <dir> {r['branch']}, git merge {r['from']} there, fix the files and "
                     f"commit, then git worktree remove <dir>; sampo big sync {args.id} afterwards finds it up to date.")
        cli.out(args, r, "\n".join(lines))
        return 1
    text = {"up to date": f"{r['branch']} is up to date with {r['from']}",
            "fast-forwarded": f"{r['branch']} fast-forwarded to {r['from']} ({r['sha'][:9]})",
            "merged": f"{r['branch']} merged {r['from']} ({r['sha'][:9]})"}[r["status"]]
    return cli.out(args, r, text)


# ---------------------------------------------------------------- the close

CLOSE_MARK = "big_close"  # the brief's stage marker, written only for the merge: a crash leaves it, the next close finishes


def _open_children(p, b, st=None):
    """The children of b that are not done yet (landed and dropped children are done)."""
    st = st or wave_state(p, b)
    return [r for k in ("running", "problems", "waiting", "ready") for r in st[k]]


def _close_children(p, b):
    """Read only the current wave and its archived members. A done label alone cannot prove a landing."""
    briefs = c.load_briefs(p)
    st = wave_state(p, b, briefs)
    open_ = _open_children(p, b, st)
    if open_:
        ids = ", ".join(f"{r['key']} {r['id']}" for r in open_)
        raise c.PolicyError(f"{b.id}: {len(open_)} child(ren) still open ({ids}): the close waits for them. sampo big run "
                            f"{b.id} hands out the ready ones; sampo big status {b.id} shows the rest. Nothing changed.")
    ids = [row["id"] for row in st["landed"]]
    if not ids:
        raise c.PolicyError(f"{b.id}: no children landed. Expand and run the plan before closing it")
    by_id = {x.id: x for x in briefs}
    landed = _landed(p, b, ids)
    children = []
    for tid in ids:
        kid = by_id.get(tid) or archived_brief(p, tid)
        if not kid or tid not in landed or kid.meta.get("parent") != b.id:
            raise c.PolicyError(f"{b.id}: {tid} is missing from the plan or big/{b.id}. Review the wave before closing")
        children.append(kid)
    return children


def _close_inputs(b, children):
    """Recheck the exact contract and review stamps after the potentially long gate and postmerge waits."""
    def stamp(x):
        fields = ("parent", "scope", "depends_on", "big_key", "big_sig", "big_cut", "big_closed", "lane_cut",
                  "accepted_tip", "reviewed_tip", "prior_lanes", "lane_stop_tip", "lane_stop")
        return (x.id, x.title, x.status, x.tier, x.section("Acceptance criteria"),
                tuple(str(x.meta.get(k)) for k in fields))
    return stamp(b), tuple(b.section(k) for k in (*SECTIONS, "Children")), tuple(stamp(x) for x in children)


def _in_scratch(p, tip, cmd, timeout, b=None):
    """cmd run in a detached scratch worktree at tip (the candidate tree), which is removed after: (exit code, output).
    Nothing of the main checkout or of any branch moves."""
    import shutil
    from sampo import cli, lanes
    # A rule may have become active during integration, or this may be a resumed close.
    cli._admit_suite(None, [cmd])
    main = _main(p)
    wt = lanes.verify_scratch("sampo-bigclose-", main)  # T-14627: none on a full disk
    try:
        if _g(p, "worktree", "add", "-q", "--detach", wt, tip).returncode:
            raise c.PolicyError(f"could not check out {tip[:9]} in a scratch tree to run {c.fit(cmd, 80)!r}")
        cli.guard_stored(p, b, cmd, root=wt)  # with b's grants, and its scripts as the candidate has them, not as trunk does
        return c.run_command(wt, cmd, timeout, env=lanes.cpu_env(p), priority=True)
    finally:
        _g(p, "worktree", "remove", "--force", wt)
        shutil.rmtree(wt, ignore_errors=True)
        _g(p, "worktree", "prune")
        c.scratch_release(wt)


def _tail(out, n=240):
    return (out or "").strip()[-n:] or "no output"


def _project_checks(p, b):
    """Both a fresh close and its recovery need a complete list of authorized checks."""
    from sampo import cli
    checks = c.read_meta(p).get("checks", [])
    if not isinstance(checks, list) or any(not isinstance(x, str) or not x.strip() for x in checks):
        raise c.PolicyError(f"{b.id}: cannot determine the full set of checks")
    for check in checks:
        cli.guard_stored(p, b, check)
    return checks


def _gate_commands(p, main, b):
    """T-5083: a fresh close records the gate as the verification. Include every project check."""
    from sampo import lanes
    checks = _project_checks(p, b)
    suite = lanes.pm_cmd(main, p=p)
    # In live projects pm_cmd can itself be the list of checks. Run those individually.
    joined = " && ".join(f"( {x} )" for x in checks)
    if not suite or suite == joined:
        return checks
    # Only the built-in cache prefix has a known uncached equivalent. A user command with
    # different environment assignments must still run, even when its last words match.
    if not os.environ.get("FM_POSTMERGE_CMD") and suite == "SAMPO_CACHE_FULL=1 python3 plugin/tests/run.py" and \
            "python3 plugin/tests/run.py" in checks:
        suite = "python3 plugin/tests/run.py"
    return [suite, *(x for x in checks if x != suite)]


def _dirty(p):
    """True when the main checkout has staged or uncommitted changes to tracked files."""
    return bool(_g(p, "diff", "--quiet").returncode or _g(p, "diff", "--cached", "--quiet").returncode)


def _milestone_merge(p, b, sha):
    """Return both parents only for the recorded milestone merge still effective on the build branch."""
    from sampo import lanes
    if not c.full_sha(sha):
        return []
    info = _g(p, "show", "-s", "--format=%P%n%s", sha)
    parents, _, subject = info.stdout.partition("\n")
    if (info.returncode or not subject.startswith(f"Merge {b.id}:") or len(parents.split()) != 2
            or lanes._pm_in_effect(_main(p), sha) is not True):
        return []
    return parents.split()


def _advance_giant(p, up, b, sha):
    """T-5243: follow a completed landing only. Never replace independent programme work."""
    name = f"big/{up.id}"
    old = _ref(p, name)
    if not old:
        return  # never cut
    head = _g(p, "rev-parse", "HEAD").stdout.strip()
    ref = f"refs/heads/{name}"
    if not _milestone_merge(p, b, sha):
        raise c.PolicyError(f"{b.id}: cannot verify its merge on the build branch, {name} was not moved")
    if old == head:
        return
    rc = _g(p, "merge-base", "--is-ancestor", old, head).returncode
    if rc not in (0, 1):
        raise c.PolicyError(f"{b.id} landed as {sha[:9]}, but git could not check {name} (exit {rc}). "
                            f"Left intact. Retry sampo big close {b.id}")
    if (rc == 1 or _checked_out(p, name) or _g(p, "symbolic-ref", "-q", ref).returncode != 1
            or _g(p, "update-ref", "--no-deref", ref, head, old).returncode):
        raise c.PolicyError(f"{b.id} landed as {sha[:9]}, but {name} has independent work, is in use or moved: "
                            f"left intact. Check it, then run sampo big sync {up.id}")


def _close_changelog(b, args):
    """Validate before any checks. The explicit option overrides the saved entry and the title."""
    from sampo import cli, lanes
    raw = getattr(args, "changelog", None)
    if raw is None:
        raw = lanes.close_fields(b.section(lanes.CLOSE_FIELDS)).get("changelog") or b.title
    if re.match(r"\s*none\b", raw, re.I):
        return ""
    line, why = lanes.close_line(raw, "changelog", b.id)
    if why:
        raise cli.UsageError(f"{b.id}: {why}. Supply a valid --changelog line or 'none: <reason>'")
    return line


def _close_criteria(b):
    blocks, errors = parse_blocks(b.section("Integration"), integration=True)
    if errors:
        raise c.PolicyError(f"{b.id}: Integration {errors[0]['problem']}. Nothing changed.")
    crit = [x for block in blocks for x in block["criteria"]]
    if not crit:
        raise c.PolicyError(f"{b.id}: the Integration section has no criterion: sampo big check {b.id} says what to add. "
                            "Nothing changed.")
    for text, verify in crit:
        if not verify:
            raise c.PolicyError(f"{b.id}: integration criterion {c.fit(text, 60)!r} has no verify command. Nothing changed.")
    return crit


def _run_integration(p, b, tip, crit):
    for text, verify in crit:
        # Brief edits after expansion bypass the initial plan check. Reapply its blocking rules.
        if weak := _weak("Integration", text, verify, _main(p)):
            raise c.PolicyError(f"{b.id}: Integration {weak[0]['problem']}. Nothing changed.")
    for text, verify in crit:  # stage 2: the Integration criteria, on the candidate tree
        code, out = _in_scratch(p, tip, verify, c.load_scaled(900), b)
        if code:
            raise c.PolicyError(f"{b.id}: integration criterion {text!r} is red (exit {code}), nothing changed: {_tail(out)}")


def _giant_evidence(p, b):
    """T-5244: a status, a commit subject or the programme ref alone cannot prove a milestone landed."""
    plan = analyse(b, _main(p))
    briefs = c.load_briefs(p, include_archive=True)
    by_id = {x.id: x for x in briefs}
    kids = kids_of(p, b, briefs)
    scope = {x["key"]: _sig(x) for x in parse_blocks(b.section("Breakdown"))[0]}
    if not plan["ok"] or not kids or set(kids) != set(scope):
        raise c.PolicyError(f"{b.id}: check and expand the entire programme before closing it")
    proof = {}
    for key, (tid, sig) in kids.items():
        if sig != scope[key]:
            raise c.PolicyError(f"{b.id}: milestone {tid} changed since expansion. Review its scope before closing")
        kid = by_id.get(tid)
        sha = kid and kid.meta.get("big_closed")
        if (not kid or kid.status == "dropped" or kid.meta.get("big_key") != key or kid.meta.get("parent") != b.id
                or giant_of(p, kid, by_id) is None or not _milestone_merge(p, kid, sha)):
            raise c.PolicyError(f"{b.id}: milestone {tid} is open or its close merge is missing from the build branch. "
                                f"Check sampo big status {tid} before closing the programme")
        proof[tid] = sha
    return proof


def _close_giant(p, args, b):
    """Each milestone passed its own gates. Only programme Integration runs here, on a fixed build head."""
    from sampo import cli, lanes
    head = c.full_sha(_g(p, "rev-parse", "HEAD").stdout.strip())
    if not head or _dirty(p) or _g(p, "rev-parse", "-q", "--verify", "MERGE_HEAD").stdout.strip():
        raise c.PolicyError(f"{b.id}: close needs a clean build checkout with no merge in progress")
    proof = _giant_evidence(p, b)
    if closed := b.meta.get("big_closed"):
        if c.full_sha(closed) and _g(p, "merge-base", "--is-ancestor", closed, head).returncode == 0:
            return cli.out(args, {"id": b.id, "status": "closed", "sha": closed}, f"{b.id} is closed at {closed[:9]}")
        raise c.PolicyError(f"{b.id}: cannot verify the previous programme close on this build branch")
    if b.status in c.CLOSED:
        raise c.PolicyError(f"{b.id} is already {b.status}: nothing to close")
    crit = _close_criteria(b)
    _run_integration(p, b, head, crit)

    def record(x):
        if (x.status != b.status or x.tier != b.tier or x.meta.get("big_closed") or _close_criteria(x) != crit
                or _giant_evidence(p, x) != proof or _g(p, "rev-parse", "HEAD").stdout.strip() != head):
            raise c.PolicyError(f"{b.id}: programme or build changed during Integration. Run sampo big close {b.id} again")
        x.append_log(f"closed: programme Integration passed on build {head[:9]}")
        x.meta["big_closed"] = head

    try:
        with lanes.train_lock_closing(p):
            cli.mutate(p, b.id, record, "big_close", {"sha": head, "giant": True, "gates": False})
    except c.LockTimeout as e:
        raise c.PolicyError(f"{b.id}: busy, run sampo big close {b.id} again") from e
    return cli.out(args, {"id": b.id, "status": "closed", "sha": head, "gates": False},
                   f"{b.id}: programme Integration passed at {head[:9]}. Run sampo finish {b.id}")


def _merge_stage(head, tip, tree):
    # Brief headers round-trip flat string lists. A dict comes back as its repr.
    return ["merging", head, tip, tree]


def _can_resume(p, b, head, tip, up):
    """A title is not proof of a close. Match the effective merge, both parents and the staged tree."""
    parents = _milestone_merge(p, b, head)
    if not parents or parents[1] != tip:
        return False
    marker = b.meta.get(CLOSE_MARK)
    tree = c.full_sha(_g(p, "rev-parse", f"{head}^{{tree}}").stdout.strip())
    if tree and marker == _merge_stage(parents[0], tip, tree):
        return True
    # Older markers did not include a tree. Only the changelog and the build's ANDON file
    # can differ from the reviewed candidate. A partial marker also needs the earlier receipt.
    from sampo import lanes
    if _g(p, "diff", "--quiet", tip, head, "--", ".", ":(exclude)CHANGELOG.md",
          f":(exclude){lanes.ANDON}").returncode:
        return False
    legacy = {"stage": "merging", "build": parents[0], "big": tip}
    if marker in (legacy, str(legacy)):
        return True
    return not up and marker in ({"stage": "merging"}, "{'stage': 'merging'}") and any(
        e.get("task") == b.id and (d := e.get("data") or {}).get("sha") == head and d.get("tip") == tip and d.get("gates")
        for e in c.ledger_events(p, ["big_close"]))


def _build_position(p):
    """The checked-out build ref and its commit. Branches at the same commit are distinct close targets."""
    ref = _g(p, "symbolic-ref", "-q", "HEAD").stdout.strip()
    if not ref.startswith("refs/heads/"):
        raise c.PolicyError("sampo big close needs a build branch in the main checkout (detached HEAD or unreadable ref)")
    head = c.full_sha(_ref(p, ref.removeprefix("refs/heads/")))
    if not head:
        raise c.PolicyError("sampo big close could not read the build branch commit")
    return ref, head


class CommitFailed(c.PolicyError):
    """git refused the merge commit (a hook, signing): the merge is still in the index, exactly as the close prepared it."""
    git = ""  # git's own words


@contextlib.contextmanager
def _others_red():
    """A landed merge that is red holds every landing: that says nothing of this task, so the refusal asks to wait."""
    try:
        yield
    except c.PolicyError as e:
        e.wait = True
        raise


def _still_wanted(p, b, args):
    """TREE 2.3: a close nobody watches (--unattended) asks again under the merge lock, after gates that can take hours:
    whether Sampo was paused, or the switch it runs on was taken back. No commit is made then."""
    when = getattr(args, "unattended", None)
    if not when:
        return
    from sampo import ahead, bigjoin
    why = "Sampo is paused" if ahead.paused(p) else "sampo big join was switched off" if when == "on" and not bigjoin.on(p) else ""
    if why:
        raise c.PolicyError(f"{b.id}: {why}: nothing was merged", wait=True,
                            then="sampo pause" if ahead.paused(p) else f"sampo big status {b.id}")


@contextlib.contextmanager
def _unattended_merge(p, b, args, tip):
    """TREE 2.3: a merge nobody watches is not left open in the main checkout, where it blocks every other landing. When it
    can't be finished it is aborted and the refusal says so. A merge found there is left alone, unless git refused its commit:
    then it is known to be exactly this close's own. A close someone typed leaves it open to be fixed, as before."""
    def pending():
        return _g(p, "rev-parse", "-q", "--verify", "MERGE_HEAD").stdout.strip()
    found = pending()
    try:
        yield
    except (c.PolicyError, c.LockTimeout) as e:
        if not getattr(args, "unattended", None) or pending() != tip or found and not isinstance(e, CommitFailed):
            raise
        from sampo import cli
        gone = _g(p, "merge", "--abort")
        said = (f"{b.id}: the merge was aborted and nothing changed on the build branch: " if not gone.returncode else
                f"{b.id}: the merge is still open in the main checkout, git could not abort it ({_tail(gone.stderr, 120)}): ")
        if not gone.returncode:
            cli.mutate(p, b.id, lambda x: x.meta.pop(CLOSE_MARK, None), "big_close", {"stage": "aborted"})
        why = f"git refused the merge commit: {e.git}" if isinstance(e, CommitFailed) else str(e)
        then = f"git -C {shlex.quote(p.root)} status" if gone.returncode else getattr(e, "then", None) or f"sampo big status {b.id}"
        raise c.PolicyError(said + why, wait=isinstance(e, c.LockTimeout), then=then) from e


def task_close(p, args):
    """sampo big close ID (`_close_task`). A wait that comes after the gates ran, a busy lock too, is marked as lost (`wait`
    = "lost"): the next try pays for them again, so a caller that retries by itself must be able to tell it from a cheap one."""
    gated = []
    from sampo import hitl
    tid = str(args.id).upper()
    try:
        with hitl.landing(p, [tid], "big close", f"sampo big close {tid}") as door:
            return _close_task(p, args, gated, door)
    except (c.PolicyError, c.LockTimeout) as e:
        if gated and getattr(e, "wait", True):
            e.wait = "lost"
        raise


def _close_task(p, args, gated, door):
    """T-5010: `sampo big close ID` lands the finished big task as one Merge commit on the build branch. Staged and
    re-runnable: refused while a child is open; big/ID is synced with the build branch; the Integration criteria run on
    the candidate tree; the full gates run once on it; then, under the merge lock, the merge (and the changelog line)
    is committed. A red stage changes nothing on the build branch. A re-run finds what a crash left (a merge in
    progress, or its commit) and finishes it. Unlike an explicit sync, the close prepares a detached candidate,
    so a failed check leaves both branches and the parent brief unchanged."""
    from sampo import cli, lanes
    _main_only(p, "close")
    if os.path.realpath(p.root) != os.path.realpath(_main(p)):
        raise c.PolicyError("sampo big close runs from the main checkout")
    b = cli.need_brief(p, args.id)
    _need_big(b)
    parent = target(p, b)
    up = giant_of(p, b)
    if parent and (not up or b.meta.get("parent") != up.id or b.id not in {i for i, _ in kids_of(p, up).values()}):
        raise c.PolicyError(f"{b.id}: cannot close separately under {parent}: only direct GIANT milestones may land")
    if b.tier == "GIANT":
        return _close_giant(p, args, b)
    main, name = _main(p), f"big/{b.id}"
    _direct(p, name)
    base = tip = c.full_sha(_ref(p, name))
    if not tip:
        raise c.PolicyError(f"{b.id}: no integration branch. Run sampo big run {b.id} before closing")
    build, head = _build_position(p)
    if closed := b.meta.get("big_closed"):
        parents = _milestone_merge(p, b, closed)
        if not parents or parents[1] != tip:
            raise c.PolicyError(f"{b.id}: cannot verify the recorded close on this build. Check its merge before retrying")
        if up:
            _advance_giant(p, up, b, b.meta["big_closed"])
        return cli.out(args, {"id": b.id, "status": "closed", "sha": b.meta["big_closed"]},
                       f"{b.id} is closed: its merge {b.meta['big_closed'][:9]} is on the build branch; nothing to do")
    if _g(p, "merge-base", "--is-ancestor", tip, head).returncode == 0 and \
            _g(p, "log", "-1", "--format=%s", "HEAD").stdout.startswith(f"Merge {b.id}:"):
        if not _can_resume(p, b, head, tip, up):
            raise c.PolicyError(f"{b.id}: no matching staged merge to resume. Nothing changed")
        return _record(p, args, b, head, tip, gate="", resumed=True, up=up)  # a crash after the commit: only the bookkeeping is left
    if b.status in c.CLOSED:
        raise c.PolicyError(f"{b.id} is already {b.status}: nothing to close")
    if not _g(p, "rev-parse", "-q", "--verify", "MERGE_HEAD").stdout.strip() and _dirty(p):  # before any criterion or gate
        raise c.PolicyError(f"{b.id}: the main checkout has uncommitted changes to tracked files, which the merge would "
                            "carry: commit or stash them, nothing was merged")
    if up:
        own = {i for i, _ in kids_of(p, b).values()}
        if not own or unmet(p, b, up, own=own):
            raise c.PolicyError(f"{b.id}: expand the milestone and satisfy its dependencies before closing")
    children = _close_children(p, b)
    inputs = _close_inputs(b, children)
    changelog = _close_changelog(b, args)
    crit = _close_criteria(b)
    gate = _gate_commands(p, main, b)
    if not gate:
        raise c.PolicyError(f"{b.id}: no full gate configured. Use sampo check add or FM_POSTMERGE_CMD before closing")
    # the person's land stage, before any gate: the yes to a piece joined it to big/ID, and this puts the whole on the trunk
    door.ask()
    cli._admit_suite(None, gate)
    res = sync(p, b, build=True, publish=False)  # stage 1: detached candidate until every check passes
    if res["status"] == "conflict":
        raise c.PolicyError(f"{b.id}: {res['branch']} and {res['from']} conflict in {len(res['conflicts'])} place(s), "
                            f"nothing changed: {', '.join(res['conflicts'][:5])}. sampo big sync {b.id} says how to resolve it.")
    tip = res["sha"]
    if getattr(args, "unattended", None):  # asked first too: a hold that stands would refuse only after hours of gates, each time
        _still_wanted(p, b, args)
        with _others_red():
            lanes.pm_wait(p, main, [b.id], tip)
    gated.append(tip)
    _run_integration(p, b, tip, crit)
    for command in gate:  # stage 3: each gate on a clean checkout of the same candidate
        code, out = _in_scratch(p, tip, command, c.load_scaled(3600), b)
        if code:
            raise c.PolicyError(f"{b.id}: the full gates are red at {tip[:9]} (exit {code}), nothing changed: {_tail(out)}")
    moved = (f"{b.id}: the build branch or {name} moved while the gates ran, nothing changed: run "
             f"sampo big close {b.id} again")
    if _build_position(p) != (build, head) or _ref(p, name) != base:
        raise c.PolicyError(moved, wait=True)
    # T-4805 exempt: the landing is logged by _record below (lanes.log_merged on the merge commit), on the resumed path too
    hold = lanes.land_holds(p, b, main, tip, base=head, review=False)  # the same holds every trunk move makes (private terms, guard, self)
    # T-5968: big/ID has no lane tip of its own: its review is the children's, each reviewed when it merged in, so every
    # commit it adds (a patch of its own, not a merge) must match one a child's accepted tip carries; any other is a
    # hand commit on the integration branch that nobody reviewed
    hold = hold or _unreviewed(p, b, head, tip, children)
    if hold:
        raise c.PolicyError(f"{b.id}: {getattr(hold, 'bare', None) or hold}; nothing was merged")
    os.makedirs(lanes._pm_dir(p), exist_ok=True)
    with _others_red():
        lanes.pm_wait(p, main, [b.id], tip)  # T-9133: a record's red classes run on the merged tree first, before any lock; a pass lifts the hold
    try:
        with lanes.train_lock_closing(p):  # stage 4: no train runs beside the commit (T-4540), then the lock a lane's merge takes
            with c.lock(lanes._pm_dir(p)):
                with _others_red():
                    lanes._pm_check(p, main, [b.id], tip, files=lanes._pm_land_files(main, tip))  # no landed merge is red while this one lands (T-3141; T-9056: only the merges touching a conflict's classes wait; T-9133: or this tree passes its classes)
                if _build_position(p) != (build, head) or _ref(p, name) != base:  # checked again, under the locks
                    raise c.PolicyError(moved, wait=True)
                _still_wanted(p, b, args)
                current = cli.need_brief(p, b.id)
                if (_close_inputs(current, _close_children(p, current)) != inputs
                        or _close_changelog(current, args) != changelog
                        or _gate_commands(p, main, current) != gate):
                    raise c.PolicyError(f"{b.id}: plan, child review, changelog or gates changed while closing. Nothing was merged",
                                        wait=True)
                _direct(p, name)
                if tip != base:
                    if tip == head:
                        raise c.PolicyError(f"{b.id}: {name} adds nothing the build branch lacks: nothing to merge")
                    if _dirty(p) or _g(p, "rev-parse", "-q", "--verify", "MERGE_HEAD").stdout.strip():
                        raise c.PolicyError(f"{b.id}: build checkout changed during checks. Nothing was merged", wait=True)

                def put():  # the sync's own merge moves big/ID first: the pieces in it are the ones the stage was asked about
                    if tip != base:
                        _publish_sync(p, name, base, tip)
                    with _unattended_merge(p, b, args, tip):
                        return _merge(p, changelog, b, head, tip, children)
                sha = door.put(put)
    except c.LockTimeout as e:
        raise c.PolicyError(f"{b.id}: {e}: a train or another close holds the trunk; nothing was merged, run "
                            f"sampo big close {b.id} again", wait=True) from e
    finally:  # T-5981: a hand revert the check above settled under those locks reopens its task now they are down
        lanes._pm_reopen_due(p, main)
    return _record(p, args, b, sha, tip, gate, up=up)  # outside the locks: pm_record and pm_set take the pm one themselves


LANE_PRIORS = 64  # "CUT:TIP" strings of earlier hand-outs a brief keeps: 32 hand-outs of one child, ~5 KB of front matter at
# most; past that the oldest fall off, and their work is held at the close ("no child's reviewed work"), never carried
_FULL_SHA = r"[0-9a-f]{40}|[0-9a-f]{64}"


def _prior_lanes(meta):
    """The `prior_lanes` entries of a brief that are well formed: ['CUT:TIP', ...] with both halves full shas. The one
    reader of the field, for the writer (what it keeps) and the close (what it counts): an entry that is not one is dropped
    by both alike."""
    got = meta.get("prior_lanes") or []
    return [r for r in (got if isinstance(got, list) else [got])
            if isinstance(r, str) and re.fullmatch(f"(?:{_FULL_SHA}):(?:{_FULL_SHA})", r)]


def lane_base(p, kid, kept=False):
    """The commit a new lane for the child `kid` starts from: the tip of its parent's integration branch, as sampo big run
    cuts it, so it holds its siblings' work and the close can count its own. '' for a task that is no child of a big one.
    Refused while a sibling it comes after is not on that branch, but for a lane whose branch was `kept`: it is recovered."""
    up = None if c.is_big(kid) else anchor(p, kid)
    if up is None:
        return ""
    if not kept and (waits := unmet(p, kid, up)):
        raise c.PolicyError(f"{kid.id} waits on {', '.join(waits)}: its lane is cut from big/{up.id} once their commits are on "
                            f"it ({'; '.join(why_waits(p, up, waits))})", then=f"sampo big status {up.id}")
    return branch(p, up)["tip"]


def put_lane_cut(x, cut):
    """The lane cut on the brief `x`; what the earlier lane was reviewed at moves to `prior_lanes` with its own cut."""
    was = str(x.meta.get("lane_cut") or "")
    tips = [str(x.meta[k]) for k in ("accepted_tip", "reviewed_tip") if x.meta.get(k)]
    if was and was != cut and tips:  # flat "CUT:TIP" strings: the brief's front matter keeps no nested values
        prior = _prior_lanes(x.meta)
        for t in tips:
            if f"{was}:{t}" not in prior:
                prior.append(f"{was}:{t}")
        x.meta["prior_lanes"] = prior[-LANE_PRIORS:]
    x.meta["lane_cut"] = cut


def _record_lane_cut(p, kid, cut):
    """T-5968: the commit a child's lane starts from (`lane_cut` on its brief, set at every hand-out: the integration
    branch's tip its brief names as <BASE>, which the builder's `sampo lane start` holds its lane to), where its own work
    starts: the close counts the child's reviewed commits from here, never from whatever the build branch holds.
    T-6025: a child handed out again gets the new cut (the first would count every commit that landed on big/ID since as the
    new lane's own, a hand commit among them); what the earlier lane was reviewed at moves to `prior_lanes` with its own cut,
    so work it already landed stays covered. A cut that cannot be recorded for a child that already has one raises (the
    caller does not launch it: the old cut is stale); with none on record the child just counts none at the close."""
    from sampo import cli
    old = str(kid.meta.get("lane_cut") or "")
    if old == cut:
        return
    if not re.fullmatch(_FULL_SHA, cut or ""):
        if old:
            raise c.PolicyError(f"{kid.id}: the integration branch tip {cut!r} is not a commit: its lane cut was not renewed")
        return

    try:
        cli.mutate(p, kid.id, lambda x: put_lane_cut(x, cut), "big_lane_cut", {"cut": cut})
        kid.meta["lane_cut"] = cut
    except Exception as e:  # noqa: BLE001 — see above: stale cut = no launch; no cut = the close holds this child's work
        if old:
            raise
        print(f"big: {kid.id}: its lane cut was not recorded ({type(e).__name__}); the close will hold its commits",
              file=sys.stderr)


def _unreviewed(p, b, head, tip, children):
    """T-5968: '' when every non-merge commit big/ID adds over the build branch (`head..tip`) carries the patch of a commit
    some child of `b` was accepted or reviewed at (its accepted_tip / reviewed_tip stamp; patch ids, so a rebase of the child
    keeps it), and every merge commit among them holds nothing of its own (its tree is its parents' re-merge), else why the
    close must not merge them. Unreadable history is a hold (fails closed). A child's reviewed commits are counted from where
    its lane was cut (`lane_cut`, recorded at every hand-out; earlier hand-outs in `prior_lanes`), along its own line only:
    never `head..stamp`, which holds whatever else the build branch carried (a hand commit a lane then started on).
    T-6025: no fallback: a child with no recorded cut counts none, and so does a lane whose line does not start at its cut
    (the stamp's history was not cut where the brief says: what sits under it is not the child's). The patch ids are
    whitespace-exact (lanes.patch_ids), and counted as a multiset: a patch twice on the branch needs two reviewed copies."""
    from sampo import lanes
    mine = lanes.patch_ids(_main(p), tip, head, no_merges=True)
    if mine is None:
        return (f"{lanes.patch_ids_why() or 'the commits on the integration branch could not be read'}; "
                f"nothing was merged")  # T-6025: an old git is named, not blamed on the branch
    own = lanes.merges_with_content(_main(p), tip, head)
    if own is None:
        return "the merges on the integration branch could not be read; nothing was merged"
    if own:
        return (f"{len(own)} merge commit(s) on {b.meta.get('big_branch') or 'big/' + b.id} carry content of their own "
                f"({own[0][0][:9]}: {own[0][1]}): a hand edit made inside a merge is nobody's reviewed work; nothing was merged")
    mine = [i for i in mine if i != "empty"]  # a commit with no change carries nothing to review
    if not mine:
        return ""
    reviewed = Counter()  # patch id -> how many reviewed commits carry it (a patch twice on big/ID needs two)
    for kid in children:  # an unrelated, dropped or unlanded child cannot vouch for these patches
        by_cut = {str(kid.meta.get("lane_cut") or ""):
                  [str(kid.meta[k]) for k in ("accepted_tip", "reviewed_tip") if kid.meta.get(k)]}
        for r in _prior_lanes(kid.meta):
            old_cut, _, old_tip = r.partition(":")
            by_cut.setdefault(old_cut, []).append(old_tip)
        for cut, stamps in by_cut.items():
            lane = Counter()  # one lane's reviewed commits: the larger of its stamps' (accepted covers reviewed)
            for stamp in stamps:
                if not re.fullmatch(_FULL_SHA, cut) or not re.fullmatch(_FULL_SHA, stamp):
                    continue  # no recorded cut (a legacy child, or one never cut): counts none, never a guessed base
                if not lanes.line_starts_at(_main(p), stamp, cut):
                    continue  # the lane was not cut where the child's brief says: its line holds what it did not write
                got = lanes.patch_ids(_main(p), stamp, cut, no_merges=True, first_parent=True)
                lane |= Counter(got or [])
            reviewed += lane
    extra = list((Counter(mine) - reviewed).elements())
    if extra:
        return (f"{len(extra)} commit(s) on {b.meta.get('big_branch') or 'big/' + b.id} are no child's reviewed work "
                f"(a hand commit on the integration branch, or a child's work whose lane cut is not on record or does not "
                f"match its review): review it through a child task; nothing was merged")
    return ""


def _resume_changelog(p, tip, staged, changelog):
    """A prepared tree may hold a release note from a failed commit. Only reuse the same requested addition."""
    if _g(p, "diff", "--quiet", tip, staged, "--", "CHANGELOG.md").returncode == 0:
        return True
    if not changelog:
        return False
    try:
        addition = f"\n- {c.redact_local(changelog)}\n"
    except c.PrivateTermsUnreadable:
        return False
    old = _g(p, "show", f"{tip}:CHANGELOG.md")
    new = _g(p, "show", f"{staged}:CHANGELOG.md")
    before, found, after = new.stdout.partition(addition)
    return not old.returncode and not new.returncode and bool(found) and before + "\n" + after == old.stdout


def _merge(p, changelog, b, head, tip, children=()):
    """The merge (or the one a crash left in progress) and its changelog line, committed on the build branch. Returns the
    merge's sha. Runs under the train's lock, then the postmerge lock; it takes the state lock inside them (cli.mutate),
    the order every landing keeps (pm, then state)."""
    from sampo import cli, lanes
    mh = _g(p, "rev-parse", "-q", "--verify", "MERGE_HEAD").stdout.strip()
    if mh:  # a crashed close's merge is still in the index: it is finished, not started again
        if mh != tip:
            raise c.PolicyError(f"{b.id}: a merge of another commit is under way in the main checkout: finish or abort it "
                                f"(git merge --abort), then run sampo big close {b.id} again")
        # A paused merge can carry unrelated edits. Resume only the exact candidate,
        # or the exact prepared tree left by our failed commit. Leave any other index alone.
        staged = c.full_sha(_g(p, "write-tree").stdout.strip())
        if (not staged or _g(p, "diff", "--quiet").returncode or
                (_g(p, "diff", "--cached", "--quiet", tip).returncode
                 and b.meta.get(CLOSE_MARK) != _merge_stage(head, tip, staged))):
            raise c.PolicyError(f"{b.id}: staged merge differs from the verified tree. Review it before retrying")
        if not _resume_changelog(p, tip, staged, changelog):
            raise c.PolicyError(f"{b.id}: the staged changelog does not match this close. Review the pending merge "
                                "or retry with the same --changelog line")
    else:
        if _dirty(p):
            raise c.PolicyError(f"{b.id}: the main checkout has uncommitted changes to tracked files, which the merge would "
                                "carry: commit or stash them, nothing was merged")
        r = _g(p, "merge", "--no-ff", "--no-commit", tip)
        unmerged = _g(p, "diff", "--name-only", "-z", "--diff-filter=U") if r.returncode else None
        # unreadable (None) reads as clashed-with-nothing: the merge is aborted, nothing is left half-merged
        clashed = (c.git_paths(unmerged.stdout) if unmerged.returncode == 0 else None) if unmerged is not None else []
        if r.returncode and (not clashed or lanes.andon_resolved(_main(p), clashed)):  # T-6950: ANDON.md alone settles
            _g(p, "merge", "--abort")
            cli.mutate(p, b.id, lambda x: x.meta.pop(CLOSE_MARK, None), "big_close", {"stage": "conflict" if clashed else "failed"})
            from sampo import train
            # with no file unmerged it is git's trouble, and no conflict for anyone to resolve
            raise c.PolicyError(f"{b.id}: git merge {tip[:9]} conflicted in {len(clashed)} file(s), nothing changed: "
                                f"{', '.join(clashed[:5])}" if clashed else
                                f"{b.id}: {train._GIT_FAILED} ({tip[:9]}, {train.git_words(r)}), nothing changed")
        if not _g(p, "rev-parse", "-q", "--verify", "MERGE_HEAD").stdout.strip():
            cli.mutate(p, b.id, lambda x: x.meta.pop(CLOSE_MARK, None), "big_close", {"stage": "nothing"})
            raise c.PolicyError(f"{b.id}: big/{b.id} adds nothing the build branch lacks: nothing to merge")
    # T-6950: a lane's ANDON.md that reached big/ID never lands on the build branch; git refusing to drop it stops here
    if _g(p, "diff", "--cached", "--quiet", "HEAD", "--", lanes.ANDON).returncode and not lanes.andon_as(_main(p), "HEAD"):
        _g(p, "merge", "--abort")
        cli.mutate(p, b.id, lambda x: x.meta.pop(CLOSE_MARK, None), "big_close", {"stage": "andon"})
        raise c.PolicyError(f"{b.id}: big/{b.id} changes ANDON.md and git refused to keep the build branch's copy, "
                            "so nothing changed")
    # Never stage an untracked local changelog or follow a symlink. A tracked changelog
    # gets the one close line (T-3500) and is the only file we add to the tested candidate.
    if _g(p, "ls-tree", tip, "--", "CHANGELOG.md").stdout.startswith(("100644 ", "100755 ")):
        cli._changelog_line(p, b, {"changelog": changelog})
        if _g(p, "add", "--", "CHANGELOG.md").returncode:
            raise c.PolicyError(f"{b.id}: could not stage the changelog. Review the pending merge")
    tree = c.full_sha(_g(p, "write-tree").stdout.strip())
    if not tree:
        raise c.PolicyError(f"{b.id}: could not read the pending merge tree")
    cli.mutate(p, b.id, lambda x: x.meta.__setitem__(CLOSE_MARK, _merge_stage(head, tip, tree)),
               "big_close", {"stage": "merging", "tip": tip, "tree": tree})
    try:  # T-5033: the title may hold a private term; unreadable, the commit says the id alone (nothing private)
        msg = c.redact_local(f"Merge {b.id}: {b.title}")
    except c.PrivateTermsUnreadable:
        msg = f"Merge {b.id}: title withheld"  # the colon form: the landing stays visible to _merged_among
    # T-4224: the parent gets one build merge. Record only the ids whose work is present,
    # in the plan's order. Do not copy the children's potentially private titles into git.
    if children:
        msg += "\n\nChildren: " + ", ".join(x.id for x in children)
    r = _g(p, *_ident(p), "commit", "-q", "-m", msg)
    if r.returncode:
        said = (r.stderr or r.stdout).strip()[:300] or f"exit {r.returncode}, no message"
        failed = CommitFailed(f"{b.id}: the merge commit failed, the merge is still in progress: "
                              f"{said}. Fix it and run sampo big close {b.id} again.")
        failed.git = said
        raise failed
    made = _g(p, "show", "-s", "--format=%H %T %P", "HEAD")
    sha, _, shape = made.stdout.strip().partition(" ")
    if made.returncode or not c.full_sha(sha) or shape != f"{tree} {head} {tip}":
        raise c.PolicyError(f"{b.id}: the merge commit does not match its staged tree and parents. Check the build branch")
    return sha


def _resume_checks_only(p, main, b, sha, tip, up, checks):
    """A project with checks alone has no PM runner. Recover its gates on the committed merge."""
    from sampo import cli, lanes
    if not checks:
        raise c.PolicyError(f"{b.id}: restore the full gate before resuming the close")
    build, head = _build_position(p)
    path = os.path.join(lanes._pm_dir(p), sha + ".json")

    def current():
        now = cli.need_brief(p, b.id)
        if (os.path.lexists(path) or lanes.pm_cmd(main, p=p) or _project_checks(p, now) != checks
                or head != sha or _build_position(p) != (build, sha) or _ref(p, f"big/{b.id}") != tip
                or not _can_resume(p, now, sha, tip, up)):
            raise c.PolicyError(f"{b.id}: cannot confirm a checks-only close on this merge. Review the gates and retry")

    cli._admit_suite(None, checks)
    for cmd in checks:
        current()
        code, out = _in_scratch(p, sha, cmd, c.load_scaled(3600), b)
        if code:
            raise c.PolicyError(f"{b.id}: gates are red on the landed merge {sha[:9]} (exit {code}): {_tail(out)}")
    current()


def _record(p, args, b, sha, tip, gate, resumed=False, *, up=None):
    """The bookkeeping after the merge commit: the landing is logged, its verify is recorded green when the gates ran on
    this tree (they ran on the candidate, which differs only by the CHANGELOG line that code trees skip), and the brief
    takes the merge as big_closed, which a second close reads as done. `resumed`: a re-run found the commit and made only
    this. Check the merge again, synchronously when there is no post-merge runner."""
    from sampo import cli, lanes
    main = _main(p)
    checks = _project_checks(p, b) if resumed else []
    checks_only = resumed and not lanes.pm_cmd(main, p=p)
    if checks_only:
        _resume_checks_only(p, main, b, sha, tip, up, checks)
        gate = checks
    lanes.log_merged(p, b.id, main, sha, tip)
    pending = None
    if not checks_only:
        behind = lanes.pm_owed(p, main, checks) if resumed else []
        pending = lanes.pm_record(p, sha, b.id, main, spawn=resumed, behind=behind, big_close=True)
    if gate and not resumed and pending:
        # An existing runner can claim the new record immediately. Never sign its work or newly owed checks.
        lanes.pm_set(p, sha, expected=pending, state="green", note=f"the full gates ran on {tip[:9]} at the close (T-5010)")
    cli.mutate(p, b.id, lambda x: (x.append_log(f"closed: big/{b.id} ({tip[:9]}) merged into the build branch as {sha[:9]}"),
                                     x.meta.pop(CLOSE_MARK, None), x.meta.update(big_closed=sha)),
               "big_close", {"sha": sha, "tip": tip, "gates": bool(gate), "resumed": resumed})
    if up:
        _advance_giant(p, up, b, sha)
    text = f"{b.id}: big/{b.id} ({tip[:9]}) merged into the build branch as {sha[:9]}"
    if checks_only:
        text += ". Found its commit after a crash and ran every configured check on the landed merge."
    elif resumed:
        text += (". Found its commit after a crash and finished the bookkeeping. "
                 "Post-merge verification still requires the checks the original close owed.")
    elif not gate:
        text += "; no gate ran: this project has no suite command or checks (FM_POSTMERGE_CMD, plugin/tests/run.py, sampo check add)"
    return cli.out(args, {"id": b.id, "status": "closed", "sha": sha, "tip": tip, "gates": bool(gate), "resumed": resumed}, text)


# ---------------------------------------------------------------- the wave

CHOICES = "retry, re-plan or drop"
RUN_LOCK = "big-run"  # the folder (under the state folder) whose lock one `sampo big run` holds while it hands a wave out
RUN_WAIT = 60.0  # seconds a run waits for another run's wave; then it is refused (LockTimeout) and briefs nothing


def _blocked_why(kid):
    for line in reversed(kid.section("Log").splitlines()):
        if m := re.match(r"^- \S+ blocked: (.*)$", line.strip()):
            return m.group(1).strip()
    return ""


def _problem_row(parent, kid, row, reason, retry):
    return {**row, "reason": reason, "choices": [
        f"retry: {retry}",
        f"re-plan: change {row['key']}'s block in {parent.id}'s Breakdown, then sampo big expand {parent.id}",
        f"drop: sampo task drop {kid.id} \"<why>\" (its dependents are then free of it)"]}


def milestone_need(p, kid, briefs=None, own=None):
    """A milestone needs planning, its own child wave, or its staged close."""
    if briefs is None:
        briefs = c.load_briefs(p, include_archive=True)
    if own is None:
        own = {i for i, _ in kids_of(p, kid, briefs).values()}
    if not own:
        return "plan"
    active = {x.id: x for x in briefs}
    pending = {i for i in own if i not in active or active[i].status not in c.CLOSED}
    for i in pending - active.keys():
        archived = archived_brief(p, i)
        if archived and archived.status in c.CLOSED:
            pending.remove(i)
    return "wave" if pending - _landed(p, kid, pending) else "close"


def _milestone_action(row):
    verb = "run" if row["need"] == "wave" else row["need"]
    return f"{row['id']}: {row['need']} (sampo big {verb} {row['id']})"


def wave_state(p, b, briefs=None):
    """Where each child of the expanded big task b stands, read-only: landed (closed, or its work is on b's integration
    branch), running (a builder out, or a lane open), problems (blocked, parked by a conflict or a refusal, its builder
    stopped or stalled), waiting (an `after` sibling has not landed), ready. The wave is `ready`, in Breakdown order."""
    from sampo import lanes
    briefs = c.load_briefs(p) if briefs is None else briefs
    by_id = {x.id: x for x in briefs}
    kids = kids_of(p, b, briefs)
    ids = [i for i, _ in kids.values()]
    name = f"big/{b.id}"
    landed = _landed(p, b, ids)
    working, merging, dormant = lanes._slots(p, briefs)
    causes = lanes.stop_causes(p, briefs)
    out = {k: [] for k in ("landed", "dropped", "running", "problems", "waiting", "ready")}
    for key, (kid_id, _) in kids.items():
        kid = by_id.get(kid_id)
        if kid is None and kid_id in c.archived_ids(p):  # an archived child: landed work, read from its file
            kid = archived_brief(p, kid_id)
        row = {"id": kid_id, "key": key, "title": kid.title if kid else ""}
        milestone = b.tier == "GIANT" and kid and (up := giant_of(p, kid, by_id)) and up.id == b.id
        own = {i for i, _ in kids_of(p, kid, briefs).values()} if milestone else set()
        if kid is None:
            out["problems"].append({**row, "reason": "its brief is missing", "choices": [
                f"re-plan: remove {key}'s line from {b.id}'s Children, then sampo big expand {b.id}"]})
        elif kid.status == "dropped":  # not landed: it never built anything (its dependents are freed of it)
            out["dropped"].append(row)
        elif kid.status in c.CLOSED or kid_id in landed:
            out["landed"].append(row)
        elif kid.status == "blocked":
            why = _blocked_why(kid)
            out["problems"].append(_problem_row(b, kid, row, "blocked" + (f": {why}" if why else ""),
                                                f"sampo task unblock {kid_id}, once what it waited on is settled"))
        elif kid_id in causes:
            cause, detail = causes[kid_id]
            out["problems"].append(_problem_row(b, kid, row, lanes.STOP_CAUSES[cause][0],
                                                lanes.recovery_text(cause, kid_id, detail)))
        elif lanes.parked(kid):
            kind = lanes._stop(kid)[0]
            out["problems"].append(_problem_row(b, kid, row, f"its lane is parked ({kind})", f"sampo lane recover {kid_id}"))
        elif kid_id in dormant:
            out["problems"].append(_problem_row(b, kid, row, f"its lane is stalled ({lanes.STALL_QUIET_H} h without a change)",
                                                f"sampo lane recover {kid_id}"))
        elif (kid_id in working or kid_id in merging or kid.meta.get("lane") or c.held_elsewhere(kid)
              or (not milestone and kid.status in ("active", "verifying"))):
            out["running"].append({**row, "state": "waits on a merge" if kid_id in merging else "working"})
        elif waits := unmet(p, kid, b, by_id, own=own):
            out["waiting"].append({**row, "waits": waits, "why": why_waits(p, b, waits, by_id)})
        else:
            if b.tier == "GIANT":
                row["need"] = milestone_need(p, kid, briefs, own)
            out["ready"].append(row)
    cap = lanes.builders_cap(p)
    # a dropped child built nothing: it is reported on its own, and a parent whose children were all dropped has landed nothing
    out.update(branch=name, free=max(0, cap - len(working)), cap=cap, working=working, merging=merging,
               all_landed=bool(out["landed"]) and len(out["landed"]) + len(out["dropped"]) == len(kids))
    return out


def _need_expanded(p, b):
    from sampo import cli
    _need_big(b)
    if not kids_of(p, b):
        raise cli.UsageError(f"{b.id} has no children yet: sampo big check {b.id}, then sampo big expand {b.id}")
    if b.status in c.CLOSED:
        raise cli.UsageError(f"{b.id} is {b.status}")


def _strain(st):
    """The refusal a new lane would meet from the load gate or the unmerged cap, or '' (builder_brief's own two checks)."""
    from sampo import lanes
    if len(st["merging"]) >= lanes.unmerged_max():  # T-10336: SAMPO_UNMERGED_MAX
        return f"{len(st['merging'])} finished lanes wait unmerged: merge some first (sampo lane merge ID)"
    return c.host_strain(lanes.LANE_HARD_BAR if not st["working"] else c.LOAD_BAR, nice_free=True) or ""


def task_run(p, args):
    """sampo big run ID: the next wave of the expanded big task. Every ready child is briefed (its lane cut from the
    integration branch) and printed as an Agent call, all to go out in one message; capped by the free lane slots and the
    load gate, which is never bypassed. What is left is the next wave, and nothing is handed out twice: a launch marks
    the child's brief, and a launch that never opened a lane is released after 30 minutes by the slot count itself."""
    _main_only(p, "run")
    if getattr(args, "dry_run", False):  # a dry run writes nothing, so it does not wait for a run in progress
        return _hand_out(p, args)
    # two runs at once would both read the same ready children and brief each one: the wave goes out under one lock
    # (its own folder, not the state lock that every brief write takes: that one is not reentrant)
    with c.lock(os.path.join(p.dir, RUN_LOCK), timeout=RUN_WAIT):
        return _hand_out(p, args)


def _hand_out(p, args):
    """task_run's body: the wave of the expanded big task args.id, read and handed out (the caller holds the run lock)."""
    import argparse
    import contextlib
    import io
    from sampo import cli, lanes
    b = cli.need_brief(p, args.id)
    _need_expanded(p, b)
    st = wave_state(p, b)
    giant = b.tier == "GIANT"
    dry = bool(getattr(args, "dry_run", False))
    wave, next_wave, cut_failed, held = [], [], [], ""
    if giant:  # a milestone is planned, not built: it is a big task of its own, expanded and run on its own
        wave_rows = []
    elif st["ready"] and dry:
        held = _strain(st)
    for row in st["ready"]:
        if giant:
            wave_rows.append(row)
            continue
        if len(wave) >= st["free"]:
            next_wave.append({**row, "reason": f"no builder slot left ({st['cap']} of {st['cap']} out)"})
        elif held:
            next_wave.append({**row, "reason": held})
        elif dry:
            wave.append({**row, "launch": None})
        else:
            kid = c.find_brief(p, row["id"])
            buf = io.StringIO()
            try:
                with contextlib.redirect_stdout(buf):  # builder_brief's own text is replaced by the block below
                    lanes.builder_brief(p, kid, argparse.Namespace(json=True, model=None), check=False)
                data = json.loads(buf.getvalue())
                # the brief's <BASE>: the tip the child's lane starts from (T-6025: a renewal that fails reports the child as
                # not cut; its old cut then holds its lane's work at the close, since that lane starts elsewhere)
                _record_lane_cut(p, kid, _ref(p, f"big/{b.id}"))
            except Exception as e:  # noqa: BLE001 — one child's lane failing to cut is its own report; the rest go on
                if getattr(e, "batch", False):
                    held = str(e)
                    next_wave.append({**row, "reason": held})
                else:
                    cut_failed.append({**row, "reason": str(e) or type(e).__name__})
                continue
            wave.append({**row, "launch": data["agent"], "path": data["path"], "model": data["model"],
                         "warnings": data["warnings"]})
    r = {"id": b.id, "branch": st["branch"], "wave": wave, "next_wave": next_wave, "waiting": st["waiting"],
         "running": st["running"], "problems": st["problems"], "cut_failed": cut_failed, "landed": st["landed"],
         "dropped": st["dropped"], "held": held, "all_landed": st["all_landed"], "dry_run": dry, "free": st["free"]}
    if giant:
        r["plan"] = wave_rows
    lines = []
    if st["all_landed"]:
        gone = (f"; {len(st['dropped'])} dropped, built nothing: {', '.join(x['id'] for x in st['dropped'])}"
                if st["dropped"] else "")
        lines.append(f"{b.id}: every child that was built ({len(st['landed'])}) is done{gone}: close the parent, "
                     f"sampo big close {b.id}")
    elif wave:
        lines.append(f"{b.id}: {'would launch' if dry else 'launch'} these {len(wave)} builder(s), one Agent call each, all in "
                     f"one message (cut from {st['branch']}):")
        lines += [f"  {x['id']}: {x['launch'] or '(dry run: no brief written)'}  [{x['key']}: {x['title']}]" for x in wave]
        lines += [f"  note: {w}" for x in wave for w in x.get("warnings") or []]
    elif giant and wave_rows:
        lines.append(f"{b.id}: next for each ready milestone:")
        lines += [f"  {_milestone_action(x)}: {x['title']}" for x in wave_rows]
    elif not (st["running"] or st["problems"] or st["waiting"] or next_wave or cut_failed):
        lines.append(f"{b.id}: nothing to launch")
    if next_wave:
        lines.append(f"next wave ({len(next_wave)}): " + "; ".join(f"{x['id']} ({x['reason']})" for x in next_wave[:6])
                     + f"; run sampo big run {b.id} again when a builder returns")
    if held:
        lines.append(f"held by the host gate, not bypassed: {held}")
    for x in cut_failed:
        lines.append(f"  ✗ {x['id']}: its lane did not cut: {x['reason']}; sampo big run {b.id} again hands it out with the rest")
    for x in st["problems"]:
        lines.append(f"  ✗ {x['id']} ({x['key']}): {x['reason']}")
        lines += [f"      {ch}" for ch in x["choices"]]
    if st["running"]:
        lines.append("running: " + ", ".join(f"{x['id']} ({x['state']})" for x in st["running"]))
    if st["waiting"]:
        lines.append("waiting: " + "; ".join(f"{x['id']} after {', '.join(x['waits'])}" for x in st["waiting"]))
        lines += [f"  waits: {x['id']}: {'; '.join(x['why'])}" for x in st["waiting"]]
    if st["dropped"] and not st["all_landed"]:
        lines.append(f"dropped: {', '.join(x['id'] for x in st['dropped'])} (built nothing; their dependents are freed of them)")
    lines.append(f"landed: {len(st['landed'])} of {len(kids_of(p, b))}")
    return cli.out(args, r, "\n".join(lines))


def wave_line(p, b, briefs=None):
    """The next action for a focused, expanded big task, from the wave ('' when there is nothing to say). `briefs` is the
    list the caller (`sampo next`, every turn) already holds: without it every brief is read again."""
    if not c.is_big(b) or b.status in c.CLOSED or not kids_of(p, b, briefs):
        return ""
    st = wave_state(p, b, briefs)
    n = min(len(st["ready"]), st["free"])
    bad = (f" · {len(st['problems'])} child(ren) failed or parked ({', '.join(x['id'] for x in st['problems'][:4])}): "
           f"sampo big run {b.id} lists each with its choices ({CHOICES})") if st["problems"] else ""
    if st["all_landed"]:
        return f"{b.id}: every child that was built is done: close the parent, sampo big close {b.id}"
    if b.tier == "GIANT" and st["ready"]:
        return f"{b.id}: " + c.joinmore([_milestone_action(x) for x in st["ready"]], 4) + bad
    if n:
        who = f"these {n} builders" if n > 1 else "this builder"
        return (f"{b.id}: launch {who} in one message: sampo big run {b.id} writes each brief and prints the Agent calls"
                + (f" ({len(st['ready']) - n} more are the next wave)" if len(st["ready"]) > n else "") + bad)
    if st["running"]:
        return (f"{b.id}: {len(st['running'])} builder(s) running ({', '.join(x['id'] for x in st['running'][:4])}): review and "
                f"merge each as it returns, then sampo big run {b.id} for the next wave" + bad)
    if st["problems"]:
        return bad.lstrip(" ·").strip().replace("child(ren)", f"child(ren) of {b.id}", 1)
    return ""


def review_range(p, b):
    """(base, tip, words) of everything the integration branch big/<ID> gained: from its cut, or from the last point the
    build branch was merged into it (so a sync's merge is not the wave's work), to its tip. Raises UsageError when there is
    no branch or nothing on it. Reads refs only: it never cuts the branch."""
    from sampo import cli
    name = f"big/{b.id}"
    tip = _ref(p, name)
    if not tip:
        raise cli.UsageError(f"{b.id} has no integration branch yet ({name}): sampo big run {b.id} cuts it with the first wave")
    up = anchor(p, b)
    src = _ref(p, f"big/{up.id}") if up else _g(p, "rev-parse", "--verify", "-q", "HEAD^{commit}").stdout.strip()
    # the recorded cut as a full commit id: it is text in the task's meta, so a git option must never reach merge-base or diff
    cut = str(b.meta.get("big_cut") or "")
    cut = _g(p, "rev-parse", "--verify", "-q", "--end-of-options", f"{cut}^{{commit}}").stdout.strip() if cut else ""
    base = _g(p, "merge-base", src, tip).stdout.strip() if src else ""
    if not base or base == tip:  # the build head is the branch itself, or unrelated to it: the recorded cut
        base = cut or base
    if not base:
        raise cli.UsageError(f"{b.id}: {name} has no cut point on record and shares no history with the build head")
    trees = [_g(p, "rev-parse", "--verify", "-q", f"{x}^{{tree}}").stdout.strip() for x in (base, tip)]
    if trees[0] == trees[1]:
        raise cli.UsageError(f"{name} holds nothing since its cut yet: no child has landed on it (sampo big status {b.id})")
    return base, tip, f"{name} at {tip[:9]}"


def task_review(p, args):
    """sampo big review ID: one audit brief, in `sampo audit prep`'s format, for the combined diff of the big task's
    integration branch: one reviewer pass per wave, not one per child (T-5008). No model call."""
    import argparse
    from sampo import cli
    b = cli.need_brief(p, args.id)
    if not c.is_big(b):
        raise cli.UsageError(f"{b.id} is tier {b.tier}, not a big task ({', '.join(c.BIG_TIERS)}): sampo audit prep {b.id}")
    given = dict(vars(args), action="prep", base=None, forge=False, split=False, lens=getattr(args, "lens", None),
                 note=list(getattr(args, "note", None) or []), big_range=review_range(p, b))
    return cli.cmd_audit(argparse.Namespace(**given))


def cmd_big(args):
    from sampo import cli, bigview
    p = cli.resolve(args)
    if args.action == "join":
        from sampo import bigjoin
        return bigjoin.cmd(p, args)
    fn = {"plan": task_plan, "check": task_check, "expand": task_expand, "run": task_run, "sync": task_sync,
          "review": task_review,
          "status": bigview.task_status, "estimate": bigview.task_estimate, "report": bigview.task_report,
          "adopt": task_adopt, "fold": task_fold, "close": task_close}[args.action]
    if not args.id and args.action != "status":  # T-4223: only status takes no ID (--all)
        raise cli.UsageError(f"sampo big {args.action} needs the big task's ID")
    return fn(p, args)
