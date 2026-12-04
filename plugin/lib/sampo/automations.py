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

The one subprocess seam is `_exec` (tests spy on it). State: `<state>/automations/<repo key>/` (verdicts.json,
failures.json, trust.json, nudge); all writes are best effort, a lock with a short wait, never nested."""
import contextlib
import glob
import hashlib
import json
import os
import re
import signal
import string
import subprocess
import sys
import tempfile
import time
import tomllib
import unicodedata

from sampo import core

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
HASH_UP_TO = 2 << 20  # bytes: a bigger file is keyed by size and mtime
VERDICT_KEEP = 500
TRUST_KEEP = 20
NAME_RE = re.compile(r"[A-Za-z0-9_.-]{1,40}")
KEYS = ("name", "point", "run", "paths", "dry_run", "inputs", "timeout", "why")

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
    "runner_pre": {"kind": "command", "fail_on": "any", "consumer": None, "assumption": "runner pre step",
                   "about": "a command run before a build session starts"},
    "runner_post": {"kind": "command", "fail_on": "any", "consumer": None, "assumption": "runner post step",
                    "about": "a command run after a build session ends"},
    "merge_driver": {"kind": "command", "fail_on": "any", "consumer": None, "assumption": "merge drivers",
                     "about": "a command that merges two edits of a generated file"},
    "health": {"kind": "command", "fail_on": "any", "consumer": None, "assumption": "health probes",
               "about": "a command that exits 0 when the repo's services are up"},
    "hook": {"kind": "command", "fail_on": "any", "consumer": None, "assumption": "hooks",
             "about": "a command run on a repo event"},
}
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
    duplicate name stays."""
    try:
        doc = tomllib.loads(text)
    except (ValueError, RecursionError) as ex:
        return [], [f"{PATH_REL} is not valid TOML: {_esc(str(ex)[:200])}"]
    errors = [f"{PATH_REL}: unknown top-level key {k!r}" for k in sorted(doc) if k != "entry"]
    raw = doc.get("entry", [])
    if not isinstance(raw, list):
        return [], errors + [f"{PATH_REL}: write each entry as an [[entry]] block"]
    entries, seen = [], set()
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
            entries.append(e)
    return entries, errors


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
    text = _text(root) if text is None else text
    return text is not None and _hash(text) in _read(root, "trust.json", [])


def trust(root, text):
    """Stamp exactly `text`, the file text the person was shown, and only while the file still reads as that text: the
    comparison and the stamp are one step under the lock, so an edit after the prompt is refused, never stamped. ValueError
    when there is no file or it changed."""
    with _locked(root):
        now = _text(root)
        if now is None:
            raise ValueError(f"no {PATH_REL}")
        if text is None or now != text:
            raise ValueError(f"{PATH_REL} changed after it was shown, so it is not trusted: review it again")
        _stamp_unlocked(root, now)
    return True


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
             core.HEADLESS_ENV, "FOREMAN_DRIVE_TASK", "FOREMAN_SESSION_ID", core.PILOT_LANE_ENV, core.PILOT_MAIN_ENV)
CONFIRM_WORD = "trust"


