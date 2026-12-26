"""T-5014 (a slice of T-4337): a Kalevala generation is a GIANT task. `kalevala.gen` records the generation, then calls
giant_task here (after its own lock is released: the project lock isn't reentrant, and cli.mutate takes it again). The
task's Design is the gen's setup, its Breakdown has one XL milestone per tower the gen sets, its Integration criterion is
the gen's own judgement (`sampo kalevala select N`), and its three plan sections (what big.task_plan's skeleton
holds empty) are filled in the write that makes the task, so `sampo big check` passes at once. Kalevala alone drives the milestones. This module never
runs a tower and never calls a model."""
import hashlib
from types import SimpleNamespace

from sampo import core as c

MARK = "kalevala_gen"  # the brief's meta key that says which generation a GIANT belongs to
SOURCE = "self"


def find(p, n):
    """The GIANT already made for gen n (its mark is on its first write), or None."""
    for b in c.load_briefs(p):
        if str(b.meta.get(MARK)) == str(n):  # front matter reads back as text
            return b
    return None


def _key(i):
    return f"t{i}"


def _contract(b):
    """Only the generated outcome may be satisfied with a tower run or a generation judgement."""
    fields = [b.title, b.tier, b.section("Steps").strip(), b.section("Acceptance criteria").strip()]
    return hashlib.sha256("\0".join(fields).encode()).hexdigest()


def check_contract(b):
    if b.meta.get("kalevala_contract") != _contract(b):
        raise ValueError(f"{b.id} no longer has its generated plan")


def _design(n, rows, draws, grades):
    lines = [f"Gen: {n}",
             f"Setup: gen-{n}/setup.md in Kalevala's home (sampo kalevala gen wrote it); the towers below are its set.",
             "decision: one XL milestone per tower; each works its own aspect in its own tower home, all at once",
             f"decision: the generation is judged once, by sampo kalevala select {n}, from the towers' exam lines"]
    lines += [f"interface: tower {r['name']} works {c.plain(str(r.get('aspect') or r['name']))}"
              f" (tower gen {r.get('generation')}), run as sampo genesis --tower {r['name']}" for r in rows]
    for draw in draws:
        evidence = grades.get(draw["id"], {}).get("evidence") or "none"
        text = f"{draw['id']} {draw['title']} ({draw['state']}, evidence {evidence})"
        lines.append("input: " + c.fit(" ".join(c.redact(c.plain(text)).split()), 400))
    return "\n".join(lines) + "\n"


def _breakdown(rows):
    out = []
    for i, r in enumerate(rows, 1):
        aspect = c.plain(str(r.get("aspect") or r["name"]))
        out.append(f"[{_key(i)}] Tower {r['name']} works {aspect}\ntier: XL\ncovers: 1\n"  # T-4299: a child delivers the criterion
                   f"outcome: tower {r['name']} has run its next steps for this gen and its exam lines are graded\n")
    return "\n".join(out)


def _integration(n):
    return (f"criterion: gen {n} is judged against its parent by the towers' combined exam results"
            f" :: sampo kalevala select {n}\ncovers: 1\n")


def giant_task(p, n, setup_rows):
    """The GIANT task for Kalevala gen n: one milestone per row of setup_rows ({"name", "aspect", "generation"}).
    Idempotent: a gen that has its task already (found by its mark) returns it. Raises ValueError on no rows. Call it
    with no project lock held."""
    from sampo import moondraw, moonground
    if not setup_rows:
        raise ValueError("a generation with no tower has no milestone to plan")
    # Draw and reserve only as long as needed to publish the task. A grow can hold the store for hours.
    with moondraw.draw_lock(p):
        if (b := find(p, n)) is not None:
            _record_draw(p, n, b)
            return b
        draws = moondraw.draw(p, n, min(3, len(setup_rows)), dry_run=True)["draws"]
        grades = moonground.state(p) if draws else {}
        b = _save_giant(p, n, setup_rows, draws, grades)
        _record_draw(p, n, b)
    c.regen_views(p)
    return b


def _record_draw(p, n, b):
    """Recover a crash between saving a plan and logging the selections without picking twice."""
    from sampo import moonscale
    if b.meta.get("moon_inputs"):
        seen = moonscale._drawn(p)
        picks = [{"id": i, "block": f"gen-{n}"} for i in b.meta["moon_inputs"].split() if i not in seen]
        if picks:
            c.log_event(p, "moons_drawn", data={"gen": n, "draws": picks})


