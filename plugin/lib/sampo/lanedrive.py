"""T-11954: lead-drive mode for the merge stage. `sampo lane mode lead` (default: pilot) takes finished lanes out of the
lane pilot's sweep, so no headless review runs on them; the lead gets them with `sampo lane drive`: the next batch (at most
BATCH_MAX lanes, grouped by the area their first file is in, each diff cut to its share of DIFF_BUDGET, never under DIFF_LANE_MIN). `sampo lane drive
--land IDS --why READ` records the lead's one audit per lane named in that batch and lands them with one quick land
(fastmerge.merge_now, past_review). Builders are untouched: the runner's launch path reads no review mode."""
import re

from sampo import core as c

BATCH_MAX = 10  # lanes one batch prints
DIFF_BUDGET = 24000  # characters of diff text one batch prints, shared by its lanes (each gets max(DIFF_LANE_MIN, DIFF_BUDGET // n))
DIFF_LANE_MIN = 6000  # T-12522: a lane's share never falls below this, so a batch prints up to BATCH_MAX * DIFF_LANE_MIN characters
FILES_SHOWN = 50  # file names one lane's listing prints (text and --json); the rest are counted, not printed
MODES = ("lead", "pilot")  # sampo lane mode lead|pilot: the lead drives the merge stage, or the lane pilot does (default)
_BINARY = re.compile(r"^(?:Binary files .* differ|GIT binary patch)$", re.M)  # a diff git did not print as text


def lead_mode(p):
    """True when the lead drives the merge stage: the pilot sweep lists no lane (lanepilot._awaiting). No meta.json yet
    means the default, the pilot."""
    try:
        return c.read_meta(p).get("review_mode") == "lead"
    except OSError:
        return False


def set_mode(p, mode):
    c.update_meta(p, review_mode=mode)


def _git(main, *args):
    from sampo.lanes import _git as run
    return run(main, *args)


def _trunk(main):
    return _git(main, "rev-parse", "--verify", "-q", "HEAD^{commit}").stdout.strip()


def _files(main, base, tip):
    """The lane's changed paths against trunk, in listing order."""
    out = _git(main, "diff", "--numstat", f"{base}...{tip}").stdout.splitlines()
    return [line.split("\t")[-1] for line in out if line.count("\t") >= 2]


def _area(path):
    """The top-level folder of a path ('plugin/'), or '(root)' for a file at the top."""
    head, sep, _ = path.partition("/")
    return head + "/" if sep else "(root)"


def batch(p, main):
    """The next batch: [(brief, tip, area, files)] for the finished lanes lanes.awaiting_merge lists, at most BATCH_MAX,
    in area order (a lane whose tip is gone is skipped)."""
    from sampo import lanes, train
    briefs = c.load_briefs(p)
    by_id = {b.id: b for b in briefs}
    base = _trunk(main)
    out = []
    for tid in lanes.awaiting_merge(p, briefs):
        b = by_id.get(tid)
        tip = train._lane_tip(main, b) if b is not None else ""
        if not tip:
            continue
        files = _files(main, base, tip)
        out.append((b, tip, _area(files[0]) if files else "(root)", files))
        if len(out) == BATCH_MAX:
            break
    return sorted(out, key=lambda x: (x[2], x[0].id))


