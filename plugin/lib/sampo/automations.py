"""T-6438: .sampo/automations.toml, a per-repo declarative file for the extension points Sampo cannot know the answer to.

The idea. Sampo's lane chain assumes things about a repo: how its tests run, which folders are build output or
caches, what a new lane needs set up, what a merge of a generated file needs. Each assumption was code for one toolchain.
This module turns each into a *point* (POINTS: a name, whether it takes a command or folders, who consumes it, and the
assumption it replaces). A repo fills a point once, in `.sampo/automations.toml`, as an `[[entry]]`:

    name, point, run (a command point) or paths (a folder point), dry_run, inputs (globs), timeout, why

A model card (`automations-draft`) writes an entry from a sketch of the repo (its file listing and its top-level
manifests' heads: no language detector). Any model, or a person, can fill it: the card's prompt is plain text, the
answer a JSON object, and `sampo automations set` takes the same entry by hand. Models advise, proof decides: an entry is
validated (parse, below) and its dry_run must exit 0, in the repo root, before Sampo ever runs the entry (resolve). A
model's draft is written untrusted and its commands are never run until a person trusts the file (`sampo automations
trust`): the prompt carries only the sketch and the failure text, fenced as data, never the file's own entry text. `set`,
a person's entry, dry-runs it before writing it.

The policy guard. Every command this module starts (a dry_run, a run) first goes through `cli.guard_stored`, as any stored
command does (T-0901), with the repo's project and active brief. A refusal is a failed entry (exit 126), never run, and
`put` writes no entry whose command is refused. A guard that cannot be asked refuses.

How an entry is trusted. The check is a verdict, cached by sha256 of (point, name, command or paths, dry_run, timeout,
a digest of the files the `inputs` globs match). A second resolve of an unchanged repo spends no subprocess, from a new
process too: verdicts live in Sampo's state under the repo's git common dir (so every lane of one repo shares them),
never beside the file in the repo. A failed verdict is cached too. Over 2000 matching files, or a glob that matches
nothing, the digest is `None` and the check re-runs each time (cheap beats stale).

What runs. A file Sampo did not write itself (a pull, a hand edit) holds commands that would run as the user, so a file
runs nothing until `sampo automations trust` stamps its text hash, and only a person stamps it: `trust` (refused to a
confined builder) or `set` of an entry they reviewed into a file that was trusted or absent. `put` and a draft never
stamp, so a trusted file lends nothing to a new draft. The file is parsed (parse) with tomllib; an unknown key, an unknown point, a duplicate name, a missing
dry_run, or a path outside the repo is refused with the entry's name, and the rest of the file still counts.

Fallback and repair. `resolve(root, point, default)` is the one door a consumer takes: the commands of the entries that
are valid, trusted and whose dry_run passed, else the consumer's own built-in default. A failure is recorded (failures():
entry, command, exit, the first lines of output) and marks only that entry for re-draft (queue()); the others keep
running. `fail_on` says what a failed run means: a gate or test that exits 1 is red code, not a broken entry (only 124,
126, 127 are), while a lane step that exits non-zero is. A built-in default that fails with no entry (default_failed)
queues one record keyed `point:<point>` for that point, and the first record stays, so a repeat is not a new try.
`draft(failed_only=True)` asks the card again for exactly the queued keys, with the failure text and the last refused
attempt in the prompt; the third failed attempt gives up (the default stays) and `report` says so once. Nothing loops:
a drafting call makes at most three model calls for a key, ever, until `draft --entry` resets the count by hand. A draft
that is written leaves a `drafted` record carrying its attempts, so one that then fails after trust continues the count.

What agents see. `session_line` is one line of at most LINE_MAX characters at SessionStart (the entry count, the failing
count, or the single draft nudge when there is no file and drafting is on), and nothing at any other event. It reads
files only.

What it does not cover. `coverage()` maps each lane-chain assumption to its point; a point nothing consumes yet is a
named gap, printed by `sampo automations show --coverage` (merge drivers, health probes, runner pre/post steps, the
known-red record, hooks). A new point added to POINTS shows up there with no change to the printer.

The one portable file (T-10682). The same file also holds `[[map]]` rules (a glob of changed files to the tests or the command
that cover them, read before the import graph), `[[workflow]]` tables (named steps: an entry run through usable(), or an
approval held for a person) and layers (organization, machine, project, task: a later file's name replaces an earlier one,
each file trusted on its own text). Section at the end of this module.

The one subprocess seam is `_exec` (tests spy on it). State: `<state>/automations/<repo key>/` (verdicts.json,
failures.json, trust.json, nudge); all writes are best effort, a lock with a short wait, never nested."""
import bisect
import contextlib
import difflib
import fnmatch
import glob
import hashlib
import json
import os
import re
import shlex
import signal
import string
import subprocess
import sys
import tempfile
import time
import tomllib
import unicodedata

from sampo import core, killsafe

PATH_REL = ".sampo/automations.toml"
DEFAULT_TIMEOUT = 60
MAX_TIMEOUT = 600
FAIL_LINES = 12  # lines of a failed command's output a record keeps
FAIL_CHARS = 1200
LINE_MAX = 160  # the SessionStart line
ATTEMPTS = 3  # failed drafts of one key before it is given up
CMD_MAX = 4000
OUT_CAP = 20_000  # bytes of a command's output kept
KILL_AT = 32 << 20  # a command that writes this much output is killed
MAX_FILES = 2000  # files a digest covers
HASH_UP_TO = 2 << 20  # bytes: a bigger file is keyed by size, mtime and ctime
VERDICT_KEEP = 500
TRUST_KEEP = 20
NAME_RE = re.compile(r"[A-Za-z0-9_.-]{1,40}")
KEYS = ("name", "point", "run", "paths", "dry_run", "inputs", "timeout", "why")
MAP_KEYS = ("glob", "tests", "run", "why")  # T-10682: a [[map]] rule
WORKFLOW_KEYS = ("name", "steps", "why")  # T-10682: a [[workflow]] table
TABLES = ("entry", "map", "workflow")  # the tables the one portable file may hold
MAP_TESTS = 20  # test paths one rule names
STEP_MAX = 40  # steps one workflow runs
LAYERS = ("organization", "machine", "project", "task")  # lowest first: a later layer's name replaces an earlier one
PROFILE_POINT = "profile"  # the point the draft card is asked for a map and workflow answer under

POINTS = {
    "gate": {"kind": "command", "fail_on": "exec", "consumer": "sampo check (cli.cmd_check)",
             "assumption": "gate commands",
             "about": "a command that must exit 0 before work is accepted (lint, types, build, tests), run from the "
                      "repo root; a non-zero exit means the code is red"},
    "test": {"kind": "command", "fail_on": "exec", "consumer": "sampo check (cli.cmd_check)",
             "assumption": "test runner",
             "about": "the command that runs the repo's whole test suite from the repo root and exits 0 when green"},
    "affected": {"kind": "command", "fail_on": "exec", "consumer": "sampo check --affected (cli.affected_template)",
                 "assumption": "dependents map",
                 "about": "a command template that runs only the tests a change affects; it holds {tests} (the test "
                          "files, space separated) or {names}"},
    "build_dirs": {"kind": "paths", "fail_on": "any", "consumer": "lane removal (lanes._cache_name)",
                   "assumption": "build caches",
                   "about": "folders, relative to the repo root, that hold build output the repo regenerates; an "
                            "untracked file in one is no work to keep"},
    "cache_dirs": {"kind": "paths", "fail_on": "any", "consumer": "lane removal (lanes._cache_name)",
                   "assumption": "bytecode caches",
                   "about": "folders, relative to the repo root (or **/name at any depth), that only hold caches a tool "
                            "rebuilds"},
    "lane_setup": {"kind": "command", "fail_on": "any", "consumer": "lane creation (lanes._new_lane)",
                   "assumption": "lane setup",
                   "about": "a command run in a new lane's folder right after it is created (warm a cache, link a "
                            "shared folder); it must be safe to run twice"},
    "lane_teardown": {"kind": "command", "fail_on": "any", "consumer": "lane removal (lanes.remove)",
                      "assumption": "lane teardown",
                      "about": "a command run in a lane's folder just before it is removed (stop what setup started)"},
    "known_red": {"kind": "command", "fail_on": "any", "consumer": None, "assumption": "known-red records",
                  "about": "a command that prints the tests known to fail on trunk, one per line"},
    "runner_pre": {"kind": "command", "fail_on": "any", "consumer": "the build session runner (serve._runner_step)",
                   "assumption": "runner pre step",
                   "about": "a command run before a build session starts"},
    "runner_post": {"kind": "command", "fail_on": "any", "consumer": "the build session runner (serve._runner_step)",
                    "assumption": "runner post step",
                    "about": "a command run after a build session ends"},
    "merge_driver": {"kind": "command", "fail_on": "any", "consumer": None, "assumption": "merge drivers",
                     "about": "a command that merges two edits of a generated file"},
    "health": {"kind": "command", "fail_on": "any", "consumer": None, "assumption": "health probes",
               "about": "a command that exits 0 when the repo's services are up"},
    # T-5476: named event points replace the old `hook` point, which nothing ran. Each runs its trusted entries through
    # run_event (a time limit, one line of output); an event is advice, never a gate, so no failure stops its caller.
    "session_start": {"kind": "command", "fail_on": "any", "consumer": "the SessionStart hook", "assumption": "session start",
                      "about": "a command run in the main checkout, in the background, when a session starts there; it must be safe "
                               "to run twice, and it stops when a script file it names changed since the trust"},
    "builder_returned": {"kind": "command", "fail_on": "any", "consumer": "the SubagentStop hook", "assumption": "builder return",
                         "about": "a command run in the main checkout, in the background, when a lane's builder returns; it must be "
                                  "safe to run twice, and it stops when a script file it names changed since the trust"},
    "land_finished": {"kind": "command", "fail_on": "any", "consumer": "a landed lane (lanes.log_landed)",
                      "assumption": "land finished", "about": "a command run after a lane's trunk landing is recorded"},
    "test_red": {"kind": "command", "fail_on": "any", "consumer": "sampo check (cli.cmd_check)", "assumption": "red test",
                 "about": "a command run when a gate of sampo check goes red"},
    "close_refused": {"kind": "command", "fail_on": "any", "consumer": "sampo task finish (cli._task_finish)",
                      "assumption": "refused close",
                      "about": "a command run when a task close is refused"},
}
EVENT_TIMEOUT = 30  # T-5476: an event's entry gets at most this long: an event runs beside a landing and must not wait on it
PATHS_POINTS = {p for p, v in POINTS.items() if v["kind"] == "paths"}
EXEC_CODES = (124, 126, 127)  # timed out, not executable, not found


def _reset():
    """Forget what this process memoized (tests; a long-lived process after the file changed)."""
    _KEYS.clear()
    _VERDICTS.clear()
    _DIRS.clear()


_KEYS, _VERDICTS, _DIRS = {}, {}, {}


# ---------------------------------------------------------------- the file

def _q(s):
    out = ['"']
    for ch in s:
        o = ord(ch)
        if ch in '"\\':
            out.append("\\" + ch)
        elif ch == "\n":
            out.append("\\n")
        elif ch == "\t":
            out.append("\\t")
        elif ch == "\r":
            out.append("\\r")
        elif o < 0x20 or 0x7f <= o < 0xa0:
            out.append(f"\\u{o:04x}")
        else:
            out.append(ch)
    out.append('"')
    return "".join(out)


def _v(v):
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        return repr(v)
    if isinstance(v, (list, tuple)):
        return "[" + ", ".join(_v(x) for x in v) + "]"
    return _q(str(v))


def render_entry(e):
    """The `[[entry]]` block for entry e, keys in the template's order; a key the template does not have is written too
    (parse refuses it, naming the entry)."""
    rest = sorted(k for k in e if k not in KEYS)
    lines = ["[[entry]]"]
    for k in list(KEYS) + rest:
        if k in e:
            lines.append(f"{k if re.fullmatch(r'[A-Za-z0-9_-]+', k) else _q(k)} = {_v(e[k])}")
    return "\n".join(lines) + "\n"


_HEAD = re.compile(r"^\[\[entry\]\][ \t]*(#.*)?$", re.M)


def _block_name(block):
    try:
        return tomllib.loads(block)["entry"][0].get("name")
    except (ValueError, KeyError, IndexError, TypeError, AttributeError):
        m = re.search(r'^name\s*=\s*"([^"\n]*)"', block, re.M)
        return m.group(1) if m else None


def _blocks(text):
    """[(name, start, end)] of each [[entry]] block: its span, without the blank and comment lines that trail it."""
    starts = [m.start() for m in _HEAD.finditer(text)]
    out = []
    for i, s in enumerate(starts):
        lines = text[s:starts[i + 1] if i + 1 < len(starts) else len(text)].splitlines(keepends=True)
        while len(lines) > 1 and (not lines[-1].strip() or lines[-1].lstrip().startswith("#")):
            lines.pop()
        e = s + len("".join(lines).rstrip())
        out.append((_block_name(text[s:e]), s, e))
    return out


def entry_text(text, name):
    """The block of the entry called name, exactly as the file has it (None when there is none)."""
    for n, s, e in _blocks(text or ""):
        if n == name:
            return text[s:e] + "\n"
    return None


def _is_ctl(ch):
    """A character a terminal acts on or a reader cannot see: Unicode category Cc (C0, DEL, C1), Cf (bidi overrides and
    isolates, zero-width, LRM/RLM, BOM, soft hyphen), Zl and Zp (U+2028, U+2029) or Cs; a tab is fine (Trojan Source)."""
    return ch != "\t" and unicodedata.category(ch) in ("Cc", "Cf", "Zl", "Zp", "Cs")


