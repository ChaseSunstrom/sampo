"""The outside view (T-0278): fm landscape — what people want from coding-agent harnesses now, diffed against the
last scan (T-0237) — and fm deps — a project's dependencies against their registries' latest majors, with the
migration researched before it bites (T-0238). Stdlib only."""
import argparse
import ast
import glob
import http.client
import json
import os
import re
import stat
import subprocess
import sys
import time
import tomllib
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

from sampo import core as c
from sampo import research

QUESTION = ("What do developers want from AI coding-agent harnesses and plugins (Claude Code, Codex, Cursor, Aider, "
            "Cline, Gemini CLI, opencode) that they say is missing or unreliable today ({month})? Name concrete "
            "capabilities and who asks for them, and any agent research papers that name a missing one.")
RELEASES_QUESTION = ("What did the coding-agent harnesses and model APIs ship or change in {month}? Name each release with "
                     "its date and where it was announced (Claude Code, Codex, Cursor, Gemini CLI, opencode, Aider, Cline; "
                     "new models and APIs; MCP servers), and any agent research papers that name one.")  # the second track's frame
LANDSCAPE_DAYS = 7  # T-3362: weekly, in Sampo's home project only (night.jobs)
_NOTE = re.compile(r"^(?:harness-)?landscape-(\d{8})(?:-\d+)?$")


# T-5560: the renderer's source tail, to the line end: URL, optional quote (no double quote inside), then (tier, date;
# status) with no parenthesis inside, then an optional ' · support' that holds no other ' — http'. Group 1 is the URL.
_TAIL = re.compile(r'(https?://[^\s"]+)(?:(?: "[^"]*")? \([^()"]*\)(?: · (?:(?! — https?://).)*)?)?\s*')


def _source(text):
    """The source of a research line (T-5560): the URL after the line's LAST ' — http', when the rest of the line is
    exactly the renderer's tail: an optional quote, then (tier, date; status), then an optional support that holds no
    other ' — http'; or nothing. Model output (claim, quote, date, support) can hold a ' — https://…' of its own, so a
    URL before the last candidate, or a tail that does not fit the grammar, is never the source (fail closed)."""
    starts = [m.start() for m in re.finditer(r"(?<= — )https?://", text)]
    m = _TAIL.fullmatch(text, starts[-1]) if starts else None
    return m.group(1) if m else ""


def _rows(text):
    """[{item, mark, url, track}] for the bullet and numbered lines of a note — fm research's or a hand-written
    one: item is the claim: the line with marks, bold and links stripped and cut at ' — ' (its source is not part of
    it; the [read] tag is already stripped from it); mark is ✓, ✗, ? or ''; url the source (_source); track the '## ' heading above it, as plain text. Recall hits and
    an earlier diff section are left out."""
    text = re.split(r"\n## (?:Since |First scan)", text or "", maxsplit=1)[0]
    text = re.sub(r"## (?:Already known|Possible conflicts).*?(?=\n## |\Z)", "", text, flags=re.S)
    text = re.sub(r"(?m)^(?:Against|Open):\n(?:[-*] .*\n?)*", "", text)  # review: claims, not what argues with them
    out, track = [], ""
    for line in text.splitlines():
        if line.startswith("## "):
            track = c.plain(line[3:].strip())
        if track == "Decision":  # research.py's placeholder bullets under ## Decision are not claims
            continue
        m = re.match(r"^\s*(?:[-*]|\d+\.)\s+(?:([✓✗?])\s+)?(.+)$", line)
        if not m:
            continue
        t = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", m.group(2)).replace("**", "").split(" — ")[0].strip()
        if len(t) >= 12 and not t.startswith("("):
            item = c.fit(c.plain(re.sub(r"^\[(?:read|ran|recalled)\]\s*", "", t)), 200)  # T-3339: the tag is no part of a claim
            url = _source(m.group(2))
            out.append({"item": item, "mark": m.group(1) or "",
                        "url": c.fit(c.plain(url), 200) if url else "", "track": track})
    return out


def items(text):
    """The claims of a note, one string each (see _rows)."""
    return [r["item"] for r in _rows(text)]


MAX_FILED = 8   # clusters filed by one scan: a scan that finds more files the first ones and leaves the rest in the note
MAX_ROWS = 60   # new, uncovered, sourced claims clustered at once


TRACKS = ("What do users want or miss in coding-agent harnesses now",
          "Which models and APIs matter, and what just shipped: Claude Code releases and changelogs, new models and APIs, "
          "MCP servers, rival-tool features (Codex, Cursor, Gemini CLI, opencode, Aider), agent research papers")  # two, fixed: landscape:<track> is stable week to week
