"""T-10524 (part 1 of T-6956): the security scan findings ledger. `parse_sarif` turns SARIF from any engine (semgrep,
osv-scanner, gitleaks, gosec, ...) into one `Finding` record: engine, rule id, CWE ids, severity normalized to
critical/high/medium/low/info (the rule's or result's `security-severity` CVSS score first, else the SARIF level),
file:line inside the project tree, message and a fingerprint. A lone hit's fingerprint is engine, rule, file and
message, never the line, so an edit above it does not make it new. Twins (the same four on several lines) are named by
their line and their group's lines, so a change to the group shows them all again; one result listed twice is one. The ledger is one JSON file in the project's state
(`secscan/ledger.json`, mode 0600, written atomically under its own lock): findings by fingerprint with first and last
seen, a baseline (the fingerprints present when `sampo scan --baseline` ran: a finding in it is "existing", any other
is "new") and suppressions, each with a reason (a suppression without one is refused). A suppressed finding is hidden
and counted. SARIF is data from outside: a bad or huge file, an absolute or `..` path, another URI scheme, control
characters and a million results are each a note and a cap, never a crash and never a path outside the tree. A corrupt
ledger is refused and kept, never replaced (its suppressions and baseline are the user's words). `sampo scan --ingest
FILE.sarif [--json]`, `--baseline`, `--suppress FINGERPRINT --reason TEXT`; later children add the engines, the gate."""
import codecs
import dataclasses
import hashlib
import json
import math
import os
import re
import stat
from collections import Counter

from . import core as c
from . import find

SEVERITIES = ("critical", "high", "medium", "low", "info")
LEVELS = {"error": "high", "warning": "medium", "note": "low", "none": "info"}
MAX_BYTES = 16 << 20  # the SARIF file read (a bigger one is a note)
MAX_RESULTS = 5000  # results read from one file
MAX_LEDGER = 50000  # findings the ledger holds (a bigger ledger is refused to grow, with a note)
LEDGER_BYTES = 64 << 20  # a ledger file read past this is corrupt
LINE_MAX = 2**31 - 1
MSG_MAX, ID_MAX, REASON_MAX, SHOWN, NOTES_MAX, TAGS_MAX = 300, 100, 300, 50, 20, 50
CWE = re.compile(r"\bcwe[-_ :/]?0*(\d{1,5})\b", re.I)
FP = re.compile(r"[0-9a-f]{16}")
USAGE = ("sampo scan --ingest FILE.sarif | --full | --changed | --fix [--apply] [--tests CMD] | --gone FINGERPRINT | "
         "--report [PATH] | --gate | --baseline | --suppress FINGERPRINT --reason TEXT (one action per call)")


class ScanError(Exception):
    """A refused call or an unreadable ledger: the text is the whole message."""


@dataclasses.dataclass
class Finding:
    engine: str
    rule: str
    cwes: list
    severity: str
    file: str
    line: int
    message: str
    fingerprint: str = ""
    fix: dict = None  # T-10527: an engine suggestion, never part of the fingerprint
    origin: str = "ingest"  # assigned by the reader, never taken from SARIF


def _asdict(f, fix=True):
    """Include the reader's origin in the ledger. Public reports omit both origin and suggestions."""
    row = dataclasses.asdict(f)
    if not fix or f.origin != "engine" or not row.get("fix"):
        row.pop("fix", None)
    if not fix:
        row.pop("origin", None)
    return row


def _d(x):
    return x if isinstance(x, dict) else {}


def _l(x):
    return x if isinstance(x, list) else []


def _txt(x, n):
    """One clean line of at most n characters from outside text: whitespace collapsed, control, bidi and separator
    characters gone (it is printed to a terminal and kept in a file)."""
    if not isinstance(x, str):
        return ""
    # a lone surrogate (a \ud800 escape in the JSON) is no character: encode "replace" makes it "?", so it never reaches a key
    return c.plain(" ".join(x.split())).encode("utf-8", "replace").decode("utf-8")[:n]


def _score(*props):
    """The first security-severity (a CVSS 0..10 score, as a string or a number) found in these property bags."""
    for p in props:
        v = _d(p).get("security-severity")
        if isinstance(v, bool) or not isinstance(v, (str, int, float)):
            continue
        try:
            v = float(v)
        except (ValueError, OverflowError):  # a 400-digit integer is no float
            continue
        if math.isfinite(v) and 0 <= v <= 10:
            return v
    return None


def _severity(rule, res):
    v = _score(_d(res.get("properties")), _d(rule.get("properties")))
    if v is not None:  # GitHub's reading of the score
        return "critical" if v >= 9 else "high" if v >= 7 else "medium" if v >= 4 else "low" if v > 0 else "info"
    level = res.get("level") or _d(rule.get("defaultConfiguration")).get("level")
    return LEVELS.get(level, "medium") if isinstance(level, str) else "medium"  # SARIF's default level is warning


def _cwes(rule, res):
    """CWE ids as "CWE-n", sorted: from tags and a cwe property (text like "CWE-79: ..." or "external/cwe/cwe-79"), from
    a relationship or taxon whose tool component is CWE (gosec writes the bare id there)."""
    found = set()
    for bag in (_d(rule.get("properties")), _d(res.get("properties"))):
        for key in ("tags", "cwe"):
            v = bag.get(key)
            for t in (_l(v) if isinstance(v, list) else [v])[:TAGS_MAX]:
                if isinstance(t, str):
                    found.update(int(n) for n in CWE.findall(t[:200]))
    for ref in _l(rule.get("relationships"))[:TAGS_MAX] + _l(res.get("taxa"))[:TAGS_MAX]:
        ref = _d(_d(ref).get("target")) or _d(ref)
        name = _d(ref.get("toolComponent")).get("name")
        n = str(ref.get("id") or "")[:12]
        if isinstance(name, str) and name.lower() == "cwe" and (m := re.fullmatch(r"(?:cwe-)?0*(\d{1,5})", n, re.I)):
            found.add(int(m[1]))
    return [f"CWE-{n}" for n in sorted(found) if n][:10]


def _where(res, root):
    """(file relative to root, line) of a result's first location, or None (see find._uri_file)."""
    for loc in _l(res.get("locations"))[:1]:
        phys = _d(_d(loc).get("physicalLocation"))
        rel = find._uri_file(_d(phys.get("artifactLocation")).get("uri"), root)
        return (rel, min(find._int(_d(phys.get("region")).get("startLine")), LINE_MAX)) if rel else None
    return None


FIX_MAX, FIX_TEXT = 8, 2000  # replacements kept per finding, and characters of one inserted text
_VERSION_KEYS = ("fixedVersion", "fixed_version", "fixed-version")
_PKG_KEYS = ("package", "packageName", "package_name")
_FROM_KEYS = ("version", "packageVersion", "package_version")


def _pos(x):
    return find._int(x) if x is not None else None


def _fix(rule, res, file, root):
    """The deterministic fix a result carries, or None: SARIF's own `fixes` (each replacement a region and the text that
    replaces it, in the result's own file) as {"kind": "patch", "changes": [{"file", "line", "col", "end_line", "end_col",
    "text"}]}, else an OSV-style fixed version (the result's or rule's properties name package, version and fixedVersion)
    as {"kind": "bump", "package", "from", "to", "file"}. The data is outside text: a path outside the tree, a region that is
    no numbers, an oversize text or more than FIX_MAX replacements is no fix, never a crash."""
    changes = []
    for fx in _l(res.get("fixes"))[:1]:
        for ch in _l(_d(fx).get("artifactChanges"))[:FIX_MAX]:
            ch = _d(ch)
            uri = _d(ch.get("artifactLocation")).get("uri")
            rel = find._uri_file(uri, root)
            if not rel:
                return None
            for rep in _l(ch.get("replacements"))[:FIX_MAX]:
                region = _d(_d(rep).get("deletedRegion"))
                text = _d(_d(rep).get("insertedContent")).get("text", "")
                line = region.get("startLine")
                if not isinstance(text, str) or len(text) > FIX_TEXT or isinstance(line, bool) or not isinstance(line, int) \
                        or line < 1 or line > LINE_MAX:
                    return None
                changes.append({"file": rel, "line": line, "col": _pos(region.get("startColumn")) or 1,
                                "end_line": _pos(region.get("endLine")) or line,
                                "end_col": _pos(region.get("endColumn")), "text": text})
                if len(changes) > FIX_MAX:
                    return None
    if changes:
        return {"kind": "patch", "changes": changes}
    for bag in (_d(res.get("properties")), _d(rule.get("properties"))):
        to = next((bag[k] for k in _VERSION_KEYS if isinstance(bag.get(k), str)), None)
        pkg = next((bag[k] for k in _PKG_KEYS if isinstance(bag.get(k), str)), None)
        was = next((bag[k] for k in _FROM_KEYS if isinstance(bag.get(k), str)), None)
        if to and pkg and was and all(re.fullmatch(r"[A-Za-z0-9_.@/+:~^-]{1,100}", x) for x in (to, pkg, was)):
            return {"kind": "bump", "package": pkg, "from": was, "to": to, "file": file}
    return None


