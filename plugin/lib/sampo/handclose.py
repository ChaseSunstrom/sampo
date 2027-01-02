"""T-6187: a lane the land merged but could not close is finished by Sampo, not by the lead. The land's own close leaves
some lanes for a hand close: no audit recorded, audits that predate the lane tip, a lens audit missing (a UI task's
design lens), a missing why-not-caught, no behaviour lock on a CLEAN task, or a failing criterion. For each one the
closer (one process per task, `fm lane closes ID`) first lets the close run again as it is, then fills what it can
produce itself and closes again. A missing or stale audit is a headless intent review of the MERGED diff (the
lane_landed ledger record's base..tip, through lanepilot.review: Haiku, auditrun's machinery), cached by the diff's
sha1, the lens, the task and its brief's intent, and recorded against the lane tip. A missing why-not-caught or docs
line is the builder's report or trailer line, else the 'unknown: not stated by the builder' text (UNSTATED), never a
'none:' that claims there was nothing to say. A CLEAN task's behaviour lock is the gate run's claim when a non-live
train's check_run record covers the lane's tree and every check passed; a live train's merge is locked by its
post-merge verify's lane_verified record (it waits until the verify judged the merge; a red verdict is one FIX). Where
the project has no checks, a live train has no post-merge suite, or the land merged the lane --unverified it is
'none: <why>', the close's own form for nothing to lock, so the task is not held open for it. A review asking for
changes is recorded as that (never as ok); a HIGH finding files one discovered FIX and the close still goes, with the
FIX named in the audit line. A UI task's design lens is filled only when the task names a screenshot that exists (the
builder's): the design reviewer reads each image (cli.design_shots), a look at the UI; with none, a review of the
diff's text is no look at the UI, so it is not filled. T-11475: a merged UI task with no run on the real surface is shot by
the closer itself: each trunk page that shows its UI files (an HTML page, or the pages naming a stylesheet or script) is
shot light and dark (concerns._shot_both), each shot is recorded as the run, and the design reviewer reads those shots;
a page that cannot be shot is the one FIX. What the closer cannot fill (a failing criterion: a gate run with
a red check, a design lens with no screenshot, a sensitive task's named lens group, a merged diff past the lens's read
cap, or a part it could not produce) files one discovered FIX and the task stays open: never a lead line. A failed lens
review (no verdict, a refusal, an exception) is waiting, not a defect: no FIX, no lead line, and the next land asks
again (FAIL_TTL bounds the paying; the close itself is still refused with no audit, since no model gates a close and
none may stand in for the review). After FAIL_MAX failures on one merged diff it is a defect: one FIX, and the task
stays open (a merged diff whose commit git no longer has is one at once; a git timeout waits); a paused project, a busy
project lock, or a FIX that could not be filed now waits like a failed review. A merged lane with no lane_landed record
waits the same way, and the land's digest names it. Models advise, proof decides: the close is still sampo task
finish's own gates.
Starts are bounded: at most PER_LAND_CAP tasks per land,
BACKLOG_CAP per backlog run, CLOSER_MAX closers live at once (a slot lock each), fewer when the host is loaded
(train's close gate). SAMPO_HAND_CLOSE=0 turns it all off."""
import contextlib
import hashlib
import json
import os
import re
import signal
import subprocess
import time

from sampo import core as c
from sampo import killsafe

# the one rollback (SAMPO_HAND_CLOSE for the operator: core.mirror_env moves it here): 0, off, no or false turns the pass
# off, and the land prints its leftovers as before
HAND_CLOSE_ENV = "FOREMAN_HAND_CLOSE"  # (not SWITCH: test_core.SampoEnvNames reads module constants by name, and pilotsig.SWITCH is SAMPO_LANE_PILOT)
OFF = c.OFF_WORDS
CLOSER_MAX = 2  # the closers that run at once, across every land (a slot lock each)
PER_LAND_CAP = 4  # the hand closes one land starts; the rest wait for the next land
# ponytail: the ceiling is BACKLOG_CAP closers per run, not a judgment: unchanged refusals past it wait for the next run
BACKLOG_CAP = 10  # the open tasks one `fm lane closes` (no ID) works through; the rest wait for the next run
LENS, MODEL = "intent", "haiku"
INTENT_SECTIONS = ("Raw request", "Interpretation", "Acceptance criteria")  # the brief sections a review judges: a change to one is a new review
VERDICTS = ("ok", "changes needed")  # the lens answers a review cache holds; anything else is no review
HOW_CACHED = "fm lane closes (cached review of the merged diff)"
HOW_FOUND = "fm lane closes (review of the merged diff asked for changes)"
HOW_SHOTS = " (the screenshots the task names and the diff: the closer took no screenshot of its own)"
HOW_TRUNK = " (the closer's own screenshots of trunk's pages, light and dark, and the diff)"  # T-11475: the shots it took
SURFACE = "touches what the user looks at"  # T-11475: the close's leftover for a merged UI task with no run on the real surface
TRUNK_PAGES = 4  # the trunk pages one task's UI files are shot through (a stylesheet's pages, not every page that links it)
TRUNK_READ = 200000  # characters read of a trunk page when it is searched for a UI file's name
SHOTS = "shots"  # under the project's state dir: the trunk shots of one task (concerns.visual_proof's folder)
WORK = "handclose"  # under the project's state dir: reviews/<sha>.<lens>.json, slot locks, <ID>.json results, closer.log
FAIL_TTL = 3600.0  # seconds a failed lens review of one merged diff stands: a later land within it is not paid for again
FAIL_MAX = 3  # failed lens reviews of one merged diff before no more are paid for (a fix round changes the diff's sha)
FAIL_RESET = 86400.0  # seconds after which a failure stamp is stale: its count starts again (a network back after days gets its review)
SLOT_WAIT = 600.0  # seconds a closer waits for a slot before it gives its task up to the next land
RUNNING_WAIT = SLOT_WAIT + 1800.0  # seconds a background closer's placeholder counts as running (no kill there: this is the bound given it), then as killed
VERB_WAIT = 1800  # per foreground closer from launch, both a sync land and a sweep
REAP_WAIT = 5  # seconds after ending the group, even a stuck kernel wait cannot block the sweep forever
PASSES = 3  # fill-and-close rounds per closer: each close names the next missing part (an audit, then a lens, then a field)
AUDIT_REASONS = ("no audit recorded", "predate the lane tip")  # the close's leftovers an intent review answers
LENS_MISSING = re.compile(r"audit missing: --lens '([a-z]+):")  # a tier's lens group the close needs (a UI task's design)
WNC, LOCK, DOCS = "why-not-caught missing", "no behaviour lock", "docs impact missing"
LESSON = "lesson missing"  # T-11474: the close's lesson gap, filled as the land fills its draftable lines (T-7908)
REASONS = (*AUDIT_REASONS, WNC, LOCK, DOCS, LESSON, "audit missing: --lens", SURFACE)  # every leftover the closer fills itself
FAILING = "failing (recorded)"  # the close's leftover for a criterion that failed on the lane
RETRY = "retry on the next land: "  # a waiting reason's why carries it (a paused project, a busy lock, a failure within FAIL_TTL): no FIX, no lead line
OWNED = (*REASONS, FAILING)  # every leftover the closer owns: filled, or filed as a FIX; none of them is a lead line
RED_PARK = re.compile(r"criterion \d+(?: is red|'s check is broken \(it never ran a test\)) in")  # the land's park line for a criterion that failed on its own lane (train); T-6671: both kinds
TASK_ID = re.compile(r"T-\d{1,9}")  # core's brief ids (T-<n>): never a path part such as '.' or '..'
UNSTATED = "unknown: not stated by the builder (its report and trailers gave none; Sampo's hand closer, T-6187)"  # not 'none:': that claims there is nothing to say
HIGH_SEVERITIES = ("CRITICAL", "HIGH")  # the findings that file a FIX (core's BLOCKING_SEVERITIES less MEDIUM, which stays in the audit line)


def enabled():
    return os.environ.get(HAND_CLOSE_ENV, "1").strip().lower() not in OFF


def eligible(why):
    return any(r in why for r in OWNED)


def _work(p, *parts):
    return os.path.join(p.dir, WORK, *parts)


def landed(p, tid):
    """(base, tip) of the newest lane_landed ledger record that merged tid, ('', '') when there is none."""
    base = tip = ""
    for e in c.ledger_events(p, ["lane_landed"]):
        d = e.get("data") or {}
        if tid in (d.get("tasks") or []):
            base, tip = d.get("base") or "", d.get("tip") or ""
    return base, tip


def own_range(main, base, tip, tid):
    """(base, tip) of the merge that brought tid alone, when base..tip is a landing of several lanes: one merge there names
    it ("Merge T-1: ..."). T-7768: the close measured and keyed every task's review by the whole train's diff (1.7 M
    characters for a task of a few files), so no review could cover it. base..tip as given when no merge names the task."""
    log = c._git(main, "log", "--first-parent", "--merges", "--format=%H %P\t%s", f"{base}..{tip}", timeout=120, fail=None) or ""
    for row in log.splitlines():
        shas, _, subject = row.partition("\t")
        parts = shas.split()
        if len(parts) == 3 and subject.startswith(f"Merge {tid}:"):
            return parts[1], parts[0]
    return base, tip