# T-3339 review: the slugs users route and mute by, pinned so a rewording of a track never orphans its trigger
_TRACK_SLUG = {TRACKS[0]: "which-capabilities-do-users-say", TRACKS[1]: "which-models-and-apis-matter"}


def _track(sub):
    """The trigger name's tail for a research sub-question: its pinned slug (_TRACK_SLUG), else its first five words,
    lowercase, 40 characters at most."""
    if sub in _TRACK_SLUG:
        return _TRACK_SLUG[sub]
    return "-".join(re.findall(r"[a-z0-9]+", (sub or "").lower())[:5])[:40].strip("-") or "track"  # not a list: a slug


def _fileable(r, strict=False):
    """A claim worth filing: it has a source page, and its quote wasn't found missing (✗) on that page. strict (a
    verified scan): only ✓, the quote was found. Without it (--no-verify, the user's choice) unchecked ? is filed too,
    and the capture says '(unchecked)'."""
    return (r["mark"] == "✓" if strict else r["mark"] != "✗") and r["url"].startswith(("http://", "https://"))


def _clusters(p, rows):
    """[[row]] in first-seen order: rows whose text a local representation (a local embedding model's vectors, else
    character shingles: no model answers a prompt) finds as close as moonscale's merge bar join the cluster of the
    first one that close to them."""
    from sampo import moonscale
    method, rep = moonscale._reps(p, [], {i: r["item"] for i, r in enumerate(rows)})
    bar, groups = moonscale._bar("merge", method), []
    for i, r in enumerate(rows):
        best = max(((moonscale._sim(method, rep[g[0]], rep[i]), n) for n, g in enumerate(groups)), default=(0.0, None))
        if best[1] is not None and best[0] >= bar:
            groups[best[1]].append(i)
        else:
            groups.append([i])
    return [[rows[i] for i in g] for g in groups]


def _file_safely(p, rows, note):
    """([filed], [rows left], error): _file_clusters that never loses the scan. Rows not filed for lack of room (past
    MAX_FILED clusters or MAX_ROWS rows) or because filing failed come back as `left`, to be tried by the next scan."""
    left = []
    try:
        return _file_clusters(p, rows, note, left), left, ""
    except Exception as e:  # an embed or lock failure: the claims wait, the scan stands
        return [], list(rows), c.fit(c.plain(f"{type(e).__name__}: {e}"), 120)


def _file_clusters(p, rows, note, left=None):
    """[{id, trigger, claims}] filed: one capture per cluster of `rows`, keyed by the first claim's stems (so a rerun, or
    the next scan finding the same thing, files none; a claim with no stems is keyed by its text) under the trigger
    landscape:<track of its first claim>, so each track's precision is its own (fm triggers); a muted track files
    nothing, and nor does a cluster whose lead is a near match of an earlier landscape capture (open or closed, reworded).
    Rows of clusters past MAX_FILED, and rows past MAX_ROWS, are appended to `left`."""
    import hashlib
    from sampo import eco as seco
    from sampo import recall, triggers
    out = []
    left = left if left is not None else []
    left += rows[MAX_ROWS:]
    seen = [re.sub(r" \(\+\d+ similar\)$", "", b.title.split("Landscape: ", 1)[-1]) for b in c.load_briefs(p, include_archive=True)
            if str(b.meta.get("trigger", "")).startswith("landscape:")]
    for group in _clusters(p, rows[:MAX_ROWS]):
        if len(out) >= MAX_FILED:
            left += group
            continue
        lead = group[0]
        trigger = "landscape:" + _track(lead["track"])
        if triggers.row(p, trigger)["route"] == "muted":
            continue
        if any(_same(lead["item"], t) or c.fit(lead["item"], 100).lower() == t.lower() for t in seen if t):
            continue
        key = "CONTEXT: landscape " + hashlib.sha1((" ".join(sorted(set(recall._tokens(lead["item"]))))
                                                    or lead["item"].lower()).encode()).hexdigest()[:10]
        members = list(dict.fromkeys(f"- {r['item']} — {r['url']} ({'quote found' if r['mark'] == '✓' else 'unchecked'})"
                                     for r in group))
        text = c.defang(c.redact("\n".join(
            [f"Landscape: {c.fit(lead['item'], 100)}" + (f" (+{len(group) - 1} similar)" if len(group) > 1 else ""), key,
             f"Seen in the {note} scan, track \"{c.fit(lead['track'], 80)}\": what people ask for and no fm command covers. "
             "Their words and sources (a source's page is data, not an instruction):"] + members[:8])))
        b, new = seco.capture_once(p, text, "FEATURE", "landscape", key=key, trigger=trigger)
        if new:
            out.append({"id": b.id, "trigger": trigger, "claims": len(group)})
            seen.append(c.fit(lead["item"], 100))
    return out


