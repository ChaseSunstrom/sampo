"""T-5253. Fold proposals are drafts. Only explicit accept writes the fold ledger, never a task brief."""
# map-links: plugin/lib/sampo/foldpage.py plugin/lib/sampo/cli.py plugin/lib/sampo/foldcheck.py
import json
import os
import re

from sampo import cli, core as c, foldpage as fold


def path(p):
    return os.path.join(p.dir, "fold-proposals.json")


def load(p):
    try:
        with open(path(p), encoding="utf-8") as f:
            rows = json.load(f)
    except FileNotFoundError:
        return {}
    except (OSError, ValueError, RecursionError) as e:
        raise cli.UsageError(f"cannot read fold-proposals.json ({e})") from None
    if not isinstance(rows, dict) or not all(fold._ID.fullmatch(k) and isinstance(v, dict) for k, v in rows.items()):
        raise cli.UsageError("fold-proposals.json needs a mapping of task IDs to draft rows")
    return rows


def _save(p, rows):
    c.write_atomic(path(p), json.dumps(rows, sort_keys=True, indent=1) + "\n")


def _id(value):
    if isinstance(value, str):
        value = value.strip().upper().removeprefix("T-")
    if not re.fullmatch("[0-9]{1,12}", str(value)):
        raise ValueError("expected a task id")
    return f"T-{int(value):04d}"


def _target(value, known):
    from sampo import big
    m = re.fullmatch(r"P(\d+)\.(m\d+)", str(value), re.I)
    if not m:
        return _id(value)
    titles = re.compile(rf"^PROGRAMME\s+{m[1]}\b", re.I)
    targets = [big._children(b).get(m[2].lower()) for b in known.values() if titles.match(b.title)]
    if len(targets) != 1 or not targets[0] or targets[0][0] not in known:
        raise ValueError(f"no unique milestone for {value}")
    return targets[0][0]


def _evidence(p, wanted):
    """A single tracked-file pass. Take only exact task tokens and plain paths that the ledger can cite."""
    out = {}
    if wanted:
        r = c._git(p.root, "grep", "--threads=1", "--no-color", "-InzwEo", "T-[0-9]+", "--", "plugin/", "docs/",
                   timeout=30, proc=True)
        if r.returncode not in (0, 1):
            raise cli.UsageError("could not check tracked evidence under plugin/ and docs/")
        for line in r.stdout.split("\n"):
            fields = line.split("\0")
            if len(fields) == 3:
                name, number, tid = fields
                ref = f"{name}:{number}"
                if tid in wanted and c.plain(ref) == ref and fold._EVIDENCE.fullmatch(ref):
                    out.setdefault(tid, ref)
    return out


def _reader(p, filename, known):
    rows, missing = {}, {}
    try:
        with open(filename, "rb") as f:
            for n, line in enumerate(f, 1):
                if not line.strip():
                    continue
                try:
                    row = json.loads(line)
                    if not isinstance(row, dict):
                        raise ValueError("expected a JSON object")
                    tid = _id(row.get("id"))
                    if tid not in known or tid in rows:
                        raise ValueError(f"unknown or repeated task {tid}")
                    for field in ("model", "source", "verdict", "why", "evidence"):
                        if field in row and not isinstance(row[field], str):
                            raise ValueError(f"{field} must be text")
                    to = _target(row["to"], known) if row.get("to") else ""
                    v = row.get("verdict", "").lower() or ("joined" if to else "built" if row.get("built_by") else "")
                    if v not in fold.VERDICTS:
                        raise ValueError("expected a verdict, to, or built_by")
                    evidence = row.get("evidence", "").strip()
                    if v == "built" and not evidence:
                        missing[tid] = _id(row["built_by"]) if row.get("built_by") else ""
                    source = c.plain(row.get("model") or row.get("source") or "reader")[:100]
                    rows[tid] = dict(verdict=v, to=to, evidence=evidence, why=c.defang(c.plain(row.get("why", "")))[:300],
                                     source=source)
                except (ValueError, RecursionError) as e:
                    raise cli.UsageError(f"reader line {n}: {e}") from None
    except OSError as e:
        raise cli.UsageError(f"cannot read proposals: {e}") from None
    refs = _evidence(p, {t for t in missing.values() if t in known and known[t].status == "done"})
    for tid, built in missing.items():
        if built in refs:
            rows[tid]["evidence"] = refs[built]
        else:
            rows[tid].update(verdict="stays", why=f"no tracked line naming a done task {built}".strip())
    return rows