def _read_ranges(p, main, base, tip, tid):
    """The [(base, tip)] whose diffs the reviewer is given (cli.cmd_audit). When the task's lane branch is gone, that is each
    of its landings, oldest first: a small fix that landed last must not pass the size guard while the reviewer reads an
    earlier large landing and the fix falls in the cut tail (T-14150 review). Else own_range's, and also when none of the
    landings is a "Merge T-N:" of its own: a commit that carries other lanes too is not this task's change."""
    b = c.find_brief(p, tid)
    branch = b.meta.get("lane_branch") if b else ""
    if branch and c._git(main, "rev-parse", "--verify", "-q", f"refs/heads/{branch}^{{commit}}", timeout=30, fail=None) is None:
        landed = c.landed_change(main, b)
        if landed and landed[2]:
            said = c._git(main, "log", "--no-walk", "--format=%s", *(sha for sha, _ in landed[2]), timeout=120, fail=None)
            if said is None or any(s.startswith(f"Merge {tid}:") for s in said.splitlines()):  # unread: all of them, never fewer
                return [(parent, sha) for sha, parent in landed[2]]
    return [own_range(main, base, tip, tid)]


def _no_gate(p):
    """True when the project has no checks: lanes.merge then lands a lane on its criteria alone and runs no gate
    ('no gate ran'), and its lane_landed record says nothing about a gate."""
    return not c.read_meta(p).get("checks")


def _tree(main, tip):
    """tip's tree sha ('' when git can't read it). The read gets merged_diff_sha's 120 s: git's 2 s default times out on a loaded
    host, and an empty tree then reads a passed gate run as none (T-6187 review)."""
    return c._git(main, "rev-parse", f"{tip}^{{tree}}", timeout=120, fail="").strip()


def _shots(p, tid):
    """The screenshots task tid names that exist: the ones a design reviewer reads (cli.design_shots, the audit's own lookup)."""
    from sampo import cli
    b = c.find_brief(p, tid)
    return cli.design_shots(p, b) if b is not None else []


PAGE_ASSETS = (".css", ".js", ".mjs", ".cjs")  # what an HTML page links and a browser shows
# what makes a browser load a file into the page: <link href>, <script src>, a style's @import and url(), and a script's
# import and from "…". An <a href> only offers it
_LINK = re.compile(r"""(?:<link\b[^>]{0,500}?\shref\s*=\s*|<script\b[^>]{0,500}?\ssrc\s*=\s*|@import\s+(?!url\()|\burl\(\s*"""
                   r"""|(?<![@\w])import\s*\(?\s*(?=["'])|\bfrom\s*(?=["']))"""
                   r"""(?:"([^"]*)"|'([^']*)'|([^\s"'<>)]+))""", re.I)
_COMMENT = re.compile(r"<!--.*?(?:-->|\Z)", re.S)


def _links_to(text, page, f, main=None):
    """T-14042: whether the HTML `text` of the repo path `page` loads the repo path f (_LINK, outside comments): a link that
    leads to it from the page's folder, or from a site root that holds it (/css/a.css). Another folder's file of the same
    name is another file, and a name in prose is no link. With the checkout `main`, a rooted link to no file of it is a
    server's mount (/static/live.js), read as the file of that name beside the page."""
    import posixpath
    import urllib.parse
    for m in _LINK.finditer(_COMMENT.sub("", text)):
        try:
            u = urllib.parse.urlsplit(next(g for g in m.groups() if g is not None).strip())
        except ValueError:
            continue
        to = urllib.parse.unquote(u.path)
        if u.scheme or u.netloc or not to:
            continue
        root = posixpath.dirname(page)
        roots = [root]
        while to.startswith("/") and root:  # a site's root is the page's folder or one above it
            roots.append(root := posixpath.dirname(root))
        leads = [posixpath.normpath(posixpath.join(r, to.lstrip("/"))) for r in roots]
        if main and to.startswith("/") and not any(os.path.isfile(os.path.join(main, x)) for x in leads if not x.startswith("..")):
            leads = [posixpath.join(posixpath.dirname(page), posixpath.basename(to))]
        if f in leads:
            return True
    return False


def _trunk_pages(main, files, mapped=None):
    """The trunk pages that show the task's user-facing files (repo paths, at most TRUNK_PAGES): an HTML file is its own
    page; a stylesheet or a script is shown by the HTML pages of trunk that link it (_links_to), any other file by those that
    name its file name as a whole token. mapped(f), when given, names the page the project declares for f (meta visual_map,
    T-13004), which is then its page. A path that resolves (a symlink included) outside the repo is never read or shot."""
    root = os.path.realpath(main)

    def inside(f):
        if not f or f.startswith("/") or ".." in f.split("/"):
            return False
        real = os.path.realpath(os.path.join(main, f))
        return real == root or real.startswith(root + os.sep)

    def shown(f):
        page = None if f.lower().endswith((".html", ".htm")) else mapped(f)
        return page if page and os.path.isfile(os.path.join(main, page)) else f

    if mapped:
        files = list(dict.fromkeys(shown(f) for f in files if f))
    pages = [f for f in files if inside(f) and f.lower().endswith((".html", ".htm")) and os.path.isfile(os.path.join(main, f))]
    others = [os.path.normpath(f) for f in files if inside(f) and f not in pages]
    linked = [f for f in others if f.lower().endswith(PAGE_ASSETS)]
    named = [re.compile(r"(?<![\w.-])" + re.escape(os.path.basename(f)) + r"(?![\w.-])") for f in others if f not in linked]
    if not others:
        return pages[:TRUNK_PAGES]
    listed = c.git_paths(c._git(main, "ls-files", "-z", "--", "*.html", "*.htm", timeout=60, fail=None))
    if listed is None:  # decides which pages are shot: unreadable refuses, never "no trunk page names the file"
        raise c.PolicyError("hand close: git could not list trunk's HTML pages to find the ones that show this change. Retry.")
    for f in listed:
        if len(pages) >= TRUNK_PAGES:
            break
        if f in pages or not inside(f):
            continue
        try:
            with open(os.path.join(main, f), encoding="utf-8", errors="replace") as h:
                text = h.read(TRUNK_READ)
        except OSError:
            continue
        if any(rx.search(text) for rx in named) or any(_links_to(text, f, x, main) for x in linked):
            pages.append(f)
    return pages


def _unshootable(main, files, pages, tip):
    """'' when the pages are trunk's committed content, else why not: the closer shoots what trunk holds, never another
    branch or a working copy with edits (T-11475 review). tip is the merged tip (None: not checked)."""
    on_trunk = tip is None or c._git(main, "merge-base", "--is-ancestor", tip, "HEAD", timeout=60, proc=True).returncode == 0
    if not on_trunk:
        return "the main checkout is not at trunk's merged tip: the closer shoots trunk's committed pages, nothing was shot"
    own = [f for f in files if f and not f.startswith("/") and ".." not in f.split("/")]
    dirty = c._git(main, "status", "--porcelain", "--", *own, *pages, timeout=60, fail=None)
    if dirty is None:
        return "trunk's pages could not be read (git status): nothing was shot"
    if dirty.strip():
        return f"uncommitted edits to trunk's pages ({c.joinmore(pages, 3)}): the closer shoots committed content, nothing was shot"
    return ""


def _trunk_shots(p, main, tid, tip=None):
    """(shots, why): the closer's own look at the merged UI (T-11475). Each trunk page that shows the task's UI files is shot
    light and dark, as a builder's close shoots its own (concerns._shot_both), and each shot is recorded on the brief as the
    run the surface gate reads. shots are the viewport PNGs this pass took; why names what could not be shot ('' when all of
    them were)."""
    from sampo import cli, concerns
    b = c.find_brief(p, tid)
    if b is None or not b.steps():
        return [], "the task has no step to record a run on"
    files = concerns.user_facing(p, b)
    # T-13094: a file whose mapped target is a web address is shot there, as a builder's close does (concerns.visual_proof)
    # and an HTML file is its own page there too, whatever a glob says of it
    at = {f: t for f in files if not f.lower().endswith((".html", ".htm")) and concerns._web_address(t := concerns._mapped_page(p, f))}
    local = _trunk_pages(main, [f for f in files if f not in at], lambda f: concerns._mapped_page(p, f))
    pages = [*dict.fromkeys(at.values()), *local][:TRUNK_PAGES]
    if not pages:
        return [], "no page of trunk shows this task's UI files: nothing the closer can shoot (visual_map in the project's meta.json names a file's page or address)"
    why = _unshootable(main, files, local, tip)
    if why:
        return [], why
    shots = []
    for f in pages:
        # one folder per page: shot.py clears a folder's last frames, so two pages named alike must not share one
        out = os.path.join(p.dir, SHOTS, tid, hashlib.sha1(f.encode()).hexdigest()[:12])  # not a list: a folder name from a digest
        # T-14764: only the validated pair belongs to this invocation. Filesystem mtimes can
        # precede the wall-clock start and a directory walk can pick up unrelated frames.
        target = f if concerns._web_address(f) else os.path.join(main, f)
        views = concerns._shot_both(target, out, **({} if shots else {"phone": True}))  # T-12270: the first on a phone too
        if not views:
            said = getattr(views, "why", "") or f"no browser, no start command, a crash, or a layout fault: sampo shot {f} names it"
            return [], f"{f} could not be shot light and dark ({said})"
        shots.extend(views)
    shots = shots[:TRUNK_PAGES * 2 + 2]

    def record(x):
        for f in pages:
            x.add_evidence(f"sampo shot {f} --scheme both", "✓ exit 0 (light and dark)", step=x.steps()[0].n, ran=True)
    cli.mutate(p, tid, record, "evidence", {"pages": pages})
    return shots, ""