def _ctl(s):
    """Whether text s holds a control or invisible-format character (a tab is fine)."""
    return isinstance(s, str) and any(_is_ctl(ch) for ch in s)


def _code(ch):
    """ch as \\xNN, \\uNNNN or \\UNNNNNNNN, by the size of its code point."""
    o = ord(ch)
    return f"\\x{o:02x}" if o <= 0xff else f"\\u{o:04x}" if o <= 0xffff else f"\\U{o:08x}"


def _esc(s):
    """s as one safe display line: every control or invisible character shown by its code point (a newline too; a tab stays)."""
    return "".join(_code(ch) if _is_ctl(ch) else ch for ch in str(s))


def _show(s):
    """Text of several lines for a terminal: control and invisible characters shown by code point, the newlines and tabs of its layout kept."""
    return "".join(_code(ch) if _is_ctl(ch) and ch != "\n" else ch for ch in str(s))


def _glob_ok(p):
    return not any(ch in p for ch in "*?[")


def _inside(p, root):
    """(relative path, None) for a path that stays in the repo, or (None, why). With no root, no absolute path stands."""
    if not isinstance(p, str) or not p.strip() or "\0" in p:
        return None, "is empty or not text"
    if os.path.isabs(p):
        if root is None:
            return None, "is an absolute path"
        norm = os.path.normpath(p)
        for base in {os.path.abspath(root), os.path.realpath(root)}:
            if norm == base or norm.startswith(base + os.sep):
                p = os.path.relpath(norm, base)
                break
        else:
            return None, "is an absolute path outside the repo"
    n = os.path.normpath(p)
    if n == ".." or n.startswith("../") or "/../" in "/" + n + "/":
        return None, "leaves the repo"
    return n, None


def _check_paths(paths, root):
    out = []
    for p in paths:
        n, why = _inside(p, root)
        if why:
            return None, f"path {p!r} {why}"
        if n == "." or n.startswith("/"):
            return None, f"path {p!r} is the repo itself, not a folder in it"
        if n.startswith("**/"):
            if "/" in n[3:] or not n[3:] or not _glob_ok(n[3:]):
                return None, f"path {p!r}: only **/NAME, a folder name at any depth, may use a wildcard"
        elif not _glob_ok(n):
            return None, f"path {p!r} has a wildcard: a folder is named in full from the repo root (or **/NAME)"
        out.append(n)
    return out, None


def _check_entry(raw, root):
    """(entry, None) for a raw table that holds the template's rules, else (None, the error naming the entry)."""
    if not isinstance(raw, dict):
        return None, "an entry is not a table"
    # Before any name can be echoed, dry run attempted, or trust considered.
    if core.sensitive_output(raw):
        return None, "entry contains sensitive text: remove credentials and email addresses"
    name = raw.get("name")
    label = f"entry {name!r}" if isinstance(name, str) and name else "an entry with no name"

    def bad(msg):
        return None, f"{label}: {msg}"
    if not isinstance(name, str) or not NAME_RE.fullmatch(name):
        return bad("name must be 1 to 40 letters, digits, '.', '_' or '-'")
    extra = sorted(k for k in raw if k not in KEYS)
    if extra:
        return bad(f"unknown key {extra[0]!r} (the template has {', '.join(KEYS)})")
    for k in ("run", "dry_run", "why", "inputs", "paths"):  # a terminal acts on these: refused, never shown or run
        vals = raw.get(k)
        if any(_ctl(x) for x in (vals if isinstance(vals, list) else [vals])):
            return bad(f"{k} holds a control or invisible character (a C0, DEL, C1, bidi, zero-width or line-separator code point; only a tab is fine): write the command on one plain line")
    point = raw.get("point")
    if point not in POINTS:
        return bad(f"unknown point {point!r} (known: {', '.join(POINTS)})")
    kind = POINTS[point]["kind"]
    e = {"name": name, "point": point}
    if kind == "paths":
        if "run" in raw:
            return bad(f"point {point} takes paths (folders), not a run command")
        paths = raw.get("paths")
        if not isinstance(paths, list) or not paths or len(paths) > 40 or not all(isinstance(x, str) for x in paths):
            return bad("paths must be a list of 1 to 40 folder names")
        e["paths"], why = _check_paths(paths, root)
        if why:
            return bad(why)
    else:
        if "paths" in raw:
            return bad(f"point {point} takes a run command, not paths")
        run = raw.get("run")
        if not isinstance(run, str) or not run.strip() or len(run) > CMD_MAX or "\0" in run:
            return bad(f"run must be a command of 1 to {CMD_MAX} characters")
        if point == "affected" and "{tests}" not in run and "{names}" not in run:
            return bad("an affected run must hold {tests} or {names}, where the changed tests go")
        e["run"] = run
    dry = raw.get("dry_run")
    if not isinstance(dry, str) or not dry.strip() or len(dry) > CMD_MAX or "\0" in dry:
        return bad(f"dry_run is required: a command of 1 to {CMD_MAX} characters that exits 0 when this entry will work")
    e["dry_run"] = dry
    ins = raw.get("inputs")
    if not isinstance(ins, list) or not ins or len(ins) > 40 or not all(isinstance(x, str) for x in ins):
        return bad("inputs is required: a list of 1 to 40 file globs the entry's check depends on")
    norm = []
    for p in ins:
        n, why = _inside(p, root)
        if why:
            return bad(f"input {p!r} {why}")
        norm.append(n)
    e["inputs"] = norm
    t = raw.get("timeout", DEFAULT_TIMEOUT)
    if isinstance(t, bool) or not isinstance(t, int) or not 1 <= t <= MAX_TIMEOUT:
        return bad(f"timeout must be a whole number of seconds from 1 to {MAX_TIMEOUT}")
    e["timeout"] = t
    why = raw.get("why", "")
    if not isinstance(why, str) or len(why) > 300:
        return bad("why must be text of at most 300 characters")
    if why:
        e["why"] = why
    return e, None


def parse(text, root=None):
    """(entries, errors) of a file's text. A bad entry is one error naming it and the rest still count; the first of a
    duplicate name stays. The file's [[map]] and [[workflow]] tables are read by parse_profile (T-10682)."""
    p = parse_profile(text, root)
    return p["entries"], p["errors"]


def parse_profile(text, root=None):
    """{entries, maps, workflows, errors} of the one portable file (T-10682): the [[entry]] tables (parse's), the
    [[map]] rules and the [[workflow]] tables. Each bad table is one error naming it; the rest still count."""
    out = {"entries": [], "maps": [], "workflows": [], "errors": []}
    try:
        doc = tomllib.loads(text)
    except (ValueError, RecursionError) as ex:
        out["errors"] = [f"{PATH_REL} is not valid TOML: {_esc(str(ex)[:200])}"]
        return out
    errors = out["errors"]
    errors += [f"{PATH_REL}: unknown top-level key {k!r}" for k in sorted(doc) if k not in TABLES]
    raw = doc.get("entry", [])
    if not isinstance(raw, list):
        errors.append(f"{PATH_REL}: write each entry as an [[entry]] block")
    else:
        seen = set()
        for r in raw:
            e, why = _check_entry(r, root)
            name = r.get("name") if isinstance(r, dict) else None
            if why is None and e["name"] in seen:
                why = f"entry {e['name']!r}: duplicate name"
            if isinstance(name, str):
                seen.add(name)
            if why:
                errors.append(why)
            else:
                out["entries"].append(e)
    for key, check, into in (("map", _check_map, "maps"), ("workflow", _check_workflow, "workflows")):
        raw = doc.get(key, [])
        if not isinstance(raw, list):
            errors.append(f"{PATH_REL}: write each {key} as a [[{key}]] block")
            continue
        seen = set()
        for r in raw:
            v, why = check(r, root) if key == "map" else check(r)
            if why is None and key == "workflow" and v["name"] in seen:
                why = f"workflow {v['name']!r}: duplicate name"
            if why is None and key == "workflow":
                seen.add(v["name"])
            if why:
                errors.append(why)
            else:
                out[into].append(v)
    return out


def _text(root):
    try:
        with open(os.path.join(root, PATH_REL), encoding="utf-8") as f:
            return f.read()
    except (OSError, ValueError):
        return None


def load(root):
    """(entries, errors) of the repo's file; no file is no entries and no errors."""
    text = _text(root)
    return ([], []) if text is None else parse(text, root)


# ---------------------------------------------------------------- state

def _common_dir(root):
    """The repo's git common dir by reading .git (a folder, or a file naming the lane's gitdir), no subprocess."""
    g = os.path.join(root, ".git")
    try:
        if os.path.isdir(g):
            return os.path.realpath(g)
        with open(g, encoding="utf-8", errors="replace") as f:
            first = f.readline().strip()
        if first.startswith("gitdir:"):
            d = first[7:].strip()
            d = d if os.path.isabs(d) else os.path.join(root, d)
            try:
                with open(os.path.join(d, "commondir"), encoding="utf-8") as f:
                    return os.path.realpath(os.path.join(d, f.read().strip()))
            except OSError:
                return os.path.realpath(d)
    except OSError:
        pass
    return os.path.realpath(root)


def main_root(root):
    """The main worktree of root's repo (a lane's profile is read from it when the lane has none), or None."""
    common = _common_dir(os.path.abspath(root))
    return os.path.dirname(common) if os.path.basename(common) == ".git" else None


def _key(root):
    root = os.path.abspath(root)
    if root not in _KEYS:
        _KEYS[root] = hashlib.sha256(_common_dir(root).encode()).hexdigest()[:16]
    return _KEYS[root]


def _dir(root):
    return os.path.join(core.state_dir(), "automations", _key(root))


def _read(root, name, default):
    try:
        with open(os.path.join(_dir(root), name), encoding="utf-8") as f:
            v = json.load(f)
    except (OSError, ValueError):
        return default
    return v if isinstance(v, type(default)) else default


def _write(root, name, value):
    try:
        core.write_atomic(os.path.join(_dir(root), name), json.dumps(value, indent=1), durable=False)
    except OSError:
        pass  # the state is a cache of what ran: a sandbox that cannot write it only loses the cache


@contextlib.contextmanager
def _locked(root):
    """The repo's automations lock with a short wait; one that cannot be had (busy, unwritable) is not waited for."""
    with contextlib.ExitStack() as st:
        try:
            st.enter_context(core.lock(_dir(root), timeout=3))
        except (core.LockTimeout, OSError):
            pass
        yield


def _hash(text):
    return hashlib.sha256(text.encode("utf-8", "replace")).hexdigest()


def trusted(root, text=None):
    if core.consent_overridden():  # T-5378: a trust record in a moved state is a session's own: it runs nothing
        return False
    text = _text(root) if text is None else text
    return text is not None and _hash(text) in _read(root, "trust.json", [])


def trust(root, text, pins=None):
    """Stamp exactly `text`, the file text the person was shown, and only while the file still reads as that text: the
    comparison and the stamp are one step under the lock, so an edit after the prompt is refused, never stamped. ValueError
    when there is no file or it changed. pins: the scripts of the pinned entries as they were when shown (_pins); one that
    changed since is refused too."""
    with _locked(root):
        now = _text(root)
        if now is None:
            raise ValueError(f"no {PATH_REL}")
        if text is None or now != text:
            raise ValueError(f"{PATH_REL} changed after it was shown, so it is not trusted: review it again")
        got = _pins(root, parse(now, root)[0])
        if pins is not None and got != pins:
            raise ValueError("a script it runs changed after it was shown, so it is not trusted: review it again")
        _stamp_unlocked(root, now)
        _pin_unlocked(root, got)
    return True


# T-5476: a hook runs these two points by itself, with nobody there to see what a script holds by then: after a pull, a landed
# lane or a checkout of another branch. So the trust of such an entry covers the script files its commands name as well
PINNED_POINTS = ("session_start", "builder_returned")
PIN_KEEP = 200
_CODE_NAME = re.compile(r"\.(?:sh|bash|zsh|fish|py|pl|rb|lua|php|[mc]?[jt]sx?|mk|awk|sed)$", re.I)
_RUNS_FILE = re.compile(r"(?:ba|da|z|k|fi)?sh|python[\d.]*|pypy\d*|perl|ruby|node|bun|deno|php|lua|awk|source")
_RECIPES = {**dict.fromkeys(("make", "gmake"), core._RECIPE_FILES["make"]), "npm": ("package.json",),
            "npx": ("package.json",), "pnpm": ("package.json",), "yarn": ("package.json",), "bun": ("package.json",),
            "just": ("justfile", "Justfile", ".justfile"), "task": ("Taskfile.yml", "Taskfile.yaml")}


def _reads_program(seg):
    """Whether the program that a pipe feeds takes its code from the pipe: an interpreter with no file, -c or -m behind it."""
    at = max((i for i, w in enumerate(seg) if _RUNS_FILE.fullmatch(os.path.basename(w))), default=None)
    return at is not None and ("-s" in seg[at:] or all(w.startswith("-") for w in seg[at + 1:]))