def _fingerprints(rows):
    """rows: (engine, rule, file, line, message). Drops an exact repeat. A lone hit is keyed without its line, so an
    edit above it keeps its name. Twins (two or more hits of the same engine, rule, file and message) are keyed by
    their line: an insertion above a twin then reads as a new finding (shown again), never as a reviewed one moved onto
    a new hit."""
    rows = list(dict.fromkeys(rows))
    lines = {}
    for r in rows:
        lines.setdefault(r[:3] + (r[4],), []).append(r[3])
    # one signature per group, computed once (not per row: a 5000-twin file must not re-join its group 5000 times)
    sig = {k: hashlib.sha256(",".join(str(n) for n in sorted(ls)).encode()).hexdigest()[:16] for k, ls in lines.items()}
    out = []
    for r in rows:
        key = r[:3] + (r[4],)
        # a twin's tag is its line and its group's signature: any change to the group renames all of it (shown again)
        tag = "0" if len(lines[key]) == 1 else f"{r[3]}|{sig[key]}"
        digest = hashlib.sha256("\0".join((*key, tag)).encode("utf-8", "replace")).hexdigest()
        out.append((r, digest[:16]))  # 64 bits of a sha256: a name for a finding, not a secret
    by = dict(out)
    return [(r, by[r]) for r in rows]


def parse_sarif(text, root, engine=None, force=False):
    """(findings, notes) from SARIF text. `root` is the project tree; `engine` names the tool when the file does not, or
    always with `force`. Imported reports never supply edits, even when their tool name matches a registry row."""
    return _parse_sarif(text, root, engine, force, "ingest")


def _parse_sarif(text, root, engine, force, origin):
    """Only run_engine reads suggestions. An imported file cannot opt in by naming that same engine."""
    notes = []
    try:
        doc = json.loads(text)
    except (ValueError, RecursionError, TypeError) as e:
        return [], [f"not SARIF: not readable as JSON ({type(e).__name__})"]
    if not isinstance(doc, dict) or not isinstance(doc.get("runs"), list):
        return [], ["not SARIF: no runs list"]
    rows, skipped, capped = [], 0, False
    for run in doc["runs"]:
        run = _d(run)
        driver = _d(_d(run.get("tool")).get("driver"))
        name = (engine if force and engine else _txt(driver.get("name"), ID_MAX) or engine or "unknown")
        rules = [_d(r) for r in _l(driver.get("rules"))]
        by_id = {r["id"]: r for r in rules if isinstance(r.get("id"), str)}
        for res in _l(run.get("results")):
            res = _d(res)
            if len(rows) + skipped >= MAX_RESULTS:
                capped = True
                break
            idx = res.get("ruleIndex")
            rule = (rules[idx] if isinstance(idx, int) and not isinstance(idx, bool) and 0 <= idx < len(rules) else {})
            rule = (by_id.get(res["ruleId"]) if isinstance(res.get("ruleId"), str) else None) or rule
            at = _where(res, root)
            if not at:
                skipped += 1
                continue
            msg = _d(res.get("message"))
            rid = _txt(res.get("ruleId") or rule.get("id"), ID_MAX) or "unknown"
            text_ = _txt(msg.get("text") or msg.get("markdown") or _d(rule.get("shortDescription")).get("text"), MSG_MAX)
            fix = _fix(rule, res, at[0], root) if origin == "engine" else None
            rows.append(((name, rid, at[0], at[1], text_), _cwes(rule, res), _severity(rule, res), fix))
    prints = dict(_fingerprints([r[0] for r in rows]))
    found, seen = [], set()
    for (e, rid, file, line, message), cwes, sev, fix in rows:
        fp = prints[(e, rid, file, line, message)]
        if fp not in seen:
            seen.add(fp)
            found.append(Finding(e, rid, cwes, sev, file, line, message, fp, fix, origin))
    if skipped:
        notes.append(f"{skipped} results skipped: file missing, outside the tree, or an unsafe name")
    if capped:
        notes.append(f"stopped at the {MAX_RESULTS}-result cap: the rest of the file was not read")
    return found, notes


# ---------------------------------------------------------------- the ledger

def _empty():
    return {"version": 1, "findings": {}, "baseline": None, "suppressed": {}, "scans": []}


def ledger_path(pdir):
    return os.path.join(pdir, "secscan", "ledger.json")


def load(path):
    """The ledger at path (empty when there is none). A file that is not a ledger raises ScanError and is left alone."""
    try:
        with open(path, "rb") as f:
            raw = f.read(LEDGER_BYTES + 1)
    except FileNotFoundError:
        return _empty()
    except OSError as e:
        raise ScanError(f"the findings ledger {path} is unreadable ({e.strerror}); it was not changed")
    return _decode(path, raw)


def _decode(path, raw):
    try:
        led = json.loads(raw) if len(raw) <= LEDGER_BYTES else None
    except (ValueError, RecursionError):
        led = None
    ok = (isinstance(led, dict) and isinstance(led.get("findings"), dict) and isinstance(led.get("suppressed"), dict)
          and (led.get("baseline") is None or isinstance(led["baseline"], dict)))
    if not ok:
        raise ScanError(f"the findings ledger {path} is not readable as a ledger; it was not changed (fix or move it)")
    led = {**_empty(), **led}
    if not isinstance(led["scans"], list):  # a hand-edited history is dropped, never a TypeError
        led["scans"] = []
    return led


def _dump(x):
    return json.dumps(x, indent=1, sort_keys=True, ensure_ascii=True) + "\n"


def save(state_path, led):  # T-12025: the ledger file under the state folder (every caller passes ledger_path(p.dir))
    text = _dump(led)
    if len(text) > LEDGER_BYTES:  # load() would refuse it, suppressions and all: keep the one on disk
        raise ScanError(f"the findings ledger {state_path} would pass its {LEDGER_BYTES >> 20} MiB cap; it was not changed")
    c.write_atomic(state_path, text, mode=0o600)


def merge(led, findings, now):
    """Add by fingerprint and replace stale suggestions on repeat sightings. Return the count left out for room."""
    full = 0
    room = LEDGER_BYTES // 2 - len(_dump(led["findings"]))  # the other half is for the baseline and the suppressions
    for f in findings:
        row = led["findings"].get(f.fingerprint)
        if isinstance(row, dict):  # a hand-edited ledger's odd row is replaced, not a TypeError
            row["last_seen"] = now
            row.pop("fixed_at", None)  # T-10528: seen again, so it is open again
            row.update(origin=f.origin, line=f.line)
            row.pop("fix", None)
            if f.origin == "engine" and f.fix:
                row["fix"] = f.fix
            continue
        new = {**_asdict(f), "first_seen": now, "last_seen": now}
        size = len(_dump({f.fingerprint: new}))
        if len(led["findings"]) >= MAX_LEDGER or size > room:
            full += 1
        else:
            led["findings"][f.fingerprint] = new
            room -= size
    return full


def _baseline(led):
    fps = (led["baseline"] or {}).get("fingerprints")
    return {x for x in fps if isinstance(x, str)} if isinstance(fps, list) else set()


def status(led, fp, baseline=None):
    """"suppressed", "existing" (in the baseline) or "new"; `baseline` is _baseline(led) when asked for many."""
    if fp in led["suppressed"]:
        return "suppressed"
    return "existing" if fp in (_baseline(led) if baseline is None else baseline) else "new"


def set_baseline(led, now):
    """Every finding in the ledger now is the baseline. Returns how many."""
    led["baseline"] = {"at": now, "fingerprints": sorted(led["findings"])}
    return len(led["findings"])