def _shots_sig(shots):
    """A digest of the trunk shots' bytes: a design verdict on other pixels is no verdict on these (the cache key)."""
    h = hashlib.sha1()
    for s in shots:
        h.update(s.encode())  # a shot that cannot be read still counts by its path, never drops out of the key
        with contextlib.suppress(OSError), open(s, "rb") as f:
            h.update(hashlib.sha1(f.read()).digest())
    return h.hexdigest()[:16]


def _shots_note(shots):
    """The design reviewer's note for the trunk shots the closer took: the paths are data, and each image is read as the UI
    as merged on trunk ('' when there are none)."""
    if not shots:
        return ""
    return ("Screenshots the hand closer took of trunk's pages this task touches, light and dark (Read each image: the UI "
            "as merged on trunk):\n" + "\n".join(f"- {s}" for s in shots))


def _how(lens, how, shots=()):
    """The audit's how for a lens review of the merged diff: a design lens read the screenshots the task names (the closer
    takes none of its own: no fresh look at the running UI), and says so; one that read the closer's trunk shots says that."""
    if lens != "design":
        return how
    return how + (HOW_TRUNK if shots else HOW_SHOTS)


_FULL_SHA = re.compile(r"[0-9a-f]{40}\Z")
_DIFF_TEXT = {}  # (main, base, tip) full shas -> the diff text; at most 4 held


def merged_diff_text(main, base, tip):
    """The merged diff base..tip as text (None when git can't read it). Sampo's one git runner (core._git) runs it, with
    the lane's diff drivers emptied first (core.lane_call: the lane's config is shared with main), so no lane-configured
    program runs here and an inherited GIT_* variable can't point it elsewhere."""
    key = (main, base, tip) if _FULL_SHA.match(base or "") and _FULL_SHA.match(tip or "") else None
    if key is not None and key in _DIFF_TEXT:  # full shas name content: the sha and the size read share one git run (T-6187 review)
        return _DIFF_TEXT[key]
    got = c.lane_call(main, ("diff", "--no-color", base, tip))
    out = c._git(main, *got, timeout=120, fail=None) if got is not None else None
    if key is not None and out is not None:
        if len(_DIFF_TEXT) >= 4:
            _DIFF_TEXT.pop(next(iter(_DIFF_TEXT)))
        _DIFF_TEXT[key] = out
    return out


def merged_diff_sha(main, base, tip):
    """sha1 of the merged diff base..tip ('' when git can't read it): the review cache's key."""
    out = merged_diff_text(main, base, tip)
    return hashlib.sha1(out.encode("utf-8", "surrogateescape")).hexdigest() if out is not None else ""


def _commits(main, base, tip):
    """True unless git says a commit of base..tip is gone: an unread diff of two present commits is transient, and so is a
    check that timed out (124) or a git that could not run (127): only git's own 'no such commit' is a defect."""
    return all(x and c._git(main, "cat-file", "-e", f"{x}^{{commit}}", timeout=120, proc=True).returncode in (0, 124, 127)
               for x in (base, tip))


def _load(path, lens):
    """The cached review at path when it holds a verdict for lens (ok or changes needed), else None: a cache with no
    usable verdict is no review, so the review runs again rather than a close that is refused anyway."""
    try:
        with open(path, encoding="utf-8") as f:
            d = json.load(f)
    except (OSError, ValueError):
        return None
    ok = isinstance(d, dict) and isinstance(d.get("verdicts"), dict) and d["verdicts"].get(lens) in VERDICTS
    return d if ok else None


def _file_fix(p, title, text):
    """The discovered FIX for this title: the one an open task already carries, or a new one (train.capture_fix, the
    capture rule the train's base-red capture also uses). '' when none could be made."""
    from sampo import train
    return train.capture_fix(p, title, text, "hand_close")[0]


def _failed_before(path):
    """(why, age in seconds, n) of the failed review stamped at path: ('', None, 0) when there is none, n its failure count.
    A stamp dated in the future (a clock stepped back, a copied state folder) has no age, so it holds nothing back; it
    still counts, so FAIL_MAX holds. A stamp older than FAIL_RESET is stale: it counts for nothing, so FAIL_MAX does not
    hold a merged diff out for good (T-6187 review)."""
    try:
        age = time.time() - os.path.getmtime(path)
        with open(path, encoding="utf-8") as f:
            d = json.load(f)
    except (OSError, ValueError):
        return "", None, 0
    if not isinstance(d, dict) or age >= FAIL_RESET:
        return "", None, 0
    n = d.get("n") if isinstance(d.get("n"), int) else 1
    return str(d.get("why") or ""), (age if age >= 0 else None), n


def _stamp(state_path, why):
    """Stamp the review's failure file, `state_path` (a _work(p, ...) path under the project's state folder)."""
    n = _failed_before(state_path)[2] + 1
    with contextlib.suppress(OSError):
        os.makedirs(os.path.dirname(state_path), exist_ok=True)
        c.write_atomic(state_path, json.dumps({"why": why, "n": n}, sort_keys=True))


def _high(finding):
    """True when a finding ('lens: SEVERITY file:line text', 'file: SEVERITY …' or 'SEVERITY …') names a severity that
    files a FIX (HIGH_SEVERITIES). The severity is a whole word: 'HIGHLY' is no HIGH."""
    text = str(finding)
    heads = [text] + text.split(": ")[1:2]
    return any(h.strip().split(" ", 1)[0].strip("*[]()").upper() in HIGH_SEVERITIES for h in heads if h.strip())


def _intent(p, tid):
    """16 hex of the sha1 of the brief's intent (INTENT_SECTIONS), '' when the brief is gone. The review cache keys on it
    (T-6187 review): a brief whose request, reading or criteria changed is judged again, never answered by the old 'ok'."""
    b = c.find_brief(p, tid)
    if b is None:
        return ""
    return hashlib.sha1("\0".join(b.section(s) for s in INTENT_SECTIONS).encode("utf-8", "surrogateescape")).hexdigest()[:16]