def _command_files(root, cmd, depth=0):
    """{path: sha256} of the script files a command names, found as a shell in the main checkout would find them: a file it
    runs or gives an interpreter, a python -m module, the recipe file of make, npm, just or task. Not what those files run
    in turn, not a file it writes, nor a program of the system's. None when a word is one only the shell can fill in, or a
    pipe hands an interpreter its program."""
    if depth > 3 or re.search(r"[$`{]|<<", cmd):
        return None
    lex = shlex.shlex(cmd.replace("\n", " ; "), posix=True, punctuation_chars=";&|()<>")
    lex.whitespace_split, lex.commenters = True, ""
    try:
        words = list(lex)
    except ValueError:
        return None
    segs, piped, written = [[]], [], False
    for w in words:
        if w and not w.strip(";&|()<>"):
            written = ">" in w
            if not written and "<" not in w:
                segs.append([])
                piped += [segs[-1]] if w.startswith("|") and not w.startswith("||") else []
        elif written:
            written = False
        else:
            segs[-1].append(os.path.expanduser(w))
    if any(_reads_program(seg) for seg in piped):
        return None
    dirs = [os.path.realpath(root)]
    for d in dirs:  # a cd, make -C, npm --prefix: each folder a word names is one a later word may start from
        dirs += [x for seg in segs for w in seg if w not in ("", ".", "/") and len(dirs) < 20
                 and os.path.isdir(x := os.path.realpath(os.path.join(d, w))) and x not in dirs]
    found = {}
    for seg in segs:
        runs, names = seg[:1] == ["."] or any(_RUNS_FILE.fullmatch(os.path.basename(w)) for w in seg), []
        for i, w in enumerate(seg):
            if re.search(r"\s", w):  # bash -c 'sh up.sh'
                inner = _command_files(root, w, depth + 1)
                if inner is None:
                    return None
                found.update(inner)
            names += [(x, runs) for x in dict.fromkeys((w, w.partition("=")[2])) if x]
            names += [(x, True) for x in _RECIPES.get(os.path.basename(w), ())]
            if runs and i and seg[i - 1] == "-m":
                names += [(w.replace(".", os.sep) + end, True) for end in (".py", os.sep + "__main__.py")]
        for d in dirs:
            for name, code in names:
                path = os.path.join(d, name)
                for full in sorted(glob.glob(path)) if re.search(r"[*?\[]", name) else [path]:
                    if not os.path.isfile(full) or not (os.path.realpath(full).startswith(dirs[0] + os.sep) or os.access(full, os.W_OK)):
                        continue
                    try:
                        with open(full, "rb") as f:
                            body = f.read(HASH_UP_TO + 1)
                    except OSError:
                        return None
                    if code or _CODE_NAME.search(full) or body[:2] == b"#!" or os.access(full, os.X_OK):
                        if len(body) > HASH_UP_TO:
                            return None
                        found[os.path.relpath(os.path.normpath(full), dirs[0])] = hashlib.sha256(body).hexdigest()
    return found


def _pin_key(e):
    return _hash(json.dumps([e["name"], e["point"], e.get("run"), e["dry_run"]]))


def _scripts(root, e):
    """_command_files of all an entry can run, its dry_run too; None when one of the two can't be told."""
    got = [_command_files(root, cmd) for cmd in (e.get("run"), e["dry_run"]) if cmd]
    return None if None in got else {k: v for g in got for k, v in g.items()}


def _pins(root, es):
    return {_pin_key(e): _scripts(root, e) for e in es if e["point"] in PINNED_POINTS}


def _pin_unlocked(root, pins):
    if pins:
        rows = {k: v for k, v in _read(root, "scripts.json", {}).items() if k not in pins}
        rows.update((k, v) for k, v in pins.items() if v is not None)
        _write(root, "scripts.json", dict(list(rows.items())[-PIN_KEEP:]))


def changed_scripts(root, e):
    """Why an entry of a pinned point must not run: a script its commands name is not what it was when the user trusted the
    entry. "" when it may, and for every other point. Files only, no subprocess."""
    if e["point"] not in PINNED_POINTS:
        return ""
    now = _scripts(root, e)
    if now is None:
        return "which scripts its command runs can't be told ($, `, {, << or a pipe into an interpreter)"
    was = _read(root, "scripts.json", {}).get(_pin_key(e))
    if not isinstance(was, dict):
        return "its scripts were not recorded when it was trusted"
    odd = sorted(k for k in {**was, **now} if was.get(k) != now.get(k))
    return f"{_esc(core.joinmore(odd, 2))} changed since it was trusted" if odd else ""


def _guarder(root):
    """cmd -> None when the policy guard lets Sampo run it, else the refusal text. The guard is `cli.guard_stored` with
    the repo's project and its active brief, as for any stored command (T-0901); the context is read on the first ask.
    Fails closed: a guard that cannot be set up or asked refuses."""
    state = {}

    def ask(cmd):
        from sampo import cli
        try:
            if "ctx" not in state:
                p = core.find_project(root)
                state["ctx"] = (p, core.active_brief_fast(p, p.lane) if p else None)
            cli.guard_stored(state["ctx"][0], state["ctx"][1], cmd)
        except core.PolicyError as ex:
            return (str(ex) or "refused by the policy guard")[:300]
        except Exception as ex:
            return f"the policy guard could not be asked ({type(ex).__name__}), so the command is refused"
        return None
    return ask


AGENT_ENV = ("CLAUDECODE", "CLAUDE_CODE_ENTRYPOINT", "CLAUDE_CODE_SESSION_ID", "CLAUDE_AGENT_TYPE", "CLAUDE_AGENT_ID",
             *core.BUILDER_MARKS, "FOREMAN_DRIVE_TASK", "FOREMAN_SESSION_ID",
             "CODEX_THREAD_ID", "CODEX_SANDBOX", "GEMINI_CLI", "OPENCODE")  # GR-1: what the other hosts give a shell they start
CONFIRM_WORD, APPROVE_WORD = "trust", "approve"


AGENT_PROGRAMS = ("claude", "codex", "gemini", "opencode", "aider")  # GR-1: every host Sampo's guard is wired into (agents.py)


def _agent_program(name):
    name = os.path.basename(name)
    return re.sub(r"\.(?:[cm]?js|py|exe)$", "", name) in AGENT_PROGRAMS or \
        bool(re.match(r"codex-(?:x86_64|aarch64|arm64|linux|darwin|win32)", name))  # npm's binaries


# an interpreter's names, its options whose next word is a value, and the ones whose next word is code
_FAMILIES = ((r"node|bun|deno", {"-r", "--require", "--import", "--loader", "--experimental-loader", "--env-file", "-C", "--conditions"}, r"-e|-p|-pe|--eval|--print"),
             (r"python[\d.]*", {"-W", "-X"}, r"-[A-Za-z]*c"), (r"(?:ba|da|z|k)?sh", {"-o", "+o", "-O", "+O"}, r"-[A-Za-z]*c"))


def _runs(argv):
    """The names a process goes by: its program, and the script when that is an interpreter (node --max-old-space-size=8192
    /usr/bin/gemini). A file another program was given (vim gemini.py) is not one. No script found: every word that is no option."""
    valued, code = next((x[1:] for x in _FAMILIES if re.fullmatch(x[0], os.path.basename(argv[0]))), (None, ""))
    if valued is None:
        return argv[:1]
    words = [(a, argv[k - 1]) for k, a in enumerate(argv) if k and a and a[0] not in "-+"]
    script = next(((a, before) for a, before in words if before not in valued), None)
    if not script:
        return [argv[0], *(a for a, _ in words)]
    return argv[:1] if re.fullmatch(code, script[1]) else [argv[0], script[0]]


def _claude_above():
    """Whether an agent's process (AGENT_PROGRAMS) stands above this one (a shell an agent runs, a program typing into a pty).
    Ancestry is what an `env -u` cannot blank. No /proc and no ps answer: False (the terminal and the typed word still stand)."""
    from sampo import bus
    try:
        for q, _ in bus._chain(os.getppid(), 32):
            if _agent_program(bus._comm(q)):
                return True
            try:
                with open(f"/proc/{q}/cmdline", "rb") as f:
                    argv = f.read().decode("utf-8", "replace").split("\0")
            except OSError:
                continue
            if any(map(_agent_program, _runs(argv))):
                return True
    except Exception:
        return True  # cannot tell: fail closed
    return False


def _terminal():
    try:
        return sys.stdin.isatty() and sys.stdout.isatty()
    except (AttributeError, ValueError):
        return False


def _confirm(prompt):
    """What the person typed at the terminal (None when nothing could be read)."""
    try:
        return input(prompt)
    except (EOFError, OSError, ValueError):
        return None


def _agent_refusal(root):
    """None when a person at their own terminal is running this verb, else why not. Fails closed on every signal that
    an agent is: a lane, a brief, the lane pilot's headless claude, an agent or session marker in the environment (Codex,
    Gemini and opencode set their own), an agent's process above us (a builder or workflow agent in the main checkout has no
    lane and no brief, so those two alone say nothing), no terminal on stdin and stdout, and a guard that cannot be asked. A
    lane's own `p.lane` is checked here too, not just the project found from the cwd."""
    try:
        p = core.find_project(root)
        if core.headless_pilot() or core.caller_is_lane() or getattr(p, "lane", None) or \
                core.builder_confine(p, core.active_brief_fast(p, p.lane) if p else None):
            return "a builder or lane works here"
    except Exception:
        return "the caller could not be told from a builder"
    if any(os.environ.get(k) for k in AGENT_ENV) or core.harness() != "unknown":
        return "an agent session's marker is set"
    if _claude_above():
        return "an agent's process runs this shell"
    if not _terminal():
        return "there is no terminal on stdin and stdout"
    return None


def _is_builder(root):
    return _agent_refusal(root) is not None


def _with_block(old, e):
    """The file text `old` (None for no file) with entry e's block written in: replaced where its name is, else appended.
    Every other byte is kept."""
    block = render_entry(e)
    if old is None:
        return "# Sampo automations: see `sampo automations show --coverage`; each entry has a dry_run.\n\n" + block
    hit = next((b for b in _blocks(old) if b[0] == e["name"]), None)
    if hit:
        return old[:hit[1]] + block.rstrip("\n") + old[hit[2]:]
    return old.rstrip("\n") + "\n\n" + block


def put(root, entry, keep_trust=False):
    """Write one entry: validated first, its block replaced (or appended) and every other byte of the file left. Its
    commands must pass the policy guard (ValueError when one is refused: nothing is written). Trust is never lent: the
    new text is trusted only when `keep_trust` says a person reviewed this entry (sampo automations set) and the file was
    trusted (or absent) before; a draft is written untrusted. ValueError names what is wrong."""
    e, why = _check_entry(entry, root)
    if why:
        raise ValueError(why)
    ask = _guarder(root)
    for cmd in (e.get("run"), e["dry_run"]):
        refusal = cmd and ask(cmd)
        if refusal:
            raise ValueError(f"entry {e['name']!r}: {refusal}")
    path = os.path.join(root, PATH_REL)
    with _locked(root):
        old = _text(root)
        was = keep_trust and (old is None or trusted(root, old))
        text = _with_block(old, e)
        core.write_atomic(path, text, durable=False)
        if was:
            _stamp_unlocked(root, text)
            _pin_unlocked(root, _pins(root, [e]))  # this entry's alone: another's changed script is not reviewed by this
    _DIRS.clear()
    _clear(root, [e["name"]])
    return e


def _stamp_unlocked(root, text):
    hs = [h for h in _read(root, "trust.json", []) if h != _hash(text)] + [_hash(text)]
    _write(root, "trust.json", hs[-TRUST_KEEP:])


# ---------------------------------------------------------------- running

def _kill(p):
    pid = getattr(p, "pid", None)
    if isinstance(pid, int) and pid > 1 and pid != os.getpid():  # never a stub's 1, 0 or our own group
        with contextlib.suppress(OSError):
            killsafe.killpg(pid, signal.SIGKILL)  # a new session: the group is the command's own (T-5900: the helper)
    with contextlib.suppress(OSError, subprocess.SubprocessError):
        p.wait(timeout=5)


def _exec(cwd, cmd, timeout=DEFAULT_TIMEOUT):
    """(exit code, output) of `bash -c cmd` in cwd: stdin closed, a group of its own, cut at the timeout (124) or at
    KILL_AT bytes of output; 127 when there is no shell or folder. The one subprocess seam of this module."""
    env = {k: os.environ[k] for k in EVENT_ENV if k in os.environ} if os.environ.get(LOOP_EVENT_ENV) else None
    try:
        with tempfile.TemporaryFile() as tf:
            p = subprocess.Popen(["bash", "-c", cmd], cwd=cwd, stdin=subprocess.DEVNULL, stdout=tf,
                                 stderr=subprocess.STDOUT, start_new_session=True, env=env)
            end, code, why = time.monotonic() + timeout, None, ""
            while code is None:
                try:
                    code = p.wait(timeout=0.2)
                except subprocess.TimeoutExpired:
                    if time.monotonic() >= end:
                        _kill(p)
                        code, why = 124, f"timed out after {timeout}s"
                    elif os.fstat(tf.fileno()).st_size > KILL_AT:
                        _kill(p)
                        code, why = 125, "killed: it wrote more than 32 MB of output"
            if code < 0:
                code = 128 - code  # killed by a signal
            tf.seek(0)
            data = tf.read(OUT_CAP).decode("utf-8", "replace")
    except FileNotFoundError as ex:
        return 127, str(ex)
    except OSError as ex:
        return 126, str(ex)
    return code, core.redact_output(data + ("\n" + why if why else ""), command=True).strip("\n")


def _clip(out):
    safe = core.redact_output(out or "", command=True)
    return "\n".join(safe.splitlines()[:FAIL_LINES])[:FAIL_CHARS]


def broken(point, code):
    """Whether exit `code` of a point's command means the entry (or the default) cannot run, not that it ran and said no."""
    return code in EXEC_CODES if POINTS.get(point, {}).get("fail_on") == "exec" else code != 0


