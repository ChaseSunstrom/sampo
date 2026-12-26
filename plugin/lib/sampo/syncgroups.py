"""Sync groups (T-6483): surfaces a project declares must agree (a website, docs, README, CHANGELOG, CLI help, a map).

The config is .sampo/sync-groups.json: {"groups": [{"name", "members": [repo paths], "anchors": [...]}]}. An anchor is
compared across the members: {"kind": "regex", "pattern"} (the first match's first group), {"kind": "set", "pattern"}
(the sorted distinct captures: a verb list), {"kind": "count", "pattern"} (the number of matches) or {"kind": "json",
"key": "a.b"} (a dotted key path in a JSON member). No config means no groups and no cost.
A pattern that nests a variable repeat in an unbounded one, (a+)+, is refused when the config loads; any other that
takes over MATCH_S seconds on a member is a finding, never a hang (T-10994).

check() reports the disagreeing anchors (sampo docs --sync). hold_cause() holds a lane that changes some members of a
group and not its siblings (lanes._review_hold); brief_lines() names the siblings of a brief's scope as steps to edit.
A broken config is one finding, never an exception: the checks fail closed on it."""
import json
import os
import re
import subprocess
import sys

from sampo import core as c

CONFIG = os.path.join(".sampo", "sync-groups.json")
CONFIG_FILE = ".sampo/sync-groups.json"
PATTERN_KINDS = ("regex", "set", "count")
# Control characters and line separators: a cloned repo's name or path must not inject lines into a builder brief.
_CONTROL = re.compile(r"[\x00-\x1f\x7f  ]")


def _plain(s):
    """True for text with no control characters or line separators."""
    return isinstance(s, str) and not _CONTROL.search(s)


def _rel_ok(f):
    """A member is a repo-relative path that stays inside the repo and has no control characters."""
    return (_plain(f) and bool(f) and not os.path.isabs(f)
            and ".." not in f.replace("\\", "/").split("/"))


def _inside(root, member):
    """False for a member that is a link, or that resolves outside the repo (a cloned repo's link is no file to read)."""
    path = os.path.join(root, member)
    if os.path.islink(path):
        return False
    real_root = os.path.realpath(root)
    return os.path.realpath(path).startswith(real_root + os.sep)


def _scope_path(entry):
    """The file a brief's scope entry names: `path::symbol` names a symbol in path; a trailing slash is dropped."""
    return os.path.normpath(str(entry).split("::", 1)[0])


def _config_text(root, rev):
    """(text, error): the config as the repo at `root` has it on disk (rev None), or at commit `rev`. text None means no
    config. A lane reads the rules its base set (rev), so its own edits to the config can't lift its hold."""
    if rev is None:
        path = os.path.join(root, CONFIG)
        try:
            os.lstat(path)  # no config: one filesystem check and no path resolution
        except FileNotFoundError:
            return None, ""
        except OSError as e:
            return None, f"{CONFIG_FILE} is unreadable ({e.__class__.__name__})"
        try:
            if not _inside(root, CONFIG):
                return None, f"{CONFIG_FILE} is a link or resolves outside the repo"
            with c.open_regular(path) as f:
                return f.read().decode("utf-8"), ""
        except (OSError, UnicodeDecodeError) as e:
            return None, f"{CONFIG_FILE} is unreadable ({e.__class__.__name__})"
    listing = subprocess.run(["git", "-C", root, "ls-tree", "--name-only", rev, "--", CONFIG_FILE],
                             capture_output=True, text=True, errors="replace", timeout=60)
    if listing.returncode:
        return None, f"{CONFIG_FILE} can't be read at {rev[:12]} (fails closed)"
    if not listing.stdout.strip():
        return None, ""
    shown = subprocess.run(["git", "-C", root, "show", f"{rev}:{CONFIG_FILE}"], capture_output=True, timeout=60)
    if shown.returncode:
        return None, f"{CONFIG_FILE} can't be read at {rev[:12]} (fails closed)"
    try:
        return shown.stdout.decode("utf-8"), ""
    except UnicodeDecodeError:  # fails closed: a config that is not UTF-8 holds the lane, it never raises
        return None, f"{CONFIG_FILE} is not UTF-8 at {rev[:12]} (fails closed)"