def _save_giant(p, n, setup_rows, draws, grades):
    from sampo import cli
    towers = ", ".join(r["name"] for r in setup_rows)
    title = f"Kalevala gen {n}: work every tower's aspect"
    raw = (f"Kalevala generation {n} (sampo kalevala gen): the towers {towers} each work their own aspect, then the "
           f"generation is judged against its parent (sampo kalevala select {n}).")
    with c.lock(p.dir):
        if (b := find(p, n)) is not None:  # looked for under the lock: two callers never both make one
            return b
        b = c.Brief.new(c.next_id(p), title, "FEATURE", "GIANT", status="planned", raw=raw, source=SOURCE)
        b.meta.update({MARK: n, "driver": "kalevala", "asked": "derived"})
        if draws:
            b.meta["moon_inputs"] = " ".join(d["id"] for d in draws)
        b.set_section("Interpretation",
                      f"Reading 1: the generation is one GIANT task, a milestone per tower, run by sampo kalevala step; it is "
                      f"judged by sampo kalevala select {n}. Reading 2: gen runs the towers itself; ruled out, because "
                      f"sampo kalevala step already drives them.\n")
        b.set_section("Risks and rollback",
                      f"A tower's step can fail or spend its share: sampo kalevala watch names it, pause stops it. "
                      f"Select reverts a gen that does not beat its parent (seed base back to the parent's); drop this "
                      f"task to abandon gen {n}'s plan, nothing in a tower is undone by it.\n")
        b.add_ac(f"gen {n} is judged against its parent by the towers' exam results", f"sampo kalevala select {n}")
        b.add_step(f"run the milestones: sampo kalevala step, then sampo kalevala select {n}")
        # the three plan sections big.task_plan would write as an empty skeleton, filled from the setup in the same
        # write that makes the task: no half-made GIANT is ever on disk for a rerun to find
        b.set_section("Design", _design(n, setup_rows, draws, grades))
        b.set_section("Breakdown", _breakdown(setup_rows))
        b.set_section("Integration", _integration(n))
        b.append_log(f"kalevala gen {n}: plan written from the setup ({len(setup_rows)} milestone(s))")
        b.meta["kalevala_contract"] = _contract(b)
        c.save_brief(p, b, touch=False)
        c.log_event(p, "kalevala_giant", task=b.id, data={"gen": n, "towers": [r["name"] for r in setup_rows]},
                    session=cli.session())
    return b


def milestone(p, parent, block, sig):
    """Called with big's lock. Persist ownership, original run and plan together, including on expansion retries."""
    from sampo import kalevala
    n = str(parent.meta[MARK])
    g = kalevala.load(p)["gens"][n]
    towers = {_key(i): name for i, name in enumerate(g["set"], 1)}
    name = towers[block["key"]]
    if g.get("giant") != parent.id or "verdict" in g or not block["title"].startswith(f"Tower {name} works "):
        raise c.PolicyError("Kalevala milestone does not match its open generation")
    kid = c.Brief.new(c.next_id(p), block["title"], parent.type, "XL", status="planned",
                      raw=block["outcome"], source=SOURCE, priority=parent.priority)
    kid.meta.update(parent=parent.id, big_key=block["key"], big_sig=sig, driver="kalevala", tower=name,
                    tower_run=g["opening_runs"][name] or "none", asked="derived")
    kid.set_section("Interpretation", f"{block['outcome']}. Only sampo kalevala step drives this tower.\n")
    kid.add_ac(f"tower {name} has a new graded train run for gen {n}", "sampo kalevala watch")
    kid.add_step(f"sampo kalevala step runs {name} until a new graded exam is recorded")
    kid.meta["kalevala_contract"] = _contract(kid)
    c.save_brief(p, kid)
    return kid


