"""T-5211. Project-local delegation. A hand changes queue preference, never ownership or proof."""
# map-links: plugin/lib/sampo/bus.py plugin/lib/sampo/cli.py plugin/lib/sampo/serve.py
import json
import os
import sys
import uuid

from sampo import bus, core as c


def _dir(p):
    return os.path.join(p.dir, "hand")


def _records(p):
    try:
        with open(os.path.join(_dir(p), "links.json")) as f:
            return json.load(f)
    except FileNotFoundError:
        return []


def _load(p, *, reconcile=False):
    """Read-only unless reconciling under the hand lock. A give interrupted after bus publication can already be taken by its recipient."""
    links = _records(p)
    pending = {x["id"]: x for x in links if x.get("t") is None}
    if pending:
        found = False
        for m in bus._mail():  # bounded bus ring, only after an interrupted write
            x = pending.get(m.get("hand_id"))
            if x and m.get("type") == "hand" and m.get("from") == x["from"] and m.get("to") == x["to"]:
                x["t"] = m["t"]
                found = True
        if found and reconcile:
            _save(p, links)
    return links


def _save(p, links):
    c.write_atomic(os.path.join(_dir(p), "links.json"), json.dumps(links) + "\n")


def _open(p, tid):
    b = c.find_brief(p, tid)
    if not b or b.status in c.CLOSED:
        raise ValueError(f"{tid} is not an open task here")
    return b


def _row(p, link):
    b = c.find_brief(p, link["task"])
    status = b.status if b else None
    read = link.get("t") is not None and bus.read_receipt(link["to"], link["t"])
    state = ("done" if status in ("done", "dropped") else "taken" if link.get("taken") else
             "read" if read else "sent" if link.get("t") is not None else "pending")
    return dict(link, state=state, status=status, read=read)


def rows(p):
    return [_row(p, link) for link in _load(p)]


def tree(p):
    """Roots with nested children, in give order."""
    roots, by_id = [], {}
    for row in rows(p):
        parent = by_id.get(row["parent"])
        row["children"] = []
        (parent["children"] if parent else roots).append(row)
        by_id[row["id"]] = row
    return roots


def _deliver(p, links, link):
    # Stable hand_id is the bus deduplication key, including after a crash between publication and the final save.
    if link.get("t") is None:
        text = f"{p.slug} {link['task']}: sampo hand take {link['id']} — {link['why']}".strip()
        msg = bus.hand_message(link["id"], link["to"], link["from"], text)
        link["t"] = msg["t"]
        _save(p, links)
    return _row(p, link)


def give(p, tid, to, sender, why=""):
    if any(not sid or sid != bus._sid(sid) or sid == "all" for sid in (to, sender)) or sender == to:
        raise ValueError("use distinct exact session ids, or run as the recipient")
    with c.lock(_dir(p)):
        b = _open(p, tid)
        links = _load(p, reconcile=True)
        _settle(p, links)
        context = c.redact(" ".join(why.split()))[:500]
        for x in links:
            if x["task"] == b.id and x["to"] == to and not x.get("reported"):
                if x["from"] == sender and x["why"] == context:
                    return _deliver(p, links, x)
                raise ValueError(f"{b.id} was already handed to {to}")
        parents = [x for x in links if x["to"] == sender and x.get("taken") and not x.get("reported")
                   and (held := c.find_brief(p, x["task"])) and held.status not in c.CLOSED]
        if len(parents) > 1:
            parents = [x for x in parents if x["task"] == b.meta.get("parent")]
            if len(parents) != 1:
                raise ValueError("multiple taken hand-offs: cannot identify the parent of this task")
        hid = "H-" + uuid.uuid4().hex[:16]
        link = {"id": hid, "task": b.id, "from": sender, "to": to, "t": None, "why": context,
                "parent": parents[0]["id"] if parents else None}
        links.append(link)
        _save(p, links)  # persist intent before exposing its id to a recipient
        return _deliver(p, links, link)


def take(p, hid, by):
    with c.lock(_dir(p)):
        links = _load(p)
        link = next((x for x in links if x["id"] == hid), None)
        if not link or link["to"] != by or link.get("t") is None:
            raise ValueError(f"no hand-off {hid} addressed to this session")
        if by != "run":  # never sweep other tasks while launching a worker
            _settle(p, links)
        _open(p, link["task"])
        if not link.get("taken"):
            link["taken"] = c.now()
            _save(p, links)
        if by == "run":
            bus.mark_run_hand(link["t"])
        return _row(p, link)


def _settle(p, links, tid=None):
    """Under the project hand lock. Only explicit hand operations sweep for missed completion notes."""
    for x in links:
        if x.get("reported") or x.get("t") is None or (tid is not None and x["task"] != tid):
            continue
        b = c.find_brief(p, x["task"])
        if b and b.status in ("done", "dropped"):
            bus.hand_message(x["id"], x["from"], x["to"], f"{p.slug} {b.id} {b.status} ({x['id']})", reply=True)
            x["reported"] = c.now()
            _save(p, links)


def report(p, tid):
    """Called after a real done/drop or for all links on explicit hand list. A mail failure cannot turn a committed close into a failed close."""
    try:
        if not os.path.isdir(_dir(p)):
            return
        with c.lock(_dir(p)):
            _settle(p, _load(p, reconcile=True), tid)
    except Exception as e:
        print(f"sampo: warning: {tid or p.slug} hand-off reply failed ({type(e).__name__})", file=sys.stderr)


def cmd_hand(args):
    from sampo import cli
    p, me, words = cli.resolve(args), cli.session(), args.words
    try:
        if args.action == "list" and not (words or args.why or args.to):
            report(p, None)  # explicit hand command only. Passive rows/tree readers never publish mail.
            data = rows(p)
            text = "\n".join(_line(r) for r in data) or "No hand-offs."
            return cli.out(args, data, text)
        if not me or me == "run":
            raise ValueError("hand give and take need a session id")
        if args.action == "take" and len(words) == 1 and not (args.why or args.to):
            row = take(p, words[0], me)
        elif args.action == "give" and len(words) >= (1 if args.to else 2):
            tail = words[1 if args.to else 2:]
            if tail and args.why:
                raise ValueError("give the reason once")
            row = give(p, words[0], args.to or words[1], me, args.why or " ".join(tail))
        else:
            raise ValueError("sampo hand give TASK SESSION [WHY] | take HAND-ID | list")
        return cli.out(args, row, _line(row))
    except ValueError as e:
        raise cli.UsageError(str(e)) from e


def _line(r):
    parent = f" under {r['parent']}" if r["parent"] else ""
    return f"{r['id']} {r['task']} {r['from']} → {r['to']} {r['state']}{parent} {r['why']}".rstrip()
