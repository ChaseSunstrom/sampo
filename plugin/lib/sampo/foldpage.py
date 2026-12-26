"""T-5020 (slice of T-4325): the fold ledger. `sampo fold set ID VERDICT [--to ID] [--evidence path:line] [--why T]`
records one verdict for a task; `sampo fold page` prints every captured and planned task (the inbox and the queue) with its
verdict or 'unfolded'; `sampo fold [--json]` counts them, and counts the standalone ones (verdict stays, or no verdict).
`sampo fold check` is T-5022's second reader (foldcheck.cmd_check). A successful review of a current brief adds
review_key to its built row. Applying requires the same brief and evidence. Setting a new verdict clears the key.

The ledger is one file per project, fold.json in the project's state folder (task ids repeat across projects), apart from the briefs (no brief is rewritten, so a live lane's
task file is never raced). Its schema is shared with foldcheck and does not change without it:
  {"rows": {"T-0001": {"verdict": "joined|merged|dropped|built|stays", "to": "T-0002 or empty",
                        "evidence": "path:line or empty", "why": "", "checked": null | "ok" | "refuted"}}}
"""
from contextlib import nullcontext
import json
import os
import re
import sys

from sampo import core as c

VERDICTS = ("joined", "merged", "dropped", "built", "stays")
OPEN = ("captured", "planned")  # the inbox and the queue
WHY_MAX = 300
_ID = re.compile(r"^T-\d+$")
_EVIDENCE = re.compile(r"^[^\s:\x00][^:\x00\n]*:\d+(?:-\d+)?$")  # path:line or path:first-last


def ledger_path(p):
    """One ledger per project: task ids (T-0001) repeat across projects, so a shared file would cross their verdicts."""
    return os.path.join(p.dir, "fold.json")


def load(p):
    """The ledger's rows ({id: row}); no file is no rows. A file that isn't a ledger raises UsageError naming it: a
    write over it would drop what the verdicts in it say."""
    from sampo import cli
    path = ledger_path(p)
    try:
        with open(path, encoding="utf-8") as f:
            d = json.load(f)
    except FileNotFoundError:
        return {}
    except (OSError, ValueError) as e:
        raise cli.UsageError(f"{path} is not readable as the fold ledger ({e}); fix or move it, nothing was changed")
    rows = d.get("rows") if isinstance(d, dict) else None
    if not isinstance(rows, dict):
        raise cli.UsageError(f"{path} has no \"rows\" object; fix or move it, nothing was changed")
    return rows


def _safe(v):
    """A ledger value for printing: strings lose control and bidi characters (the file may be hand-written)."""
    return c.plain(v) if isinstance(v, str) else v


def verdict_of(row):
    """The verdict a ledger row gives, or None when the row is no ruling (junk, an unknown word)."""
    v = row.get("verdict") if isinstance(row, dict) else None
    return v if v in VERDICTS else None


def _line(text):
    return re.sub(r"\s+", " ", str(text or "")).strip()


def _norm_id(text, what="task"):
    from sampo import cli
    tid = str(text or "").strip().upper()
    if not _ID.match(tid):
        raise cli.UsageError(f"{text!r} is not a task id (T-0123) for the {what}")
    return tid


def unplaced(b, known):
    # Match order_queue and rank_inbox. A missing, dropped or completed host holds nothing.
    return b.status in OPEN and not c.is_big(b) and not b.meta.get("parent") and not c.batched(b, known)


def batch_work(b, known):
    """Hosts count as one unit of work. Neither end of an active batch may move by a fold."""
    return bool(b and (b.meta.get("batch") or b.meta.get("host") or c.batched(b, known)))