def suppress(led, fp, reason, now):
    """Hide one finding. The reason is required: text with at least three letters or digits (so a stripped escape
    sequence's "[0m" is no reason), cut to REASON_MAX."""
    why = _txt(reason, REASON_MAX)
    if sum(ch.isalnum() for ch in why) < 3:
        raise ScanError("a suppression needs a reason: --reason TEXT says why this finding is not a problem")
    if not isinstance(fp, str) or not FP.fullmatch(fp) or fp not in led["findings"]:
        raise ScanError(f"no finding {_txt(fp, 40)!r} in the ledger: --ingest it first, and name its fingerprint")
    led["suppressed"][fp] = {"reason": why, "at": now}


_ORDER = {s: i for i, s in enumerate(SEVERITIES)}


def report(led, findings):
    """The visible findings with their status (suppressed ones hidden, counted), worst first, and the counts."""
    counts, rows, base = {"new": 0, "existing": 0, "suppressed": 0}, [], _baseline(led)
    for f in findings:
        st = status(led, f.fingerprint, base)
        counts[st] += 1
        if st != "suppressed":
            rows.append({**_asdict(f, fix=False), "status": st})
    rows.sort(key=lambda r: (_ORDER[r["severity"]], r["file"], r["line"], r["fingerprint"]))
    return {"findings": rows, "counts": counts}


def read_file(path):
    """(text, note) of the SARIF file: a regular file only (a pipe nobody writes would hang), at most MAX_BYTES."""
    try:
        fd = os.open(path, os.O_RDONLY | os.O_NONBLOCK | getattr(os, "O_NOCTTY", 0))
    except OSError as e:
        raise ScanError(f"cannot read {_txt(path, 200)}: {e.strerror}")
    with os.fdopen(fd, "rb") as f:
        if not stat.S_ISREG(os.fstat(f.fileno()).st_mode):
            raise ScanError(f"{_txt(path, 200)} is not a regular file")
        data = f.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        return "", f"{os.path.basename(path)[:80]!r} is over the {MAX_BYTES >> 20} MiB cap: not read"
    return data.decode("utf-8", "replace"), None


def ingest_file(pdir, root, path, engine=None):
    """Read, parse and merge one SARIF file into the project's ledger; the report dict (findings, counts, notes)."""
    text, note = read_file(path)
    found, notes = ([], [note]) if note else parse_sarif(text, root, engine)
    led_path = ledger_path(pdir)
    with c.lock(os.path.dirname(led_path)):
        led = load(led_path)
        if found:
            before, now = set(led["findings"]), c.now()
            if full := merge(led, found, now):
                notes.append(f"the findings ledger is full: {full} were not added")
            _scan_record(led, now, "ingest", {f.engine for f in found}, len(found), len({f.fingerprint for f in found} - before), 0)
            save(led_path, led)
        rep = report(led, found)
    rep["notes"] = notes[:NOTES_MAX]
    return rep


def act(pdir, fn):
    """fn(ledger, now) under the ledger's lock; the ledger is saved after it."""
    led_path = ledger_path(pdir)
    with c.lock(os.path.dirname(led_path)):
        led = load(led_path)
        out = fn(led, c.now())
        save(led_path, led)
    return out


# ---------------------------------------------------------------- T-10525: the engines

# Each row is Sampo's own and fixed: a repo's files never add one (a manifest only selects a row, as find's tool rung).
# pin: the version the argv was written against (a different one is a note, the engine still runs); optional: a missing
# engine is one note, never a failure; version: the argv that prints it; selects: files whose presence (a regular file,
# never a link) picks the row, None for any tree; targets: the argv takes {targets} (".", or the changed files under
# --changed), else the whole tree is scanned and --changed keeps only the changed files' findings; instead_of: runs only
# when that engine is not installed. Every engine writes SARIF to stdout. ponytail: the argv shapes follow each engine's
# documented SARIF flags, run here only against a fake engine; offline rule packs (semgrep's --config auto asks the network)
# are the upgrade path.
ENGINES = (
    {"name": "opengrep", "pin": "1.0.0", "optional": True, "version": ("--version",), "selects": None, "targets": True,
     "argv": ("opengrep", "scan", "--sarif", "--quiet", "--metrics=off", "--disable-version-check", "--config", "auto",
              "{targets}")},
    {"name": "semgrep", "pin": "1.100.0", "optional": True, "version": ("--version",), "selects": None, "targets": True,
     "instead_of": "opengrep",
     "argv": ("semgrep", "scan", "--sarif", "--quiet", "--metrics=off", "--disable-version-check", "--config", "auto",
              "{targets}")},
    {"name": "osv-scanner", "pin": "2.0.0", "optional": True, "version": ("--version",), "selects": None, "targets": False,
     "argv": ("osv-scanner", "scan", "source", "--format", "sarif", "-r", ".")},
    {"name": "gitleaks", "pin": "8.21.2", "optional": True, "version": ("version",), "selects": None, "targets": False,
     "argv": ("gitleaks", "dir", "--report-format", "sarif", "--report-path", "-", "--no-banner", "--exit-code", "0", ".")},
    {"name": "trivy", "pin": "0.58.0", "optional": True, "version": ("--version",), "selects": None, "targets": False,
     "argv": ("trivy", "fs", "--format", "sarif", "--quiet", "--scanners", "vuln,secret,misconfig", ".")},
    {"name": "bandit", "pin": "1.8.0", "optional": True, "version": ("--version",),
     "selects": ("pyproject.toml", "setup.py", "setup.cfg", "requirements.txt"), "targets": True,
     "argv": ("bandit", "-r", "-f", "sarif", "-q", "{targets}")},
    {"name": "gosec", "pin": "2.21.4", "optional": True, "version": ("-version",), "selects": ("go.mod",), "targets": False,
     "argv": ("gosec", "-fmt", "sarif", "-quiet", "./...")},
    {"name": "brakeman", "pin": "6.2.2", "optional": True, "version": ("--version",), "selects": ("Gemfile",),
     "targets": False, "argv": ("brakeman", "-f", "sarif", "-q", "--no-pager", ".")},
)
SCANS_MAX = 400  # scan records kept in the ledger for the trend, the newest
CHANGED_MAX = 300  # changed files handed to an engine; past it the whole tree is scanned and the findings are filtered
GIT_T = 30  # seconds for each git call that lists the changed files
UNTRUSTED = "engines skipped: not a trusted tree (sampo prove --yes-run PATH says yes to one)"
VERSION = re.compile(r"\d+(?:\.\d+)+")


def _git(root, *args):
    import subprocess
    env = {"PATH": os.environ.get("PATH", ""), "HOME": os.environ.get("HOME", "/nonexistent"), "LANG": "C.UTF-8"}
    try:
        return subprocess.run(c.git_argv(root, *args), capture_output=True, env=env, timeout=GIT_T, check=False)
    except (OSError, subprocess.SubprocessError):
        return None


def changed_files(root):
    """The files under root that differ from HEAD (modified, staged or untracked and not ignored), as a sorted list of
    relative names that are regular files now. A tree that is not a git checkout raises ScanError (--changed means nothing
    there); a checkout with no commit lists its tracked and untracked files."""
    top = _git(root, "rev-parse", "--is-inside-work-tree")
    if top is None or top.returncode != 0:
        raise ScanError("--changed needs a git checkout: this tree is not one (--full scans the whole tree)")
    got = _git(root, "diff", "--name-only", "-z", "--no-renames", "HEAD")
    names = got.stdout.split(b"\0") if got is not None and got.returncode == 0 else []
    lists = [("ls-files", "-z", "--others", "--exclude-standard")]
    if got is None or got.returncode != 0:  # no commit yet: whatever is tracked counts
        lists.append(("ls-files", "-z"))
    for words in lists:
        more = _git(root, *words)
        if more is None or more.returncode:
            raise ScanError("git could not list the files that changed, so none was scanned (--full scans the whole tree)")
        names += more.stdout.split(b"\0")
    out = set()
    for raw in names:
        rel = find._rel(raw.decode("utf-8", "replace"), root)
        if rel and (st := find._lstat(os.path.join(root, rel))) and stat.S_ISREG(st.st_mode):
            out.add(rel)
    return sorted(out)