def _nested_repeat(pattern):
    """A repeat of variable width nested in a repeat that repeats more than once, where either is unbounded, can
    backtrack exponentially and stall the in-process lane check: (a{1,2})+ and (a+){1,50}. A fixed count such as
    (\\d{2})+ is linear and stays allowed (T-10994 widened this from unbounded-in-unbounded).
    Inspect the parsed regex so parentheses in classes and escapes are literal."""
    from re import _parser

    def visit(part, repeats, unbounded):
        # repeats: an enclosing repeat repeats more than once; unbounded: an enclosing repeat has no maximum
        if isinstance(part, _parser.SubPattern):
            for op, arg in part:
                if op in (_parser.MAX_REPEAT, _parser.MIN_REPEAT):
                    low, high, body = arg
                    inner_repeats = high > 1
                    inner_unbounded = high == _parser.MAXREPEAT
                    if repeats and inner_repeats and low != high and (inner_unbounded or unbounded):
                        return True
                    if visit(body, repeats or inner_repeats, unbounded or inner_unbounded):
                        return True
                elif visit(arg, repeats, unbounded):
                    return True
        elif isinstance(part, (list, tuple)):
            return any(visit(item, repeats, unbounded) for item in part)
        return False

    return visit(_parser.parse(pattern, re.M), False, False)


def _anchor_error(a):
    """'' when `a` is a usable anchor, else the reason."""
    if not isinstance(a, dict) or not isinstance(a.get("name"), str) or not a["name"] or not _plain(a["name"]):
        return "an anchor needs a name (text without control characters)"
    kind = a.get("kind")
    if kind == "json":
        return "" if isinstance(a.get("key"), str) and a["key"] else f"json anchor {a['name']} needs a key"
    if kind in PATTERN_KINDS:
        pattern = a.get("pattern")
        if not isinstance(pattern, str) or not pattern:
            return f"{kind} anchor {a['name']} needs a pattern"
        try:
            re.compile(pattern, re.M)
            if _nested_repeat(pattern):
                return f"anchor {a['name']} nests a variable repetition in another, one of them unbounded"
        except (ImportError, AttributeError, RecursionError, re.error, OverflowError) as e:
            return f"anchor {a['name']} has a bad pattern ({e})"
        return ""
    return f"anchor {a['name']} has an unknown kind {kind!r} (regex, set, count or json)"


def load(root, rev=None):
    """(groups, errors): the usable groups of the repo at `root` (its config at commit `rev`, when given), and one error
    per group or file that is not. No config gives ([], [])."""
    try:
        text, err = _config_text(root, rev)
    except (OSError, subprocess.TimeoutExpired):
        return [], [f"{CONFIG_FILE} could not be read at the lane base"]
    if err:
        return [], [err]
    if text is None:
        return [], []
    try:
        doc = json.loads(text)
    except (ValueError, RecursionError) as e:
        return [], [f"{CONFIG_FILE} does not parse ({str(e)[:120]})"]
    raw = doc.get("groups") if isinstance(doc, dict) else None
    if not isinstance(raw, list):
        return [], [f'{CONFIG_FILE} needs a top-level "groups" list']
    groups, errors = [], []
    for i, g in enumerate(raw):
        g = g if isinstance(g, dict) else {}
        name, members, anchors = g.get("name"), g.get("members"), g.get("anchors")
        label = name if isinstance(name, str) and name and _plain(name) else f"#{i + 1}"
        why = ""
        if not (isinstance(name, str) and name and _plain(name)):
            why = "needs a name (text without control characters)"
        elif not (isinstance(members, list) and len(members) >= 2 and all(_rel_ok(m) for m in members)):
            why = "members are at least two repo-relative paths that stay inside the repo"
        elif not all(_inside(root, os.path.normpath(m)) for m in members):
            why = "a member is a link, or resolves outside the repo"
        elif len(set(map(os.path.normpath, members))) != len(members):
            why = "a member is listed twice"
        elif not (isinstance(anchors, list) and anchors):
            why = "no anchors"
        else:
            why = next((err for err in map(_anchor_error, anchors) if err), "")
        if why:
            errors.append(f"group {label}: {why}")
        else:
            # Normalize after rejecting traversal. Git always reports canonical paths.
            groups.append({"name": name, "members": list(map(os.path.normpath, members)),
                           "anchors": [dict(a) for a in anchors]})
    return groups, errors


MATCH_S = 10  # T-10994: the most one pattern may take on one member; the load's shape test refuses only the plain cases
# The match runs in a process of its own: a running match holds the interpreter, so only another process can stop it.
_MATCH = """import json, re, sys
kind, pattern, text = json.load(sys.stdin)
rx = re.compile(pattern, re.M)
capture = lambda m: (m.group(1) or "") if rx.groups else m.group(0)
if kind == "count":
    got = str(sum(1 for _ in rx.finditer(text)))
elif kind == "set":
    got = json.dumps(sorted({capture(m) for m in rx.finditer(text)}))
else:  # a regex anchor is the first value: later text cannot change it
    first = rx.search(text)
    got = capture(first) if first else None
print(json.dumps(got))"""