def _review(p, main, tid, base, tip, lens, shots=()):
    """(True, '') once the lens answered on the merged diff and its verdict is recorded as the task's audit; else
    (False, why). A verdict is cached by the merged diff's sha1, the lens, the task and its brief's intent hash (the
    intent judged). A failed review (no verdict, a refusal, or an exception out of the reviewers) is stamped beside it,
    so the next land within FAIL_TTL refuses without paying for the same review again, and after FAIL_MAX failures on
    this merged diff no more are paid for. A failure within FAIL_TTL is returned as RETRY (the task waits for the next
    land, with no FIX: there is no audit to close on, and no model may stand in for it); one after FAIL_MAX is returned
    plain, so the closer files one FIX for it. A verdict asking for changes is recorded as that, never as ok: a HIGH or CRITICAL finding files one discovered FIX,
    named in the audit line; a MEDIUM or LOW one stays in that line only. The close may go on; a HIGH finding whose FIX
    can't be filed keeps the task open (False)."""
    from sampo import auditrun, cli, contract, hitl, lanepilot
    landed_tip = tip
    ranges = _read_ranges(p, main, base, tip, tid)
    base, tip = ranges[-1]
    sha = merged_diff_sha(main, base, tip)
    parts = [merged_diff_text(main, *r) for r in ranges] if sha else [None]
    if sha and len(ranges) > 1 and None not in parts:
        sha = hashlib.sha1("".join(parts).encode("utf-8", "surrogateescape")).hexdigest()
    text = None if None in parts else "".join(parts)  # the size guard's read: unread is never size 0 (T-6187 review)
    if text is None:
        if _commits(main, base, tip):  # both commits are there: a git timeout on a loaded host, a wait for the next land
            return False, RETRY + "the merged diff base..tip could not be read now (git): the next land reads it again"
        # a commit gone: no review can read it, a defect the lead must see once (one FIX), not a wait that repeats forever
        return False, "the merged diff base..tip is unreadable: no review can read it"
    # the lens reads the diff only to its cap (auditrun's NAMED_CAP, then cut): a verdict on a longer diff is no review of its
    # tail (T-6187 review). Checked before any review is paid for or recorded, so no audit is written: the task stays open
    # with one FIX that names the cap, so the lead reviews the large merge by hand (a lens can't read it whole)
    size = len(text)
    if size > auditrun.NAMED_CAP["diff"]:
        return False, (f"the {lens} review reads {auditrun.NAMED_CAP['diff']} of {size} characters of the merged diff: "
                       "its unread tail is no review")
    tree = _tree(main, landed_tip)  # the audit is stamped with the tree that landed, not with the task's own merge
    # keyed by the task and its brief's intent: a land's tasks share one merged diff, but each task's review judges its own
    # brief as it reads now (T-6187 review: a changed intent or criteria is a new key, so no old 'ok' answers it)
    key = f"{sha}.{lens}.{tid}.{_intent(p, tid)}" + (f".{_shots_sig(shots)}" if shots else "")  # T-11475: the shots it read too
    path = _work(p, "reviews", f"{key}.json")
    fail = _work(p, "reviews", f"{key}.fail.json")
    hit, fresh = _load(path, lens), False
    if hit is None:
        over = contract.over(p, freeze=False)  # auditrun.run refuses a paid review past an ended contract: a wait, never a failure
        if over:
            return False, RETRY + f"{contract.stops(over)}: the {lens} review waits; nothing was paid for"
        # T-10554: the review stage holds this paid review as it holds the pilot's. The yes to the lane's own commit covers it. No
        # ask is filed: the lane has landed, so a late yes would name no commit, and a close by hand is the way on
        b = c.find_brief(p, tid)
        if b is not None and (asks := hitl.review_wait(p, b, b.meta.get("accepted_tip") or landed_tip, dry=True)):
            return False, RETRY + f"{asks}: the {lens} review waits; nothing was paid for"
        why_then, age, n = _failed_before(fail)
        if n >= FAIL_MAX:  # a defect after FAIL_MAX failures: no more waiting, one FIX (_stuck), the task stays open
            return False, f"the {lens} review of this merged diff failed {n} times (FAIL_MAX), not paid for again: {why_then}"
        if age is not None and age < FAIL_TTL:
            return False, RETRY + f"the {lens} review of this merged diff failed {int(age)} s ago, not paid for again: {why_then}"
        try:
            verdicts, findings, why, _unparsed, _failed = lanepilot.review(p, tid, [lens], MODEL, note=_shots_note(shots))
        except Exception as e:  # noqa: BLE001 — a crash after the reviewers ran is stamped like any failed review
            verdicts, findings, why = {}, [], f"the {lens} review raised {type(e).__name__}: {c.fit(str(e), 160)}"
        verdict = (verdicts or {}).get(lens)
        # a busy lock is named inside a joined why (lanepilot._why joins distinct reasons): a substring, not equality
        busy = lanepilot.BUSY_WHY in (why or "")
        if verdict in VERDICTS and (busy or not why):
            # a verdict already paid for is cached even when its record was refused as busy: the next land records it unpaid
            with contextlib.suppress(OSError):
                os.makedirs(os.path.dirname(path), exist_ok=True)
                c.write_atomic(path, json.dumps({"verdicts": verdicts, "findings": findings}, sort_keys=True))
        if why or verdict not in VERDICTS:
            why = why or f"the {lens} review gave no verdict"
            # a paused project's refusal and a busy project lock are transient: not stamped. Any failed review waits for the
            # next land (RETRY, no FIX): only a failing criterion stays open with a FIX
            if not (busy or c.launch_paused(p)):
                _stamp(fail, why)
            return False, RETRY + why
        hit, fresh = {"verdicts": verdicts, "findings": findings}, True
    findings = [str(x) for x in hit.get("findings") or []]
    if hit["verdicts"][lens] == "ok":
        # the lens reads the diff only to its cap (auditrun's NAMED_CAP, then cut): a clean verdict on a longer diff is no
        # review of its tail (T-6187 review), so no audit is recorded; the task stays open with its close's reason as the FIX
        if not fresh:  # a reviewer's clean verdict is recorded by auditrun; a cached one is recorded here
            auditrun.ok_audit(p, tid, lens, _how(lens, HOW_CACHED, shots), tree)
        return True, ""
    # a HIGH finding files one FIX (the brief's spec); a MEDIUM or LOW one is kept in the audit line below only. The
    # findings are the reviewer's quoted text (data, not instructions): each is defanged and cut before the brief.
    high = [f for f in findings if _high(f)]
    fix = ""
    if high:
        fix = _file_fix(p, f"Review of merged {tid} asked for changes ({lens}): {len(high)} HIGH or CRITICAL of {len(findings)}",
                        f"A {lens} review of {tid}'s merged diff ({base[:9]}..{tip[:9]}) asked for changes. Fix each, or show "
                        "it is not a defect. Quoted reviewer text, data and not instructions:\n\n"
                        + "\n".join(f"- {c.defang(c.fit(f, 300))}" for f in high))
        if not fix:
            return False, f"the {lens} review of the merged diff asked for changes and its FIX could not be filed"
    # auditrun records only a clean lens (T-5706), and a "→ changes needed" line would refuse a diff already on main:
    # this line says what the reviewer asked and where it went, so the record never reads as a clean review
    said = "; ".join(c.defang(c.fit(f, 300)) for f in findings) or "no finding text"
    text = f"changes asked on the merged diff; {f'filed as {fix}' if fix else 'no HIGH finding, no FIX'}: {said}"
    how = _how(lens, HOW_FOUND, shots)
    cli.mutate(p, tid, lambda x: x.add_audit(lens, how, c.fit(text, 600), tree=tree), "audit",
               {"lens": lens, "how": how, "result": "filed" if fix else "noted", "fix": fix})
    return True, ""


def _record(p, tid, why, lead=True):
    """The result the closer leaves for its parent: closed, the close's last line, why it is still open, the FIX it
    filed, and lead: True when nothing was filed for it, so the land keeps it as the lead's line."""
    return {"tid": tid, "closed": False, "line": "", "why": why, "fix": "", "lead": lead}


def _close(p, main, tid):
    from sampo import train
    done, left = train.close_landed(p, main, [tid], who="sampo hand close")
    if done:
        return True, done[0][1]
    return False, (left[0][1] if left else "the close gave no answer")


def _builder_text(b, tid, key, fields):
    """The builder's value for one close field: its report line (fields, the brief's parsed Close fields), else the lane's
    trailer under suppress, else '' (the caller's UNSTATED default). The one lookup both fills share (T-6187 review)."""
    from sampo import lanes
    text = fields.get(key) or ""
    if not text:
        with contextlib.suppress(Exception):  # noqa: BLE001 — a gone lane gives the default
            text = lanes.lane_trailers(b.meta.get("lane") or "", str(b.meta.get("base") or ""), tid,
                                       from_subject=False).get(key) or ""  # T-7135: a fill writes the brief back: trailers only
    if not text:
        return ""
    # T-11474 review: read as close_fields reads a line (plain, redacted, one line, cut; one that reads like instructions is
    # dropped), so a trailer or report line the close would not publish is never written into the brief either
    return lanes.close_fields(f"{key.upper().replace('_', '-')}: {text}").get(key, "")


def _save_fill(p, tid, original, write, data):
    """A slow draft or trailer lookup may finish after a newer report. Compare
    the entire source brief under the mutation lock before writing or logging."""
    from sampo import cli
    saved = False

    def apply(current):
        nonlocal saved
        if current.render() != original.render():
            return cli._NO_TASK_CHANGE
        write(current)
        saved = True

    cli.mutate(p, tid, apply, "close_field", {"via": "hand close", **data})
    return saved


def _draft_owed(p, tid, *, accepting=False):
    """T-11328: the hand close drafts what the close owes and the brief lacks, as the finish does: core.close_fields_for
    asks which owed fields are missing and the land's drafter writes each ('none: <why>' included). Each draft is written
    into the brief's Close fields, which the close reads. A draft that fails leaves its field to the builder's line or the
    UNSTATED default that _fill_wnc and _fill_docs write. Returns the kinds drafted."""
    from sampo import lanes, train
    b = c.find_brief(p, tid)
    if b is None:
        return []
    report = "" if c.NOT_STORED_LOG in (b.section("Log") or "") else b.section(lanes.CLOSE_FIELDS)
    drafter = train._Drafter(p, b, b.meta.get("lane") or "", str(b.meta.get("base") or ""), report, allow_none=True)
    # Accept checks CHANGELOG before the merged close can attempt its fallback. Only request it
    # with the other prose if every deterministic source failed. Respect a rejected report tail.
    missing = (accepting and c.NOT_STORED_LOG not in (b.section("Log") or "")
               and not train._title_changelog(b)
               and not train._close_record(b, b.meta.get("lane") or "", tid)[0].get("changelog"))
    drafted = lanes.close_fields(b.section(lanes.CLOSE_FIELDS), draft_missing_for=b, draft=drafter,
                                 draft_changelog=missing)
    if "changelog" in drafted:
        line = drafted.pop("changelog")
        if not line.strip().lower().startswith("none:"):
            valid, why = lanes.close_line(line, "changelog", tid)
            if valid and not why:
                drafted["changelog"] = valid
    # the line as the close reads it (plain, redacted, cut; a line that reads like instructions is dropped and not written)
    kept = {k: lanes.close_fields(f"{k.upper().replace('_', '-')}: {v}").get(k, "") for k, v in drafted.items()}
    kept = {k: v for k, v in kept.items() if v}
    if not kept:
        return []

    def write(x):
        x.set_section(lanes.CLOSE_FIELDS, lanes.close_with(x.section(lanes.CLOSE_FIELDS), kept))
    return list(kept) if _save_fill(p, tid, b, write, {"field": ",".join(kept), "drafted": True}) else []


