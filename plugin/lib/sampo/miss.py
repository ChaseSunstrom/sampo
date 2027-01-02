"""T-2369 (Mission 6, #5): a capability miss during an active task is that task's to resolve. The PostToolUseFailure hook
logs `capability_miss` (task, data name/kind/cmd); fm next leads with the open ones, and fm task finish (and done)
refuse the task while one is unresolved. A miss resolves only by run evidence, never by a typed line, a flag or a file
that happens to exist. Everything is read from the task's own ledger and brief, never from the global events:
  - `miss_resolved` (the PostToolUse hook logs it when a passing Bash command, in one of this task's own sessions and
    not a subagent, has the miss's key: the whole command, cd prefix and spacing aside),
  - a [ran] evidence line with exit 0 and that key, later than the miss (fm ran it; a typed line can't be one),
  - `fix_paired` (data failed, cmd: fmfixes paired a passing command with the failure, T-1032), only while the tool is
    present now, and never for a no-op command (touch, mkdir, true, :, test, [),
  - `tool_proved` (data name: a tool built and proved from runs),
  - `grant_queued` (data name, optional step: a grant asked for) plus a later passing [ran] run of that step.
  - T-4593: fm code's close logs `miss_resolved` itself (with a why) for a miss no criterion's verify and no keep check
    invokes, a tool the run tried and dropped; a miss a verify invokes is never set aside.
A run counts only when strictly later than the miss (timestamps are whole seconds). The way out short of resolving is
fm task block with the diagnosis. No miss logged on the task: nothing here runs."""
import importlib.util
import os
import re

from sampo import core as c
from sampo import fixes

KINDS = ("capability_miss", "fix_paired", "tool_proved", "grant_queued", "miss_resolved")
CUT = 1000  # a key is the whole command up to here; the event keeps as much, so both sides cut alike
NOOPS = fixes.NOOPS  # T-2413: one list with fmfixes (they succeed with anything: pairing with one proves nothing)
_PASS = re.compile(r"^- (?:\((step|ac) (\d+)\) )?`([^`]*)` → exit 0\b")
_RED = re.compile(r"^- (?:\((step|ac) (\d+)\) )?`([^`]*)` → ✗ exit [1-9]\d*\b")  # T-9089: a red run of a module (core writes ✗)
_ALL_FAILED = re.compile(r"\b[1-9]\d* failed\b")  # what core._SOME_TESTS leaves out: a run whose every test failed
# an error, unlike a failed assertion, may be the import of the very module that is missing; run.py's "(N classes: ...)"
# does not say which of the two it saw
_NO_MODULE = re.compile(r"No module named|ModuleNotFoundError|command not found|FAILED \((?:[^)]*\berrors=|\d+ classes\b)", re.I)
_CD = re.compile(r"^(?:\s*cd\s+\S+\s*&&)+\s*")


def key(cmd):
    """What two runs of one command share: no leading `cd X &&` (any number), one space between words, redacted as
    the ledger keeps it."""
    return c.redact(fixes._norm(_CD.sub("", str(cmd or "").replace("`", "'"))))[:CUT]


def _data(e):
    return e.get("data") if isinstance(e.get("data"), dict) else {}


def own_module(root, name, rev=None):
    """T-4061: name is a module the project already tracks (NAME.py or NAME/__init__.py anywhere in it), in the index
    or, with rev, in that commit or tree: its import failed because of how the command ran (python3 -m unittest
    plugin.tests.test_x from the root can't see plugin/tests/helpers.py), not because a capability is missing. Only a
    file tracked before the run counts, so a stub added afterwards resolves nothing. T-13150: a dotted name is its path in
    the tree (plugin.tests.test_x: plugin/tests/test_x.py or its package), and a top-level package the project holds
    (plugin/ with Python files under it) is its own: `python3 -I -m unittest plugin.tests.test_x` cannot see the root."""
    parts = str(name or "").split(".")
    if not all(re.fullmatch(r"[A-Za-z_]\w*", x) for x in parts):
        return False
    files = c.git_paths(c._git(root, *(("ls-tree", "-r", "-z", "--name-only", rev) if rev else ("ls-files", "-z")),
                               timeout=30, fail=None))
    if files is None:  # decision: an unlisted tree can't show the module missing, so it counts as the project's own (no miss)
        return True
    path = "/".join(parts)
    if len(parts) == 1 and any(f.rsplit("/", 1)[-1] == f"{name}.py" or f == f"{name}/__init__.py"
                               or f.endswith(f"/{name}/__init__.py") for f in files):
        return True
    return any(f == f"{path}.py" or f == f"{path}/__init__.py" or (f.startswith(f"{path}/") and f.endswith(".py"))
               for f in files)