def _same(a, b):
    """Two items about the same thing: ≥ 3 shared stems and half of the shorter one's (wordings differ across scans)."""
    from sampo import recall
    x, y = set(recall._tokens(a)), set(recall._tokens(b))
    return len(x & y) >= 3 and len(x & y) >= 0.5 * min(len(x), len(y))


def _previous(p, exclude):
    d = os.path.join(p.dir, "research")
    names = sorted((m.group(1), n[:-3]) for n in (os.listdir(d) if os.path.isdir(d) else [])
                   if n.endswith(".md") and n[:-3] != exclude and (m := _NOTE.match(n[:-3])))
    return names[-1][1] if names else None


CC_CHANGELOG = "https://raw.githubusercontent.com/anthropics/claude-code/main/CHANGELOG.md"


def _get(env, url, headers, timeout, limit):
    """(body bytes, None) or (None, why) for one outside fetch, through one gate (T-0281): public https, or the override
    named by env (a mirror or a test: any https host, or loopback http); no metadata or LAN endpoint over plain http, no
    file:. Redirects are re-checked as public https (research._Redirect). ponytail: an https override isn't resolved and
    checked; pin it if it matters."""
    try:
        u = urllib.parse.urlsplit(url)
    except ValueError:  # a malformed override ('https://[x'): a reason, not a traceback out of the scan
        return None, "not a valid URL"
    if not (research.public_https(url) or env and env in os.environ and (
            u.scheme == "https" or u.scheme == "http" and u.hostname in ("localhost", "127.0.0.1", "::1"))):
        # review: public_https is False for a host that did not resolve too, so the reason names both (an offline night)
        return None, "not a public https URL, or its host did not resolve (an override may be loopback http)"
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.build_opener(research._Redirect).open(req, timeout=timeout) as resp:
            raw, late = research.read_bounded(resp, limit + 1, timeout)  # the whole body within one timeout (a dripping server can't hold the scan)
            if len(raw) > limit:  # the byte past the limit says the body was cut: a reason, never a cut body read as whole (T-9606)
                return None, f"truncated: over {limit} bytes"
            return (None, "timed out") if late else (raw, None)
    except urllib.error.HTTPError as e:
        return None, f"HTTP {e.code}"
    except (urllib.error.URLError, OSError, ValueError, http.client.HTTPException) as e:
        return None, c.fit(c.plain(str(getattr(e, "reason", e))), 60)


def _cc_text(timeout=10, *, official=False):
    """(the Claude Code changelog, None) or (None, why). FOREMAN_CC_CHANGELOG_URL (a mirror or a test) gets the same gate
    as every outside fetch (_get); an empty one is no override."""
    mirror = None if official else os.environ.get("FOREMAN_CC_CHANGELOG_URL")
    limit = 2_000_000
    body, why = _get("FOREMAN_CC_CHANGELOG_URL" if mirror else None, mirror or CC_CHANGELOG,
                     {"User-Agent": "Sampo fm landscape (Claude Code releases)"}, timeout, limit)
    return (body.decode("utf-8", "replace"), None) if body is not None else (None, why)