def _digest(root, patterns):
    """sha256 of the files the globs match (a folder match is its files), or None: too many, or none to speak of."""
    realroot = os.path.realpath(root)
    h, seen = hashlib.sha256(json.dumps(patterns).encode()), set()

    def add(rel):
        full = os.path.realpath(os.path.join(root, rel))
        if full in seen or not (full == realroot or full.startswith(realroot + os.sep)) or not os.path.isfile(full):
            return True
        seen.add(full)
        try:
            st = os.stat(full)
            if st.st_size <= HASH_UP_TO:
                with open(full, "rb") as f:
                    body = hashlib.sha256(f.read()).hexdigest()
            else:
                body = f"{st.st_size}:{st.st_mtime_ns}:{st.st_ctime_ns}"  # T-11360: utime sets the mtime, not the ctime
        except OSError:
            return True
        h.update(f"\0{rel}\0{body}".encode("utf-8", "replace"))
        return len(seen) <= MAX_FILES

    for pat in patterns:
        for rel in sorted(glob.glob(pat, root_dir=root, recursive=True, include_hidden=True)):
            if os.path.isdir(os.path.join(root, rel)):
                for top, dirs, files in os.walk(os.path.join(root, rel)):
                    dirs[:] = sorted(d for d in dirs if d != ".git")
                    for n in sorted(files):
                        if not add(os.path.relpath(os.path.join(top, n), root)):
                            return None
            elif not add(rel):
                return None
    return h.hexdigest()


def _vkey(e, digest):
    what = e.get("run") if "run" in e else e.get("paths")
    return hashlib.sha256(json.dumps([e["point"], e["name"], what, e["dry_run"], e["timeout"], digest]).encode()).hexdigest()


def _store(root, key, v):
    _VERDICTS[(_key(root), key)] = v
    with _locked(root):
        vs = _read(root, "verdicts.json", {})
        vs.pop(key, None)
        vs[key] = v
        _write(root, "verdicts.json", dict(list(vs.items())[-VERDICT_KEEP:]))


def _verdict(root, e, fresh=False, ask=None, cap=None):
    """{exit, out}: the entry's dry_run, from the cache when its inputs and command are what they were. A dry_run the
    policy guard refuses is never run: exit 126, and that verdict is not cached (the grants may change). cap (T-5476): the
    most seconds it may run, when shorter than the entry's own; a run that cap cut short is not cached either."""
    digest = _digest(root, e["inputs"])
    key = _vkey(e, digest)
    if digest is not None and not fresh:
        v = _VERDICTS.get((_key(root), key)) or _read(root, "verdicts.json", {}).get(key)
        if isinstance(v, dict) and isinstance(v.get("exit"), int):
            _VERDICTS[(_key(root), key)] = v
            return v
    refusal = (ask or _guarder(root))(e["dry_run"])
    if refusal:
        return {"exit": 126, "out": _clip("refused by the policy guard: " + refusal), "at": int(time.time())}
    limit = e["timeout"] if cap is None else min(e["timeout"], cap)
    code, out = _exec(root, e["dry_run"], limit)
    v = {"exit": code, "out": _clip(out), "at": int(time.time())}
    if digest is not None and not (code == 124 and limit < e["timeout"]):  # EXEC_CODES: timed out
        _store(root, key, v)
    return v


def _remember_pass(root, e):
    """A draft ran this entry's dry_run just now and it passed: the verdict is known, the entry is not checked twice."""
    digest = _digest(root, e["inputs"])
    if digest is not None:
        _store(root, _vkey(e, digest), {"exit": 0, "out": "", "at": int(time.time())})


# ---------------------------------------------------------------- the failure ledger

def failures(root):
    return {k: dict(v) for k, v in _read(root, "failures.json", {}).items() if isinstance(v, dict)}


def queue(root):
    """The keys waiting for a re-draft: an entry's name, or point:<point> for a built-in default that failed."""
    return [k for k, v in failures(root).items() if v.get("state") == "queued"]


def _update(root, fn):
    with _locked(root):
        led = _read(root, "failures.json", {})
        fn(led)
        _write(root, "failures.json", led)


def _record(root, key, name, point, command, code, out, phase):
    command = core.cmd_for_log(command, CMD_MAX)  # compare the same text we keep on disk

    def fn(led):
        old = led.get(key)
        tries = 0
        if old and old.get("state") == "drafted":
            tries = old.get("attempts", 0)  # a draft that then failed: the drafting attempts it cost still count
        elif old and (name is None or old.get("command") == command and old.get("exit") == code):
            return  # the first record of a failure stays: its attempts are the count
        led[key] = {"name": name, "point": point, "command": command, "exit": code, "out": _clip(out),
                    "phase": phase, "attempts": tries, "state": "given_up" if tries >= ATTEMPTS else "queued",
                    "reported": False, "at": int(time.time())}
    _update(root, fn)


def _mark_drafted(root, keys, name, point, tries):
    """A draft was written (untrusted, so not run): drop the records it answers and keep one `drafted` record that carries
    the attempts, so a draft that then fails after trust continues the count (three model calls for a key, ever)."""
    def fn(led):
        for k in keys:
            led.pop(k, None)
        led[name] = {"name": name, "point": point, "command": "", "exit": 0, "out": "", "phase": "drafted",
                     "attempts": tries, "state": "drafted", "reported": False, "at": int(time.time())}
    _update(root, fn)


def _clear(root, keys):
    if not any(k in _read(root, "failures.json", {}) for k in keys):
        return
    _update(root, lambda led: [led.pop(k, None) for k in keys])


def default_failed(root, point, command, code, out):
    """A built-in default for `point` could not run and no entry stands for the point: queue one entry to draft."""
    if point not in POINTS or any(e["point"] == point for e in load(root)[0]):
        return
    _record(root, f"point:{point}", None, point, command, code, out, "default")


def note_run(root, point, command, code, out, name=None):
    """What a consumer that ran `command` for `point` tells the ledger: an entry's run (name) is recorded when it could
    not run and cleared when it did; a built-in default queues its point, or clears it."""
    if name:
        if broken(point, code):
            _record(root, name, name, point, command, code, out, "run")
        else:
            _clear(root, [name])
    elif broken(point, code):
        default_failed(root, point, command, code, out)
    else:
        _clear(root, [f"point:{point}"])


def report(root):
    """One line per entry or point given up on and not yet reported; each is reported once."""
    lines = []

    def fn(led):
        for k, v in led.items():
            if v.get("state") == "given_up" and not v.get("reported"):
                v["reported"] = True
                what = f"point {v['point']}" if v.get("name") is None else f"entry {v['name']} ({v['point']})"
                first = _esc(((v.get("out") or "").splitlines() or [""])[0])
                lines.append(f"automations: gave up drafting {what} after {ATTEMPTS} tries; the built-in default "
                             f"stays (exit {v.get('exit')}: {first}); fix it by hand with sampo automations set")
    _update(root, fn)
    return [ln[:300] for ln in lines]


# ---------------------------------------------------------------- resolve and run

def usable(root, point, ask=None, cap=None):
    """The entries for `point` that are valid, trusted, whose dry_run passed and whose commands the policy guard lets
    run; each failed dry_run, and each refused command, is recorded as a failed entry (and never run). cap: see _verdict."""
    if point not in POINTS:
        return []
    out, led, ask = [], None, ask or _guarder(root)
    for e in effective(root)[0]:  # T-10682: the layers' entries, each layer only as trusted as its own file
        if e["point"] != point or changed_scripts(root, e):  # no record for the drafting queue: the user has to look, not a model
            continue
        v = _verdict(root, e, ask=ask, cap=cap)
        if v["exit"] != 0:
            _record(root, e["name"], e["name"], point, e["dry_run"], v["exit"], v.get("out", ""), "dry_run")
            continue
        refusal = e.get("run") and ask(e["run"])
        if refusal:
            _record(root, e["name"], e["name"], point, e["run"], 126, "refused by the policy guard: " + refusal, "run")
            continue
        out.append(e)
        led = failures(root) if led is None else led
        if led.get(e["name"], {}).get("phase") in ("dry_run", "drafted"):
            _clear(root, [e["name"]])
    return out


def resolve(root, point, default=None):
    """The commands (or, for a folder point, the folders) of the point's usable entries, else `default`."""
    es = usable(root, point)
    if not es:
        return default
    if POINTS[point]["kind"] == "paths":
        return list(dict.fromkeys(p for e in es for p in e["paths"]))
    return [e["run"] for e in es]


def run_point(root, point, cwd, cap=None, skip=()):
    """Run each usable entry of a command point in cwd: [{name, point, command, ok, exit, out}]. An entry that cannot
    run is recorded; the others still run. cap (T-5476): the most seconds any entry may take, when shorter than its own.
    skip: (name, command) pairs left out."""
    if point not in POINTS or POINTS[point]["kind"] != "command":
        return []
    res, ask = [], _guarder(root)
    for e in usable(root, point, ask, cap=cap):  # usable passed each run command through the guard
        if (e["name"], e["run"]) in skip:
            continue
        limit = e["timeout"] if cap is None else min(e["timeout"], cap)
        code, out = _exec(cwd, e["run"], limit)
        res.append({"name": e["name"], "point": point, "command": e["run"], "ok": code == 0, "exit": code, "out": out})
        note_run(root, point, e["run"], code, out, name=e["name"])
    return res


LOOP_EVENT_ENV = "FOREMAN_LOOP_EVENT"  # set for all that an event's entries start
# all that an event's entry gets of its caller's environment: where things are and whose session it is, never a token or a key
EVENT_ENV = ("PATH", "HOME", "USER", "LOGNAME", "SHELL", "LANG", "LC_ALL", "LC_CTYPE", "TMPDIR", "TMP", "TEMP", "XDG_STATE_HOME",
             "FOREMAN_HOME", "FOREMAN_STATE", "FOREMAN_STATE_FALLBACK", "FOREMAN_CONFIG_DIR", *AGENT_ENV, LOOP_EVENT_ENV)


def _event_root(root):
    """The main checkout of root's repo, whose entries an event runs and where it runs them, or None when none may run. The
    trust covers the words of the profile, not the scripts it names: an entry `sh up.sh` run in a lane would be the
    builder's own copy, outside its write fence. So never in a lane, and never for a builder, a worker or an event's child."""
    if any(os.environ.get(k) for k in (LOOP_EVENT_ENV, *core.BUILDER_MARKS, "FOREMAN_WORKER_OF")):
        return None
    return main_root(root)


def run_event(root, event):
    """T-5476: run the trusted entries of an event point (each through usable(): trust, dry run and the policy guard), each
    cut at EVENT_TIMEOUT, in the main checkout (_event_root). Returns the one line the caller shows, or None when no entry
    ran. An entry that fails is named in that line; an event never raises, since it is advice beside its caller, never a
    gate. An entry whose last PAUSE_FAILS runs all failed saves nobody a turn: it waits until its command is changed (sampo
    automations show says so). What an entry starts sets off no event of its own: a red `sampo check` inside a test_red
    entry would start it again."""
    main = _event_root(root) if POINTS.get(event, {}).get("kind") == "command" else None
    if not main:
        return None
    try:
        # most repos: a look for the files and nothing else; who calls is asked last, since it reads the process table
        if not any(e["point"] == event for e in effective(main)[0]) or core.caller_is_lane(main):
            return None
        os.environ[LOOP_EVENT_ENV] = event  # _exec hands it on, with EVENT_ENV and no more
        paused = {(k, t.get("command")) for k, t in tallies(main).items() if t.get("fails", 0) >= PAUSE_FAILS}
        res = run_point(main, event, main, cap=EVENT_TIMEOUT, skip=paused)
        _count(main, res)
    except Exception:  # noqa: BLE001 — an event is advice: a broken profile says nothing here
        return None
    finally:
        os.environ.pop(LOOP_EVENT_ENV, None)
    if not res:
        return None
    bad = [r["name"] for r in res if not r["ok"]]
    return f"automations {event}: {len(res)} ran, {len(bad)} failed" + (f" ({', '.join(bad)})" if bad else "")


PAUSE_FAILS = 3  # T-5476: failed runs in a row after which an event's entry waits for a new command


def tallies(root):
    """{entry name: {command, runs, ok, fails}} of the event entries, for the command each has now; fails: in a row."""
    return {k: v for k, v in _read(root, "runs.json", {}).items() if isinstance(v, dict)}


def _count(root, res):
    if not res:
        return
    with _locked(root):
        rows = tallies(root)
        for r in res:
            t = rows.get(r["name"])
            if not t or t.get("command") != r["command"]:
                t = rows[r["name"]] = {"command": r["command"], "runs": 0, "ok": 0, "fails": 0}
            t["runs"] += 1
            t["ok"] += r["ok"]
            t["fails"] = 0 if r["ok"] else t["fails"] + 1
        _write(root, "runs.json", rows)


def _saved(e, rows):
    """What an event's entry has done so far, for `show`: "" for one that never ran."""
    t = rows.get(e["name"])
    if not t or t.get("command") != e.get("run"):
        return ""
    return (f", ran {t['runs']} time{'s' * (t['runs'] != 1)}, {t['ok']} turn{'s' * (t['ok'] != 1)} saved"
            + (f"; paused after {t['fails']} failed runs: change its command or drop it" if t["fails"] >= PAUSE_FAILS else ""))


HAND_DAYS, HAND_NEXT, HAND_WITHIN, HAND_MIN = 14, 3, 600, 2  # T-5476: days read; the calls and seconds after an event that count; times
_NO_STEP = re.compile(r"\bT-\d|\b[0-9a-f]{7,40}\b|(?:^|/)tmp/|scratch|^(?:cd|sudo|rm|mv|kill|pkill)\b|^git\s+(?:push|reset|clean|commit|checkout|merge|rebase|stash)\b")


def _hand_step(cmd):
    """Whether a command typed by hand could run there by itself: one plain command, whole, that names no task, commit or
    scratch file, holds no secret, and does more than read. A push, a delete or a commit stays somebody's decision."""
    from sampo import repeats
    return bool(0 < len(cmd) < 120 and "\n" not in cmd and not repeats._MACRO_STOP.search(cmd) and not _NO_STEP.search(cmd)
                and not repeats._read_only(cmd) and core.redact(cmd) == cmd)