def _version_note(row, exe, root, env):
    """A note when the engine's version is not the row's pin, else None (a version that can't be read is no note)."""
    out, err, _, why = find._run_tool((exe,) + tuple(row["version"]), root, env)
    got = VERSION.search(out + " " + err) if not why else None
    if got and got[0] != row["pin"]:
        return f"{row['name']} {got[0]} is not the pinned {row['pin']}: it ran anyway"
    return None


def run_engine(row, root, env, changed=None):
    """Run one registry row over root: {"engine", "found": [Finding], "notes", "ran", "ok", "exit"}. ok: its output was
    SARIF and whole (a run that is not ok proves nothing is gone). A row whose selecting file is absent, or whose
    engine is not installed (a note: it is optional), does not run. `changed`: the list of changed files (--changed): an
    engine that takes targets gets only those, and every engine's findings are kept to them. Findings carry the row's
    name, so a rescan names them as the first scan did."""
    name = row["name"]
    out = {"engine": name, "found": [], "notes": [], "ran": False, "ok": False, "exit": None}
    if row["selects"] and not any((st := find._lstat(os.path.join(root, m))) and stat.S_ISREG(st.st_mode)
                                  for m in row["selects"]):
        return out
    import shutil
    exe = shutil.which(row["argv"][0], path=env["PATH"])
    if exe and os.path.commonpath([os.path.realpath(exe), root]) == root:  # a link into the tree is the tree's file
        exe = None
    if not exe:
        out["notes"].append(f"{name} is not installed (optional): skipped")
        out["missing"] = True
        return out
    out["available"] = True
    if changed is not None and not changed:
        out["notes"].append(f"{name}: no changed files")
        return out
    narrow = changed is not None and row["targets"] and len(changed) <= CHANGED_MAX
    targets = [x if not x.startswith("-") else "./" + x for x in changed] if narrow else ["."]
    argv = [exe] + [a2 for a in row["argv"][1:] for a2 in (targets if a == "{targets}" else [a])]
    if note := _version_note(row, exe, root, env):
        out["notes"].append(note)
    text, err, rc, why = find._run_tool(argv, root, env)
    out.update(ran=True, exit=rc)
    if why:
        out["notes"].append(f"{name}: {why}")
        return out
    found, notes = _parse_sarif(text, root, name, True, "engine")
    out["notes"] += [f"{name}: {n}" for n in notes]
    if not found and notes and notes[0].startswith("not SARIF"):
        first = _txt(next((x for x in err.splitlines() if x.strip()), ""), 120)
        out["notes"].append(f"{name}: no SARIF on its output (exit {rc}); stderr: {first}")
        return out
    if changed is not None:
        keep = set(changed)
        found = [f for f in found if f.file in keep]
    out["found"] = found
    out["ok"] = not any(n.startswith("stopped at") for n in notes)
    return out


def nightly_due(p):
    """True when a nightly `sampo scan --full` can do something: this project's tree is one the user said yes to and an
    engine of the registry is on PATH (a look-up only: nothing runs, so the night's job list costs nothing for a tree that
    has none)."""
    import shutil
    from sampo import prove
    try:
        root = os.path.realpath(p.root)
        env = find._tool_env(root)
        return prove.trusted(root) and any(shutil.which(r["argv"][0], path=env["PATH"]) for r in ENGINES)
    except OSError:
        return False


def _resolve(led, engine, current, now, files=None):
    """Mark every open finding of `engine` that a whole run (or, with `files`, a run over those files) no longer reports as
    fixed. Returns how many."""
    n = 0
    for fp, row in led["findings"].items():
        if isinstance(row, dict) and row.get("engine") == engine and not row.get("fixed_at") and fp not in current \
                and (files is None or row.get("file") in files):
            row["fixed_at"] = now
            n += 1
    return n


def open_rows(led):
    """[(fingerprint, row)] of the findings neither fixed nor suppressed."""
    return [(fp, r) for fp, r in led["findings"].items()
            if isinstance(r, dict) and not r.get("fixed_at") and fp not in led["suppressed"]]


def gate(pdir):
    """T-10526. Evaluate the published ledger snapshot only. No engine, project code or ledger writes."""
    path = ledger_path(pdir)
    try:
        if os.path.islink(os.path.dirname(path)):
            raise ScanError("refusing a linked findings folder")
        with c.open_regular(path) as f:
            led = _decode(path, f.read(LEDGER_BYTES + 1))
    except FileNotFoundError:
        return {"ledger": False, "blocking": 0, "findings": []}
    except OSError:
        raise ScanError("the findings ledger cannot be read safely") from None

    baseline = _baseline(led)
    if led["version"] != 1 or (led["baseline"] is not None and not isinstance(led["baseline"].get("fingerprints"), list)):
        raise ScanError("invalid findings ledger version or baseline")
    for fp, row in led["findings"].items():
        if (not FP.fullmatch(fp) or not isinstance(row, dict) or row.get("severity") not in SEVERITIES
                or row.get("fingerprint") != fp or (row.get("fixed_at") and not isinstance(row["fixed_at"], str))):
            raise ScanError("invalid finding in the ledger")
        if fp in led["suppressed"]:
            item = led["suppressed"][fp]
            if not isinstance(item, dict) or not isinstance(item.get("reason"), str) or not item["reason"].strip():
                raise ScanError("invalid suppression in the findings ledger")
    # Never send arbitrary message text, file names, suppression notes or patches to the ship log.
    blocked = sorted((row["severity"], fp) for fp, row in open_rows(led)
                     if fp not in baseline and row["severity"] in ("high", "critical"))
    return {"ledger": True, "blocking": len(blocked),
            "findings": [{"severity": level, "fingerprint": fp} for level, fp in blocked[:SHOWN]]}


def gate_text(report):
    if not report["ledger"]:
        return "No findings ledger"
    if not report["blocking"]:
        return "No new high or critical findings"
    first = report["findings"][0]
    return (f"ship blocked by {report['blocking']} new high or critical finding(s), "
            f"first {first['severity']} {first['fingerprint']}. Review with sampo scan --gate --json")


def _scan_record(led, now, mode, engines, found, new, fixed):
    """One entry of the ledger's scan history (the report's trend and fix rate)."""
    by = dict.fromkeys(SEVERITIES, 0)
    rows = open_rows(led)
    for _, r in rows:
        if r.get("severity") in by:
            by[r["severity"]] += 1
    led["scans"].append({"at": now, "mode": mode, "engines": sorted(engines), "found": found, "new": new, "fixed": fixed,
                         "open": len(rows), "by_severity": by})
    del led["scans"][:-SCANS_MAX]


def run_engines(pdir, root, mode="full", sandbox=False, rows=None, *, _current=None):
    """T-10525: run the registry's engines over root and feed the ledger. mode "full" scans the whole tree, "changed" the
    files that differ from HEAD. Nothing runs unless the tree is trusted (prove.trusted: the user's own yes) or `sandbox`
    (a caller's argument, never a file or a variable); each engine runs through find._run_tool in find._tool_env's
    minimal environment, with no shell. A finding an engine no longer reports (over the whole tree, or the changed files)
    is marked fixed; one that comes back is open again. Returns the report: findings, counts, notes, which engines ran."""
    from sampo import prove
    if mode not in ("full", "changed"):
        raise ScanError(f"unknown scan mode {mode!r}")
    root = os.path.realpath(root)
    rep = {"mode": mode, "ran": [], "fixed": 0, "notes": [], "counts": {"new": 0, "existing": 0, "suppressed": 0},
           "findings": []}
    if not (sandbox or prove.trusted(root)):
        rep["notes"].append(UNTRUSTED)
        return rep
    changed = changed_files(root) if mode == "changed" else None
    env = find._tool_env(root)
    results, have = [], set()
    for row in rows or ENGINES:
        if row.get("instead_of") in have:
            continue
        r = run_engine(row, root, env, changed)
        if r.get("available"):
            have.add(row["name"])
        rep["notes"] += r["notes"]
        if r["ran"]:
            results.append(r)
            if _current is not None and r["ok"] and r["engine"] == row["name"]:
                # Private to this autofix call. Never reconstruct permission from a saved ledger entry.
                _current[r["engine"]] = {f.fingerprint: f for f in r["found"]}
    found = [f for r in results for f in r["found"]]
    now, led_path = c.now(), ledger_path(pdir)
    with c.lock(os.path.dirname(led_path)):
        led = load(led_path)
        before = set(led["findings"])
        if full := merge(led, found, now):
            rep["notes"].append(f"the findings ledger is full: {full} were not added")
        fixed = sum(_resolve(led, r["engine"], {f.fingerprint for f in r["found"]}, now, set(changed) if changed is not None
                             else None) for r in results if r["ok"])
        _scan_record(led, now, mode, [r["engine"] for r in results], len(found), len({f.fingerprint for f in found} - before),
                     fixed)
        save(led_path, led)
        rep.update(report(led, found))
    rep["ran"] = [{"engine": r["engine"], "findings": len(r["found"]), "exit": r["exit"], "ok": r["ok"]} for r in results]
    rep["fixed"] = fixed
    if not results and not any("not installed" in n for n in rep["notes"]):
        rep["notes"].append("no engine applies to this tree")
    rep["notes"] = rep["notes"][:NOTES_MAX * 3]
    return rep


