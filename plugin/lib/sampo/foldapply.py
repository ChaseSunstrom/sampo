"""Apply explicit project fold verdicts. Drafts never reach this path."""
from contextlib import redirect_stdout
import io
from types import SimpleNamespace

from sampo import big, cli, core as c, foldcheck, foldpage


def _adopt(item):
    return item.status != "captured" or item.meta.get("lane") or item.acceptance() or c._started(item)


def _action(p, item, target, row, rows, known, expected):
    """The same checks govern preview and application. Never turn a refusal into a drop."""
    v = row["verdict"]
    if v == "stays":
        raise cli.UsageError("stays")
    if foldpage.batch_work(item, known) or foldpage.batch_work(target, known):
        raise cli.UsageError("part of a batch")
    if not foldpage.unplaced(item, known):
        raise cli.UsageError(f"already placed or {item.status}")
    if target:
        if target.status in c.CLOSED or target.meta.get("big_closed"):
            raise cli.UsageError(f"target {target.id} is closed")
        if target.status not in foldpage.OPEN or target.meta.get("lane") or c._started(target):
            raise cli.UsageError(f"target {target.id} has a lane or is not idle")
        if foldpage.verdict_of(rows.get(target.id)) not in (None, "stays"):
            raise cli.UsageError(f"target {target.id} has its own move verdict")
    if v == "joined":
        if not c.is_big(target):
            raise cli.UsageError(f"target {target.id} is not an open big task")
        adopt = _adopt(item)
        existing = big.folded(target).get(item.id)
        if existing:
            why = big._clean(row["why"], 160)
            line = big._clean(item.title) + (f" ({why})" if why else "")
            if adopt or existing != (line, False):
                raise cli.UsageError(f"unfinished fold into {target.id} differs. Review before retrying")
        # A stopped adoption may have saved only the parent's block. Resume it only for the identical work.
        for key, (tid, sig) in big._children(target).items():
            if tid != item.id:
                continue
            blocks, _ = big.parse_blocks(target.section("Breakdown"))
            block = next((x for x in blocks if x["key"] == key), None)
            if not adopt or not block or big._sig(block) != sig:
                raise cli.UsageError(f"unfinished adoption in {target.id} changed. Review before retrying")
            text = big._block_text(key, item, target.tier == "GIANT", block["after"])
            current, errors = big.parse_blocks(text)
            if errors or not current or big._sig(current[0]) != sig:
                raise cli.UsageError(f"unfinished adoption of {tid} changed. Review before retrying")
        if adopt:
            refusal = big._refusal(p, target, item, False)
        else:
            refusal = big._fold_refusal(p, target, item, SimpleNamespace(anyway=False))
        if refusal:
            raise cli.UsageError(refusal)
        return ("adopted into " if adopt else "folded into ") + target.id
    if item.meta.get("lane") or c._started(item):
        raise cli.UsageError("has a lane or work in progress")
    if v == "merged":
        return "merged into " + target.id
    if v == "built":
        key = foldcheck.review_key(p, item, row["evidence"], expected)
        if not key:
            raise cli.UsageError("built evidence does not resolve to a project line")
        checked = rows[item.id]
        if checked.get("checked") != "ok" or checked.get("review_key") != key:
            raise cli.UsageError("built evidence needs a current second reading with sampo fold check")
        return "already built at " + row["evidence"]
    if not row["why"]:
        raise cli.UsageError("drop needs a reason")
    return row["why"]


def _drop(p, item, target, reason, expected):
    """Record the retained work first. A rerun after interruption finds exactly the step it saved."""
    if target:
        tag = f"Fold {item.id}: "
        line = tag + c.defang(c.redact(foldpage._line(c.plain(item.title))))

        def add(b):
            found = [s.text for s in b.steps() if s.text.startswith(tag)]
            if found == [line]:
                return cli._NO_TASK_CHANGE
            if found:
                raise cli.UsageError(f"existing step for {item.id} differs. Review {b.id}")
            b.add_step(line)
            b.append_log(f"fold apply: merged {item.id} into {b.id}")

        saved, _ = cli.mutate(p, target.id, add, "fold_step", {"item": item.id}, expected=expected)
        if not saved:
            raise cli.UsageError("brief, target or verdict changed. Review before retrying")
    args = SimpleNamespace(project=p.slug, task_cmd="drop", id=item.id, reason=reason, bulk=True)
    with redirect_stdout(io.StringIO()):
        cli.cmd_task(args, drop_expected=expected)