def hand_steps(p, days=HAND_DAYS):
    """T-5476: [{point, command, times, of}], most first: the commands the main thread typed right after the same event of
    the loop, HAND_MIN times or more and at least half the times it typed them at all. of: how often the event came."""
    since = core.iso(core.clock().timestamp() - days * 86400)
    at = lambda e: t.timestamp() if (t := core.parse_ts(e.get("ts"))) else None  # noqa: E731
    calls, events = {}, []  # session -> [(time, command or None)]; [(point, time, session)]
    for e in core.global_events(since, ("tool", "tool_fail", "subagent_stop")):
        sid, t = e.get("session_id"), at(e)
        if t is None or not sid:
            continue
        if e["kind"] == "subagent_stop":
            if "builder" in str(e.get("agent_type") or ""):
                events.append(("builder_returned", t, sid))
            continue
        if e.get("agent_id") or e.get("tool") != "Bash" or e.get("project") != p.slug:
            continue
        cmd = str(e.get("target") or "").strip()
        if sid not in calls:
            events.append(("session_start", t - 1, sid))
        if e["kind"] == "tool_fail":
            if re.match(r"(?:sampo|fm)\s+task\s+(?:finish|done)\b", cmd):
                events.append(("close_refused", t, sid))
            continue
        calls.setdefault(sid, []).append((t, cmd if _hand_step(cmd) else None))
    for e in core.ledger_events(p, ("lane_landed", "check_run"), since=since):
        red = any(isinstance(r, dict) and r.get("exit") for r in (e.get("data") or {}).get("results") or ())
        if (t := at(e)) is not None and (e["event"] == "lane_landed" or red):
            events.append(("land_finished" if e["event"] == "lane_landed" else "test_red", t, e.get("session_id")))
    total, after, came = {}, {}, {}
    for rows in calls.values():
        rows.sort(key=lambda r: r[0])
        for _, cmd in rows:
            total[cmd] = total.get(cmd, 0) + 1
    for n, (point, t, sid) in enumerate(events):
        came[point] = came.get(point, 0) + 1
        for rows in [calls[sid]] if sid in calls else [] if sid else calls.values():  # a detached land names no session
            i = bisect.bisect_right(rows, t, key=lambda r: r[0])
            for when, cmd in rows[i:i + HAND_NEXT]:
                if cmd and when <= t + HAND_WITHIN:
                    after.setdefault((point, cmd), set()).add(n)
    best = {}
    for (point, cmd), ns in after.items():
        if len(ns) >= HAND_MIN and 2 * len(ns) >= total[cmd] and len(ns) > best.get(cmd, {"times": 0})["times"]:
            best[cmd] = {"point": point, "command": cmd, "times": len(ns), "of": came[point]}
    return sorted(best.values(), key=lambda r: (-r["times"], r["command"]))


def proposals(p, root):
    """The hand_steps no entry of the repo runs yet, each as an entry `sampo automations set` takes."""
    es = effective(root)[0] + load(root)[0]  # the repo's own file too while nobody has trusted it
    have, names = {e.get("run") for e in es}, {e["name"] for e in es}  # a taken name would replace that entry
    out = []
    for r in hand_steps(p):
        if r["command"] in have:
            continue
        head = r["command"].split()[0]
        stem = re.sub(r"[^A-Za-z0-9]+", "-", " ".join(r["command"].split()[:2])).strip("-").lower()[:22] or "step"  # not a list: the entry's name
        name = next(n for i in range(1, 1000) if (n := f"{stem}-{r['point'].replace('_', '-')}"[:36] + (f"-{i}" if i > 1 else "")) not in names)
        rel = os.path.normpath(head)
        own = "/" in head and not os.path.isabs(rel) and not rel.startswith("..") and os.path.isfile(os.path.join(root, rel))
        e, why = _check_entry({"name": name, "point": r["point"], "run": r["command"], "dry_run": f"command -v {shlex.quote(head)}",
                               "inputs": [rel if own else PATH_REL],
                               "why": f"typed by hand after {r['times']} of {r['of']} such moments in {HAND_DAYS} days"}, root)
        if not why:
            names.add(name)
            out.append(dict(r, entry=e))
    return out


def check(root):
    """Run every valid entry's dry_run again (the cache bypassed, the policy guard asked first): [{name, point, ok, exit,
    out}]. An untrusted file runs nothing."""
    text = _text(root)
    res, ask = [], _guarder(root)
    for e in parse(text, root)[0] if text is not None and trusted(root, text) else []:
        v = _verdict(root, e, fresh=True, ask=ask)
        res.append({"name": e["name"], "point": e["point"], "ok": v["exit"] == 0, "exit": v["exit"], "out": v.get("out", "")})
        if v["exit"]:
            _record(root, e["name"], e["name"], e["point"], e["dry_run"], v["exit"], v.get("out", ""), "dry_run")
        else:
            _clear(root, [e["name"]])
    return res


def declared_dirs(path, build=True):
    """The folders (relative, root-anchored or **/name) a repo declares as caches, plus build output when `build`: read
    from `path`'s own profile, else the main worktree's. A short memo, so a lane removal's many files read it once."""
    mkey = (os.path.abspath(path), build)
    hit = _DIRS.get(mkey)
    if hit and time.monotonic() - hit[0] < 3:
        return hit[1]
    root = next((r for r in (path, main_root(path)) if r and _text(r) is not None), None)
    dirs = []
    if root:
        dirs = (resolve(root, "cache_dirs") or []) + (resolve(root, "build_dirs") or [] if build else [])
    _DIRS[mkey] = (time.monotonic(), dirs)
    return dirs


# ---------------------------------------------------------------- drafting

SECRET = re.compile(r"(^|/)(\.env.*|.*\.pem|.*\.key|id_rsa.*|.*secret.*|.*token.*|.*credential.*)$", re.I)
LIST_MAX, LIST_CHARS, HEAD_MAX, HEAD_FILES, HEAD_FILE_BYTES, SKETCH_MAX = 150, 2400, 1500, 8, 20_000, 6000


def _listing(root):
    try:
        p = subprocess.run(core.git_argv(root, "ls-files", "-co", "--exclude-standard", "-z"), capture_output=True,
                           timeout=20)
        names = [n for n in p.stdout.decode("utf-8", "replace").split("\0") if n] if p.returncode == 0 else []
    except (OSError, subprocess.SubprocessError):
        names = []
    if not names:
        for top, dirs, files in os.walk(root):
            dirs[:] = sorted(d for d in dirs if not d.startswith("."))
            names += [os.path.relpath(os.path.join(top, f), root) for f in files]
            if top.count(os.sep) - root.count(os.sep) >= 2 or len(names) > 500:
                dirs[:] = []
    return sorted((n for n in set(names) if n != PATH_REL), key=lambda n: (n.count("/"), n))


def sketch(root):
    """What a model is shown of the repo: its file listing (shallowest first) and the heads of its small top-level text
    files. No language is detected; a secret-looking name is listed, never read."""
    names = _listing(root)
    shown, size = [], 0
    for n in names[:LIST_MAX]:
        size += len(n) + 1
        if size > LIST_CHARS:
            break
        shown.append(n if n.isprintable() else json.dumps(n))
    parts = ["files:"] + shown + ([f"... and {len(names) - len(shown)} more"] if len(names) > len(shown) else [])
    heads = 0
    for n in names:
        if "/" in n or SECRET.search(n) or heads >= HEAD_FILES:
            continue
        try:
            full = os.path.join(root, n)
            if not os.path.isfile(full) or os.path.islink(full) or os.path.getsize(full) > HEAD_FILE_BYTES:
                continue
            with open(full, "rb") as f:
                data = f.read(HEAD_MAX * 4)
            if b"\0" in data:
                continue
            body = data.decode("utf-8")[:HEAD_MAX]
        except (OSError, UnicodeDecodeError):
            continue
        heads += 1
        parts += ["", f"--- {n if n.isprintable() else json.dumps(n)} ---", body.rstrip()]
    return core.redact("\n".join(parts))[:SKETCH_MAX]


def _card(root):
    from sampo import callcards
    return callcards.cards(root)[0].get("automations-draft")


def _failure_text(rec):
    if not rec:
        return ""
    if rec.get("state") == "drafted":
        return ""
    # an entry's own command is not repeated here: it is the file's text, and the file is not the model's to read; a
    # built-in default's command is Sampo's own, so it is
    cmd = f"default command: {rec.get('command')}\n" if rec.get("phase") == "default" else ""
    text = f"{cmd}what failed: its {rec.get('phase', 'run')}\nexit: {rec.get('exit')}\n{rec.get('out') or ''}"
    if rec.get("last"):
        text += "\nyour latest answer for it was refused:\n" + rec["last"]
    return text[:3000]


def _targets(root, point, name, failed_only):
    es, _ = load(root)
    byname = {e["name"]: e for e in es}
    led = failures(root)
    if point or name:
        if not point:
            if name not in byname:
                return [{"error": f"no entry named {name!r}: name its point too (--point)", "name": name, "point": None}]
            point = byname[name]["point"]
        name = name or point
        key = name if name in led else (f"point:{point}" if f"point:{point}" in led and not any(
            e["point"] == point for e in es) else name)
        return [{"name": name, "point": point, "key": key, "explicit": True}]
    if failed_only:
        out = []
        for k, v in led.items():
            if v.get("state") == "queued" and v.get("point") in POINTS:
                out.append({"name": v["name"] or v["point"], "point": v["point"], "key": k})
        return out
    return [{"name": p, "point": p, "key": None} for p, v in POINTS.items()
            if v["consumer"] and not any(e["point"] == p for e in es)]


def _default_ask(card):
    from sampo import callcards

    def ask(prompt):
        return callcards._ask(card, prompt)["text"]
    return ask


def _fail(root, t, text, command, code, out, phase):
    """Count one failed attempt for the key t names: its record, the latest answer, and the third failure gives up."""
    state = {}

    def fn(led):
        key = t.get("key") or t["name"]
        rec = led.get(key)
        if not rec:
            rec = led[key] = {"name": None if key.startswith("point:") else t["name"], "point": t["point"],
                              "command": core.cmd_for_log(command or "(no command)", CMD_MAX),
                              "exit": code, "out": _clip(out),
                              "phase": phase, "attempts": 0, "state": "queued", "reported": False,
                              "at": int(time.time())}
        rec["attempts"] = rec.get("attempts", 0) + 1
        # JSON escapes can split a token in the printed answer. The parser
        # sees the decoded value, so check that too before storing a retry hint.
        try:
            decoded = json.loads(text or "")
        except (TypeError, ValueError, RecursionError):
            decoded = None
        rec["last"] = "[REDACTED]" if core.sensitive_output(decoded) else core.cmd_for_log(text or "", 1500)
        rec["state"] = "given_up" if rec["attempts"] >= ATTEMPTS else "queued"
        state["s"] = rec["state"]
    _update(root, fn)
    return "given_up" if state.get("s") == "given_up" else "failed"


def _draft_one(root, t, ask, reply):
    point, name = t["point"], t["name"]
    res = {"key": t.get("key") or name, "name": name, "point": point}
    if t.get("error") or point not in POINTS:
        return dict(res, status="failed", why=t.get("error") or f"unknown point {point!r}")
    if t.get("explicit"):  # a hand-asked draft starts the count over, even for a key given up on
        _update(root, lambda led: led.get(t["key"]) and led[t["key"]].update(attempts=0, state="queued"))
    es, _ = load(root)
    other = next((e for e in es if e["name"] == name and e["point"] != point), None)
    if other:
        return dict(res, status="failed", why=f"the name {name!r} is another point's entry ({other['point']}): pick a name")
    card = _card(root)
    if card is None:
        return dict(res, status="unavailable", why="the automations-draft card is not installed")
    from sampo import callcards
    rec = failures(root).get(t.get("key") or name)
    inputs = {"point": point, "name": name, "about": POINTS[point]["about"] + (
        f"; it takes {'paths' if POINTS[point]['kind'] == 'paths' else 'a run command'}"),
        "sketch": sketch(root), "failure": _failure_text(rec)}
    prompt, why = callcards._prompt(card, inputs, {})
    if why:
        return dict(res, status="failed", why=why)
    try:
        text = reply if reply is not None else (ask or _default_ask(card))(prompt)
    except Exception as ex:  # nobody to ask (or a model layer that broke): no attempt was made
        return dict(res, status="unavailable", why=core.cmd_for_log(ex, 300) or type(ex).__name__)
    text = text if isinstance(text, str) else json.dumps(text)
    bad, value, _ = callcards._model_step(card, inputs, {}, root, text)
    if bad:
        return dict(res, status=_fail(root, t, text, None, None, "", "draft"), why=core.cmd_for_log(bad["error"], 300))
    e, why = _check_entry(value, root)
    if not why and (e["name"] != name or e["point"] != point):
        why = f"the answer is entry {e['name']!r} for {e['point']}, not {name!r} for {point}"
    if not why:
        why = parse(render_entry(e), root)[1] and parse(render_entry(e), root)[1][0]
    if why:
        return dict(res, status=_fail(root, t, text, None, None, "", "draft"), why=core.cmd_for_log(why, 300))
    # A model's entry is not run here: its commands came from a prompt that carried the repo's own text. It is written
    # untrusted (the policy guard has passed its commands, put) and its dry_run runs only once a person trusts the file.
    try:
        put(root, e)
    except (ValueError, OSError) as ex:
        return dict(res, status=_fail(root, t, text, None, None, "", "draft"), why=core.cmd_for_log(ex, 300))
    _mark_drafted(root, [t.get("key") or name, name, f"point:{point}"], name, point,
                  (rec or {}).get("attempts", 0) + 1)
    return dict(res, status="drafted",
                why="the file is not trusted, so nothing runs from it: review it, then sampo automations trust")