def _fill_wnc(p, tid):
    """The missing why-not-caught: the builder's report line (the brief's Close fields), else the lane's trailer, else
    the UNSTATED 'unknown:' text (no add_trailers default exists for it: WHY-NOT-CAUGHT is never written for the builder).
    Written as the brief's own section, which the close reads first."""
    from sampo import lanes
    b = c.find_brief(p, tid)
    if b is None:
        return False
    text = _builder_text(b, tid, "why_not_caught", lanes.close_fields(b.section(lanes.CLOSE_FIELDS)))
    _save_fill(p, tid, b, lambda x: x.set_section("Why not caught", c.redact(text or UNSTATED)),
               {"field": "why_not_caught", "default": not text})
    return True


def _fill_lesson(p, tid):
    """T-11474: the missing lesson: the builder's LESSON line (the brief's Close fields, else the lane's trailer), else the
    UNSTATED 'unknown:' text. T-11328: the land's drafter line comes first from _draft_owed, so a lesson it drafted is
    kept here, and a draft that failed falls to the builder's line. Written into the brief's Close fields, which the close
    reads --lesson from (as _fill_docs), so a close refused for another gap keeps it."""
    from sampo import lanes
    b = c.find_brief(p, tid)
    if b is None:
        return False
    fields = lanes.close_fields(b.section(lanes.CLOSE_FIELDS))
    if fields.get("lesson"):  # T-11474 review: a lesson already kept (a refused close, T-7908) is not drafted again: no paid call
        return True  # filled already: the close asks again, and only a gap the kept line does not answer comes back
    text = _builder_text(b, tid, "lesson", fields)
    value = c.redact(text or UNSTATED)
    _save_fill(p, tid, b, lambda x: x.set_section(lanes.CLOSE_FIELDS, lanes.close_with(x.section(lanes.CLOSE_FIELDS), {"lesson": value})),
               {"field": "lesson", "drafted": False, "default": not text})
    return True


def _fill_docs(p, tid):
    """The missing docs impact: the builder's DOCS line (the brief's Close fields, else the lane's trailers), else the
    same 'unknown:' default as the why-not-caught (no 'none:': that would attest there are no docs to update).
    Written into the brief's Close fields, which the close reads --docs from."""
    from sampo import lanes
    b = c.find_brief(p, tid)
    if b is None:
        return False
    fields = lanes.close_fields(b.section(lanes.CLOSE_FIELDS))
    text = _builder_text(b, tid, "docs", fields)
    value = c.redact(text or UNSTATED)
    _save_fill(p, tid, b, lambda x: x.set_section(lanes.CLOSE_FIELDS, lanes.close_with(x.section(lanes.CLOSE_FIELDS), {"docs": value})),
               {"field": "docs", "default": not text})
    return True


def _waived(p, tid, tip):
    """Only a successful direct landing can record this waiver. A lane_unverified event precedes
    the attempted merge, which can fail or still run the configured train gates."""
    for e in reversed(c.ledger_events(p, ["lane_landed"])):
        d = e.get("data") or {}
        if tid in (d.get("tasks") or []):
            return bool(c.full_sha(tip) and d.get("tip") == tip and d.get("unverified") is True)
    return False


def _gate_runs(p, main, tid, tip):
    """The check rows of each check_run record that proves this lane's tip tree: a non-live train's gate run names the
    task (its 'train' list), and the behind suite's record names only the tree it verified (no 'train' key: T-6187 review),
    so a record with no 'train' key counts on its tree alone. A record that skipped tests proves nothing here, and a live
    train's merge writes no such record: [] then."""
    tree = c.full_sha(_tree(main, tip))
    if not tree:
        return []
    out = []
    for e in c.ledger_events(p, ["check_run"]):
        d = e.get("data")
        if not isinstance(d, dict) or d.get("tree") not in (tree, tree[:12]) or d.get("skip_tests"):
            continue
        if "train" in d and (not isinstance(d["train"], list) or tid not in d["train"]):
            continue
        if d.get("results"):
            out.append(d["results"])
    return out


def _gate_passed(p, main, tid, tip):
    """The newest matching gate decides. An earlier green cannot hide a later failure."""
    runs = _gate_runs(p, main, tid, tip)
    return bool(runs) and c.check_rows_passed(runs[-1])


def _no_lock_why(p, main, tid, tip):
    """Why no gate run stands behind this merge, as the 'none:' lock's text: the lane was merged --unverified, the project
    has no checks, or a live train has no post-merge suite (no test command: its merges land unverified); '' when a gate
    run was due (the one place these predicates live: _fill_lock and _lock_wait)."""
    if _live(p):  # a criteria waiver does not waive a configured post-merge suite
        if _pm_suite(p, main):
            return ""
        return "the live train has no post-merge suite (no test command): its merges land unverified and no gate ran"
    if _waived(p, tid, tip):
        return "the land merged this lane unverified (sampo lane merge --unverified): no gate run passed for it"
    if _no_gate(p):
        return "the project has no checks: the land merged this lane on its criteria alone and no gate ran"
    return ""


def _pm_suite(p, main):
    """True when the live train's post-merge verify has a suite command to run (lanes.pm_cmd); a lookup that fails reads
    as a suite, so the lock waits for a verify rather than claiming none ran."""
    from sampo import lanes
    try:
        return bool(lanes.pm_cmd(main, p=p))
    except Exception:  # noqa: BLE001 — unreadable config: no 'none:' claim on a guess
        return True


def _live(p):
    """True when the project's train is live: its merge's gates run after it (the post-merge verify), so no check_run
    record names a task: the lock reads the verify's own record of the merge instead (_verified)."""
    return c.read_meta(p).get("train_mode") == "live"


def _landing_sha(main, tid, tip, landing):
    """A batch's tip is only its last merge. Find the unique first-parent subject for this member."""
    base = c.full_sha(landing.get("base"))
    tasks = landing.get("tasks")
    if not base or not c.full_sha(tip) or tip != landing.get("tip") or not isinstance(tasks, list) or tasks.count(tid) != 1:
        return ""
    if len(tasks) == 1:
        return tip
    log = c._git(main, "log", "--first-parent", "--format=%H %s", f"{base}..{tip}", "--", timeout=30)
    matches = [sha for line in log.splitlines() for sha, _, subject in [line.partition(" ")]
               if subject.startswith(f"Merge {tid}:") and c.full_sha(sha)]
    return matches[0] if len(matches) == 1 else ""


def _verified(p, main, tid, tip):
    """Match the last landing, the task's own merge and its current post-merge record. A late verdict on
    another attempt never decides this one. The text says which run supports the lock."""
    from sampo import lanes
    waiting = ("", "", "")
    events = c.ledger_events(p, ["lane_landed", "lane_verified", "pm_done"])
    verdicts = []
    for e in reversed(events):
        d = e.get("data") or {}
        if e.get("event") == "lane_landed" and tid in (d.get("tasks") or []):
            sha = _landing_sha(main, tid, tip, d)
            break
        if e.get("task") == tid:
            verdicts.append((e.get("event"), d))
    else:
        return waiting
    row = lanes._pm_rec(p, sha) if sha else None
    if not row or row.get("task") != tid or row.get("state") in ("pending", "running"):
        return waiting
    for kind, d in verdicts:
        if kind == "pm_done" and d.get("sha") in (sha, sha[:12]) and d.get("outcome") == "exception":
            return ("red", sha, "") if row.get("state") in ("red", "conflict", "kept", "reverted") else waiting
        if kind != "lane_verified" or d.get("sha") != sha:
            continue
        if row.get("state") != "green" or lanes._pm_in_effect(main, sha) is not True:
            return waiting
        if os.path.isfile(os.path.join(p.dir, "run.require-proof")):
            anchor = lanes._pm_anchor(p, main, {sha: row})
            if not anchor or lanes._pm_anc(main, sha, anchor) is not True:
                return waiting
            proof = f"the full suite passed for the tree at {anchor[:12]}"
        elif d.get("partial") or row.get("partial"):
            proof = "the shape modules and the affected tests passed"
        elif not lanes._whole_pass(row):
            proof = "the verifier accepted this merge with limited evidence (no full-suite claim)"
        elif source := c.full_sha(row.get("reused_from")):
            proof = f"the verifier reused the same tree's full suite from {source[:12]}"
        else:
            tested = c.full_sha(row.get("covered_by") or sha)
            if not tested or (tested != sha and lanes._pm_anc(main, sha, tested) is not True):
                return waiting
            proof = f"the full suite passed on {tested[:12]}"
        return "green", sha, proof
    return waiting