def _rules(p, known, existing, ledger):
    """T-5256. Readers win. A title match alone never yields a built proposal."""
    from collections import Counter
    from sampo import big, recall, steward_dup

    wanted = [b for b in known.values() if fold.unplaced(b, known) and not fold.batch_work(b, known)
              and not fold.verdict_of(ledger.get(b.id))
              and (b.id not in existing or existing[b.id].get("rule"))]
    if not wanted:
        return {}, {}
    nearest = recall.nearest_done(p, [b.title for b in wanted], briefs=known.values())
    refs = _evidence(p, {tid for tid, _ in nearest.values() if tid in known and known[tid].status == "done"})
    opened = [b for b in known.values() if b.status in c.OPEN and not fold.batch_work(b, known)]
    n = len(opened)
    info, duplicate = {}, {}
    for match in steward_dup.find(opened, limit=n * (n - 1) // 2, max_tasks=n,
                                  budget=max(steward_dup.BUDGET_S, min(60, n / 100)), info=info):
        if match["kind"] == "duplicate":
            duplicate.setdefault(match["fold"], match["keep"])  # best first, older task kept
    # Rank by shared distinctive stems. Two matches avoid a single incidental word placing a task.
    milestones = {b.id: set(recall._tokens(b.title + " " + big._outcome(b))) for b in opened if c.is_big(b)}
    frequency = Counter(w for words in milestones.values() for w in words)
    common = {w for w, hits in frequency.items() if hits >= max(3, len(milestones) / 3)}

    def draft(rule, verdict, why, to="", evidence=""):
        return dict(rule=rule, source=rule, verdict=verdict, why=why, to=to, evidence=evidence)

    rows = {}
    for b in wanted:
        done = nearest.get(b.title, (None,))[0]
        if done in refs:
            rows[b.id] = draft("nearest_done", "built", f"Tracked citation for completed {done}", evidence=refs[done])
        elif b.id in duplicate:
            older = duplicate[b.id]
            rows[b.id] = draft("steward_dup", "merged", f"Duplicate of older {older}", to=older)
        else:
            words = set(recall._tokens(b.title)) - common
            count, _, best = max(((len(words & tokens), -c.id_num(k), k) for k, tokens in milestones.items()),
                                 default=(0, 0, ""))
            if count >= 2:
                rows[b.id] = draft("milestone", "joined", f"{count} distinctive words shared with {best}", to=best)
            else:
                rows[b.id] = draft("standalone", "stays", "No cited completion, duplicate or clear milestone match")
    return rows, {k: v for k, v in info.items() if v}


def cmd_propose(args):
    p = cli.resolve(args, create=False)
    if args.words:
        raise cli.UsageError("sampo fold propose [--from FILE]")
    known = {b.id: b for b in c.load_briefs(p, include_archive=True)}
    if args.from_file is None:
        drafts, partial = _rules(p, known, load(p), fold.load(p))
    else:
        drafts, partial = _reader(p, args.from_file, known), {}
    with c.lock(p.dir):
        rows, ledger = load(p), fold.load(p)
        current = {b.id: b for b in c.load_briefs(p)}
        added = {k: v for k, v in drafts.items() if k in current and fold.unplaced(current[k], current)
                 and not fold.batch_work(current[k], current) and not fold.batch_work(current.get(v.get("to")), current)
                 and not fold.verdict_of(ledger.get(k))
                 and (args.from_file is not None or k not in rows or rows[k].get("rule"))}
        rows.update(added)
        _save(p, rows)
        counts = {"proposed": len(added), "skipped": len(drafts) - len(added), "partial": partial}
        c.log_event(p, "fold_propose", data=counts)
    text = f"{len(added)} drafts, {counts['skipped']} skipped"
    if partial:
        text += "\nPartial steward_dup search: " + ", ".join(f"{k}={v}" for k, v in partial.items())
    return cli.out(args, dict(counts, drafts=added), text)


def cmd_accept(args):
    p = cli.resolve(args, create=False)
    if (not args.words and not args.only) or (args.only and args.only not in fold.VERDICTS):
        raise cli.UsageError("sampo fold accept ID ... or --only VERDICT")
    try:
        ids = [_id(k) for k in args.words]
    except ValueError as e:
        raise cli.UsageError(str(e)) from None
    with c.lock(p.dir):
        rows = load(p)
        selected = {k: rows[k] for k in ids or rows if k in rows and (not args.only or rows[k].get("verdict") == args.only)}
        written, refused = fold.set_verdicts(p, selected, locked=True, proposals=True)
        refused.update({k: "no matching draft" for k in ids if k not in selected})
        if written:
            for k in written:
                del rows[k]
            _save(p, rows)
    text = [f"Accepted {len(written)} drafts"] + [f"{k}: {c.plain(v)}" for k, v in refused.items()]
    cli.out(args, dict(accepted=list(written), refused=refused), "\n".join(text))
    return int(bool(refused))