def _validated(known, tid, verdict, to="", evidence="", why=""):
    from sampo import cli
    tid = _norm_id(tid)
    verdict = str(verdict or "").strip().lower()
    if verdict not in VERDICTS:
        raise cli.UsageError(f"{verdict!r} is not a verdict: {', '.join(VERDICTS)}")
    if tid not in known:
        raise cli.UsageError(f"no task {tid} in this project")
    to = str(to or "").strip()
    if to:
        to = _norm_id(to, "--to")
        if verdict not in ("joined", "merged"):
            raise cli.UsageError("--to names the task a verdict of joined or merged points at")
        if to == tid:
            raise cli.UsageError(f"{tid} cannot be {verdict} into itself")
        if to not in known:
            raise cli.UsageError(f"--to {to}: no such task in this project")
    elif verdict in ("joined", "merged"):
        raise cli.UsageError(f"a verdict of {verdict} needs --to ID: the task it went into")
    evidence = c.plain(str(evidence or "")).strip()  # cleaned as --why is: the set echo prints it
    if evidence and not _EVIDENCE.match(evidence):
        raise cli.UsageError(f"--evidence {evidence!r} is not path:line (or path:first-last)")
    if verdict == "built" and not evidence:
        raise cli.UsageError("a verdict of built needs --evidence path:line: where the work already is")
    row = {"verdict": verdict, "to": to, "evidence": evidence, "why": c.defang(c.plain(_line(why)))[:WHY_MAX], "checked": None}
    return tid, row


def set_verdicts(p, rows, *, locked=False, proposals=False):
    """Validate an ID-to-row mapping once under the project lock. Return (written, refused), both keyed by id."""
    from sampo import cli
    written, refused = {}, {}
    with nullcontext() if locked else c.lock(p.dir):
        ledger = load(p)
        known = {b.id: b for b in c.load_briefs(p, include_archive=True)}
        for key, data in rows.items():
            try:
                if not isinstance(data, dict):
                    raise cli.UsageError("expected a verdict row")
                tid, row = _validated(known, key, data.get("verdict"), data.get("to"), data.get("evidence"), data.get("why"))
                if proposals:
                    if verdict_of(ledger.get(tid)):
                        raise cli.UsageError("already has a verdict")
                    if batch_work(known[tid], known) or batch_work(known.get(row["to"]), known):
                        raise cli.UsageError("part of a batch")
                    if not unplaced(known[tid], known):
                        raise cli.UsageError("no longer open and unplaced")
                ledger[tid] = written[tid] = row
            except cli.UsageError as e:
                refused[key] = str(e)
        if written:
            c.write_atomic(ledger_path(p), json.dumps({"rows": ledger}, indent=1, sort_keys=True, ensure_ascii=False) + "\n")
    return written, refused


def set_verdict(p, tid, verdict, to="", evidence="", why=""):
    from sampo import cli
    tid = _norm_id(tid)
    written, refused = set_verdicts(p, {tid: dict(verdict=verdict, to=to, evidence=evidence, why=why)})
    if refused:
        raise cli.UsageError(refused[tid])
    return written[tid]


def snapshot(p, *, briefs=None, counts_only=False):
    """Full page or the same totals without sorting or rendering any task, title or evidence."""
    rows = load(p)
    pool = c.load_briefs(p) if briefs is None else briefs
    known = {b.id: b for b in pool}
    if not counts_only:
        from sampo import foldcheck
        rows = foldcheck.current_reviews(p, rows, known)
    tasks, here = [], set()
    verdicts = dict.fromkeys(VERDICTS, 0)
    verdicts["unfolded"] = 0
    captured = 0
    for b in known.values():
        if b.status not in OPEN:
            continue
        here.add(b.id)
        captured += b.status == "captured"
        row = rows.get(b.id)
        v = verdict_of(row)
        status = (v or "unfolded") if unplaced(b, known) else "placed"
        verdicts[status] = verdicts.get(status, 0) + 1
        if not counts_only:
            task = {"id": b.id, "status": b.status, "type": b.type, "tier": b.tier, "title": _line(b.title),
                    "verdict": status}
            if v:
                task.update(to=_safe(row.get("to") or ""), evidence=_safe(row.get("evidence") or ""),
                            why=_safe(row.get("why") or ""), checked=_safe(row.get("checked")))
            tasks.append(task)
    archived = [k for k in rows if k not in here and verdict_of(rows[k])]
    counts = {"open": len(here), "captured": captured, "planned": len(here) - captured, "verdicts": verdicts,
              "standalone": verdicts["stays"] + verdicts["unfolded"], "gone": len(archived)}
    if counts_only:
        return counts
    tasks.sort(key=lambda t: (int(t["id"][2:]) if t["id"][2:].isdigit() else 0, t["id"]))
    gone = [{"id": c.plain(str(k)), **{f: _safe(rows[k].get(f)) for f in ("verdict", "to", "evidence", "why", "checked")}}
            for k in sorted(archived)]
    return dict(counts, tasks=tasks, closed_rows=gone)