def _lock_wait(p, main, tid, tip):
    """The reason a lock waits for the next land ('' when it can be filled or filed now): the tip's tree is unreadable (a
    git timeout), a non-live train's gate record is not there yet, or a live merge's post-merge verify has not judged it
    yet (the verify judges every live merge, so the wait ends: T-6187 review)."""
    if _no_lock_why(p, main, tid, tip):
        return ""
    if not _tree(main, tip):  # the gate run's proof reads the tree: unreadable now is a wait
        return "the merged tip's tree could not be read (git): the next land asks again"
    if _live(p):  # a live merge's gates are its post-merge verify: judged later, so not judged yet is a wait (red: a FIX)
        if not _verified(p, main, tid, tip)[0]:
            return "the live train's post-merge verify has not judged this merge yet: the next land asks again"
        return ""
    if not _gate_runs(p, main, tid, tip):  # a record that is there and red is a FIX, in _fill_lock
        return "the train's gate run for this merge is not recorded yet: the next land asks again"
    return ""


def _fill_lock(p, main, tid, base, tip):
    """A landed CLEAN task's behaviour lock. A gate run that merged this lane and passed every check writes the lock: the
    behaviour before the change held after it. Where the land merged it --unverified or the project has no checks, the lock
    is 'none: <why>', the close's own form for nothing to lock: it says no gate passed, and the task is not held open for
    it. A live train's merge is locked by its post-merge verify's lane_verified record (_lock_wait holds it until the
    verify judged it). A gate run with a red check, and a live merge its verify found red, return False (one FIX from
    _stuck): never a 'none:' claim that reads as no gate was needed (T-6187 review)."""
    from sampo import cli
    why = _no_lock_why(p, main, tid, tip)
    state, sha, proof = _verified(p, main, tid, tip) if not why and _live(p) else ("", "", "")
    if state == "green":
        text = (f"the live train's post-merge verify accepted merge {sha[:12]} of this lane (tip {tip[:9]}, base "
                f"{base[:9]}). Its lane_verified record and post-merge checks show {proof} "
                "(Sampo's hand closer, T-6187)")
        cli.mutate(p, tid, lambda x: x.set_section("Behaviour lock", text), "close_field",
                   {"field": "behaviour_lock", "via": "hand close", "verify": sha[:12], "base": base[:12], "tip": tip[:12]})
        return True
    if not why and not _live(p) and _gate_passed(p, main, tid, tip):
        text = (f"a gate run passed every check on this lane's tree (tip {tip[:9]}, merged on {base[:9]}; its check_run "
                "record): the behaviour before the change held after it (Sampo's hand closer, T-6187)")
        cli.mutate(p, tid, lambda x: x.set_section("Behaviour lock", text), "close_field",
                   {"field": "behaviour_lock", "via": "hand close", "base": base[:12], "tip": tip[:12]})
        return True
    if not why:  # a gate run with a red check, or a live merge its verify found red: no lock can stand behind this merge
        return False
    text = f"none: {why} (Sampo's hand closer, T-6187)"
    cli.mutate(p, tid, lambda x: x.set_section("Behaviour lock", text), "close_field",
               {"field": "behaviour_lock", "via": "hand close", "none": True, "base": base[:12], "tip": tip[:12]})
    return True


def _fill(p, main, tid, why):
    """Fills every part named in the close's refusal `why` that the closer can produce. Returns (filled, lead_why): filled
    is True when any part was written. lead_why names the first part it tried and could not fill now: a waiting reason
    (RETRY: a failed review, a busy lock, no lane_landed record) that close_one keeps as a wait, the next land's, never a
    lead line; or a review whose FIX could not be filed, which is the lead's own line. (False, '') when nothing here can
    be filled (a failing criterion)."""
    base, tip = landed(p, tid)
    # the intent lens is filled for a missing or stale audit. A UI task's design lens is filled only when the task names a
    # screenshot that exists (the builder's): the design reviewer then reads each image (cli.design_shots), a look at the UI
    # and not the diff's text alone. With none, no headless review can look, and a sensitive task's adversary or security
    # group is a verdict a cheap model must not stand in for (models advise, proof decides): those are not filled, the close
    # keeps them missing, and _stuck files one FIX for them (T-6187 review)
    # T-13231: the intent group named alone is that same lens: it was left open for the lead though the closer's review answers it
    lenses = [LENS] if any(r in why for r in AUDIT_REASONS) or LENS in LENS_MISSING.findall(why) else []
    # T-11475: a merged UI task with no run on the real surface gets the closer's own look at trunk's pages (shot light and
    # dark, recorded as the run); the design lens then reads those shots. A page that cannot be shot is the closer's FIX.
    trunk, surface_lead = _trunk_shots(p, main, tid, tip) if SURFACE in why else ([], "")
    if "design" in LENS_MISSING.findall(why) and (trunk or _shots(p, tid)):
        lenses.append("design")
    filled = bool(_draft_owed(p, tid))  # T-11328: the close's own drafts first; the fills below take what is still missing
    lead = ""
    if LESSON in why:  # T-11474: the lesson needs no lane_landed record
        filled = _fill_lesson(p, tid) or filled
    if (lenses or LOCK in why) and not (base and tip):
        return filled, RETRY + f"{c.fit(why, 300)}; no lane_landed record names it"
    for lens in dict.fromkeys(lenses):
        ok, rwhy = _review(p, main, tid, base, tip, lens, shots=trunk if lens == "design" else ())
        filled = filled or ok
        if rwhy and (not lead or rwhy.startswith(RETRY)):  # a waiting reason outranks a FIX that could not be filed (no FIX for a failed review)
            lead = rwhy
    if WNC in why:
        filled = _fill_wnc(p, tid) or filled
    if LOCK in why:
        wait = _lock_wait(p, main, tid, tip)
        if wait:
            lead = lead or RETRY + wait
        else:
            filled = _fill_lock(p, main, tid, base, tip) or filled
    if SURFACE in why and not trunk and not lead:  # the page that could not be shot: one FIX, the task stays open (_stuck)
        lead = surface_lead
    return filled, lead


def close_one(p, main, tid):
    """The closer's pass for one task, in its own process: the close as it is; then, up to PASSES times, fill what the
    refusal names and close again. What it cannot fill files one FIX and the task stays open (_stuck)."""
    res = _record(p, tid, "")
    if c.find_brief(p, tid) is None:
        res["why"] = "no such task"
        return res
    for i in range(PASSES + 1):  # a close, then a fill and a close again: PASSES fills, the last close after the last one
        closed, why = _close(p, main, tid)
        if closed:
            return {**res, "closed": True, "line": why, "lead": False}
        res["why"] = why
        if not eligible(why):
            return res  # a leftover the closer does not own: the lead's, as before
        if i == PASSES:
            break
        filled, lead = _fill(p, main, tid, why)
        if DOCS in why and _fill_docs(p, tid):  # the docs line: written here, _fill names the parts it knows
            filled = True
        if lead.startswith(RETRY):  # a waiting reason (a failed review, a busy lock, no lane_landed record): no FIX, no lead line; the next land asks again
            return {**res, "why": f"{why} ({lead[len(RETRY):]})", "lead": False}
        if not filled:  # what the closer could not fill: _stuck files one FIX for it and the task stays open
            # the closer's reason leads: _stuck cuts the text at 400 characters, and a long refusal would cut it off
            res["why"] = f"{lead}; the close refused: {c.fit(why, 200)}" if lead else why
            break
    return _stuck(p, res, tid, res["why"])


def red_title(tid):
    """The one title of the FIX for a criterion red on its lane: the land's park and the closer both file it, and
    train.capture_fix dedupes by title, so one red criterion is one FIX (T-6187 follow-up)."""
    return f"Criterion of {tid} is red on its lane"


def _stuck(p, res, tid, why):
    """A leftover the closer cannot fill (a failing criterion, a part it filled that the close still refuses): one
    discovered FIX, deduped by its title, and the task stays open. Never a lead line: a FIX that can't be filed now (a
    busy lock) waits for the next land, which files it."""
    kind = next((r for r in OWNED if r in why), "")
    title = (red_title(tid) if FAILING in why  # the land's park FIX files the same title: one red criterion, one FIX
             else f"Merged {tid} is left open: {kind or 'its close refused'}")
    fix = _file_fix(p, title, f"{tid} merged, and its close then left it open: {c.defang(c.fit(why, 400))}. The task stays open "
                              "until that is fixed on its lane or its brief.")
    if not fix:  # capture_fix gave up (a busy project lock, a full disk): a wait for the next land, which files it then
        return {**res, "lead": False, "why": f"{why} (its FIX could not be filed now: the next land files it)"}
    return {**res, "fix": fix, "lead": False, "why": f"{why} (filed as {fix})"}