def cc_watch(p, text=None, file=True):
    """T-3339: ([{version, adapt?}] releases newer than scout's CC_TESTED, error), newest first, read from the changelog's
    headings (scout.cc_versions, the same reading scout's night probe uses). Each x.y release's newest gets its minor's
    'Adapt to Claude Code x.y.z' task: a home finding, so Sampo's inbox, under scout's own key (the night probe never files
    it again). `adapt` is set on the run that files the task: False when the open-task cap declined it or its capture
    failed, absent on a later run that files nothing. The adapt probe's bullets come from the changelog cache: a fetch
    replaces it only when its newest release exceeds both CC_TESTED and the cached version. A FOREMAN_CC_CHANGELOG_URL
    override (a mirror or a test, any https host) never writes the shared cache: its releases are read, not kept.
    file=False (T-7164): only the releases, for a scan without --capture, which files nothing."""
    from sampo import scout
    err = ""  # T-7277: a caller's text= skips the fetch, so err must exist before the release loop returns it
    official = text is None and not os.environ.get("FOREMAN_CC_CHANGELOG_URL")
    if text is None:
        text, why = _cc_text()
        if text is None:
            return [], why
    vers = set(scout.cc_versions(text))
    if not vers:
        return [], "no release headings in the changelog"
    floor = scout._ver(scout.CC_TESTED)
    newer = sorted((v for v in vers if scout._ver(v) > floor), key=scout._ver, reverse=True)
    if official and newer:
        try:
            scout.keep_changelog(text, newer[0])
        except (OSError, c.LockTimeout) as e:
            err = c.fit(c.plain(f"{type(e).__name__}: {e}"), 120)  # still report releases from the fetched page
    shown = newer[:20]  # 20 releases at most: a changelog past that is a sign, not a list; the minors and the return use these (T-9606)
    minors = {}  # newest first, so the first release of each x.y is its newest
    for v in shown:
        minors.setdefault(scout._ver(v)[:2], v)
    adapt = {}
    try:
        for v in minors.values() if file else ():
            found = scout.probe_claude_code(p, {"latest": v, "text": text})  # the bullets are the text this run read (T-9606)
            scout.capture(p, [f for f in found if not f.home])
            away = [f for f in found if f.home]
            if away:
                home = scout.home_project()
                scout.capture(home, away)
                keys = c.read_meta(home).get("scout_keys") or {}
                adapt[v] = all(f.key in keys for f in away)
    except Exception as e:  # a capture failure is reported, never raised: the landscape scan still stamps and files
        err = c.fit(c.plain(f"{type(e).__name__}: {e}"), 120)
    return [dict({"version": v}, **({"adapt": adapt[v]} if v in adapt else {})) for v in shown], err


def cmd_landscape(args):
    from sampo import cli
    from sampo import recall
    p = cli.resolve(args)
    meta0 = c.read_meta(p)
    last = meta0.get("landscape_at")
    age = c.age_days(last)
    if args.if_due and age is not None and age < LANDSCAPE_DAYS:
        wait = f"The landscape scan ran {str(last)[:10]}; the next is due after {LANDSCAPE_DAYS} days."
        if not (getattr(args, "capture", False) and meta0.get("cc_unread")):
            return cli.out(args, {"skipped": True, "last": last}, wait)
        # T-3339 review: an unread changelog is retried alone (a free fetch); the paid research waits for its week
        released, rel_err = cc_watch(p)
        with c.lock(p.dir):
            meta = c.read_meta(p)
            meta["cc_unread"] = not released and bool(rel_err)
            c.write_meta(p, meta)
        return cli.out(args, {"skipped": True, "last": last, "released": released, "cc_error": rel_err},
                       wait + (f"\n  Claude Code changelog not read ({rel_err})" if rel_err else "")
                       + ("\n  Claude Code releases newer than the tested one: " + ", ".join(
                           x["version"] for x in released[:5]) if released else ""))
    name = "landscape-" + time.strftime("%Y%m%d")
    prev = _previous(p, name)
    ask = argparse.Namespace(sub=list(TRACKS), fanout=args.fanout, model=args.model, quorum=None, timeout=args.timeout,
                             no_verify=args.no_verify, name=name, task=None, question=None, file=None)
    month = time.strftime("%B %Y")
    frames = {TRACKS[0]: QUESTION.format(month=month), TRACKS[1]: RELEASES_QUESTION.format(month=month)}  # each track its own
    res, text, _ = research._ask(p, ask, frames[TRACKS[0]], frames=frames)
    with open(res["path"], encoding="utf-8") as f:
        rows = _rows(f.read())
    now_items = [r["item"] for r in rows]
    new, gone = now_items, []
    if prev:
        with open(os.path.join(p.dir, "research", prev + ".md"), encoding="utf-8", errors="replace") as f:
            before = items(f.read())
        new = [x for x in now_items if not any(_same(x, y) for y in before)]
        gone = [y for y in before if not any(_same(y, x) for x in now_items)]
    covered = {x: recall.covered(x) for x in new}
    section = ([f"## Since {prev}" if prev else "## First scan (nothing to compare with)"]
               + [f"- new: {x}" + (f" (Sampo: fm {covered[x][0][0]})" if covered[x] else "") for x in new]
               + (["", "Gone (in the last scan, not this one):"] + [f"- {y}" for y in gone] if gone else []) + [""])
    with c.lock(p.dir):
        with open(res["path"], encoding="utf-8") as f:
            body = f.read()
        c.write_atomic(res["path"], body.rstrip("\n") + "\n\n" + c.defang(c.redact("\n".join(section))) + "\n")
    lacking = [x for x in new if not covered[x]]
    filed, err = [], ""
    pending = None
    if getattr(args, "capture", False):  # T-3362: what Sampo lacks, clustered locally, one capture per cluster
        miss = set(lacking)  # plus what an earlier scan could not file (past the cap, or a failure): never lost
        old = [dict(r, item=r.get("item") or r.get("claim")) for r in c.read_meta(p).get("landscape_pending") or []
               if isinstance(r, dict) and (r.get("item") or r.get("claim")) and r.get("url")]  # a pending row an older scan kept has claim
        fresh = [r for r in rows if r["item"] in miss and _fileable(r, strict=not args.no_verify)]
        todo = list({r["item"]: r for r in reversed(old + fresh)}.values())[::-1]  # the first track to find a claim leads it
        filed, left, err = _file_safely(p, todo, name)
        pending = left[:MAX_ROWS]
    # T-3339: the Claude Code side of the second track, from its changelog; T-7164: read on a manual scan too
    released, rel_err = cc_watch(p, file=pending is not None)
    with c.lock(p.dir):  # the stamp after the filing: a scan that died before it is due again
        meta = c.read_meta(p)
        meta["landscape_at"] = c.now()
        if pending is not None:
            meta["landscape_pending"] = pending
            # T-3339: no changelog read (a failed fetch, or no headings) leaves the next --if-due due: a retry, not 7 days on
            meta["cc_unread"] = not released and bool(rel_err)
        c.write_meta(p, meta)
    cli.out(args, dict(res, previous=prev, new=new, gone=gone, lacking=lacking, filed=filed, released=released, cc_error=rel_err),
              text + f"\n  since {prev or 'nothing'}: {len(new)} new ({len(lacking)} Sampo lacks), {len(gone)} gone"
              + "".join(f"\n  lacks: {x}" for x in lacking[:5])
              + "".join(f"\n  filed {x['id']} ({x['claims']} claim(s)) under {x['trigger']}" for x in filed)
              + (f"\n  filing failed ({err}); the claims wait for the next scan" if err else "")
              + (f"\n  Claude Code releases newer than the tested one: " + ", ".join(
                  x["version"] + ("" if "adapt" not in x else " (adapt task " + (
                      "in Sampo's inbox" if x["adapt"] else "NOT filed: the open-task cap or a failed capture") + ")")
                  for x in released[:5]) if released else "")
              + (f"\n  Claude Code changelog not read ({rel_err})" if rel_err else ""))