def _item(t):
    s = f"- {t['id']} [{t['type']} {t['tier']}] {t['title']}: "
    if t["verdict"] == "unfolded":
        return s + "unfolded"
    s += f"**{t['verdict']}**" + (f" → {t['to']}" if t.get("to") else "") + (f" ({t['evidence']})" if t.get("evidence") else "")
    if t.get("checked"):
        s += f" [{t['checked']}]"
    return s + (f" — {t['why']}" if t.get("why") else "")


def summary(d):
    v = d["verdicts"]
    done = ", ".join(f"{v[k]} {k}" for k in (*VERDICTS, "placed") if v.get(k))
    return (f"{d['open']} open ({d['captured']} captured, {d['planned']} planned): "
            f"{done or 'no verdicts yet'}, {v['unfolded']} unfolded; standalone {d['standalone']} "
            f"(stays {v['stays']} plus unfolded {v['unfolded']})")


def page(d):
    out = ["# Fold ledger", "", summary(d), ""]
    for status, head in (("captured", "Inbox (captured)"), ("planned", "Queue (planned)")):
        items = [t for t in d["tasks"] if t["status"] == status]
        out += [f"## {head}: {len(items)}", ""] + [_item(t) for t in items] + [""]
    if d["closed_rows"]:
        out += [f"## Verdicts on tasks no longer open: {len(d['closed_rows'])}", ""]
        for r in d["closed_rows"]:
            out.append(f"- {r['id']}: **{r['verdict']}**" + (f" → {r['to']}" if r.get("to") else "")
                       + (f" — {_line(r['why'])}" if r.get("why") else ""))
        out.append("")
    return "\n".join(out).rstrip() + "\n"


def cmd_fold(args):
    from sampo import cli
    action = args.action
    for opt, verb in (("from_file", "propose"), ("only", "accept"), ("dry_run", "apply")):
        if getattr(args, opt, None) and action != verb:
            raise cli.UsageError(f"this option belongs to sampo fold {verb}")
    if action == "check":  # T-6908: a literal import, so the outcome census sees foldcheck.cmd_check's caller
        from sampo import foldcheck
        return foldcheck.cmd_check(args)
    modules = {"propose": "foldpropose", "accept": "foldpropose", "apply": "foldapply"}
    if action in modules:
        import importlib
        name = "sampo." + modules[action]
        try:
            module = importlib.import_module(name)
        except ModuleNotFoundError as e:
            if e.name != name:
                raise
            print(f"sampo fold {action}: not built yet")
            return 1
        if action == "apply":
            return module.cmd_apply(args)
        if action == "accept":
            return module.cmd_accept(args)
        if action == "propose":
            return module.cmd_propose(args)
    p = cli.resolve(args, create=False)
    if action == "set":
        if len(args.words) != 2:
            raise cli.UsageError("usage: sampo fold set ID VERDICT [--to ID] [--evidence path:line] [--why TEXT]")
        tid, verdict = args.words
        row = set_verdict(p, tid, verdict, to=args.to, evidence=args.evidence, why=args.why)
        return cli.out(args, {"id": _norm_id(tid), **row},
                       f"{_norm_id(tid)}: {row['verdict']}" + (f" → {row['to']}" if row["to"] else "")
                       + (f" ({row['evidence']})" if row["evidence"] else ""))
    if args.words:
        raise cli.UsageError(f"sampo fold {action or ''} takes no arguments: {' '.join(args.words)}")
    d = snapshot(p)
    if action == "page":
        return cli.out(args, d, page(d).rstrip("\n"))
    return cli.out(args, d, summary(d))