def draft(root, ask=None, reply=None, point=None, name=None, failed_only=False):
    """Fill entries through the automations-draft card: [{key, name, point, status, why}], status drafted, failed,
    given_up, skipped or unavailable. `point`/`name` name one entry; `failed_only` the queued keys alone (none queued: no
    model call); no argument fills every point with a consumer that has no entry. Each answer is validated and its
    commands pass the policy guard before it is written; it is written untrusted and nothing of it runs (its dry_run
    included) until a person trusts the file."""
    out = []
    for t in _targets(root, point, name, failed_only):
        r = _draft_one(root, t, ask, reply)
        out.append(r)
        if r["status"] == "unavailable":
            break  # no model: the rest would say the same
    return out


# ---------------------------------------------------------------- the lines agents and people read

def drafting(root):
    on = (os.environ.get("SAMPO_AUTOMATIONS") or os.environ.get("FOREMAN_AUTOMATIONS") or "").lower() == "draft"
    return on or os.path.isfile(os.path.join(_dir(root), "nudge"))


def nudge(root, on):
    try:
        os.makedirs(_dir(root), exist_ok=True)
        flag = os.path.join(_dir(root), "nudge")
        if on:
            core.write_atomic(flag, "on\n", durable=False)
        elif os.path.isfile(flag):
            os.unlink(flag)
    except OSError:
        pass


def session_line(root):
    """The one SessionStart line, or None: files only, no subprocess."""
    text = _text(root)
    if text is None:
        return "automations: none yet; sampo automations draft fills them from this repo" if drafting(root) else None
    if not trusted(root, text):
        return "automations: .sampo/automations.toml changed since it was trusted, so nothing runs from it; review it, " \
               "then sampo automations trust"[:LINE_MAX]
    es, errors = parse(text, root)
    for e in es:
        if why := changed_scripts(root, e):
            return f"automations: {e['name']} does not run: {why}; review it, then sampo automations trust"[:LINE_MAX]
    n, bad =len(es), sum(1 for v in failures(root).values() if v.get("state") != "drafted")
    line = f"automations: {n} {'entry' if n == 1 else 'entries'}" + (f", {bad} failing" if bad else "") + (
        f", {len(errors)} invalid" if errors else "") + " (sampo automations show)"
    return line[:LINE_MAX]


def coverage():
    """One row per lane-chain assumption: {assumption, point, gap} (gap is None when something consumes the point)."""
    return [{"assumption": v["assumption"], "point": p, "consumer": v["consumer"],
             "gap": None if v["consumer"] else f"{p} has no consumer yet"} for p, v in POINTS.items()]


def render_coverage():
    rows = coverage()
    w = max(len(r["assumption"]) for r in rows)
    lines = ["Each assumption the lane chain makes, the point of .sampo/automations.toml that takes it, and what reads it:"]
    for r in rows:
        lines.append(f"  {r['assumption']:<{w}}  {r['point']:<14} " + (r["consumer"] or f"gap: {r['gap']}"))
    gaps = [r["point"] for r in rows if r["gap"]]
    lines.append(f"{len(gaps)} named gap(s): {', '.join(gaps) or 'none'}; an entry for one is kept but nothing runs it yet.")
    return "\n".join(lines)


# ---------------------------------------------------------------- the verb

def _root(cwd=None):
    d = os.path.abspath(cwd or os.getcwd())
    while True:
        if os.path.exists(os.path.join(d, ".git")):
            return d
        if os.path.dirname(d) == d:
            return None
        d = os.path.dirname(d)


def _state_word(root, e, led):
    f = led.get(e["name"])
    if f and f.get("state") == "drafted":
        return "drafted, not run yet"
    if why := changed_scripts(root, e):
        return f"does not run: {why}"
    return "-" if not f else f"failing (exit {f.get('exit')}{', given up' if f.get('state') == 'given_up' else ''})"


def cmd_automations(args):
    from sampo import cli
    action = getattr(args, "action", None) or "show"
    target = getattr(args, "target", None)
    root = _root()
    if root is None:
        raise cli.UsageError("sampo automations works in a git repo: this folder is in none")
    text = _text(root)
    es, errors = ([], []) if text is None else parse(text, root)
    led = failures(root)
    if action == "show":
        if getattr(args, "coverage", False):
            cli.out(args, {"coverage": coverage()}, render_coverage())
            return 0
        if text is None:
            cli.out(args, {"file": None, "entries": []}, f"no {PATH_REL}: sampo automations draft fills one from this repo")
            return 0
        if target:  # T-13976: one entry, as the file has it
            block = entry_text(text, target)
            if block is None:
                raise cli.UsageError(f"no entry named {_esc(target)!r} in {PATH_REL}")
            cli.out(args, {"name": target, "text": block}, _show(block.rstrip("\n")))
            return 0
        ok, ran, waits = trusted(root, text), tallies(root), queue(root)
        lines = [f"{PATH_REL}: {len(es)} entr{'y' if len(es) == 1 else 'ies'}" + ("" if ok else
                 " (not trusted: nothing runs from it; review it, then sampo automations trust)")]
        lines += [f"  {e['name']:<20} {e['point']:<14} {_state_word(root, e, led)}{_saved(e, ran)}" for e in es]
        lines += [f"  invalid: {_esc(x)}" for x in errors]
        lines += [f"  gave up: {ln}" for ln in report(root)]
        lines += [f"  waiting for a new draft: {_esc(core.joinmore(waits, 5))} (sampo automations draft --failed)"] if waits else []
        cli.out(args, {"file": PATH_REL, "trusted": ok, "entries": [dict(e, state=_state_word(root, e, led)) for e in es],
                       "errors": errors, "failures": led, "queue": waits, "runs": ran}, "\n".join(lines))
        return 0
    if action == "propose":  # T-5476: a hand step seen again and again after the same event; a person or the lead sets it
        p = core.find_project(root)
        got = proposals(p, root) if p else []
        made = []
        if getattr(args, "capture", False):
            from sampo import eco
            for r in got:
                task, new = eco.capture_once(p, f"Automate a hand step: `{r['command']}` was typed after {r['times']} of {r['of']} "
                                             f"{r['point']} moments; sampo automations propose prints the entry to set",
                                             "FEATURE", "automations", key=f"automations:{r['point']}:{r['command']}")
                made += [task.id] if new and task else []
        cli.out(args, {"proposals": got, "captured": made}, "\n\n".join(
            [f"{len(got)} step(s) you repeat by hand after the same event (last {HAND_DAYS} days). To add one: sampo automations set, "
             "with its block on stdin." + (f" Captured {', '.join(made)}." if made else "")] + [render_entry(r["entry"]).rstrip("\n") for r in got])
            if got else f"No step was typed after the same event {HAND_MIN} times or more in {HAND_DAYS} days.")
        return 0
    if action == "trust":
        why = _agent_refusal(root)
        if why:
            raise cli.UsageError(f"sampo automations trust is not an agent's (not a builder's, a workflow's or a model's): "
                                 f"it is the user's, typed in their own terminal outside any agent session ({why}). Sampo "
                                 f"would run this file's commands as the user")
        if text is None:
            raise cli.UsageError(f"no {PATH_REL} to trust")
        lines, pins = [], _pins(root, es)
        for e in es:  # every command Sampo can run for an entry, the dry_run too: it runs before the entry does
            lines.append(f"  {e['name']} ({e['point']})")
            if e.get("run"):
                lines.append(f"    run:     {_esc(e['run'])}")
            lines.append(f"    dry_run: {_esc(e['dry_run'])}")
            if e["point"] in PINNED_POINTS:
                got = pins[_pin_key(e)]
                lines.append("    runs by itself. " + (
                    "Which scripts its command runs can't be told ($, `, {, << or a pipe into an interpreter), so it will not run" if got is None else
                    f"Your trust covers {_esc(', '.join(sorted(got)))} as now, not what they call: a change there stops it" if got else
                    "It names no script file"))
        print(f"{PATH_REL} would run these as you:\n" + "\n".join(lines) + f"\n\nthe file, exactly as it will be trusted "
              f"(a hash of this text):\n{_show(text)}\n", file=sys.stderr)
        said = _confirm(f"type {CONFIRM_WORD!r} to trust this file as it is: ")
        if said != CONFIRM_WORD:
            raise cli.UsageError(f"not trusted: the word {CONFIRM_WORD!r} was not typed at the terminal")
        try:
            trust(root, text, pins)  # the text and scripts shown, not a fresh read: a change after the prompt is refused
        except ValueError as ex:
            raise cli.UsageError(str(ex))
        # T-13863: a trust record in a moved state runs nothing here, so the words say so instead of "may run now"
        note = core.consent_note()
        cli.out(args, {"trusted": trusted(root, text)},
                note or f"trusted: {len(es)} entr{'y' if len(es) == 1 else 'ies'} may run now")
        return 0
    if action == "nudge":
        if target not in ("on", "off"):
            raise cli.UsageError("sampo automations nudge on|off")
        nudge(root, target == "on")
        cli.out(args, {"nudge": target}, f"the session line {'will' if target == 'on' else 'will not'} offer to draft")
        return 0
    if action in ("export", "import"):  # T-10682: the one portable file, to or from a path the person names
        if not target:
            raise cli.UsageError(f"sampo automations {action} FILE")
        try:
            res = export_profile(root, target) if action == "export" else import_profile(root, target)
        except (ValueError, OSError) as ex:
            raise cli.UsageError(str(ex))
        tail = "" if action == "export" else ": untrusted until a person runs sampo automations trust"
        cli.out(args, {action: target, **res}, f"{action}ed {res['entries']} entries, {res['maps']} map rules, "
                f"{res['workflows']} workflows {'to' if action == 'export' else 'from'} {_esc(target)}{tail}")
        return 0
    if action == "approve":  # T-10682: a person approves the step a workflow's run is held at; the next flow run passes it
        if not target:
            raise cli.UsageError("sampo automations approve NAME")
        why = _agent_refusal(root)
        if why:
            raise cli.UsageError(f"sampo automations approve is not an agent's (not a builder's, a workflow's or a model's): the step "
                                 f"waits for a person, who approves it in their own terminal outside any agent's session ({why})")
        step, rest = _held_step(root, target)
        if step:  # shown before the yes, and typed as `trust` is
            print(f"workflow {_esc(target)} waits at: {_esc(step)}\nthen it runs:\n" + ("\n".join(f"  {_esc(r)}" for r in rest) or "  nothing more")
                  + "\nThe yes covers these commands as they are written here, not the files they name.", file=sys.stderr)
            if _confirm(f"type {APPROVE_WORD!r} to let it go on once: ") != APPROVE_WORD:
                raise cli.UsageError(f"not approved: the word {APPROVE_WORD!r} was not typed at the terminal")
        res = approve_workflow(root, target, step=step)
        cli.out(args, {"approval": res}, f"workflow {_esc(target)}: {res['status']}"
                + (f" ({_esc(res['why'])})" if res.get("why") else ""))
        return 0 if res["status"] == "approved" else 1
    if action == "flow":  # T-10682: a workflow's steps, through usable() and the guard; an approval holds the run
        if not target:
            raise cli.UsageError("sampo automations flow NAME")
        res = run_workflow(root, target)
        cli.out(args, {"workflow": res}, f"workflow {_esc(target)}: {res['status']}"
                + (f" ({_esc(res['why'])})" if res.get("why") else ""))
        return 1 if res["status"] == "failed" else 0
    if action == "redraft":  # T-10682: a manifest change queues a re-draft; the proposed diff is written, not applied
        both = redraft(root)
        chk, res = both["check"], both["propose"]
        cli.out(args, {"check": chk, "propose": res}, f"redraft: {chk['status']}, proposal: {res['status']}"
                + (f"\n{res['diff']}" if res.get("diff") else ""))
        return 1 if res["status"] in ("failed", "unavailable") else 0
    if action in ("check", "run") and text is not None and not trusted(root, text):
        raise cli.UsageError(f"{PATH_REL} is not trusted, so nothing runs from it: review it, then sampo automations trust")
    if action == "check":
        res = check(root)
        cli.out(args, {"results": res}, "\n".join(
            f"{'ok  ' if r['ok'] else 'FAIL'} {r['name']} ({r['point']})" + ("" if r["ok"] else f" exit {r['exit']}: "
            f"{_esc((r['out'].splitlines() or [''])[0])}") for r in res) or "no entries")
        return 0 if all(r["ok"] for r in res) else 1
    if action == "run":
        if target not in POINTS:
            raise cli.UsageError(f"sampo automations run POINT: one of {', '.join(POINTS)}")
        res = run_point(root, target, root)
        cli.out(args, {"results": res}, "\n".join(
            _show(f"{'ok  ' if r['ok'] else 'FAIL'} {r['name']}: {r['command']}\n{r['out']}").rstrip() for r in res) or
            f"no entry for {target} (the built-in default stands)")
        return 0 if all(r["ok"] for r in res) else 1
    if action == "draft" and getattr(args, "profile", False):  # T-10682: the map and workflow tables, one answer
        res = draft_profile(root)
        cli.out(args, {"result": res}, f"{res['status']}: {res['map']} map rules, {res['workflow']} workflows"
                + (f" ({_esc(res['why'])})" if res.get("why") else ""))
        return 0 if res["status"] == "drafted" else 1
    if action == "draft":
        res = draft(root, point=getattr(args, "point", None), name=getattr(args, "entry", None),
                    failed_only=getattr(args, "failed", False))
        cli.out(args, {"results": res}, "\n".join(
            f"{r['status']:<11} {r['name']} ({r['point']})" + (f": {_esc(r['why'])}" if r.get("why") else "") for r in res) or
            "nothing to draft")
        return 1 if any(r["status"] in ("failed", "given_up") for r in res) else 0
    if action == "set":
        src = getattr(args, "file", None)
        try:
            body = open(src, encoding="utf-8").read() if src else sys.stdin.read()
        except (OSError, ValueError) as ex:
            raise cli.UsageError(f"cannot read the entry: {ex}")
        new, errs = parse(body, root)
        if errs or len(new) != 1:
            raise cli.UsageError("; ".join(errs) or f"give exactly one [[entry]] (this has {len(new)})")
        e = new[0]
        if target and target != e["name"]:
            raise cli.UsageError(f"the entry is named {e['name']!r}, not {target!r}")
        ask = _guarder(root)
        for cmd in (e.get("run"), e["dry_run"]):
            refusal = cmd and ask(cmd)
            if refusal:
                raise cli.UsageError(f"entry {e['name']!r} is not written: {refusal}")
        code, out = _exec(root, e["dry_run"], e["timeout"])
        if code:
            raise cli.UsageError(f"entry {e['name']!r}: its dry_run exited {code}, so it is not written: {_esc(_clip(out)[:300])}")
        try:
            put(root, e, keep_trust=not _is_builder(root))  # only a person's terminal keeps a trusted file trusted
        except ValueError as ex:
            raise cli.UsageError(str(ex))
        _remember_pass(root, e)
        cli.out(args, {"set": e["name"]}, f"entry {e['name']} ({e['point']}) written")
        return 0
    raise cli.UsageError("sampo automations show [--coverage] | check | run POINT | draft [--entry NAME|--point P|--failed] "
                         "| set [NAME] [--file F] | trust | nudge on|off")