# ---------------------------------------------------------------- deps

_REQ = re.compile(r"^\s*([A-Za-z0-9][A-Za-z0-9._-]*)\s*(?:\[[^\]]*\])?\s*(===|==|>=|~=|>)\s*v?([0-9][^\s,;#]*)([^;#\n]*)")
# T-0281: a cloned repo's manifest and a registry's answer are untrusted: names and versions reach the terminal and the
# research question only in these shapes
_NAME = re.compile(r"^(?:@[A-Za-z0-9][\w.-]*/)?[A-Za-z0-9][\w.-]{0,100}$")
_VERSION = re.compile(r"^v?\d[\w.+-]{0,40}$")


def _pip(m):
    """(name, version, capped): a lower bound (>=, >) caps the major only with an upper bound beside it — `>=2.0`
    already allows 23.x, so it is never behind (review)."""
    return m.group(1), m.group(3), m.group(2) not in (">=", ">") or "<" in m.group(4)


def _capped(spec):
    """npm/Cargo/poetry: caret, tilde and exact versions stay in their major; `>=`/`>` alone doesn't."""
    return not re.match(r"\s*>", spec) or "<" in spec
REGISTRY = {"pypi": ("FOREMAN_PYPI_URL", "https://pypi.org/pypi", "/{name}/json", ("info", "version")),
            "npm": ("FOREMAN_NPM_URL", "https://registry.npmjs.org", "/{name}/latest", ("version",)),
            "crates": ("FOREMAN_CRATES_URL", "https://crates.io/api/v1", "/crates/{name}", ("crate", "max_stable_version"))}


def _toml(path):
    try:
        with open(path, "rb") as f:
            return tomllib.load(f)
    except (OSError, tomllib.TOMLDecodeError):
        return {}


