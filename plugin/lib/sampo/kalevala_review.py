"""Generation reviews use only recorded closes, avoidable steers and the generation's own milestones."""
import os

from sampo import core as c, kalevala, kalevala_giant, steermeter


def _line(text):
    return c.fit(" ".join(c.redact(c.plain(str(text))).split()), 220)


def review(p, n):
    g = kalevala.load(p)["gens"][str(n)]

    def inside(at):
        return at and at >= g["at"] and (not g.get("judged") or at <= g["judged"])

    had = set(g.get("capabilities", []))
    shipped = [x for x in kalevala.registry(p) if x["task"] not in had and inside(x["at"])]
    misses = [{"at": r["at"], "text": _line(r.get("text", ""))}
              for r in steermeter.read_rows(steermeter.rows(p)) if r["avoidable"] and inside(r["at"])]
    milestones = [{"id": b.id, "tower": name, "status": b.status} for name, b in kalevala_giant.children(p, g).items()]
    return {"shipped": shipped, "misses": misses, "milestones": milestones}


def write(p, n, res):
    from sampo import cli
    active = kalevala_giant.current(p, n)
    if not active or "verdict" in active[1]:
        return
    g = active[1]
    text = [f"Behaviour changes ({len(res['shipped'])})"]
    text.extend(f"- {x['task']} {_line(x['title'])} ({_line(', '.join(x['areas']))})" for x in res["shipped"])
    text.append("\nMilestones")
    text.extend(f"- {r['id']} {r['tower']}: {r['status']}" for r in res["milestones"])
    text.append(f"\nAvoidable steers ({len(res['misses'])})")
    text.extend(f"- {m['at']} {_line(m['text'])}" for m in res["misses"])
    body = "\n".join(text) + "\n"

    def apply(b):
        if b.status in c.CLOSED or b.meta.get("driver") != "kalevala":
            return cli._NO_TASK_CHANGE
        c.write_atomic(os.path.join(kalevala.home(p), f"gen-{n}", "review.md"), f"# Generation {n} review\n\n" + body)
        b.set_section("Review", body)

    cli.mutate(p, g["giant"], apply, None)