# ---------------------------------------------------------------- T-10682: the one portable file
#
# The file grows three tables beside [[entry]]: [[map]] (a glob of changed files to the tests or the command that cover
# them), [[workflow]] (named steps: an entry run through usable(), or an approval held for a person) and layers (the
# organization's, the machine's, the repo's and a task's file, a later one's name replacing an earlier one). Each file is
# trusted on its own text: the repo's by `trust`, the others by `trust_layer`, so an untrusted file adds nothing and
# overrides nothing. `export_profile` and `import_profile` carry the repo's file to another repo; an import is untrusted.
# `redraft_check` queues a re-draft when a top-level manifest changes, and `propose` writes the proposed diff without
# applying it. `draft_profile` drafts the map and workflow tables from one model answer, written untrusted.


def _tv(v):
    """A TOML value for a table's field: text, a number, a bool, a list, or an inline table ({entry = "lint"})."""
    if isinstance(v, dict):
        return "{" + ", ".join(f"{k} = {_tv(x)}" for k, x in v.items()) + "}"
    if isinstance(v, (list, tuple)):
        return "[" + ", ".join(_tv(x) for x in v) + "]"
    return _v(v)


def render_table(name, raw):
    """The `[[name]]` block for a raw map rule or workflow, its keys in the order given."""
    return "\n".join([f"[[{name}]]"] + [f"{k} = {_tv(v)}" for k, v in raw.items()]) + "\n\n"


def _check_map(raw, root):
    """(rule, None) for a raw [[map]] table, else (None, why): a glob of changed files inside the repo, the test paths
    that cover them (a {stem} is the changed file's name), or a run command holding {tests} (it passes the policy guard),
    and an optional why."""
    if not isinstance(raw, dict):
        return None, "a map rule is not a table"
    glob_ = raw.get("glob")
    label = f"map rule {glob_!r}" if isinstance(glob_, str) else "a map rule with no glob"

    def bad(msg):
        return None, f"{label}: {msg}"
    extra = sorted(k for k in raw if k not in MAP_KEYS)
    if extra:
        return bad(f"unknown key {extra[0]!r} (the map rule has {', '.join(MAP_KEYS)})")
    if not isinstance(glob_, str) or not glob_.strip() or len(glob_) > 200 or "\0" in glob_ or _ctl(glob_):
        return bad("glob must be a file pattern of 1 to 200 characters, on one line")
    norm, why = _inside(glob_, root)
    if why:
        return bad(f"glob {why}")
    tests = raw.get("tests", [])
    if not isinstance(tests, list) or len(tests) > MAP_TESTS or not all(isinstance(t, str) for t in tests):
        return bad(f"tests must be a list of up to {MAP_TESTS} test paths")
    for t in tests:
        if not t.strip() or _ctl(t):
            return bad(f"test {t!r} is empty or holds a control character")
        _, why = _inside(t.replace("{stem}", "x"), root)
        if why:
            return bad(f"test {t!r} {why}")
    run = raw.get("run")
    if run is not None:
        if not isinstance(run, str) or not run.strip() or len(run) > CMD_MAX or "\0" in run or _ctl(run):
            return bad(f"run must be a command of 1 to {CMD_MAX} characters, on one line")
        if "{tests}" not in run:
            return bad("run must hold {tests}, where the matched tests go")
        refusal = _guarder(root)(run.replace("{tests}", "x")) if root is not None else None
        if refusal:
            return bad(f"run is refused by the policy guard: {str(refusal)[:200]}")
    if not tests and run is None:
        return bad("give tests, a run, or both")
    why_ = raw.get("why", "")
    if not isinstance(why_, str) or len(why_) > 300:
        return bad("why must be text of at most 300 characters")
    rule = {"glob": norm, "tests": list(tests)}
    if run is not None:
        rule["run"] = run
    if why_:
        rule["why"] = why_
    return rule, None


def _check_workflow(raw):
    """(workflow, None) for a raw [[workflow]] table, else (None, why): a name and 1 to 40 steps, each {entry = "NAME"}
    (an entry of the layers, run through usable()) or {approval = "WHY"} (held for a person)."""
    if not isinstance(raw, dict):
        return None, "a workflow is not a table"
    name = raw.get("name")
    label = f"workflow {name!r}" if isinstance(name, str) else "a workflow with no name"

    def bad(msg):
        return None, f"{label}: {msg}"
    extra = sorted(k for k in raw if k not in WORKFLOW_KEYS)
    if extra:
        return bad(f"unknown key {extra[0]!r} (the workflow has {', '.join(WORKFLOW_KEYS)})")
    if not isinstance(name, str) or not NAME_RE.fullmatch(name):
        return bad("name must be 1 to 40 letters, digits, '.', '_' or '-'")
    steps = raw.get("steps")
    if not isinstance(steps, list) or not 1 <= len(steps) <= STEP_MAX:
        return bad(f"steps must be a list of 1 to {STEP_MAX} steps")
    out = []
    for s in steps:
        if not isinstance(s, dict) or len(s) != 1 or set(s) - {"entry", "approval"}:
            return bad('each step is {entry = "NAME"} or {approval = "WHY"}')
        kind, v = next(iter(s.items()))
        if not isinstance(v, str) or not v.strip() or _ctl(v) or len(v) > 300:
            return bad(f"{kind} must be text of 1 to 300 characters, on one line")
        if kind == "entry" and not NAME_RE.fullmatch(v):
            return bad(f"entry step {v!r} is not an entry name")
        out.append({kind: v})
    why_ = raw.get("why", "")
    if not isinstance(why_, str) or len(why_) > 300:
        return bad("why must be text of at most 300 characters")
    wf = {"name": name, "steps": out}
    if why_:
        wf["why"] = why_
    return wf, None


def config_dir():
    """Where the organization's and the machine's files live: SAMPO_CONFIG_DIR, else ~/.config/sampo."""
    return core.env_get("SAMPO_CONFIG_DIR") or os.path.join(os.path.expanduser("~"), ".config", "sampo")


def layer_files(root, task=None):
    """[(layer, path)], lowest first: the organization's and the machine's files, the repo's own file, and a task's file
    in the repo's state folder when a task id is named (the file need not exist). A task id that is not a plain name
    names no task file (no layer, no error: a run never stops for it)."""
    out = [("organization", os.path.join(config_dir(), "organization.toml")),
           ("machine", os.path.join(config_dir(), "automations.toml")),
           ("project", os.path.join(root, PATH_REL))]
    if task is not None and NAME_RE.fullmatch(str(task)):
        out.append(("task", os.path.join(_dir(root), f"task-{task}.toml")))
    return out


def _file_text(path):
    try:
        with open(path, encoding="utf-8") as f:
            return f.read()
    except (OSError, ValueError):
        return None


def _layer_hash(path, text):
    return _hash(path + "\0" + text)


def layer_trusted(root, path, text):
    """True when this exact text of this file was stamped by trust_layer (never under a consent override)."""
    if core.consent_overridden():
        return False
    return _layer_hash(path, text) in _read(root, "layer-trust.json", [])


def trust_layer(root, path, text):
    """Stamp one organization, machine or task file's exact text. The file must still read as `text` (a change after the
    prompt is refused, as trust refuses it); the stamp covers the path too, so the same bytes elsewhere are not trusted."""
    with _locked(root):
        if _file_text(path) != text:
            raise ValueError(f"{path} changed after it was shown, so it is not trusted: review it again")
        hs = [h for h in _read(root, "layer-trust.json", []) if h != _layer_hash(path, text)]
        _write(root, "layer-trust.json", (hs + [_layer_hash(path, text)])[-TRUST_KEEP:])
        _pin_unlocked(root, _pins(root, parse_profile(text, root)["entries"]))
    return True


def effective(root, task=None):
    """(entries, maps, workflows) of every trusted layer merged lowest first: a later layer's entry or workflow of the same
    name replaces an earlier one, and a map rule of the same glob too. The repo's file is trusted as it always was
    (`trusted`); the other layers by trust_layer, so an untrusted file adds nothing and overrides nothing."""
    ents, flows, layer_maps = {}, {}, []
    for layer, path in layer_files(root, task):
        text = _file_text(path)
        if text is None:
            continue
        if not (trusted(root, text) if layer == "project" else layer_trusted(root, path, text)):
            continue
        p = parse_profile(text, root)
        for e in p["entries"]:
            ents[e["name"]] = e
        layer_maps.append(p["maps"])
        for w in p["workflows"]:
            flows[w["name"]] = w
    # the maps in match order: the latest layer's rules first (a project rule narrows an organization's broad one), each
    # layer's in file order, a glob once (the latest layer's rule for it)
    maps, seen = [], set()
    for rules in reversed(layer_maps):
        for m in rules:
            if m["glob"] not in seen:
                seen.add(m["glob"])
                maps.append(m)
    return list(ents.values()), maps, list(flows.values())


def _matching_rule(maps, f):
    return next((m for m in maps if fnmatch.fnmatchcase(f, m["glob"])), None)


def map_tests(root, changed, task=None):
    """(tests, covered) for the changed files, read before any import graph: the first trusted [[map]] rule whose glob
    matches a file names its tests (a {stem} is the file's name without its extension), and only the tests that exist in
    the repo count. covered is the changed files whose tests the map found: the graph need not read those."""
    maps = effective(root, task)[1]
    tests, covered = set(), set()
    real = os.path.realpath(root)
    for f in changed:
        rule = _matching_rule(maps, f)
        if rule is None or not rule["tests"]:
            continue
        stem = os.path.splitext(os.path.basename(f))[0]
        found = {os.path.normpath(t.replace("{stem}", stem)) for t in rule["tests"]}
        # a test path that exists and whose real file stays inside the repo (a symlink out of it is no test of the repo)
        found = {t for t in found if not t.startswith("-") and os.path.isfile(os.path.join(root, t))
                 and os.path.realpath(os.path.join(root, t)).startswith(real + os.sep)}
        if found:
            tests |= found
            covered.add(f)
    return sorted(tests), covered


def map_commands(root, changed, task=None):
    """The `run` templates (each holding {tests}) of the trusted [[map]] rules matching the changed files, once each in
    file order: the affected command the run uses for those files."""
    maps = effective(root, task)[1]
    out = []
    for f in changed:
        rule = _matching_rule(maps, f)
        if rule and rule.get("run") and rule["run"] not in out:
            out.append(rule["run"])
    return out


WORKFLOWS = "workflows.json"  # T-10682: per workflow, the step a run is held at ({held: i}) or the one a person approved ({approved: i});
# GR-1: of: a hash of the steps and their entries' commands as they were then, so a yes passes only what it was given for


def _workflow_state(root, name, value):
    """Set one workflow's record to value, or clear it when value is None, under the repo's lock."""
    with _locked(root):
        rec = _read(root, WORKFLOWS, {})
        if value is None:
            rec.pop(name, None)
        else:
            rec[name] = value
        _write(root, WORKFLOWS, rec)


def _flow_mark(flow, by):
    """A hash of a workflow's steps and of the entries they run."""
    ran = [by.get(st.get("entry")) for st in flow["steps"]]
    return hashlib.sha256(json.dumps([flow["steps"], ran], sort_keys=True, default=str).encode()).hexdigest()


def _held_step(root, name):
    """(the question the held run waits at, [what runs after it, up to the next question]) as the trusted file has them now,
    or (None, []) when no run is held or the workflow changed since."""
    ents, _, flows = effective(root)
    flow, by = next((w for w in flows if w["name"] == name), None), {e["name"]: e for e in ents}
    rec = _read(root, WORKFLOWS, {}).get(name) or {}
    if flow is None or rec.get("held") is None or rec.get("of") != _flow_mark(flow, by):
        return None, []
    rest = []
    for st in flow["steps"][rec["held"] + 1:]:
        if "approval" in st:
            rest.append(f"and waits again at: {st['approval']}")
            break
        rest.append(f"{st['entry']}: {(by.get(st['entry']) or {}).get('run') or '(no command)'}")
    return flow["steps"][rec["held"]]["approval"], rest