def _present(p, name, kind):
    """Is the missing tool there now: a command on PATH, a Python module findable (top-level only: nothing imports),
    a node module under the project's node_modules."""
    try:
        if kind == "module":
            return importlib.util.find_spec(name.split(".")[0]) is not None
        if kind == "node":
            return os.path.isdir(os.path.join(p.root, "node_modules", name))
        import shutil
        return shutil.which(name) is not None
    except (ImportError, ValueError):
        return False


def _proves_module(cmd, name):
    """T-3798: a passing pairing command that builds or reaches the module in an environment of its own: it imports the
    module (a venv's python) or installs it with pip or uv. The probe that missed (a look in a sibling project's venv)
    can never pass in Sampo's own python3, so presence there is not the only proof. A mere mention proves nothing."""
    top = re.escape(str(name or "").split(".")[0])
    if not top:
        return False
    text = _CD.sub("", str(cmd or ""))
    if re.search(rf"\b(?:import|from)\s+{top}(?![\w])", text):
        return True
    return bool(re.search(rf"\b(?:pip3?|uv)(?:\s+pip)?\s+install\b[^;&|]*?(?<![\w./-]){top}(?![\w./-])", text))


def _noop(cmd):
    toks = key(cmd).split()
    return bool(toks) and os.path.basename(toks[0]) in NOOPS


def evidence_command(cmd, tid):
    """Only the single literal command of this task's evidence wrapper. Never unwrap shell expressions."""
    if not isinstance(cmd, str) or len(cmd) >= CUT:
        return ""
    match = re.fullmatch(r"""(?:sampo|fm) task evidence (T-\d+) (?:--(?:ac|step) \d+ )?--run (["'])([\w@%+=:,./ -]+)\2""", cmd)
    return match[3] if match and match[1] == tid else ""


def _gates_run_pytest(p):
    """T-8613: whether the project's cached map names a pytest gate; True when no map is cached, so no miss is dropped."""
    from sampo import map as smap
    m = smap._cached(p, smap._map_path(p))
    return m is None or any("pytest" in g for g in m.get("gates") or [])


def _stands(p, b, tip):
    """T-15847: whether what an accept set aside at `tip` still counts: the lane is accepted at that tip and has no commit
    since (its folder's HEAD). Accepted_tip alone would not do: it keeps the old tip until the next accept."""
    lane = b.meta.get("lane")
    return tip == b.meta.get("accepted_tip") and (not lane or not os.path.isdir(lane)
                                                  or c._git(lane, "rev-parse", "HEAD", fresh=True).strip() == tip)


