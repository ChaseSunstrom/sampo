"""T-5025 (slice of T-4337, a generation is a GIANT task): what landed in a Kalevala generation and what each item did.

kalevala.select already holds every tower's closed-scenario count for gen N and for gen N-1. landed() reads the children
of the gen's GIANT task (the id in the gen's manifest entry, key `giant`) and pairs each with its tower's score delta:
no exam is re-run, nothing is written, nothing is judged here. A child names its tower with a `tower:` line in its
brief's frontmatter; without one, the first tower of the gen whose name the child's title holds. render() and
lineage_lines() turn the reading into the Landed section of select.md and the lines under a gen in lineage.md.
Nothing here gates anything: the verdict is select's, from the scores."""
import re

from sampo import big
from sampo import core as c

MAX_ROWS = 200  # the children one section lists (big.MAX_BLOCKS is the plan's own cap); the rest are counted
TITLE = 80


def _title(s):
    return c.fit(" ".join(c.plain(s or "").split()), TITLE)


def _tower(g, kid):
    """The tower a child is measured by: its `tower:` meta, else the first of the gen's towers its title names, or None."""
    named = str(kid.meta.get("tower") or "").strip()
    if named:
        return c.plain(named)[:40]
    title = (kid.title or "").lower()
    return next((t for t in g.get("set", []) if t.lower() in title), None)


def _effect(g, tower, scores, prev):
    """(before, after, delta, why): the score of the child's tower in the earlier gen and this one, their difference, and
    the reason there is none (delta None)."""
    if prev is None:
        return None, None, None, "no earlier gen to compare"
    if not tower:
        return None, None, None, "no tower named"
    before, after = (prev.get("scores") or {}).get(tower), scores.get(tower)
    if before is None or after is None:
        return before, after, None, f"{tower} did not score both gens"
    return before, after, after - before, ""


def landed(p, g, scores, prev):
    """{"giant": id or None, "note": why there are no rows or "", "rows": [{"id", "status", "title", "tower", "before",
    "after", "delta", "why"}]}: every child of gen g's GIANT task in the plan's order. `scores` is {tower: closed count or
    None} for this gen; `prev` is the manifest entry of gen n-1 (None for gen 1). Pure: reads briefs, writes nothing."""
    gid = g.get("giant")
    if not isinstance(gid, str) or not gid.strip():
        return {"giant": None, "note": "no GIANT task recorded", "rows": []}
    gid = c.plain(gid.strip())[:20]
    briefs = {b.id: b for b in c.load_briefs(p, include_archive=True)}
    parent = briefs.get(gid)
    if parent is None:
        return {"giant": gid, "note": f"GIANT {gid} has no brief", "rows": []}
    rows = []
    for _key, (kid_id, _sig) in big.kids_of(p, parent, list(briefs.values())).items():
        kid = briefs.get(kid_id)
        if kid is None:
            rows.append({"id": kid_id, "status": "missing", "title": "", "tower": None, "before": None, "after": None,
                         "delta": None, "why": "its brief is gone"})
            continue
        tower = _tower(g, kid)
        before, after, delta, why = _effect(g, tower, scores, prev)
        rows.append({"id": kid.id, "status": c.plain(str(kid.status)), "title": _title(kid.title), "tower": tower,
                     "before": before, "after": after, "delta": delta, "why": why})
    return {"giant": gid, "note": "" if rows else f"GIANT {gid} has no children yet", "rows": rows}


def _line(r):
    head = f"{r['id']} [{r['status']}]" + (f" {r['title']}" if r["title"] else "")
    if r["delta"] is None:
        return f"{head}: no delta ({r['why']})"
    return f"{head}: {r['tower']} {r['before']} -> {r['after']} ({r['delta']:+d})"


def _lines(res):
    out = [_line(r) for r in res["rows"][:MAX_ROWS]]
    if len(res["rows"]) > MAX_ROWS:
        out.append(f"... and {len(res['rows']) - MAX_ROWS} more")
    return out


def render(n, res):
    """The Landed section of gen n's select.md."""
    if not res["rows"]:
        return f"\nLanded: {res['note']} for gen {n}\n"
    return f"\n## Landed\n\nGIANT: {res['giant']}\n" + "".join(f"- {x}\n" for x in _lines(res))


def lineage_lines(n, res):
    """What lineage.md adds under gen n's heading: one `- landed` bullet, each child a sub-bullet."""
    if not res["rows"]:
        return f"- landed: {res['note']} for gen {n}\n"
    return f"- landed (GIANT {res['giant']}):\n" + "".join(f"  - {x}\n" for x in _lines(res))


def close(p, n, res):
    """Finish a persisted judgement, even after interruption. Never close a manually managed plan."""
    from sampo import cli, kalevala, kalevala_giant
    g = kalevala.load(p)["gens"][str(n)]
    if not res or "verdict" not in g or res.get("giant") != g.get("giant") or "landed_share" not in g:
        return
    gid = g["giant"]
    data = {"gen": n, "giant": gid, "share": g["landed_share"],
            "landed": sum(r["status"] == "done" for r in res["rows"]), "total": len(res["rows"])}
    if not kalevala_giant.current(p, n):
        # A kill can fall between the final brief write and the event. Reconcile once under the same lock.
        with c.lock(p.dir):
            b = c.find_brief(p, gid)
            if (b and b.status == "done" and b.meta.get("driver") == "kalevala" and b.section("Landed")
                    and str(b.meta.get("kalevala_gen")) == str(n)
                    and not any(e.get("task") == gid for e in c.ledger_events(p, ["kalevala_landed"]))):
                c.log_event(p, "kalevala_landed", task=gid, data=data)
        return

    def drop(kid):
        if kid.status in c.CLOSED:
            return cli._NO_TASK_CHANGE
        if kid.meta.get("driver") != "kalevala" or kid.meta.get("parent") != gid:
            raise ValueError("milestone ownership changed during select")
        kalevala_giant.check_contract(kid)
        kid.meta["status"] = "dropped"
        kid.append_log(f"gen {n} selected before this tower landed a new graded run")

    kids = kalevala_giant.children(p, g)
    if {b.id for b in kids.values()} != {r["id"] for r in res["rows"]}:
        raise ValueError(f"{gid} milestones changed during select")
    for b in kids.values():
        if b.status not in c.CLOSED:
            cli.mutate(p, b.id, drop, "kalevala_milestone", {"status": "dropped", "gen": n, "tower": b.meta["tower"]})

    def finish(b):
        if b.status in c.CLOSED:
            return cli._NO_TASK_CHANGE
        if b.meta.get("driver") != "kalevala" or str(b.meta.get("kalevala_gen")) != str(n):
            raise ValueError("generation ownership changed during select")
        detail = f"{data['landed']}/{data['total']} landed ({data['share']:.3f})"
        b.set_section("Landed", detail + "\n" + "".join(f"- {x}\n" for x in _lines(res)))
        kalevala_giant.finish(b, f"gen {n} selected: {g['verdict']}, {detail}")

    cli.mutate(p, gid, finish, "kalevala_landed", data)