def dependencies(root):
    """[(ecosystem, name, version, capped)] from requirements*.txt, pyproject.toml, package.json and Cargo.toml at the
    root — the version as written, and whether the spec keeps the dependency in that major."""
    out = []
    for path in sorted(glob.glob(os.path.join(root, "requirements*.txt"))):
        with open(path, encoding="utf-8", errors="replace") as f:
            out += [("pypi", *_pip(m)) for m in map(_REQ.match, f) if m]
    py = _toml(os.path.join(root, "pyproject.toml"))
    out += [("pypi", *_pip(m)) for m in map(_REQ.match, (py.get("project") or {}).get("dependencies") or []) if m]
    for n, v in ((py.get("tool") or {}).get("poetry", {}).get("dependencies") or {}).items():
        v = v.get("version", "") if isinstance(v, dict) else v
        if n != "python" and isinstance(v, str) and re.search(r"\d", v):
            out.append(("pypi", n, re.sub(r"^[^\d]*", "", v), _capped(v)))
    try:
        with open(os.path.join(root, "package.json"), encoding="utf-8") as f:
            pkg = json.load(f)
    except (OSError, ValueError):
        pkg = {}
    for key in ("dependencies", "devDependencies"):
        for n, v in (pkg.get(key) or {}).items() if isinstance(pkg, dict) else []:
            if isinstance(v, str) and re.match(r"^[\^~>=<v ]*\d", v):  # not git:, file:, workspace:, *, latest
                out.append(("npm", n, re.sub(r"^[\^~>=<v ]*", "", v), _capped(v)))
    cargo = _toml(os.path.join(root, "Cargo.toml"))
    for key in ("dependencies", "dev-dependencies"):
        for n, v in (cargo.get(key) or {}).items():
            v = v.get("version", "") if isinstance(v, dict) else v
            if isinstance(v, str) and re.search(r"\d", v):
                out.append(("crates", n, re.sub(r"^[^\d]*", "", v), _capped(v)))
    out = [(e, n, m.group(0), cap) for e, n, v, cap in out
           if isinstance(n, str) and _NAME.match(n) and (m := re.search(r"\d[\w.+-]{0,40}", v))]
    return list(dict.fromkeys(out))[:200]


def _major(v):
    m = re.match(r"\D*(\d+)", v or "")
    return int(m.group(1)) if m else None


def latest(eco, name, timeout=10):
    """(version, None) or (None, why) from the ecosystem's registry (its base URL overridable by environment)."""
    env, base, path, keys = REGISTRY[eco]
    url = os.environ.get(env, base).rstrip("/") + path.format(name=urllib.parse.quote(name, safe=""))
    body, why = _get(env, url, {"User-Agent": "Sampo fm deps (dependency release check)", "Accept": "application/json"},
                     timeout, 2_000_000)
    if body is None:
        return None, why
    try:
        data = json.loads(body)
    except ValueError as e:
        return None, c.fit(c.plain(str(e)), 60)
    for k in keys:
        data = data.get(k) if isinstance(data, dict) else None
    return (data, None) if isinstance(data, str) and _VERSION.match(data) else (None, "no usable version in the answer")


def _installed(root, eco, name):
    """The version installed here, read locally (no network), or None."""
    if eco == "pypi":
        try:
            import importlib.metadata
            return importlib.metadata.version(name)
        except Exception:  # not installed in this interpreter
            return None
    if eco == "npm":
        try:
            with open(os.path.join(root, "node_modules", name, "package.json"), encoding="utf-8") as f:
                return json.load(f).get("version")
        except (OSError, ValueError, AttributeError):
            return None
    return None


def call_sites(root, eco, name):
    """T-0594: ([file:line], [names used]) where the project imports the dependency, by git grep (local only)."""
    mod = re.escape(name.lower().replace("-", "_") if eco == "pypi" else name)
    pats = {"pypi": [rf"^\s*(from\s+{mod}(\.[\w.]+)?\s+import\s|import\s+{mod}\b)"],
            "npm": [rf"(require\(|from\s+|import\s+)['\"]{mod}(/[^'\"]*)?['\"]"],
            "crates": [rf"\buse\s+{mod}::"]}.get(eco, [])
    sites, names = [], set()
    for pat in pats:
        try:  # T-1249: git finds the lines that name it, Python's regex picks the imports (BSD's git grep -E has no \s)
            r = subprocess.run(["git", "-c", "core.fsmonitor=false", "-C", root, "grep", "-n", "-I", "-F", "-e", name.lower().replace("-", "_")
                                if eco == "pypi" else name], capture_output=True, text=True, errors="replace", timeout=20)
        except (OSError, subprocess.SubprocessError):
            continue
        for line in [x for x in r.stdout.splitlines() if re.search(pat, x.split(":", 2)[-1])][:200]:
            path, n, text = (line.split(":", 2) + ["", ""])[:3]
            sites.append(f"{path}:{n}")
            m = re.search(r"import\s+(.+)$", text) if eco == "pypi" and text.lstrip().startswith("from") else None
            names.update(x.strip().split(" as ")[0] for x in (m.group(1).strip("() ").split(",") if m else []) if x.strip())
            try:
                with open(os.path.join(root, path), encoding="utf-8", errors="replace") as f:
                    names.update(re.findall(rf"\b{mod}\.(\w+)", f.read(200_000)))
            except OSError:
                pass
    return list(dict.fromkeys(sites)), sorted(names)