def render(items, main, base):
    """The batch as text: one heading per area, then each lane's title, its file list and its diff cut to its share.
    Returns (text, cut): cut is the ids whose diff the share cut, so the lead did not read them whole (T-12522)."""
    if not items:
        return "No finished lane awaits the lead (sampo lane mode lead: the pilot sweep lists none).", set()
    share = max(DIFF_LANE_MIN, DIFF_BUDGET // len(items))
    lines = [f"Lead batch: {len(items)} finished lane(s) (sampo lane drive --land IDS --why READ lands them in one quick "
             "land, one audit each)"]
    cut = set()
    area = None
    for b, tip, a, files in items:
        if a != area:
            area = a
            lines.append(f"== {_safe(area)}")
        # T-12522 review: each name plained (core._git runs quotePath=false), and the list capped at FILES_SHOWN
        # T-13459: every title and file name is plained and defanged before it is printed (an ESC from a committed file
        # or a title is a terminal escape; an instruction-shaped title is data, not a prompt to the lead)
        names = ", ".join(_safe(f) for f in files[:FILES_SHOWN])
        more = f" (+{len(files) - FILES_SHOWN} more)" if len(files) > FILES_SHOWN else ""
        lines.append(f"{b.id} {_safe(b.title)} · {len(files)} file(s): {names}{more}")
        shown = _git(main, "diff", f"{base}...{tip}")
        if shown.returncode:  # T-12522: a diff git could not show is cut, never read as an empty one
            cut.add(b.id)
            lines.append(f"… diff unavailable (git exit {shown.returncode}): git -C {main} diff {base}...{tip}")
            continue
        raw = shown.stdout
        # T-11954: c.plain on each piece, so no ESC, BEL or CR from a committed file reaches the terminal; newlines and tabs stay
        text = "\n".join("\t".join(c.plain(s) for s in line.split("\t")) for line in raw.split("\n"))
        if _BINARY.search(raw):  # T-12522 review: git showed "Binary files … differ", never the bytes: not read whole
            cut.add(b.id)
            text = text[:share] + f"\n… a binary file in this diff was not shown (git -C {main} diff --text {base}...{tip})"
        elif len(text) > share:
            cut.add(b.id)
            text = text[:share] + f"\n… diff cut at {share} of {len(text)} characters (git -C {main} diff {base}...{tip})"
        lines.append(text.rstrip("\n"))
    return "\n".join(lines), cut


def _safe(text):
    """T-13459: text from a brief or a committed file, as it may be printed: plained (no terminal escape), then defanged."""
    return c.defang(c.plain(text))


def _printed_base(entry):
    """The trunk base the lead's batch read a lane's diff against (T-13456); '' for the old shape, which fails closed."""
    return str(entry.get("base") or "") if isinstance(entry, dict) else ""


def _printed(entry):
    """(tip, full) of one lane the last batch printed. lead_batch holds {id: {tip, base, full}}; a bare tip (the old shape)
    counts as not full, so --land refuses it: it fails closed."""
    if isinstance(entry, dict):
        return str(entry.get("tip") or ""), entry.get("full") is True
    return str(entry or ""), False


def _batch_update(p, fn):
    """Read-modify-write of meta's lead_batch under the project lock (T-12522 review): fn(current) returns the new record,
    computed from what is stored now, so another session's write between a read and a write is never lost. Returns it."""
    with c.lock(p.dir):
        meta = c.read_meta(p)
        meta["lead_batch"] = fn(meta.get("lead_batch") or {})
        c.write_meta(p, meta)
        return meta["lead_batch"]


def _batch_read(p):
    """A snapshot of meta's lead_batch, read under the same project lock as _batch_update (T-12541 review)."""
    with c.lock(p.dir):
        return dict(c.read_meta(p).get("lead_batch") or {})


def cmd(p, args, main):
    from sampo import cli
    if p.lane:
        raise c.PolicyError(f"sampo lane drive runs from the main checkout ({main}), not from inside a lane. Run `"
                            f"{c.main_run(main, 'lane', 'drive')}`",
                            then=c.main_run(main, 'lane', 'drive'))
    if getattr(args, "land", None):
        return land(p, args, main)
    base = _trunk(main)
    items = batch(p, main)
    text, cut = render(items, main, base)

    def relist(prev):
        # the tips this batch printed, and whether the lead read each one whole: --land takes only these, and no cut one
        # T-12522: the record is project-wide, so a lane cut for its tip stays cut until a land or a new tip: another session's
        # listing cannot make it whole again. T-12541: the entries of lanes this batch does not print stay, so a second
        # session's drive does not drop the batch a first session printed and has yet to land
        mine = {b.id for b, _, _, _ in items}
        others = [k for k in prev if k not in mine]
        # T-13204: an earlier entry whose brief exists but whose lane no longer waits goes, whether or not this batch printed
        # it; the full awaiting list is read, not the BATCH_MAX lanes printed. An id with no brief stays, as before
        from sampo import lanes
        briefs = c.load_briefs(p) if others else []
        waiting = set(lanes.awaiting_merge(p, briefs)) if others else set()
        known = {b.id for b in briefs}
        record = {k: prev[k] for k in others if k in waiting or k not in known}
        for b, tip, _, _ in items:
            old = prev.get(b.id)
            sticky_cut = isinstance(old, dict) and old.get("tip") == tip and old.get("full") is False
            record[b.id] = {"tip": tip, "base": base, "full": b.id not in cut and not sticky_cut}
        return record

    record = _batch_update(p, relist)
    items_full = {b.id: record[b.id]["full"] for b, _, _, _ in items}
    data = {"batch": [{"id": b.id, "area": a, "files": [_safe(f) for f in files[:FILES_SHOWN]], "files_total": len(files),
                       "full": items_full[b.id]} for b, _, a, files in items],
            "text": text}  # T-12522 review: --json carries the diffs the record calls read, never ids alone
    return cli.out(args, data, text)


def land(p, args, main):
    """T-13430 (review 3): drive's --land merges lanes through fastmerge, so it passes the land stage for the lanes it names,
    and its merges are narrowed to them (hitl.scope_filter)."""
    from sampo import hitl
    ids = list(dict.fromkeys(x for word in args.land for x in word.replace(",", " ").split()))
    if not ids or any(not re.fullmatch(r"T-[0-9]+", tid) for tid in ids):
        raise c.PolicyError("sampo lane drive --land requires task IDs from the last printed batch")
    with hitl.landing(p, ids, "lane drive --land", f"sampo lane drive --land {' '.join(ids)} --why READ") as door:
        door.ask(each=True)
        with door.scope():
            return _land(p, args, main, ids)


def _land(p, args, main, ids):
    """sampo lane drive --land IDS --why READ: one audit per named lane, then one quick land of them all."""
    from sampo import cli, fastmerge
    why = (getattr(args, "why", None) or "").strip()
    if not why:
        raise c.PolicyError("sampo lane drive --land needs --why READ: the lead's one-line read of the batch (logged)")
    printed = _batch_read(p)  # T-12541: read under the lock; the write below re-reads the record under it too
    left = [i for i in ids if i not in printed]
    if not ids or left:
        raise c.PolicyError("sampo lane drive --land takes only ids its last batch printed (sampo lane drive): "
                            + (", ".join(left) or "none named") + "; nothing was merged")
    tips = {i: _printed(printed[i])[0] for i in ids}
    bases = {i: _printed_base(printed[i]) for i in ids}  # the trunk each diff was read against (T-13456)
    # T-12522: a lane whose diff the batch cut was not read whole by the lead, so it is never merged past review (T-13458)
    cut = [i for i in ids if not _printed(printed[i])[1]]
    whole = [i for i in ids if i not in cut]
    read = c.fit(c.redact(why), 200)
    # T-13457: the gate and the action are the same set, and the tips are not compared here, against a read that is not the one
    # merge_now makes: merge_now checks each named lane's printed tip and base under the trunk lock, leaves out (and names)
    # any that moved, and refuses any lane it is told is unread (the cut ones; none reach it from here: defense in depth)
    res = {"merged": [], "refused": {}, "forgiven": [], "judged": {}}
    if whole:
        res = fastmerge.merge_now(p, whole, why, main, past_review=True, printed={i: tips[i] for i in whole},
                                  printed_base={i: bases[i] for i in whole}, unread=set(cut))
    for i in cut:
        base = bases[i] or _trunk(main)
        res.setdefault("refused", {})[i] = c.plain(
            f"its diff was cut by the batch (not read whole): git -C {main} diff {base}...{tips[i]}, or leave it to the pilot "
            "(sampo lane mode pilot)")
    # the land clears the whole batch the lead read, as it did before T-12522: a lane printed earlier and not landed is
    # unread by the next batch, so it must be printed again. Written against the record as it is now, under the lock: an
    # entry another session wrote during the merge (one differing from what was printed) stays (T-12522)
    _batch_update(p, lambda cur: {k: v for k, v in cur.items() if printed.get(k) != v})
    for tid in res.get("merged") or []:
        b = c.find_brief(p, tid)
        b.meta["lead_audit"] = f"intent by the lead at {c.now()}: {read}"  # flat: brief meta holds strings
        b.append_log(f"lead audit (sampo lane drive --land): {read}")
        c.save_brief(p, b)
    cli.out(args, res, fastmerge.render(res))
    if not res["merged"]:
        raise c.PolicyError("nothing was merged: " + c.joinmore([f"{i}: {w[:200]}" for i, w in res["refused"].items()], 6, "; "),
                            then="sampo lane list")
    return 0