# ---------------------------------------------------------------- T-12190: the land gate's secret scan

HUNK = re.compile(r"@@ -\d+(?:,(\d+))? \+(\d+)(?:,(\d+))? @@")


def _diff_path(x):
    """The path of a diff's "+++ " header without its b/ prefix; None for /dev/null. git adds a tab after a name that
    holds a space (outside any quotes), so that tab goes first; a quoted path is C-unquoted."""
    x = x.rstrip("\t")
    if x.startswith('"') and x.endswith('"') and len(x) >= 2:
        x = codecs.escape_decode(x[1:-1].encode("utf-8"))[0].decode("utf-8", "replace")
    return x[2:] if x.startswith("b/") else None


def added_lines(root, base, tip):
    """T-12190: {file: {line, ...}} of the lines base..tip adds (git diff -U0; no renames, so a moved file counts whole),
    or None when git cannot say. A content line that starts with "+++ " is an addition, not a header: the hunk's counts
    say where a hunk's body ends. The diff is read with the commit gate's options (secrets.DIFF), so the user's git config
    and .gitattributes cannot change its shape (diff.noprefix, binary or textconv files). Only "\\n" ends a line (a \\x0c or
    \\x85 inside an added line is content). A header that names no b/ path, or a diff that ends inside a hunk, is None: a
    file that cannot be read is never a clean file."""
    from sampo import secrets
    out = _git(root, *secrets.DIFF, "diff", *secrets.DIFF_OPTS, "--no-renames", base, tip, "--")
    if out is None or out.returncode:
        return None
    added, cur, old_n, new_n, new_no = {}, None, 0, 0, 0
    for ln in out.stdout.decode("utf-8", "replace").split("\n"):
        if old_n or new_n:  # inside a hunk body (a negative count is a malformed hunk: it stays here, and fails below)
            if ln.startswith("-"):
                old_n -= 1
            elif ln.startswith("+"):
                new_n -= 1
                if cur is not None:
                    added.setdefault(cur, set()).add(new_no)
                new_no += 1
            elif ln.startswith(" "):
                old_n, new_n, new_no = old_n - 1, new_n - 1, new_no + 1
            continue
        if ln.startswith("diff --git "):
            cur = None
        elif ln.startswith("+++ "):
            cur = _diff_path(ln[4:])
            if cur is None and ln[4:] != "/dev/null":
                return None  # a file's lines cannot be attributed: the scan cannot say it is clean
        elif m := HUNK.match(ln):
            old_n = int(m[1]) if m[1] is not None else 1
            new_no, new_n = int(m[2]), int(m[3]) if m[3] is not None else 1
    if old_n or new_n:  # the diff ended inside a hunk: some added lines are not in it
        return None
    return added


def optional_gitleaks_missing(root):
    """Only an absent optional tool qualifies. An installed engine still has to finish its scan."""
    import shutil
    row = next(r for r in ENGINES if r["name"] == "gitleaks")
    path = find._tool_env(os.path.realpath(root))["PATH"]
    return row["optional"] and not shutil.which(row["argv"][0], path=path)


def builtin_secret_scan(root, base, tip):
    """Use the commit gate's scanner over the exact added lines without checking out a second tree."""
    from sampo import secrets
    out = _git(root, *secrets.DIFF, "diff", *secrets.DIFF_OPTS, "--no-renames", base, tip, "--")
    if out is None or out.returncode or len(out.stdout) > MAX_BYTES:
        return [], "secret scan did not run: missing or oversized diff"
    hits = secrets.scan_diff(out.stdout.decode("utf-8", "replace"))
    return [Finding("sampo", kind, [], "high", name, line, "secret on an added line")
            for name, line, kind in hits], ""


def secret_scan(root, added):
    """T-12190: gitleaks (the registry's row, through run_engine) over root, a tree at the lane's tip, kept to the `added`
    lines ({file: {line}}, see added_lines). Read-only: writes no ledger row. Returns (hits, why): `why` is "" when the
    scan ran, else "secret scan did not run: ..." (gitleaks missing, or its output not read); a hit is a Finding."""
    if not added:
        return [], ""
    row = next(r for r in ENGINES if r["name"] == "gitleaks")
    r = run_engine(row, root, find._tool_env(root), sorted(added))
    if not r.get("available") or not r["ok"]:
        return [], "secret scan did not run: " + ("; ".join(r["notes"]) or "gitleaks wrote no SARIF")[:200]
    return [f for f in r["found"] if f.line in added.get(f.file, ())], ""


# ---------------------------------------------------------------- T-10527: the autofix ladder

FIX_TRIES = 25  # findings a --fix call tries to fix, worst first
FILE_MAX = 20  # SECURITY tasks a --fix call files, worst first (a rerun files the next ones)
FIX_FILE_MAX = 1 << 20  # bytes of a file a fix may edit
_MANIFEST = re.compile(r"(?:requirements[^/]*\.txt|package\.json|go\.mod)$")


def _offset(starts, text, line, col):
    """The offset in text of (line, col), both 1-based; None for a place the file does not have. col None is the end of the line."""
    if line < 1 or line > len(starts):
        return None
    start = starts[line - 1]
    end = (starts[line] - 1 if line < len(starts) else len(text))
    if text[start:end].endswith("\r"):
        end -= 1
    if col is None:
        return end
    return start + col - 1 if 1 <= col <= end - start + 1 else None


def _read_text(path):
    """The text of a regular file under FIX_FILE_MAX, else None (a link, a binary, a big file is no file to edit)."""
    try:
        st = os.lstat(path)
        if not stat.S_ISREG(st.st_mode) or st.st_size > FIX_FILE_MAX:
            return None
        with open(path, encoding="utf-8", newline="") as f:
            return f.read()
    except (OSError, UnicodeDecodeError):
        return None


def _apply_patch(dst, fix):
    """Edit the files under dst by a patch fix's replacements. {file: new text} or an error string."""
    out = {}
    by_file = {}
    for ch in fix.get("changes") or ():
        by_file.setdefault(ch["file"], []).append(ch)
    for rel, chs in by_file.items():
        text = _read_text(os.path.join(dst, rel))
        if text is None:
            return f"{rel} is not an editable file"
        starts = [0] + [i + 1 for i, ch in enumerate(text) if ch == "\n"]
        last = len(text) + 1
        for ch in sorted(chs, key=lambda x: (x["line"], x["col"]), reverse=True):
            a, b = _offset(starts, text, ch["line"], ch["col"]), _offset(starts, text, ch["end_line"], ch["end_col"])
            if a is None or b is None or b < a or b > last:
                return f"the fix names a place {rel} does not have (line {ch['line']})"
            text, last = text[:a] + ch["text"] + text[b:], a
        out[rel] = text
    return out


def _bump(text, base, pkg, was, to):
    """text with one dependency's version moved, or None when the manifest does not pin that package at that version."""
    name = re.escape(pkg)
    if base.startswith("requirements"):
        rx = re.compile(rf"(?im)^(\s*{name}\s*(?:==|~=|>=|<=)\s*){re.escape(was)}(?![\w.])")
    elif base == "package.json":
        rx = re.compile(rf'("{name}"\s*:\s*"[\^~]?){re.escape(was)}(")')
    else:  # go.mod
        v = lambda x: x if x.startswith("v") else "v" + x  # noqa: E731
        rx, was, to = re.compile(rf"(?m)^(\s*(?:require\s+)?{name}\s+){re.escape(v(was))}(?![\w.])"), v(was), v(to)
    new, n = rx.subn(lambda m: m.group(1) + to + (m.group(2) if m.lastindex and m.lastindex > 1 else ""), text)
    return new if n else None