def approve_workflow(root, name, step=None):
    """T-10682: a person approves the approval step a run of the workflow is held at; the next run passes that step once.
    step: the question the person was shown; another one there now is not approved. {name, status: approved | nothing, step}."""
    rec = _read(root, WORKFLOWS, {}).get(name) or {}
    held = rec.get("held")
    if held is None:
        return {"name": name, "status": "nothing", "step": None, "why": "no run of this workflow is held at an approval"}
    if _held_step(root, name)[0] is None or step not in (None, _held_step(root, name)[0]):
        return {"name": name, "status": "nothing", "step": held, "why": "the workflow changed since that run: run it again, then approve"}
    _workflow_state(root, name, {"approved": held, "of": rec.get("of")})
    return {"name": name, "status": "approved", "step": held}


def run_workflow(root, name, cwd=None, task=None):
    """Run the named workflow's steps in order. An {entry} step runs that entry through usable() (its dry_run passed, its
    layer trusted, its command through the policy guard); an {approval} step stops the run and is held for a person.
    {name, status, steps, why}: done, held, or failed (a step was unknown, unusable or failed: the rest do not run)."""
    ents, _, flows = effective(root, task)
    flow = next((w for w in flows if w["name"] == name), None)
    if flow is None:
        return {"name": name, "status": "failed", "steps": [], "why": f"no workflow named {name!r} in the trusted layers"}
    by, ask, cwd, steps = {e["name"]: e for e in ents}, _guarder(root), cwd or root, []
    for i, st in enumerate(flow["steps"]):
        if "approval" in st:
            rec, mark = _read(root, WORKFLOWS, {}).get(name) or {}, _flow_mark(flow, by)
            if rec.get("approved") == i and rec.get("of") == mark:  # a person approved this step: it is used up
                _workflow_state(root, name, None)
                steps.append({"step": "approval", "status": "approved", "why": st["approval"]})
                continue
            _workflow_state(root, name, {"held": i, "of": mark})  # where the run waits, so `approve` knows which step it passes
            steps.append({"step": "approval", "status": "held", "why": st["approval"]})
            return {"name": name, "status": "held", "steps": steps, "why": st["approval"]}
        ename, e = st["entry"], by.get(st["entry"])
        if e is None:
            steps.append({"step": ename, "status": "failed", "why": "no such entry in the trusted layers"})
            return {"name": name, "status": "failed", "steps": steps, "why": f"entry {ename!r} is not there"}
        # the object usable() checked (its dry_run passed, the guard let its command run) is the one that runs
        ok = next((u for u in usable(root, e["point"], ask) if u["name"] == ename), None)
        if ok is None:
            why = "not usable: its dry_run failed, its layer is not trusted, or the policy guard refused it"
            steps.append({"step": ename, "status": "failed", "why": why})
            return {"name": name, "status": "failed", "steps": steps, "why": why}
        if "run" not in ok:
            steps.append({"step": ename, "status": "skipped", "why": "a folder point runs nothing"})
            continue
        code, out = _exec(cwd, ok["run"], ok["timeout"])
        note_run(root, ok["point"], ok["run"], code, out, name=ename)
        steps.append({"step": ename, "status": "done" if code == 0 else "failed", "exit": code, "out": _clip(out)})
        if code:
            return {"name": name, "status": "failed", "steps": steps, "why": f"entry {ename!r} exited {code}"}
    return {"name": name, "status": "done", "steps": steps}


def export_profile(root, dest):
    """Write the repo's file to `dest`, a new file the person named: the same bytes put and trust work on. ValueError when
    there is no file, the file has errors, or dest exists (export never overwrites)."""
    text = _text(root)
    if text is None:
        raise ValueError(f"no {PATH_REL} to export")
    p = parse_profile(text, root)
    if p["errors"]:
        raise ValueError("the file has errors, so it is not exported: " + core.fit(core.joinmore(p["errors"], 5, "; "), 300))
    # EDGES3: the folder is opened step by step through no link, and the file made in it: a link put in the way after the path
    # was judged (cli.guard_named_writes, which hands over where the links led then) is an error, never followed
    parts = os.path.abspath(dest).split(os.sep)[1:]
    folder = os.open(os.sep, os.O_RDONLY | os.O_DIRECTORY)
    try:
        for part in parts[:-1]:
            with contextlib.suppress(FileExistsError):
                os.mkdir(part, dir_fd=folder)
            below = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=folder)
            os.close(folder)
            folder = below
        try:
            os.stat(parts[-1], dir_fd=folder, follow_symlinks=False)
            raise ValueError(f"{dest} exists: export writes a new file only")
        except FileNotFoundError:
            core.write_atomic(parts[-1], text, durable=False, dirfd=folder)
    finally:
        os.close(folder)
    return {"entries": len(p["entries"]), "maps": len(p["maps"]), "workflows": len(p["workflows"])}


def import_profile(root, src):
    """Write the file at `src` as this repo's .sampo/automations.toml, into a repo with none. It is validated as a file is
    (errors refuse it and nothing is written), and each entry's commands pass the policy guard. It is written untrusted:
    nothing in it runs until a person trusts it; trust is never carried in from the file."""
    if _text(root) is not None:
        raise ValueError(f"{PATH_REL} exists: import writes only into a repo with none")
    try:
        with open(src, encoding="utf-8") as f:
            text = f.read((1 << 20) + 1)
    except (OSError, ValueError) as ex:
        raise ValueError(f"cannot read {src}: {ex}")
    if len(text) > 1 << 20:  # T-15056: a cut file could still parse, and would be imported without its last entries
        raise ValueError(f"{src} is over {1 << 20:,} characters: nothing is imported")
    p = parse_profile(text, root)
    if p["errors"]:
        raise ValueError("the file has errors, so nothing is imported: " + core.fit(core.joinmore(p["errors"], 5, "; "), 300))
    ask = _guarder(root)
    for e in p["entries"]:
        for cmd in (e.get("run"), e["dry_run"]):
            refusal = cmd and ask(cmd)
            if refusal:
                raise ValueError(f"entry {e['name']!r}: {refusal}")
    with _locked(root):
        core.write_atomic(os.path.join(root, PATH_REL), text, durable=False)
    _DIRS.clear()
    return {"entries": len(p["entries"]), "maps": len(p["maps"]), "workflows": len(p["workflows"])}


def _heads_digest(root):
    """sha256 over the names and heads of the repo's top-level small text files (the sketch's own choice of files): it
    changes when a top-level manifest changes, and only then."""
    h = hashlib.sha256()
    for n in _listing(root):
        if "/" in n or SECRET.search(n):
            continue
        full = os.path.join(root, n)
        try:
            if not os.path.isfile(full) or os.path.islink(full) or os.path.getsize(full) > HEAD_FILE_BYTES:
                continue
            with open(full, "rb") as f:
                body = f.read()
        except OSError:
            continue
        h.update(f"\0{n}\0".encode("utf-8", "replace") + body)
    return h.hexdigest()


def redraft_check(root):
    """Queue a re-draft when the top-level manifests changed since the last check: the queued keys are the repo's entries
    (a manifest change can make any of them wrong). The first check only records the digest. Writes the state folder
    only, never the repo. {status: baseline | unchanged | queued, keys}."""
    now = _heads_digest(root)
    seen = _read(root, "sketch.json", {})
    if seen.get("digest") is None:
        with _locked(root):
            _write(root, "sketch.json", {"digest": now})
        return {"status": "baseline", "keys": []}
    if seen["digest"] == now:
        return {"status": "unchanged", "keys": []}
    keys = [e["name"] for e in load(root)[0]]
    with _locked(root):
        _write(root, "sketch.json", {"digest": now})
        _write(root, "redraft.json", {"keys": keys, "digest": now})
    return {"status": "queued", "keys": keys}


def redraft(root, reply=None):
    """T-10682: check the manifests, then propose for the queued keys. propose runs whenever a queue holds keys, so a
    proposal that failed (no model up) is drafted again by the next run instead of being read as already checked."""
    chk = redraft_check(root)
    return {"check": chk, "propose": propose(root, reply=reply)}


def propose(root, ask=None, reply=None):
    """Draft each queued entry again through the automations-draft card and write the proposed diff to the state folder
    (proposal.json). The repo's file is never written: a person applies the change after a review. {status: proposed |
    nothing | unavailable | failed, keys, diff, why}."""
    queued = _read(root, "redraft.json", {}).get("keys") or []
    if not queued:
        return {"status": "nothing", "keys": [], "diff": ""}
    card = _card(root)
    if card is None:
        return {"status": "unavailable", "keys": [], "diff": "", "why": "the automations-draft card is not installed"}
    from sampo import callcards
    text = _text(root) or ""
    now, by, done = text, {e["name"]: e for e in load(root)[0]}, []
    for name in queued:
        cur = by.get(name)
        if cur is None:
            continue
        kind = "paths" if POINTS[cur["point"]]["kind"] == "paths" else "a run command"
        inputs = {"point": cur["point"], "name": name, "about": POINTS[cur["point"]]["about"] + f"; it takes {kind}",
                  "sketch": sketch(root), "failure": ""}
        prompt, why = callcards._prompt(card, inputs, {})
        if why:
            return {"status": "failed", "keys": done, "diff": "", "why": why}
        try:
            answer = reply if reply is not None else (ask or _default_ask(card))(prompt)
        except Exception as ex:
            return {"status": "unavailable", "keys": done, "diff": "", "why": str(ex)[:300] or type(ex).__name__}
        answer = answer if isinstance(answer, str) else json.dumps(answer)
        bad, value, _ = callcards._model_step(card, inputs, {}, root, answer)
        if bad:
            return {"status": "failed", "keys": done, "diff": "", "why": bad["error"][:300]}
        e, why = _check_entry(value, root)
        if not why and (e["name"] != name or e["point"] != cur["point"]):
            why = f"the answer is entry {e['name']!r} for {e['point']}, not {name!r} for {cur['point']}"
        if why:
            return {"status": "failed", "keys": done, "diff": "", "why": str(why)[:300]}
        now = _with_block(now, e)
        done.append(name)
    diff = "".join(difflib.unified_diff(text.splitlines(True), now.splitlines(True),
                                        f"a/{PATH_REL}", f"b/{PATH_REL}"))
    with _locked(root):
        _write(root, "proposal.json", {"diff": diff, "keys": done})
        _write(root, "redraft.json", {})  # the queue is taken: a second call asks nothing
    return {"status": "proposed", "keys": done, "diff": diff}


PROFILE_ABOUT = ("the repo's custom mappings: [[map]] rules (a glob of changed files to the test paths, {stem} for the "
                 "file's name, or a run command holding {tests}) and [[workflow]] tables (named steps: {entry = \"NAME\"} for "
                 "an entry of the file, {approval = \"WHY\"} held for a person)")


def _json_object(text):
    """The first JSON object in a model's answer (a fenced block is fine), or None."""
    start, end = text.find("{"), text.rfind("}")
    if start < 0 or end <= start:
        return None
    try:
        v = json.loads(text[start:end + 1])
    except ValueError:
        return None
    return v if isinstance(v, dict) else None


def draft_profile(root, ask=None, reply=None):
    """Draft the repo's [[map]] rules and [[workflow]] tables in one answer from the automations-draft card, shaped
    {"map": [...], "workflow": [...]}. The tables are appended to the file, each validated as a file's are; errors refuse
    the whole answer and nothing is written. The file is written untrusted: nothing runs until a person trusts it.
    {status, why, map, workflow} (map and workflow: the counts written)."""
    def res(status, why="", maps=0, flows=0):
        return {"status": status, "why": why, "map": maps, "workflow": flows}
    card = _card(root)
    if card is None:
        return res("unavailable", "the automations-draft card is not installed")
    from sampo import callcards
    inputs = {"point": PROFILE_POINT, "name": "profile", "about": PROFILE_ABOUT, "sketch": sketch(root), "failure": ""}
    prompt, why = callcards._prompt(card, inputs, {})
    if why:
        return res("failed", why)
    try:
        answer = reply if reply is not None else (ask or _default_ask(card))(prompt)
    except Exception as ex:
        return res("unavailable", str(ex)[:300] or type(ex).__name__)
    value = _json_object(answer if isinstance(answer, str) else json.dumps(answer))
    shape = 'the answer is one JSON object with "map" and "workflow" lists of tables'
    if value is None or set(value) - {"map", "workflow"}:
        return res("failed", shape)
    maps, flows = value.get("map", []), value.get("workflow", [])
    if not isinstance(maps, list) or not isinstance(flows, list) or not all(isinstance(x, dict) for x in maps + flows):
        return res("failed", shape)
    if not maps and not flows:
        return res("failed", "the answer holds no map rule and no workflow")
    old = _text(root)
    head = old if old is not None else "# Sampo automations: see `sampo automations show --coverage`; each entry has a dry_run.\n"
    tables = "".join(render_table("map", m) for m in maps) + "".join(render_table("workflow", w) for w in flows)
    new = head.rstrip("\n") + "\n\n" + tables
    before, after = parse_profile(old or "", root), parse_profile(new, root)
    fresh = [x for x in after["errors"] if x not in before["errors"]]
    if fresh:
        return res("failed", core.fit(core.joinmore(fresh, 5, "; "), 300))
    with _locked(root):
        core.write_atomic(os.path.join(root, PATH_REL), new, durable=False)
    _DIRS.clear()
    return res("drafted", "the file is not trusted, so nothing runs from it: review it, then sampo automations trust",
               len(after["maps"]) - len(before["maps"]), len(after["workflows"]) - len(before["workflows"]))