class NoMatch(Exception):
    """A pattern anchor whose value could not be read: its match was too slow, or its process failed."""


def extract(root, member, anchor):
    """The anchor's value in one member file as a string, or None when the file or the value is absent. NoMatch when a
    pattern's match took over MATCH_S or could not run."""
    if not _inside(root, member):
        return None
    try:
        with c.open_regular(os.path.join(root, member)) as f:
            text = f.read().decode("utf-8", errors="replace")
    except OSError:
        return None
    if anchor["kind"] == "json":
        try:
            node = json.loads(text)
            for part in anchor["key"].split("."):
                if isinstance(node, dict) and part in node:
                    node = node[part]
                elif isinstance(node, list) and part.isdecimal() and int(part) < len(node):
                    node = node[int(part)]
                else:
                    return None
            return json.dumps(node, sort_keys=True)
        except (ValueError, RecursionError):
            return None
    try:
        done = subprocess.run([sys.executable, "-I", "-S", "-c", _MATCH], timeout=MATCH_S, capture_output=True, check=True,
                              input=json.dumps([anchor["kind"], anchor["pattern"], text]).encode())
        return json.loads(done.stdout)
    except subprocess.TimeoutExpired:
        raise NoMatch(f"its pattern is too slow in {member} (over {MATCH_S:g} s): simplify it") from None
    except (OSError, ValueError, subprocess.SubprocessError) as e:
        raise NoMatch(f"matching {member} failed ({e.__class__.__name__})") from None


def _short(value):
    return "(none)" if value is None else value[:60]


def _finding(group, anchor, detail, members):
    return {"file": members[0], "kind": "sync-group", "group": group["name"], "anchor": anchor,
            "detail": f"{group['name']}: {detail}"}


def check_group(root, group):
    """The findings of one group: a missing member, or an anchor whose values differ across the members."""
    members = group["members"]
    missing = [m for m in members if not _inside(root, m) or not os.path.isfile(os.path.join(root, m))]
    if missing:
        return [_finding(group, "", f"member {', '.join(missing)} is missing", members)]
    out = []
    for a in group["anchors"]:
        try:
            values = [(m, extract(root, m, a)) for m in members]
        except NoMatch as e:
            out.append(_finding(group, a["name"], f"anchor {a['name']} can't be compared: {e}", members))
            continue
        # Two absent required values cannot establish agreement. A count of
        # zero and an empty set are explicit values, distinct from a missing key.
        if any(v is None for _, v in values) or len({v for _, v in values}) > 1:
            shown = "; ".join(f"{m} = {_short(v)}" for m, v in values)
            why = "is missing" if any(v is None for _, v in values) else "disagrees"
            out.append(_finding(group, a["name"], f"anchor {a['name']} {why}: {shown}", members))
    return out


def check(root):
    """Every finding of the repo at `root`: a broken config, and each group's disagreeing anchors. None when no config."""
    groups, errors = load(root)
    out = [{"file": CONFIG_FILE, "kind": "sync-config", "detail": e} for e in errors]
    for g in groups:
        out += check_group(root, g)
    return out


def hold_cause(root, changed, groups=None, errors=None):
    """'' when the files a lane changes (`changed`, repo paths) keep every group whole; else why the lane is held at
    review. A group touched in some members and not all is held (its siblings are named); a group touched in every
    member is held only when its anchors disagree at `root`. A broken config holds too: it is never read as no groups.
    `groups` and `errors` come from load(), read at the lane's base when given there."""
    if groups is None:
        groups, errors = load(root)
    causes = [f"sync config: {e}" for e in errors or []]
    changed = set(changed)
    for g in groups:
        touched = [m for m in g["members"] if m in changed]
        if not touched:
            continue
        siblings = [m for m in g["members"] if m not in changed]
        if siblings:
            causes.append(f"sync group {g['name']}: the lane changes {', '.join(touched)} but not its siblings "
                          f"{', '.join(siblings)}")
        else:
            causes += [f"sync group {f['detail']}" for f in check_group(root, g)]
    return "; ".join(causes)


def brief_lines(root, scope):
    """One step line per sibling of a scope member that the scope does not name: the brief's edits for a lane that
    touches a group. Empty when the repo has no groups."""
    groups, _ = load(root)
    scope = {_scope_path(s) for s in scope or []}
    seen, lines = set(), []
    for g in groups:
        for m in g["members"]:
            if m not in scope:
                continue
            for s in g["members"]:
                if s == m or s in scope or (g["name"], s) in seen:
                    continue
                seen.add((g["name"], s))
                anchors = ", ".join(a["name"] for a in g["anchors"])
                lines.append(f"- Step: edit `{s}` (sync group {g['name']}: it must agree with `{m}` on {anchors})")
    return lines