def _apply_bump(dst, fix):
    rel = fix["file"]
    if not _MANIFEST.fullmatch(os.path.basename(rel)):
        return f"no version-bump rule for {rel} (requirements*.txt, package.json and go.mod are covered)"
    text = _read_text(os.path.join(dst, rel))
    if text is None:
        return f"{rel} is not an editable file"
    new = _bump(text, os.path.basename(rel), fix["package"], fix["from"], fix["to"])
    return {rel: new} if new is not None else f"{rel} does not pin {fix['package']} at {fix['from']}"


def _diff(root, files):
    """A unified diff of the files' new texts against root's, as `git apply` reads it."""
    import difflib
    out = []
    for rel, new in sorted(files.items()):
        old = _read_text(os.path.join(root, rel)) or ""
        out += difflib.unified_diff(old.splitlines(True), new.splitlines(True), f"a/{rel}", f"b/{rel}")
    return "".join(x if x.endswith("\n") else x + "\n\\ No newline at end of file\n" for x in out)


def _identities(found):
    """A rescan may shift line numbers. It must preserve the identity and multiplicity of every other finding."""
    return Counter((f.engine, f.rule, f.file, f.message) for f in found)


def _try_fix(root, row, files, tests, env, expected):
    """(outcome, why): the fix applied to a throwaway copy of root, then the finding's engine rescans the copy and the repo's
    tests run on it. Only the targeted finding may disappear. The real tree is never touched here."""
    import shutil
    from sampo import prove
    tmp, dst = prove._copy(root)
    try:
        for rel, text in files.items():
            with open(os.path.join(dst, rel), "w", encoding="utf-8", newline="") as f:
                f.write(text)
        again = run_engine(row, dst, env)
        if not again["ran"] or not again["ok"] or again["engine"] != row["name"]:
            return "discarded", "the rescan of the copy gave no usable answer: " + (again["notes"][-1] if again["notes"] else "?")
        if _identities(again["found"]) != expected:
            return "discarded", "the rescan still reports the finding or changed other findings"
        cmd = tests if tests is not None else next(iter(prove._suites(dst, prove._code(dst))), None)
        if cmd:
            home = os.path.join(tmp, "home")
            os.makedirs(home, exist_ok=True)
            out, err, rc, why = find._run_tool(["sh", "-c", cmd], dst, prove._env(home))
            if why or rc != 0:
                return "discarded", f"the repo's tests fail on the fixed copy ({why or 'exit ' + str(rc)})"
        return "verified", "gone on rescan" + ("" if cmd else "; no tests found to run")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _file_task(p, fp, row, why):
    """The SECURITY task for one finding, filed once (the finding's fingerprint is its key, kept in the ledger row too):
    its CWE, file:line, what the engine said, and a criterion a full rescan proves. (task id, new)."""
    from sampo import eco
    cwe = (" " + ", ".join(row.get("cwes") or [])) if row.get("cwes") else ""
    where = f"{row['file']}:{row['line']}"
    text = (f"Fix {row['rule']} in {where}{cwe}\n"
            f"{row['engine']} reports {row['severity']}: {row['message']}\n"
            f"Location: {where}\nCWE: {', '.join(row.get('cwes') or []) or 'none named'}\nFingerprint: {fp}\n"
            f"No deterministic fix applies ({why}). Done when a full rescan no longer reports it: sampo scan --gone {fp}")
    b, new = eco.capture_once(p, text, "SECURITY", "self", key=f"secscan-finding: {fp}", new=True, budget=False)
    if new:
        b.add_ac(f"a full rescan no longer reports {row['rule']} at {where} ({fp})", f"sampo scan --gone {fp}")
        c.save_brief(p, b)
    return b.id, new


def autofix(p, root, tests=None, apply=False, sandbox=False):
    """T-10527: the ladder over every open finding, worst first. A finding with an engine fix (a SARIF fix patch, or an OSV
    fixed version) gets it applied to a throwaway copy of the tree; the finding's engine rescans the copy and the repo's tests
    (`tests`, a shell command, else the repo's own suite) run on it. A fix that leaves the finding in place, or that breaks
    the tests, is discarded and the real tree is never touched; one that holds is kept as a patch under
    secscan/fixes/FINGERPRINT.patch, and applied to the real tree only with `apply` (and only to files unchanged since
    the scan). A finding with no fix, or whose fix was discarded, is filed as one SECURITY task (its CWE, file:line, a
    rescan-proves-gone criterion), once however often this runs. The tree is rescanned first, so the ledger is current."""
    from sampo import prove
    root = os.path.realpath(root)
    current = {}
    first = run_engines(p.dir, root, "full", sandbox=sandbox, _current=current)
    rep = {"mode": "fix", "fixes": [], "filed": [], "notes": list(first["notes"]), "applied": 0}
    if not first["ran"]:
        rep["notes"].append("no engine ran: there is nothing to fix or to file")
        return rep
    led_path = ledger_path(p.dir)
    with c.lock(os.path.dirname(led_path)):
        led = load(led_path)
    todo = sorted(open_rows(led), key=lambda x: (_ORDER.get(x[1].get("severity"), 9), x[1].get("file", ""), x[1].get("line", 0), x[0]))
    env = find._tool_env(root)
    by_name = {r["name"]: r for r in ENGINES}
    tried, left, touched = 0, [], set()
    for n, (fp, row) in enumerate(todo):
        answers = current.get(row.get("engine"), {})
        answer = answers.get(fp)
        fix, why = None, "no current engine suggestion; review the finding manually"
        if (answer and row.get("origin") == answer.origin == "engine" and answer.engine == row.get("engine")
                and (answer.rule, answer.file, answer.message) == (row.get("rule"), row.get("file"), row.get("message"))):
            fix = answer.fix
        if isinstance(fix, dict):
            if tried >= FIX_TRIES:
                rep["notes"].append(f"{len(todo) - n} findings left past the {FIX_TRIES} tried: run --fix again")
                break
            tried += 1
            erow = by_name.get(row.get("engine"))
            files = _apply_patch(root, fix) if fix.get("kind") == "patch" else _apply_bump(root, fix) if fix.get("kind") == "bump" \
                else "an unknown kind of fix"
            entry = {"fingerprint": fp, "rule": row["rule"], "file": row["file"], "line": row["line"], "kind": fix.get("kind")}
            if isinstance(files, str):
                outcome, why = "discarded", files
            elif touched & set(files):  # an earlier applied fix moved the lines this one was written against
                outcome, why = "deferred", "an earlier fix changed this file: run --fix again"
            elif not erow:
                outcome, why = "discarded", f"{row.get('engine')} is not a registry engine, so no rescan can prove the fix"
            else:
                expected = _identities(f for key, f in answers.items() if key != fp)
                outcome, why = _try_fix(root, erow, files, tests, env, expected)
            if outcome == "verified":
                folder = os.path.join(p.dir, "secscan", "fixes")
                os.makedirs(folder, exist_ok=True)
                entry["patch"] = os.path.join(folder, f"{fp}.patch")
                c.write_atomic(entry["patch"], _diff(root, files), mode=0o600)
                if apply:
                    wrote = _apply_to_tree(root, files)
                    if wrote is True:
                        outcome, touched = "applied", touched | set(files)
                        rep["applied"] += 1
                        del answers[fp]  # later rescans of this engine see the already applied change
                    else:
                        why = f"verified, not applied: {wrote}"
            rep["fixes"].append({**entry, "outcome": outcome, "why": why})
            if outcome in ("verified", "applied", "deferred"):
                continue
        left.append((fp, row, why))
    filed = 0
    for n, (fp, row, why) in enumerate(left):
        if row.get("task"):
            continue
        if filed >= FILE_MAX:
            rep["notes"].append(f"{len(left) - n} findings have no task yet: run --fix again to file the next {FILE_MAX}")
            break
        tid, new = _file_task(p, fp, row, why)
        rep["filed"].append({"fingerprint": fp, "task": tid, "new": new})
        filed += 1
    if rep["filed"]:
        def mark(led, now):
            for x in rep["filed"]:
                if isinstance(led["findings"].get(x["fingerprint"]), dict):
                    led["findings"][x["fingerprint"]]["task"] = x["task"]
        act(p.dir, mark)
    if rep["applied"]:  # the real tree changed: the ledger closes what its rescan no longer reports
        rep["fixed"] = run_engines(p.dir, root, "full", sandbox=sandbox)["fixed"]
    return rep