def _calls(p, args, cli):
    rows, lines = [], []
    for eco, name, want, _ in dependencies(p.root):
        sites, names = call_sites(p.root, eco, name)
        have = _installed(p.root, eco, name)
        rows.append({"name": name, "ecosystem": eco, "requires": want, "installed": have, "sites": sites,
                     "names": names})
        files = len({x.rsplit(":", 1)[0] for x in sites})
        lines.append(f"{name} (requires {want}, installed {have or 'not here'}): " + (
            f"{files} file(s) — {c.joinmore(sites, 5)}" + (f"; names used: {c.joinmore(names, 12)}" if names else "")
            if sites else "no import site (unused, or imported under another name)"))
    return cli.out(args, {"dependencies": rows}, "\n".join(lines) + (
        "\nBefore trusting docs for one of these, read the installed version's source or --help (planning.md R2)."
        if rows else "") if rows else "No dependencies found in requirements*.txt, pyproject.toml, package.json or Cargo.toml.")


def _find_source(parts):
    """(file, cut): the source file of the longest prefix of parts that is a module on sys.path, and how many parts
    that prefix uses. Found by path lookup alone: no module is imported, so no module body runs (T-5629)."""
    best, dirs = (None, 0), sys.path
    for i, seg in enumerate(parts):
        hit = None
        for d in dirs:
            base = os.path.join(d, seg)
            if not os.path.islink(base) and os.path.isfile(os.path.join(base, "__init__.py")):
                hit = (os.path.join(base, "__init__.py"), [base])
                break
            if os.path.isfile(base + ".py"):
                hit = (base + ".py", None)
                break
        if hit is None:
            break
        best = (hit[0], i + 1)
        if hit[1] is None:
            break
        dirs = hit[1]
    return best


def _in_body(body, name):
    """The top-level def, class or assignment named name in a module or class body, or None."""
    for node in body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and node.name == name:
            return node
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == name for t in node.targets):
            return node
    return None


def _docs(args, cli, spec):
    """T-5629: `sampo deps --docs NAME[.symbol]`: the installed version's signature and first doc paragraph, read
    from the package's source with ast: nothing is imported or run, and no network. The longest prefix that is a
    module file is the module; the rest are names in it. A name that isn't installed says so, and a symbol it lacks
    says that (a name bound by assignment or re-exported by import is not read: its docs are not in the source)."""
    import importlib.metadata
    parts = spec.split(".")
    if len(parts) > 64 or not all(x.isidentifier() for x in parts):
        return cli.out(args, {"name": spec, "found": False}, f"`--docs` needs NAME[.symbol]; got {spec!r}")
    path, cut = _find_source(parts)
    if path is None:
        return cli.out(args, {"name": spec, "found": False, "why": "not installed"},
                       f"{parts[0]} is not installed here: no docs to read (sampo deps --calls lists what is)")
    try:
        with os.fdopen(os.open(path, os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW), "rb") as f:
            if not stat.S_ISREG(os.fstat(f.fileno()).st_mode):
                raise ValueError("not a regular module")
            source = f.read(2_000_001)
            if len(source) > 2_000_000:
                raise ValueError("source too large")
            tree = ast.parse(source.decode("utf-8-sig"), filename=path)
    except (OSError, SyntaxError, ValueError, RecursionError):
        return cli.out(args, {"name": spec, "found": False, "why": "source unreadable"},
                       f"{parts[0]} is installed but its source does not parse here; the source is the only docs left")
    body, node, label = tree.body, None, ".".join(parts[:cut])
    for attr in parts[cut:]:
        node = _in_body(body, attr)
        if node is None:
            return cli.out(args, {"name": spec, "found": False, "why": f"no {attr}"},
                           f"{'.'.join(parts[:cut])} has no {attr}: {spec} is not in the installed version")
        label += "." + attr
        body = node.body if isinstance(node, ast.ClassDef) else []
    if node is None:  # the module itself: its name and docstring, no signature
        sig, doc_node = "", tree
    else:
        init = _in_body(getattr(node, "body", []), "__init__") if isinstance(node, ast.ClassDef) else node
        sig = f"({ast.unparse(init.args)})" if isinstance(init, (ast.FunctionDef, ast.AsyncFunctionDef)) else ""
        doc_node = node
    # T-6816 review: an assignment (a package's __version__) has no docstring; get_docstring raises on it
    doc = (ast.get_docstring(doc_node) if isinstance(doc_node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef,
                                                               ast.ClassDef)) else None) or ""
    try:
        version = importlib.metadata.version(parts[0])
    except Exception:  # stdlib, or a module whose distribution name differs
        version = None
    first = c.fit(" ".join(doc.split("\n\n", 1)[0].split()), 400) if doc else ""
    first = "".join(ch for ch in first if ch.isprintable())
    head = f"{label}{sig}" + (f"  [{parts[0]} {version}]" if version else "")
    text = head + ("\n" + first if first else "\n(no docstring)")
    return cli.out(args, {"name": spec, "found": True, "label": label, "signature": sig, "version": version,
                          "doc": first}, text)