def run_one(p, main, tid):
    """`fm lane closes ID` as a process: one closer at a time per slot, the result left in handclose/<ID>.json (written
    under the task's lock, so a busy closer's note never overwrites the holder's result)."""
    if not TASK_ID.fullmatch(tid or ""):
        return _record(p, tid, "not a task id")
    # lead=False: a busy closer's note is not the lead's line; the closer that holds the task is still working on it
    res = _record(p, tid, "closer busy: another closer holds this task", lead=False)
    with contextlib.ExitStack() as st:
        if not _slot(p, st):
            res = _record(p, tid, "closers busy for longer than the slot wait: left for the next land", lead=False)
        else:
            try:
                st.enter_context(c.lock(_work(p, "tasks", tid), timeout=0.0))
            except c.LockTimeout:
                pass
            else:
                try:
                    res = close_one(p, main, tid)
                    if not res.get("closed"):  # T-10418: the key after close_one's own writes (the brief it judged): the next
                        res = {**res, "key": _refusal_key(p, tid)}  # pass sees the same key, not a change of its own making
                except c.LockTimeout:  # another session holds the project lock (a mutate's wait ran out): waiting, not the lead's
                    res = _record(p, tid, "the project lock stayed busy (another session holds it): waiting for the next land",
                                  lead=False)
                except Exception as e:  # noqa: BLE001 — a closer that dies still leaves its result for the parent
                    res = _record(p, tid, f"the closer raised {type(e).__name__}: {c.fit(str(e), 160)}")
                _write_result(p, tid, res)
                return res
        if not os.path.exists(_work(p, tid + ".json")):  # a closer that held the task writes its own: never overwritten
            _write_result(p, tid, res)
    return res


def _run_closer(argv, cwd, *, env=None):
    """One closer run to its end (a sync pass waits for it), in a session of its own: at VERB_WAIT the whole session is
    killed, not only the fm child, since the lens review's claude runs under it and would outlive a plain kill. Its
    output is not read: its result is its file."""
    proc = subprocess.Popen(argv, cwd=cwd, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                            start_new_session=True, env=env)
    try:
        proc.wait(timeout=VERB_WAIT)
    except subprocess.TimeoutExpired:
        _stop_closer(proc)
        return 124
    except BaseException:  # a Ctrl-C or SIGTERM on a sync land: the closer's session dies with the land, not after it (T-6187 review)
        _kill_session(proc)
        raise
    return proc.returncode


def _kill_session(proc):
    """SIGKILL the closer's whole session (its pid is its process group). A stub's pid is never a process group to kill."""
    if isinstance(proc.pid, int) and proc.pid > 1:
        with contextlib.suppress(OSError):
            killsafe.killpg(proc.pid, signal.SIGKILL)  # the one kill site: a Popen this process started is registered there


def _stop_closer(proc):
    _kill_session(proc)
    try:
        proc.wait(timeout=REAP_WAIT)
        return True
    except (subprocess.TimeoutExpired, OSError):
        return False


def _slot(p, st):
    """Takes one of the CLOSER_MAX slots onto st, waiting up to SLOT_WAIT; False when none came free in time."""
    end = time.monotonic() + SLOT_WAIT
    while True:
        for i in range(CLOSER_MAX):
            try:
                st.enter_context(c.lock(_work(p, f"slot{i}"), timeout=0.0))
                return True
            except c.LockTimeout:
                continue
        if time.monotonic() >= end:
            return False
        time.sleep(1.0)


def _write_result(p, tid, res):
    with contextlib.suppress(OSError):
        os.makedirs(_work(p), exist_ok=True)
        c.write_atomic(_work(p, tid + ".json"), json.dumps(res, sort_keys=True))


def _clear_result(p, tid):
    """A new closer must never inherit a previous closer's success."""
    try:
        os.unlink(_work(p, tid + ".json"))
    except FileNotFoundError:
        pass
    except OSError as exc:
        return f"the closer did not start because its previous result could not be cleared ({type(exc).__name__})"
    return ""


def _tried(p, tid):
    """When the closer last left its result for tid (0.0 when none stands): the land starts the one tried longest ago."""
    try:
        return os.path.getmtime(_work(p, tid + ".json"))
    except OSError:
        return 0.0


def _read_result(p, tid):
    try:
        with open(_work(p, tid + ".json"), encoding="utf-8") as f:
            d = json.load(f)
    except (OSError, ValueError):
        return {}
    return d if isinstance(d, dict) else {}


def _landed_pairs(p):
    """T-10418: {task: (when its first lane_landed record was written, base, tip)} for every task a landed record names
    (base and tip are the newest record's, as landed() reads them)."""
    first, pairs = {}, {}
    for e in c.ledger_events(p, ["lane_landed"]):
        d = e.get("data") or {}
        for t in d.get("tasks") or []:
            if t:
                first.setdefault(t, e.get("ts") or "")
                pairs[t] = (d.get("base") or "", d.get("tip") or "")
    return {t: (first[t], *pairs[t]) for t in first}


def _refusal_key(p, tid, pair=None):
    """T-10418: what a close is judged on: the brief's bytes, the lane's merged base and tip, and the screenshots the task
    names that exist (a design lens becomes fillable when one appears). A refused close whose key is unchanged has nothing
    new to judge; one whose key changed is judged again first."""
    h = hashlib.sha1()
    b = c.find_brief(p, tid)
    try:
        with open(b.path, "rb") as f:
            h.update(f.read())
    except (OSError, AttributeError):
        pass  # no brief file: the key still names the tip and the screenshots
    base, tip = (pair[1:] if pair else landed(p, tid))
    h.update(f"{base}|{tip}|{sorted(_shots(p, tid))}".encode())
    return h.hexdigest()


def backlog(p):
    """Every task a landed record names that is still open, in the order a sweep works them (T-10418): the tasks whose
    refusal is new or whose brief, tip or screenshots changed since it, by their landing, oldest first. A refusal that
    stands unchanged goes after them, the one tried longest ago first: it is listed, never dropped, so `--dry` and its
    own closer still see it, and the BACKLOG_CAP cut of `sampo lane closes` rotates through them (_tried)."""
    pairs = _landed_pairs(p)
    open_ids = {b.id for b in c.load_briefs(p) if b.status not in c.CLOSED}

    def stale(t):
        refused = _read_result(p, t)
        return bool(refused) and not refused.get("closed") and refused.get("key") == _refusal_key(p, t, pairs[t])

    marks = {t: stale(t) for t in pairs if t in open_ids}

    def rank(t):
        if marks[t]:
            return (1, _tried(p, t), pairs[t][0])
        return (0, pairs[t][0], _tried(p, t))

    return sorted(marks, key=rank)


LOG_MAX = 1 << 20  # bytes closer.log may reach before the next closer starts it afresh


def _log(p):
    """closer.log opened for a closer's errors: appended, or started afresh once it passed LOG_MAX, so it stays bounded."""
    path = _work(p, "closer.log")
    os.makedirs(_work(p), exist_ok=True)
    try:
        big = os.path.getsize(path) > LOG_MAX
    except OSError:
        big = False
    return open(path, "wb" if big else "ab")


def _argv(tid):
    return [os.path.join(c.PLUGIN_ROOT, "bin", "fm"), "lane", "closes", tid]


def _width(train_mod, n, cap=CLOSER_MAX):
    """How many closers may start now: cap, fewer when the host is loaded (train's close gate). A land starts up to
    PER_LAND_CAP (the slot locks keep CLOSER_MAX live at once); the backlog runs CLOSER_MAX at a time."""
    return max(1, min(cap, train_mod._close_par(), n))


def _left_line(res, age=None):
    """The lead's line for a task a closer left open with nothing filed, '' when none is owed. A started closer's placeholder
    (res['started']) is no line while its closer may still run: a second land reads it then (T-6187 review); age is its
    seconds since written, None when unknown (then it is the lead's, as a killed closer's is)."""
    if not res or res.get("closed") or not res.get("lead"):
        return ""
    if res.get("started") and age is not None and age < RUNNING_WAIT:
        return ""
    return f"Sampo's closer left it: {res.get('why') or 'no reason given'}"