def _apply_to_tree(root, files):
    """True once every file is written into the real tree, else the reason none was (a file is no longer an editable
    file). The files are only replaced, never created."""
    for rel in files:
        if _read_text(os.path.join(root, rel)) is None:
            return f"{rel} is not an editable file"
    for rel, text in files.items():
        c.write_atomic(os.path.join(root, rel), text)
    return True


def gone(p, root, fp, sandbox=False):
    """(ok, why): a full rescan, then True only when the finding `fp` (one the ledger has seen) is no longer reported. A
    fingerprint the ledger never held is no proof of anything (a typo would pass), and a scan no engine ran in proves nothing."""
    rep = run_engines(p.dir, root, "full", sandbox=sandbox)
    if not rep["ran"]:
        return False, "no engine ran, so nothing proves it gone: " + c.joinmore(rep["notes"], 2, "; ")
    row = load(ledger_path(p.dir))["findings"].get(fp)
    if not isinstance(row, dict):
        return False, f"no finding {_txt(fp, 40)!r} in the ledger: the fingerprint is not one a scan reported"
    if not row.get("fixed_at"):
        return False, f"still reported: {row['rule']} at {row['file']}:{row['line']}"
    return True, "no longer reported"


# ---------------------------------------------------------------- T-10528: the report page

REPORT_ROWS, TREND_POINTS, RECENT_SCANS = 200, 60, 8  # findings listed, scans plotted, scans tabled
_SEV_COLORS = {"critical": ("#b42318", "#ff8a80"), "high": ("#c2410c", "#ffab70"), "medium": ("#a16207", "#f5c451"),
               "low": ("#1d4ed8", "#8ab4ff"), "info": ("#475467", "#a3acba")}
_CSS = """
:root{color-scheme:light dark;--bg:#f7f8fa;--card:#fff;--ink:#1a1f2b;--mute:#5b6475;--line:#dfe3ea;--accent:#1d4ed8;
--ok:#067647;--track:#e8ebf0;%(light)s}
@media (prefers-color-scheme: dark){:root{--bg:#0f131a;--card:#171c26;--ink:#e6e9ef;--mute:#9aa4b5;--line:#2a3140;
--accent:#8ab4ff;--ok:#6ce9a6;--track:#262d3b;%(dark)s}}
@media (prefers-color-scheme: light){:root{color-scheme:light}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.5 system-ui,sans-serif}
main{max-width:1000px;margin:0 auto;padding:20px 16px 48px}h1{font-size:1.4rem;margin:0 0 4px}
h2{font-size:1.05rem;margin:28px 0 10px}.sub{color:var(--mute);margin:0 0 18px}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px}
.card{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:12px 14px}
.card b{display:block;font-size:1.6rem;line-height:1.2}.card span{color:var(--mute);font-size:.85rem}
.bar{display:grid;grid-template-columns:78px 1fr 44px;gap:10px;align-items:center;margin:6px 0}
.bar i{display:block;height:14px;border-radius:7px;background:var(--track);overflow:hidden}
.bar i u{display:block;height:100%%;border-radius:7px;text-decoration:none}.bar em{font-style:normal;text-align:right}
.rate{height:12px;border-radius:6px;background:var(--track);overflow:hidden}.rate u{display:block;height:100%%;background:var(--ok)}
svg.trend{width:100%%;max-width:760px;display:block;height:auto;background:var(--card);border:1px solid var(--line);border-radius:10px}
svg.trend text{fill:var(--mute);font-size:15px}svg.trend .grid{stroke:var(--line)}svg.trend .line{stroke:var(--accent);fill:none;stroke-width:2}
svg.trend .dot{fill:var(--accent)}.wrap{overflow-x:auto;border:1px solid var(--line);border-radius:10px;background:var(--card)}
table{border-collapse:collapse;width:100%%;min-width:720px}th,td{text-align:left;padding:7px 10px;border-bottom:1px solid var(--line);vertical-align:top}
th{color:var(--mute);font-weight:600;font-size:.8rem}td.n{text-align:right}code{font:12px ui-monospace,monospace;white-space:nowrap}
td.msg{min-width:240px;overflow-wrap:anywhere}
.sev{font-weight:600}.empty{background:var(--card);border:1px dashed var(--line);border-radius:10px;padding:22px;color:var(--mute)}
@media (max-width:520px){main{padding:14px 10px}.bar{grid-template-columns:64px 1fr 36px}}
""" % {"light": "".join(f"--{k}:{v[0]};" for k, v in _SEV_COLORS.items()),
       "dark": "".join(f"--{k}:{v[1]};" for k, v in _SEV_COLORS.items())}


def _e(x):
    import html
    return html.escape(str(x), quote=True)


def _trend_svg(scans):
    """An inline SVG of the open findings after each scan (a line with a dot per scan), or "" for fewer than two scans."""
    pts = [s for s in scans if isinstance(s, dict) and isinstance(s.get("open"), int)][-TREND_POINTS:]
    if len(pts) < 2:
        return ""
    w, h, left, top, bottom = 640, 200, 40, 14, 26
    top_v = max(1, max(s["open"] for s in pts))
    step = (w - left - 14) / (len(pts) - 1)
    xy = [(left + i * step, top + (h - top - bottom) * (1 - s["open"] / top_v)) for i, s in enumerate(pts)]
    line = " ".join(f"{x:.1f},{y:.1f}" for x, y in xy)
    dots = "".join(f'<circle class="dot" cx="{x:.1f}" cy="{y:.1f}" r="3"><title>{_e(s.get("at", ""))}: {s["open"]} open, '
                   f'{_e(s.get("fixed", 0))} fixed</title></circle>' for (x, y), s in zip(xy, pts))
    grid = "".join(f'<line class="grid" x1="{left}" x2="{w - 14}" y1="{y:.1f}" y2="{y:.1f}"/><text x="{left - 6}" y="{y + 4:.1f}" '
                   f'text-anchor="end">{v}</text>' for v, y in ((top_v, top), (0, h - bottom)))
    ends = (f'<text x="{left}" y="{h - 8}">{_e(str(pts[0].get("at", ""))[:10])}</text>'
            f'<text x="{w - 14}" y="{h - 8}" text-anchor="end">{_e(str(pts[-1].get("at", ""))[:10])}</text>')
    return (f'<svg class="trend" viewBox="0 0 {w} {h}" role="img" aria-label="open findings after each scan">{grid}'
            f'<polyline class="line" points="{line}"/>{dots}{ends}</svg>')