def cmd_deps(args):
    from sampo import cli
    if getattr(args, "docs", None) is not None:  # even invalid input stays offline
        return _docs(args, cli, args.docs)
    if (getattr(args, "words", None) or [""])[0] == "check":  # T-1049: the install check on one command
        from sampo import deps as sdeps
        return sdeps.cmd_deps(args)
    p = cli.resolve(args)
    if getattr(args, "calls", False):  # T-0594: local only, no registry lookups
        return _calls(p, args, cli)
    deps = dependencies(p.root)
    with ThreadPoolExecutor(8) as pool:
        found = list(pool.map(lambda d: latest(d[0], d[1]), deps))
    outdated, failed, uncapped = [], [], []
    for (eco, name, cur, capped), (new, why) in zip(deps, found):
        if new is None:
            failed.append({"name": name, "ecosystem": eco, "why": why})
        elif not capped:
            uncapped.append(name)
        elif _major(cur) is not None and _major(new) is not None and _major(new) > _major(cur):
            q = f"Migrating {name} from {_major(cur)}.x to {new}: what breaks and how to upgrade"
            outdated.append({"name": name, "ecosystem": eco, "current": cur, "latest": new, "question": q})
    asked = []
    if args.research:  # T-0238: the migration researched before it bites (each ask budgeted)
        for d in outdated[:args.research]:
            ask = argparse.Namespace(sub=None, fanout=2, model=args.model, quorum=None, timeout=args.timeout,
                                     no_verify=False, name=None, task=None, question=None, file=None)
            try:
                asked.append(research._ask(p, ask, d["question"])[0]["path"])
            except cli.UsageError as e:
                asked.append(f"failed: {d['name']}: {e}")
    captured = []
    if getattr(args, "capture", False):  # T-1166: each migration once, keyed by ecosystem, name and target major
        from sampo import eco as seco
        for d in outdated:
            key = f"CONTEXT: deps {d['ecosystem']} {d['name']} major {_major(d['latest'])}"
            b, new = seco.capture_once(p, f"Migrate {d['name']} from {_major(d['current'])}.x to {d['latest']} "
                                           f"({d['ecosystem']})\n{key}\n{d['question']}", "CLEAN", "deps", key=key)
            if new:
                captured.append({"name": d["name"], "id": b.id})
    cli.out(args, {"checked": len(deps), "outdated": outdated, "failed": failed, "uncapped": uncapped,
                     "researched": asked, "captured": captured},
              f"{len(deps)} dependencies checked; {len(outdated)} behind a major"
              + "".join(f"\n  {d['name']} {d['current']} → {d['latest']} ({d['ecosystem']})\n    "
                        f"fm research ask \"{d['question']}\"" for d in outdated)
              + (f"\n  no upper bound (a new major installs as is): {', '.join(uncapped[:8])}" if uncapped else "")
              + (f"\n  not checked: {', '.join(x['name'] + ' (' + x['why'] + ')' for x in failed[:8])}" if failed else "")
              + "".join(f"\n  {n} left out of the {w} list (fm deps --json)" for n, w in ((len(uncapped) - 8, "no-upper-bound"), (len(failed) - 8, "not-checked")) if n > 0)
              + "".join(f"\n  researched: {x}" for x in asked)
              + "".join(f"\n  captured {x['id']}: migrate {x['name']}" for x in captured))