def cmd_apply(args):
    p = cli.resolve(args, create=False)
    if not args.dry_run and (p.lane or getattr(c.find_project("."), "lane", None)):
        raise cli.UsageError("apply from the main checkout")
    if args.to or args.evidence or args.why or args.mark or args.n is not None or args.seed:
        raise cli.UsageError("sampo fold apply [ID ...] [--dry-run] uses the accepted verdicts")
    path = foldpage.ledger_path(p)
    with c.lock(p.dir):
        rows = foldpage.load(p)
        known = {b.id: b for b in c.load_briefs(p)}
        rev = {f: c.brief_revision(f) for f in [path, *(b.path for b in known.values())]}
        prior = {e.get("task") for e in c.ledger_events(p, ("fold_apply",))}
        parents = {x.meta["parent"] for x in known.values() if x.meta.get("parent") and x.status not in c.CLOSED}
    ids = list(dict.fromkeys(foldpage._norm_id(k) for k in args.words)) if args.words else sorted(rows)
    moved, left, gaps = {}, {}, set()
    for tid in ids:
        try:
            raw = rows.get(tid)
            if not isinstance(raw, dict) or not all(isinstance(raw.get(k, ""), str) for k in ("verdict", "to", "evidence", "why")):
                raise cli.UsageError("missing or invalid verdict")
            key, row = foldpage._validated(known, tid, raw.get("verdict"), raw.get("to"), raw.get("evidence"), raw.get("why"))
            if key != tid or raw.get("checked") not in (None, "ok") and row["verdict"] != "stays":
                raise cli.UsageError("invalid or refuted verdict")
            if tid in prior:
                raise cli.UsageError("already applied")
            if tid in parents:
                raise cli.UsageError("still has open children")
            item, target = known[tid], known.get(row["to"])
            expected = {path: rev[path], item.path: rev[item.path]}
            reason = _action(p, item, target, row, rows, known, expected)
            if not args.dry_run:
                if target:
                    expected[target.path] = rev[target.path]
                if row["verdict"] == "joined":
                    action = big.task_adopt if _adopt(item) else big.task_fold
                    opts = SimpleNamespace(id=target.id, more=[tid], why=row["why"], anyway=False,
                                           move=False, after="", key=None)
                    with redirect_stdout(io.StringIO()):
                        action(p, opts, expected=expected)
                else:
                    _drop(p, item, target, reason, expected)
                if target:
                    rev[target.path] = expected[target.path]
                c.log_event(p, "fold_apply", task=tid, data={"verdict": row["verdict"], "to": row["to"]})
            if row["verdict"] == "joined" and not _adopt(item):
                blocks, _ = big.parse_blocks(target.section("Breakdown"))
                if not any(tid in block["folds"] for block in blocks):
                    gaps.add(target.id)
            moved[tid] = c.redact(reason)
        except (cli.UsageError, c.PolicyError) as exc:
            left[c.plain(tid)] = c.fit(c.redact(c.plain(str(exc))), 300)
    label = "Would move" if args.dry_run else "Moved"
    text = [f"{label} {len(moved)}, left {len(left)}"]
    text.extend(f"{tid}: {why}" for tid, why in moved.items())
    text.extend(f"{tid} left: {why}" for tid, why in left.items())
    text.extend(f"sampo big check {tid} needs a folds: line" for tid in sorted(gaps))
    return cli.out(args, dict(dry_run=args.dry_run, moved=moved, left=left, needs_folds=sorted(gaps)), "\n".join(text))