def render_report(led, now=None):
    """One self-contained HTML page for a ledger: open findings by severity, a trend of the open count over the past scans,
    the fix rate (findings fixed of all seen), the open findings and the latest scans. No script, no external file; every
    finding text is escaped (it is outside text); dark and light by the reader's setting; a ledger with no findings and no
    scans renders a plain empty state."""
    rows = [(fp, r) for fp, r in led["findings"].items() if isinstance(r, dict)]
    live = [(fp, r) for fp, r in rows if fp not in led["suppressed"]]
    fixed = [r for _, r in live if r.get("fixed_at")]
    open_ = sorted(((fp, r) for fp, r in live if not r.get("fixed_at")),
                   key=lambda x: (_ORDER.get(x[1].get("severity"), 9), str(x[1].get("file")), x[1].get("line", 0)))
    scans = [s for s in led.get("scans", []) if isinstance(s, dict)]
    by = dict.fromkeys(SEVERITIES, 0)
    for _, r in open_:
        by[r["severity"] if r.get("severity") in by else "info"] += 1
    rate = round(100 * len(fixed) / len(live)) if live else 0
    base = _baseline(led)
    head = (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,'
            f'initial-scale=1"><title>Security findings</title><style>{_CSS}</style></head><body><main>'
            f'<h1>Security findings</h1><p class="sub">{_e(now or c.now())} &middot; {len(scans)} scans kept</p>')
    if not rows and not scans:
        return head + ('<div class="empty"><b>No findings yet.</b><br>Nothing has been scanned or ingested. Run '
                       '<code>sampo scan --full</code> to scan this tree with the installed engines, or '
                       '<code>sampo scan --ingest FILE.sarif</code> for an engine&rsquo;s own report.</div></main></body></html>')
    out = [head, '<div class="cards">',
           f'<div class="card"><b>{len(open_)}</b><span>open findings</span></div>',
           f'<div class="card"><b>{len(fixed)}</b><span>fixed</span></div>',
           f'<div class="card"><b>{rate}%</b><span>fix rate (fixed of all seen)</span></div>',
           f'<div class="card"><b>{len(led["suppressed"])}</b><span>suppressed</span></div></div>',
           '<h2>Open by severity</h2>']
    top = max(1, max(by.values()))
    for sev in SEVERITIES:
        out.append(f'<div class="bar"><span class="sev" style="color:var(--{sev})">{sev}</span><i><u style="width:'
                   f'{100 * by[sev] / top:.0f}%;background:var(--{sev})"></u></i><em>{by[sev]}</em></div>')
    out.append(f'<h2>Fix rate</h2><div class="rate" role="img" aria-label="{rate}% fixed"><u style="width:{rate}%"></u></div>')
    chart = _trend_svg(scans)
    out.append("<h2>Trend</h2>" + (chart or '<div class="empty">A trend needs two scans: run <code>sampo scan --full</code> '
                                            'again after a change.</div>'))
    if scans:
        out.append('<h2>Latest scans</h2><div class="wrap"><table><tr><th>when</th><th>mode</th><th>engines</th><th class="n">found'
                   '</th><th class="n">new</th><th class="n">fixed</th><th class="n">open</th></tr>')
        for s in reversed(scans[-RECENT_SCANS:]):
            out.append(f'<tr><td>{_e(s.get("at", ""))}</td><td>{_e(s.get("mode", ""))}</td><td>{_e(", ".join(map(str, s.get("engines") or [])))}'
                       f'</td><td class="n">{_e(s.get("found", 0))}</td><td class="n">{_e(s.get("new", 0))}</td>'
                       f'<td class="n">{_e(s.get("fixed", 0))}</td><td class="n">{_e(s.get("open", 0))}</td></tr>')
        out.append("</table></div>")
    out.append("<h2>Open findings</h2>")
    if not open_:
        out.append('<div class="empty">No open findings.</div>')
    else:
        out.append('<div class="wrap"><table><tr><th>severity</th><th>rule</th><th>where</th><th>CWE</th><th>engine</th>'
                   '<th>status</th><th>message</th></tr>')
        for fp, r in open_[:REPORT_ROWS]:
            sev = r.get("severity") if r.get("severity") in by else "info"
            out.append(f'<tr><td class="sev" style="color:var(--{sev})">{_e(sev)}</td><td><code>{_e(r.get("rule", ""))}</code></td>'
                       f'<td><code>{_e(r.get("file", ""))}:{_e(r.get("line", ""))}</code></td>'
                       f'<td>{_e(", ".join(map(str, r.get("cwes") or [])))}</td><td>{_e(r.get("engine", ""))}</td>'
                       f'<td>{"existing" if fp in base else "new"}</td><td class="msg">{_e(r.get("message", ""))}</td></tr>')
        out.append("</table></div>")
        if len(open_) > REPORT_ROWS:
            out.append(f'<p class="sub">{len(open_) - REPORT_ROWS} more not listed; <code>sampo scan --ingest</code> '
                       f'&hellip; <code>--json</code> lists them all.</p>')
    out.append("</main></body></html>")
    return "".join(out)


def write_report(pdir, path):
    """Write the report page for the project's ledger to `path` (one file, mode 0644: it holds finding text, no secret).
    Returns the path."""
    led_path = ledger_path(pdir)
    with c.lock(os.path.dirname(led_path)):
        led = load(led_path)
    c.write_atomic(path, render_report(led))
    return path


def _render(rep):
    k = rep["counts"]
    rows = [f"{sum(k.values())} findings: {k['new']} new, {k['existing']} existing, {k['suppressed']} suppressed"]
    if rep.get("ran") is not None and "mode" in rep:
        rows.insert(0, f"{rep['mode']} scan: " + (", ".join(f"{r['engine']} {r['findings']}" for r in rep["ran"]) or "no engine ran")
                    + (f"; {rep['fixed']} fixed since" if rep.get("fixed") else ""))
    for f in rep["findings"][:SHOWN]:
        cwe = (" " + ",".join(f["cwes"])) if f["cwes"] else ""
        rows.append(f"  [{f['status']}] {f['severity']}{cwe} {f['engine']} {f['rule']} {f['file']}:{f['line']} "
                    f"{f['fingerprint']}: {f['message']}")
    if len(rep["findings"]) > SHOWN:
        rows.append(f"  ... {len(rep['findings']) - SHOWN} more (--json lists them all)")
    rows += [f"note: {n}" for n in rep["notes"]]
    return "\n".join(rows)


def _render_fix(rep):
    rows = [f"fix: {len(rep['fixes'])} tried, {sum(f['outcome'] in ('verified', 'applied') for f in rep['fixes'])} hold, "
            f"{rep['applied']} applied, {len(rep['filed'])} SECURITY tasks filed"]
    for f in rep["fixes"]:
        rows.append(f"  [{f['outcome']}] {f['rule']} {f['file']}:{f['line']} {f['fingerprint']}: {f['why']}"
                    + (f" (patch: {f['patch']})" if f.get("patch") else ""))
    for x in rep["filed"]:
        rows.append(f"  filed {x['task']} for {x['fingerprint']}" + ("" if x["new"] else " (already filed)"))
    return "\n".join(rows + [f"note: {n}" for n in rep["notes"]])


def cmd_scan(args):
    """sampo scan --ingest FILE.sarif | --full | --changed | --fix [--apply] | --gone FINGERPRINT | --report [PATH] |
    --gate | --baseline | --suppress FINGERPRINT --reason TEXT [--json]"""
    from sampo import cli
    g = lambda k: getattr(args, k, None)  # noqa: E731
    ingest, base, sup, why = args.ingest, args.baseline, args.suppress, args.reason
    actions = [bool(ingest), bool(base), sup is not None, bool(g("full")), bool(g("changed")), bool(g("fix")),
               g("gone") is not None, g("report") is not None, bool(g("gate"))]
    if actions.count(True) != 1 or (why is not None and sup is None) or ((g("apply") or g("tests")) and not g("fix")):
        raise cli.UsageError(f"one action per call: {USAGE}")
    p = cli.resolve(args, create=False) if g("gate") else cli.resolve(args)
    try:
        if g("gate"):
            rep = gate(p.dir)
            cli.out(args, rep, gate_text(rep))
            return int(bool(rep["blocking"]))
        if g("full") or g("changed"):
            rep = run_engines(p.dir, p.root, "changed" if g("changed") else "full")
            cli.out(args, rep, _render(rep))
        elif g("fix"):
            rep = autofix(p, p.root, tests=g("tests"), apply=bool(g("apply")))
            cli.out(args, rep, _render_fix(rep))
        elif g("gone") is not None:
            ok, why_not = gone(p, p.root, g("gone"))
            cli.out(args, {"fingerprint": g("gone"), "gone": ok, "why": why_not}, f"{g('gone')}: {why_not}")
            return 0 if ok else 1
        elif g("report") is not None:
            path = write_report(p.dir, os.path.abspath(g("report")) if g("report") else os.path.join(p.dir, "secscan", "report.html"))
            cli.out(args, {"report": path}, f"report written: {path}")
        elif ingest:
            rep = ingest_file(p.dir, p.root, ingest)
            cli.out(args, rep, _render(rep))
        elif base:
            n = act(p.dir, set_baseline)
            cli.out(args, {"baseline": n}, f"{n} findings marked as the baseline: a finding in it is existing, any other "
                    "is new")
        else:
            if why is None:
                raise ScanError("a suppression needs a reason: --reason TEXT says why this finding is not a problem")
            act(p.dir, lambda led, now: suppress(led, sup, why, now))
            cli.out(args, {"suppressed": sup, "reason": _txt(why, REASON_MAX)},
                    f"{sup} suppressed: hidden from the findings, counted, with its reason kept in the ledger")
    except ScanError as e:
        raise cli.UsageError(str(e))
