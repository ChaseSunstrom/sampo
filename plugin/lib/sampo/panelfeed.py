"""T-5154. The Board's snapshot, projected into the panel kit. No collectors or network calls here."""
# map-links: plugin/lib/sampo/board.py plugin/lib/sampo/live.py plugin/cards/_lib/panelkit.py
import math

from sampo import core as c

# The order is also the panel-to-part index for surfaces mounting the kit.
PARTS = {"lanes": "cluster", "train": "funnel", "cpu": "load", "loop": "brief", "library": "globe",
         "models": "arch", "sampo": "terminal", "state": "filetree", "tests": "tiles", "bigs": "lanes",
         "asks": "river", "sessions": "arch", "ship": "lanes", "usage": "tanks", "guard": "gate"}
KIND_ORDER = {"session": 0, "lane": 1, "worker": 2, "subagent": 3}  # T-12917: the Agents panel draws these first


def _num(x, high=10**9):
    return min(high, max(0, x)) if type(x) is int or type(x) is float and math.isfinite(x) else 0


def _rows(xs):
    return [x for x in xs if isinstance(x, dict)] if isinstance(xs, list) else []


def _newest(rows):
    if any(x.get("at") for x in rows):
        return sorted(rows, key=lambda x: str(x.get("at") or ""))
    return rows