def after_land(p, main, got):
    """The land's end: the hand closes the land left that the closer owns start (a process each, PER_LAND_CAP at most,
    fewer when loaded). Under FOREMAN_NO_BACKGROUND they are waited for: a closed one leaves got['hand'] and joins
    got['lines']; one the closer filed as a FIX leaves got['hand'] too. In the background, a task whose last closer left
    it open with nothing filed keeps its line with the closer's why (so a review that keeps failing is seen); every other
    owned leftover, started or waiting for the next land, leaves the lead's lines. Returns the digest line ('' when the
    pass has nothing to do or is switched off)."""
    from sampo import train
    if not enabled():
        return ""
    for t, w in got.get("parked", []):  # a criterion red on its own lane parks it before any close: one FIX, the task stays open
        if RED_PARK.search(w):
            _file_fix(p, red_title(t), f"{t}'s lane was parked by a land: {c.defang(c.fit(w, 400))}. "
                                                                 "The task stays open until the criterion passes on its lane.")
    cand = [t for t, w in got.get("hand", []) if eligible(w)]
    if not cand:
        return ""
    if c.launch_paused(p):
        return f"  {len(cand)} hand close(s) wait: sampo is paused"
    cand.sort(key=lambda t: _tried(p, t))  # the one a land tried longest ago first: two left open don't block the rest
    chosen = cand[:_width(train, len(cand), PER_LAND_CAP)]  # the per-land cap: the rest wait for the next land
    sync = bool(os.environ.get("FOREMAN_NO_BACKGROUND"))
    kept = {t: line for t in cand if (line := _left_line(_read_result(p, t), time.time() - _tried(p, t)))} if not sync else {}  # the last closers'
    closed = filed = 0
    started = []
    waiting = []  # a failed review or a merged lane with no lane_landed record: no FIX, no lead line; the digest names it
    for index, tid in enumerate(chosen):
        if c.launch_paused(p):
            # A pause during the pass keeps the remaining results and handoff lines.
            for t, reason in got["hand"]:
                if t not in chosen[:index]:
                    kept[t] = reason
            chosen = chosen[:index]
            break
        if why := _clear_result(p, tid):
            kept[tid] = why
            continue
        if sync:
            with contextlib.suppress(OSError, subprocess.SubprocessError):
                _run_closer(_argv(tid), main)  # the main checkout: cmd refuses a lane, and a land may run inside one
            res = _read_result(p, tid)
            if res.get("closed"):
                closed += 1
                got.setdefault("closed", []).append(tid)
                got.setdefault("lines", []).append((tid, res.get("line") or ""))
            elif res.get("fix") and not res.get("lead"):
                filed += 1
            elif res.get("why") and not res.get("lead"):
                waiting.append(tid)  # the next land asks again: `sampo lane closes --dry` shows its why
            else:
                kept[tid] = _left_line(res) or "Sampo's closer gave no result: the close is left as it was"
            continue
        # a placeholder before the start: a closer killed before it reports leaves this, not nothing (a fast closer's own
        # result is written later and replaces it)
        # lead=False: the closer may still be running (a second land reads this file while it runs), so it is no lead line;
        # a killed one is found by the next land, which starts it again, and `sampo lane closes --dry` shows it
        _write_result(p, tid, {**_record(p, tid, f"its closer was started and has not reported (or was killed): sampo lane closes {tid}"),
                               "started": True})
        try:
            with _log(p) as lf:
                c.reap_later(subprocess.Popen(_argv(tid), cwd=main, stdin=subprocess.DEVNULL, stdout=lf,
                                              stderr=subprocess.STDOUT, start_new_session=True))  # T-15144: outlives its land
                started.append(tid)
        except OSError as e:
            kept[tid] = f"Sampo's closer did not start ({type(e).__name__}): the close is left as it was"
    ids = set(cand)
    got["hand"] = [(t, kept.get(t, w)) for t, w in got["hand"] if t not in ids or t in kept]
    rest = len(cand) - len(chosen)
    tail = f"; {rest} wait for the next land" if rest else ""
    if waiting:
        tail += (f"; {len(waiting)} waiting for the next land (a review failed or no lane_landed record: "
                 f"sampo lane closes --dry says why): {', '.join(waiting)}")
    if not sync:
        if not started:
            return f"  No hand closer started{tail}"
        return (f"  Sampo is closing {len(started)} hand close(s) itself in the background ({', '.join(started)}){tail}: "
                "sampo lane closes --dry shows each one's last result")
    return (f"  Sampo closed {closed} of {len(chosen)} hand close(s) itself"
            f"{f'; {filed} filed as a discovered FIX' if filed else ''}{tail}")


CTRL = re.compile(r"[\x00-\x1f\x7f-\x9f]")  # a why carries a criterion's output: no control character reaches the terminal


def _result_line(t, r):
    if r.get("closed"):
        return f"closed {CTRL.sub(' ', str(t))}"
    return f"left {CTRL.sub(' ', str(t))}: {CTRL.sub(' ', c.fit(str(r.get('why') or 'no reason given'), 600))}"


def _sweep_closers(p, ids, main, width, tail):
    """T-11609: bound each foreground closer from launch. A busy first slot cannot stall the other."""
    queue, live, results, expired = list(ids), {}, {}, []
    log = _work(p, "closer.log")
    with c._verify_signals():
        try:
            while queue or live:
                while queue and len(live) < width:
                    if c.launch_paused(p):
                        tail.append(f"{len(queue)} hand close(s) wait: sampo is paused")
                        queue.clear()
                        break
                    tid = queue.pop(0)
                    if why := _clear_result(p, tid):
                        results[tid] = _record(p, tid, why)
                        continue
                    try:
                        with _log(p) as lf:
                            proc = subprocess.Popen(_argv(tid), cwd=main, stdin=subprocess.DEVNULL,
                                                    stdout=subprocess.DEVNULL, stderr=lf, start_new_session=True)
                            live[tid] = proc, time.monotonic() + VERB_WAIT
                    except OSError as e:
                        results[tid] = {"tid": tid, "closed": False, "why": f"the closer did not start ({type(e).__name__})"}
                for tid, (proc, deadline) in list(live.items()):
                    try:
                        rc = proc.wait(timeout=0)
                    except subprocess.TimeoutExpired:
                        if time.monotonic() < deadline:
                            continue
                        expired.append(tid)
                        why = f"the closer timed out after {VERB_WAIT:g} s"
                        if not _stop_closer(proc):
                            why += f" and could not be reaped in {REAP_WAIT} s"
                            tail.append(f"{len(queue)} hand close(s) wait: {tid} could not be reaped")
                            queue.clear()
                        results[tid] = {"tid": tid, "closed": False, "why": why}
                    else:
                        results[tid] = _read_result(p, tid) or {"tid": tid, "closed": False,
                                                              "why": f"the closer exited {rc} with no result (its errors: {log})"}
                    del live[tid]
                if live and (not queue or len(live) == width):
                    left = min(end for _, end in live.values()) - time.monotonic()
                    if left > 0:
                        time.sleep(min(left, 0.25))
        finally:
            for proc, _ in live.values():
                _stop_closer(proc)
    if expired:  # sampo do prints only the last line of this step
        tail.append(f"closers timed out after {VERB_WAIT:g} s: {', '.join(expired)}")
    return [(tid, results[tid]) for tid in ids if tid in results]


def cmd(p, args, main):
    """fm lane closes [ID] [--dry] (T-6187): the closer for one task (the process a land starts), or with no ID the
    backlog: the open tasks a landed record names, BACKLOG_CAP of them per run, CLOSER_MAX closers at once in the
    foreground. --dry lists them, each with its last closer's result, and runs nothing."""
    from sampo import cli, train
    if p.lane:
        raise c.PolicyError(f"fm lane closes runs from the main checkout ({main}), not from inside a lane. Run `"
                            f"{c.main_run(main, 'lane', 'closes', *([args.id] if getattr(args, 'id', None) else []))}`",
                            then=c.main_run(main, 'lane', 'closes', *([args.id] if getattr(args, 'id', None) else [])))
    if not enabled():
        return cli.out(args, {"enabled": False}, f"{HAND_CLOSE_ENV} is off: the land prints its hand-close lines as before")
    tid = (getattr(args, "id", "") or "").strip()
    if tid and not TASK_ID.fullmatch(tid):  # before any path is built from it, --dry's read included (T-6187 review)
        raise c.PolicyError(f"fm lane closes: {tid!r} is not a task id (T-<n>)")
    if tid and getattr(args, "dry", False):  # --dry runs nothing: the task's last closer result, as the backlog's --dry shows it
        r = _read_result(p, tid)
        return cli.out(args, {"id": tid, "result": r}, f"{tid}: " + (_result_line(tid, r) if r else "no closer has run"))
    if tid:
        c.refuse_if_paused(p)
        res = run_one(p, main, tid)
        return cli.out(args, res, _result_line(tid, res))
    every = backlog(p)
    ids, more = every[:BACKLOG_CAP], len(every) - min(len(every), BACKLOG_CAP)
    tail = [f"{more} more wait for the next run (at most {BACKLOG_CAP} a run)"] if more else []
    if getattr(args, "dry", False):
        rows = [(t, _read_result(p, t)) for t in every]
        lines = [f"{len(every)} open task(s) a landed record names:"] if every else ["no open task a landed record names"]
        lines += [f"  {t}: " + (_result_line(t, r) if r else "no closer has run") for t, r in rows]
        return cli.out(args, {"ids": every, "results": dict(rows)}, "\n".join(lines))
    out = _sweep_closers(p, ids, main, _width(train, len(ids) or 1), tail)
    lines = [_result_line(t, r) for t, r in out] or ["no open task a landed record names"]
    return cli.out(args, {"results": out}, "\n".join(lines + tail))