def open_misses(p, b):
    """[{name, cmd, kind, key, ts}], the newest miss of each command logged on this task that nothing has resolved."""
    evs = [e for e in c.ledger_events(p, KINDS, since=str(b.meta.get("created") or "")) if e.get("task") == b.id]
    latest = {}
    for i, e in enumerate(evs):
        d = _data(e)
        # T-13027: a miss logged for a bare number ("60: command not found") is no tool and blocks no close
        if e.get("event") == "capability_miss" and d.get("name") and not str(d["name"]).isdigit():
            # T-5841: the CLI recorded the actual failure, then the outer tool hook
            # logged its evidence wrapper. Both require the same later successful run.
            cmd = key(d.get("cmd"))
            inner = evidence_command(cmd, b.id)
            prior = latest.get((d["name"], inner)) if inner else None
            if prior and _data(prior[1]).get("kind") == d.get("kind"):
                cmd = inner
            latest[(d["name"], cmd)] = (i, e)
    if not latest:
        return []
    passes = []  # (ts, step or None, key) of each passing run fm recorded: a [ran] line, which a typed line can't be
    for line in b.evidence():
        m = _PASS.match(line)
        t = c._TS_TAIL.search(line)
        if m and t and c._RAN_MARK in line:
            passes.append((t.group(1), int(m.group(2)) if m.group(1) == "step" else None, key(m.group(3))))
    # T-9089: a module that loaded and ran its tests is only red on those tests: a red [ran] line that reports them
    # (at least one test ran) and no missing-module message resolves the module miss, as a pass does. Only what stands
    # after the command counts: its own words can hold a count or the message
    loaded = []
    for line in b.evidence():
        m = _RED.match(line)
        t = c._TS_TAIL.search(line)
        said = line[m.end(3):] if m else ""
        if m and t and c._RAN_MARK in said and (c._SOME_TESTS.search(said) or _ALL_FAILED.search(said)) \
                and not _NO_MODULE.search(said) and not c._NO_TEST_RED.search(said):
            loaded.append((t.group(1), key(m.group(3))))
    out, base = [], None
    for (name, k), (i, miss) in sorted(latest.items(), key=lambda kv: kv[1][0]):
        ts, d, done, kind = str(miss.get("ts") or ""), _data(miss), False, _data(miss).get("kind") or "command"
        raw = key(d.get("cmd"))
        accepted = (k, raw)  # retain proof already recorded under the outer command
        if kind == "module" and name == "pytest" and not _gates_run_pytest(p):  # T-8613: no pytest gate, so no pytest to miss
            continue
        if kind == "module":  # T-4061: tracked at the task's start, so the run was wrong, not the project
            base = base or c.task_base(p.root, b) or ""
            if base and own_module(p.root, name, base):
                continue
        for e in evs[i + 1:]:
            x, ev = _data(e), e.get("event")
            if ev == "miss_resolved":
                done = done or (x.get("name") == name and x.get("key") in accepted
                                and (not x.get("tip") or _stands(p, b, x["tip"])))
            elif ev == "tool_proved":
                done = done or x.get("name") == name
            elif ev == "fix_paired":
                done = done or (key(x.get("failed"))[:300] == k[:300] and not _noop(x.get("cmd"))
                                and (_present(p, name, kind)
                                     or kind == "module" and _proves_module(x.get("cmd"), name)))  # T-3798
            elif ev == "grant_queued" and x.get("name") == name:
                gts = str(e.get("ts") or "")
                done = done or any(t > gts and s is not None and (not x.get("step") or s == int(x["step"]))
                                   for t, s, _ in passes)
        done = done or any(t > ts and pk in accepted for t, _, pk in passes)
        done = done or kind == "module" and any(t > ts and pk in accepted for t, pk in loaded)
        if not done:
            out.append({"name": name, "cmd": k if raw != k else d.get("cmd") or "", "kind": kind, "key": k, "ts": ts})
    return out


def on_pass(p, b, sid, cmd):
    """The PostToolUse hook, a passing Bash command on the active task (never a subagent's): when it is an open miss's
    command and this session has ledger events on the task, log `miss_resolved` so readers need only the ledger."""
    hit = [m for m in open_misses(p, b) if m["key"] == key(cmd)]
    if not hit or sid not in {e.get("session_id") for e in c.ledger_tail(p, 1500) if e.get("task") == b.id}:
        return
    for m in hit:
        c.log_event(p, "miss_resolved", task=b.id, session=sid, data={"name": m["name"], "key": m["key"]})