def expand(p, n):
    """Use big's normal expansion, collision checks and recovery, with no extra output on the CLI."""
    from sampo import big, kalevala
    g = kalevala.load(p)["gens"][str(n)]
    parent = c.find_brief(p, g["giant"])
    if not parent or parent.meta.get("driver") != "kalevala" or str(parent.meta.get(MARK)) != str(n):
        return {}
    big.task_expand(p, SimpleNamespace(id=parent.id, dry_run=False), quiet=True)
    kids = big.kids_of(p, c.find_brief(p, parent.id))
    return {tower: kids[_key(i)][0] for i, tower in enumerate(g["set"], 1)}


def current(p, n=None):
    """A generation may own only its matching driver GIANT, never an arbitrary task named by a stale file."""
    from sampo import kalevala
    gens = kalevala.load(p).get("gens", {})
    if n is None:
        n = max(map(int, gens), default=0)
        if "verdict" in gens.get(str(n), {}):
            return None
    g = gens.get(str(n), {})
    parent = c.find_brief(p, g["giant"]) if g.get("giant") and "opening_runs" in g else None
    if (parent and parent.tier == "GIANT" and str(parent.meta.get(MARK)) == str(n)
            and parent.meta.get("driver") == "kalevala" and parent.status not in c.CLOSED):
        return n, g
    return None


def children(p, g):
    """Validate both sides of every ownership link before using exam evidence to update any task."""
    from sampo import big
    briefs = c.load_briefs(p, include_archive=True)
    by_id = {b.id: b for b in briefs}
    parent = by_id[g["giant"]]
    if parent.status not in c.CLOSED:
        check_contract(parent)
    keys = big.kids_of(p, parent, briefs)
    out = {}
    for i, name in enumerate(g["set"], 1):
        if _key(i) not in keys:
            continue
        b = by_id.get(keys[_key(i)][0])
        if not (b and b.meta.get("parent") == g["giant"] and b.meta.get("driver") == "kalevala"
                and b.meta.get("tower") == name and b.meta.get("big_key") == _key(i)):
            raise ValueError(f"unverified milestone link for tower {name}")
        if b.status not in c.CLOSED:
            check_contract(b)
        out[name] = b
    return out


def projected(p, g, rows):
    """Status if the current grades were booked. Also used to refuse select without any writes."""
    from sampo import kalevala
    meta = kalevala.load(p)["towers"]
    grades = kalevala._tower_grades(p, g["set"])
    watch = {r["name"]: r for r in rows}
    out = []
    for name, b in children(p, g).items():
        run, count = grades[name]
        paused = meta.get(name, {}).get("paused")
        stalled = watch.get(name, {}).get("state") == "stalled"
        status, reason = b.status, ""
        if b.status in ("planned", "blocked"):
            if run and run != g["opening_runs"].get(name):
                status, reason = "done", f"new graded train run {c.plain(run)}: {count} closed"
            elif paused or stalled:
                status, reason = "blocked", f"paused: {paused}" if paused else "stalled: tower has no recent step"
            else:
                status, reason = "planned", "tower resumed"
        out.append((b, status, reason))
    return out


def finish(b, reason):
    """Domain evidence is a recorded reading, never a claimed test command or a task_done event."""
    check_contract(b)
    b.add_evidence("Kalevala recorded check", reason, step=1)
    b.add_evidence("Kalevala recorded check", reason, ac=1)
    b.mark_step(1)
    b.check_ac(1)
    b.meta.update(status="done")
    b.append_log(reason)


def advance(p, rows):
    """After a round, retry incomplete expansion and record each actual status transition once."""
    from sampo import cli, kalevala
    opened = current(p)
    if not opened:
        return []
    n, g = opened
    if len(children(p, g)) < len(g["set"]):
        expand(p, n)
    changes = []
    for b, status, reason in projected(p, g, rows):
        if status == b.status:
            continue

        def move(kid):
            if (kid.status != b.status or kid.meta.get("driver") != "kalevala" or kid.meta.get("parent") != g["giant"]
                    or kid.meta.get("tower") != b.meta["tower"] or "verdict" in kalevala.load(p)["gens"][str(n)]):
                return cli._NO_TASK_CHANGE
            if status == "done":
                finish(kid, reason)
            else:
                kid.meta["status"] = status
                kid.append_log(reason)
            return True

        data = {"gen": n, "tower": b.meta["tower"], "status": status}
        _, changed = cli.mutate(p, b.id, move, "kalevala_milestone", data)
        if changed is True:
            changes.append((b.id, status))
    return changes