def _claude_above():
    """Whether a claude process stands above this one (a shell an agent runs, a program typing into a pty). Ancestry is
    what an `env -u` cannot blank. No /proc and no ps answer: False (the terminal and the typed word still stand)."""
    from sampo import bus
    try:
        for q, _ in bus._chain(os.getppid(), 32):
            if bus._comm(q) == "claude":
                return True
            try:
                with open(f"/proc/{q}/cmdline", "rb") as f:
                    argv = f.read().decode("utf-8", "replace").split("\0")
            except OSError:
                continue
            if any(os.path.basename(a) == "claude" for a in argv[:2]):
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
    an agent is: a lane, a brief, the lane pilot's headless claude, an agent or session marker in the environment, a
    claude process above us (a builder or workflow agent in the main checkout has no lane and no brief, so those two alone
    say nothing), no terminal on stdin and stdout, and a guard that cannot be asked. A lane's own `p.lane` is checked
    here too, not just the project found from the cwd."""
    try:
        p = core.find_project(root)
        if core.headless_pilot() or core.caller_is_lane() or getattr(p, "lane", None) or \
                core.builder_confine(p, core.active_brief_fast(p, p.lane) if p else None):
            return "a builder or lane works here"
    except Exception:
        return "the caller could not be told from a builder"
    if any(os.environ.get(k) for k in AGENT_ENV):
        return "an agent session's marker is set"
    if _claude_above():
        return "a claude process runs this shell"
    if not _terminal():
        return "there is no terminal on stdin and stdout"
    return None


def _is_builder(root):
    return _agent_refusal(root) is not None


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
        block = render_entry(e)
        if old is None:
            text = "# Sampo automations: see `sampo automations show --coverage`; each entry has a dry_run.\n\n" + block
        else:
            hit = next((b for b in _blocks(old) if b[0] == e["name"]), None)
            if hit:
                text = old[:hit[1]] + block.rstrip("\n") + old[hit[2]:]
            else:
                text = old.rstrip("\n") + "\n\n" + block
        core.write_atomic(path, text, durable=False)
        if was:
            _stamp_unlocked(root, text)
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
            os.killpg(pid, signal.SIGKILL)  # a new session: the group is the command's own
    with contextlib.suppress(OSError, subprocess.SubprocessError):
        p.wait(timeout=5)


def _exec(cwd, cmd, timeout=DEFAULT_TIMEOUT):
    """(exit code, output) of `bash -c cmd` in cwd: stdin closed, a group of its own, cut at the timeout (124) or at
    KILL_AT bytes of output; 127 when there is no shell or folder. The one subprocess seam of this module."""
    try:
        with tempfile.TemporaryFile() as tf:
            p = subprocess.Popen(["bash", "-c", cmd], cwd=cwd, stdin=subprocess.DEVNULL, stdout=tf,
                                 stderr=subprocess.STDOUT, start_new_session=True)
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
    return code, core.redact(data + ("\n" + why if why else "")).strip("\n")


def _clip(out):
    return "\n".join((out or "").splitlines()[:FAIL_LINES])[:FAIL_CHARS]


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
                body = f"{st.st_size}:{st.st_mtime_ns}"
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


def _verdict(root, e, fresh=False, ask=None):
    """{exit, out}: the entry's dry_run, from the cache when its inputs and command are what they were. A dry_run the
    policy guard refuses is never run: exit 126, and that verdict is not cached (the grants may change)."""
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
    code, out = _exec(root, e["dry_run"], e["timeout"])
    v = {"exit": code, "out": _clip(out), "at": int(time.time())}
    if digest is not None:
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
    def fn(led):
        old = led.get(key)
        tries = 0
        if old and old.get("state") == "drafted":
            tries = old.get("attempts", 0)  # a draft that then failed: the drafting attempts it cost still count
        elif old and (name is None or old.get("command") == command and old.get("exit") == code):
            return  # the first record of a failure stays: its attempts are the count
        led[key] = {"name": name, "point": point, "command": command[:CMD_MAX], "exit": code, "out": _clip(out),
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

def usable(root, point, ask=None):
    """The entries for `point` that are valid, trusted, whose dry_run passed and whose commands the policy guard lets
    run; each failed dry_run, and each refused command, is recorded as a failed entry (and never run)."""
    text = _text(root)
    if text is None or point not in POINTS or not trusted(root, text):
        return []
    out, led, ask = [], None, ask or _guarder(root)
    for e in parse(text, root)[0]:
        if e["point"] != point:
            continue
        v = _verdict(root, e, ask=ask)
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


def run_point(root, point, cwd):
    """Run each usable entry of a command point in cwd: [{name, point, command, ok, exit, out}]. An entry that cannot
    run is recorded; the others still run."""
    if point not in POINTS or POINTS[point]["kind"] != "command":
        return []
    res, ask = [], _guarder(root)
    for e in usable(root, point, ask):  # usable passed each run command through the guard
        code, out = _exec(cwd, e["run"], e["timeout"])
        res.append({"name": e["name"], "point": point, "command": e["run"], "ok": code == 0, "exit": code, "out": out})
        note_run(root, point, e["run"], code, out, name=e["name"])
    return res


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
        p = subprocess.run(["git", "ls-files", "-co", "--exclude-standard", "-z"], cwd=root, capture_output=True,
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
                              "command": (command or "(no command)")[:CMD_MAX], "exit": code, "out": _clip(out),
                              "phase": phase, "attempts": 0, "state": "queued", "reported": False,
                              "at": int(time.time())}
        rec["attempts"] = rec.get("attempts", 0) + 1
        rec["last"] = (text or "")[:1500]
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
        return dict(res, status="unavailable", why=str(ex)[:300] or type(ex).__name__)
    text = text if isinstance(text, str) else json.dumps(text)
    bad, value, _ = callcards._model_step(card, inputs, {}, root, text)
    if bad:
        return dict(res, status=_fail(root, t, text, None, None, "", "draft"), why=bad["error"][:300])
    e, why = _check_entry(value, root)
    if not why and (e["name"] != name or e["point"] != point):
        why = f"the answer is entry {e['name']!r} for {e['point']}, not {name!r} for {point}"
    if not why:
        why = parse(render_entry(e), root)[1] and parse(render_entry(e), root)[1][0]
    if why:
        return dict(res, status=_fail(root, t, text, None, None, "", "draft"), why=str(why)[:300])
    # A model's entry is not run here: its commands came from a prompt that carried the repo's own text. It is written
    # untrusted (the policy guard has passed its commands, put) and its dry_run runs only once a person trusts the file.
    try:
        put(root, e)
    except (ValueError, OSError) as ex:
        return dict(res, status=_fail(root, t, text, None, None, "", "draft"), why=str(ex)[:300])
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
    n, bad = len(es), sum(1 for v in failures(root).values() if v.get("state") != "drafted")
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
        ok = trusted(root, text)
        lines = [f"{PATH_REL}: {len(es)} entr{'y' if len(es) == 1 else 'ies'}" + ("" if ok else
                 " (not trusted: nothing runs from it; review it, then sampo automations trust)")]
        lines += [f"  {e['name']:<20} {e['point']:<14} {_state_word(root, e, led)}" for e in es]
        lines += [f"  invalid: {_esc(x)}" for x in errors]
        lines += [f"  gave up: {ln}" for ln in report(root)]
        cli.out(args, {"file": PATH_REL, "trusted": ok, "entries": [dict(e, state=_state_word(root, e, led)) for e in es],
                       "errors": errors, "failures": led}, "\n".join(lines))
        return 0
    if action == "trust":
        why = _agent_refusal(root)
        if why:
            raise cli.UsageError(f"sampo automations trust is not an agent's (not a builder's, a workflow's or a model's): "
                                 f"it is the user's, typed in their own terminal outside any claude session ({why}). Sampo "
                                 f"would run this file's commands as the user")
        if text is None:
            raise cli.UsageError(f"no {PATH_REL} to trust")
        lines = []
        for e in es:  # every command Sampo can run for an entry, the dry_run too: it runs before the entry does
            lines.append(f"  {e['name']} ({e['point']})")
            if e.get("run"):
                lines.append(f"    run:     {_esc(e['run'])}")
            lines.append(f"    dry_run: {_esc(e['dry_run'])}")
        print(f"{PATH_REL} would run these as you:\n" + "\n".join(lines) + f"\n\nthe file, exactly as it will be trusted "
              f"(a hash of this text):\n{_show(text)}\n", file=sys.stderr)
        said = _confirm(f"type {CONFIRM_WORD!r} to trust this file as it is: ")
        if said != CONFIRM_WORD:
            raise cli.UsageError(f"not trusted: the word {CONFIRM_WORD!r} was not typed at the terminal")
        try:
            trust(root, text)  # the text shown, not a fresh read: a change after the prompt is refused
        except ValueError as ex:
            raise cli.UsageError(str(ex))
        cli.out(args, {"trusted": True}, f"trusted: {len(es)} entr{'y' if len(es) == 1 else 'ies'} may run now")
        return 0
    if action == "nudge":
        if target not in ("on", "off"):
            raise cli.UsageError("sampo automations nudge on|off")
        nudge(root, target == "on")
        cli.out(args, {"nudge": target}, f"the session line {'will' if target == 'on' else 'will not'} offer to draft")
        return 0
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