def gaps(p, b, misses=None):
    """One line per open miss (or per one of `misses`), for the refusal fm task finish and fm task done give. `fm task
    finish --run CMD` is refused before it runs, so the way to run the command green is fm task evidence."""
    return [f"capability miss: `{m['name']}` (ran `{c.defang(c.plain(m['cmd']))}`) is unresolved; find it "
            f"(fm which \"{m['name']}\"), or build and test it (fm new tool NAME), then run the command green with "
            f"fm task evidence {b.id} --step N --run '<the command>' (or queue the grant, fm ask {b.id} plugin, with a "
            f"fallback step that passes); only a later passing run closes it, no flag, typed line or file does; "
            f"fm task block {b.id} \"<why>\" is the way out" for m in (open_misses(p, b) if misses is None else misses)]


def safe_gaps(p, b, *, strict=False):
    """Log unreadable miss checks. A strict close also requires a verdict."""
    try:
        return gaps(p, b)
    except Exception:
        import traceback
        try:
            from sampo import hooks  # T-3431: rotation and repeat collapse; lazy, the failure path only
            hooks.log_error("fmmiss.gaps", traceback.format_exc())
        except Exception:
            pass
        return c.close_reader_failure("miss", strict)


def absent(root, err):
    """T-4593: the tool a failed command's output says is not here (the hook's own reading of it, a project's own module
    aside), or ''. The name is untrusted text: a plain tool name or nothing."""
    from sampo import hooks
    m = hooks._MISSING.search(str(err or "")[-4000:])
    name = next((x for x in m.groups() if x), "") if m else ""
    if not re.fullmatch(r"[A-Za-z0-9_.+-]{1,64}", name) or name.isdigit():  # T-13027: a number is no tool name
        return ""
    return "" if m.lastindex == 3 and own_module(root, name) else name


def invoked(name, *texts):
    """T-4593: whether any of these command texts names the tool as a whole word (a longer word or a hyphenated one is
    another word). Text only: the conservative reading, so a doubtful one keeps the miss open."""
    pat = r"(?<![\w.+-])" + re.escape(name) + r"(?![\w+-])"
    return any(re.search(pat, t or "") for t in texts)


def detours(p, b, cmds, lines=None):
    """The open misses that are only a tool tried and gone on without: none of these commands names it. With `lines` (what a
    lane adds, T-15847), none of those names it either, a module's package counts as its name, and the run that missed it has
    to name it itself: `python3 -c 'import numpy'` tried numpy, while a `make test` that finds no jq needs it. Read only."""
    def tried(m):
        names = {m["name"], m["name"].split(".")[0] if lines is not None and m["kind"] == "module" else m["name"]}
        return not any(invoked(n, *cmds, *(lines or ())) for n in names) and (
            lines is None or any(invoked(n, m["cmd"]) for n in names))
    return [m for m in open_misses(p, b) if tried(m)]


def set_aside(p, b, sid, texts, why, *, lines=None, tip=""):
    """T-4593: fm code's close sets aside the open misses whose tool none of these commands (the criteria's verifies,
    the keep check) invokes: a tool the run tried and went on without needs nothing resolved. Logged as `miss_resolved`
    with the reason, the gate's own record, so the audit trail shows it. The names set aside, once each. T-15847: a lane's
    accept does the same, reads the lines the lane adds too (train._lane_texts) and names the tip it read: the record
    counts while the lane is accepted at that tip, so a later round that needs the tool is asked again."""
    names = []
    for m in detours(p, b, texts, lines):
        c.log_event(p, "miss_resolved", task=b.id, session=sid,
                    data={"name": m["name"], "key": m["key"], "why": why, **({"tip": tip} if tip else {})})
        if m["name"] not in names:
            names.append(m["name"])
    return names


def lead(p, b):
    """The open miss fm next leads with, or ''."""
    ms = open_misses(p, b)
    if not ms:
        return ""
    m = ms[0]
    return (f"{b.id} has an open miss `{m['name']}`: fm which \"{m['name']}\" (find) or fm new tool NAME (build, test), "
            f"then run it green; it can't finish while open" + (f" (+{len(ms) - 1} more)" if len(ms) > 1 else ""))