class _Feed:
    def __init__(self, snapshot):
        self.snapshot = snapshot
        self.board = snapshot.get("board", snapshot) or {}
        self.project = (snapshot.get("project") or {}).get("slug")
        self.terms = c.private_terms()  # the feed can be exported: an unreadable private list must refuse

    def text(self, value, width):
        # board._t with the strict list read once, redacting before any truncation.
        text = c.plain(" ".join(str(value or "").split()))
        return c.fit(c.redact_local(c.redact(text), self.terms), width) or "?"

    def tag(self, row, **fields):
        slug = row.get("project") or self.project
        if slug:
            fields["project"] = self.text(slug, 60)
        return fields

    def panel(self, part):
        title = {"cpu": "CPU", "sampo": "Sampo", "ship": "Ship and CI", "sessions": "Agents"}.get(part, part.capitalize())
        p = self.tag({}, kind=PARTS[part], title=title)
        item = getattr(self, part)()
        if not item:
            return dict(p, empty=f"Waiting for {title} data")
        data, stat, more = item
        foot = f"{int(more)} more" if more else "Latest snapshot"
        return dict(p, data=data, stat=self.text(stat, 24), foot=foot)

    def lanes(self):
        rows = _newest(_rows(self.board.get("lanes")))
        if not rows:
            return
        items = [self.tag(r, label=self.text(r.get("task") or r.get("title"), 16),
                          n=max(1, min(60, len(r.get("files") or []) + int(_num(r.get("more")))))) for r in rows[-8:]]
        if len(items) == 1:  # the second cluster is the lane's state, never another task
            items.append(self.tag(rows[0], label=self.text(rows[0].get("state") or "1 lane", 16), n=1))
        return {"clusters": items}, f"{len(rows)} lanes", max(0, len(rows) - 8)

    def train(self):
        trains = _rows(self.board.get("trains")) or _rows([self.board.get("train")])
        rows = _newest([dict(x, project=x.get("project") or t.get("project"))
                        for t in trains for x in _rows(t.get("landed"))])
        count = sum(max(len(_rows(t.get("landed"))), int(_num(t.get("landed_24h")))) for t in trains)
        if not rows:
            return
        sources = [self.tag(r, label=self.text(r.get("task") or r.get("title"), 18), value=1) for r in rows[-8:]]
        if len(rows) == 1:
            sources.append(self.tag(rows[0], label="trains", value=max(1, _num(trains[0].get("trains_24h")))))
        return {"sources": sources, "gate": "train", "result": {"label": "landed"}}, f"{count} landed", count - min(8, len(rows))

    def cpu(self):
        cpu = self.board.get("cpu") or {}
        keys = cpu.get("kinds") or []
        minutes = [m for m in cpu.get("minutes") or [] if isinstance(m, list) and len(m) > 1]
        cores = _num(cpu.get("cores"), 1024)
        if not cores:
            return
        now = cpu.get("now") or {}
        if not minutes and now:
            minutes = [[None] + [now.get(k) for k in keys]]
        if not minutes or not keys:
            return
        bars = [{"parts": [{"label": self.text(k, 12), "value": _num(v, 1024)}
                           for k, v in zip(keys[:8], m[1:])]} for m in minutes[-60:]]
        if len(bars) == 1:
            bars.insert(0, {"label": "prior —", "parts": []})
        bars[-1]["label"] = "latest"
        return {"bars": bars, "cores": cores, "goal": cores * _num(cpu.get("goal_pct"), 100) / 100}, \
            f"{cores} cores", max(0, len(minutes) - 60) + max(0, len(keys) - 8)

    def loop(self):
        loops = _rows(self.board.get("loops")) or _rows([self.board.get("loop")])
        if not loops:
            return
        b = _newest(loops)[-1]
        criteria, steps = _rows(b.get("criteria")), _rows(b.get("steps"))
        if not criteria or not steps:
            return
        stages = ["captured", "planned", "active", "verifying", "done"]
        stage = self.text(b.get("stage") or "active", 14)
        if stage not in stages:
            stages.insert(3, stage)
        tags = lambda r: {"project": r.get("project") or b.get("project")}
        data = self.tag(b, asked=self.text(b.get("words") or b.get("title"), 90),
                        criteria=[self.tag(tags(a), text=self.text(a.get("text"), 44), met=bool(a.get("ok")))
                                  for a in criteria[-8:]],
                        steps=[self.tag(tags(s), text=self.text(s.get("text"), 44),
                                        state="done" if s.get("done") else "current" if s.get("current") else "todo")
                               for s in steps[-8:]], confidence=_num(b.get("choice"), 100), stages=stages,
                        stage=stages.index(stage))
        return data, b.get("id") or stage, len(loops) - 1 + max(0, len(criteria) - 8) + max(0, len(steps) - 8)

    def library(self):
        lib = self.board.get("library") or {}
        hours = lib.get("hourly") or []
        cards = _num(lib.get("calling"))
        if hours or cards:
            bars = [_num(x) for x in hours[-48:]]
            return {"bars": [0] * max(0, 4 - len(bars)) + bars}, f"{cards} cards", max(0, len(hours) - 48)

    def models(self):
        rows = _rows(self.snapshot.get("models"))
        if not rows:
            return
        rows.sort(key=lambda r: str(r.get("last_call") or ""))
        nodes, edges = [{"id": "router", "label": "Sampo"}], []
        for i, row in enumerate(rows[-9:]):
            name = f"model{i}"
            label, full = (self.text(row.get("name"), n) for n in (16, 80))
            nodes.append(self.tag(row, id=name, label=label, sub=self.text(row.get("where"), 22), **({"full": full} if full != label else {})))
            edges.append(self.tag(row, **{"from": "router", "to": name}))
        return {"nodes": nodes, "edges": edges}, f"{len(rows)} models", max(0, len(rows) - 9)

    def sampo(self):
        rows = _newest(_rows(self.board.get("commands")))
        if rows:
            commands = [[self.text(r.get("project") or self.project or "local", 18),
                         self.text(c.cmd_for_log(str(r.get("cmd") or ""), 1024), 18), "ok" if r.get("ok") else "fail"]
                        for r in rows[-8:]]
            return {"command": "sampo", "columns": ["project", "command", "state"], "rows": commands}, \
                f"{len(rows)} commands", max(0, len(rows) - 8)

    def state(self):
        state = self.board.get("state") or {}
        rows = _newest(_rows(state.get("tree")))
        if rows:
            files = [self.text(r.get("name"), 40) for r in rows[-16:]]
            doc = state.get("doc") or {}
            detail = doc.get("text") or ("directory" if rows[-1].get("dir") else f"{_num(rows[-1].get('kb'))} KB")
            return {"files": files, "focus": files[-1], "doc": self.tag(doc, title=self.text(doc.get("title") or files[-1], 24),
                    lines=[self.text(detail, 34)])}, f"{len(rows)} entries", max(0, len(rows) - 16)

    def tests(self):
        rows = _newest(_rows((self.board.get("tests") or {}).get("modules")))
        states = {"cached": "ok", "running": "busy", "fail": "fail", "warn": "warn", "ok": "ok"}
        if rows:
            return {"tiles": [self.tag(r, label=self.text(r.get("name"), 20), state=states.get(r.get("state"), "idle"))
                              for r in rows[-36:]]}, f"{len(rows)} modules", max(0, len(rows) - 36)

    def bigs(self):
        # The Board lists open trees first, newest first within a group.
        rows = _rows(self.board.get("bigs"))
        if not rows:
            return
        lanes = []
        # Merged slices each put their completed trees last. Keep that
        # priority across projects, and newest first within a group (T-5166: the cap must not
        # drop a newer open tree of a later project for an older one of the first). Each project counts its own ids, so
        # the creation time orders them; the id only breaks a tie, and one that is no task id sorts last.
        rows.sort(key=lambda b: (str(b.get("created") or ""), c.id_num(b.get("id")) % 10 ** 9), reverse=True)
        rows.sort(key=lambda b: b.get("status") in c.CLOSED)
        detailed = any("children" in b or "wave" in b for b in rows[:12])
        for b in rows[:12]:
            done, total = int(_num(b.get("done"))), int(_num(b.get("total")))
            label = self.text(f"{b.get('id')} {done}/{total}", 16)
            at = min(4, 4 * done // total) if total else (4 if b.get("status") == "done" else 0)
            lane = self.tag(b, label=label, at=at)
            if detailed:
                kids = _rows(b.get("children"))
                code = {"done": "d", "dropped": "x", "active": "a", "blocked": "b"}
                shown = kids[:40]
                marks = "".join(code.get(k.get("status"), "o") for k in shown)
                more = int(_num(b.get("more"))) + len(kids) - len(shown)
                wave = f"wave {b['wave']}" if b.get("wave") is not None else ""
                tier = self.text(b.get("tier"), 5) if b.get("tier") else ""
                caption = " ".join(filter(None, (tier, label, wave, f"+{more}" if more else "")))
                lane.update(caption=self.text(caption, 46), marks=marks,
                            percent=min(100, 100 * done / total) if total else at * 25)
            lanes.append(lane)
        count = len(rows) + int(_num(self.board.get("bigs_more")))
        return {"stages": ["open", "25%", "50%", "75%", "done"], "lanes": lanes}, f"{count} trees", count - len(lanes)

    def asks(self):
        asks = self.board.get("asks") or {}
        rows = _newest(_rows(asks.get("rows")))
        if not rows:
            return
        events = []
        for r in rows[-8:]:
            lane = {"landed": 0, "blocked": 2}.get(r.get("stage"), 1)
            events.append(self.tag(r, label=self.text(r.get("id"), 14), lane=lane))
            if len(rows) == 1:
                events.append(self.tag(r, label=self.text(r.get("stage"), 14), lane=lane))
        count = len(rows) + int(_num(asks.get("more")))
        return {"events": events}, f"{count} asks", count - min(len(rows), 8)

    def sessions(self):
        """T-12917: every live agent as one arch tree: the root, the sessions, lane builders and run workers in column 1,
        each subagent in column 2 under its session. At most nine agents are drawn, running ones first; the foot counts
        the rest. Without a roster the session rows stand in for it."""
        sessions = self.board.get("sessions") or {}
        agents = _rows(sessions.get("agents"))
        rows = sorted(_rows(sessions.get("rows")), key=lambda r: _num(r.get("age_s")))
        if not agents:
            agents = [{"id": f"session:{r.get('id')}", "kind": "session", "label": r.get("task") or r.get("id"), "parent": None,
                       "project": r.get("project"), "state": "running" if _num(r.get("age_s")) < 120 else "idle"} for r in rows]
        if not agents:
            return
        by_id = {a.get("id"): a for a in agents}
        order = sorted(agents, key=lambda a: (a.get("state") != "running", KIND_ORDER.get(a.get("kind"), 9)))
        nodes = [{"id": "root", "label": self.text(self.project or "Sampo", 16), "column": 0}]
        edges, names = [], {}  # agent id -> its drawn node name

        def draw(a):
            name = f"a{len(names)}"
            names[a["id"]] = name
            sub = a.get("kind") == "subagent"
            nodes.append(self.tag(a, id=name, label=self.text(a.get("label") or a.get("kind"), 16), column=2 if sub else 1,
                                  sub=self.text(f"{a.get('kind')} {a.get('state') or ''}", 22)))
            edges.append(self.tag(a, **{"from": names[a["parent"]] if sub else "root", "to": name}))

        for a in order:
            if len(names) >= 9:
                break
            if a["id"] in names:
                continue  # drawn already, as the session of a subagent
            if a.get("kind") != "subagent":
                draw(a)
                continue
            parent = by_id.get(a.get("parent"))
            if parent is None:
                continue  # a subagent with no session in the roster has nothing to hang from
            if parent["id"] not in names:
                if len(names) + 2 > 9:
                    continue  # its session is drawn too, so it needs two places
                draw(parent)
            draw(a)
        count = len(agents) + int(_num(sessions.get("more")))
        return {"nodes": nodes, "edges": edges}, f"{count} agents", count - len(names)

    def ship(self):
        ships = _rows(self.board.get("ships")) or _rows([self.board.get("ship")])
        stages = ["waiting", "running", "passed", "failed", "unknown"]
        states = {"waiting": 0, "queued": 0, "running": 1, "in_progress": 1, "success": 2,
                  "green": 2, "failure": 3, "red": 3, "timed_out": 3}
        lanes, count = [], 0
        for ship in sorted(ships, key=lambda r: _num(r.get("age_s"))):
            ci = ship.get("ci") or {}
            jobs = _rows(ci.get("jobs")) or _rows(ci.get("runs"))
            if not jobs and ship.get("sha"):
                jobs = [{"name": ship["sha"], "status": ci.get("state")}]
            count += len(jobs)
            for job in jobs[:6 - len(lanes)]:
                label = self.text(job.get("name") or job.get("workflow") or ship.get("sha"), 16)
                at = states.get(job.get("conclusion") or job.get("status"), 4)
                lanes.append(self.tag(ship, label=label, at=at))
        if lanes:
            return {"stages": stages, "lanes": lanes}, f"{count} checks or refs", count - len(lanes)

    def usage(self):
        usage = self.board.get("usage") or {}
        tanks = [self.tag(w, label=self.text(k, 12), value=_num(w["used"], 100))
                 for k, w in (usage.get("windows") or {}).items() if isinstance(w, dict) and w.get("used") is not None]
        spend = usage.get("spend") or {}
        cap = _num(spend.get("cap"))
        if cap and spend.get("today") is not None:
            tanks.append({"label": "daily spend", "value": min(100, 100 * _num(spend["today"]) / cap)})
        if not tanks:
            return
        if len(tanks) == 1:
            tanks.append({"label": "remaining", "value": 100 - tanks[0]["value"]})
        return {"tanks": tanks[:6]}, "percent", max(0, len(tanks) - 6)

    def guard(self):
        guard = self.board.get("guard") or {}
        recent = _rows(guard.get("recent"))
        yes = int(_num(guard.get("allowed")))
        no = max(len(recent), int(_num(guard.get("refused"))))
        if yes or no:
            # No event command or target is part of an export.
            refused = [self.text(f"{r.get('project') or ''} {r.get('rule') or 'rule'}", 16) for r in recent[:4]]
            return {"source": "Tool calls", "gate": "Guard", "allowed": [f"{yes} allowed"],
                    "refused": [f"{no} refused"] + refused}, f"{yes + no} calls", no - len(refused)


def spec(snapshot, *, on_error=None):
    feed = _Feed(snapshot)

    def build(key):
        try:
            return feed.panel(key)
        except Exception:
            if on_error is None:
                raise
            return on_error(key, PARTS[key])

    return {"name": "live", "title": "Sampo, live", "style": "board", "panels": [build(key) for key in PARTS]}
