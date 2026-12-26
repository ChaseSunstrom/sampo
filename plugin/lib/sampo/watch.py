"""fm watch: live Sampo dashboard (curses) and its plain-text twin (--once). Stdlib only, read-only."""
import contextlib
import errno
import json
import os
import re
import sys
import time

from sampo import core as c


def _tail_lines(path, max_bytes, *, complete=False):
    try:
        with c.open_regular(path) as f:
            start = max(0, f.seek(0, os.SEEK_END) - max_bytes)
            f.seek(max(0, start - 1))
            raw = f.read(max_bytes + 1)
            if start:
                raw = raw.partition(b"\n")[2]
            if complete and not raw.endswith(b"\n"):
                raw = raw[:raw.rfind(b"\n") + 1]  # a status field can arrive before the router finishes writing
            return raw.decode("utf-8", "replace").splitlines()
    except OSError:
        return []


def _tail_jsonl(path, max_bytes=256 * 1024, limit=None):
    lines = _tail_lines(path, max_bytes)
    return _json_rows(lines[-limit:] if limit else lines)


def _json_rows(lines):
    out = []
    for line in lines:
        try:
            row = json.loads(line)
            if isinstance(row, dict):
                out.append(row)
        except (ValueError, RecursionError):
            continue
    return out


def _latest_session(project):
    d = os.path.join(c.state_dir(), "sessions")
    try:
        files = sorted((os.path.join(d, f) for f in os.listdir(d) if f.endswith(".json")), key=os.path.getmtime, reverse=True)
    except OSError:
        return None
    for path in files:
        try:
            with open(path) as f:
                snap = json.load(f)
        except (OSError, ValueError):
            continue
        if not isinstance(snap, dict):  # T-1097: a side file (sid.outlined-<agent>.json is a list), not a snapshot
            continue
        if snap.get("project") in (project, None):
            try:
                snap["_read"] = os.path.getmtime(path)  # T-4671: when it was read: the age rule needs it
            except OSError:
                pass
            return snap
    return None


def gather(p):
    briefs = c.load_briefs(p)
    sd = c.state_dict(p, briefs)
    act = c.active_brief(briefs, p.lane)
    events = _tail_jsonl(os.path.join(c.state_dir(), "events.jsonl"))
    mine = [e for e in events if e.get("project") in (p.slug, None) and not c.probe_row(e)]
    running = {}
    for e in events:
        if e.get("kind") == "subagent_start":
            running[e.get("agent_id")] = e
        elif e.get("kind") == "subagent_stop":
            running.pop(e.get("agent_id"), None)
    latency, series = {}, []
    for e in events[-2000:]:
        if e.get("kind") == "hook_ms" and isinstance(e.get("ms"), (int, float)):
            latency.setdefault(e.get("event"), []).append(e["ms"])
            series.append(e["ms"])
    touched, ledger = [], c.ledger_tail(p, 400)
    if act:
        for e in ledger:
            f = (e.get("data") or {}).get("file")
            if e.get("event") == "touched" and e.get("task") == act.id and f and f not in touched:
                touched.append(f)
    checks = next((e for e in reversed(ledger) if e.get("event") == "check_run"), None)
    return {"sd": sd, "active": act, "project": p, "briefs": briefs, "latency": latency, "series": series[-40:],
            "touched": touched[-10:],
            "checks": checks,
            "tools": [e for e in mine if e.get("kind") in ("tool", "tool_fail")][-12:],
            "subagents": list(running.values())[-5:], "guard": [e for e in mine if e.get("kind") == "guard_block"][-5:],
            "session": _latest_session(p.slug),
            "recent": [line for line in map(_recent, ledger) if line][-24:]}  # T-1002: the pane's History fills


def _recent(e):
    """One line for a ledger event worth seeing (evidence, audits, captures, decisions, approvals, done)."""
    d, t, ts = e.get("data") or {}, e.get("task") or "", str(e.get("ts") or "")[11:16]  # T-1026 review: a bad ts
    kind = e.get("event")
    if kind == "evidence":
        what = f"step {d['step']}" if d.get("step") else f"criterion {d['ac']}" if d.get("ac") else "check"
        result, cmd = " ".join(str(d.get("result", "")).split()), " ".join(str(d.get("cmd", "")).split())
        mark = "≈" if d.get("inconclusive") else "✗" if result.startswith("✗") else "✓"  # T-0195: a red run isn't a tick
        text = f"{mark} {t} {what}: {c.fit(cmd, 60)} → {result}"
    elif kind == "surprise":  # T-0253
        text = f"! {t} surprise: {c.fit(c.plain(str(d.get('text', ''))), 80)}"
    elif kind == "audit":
        text = f"◇ {t} audit {d.get('lens')}: {d.get('result', '')}"
    elif kind in ("capture", "intake"):
        text = f"⚑ {t} captured" if t else "⚑ intake"
    elif kind == "decision":
        text = f"◆ {d.get('decision', '')}"
    elif kind == "approval_requested":
        text = f"? {t} asked: {'+'.join(d.get('allow') or [])}"
    elif kind in ("approval_granted", "approval_declined", "grant_withdrawn"):
        text = f"{'✔' if kind == 'approval_granted' else '✖'} {t} {kind.split('_')[1]}"
    elif kind == "task_done":
        text = f"■ {t} done"
    else:
        return None
    return f"  {ts}  {text}"


def _history(events, by_id, n=60):
    """T-1026: the pane's History, structured: when, a mark, the task, a short event and the task's title, newest last."""
    out = []
    for e in events:
        d, t, kind = e.get("data") or {}, e.get("task") or "", e.get("event")
        if kind == "evidence":
            what = f"step {d['step']}" if d.get("step") else f"criterion {d['ac']}" if d.get("ac") else "check"
            red, odd = str(d.get("result", "")).lstrip().startswith("✗"), d.get("inconclusive")
            mark, text = ("≈", f"{what} inconclusive") if odd else ("✗", f"{what} failed") if red else ("✓", f"{what} passed")
        elif kind == "surprise":
            mark, text = "!", "surprise: " + c.fit(c.plain(str(d.get("text", ""))), 80)
        elif kind == "audit":
            mark, text = "◇", f"audit {d.get('lens')}"
        elif kind in ("capture", "intake"):
            mark, text = "⚑", "captured" if t else "intake"
        elif kind == "decision":
            mark, text = "◆", c.fit(c.plain(str(d.get("decision", ""))), 120)
        elif kind == "approval_requested":
            mark, text = "?", "asked: " + "+".join(d.get("allow") or [])
        elif kind in ("approval_granted", "approval_declined", "grant_withdrawn"):
            mark, text = ("✔", "granted") if kind == "approval_granted" else ("✖", kind.split("_")[1])
        elif kind == "task_done":
            mark, text = "■", "done"
        elif kind == "outcome" and d.get("survival") == "lost":  # T-1060: a close undone within 30 days (a first
            mark, text = "✗", "lost"  # settle grades hundreds; the survivors would flood the 60 rows)
        else:
            continue
        b = by_id.get(t)
        out.append({"time": str(e.get("ts") or "")[11:16], "mark": mark, "task": t or None, "text": text,
                    "title": c.plain(b.title)[:120] if b else None})
    return out[-n:]


def _pct(vals, q):
    vals = sorted(vals)
    return vals[min(len(vals) - 1, int(len(vals) * q))]


def render(d, width=100):
    sd, act, p = d["sd"], d["active"], d["project"]
    out = [f"Sampo · {p.slug} · {time.strftime('%H:%M:%S')}", ""]
    if act:
        a = sd["active"]
        out.append(f"Active: {a['id']} [{a['type']} {a['tier']}] {a['title']}")
        st = a.get("stage")
        out.append("  " + " → ".join(f"[{x}]" if x == st else x for x in c.STAGES)
                   + f" · audits {a['audits']['done']}/{a['audits']['required']}")
        out += [f"  [{'x' if s.done else ' '}] {s.n}. {s.text}{'  <-' if s.current else ''}" for s in act.steps()]
        out.append(f"  evidence: {len(act.evidence())} line(s)")
    else:
        out.append("Active: none")
    out.append(f"Queue ({len(sd['queue'])}): " + ("; ".join(f"{q['id']} {q['type']} {q['tier']}" for q in sd["queue"][:8]) or "empty"))
    out.append(f"Inbox ({len(sd['inbox'])}): " + ("; ".join(f"{q['id']} {q['title'][:30]}" for q in sd["inbox"][:5]) or "empty"))
    if sd.get("asks"):
        out.append("Waiting on you: reply yes = " + "; ".join(f"{'+'.join(x['allow'])} for {x['task']}"
                                                                for x in sd["asks"]))
    out += ["", "Recent:"] + (d["recent"][-8:] or ["  (nothing yet)"])
    out += ["", "Tool timeline:"]
    for e in d["tools"]:
        ms = f"{e['ms']}ms" if e.get("ms") is not None else "-"
        out.append(f"  {e.get('ts', '')[11:19]}  {e.get('tool', ''):<10} {'ok ' if e.get('ok') else 'ERR'} {ms:>8}  {e.get('target', '')}")
    if not d["tools"]:
        out.append("  (no tool calls yet)")
    out.append("Subagents: " + (", ".join(f"{e.get('agent_type')} ({e.get('agent_id')}) since {e.get('ts', '')[11:19]}"
                                            for e in d["subagents"]) or "none running"))
    out.append("Files touched: " + (", ".join(os.path.relpath(f, p.root) if f.startswith(p.root) else f
                                              for f in d["touched"]) or "none"))
    out.append("Guard blocks: " + ("; ".join(f"{e.get('ts', '')[11:19]} {e.get('category')} ({e.get('target', '')[:40]})"
                                             for e in d["guard"]) or "none"))
    out += ["", "Hook latency (ms):"]
    for ev, vals in sorted(d["latency"].items()):
        import statistics  # T-11060: lazy, off SessionStart's path
        out.append(f"  {ev:<18} p50 {statistics.median(vals):>6.1f}  p95 {_pct(vals, 0.95):>6.1f}  n={len(vals)}")
    if not d["latency"]:
        out.append("  (no samples)")
    s = d["session"]
    if s:
        hit = s.get("cache_hit_ratio")  # T-3848: Claude Code's 5-hour window is not shown here (the weekly figure is sampo budget's)
        out.append(f"Session: {s.get('model') or '?'} · ctx {s.get('context_pct')}% · ${s.get('cost_usd')}"
                   + (f" · cache {int(hit * 100)}%" if hit is not None else ""))
    else:
        out.append("Session: no statusline snapshot yet")
    return [c.plain(line)[:width] for line in out]  # titles and events are user text: no terminal sequences


def _metric(number):
    if type(number) in (int, float) and 0 <= number < 10**15:
        return number
    return None


def _label(value, fallback=None):
    # Only identifiers. Never a command, prompt, response, branch path or session id.
    return value if isinstance(value, str) and re.fullmatch(r"[a-zA-Z0-9._-]{1,96}", value) else fallback


def _utc(stamp):
    return isinstance(stamp, str) and len(stamp) == 20 and stamp[10] == "T" and stamp[-1] == "Z" and c.parse_ts(stamp)


def _activity(p, source, raw):
    """Project one existing measurement, splitting check_run into its gate results."""
    project = raw.get("project", p.slug if source == "ledger" else None)
    if project not in (None, p.slug):
        return
    stamp = raw.get("t" if source == "cpu" else "ts")
    if not _utc(stamp):
        return
    task = raw.get("task")
    task = task if isinstance(task, str) and re.fullmatch(r"T-[0-9]{1,10}", task) else None
    kind = raw.get("kind")
    data, tool, usd = raw, None, None
    if source == "ledger":
        name = _label(raw.get("event"))
        data = raw.get("data")
        if not name or not isinstance(data, dict):
            return
        if name == "check_run" and isinstance(data.get("results"), list):
            for gate in data["results"]:
                if isinstance(gate, dict):
                    yield from _activity(p, source, dict(project=project, task=task, ts=stamp,
                                                          event="gate_result", data=gate))
            return
        if name.startswith(("lane_train", "train_")):
            stage, step = "train", _label(data.get("step"), name)
        elif name.startswith(("run_", "pilot_")):
            stage, step = ("runner" if name.startswith("run_") else "pilot"), name
        elif name.startswith("gate_") or name == "check_run":
            stage, step = "gate", _label(data.get("gate"), name)
        elif name == "steering_seen":
            stage, step = "steering", _label(data.get("role"), name)
        else:
            return
    elif source == "cpu" and kind == "verb_cpu":
        verb = raw.get("verb")
        if not isinstance(verb, str) or len(verb) > 160 or not re.fullmatch(r"[a-zA-Z0-9._-]+(?: [a-zA-Z0-9._-]+){0,5}", verb):
            return
        stage, step = "cli", verb
    elif (source, kind) in (("cpu", "hook_cpu"), ("events", "hook_ms")):
        stage, step, tool = "hook", _label(raw.get("event"), "unknown"), _label(raw.get("tool"))
    elif source == "events" and kind == "wait_wake":  # T-10063: the Stop hook that sleeps never passes hooks.run
        stage, step = "hook", "WaitTimer"
    elif source == "events" and kind in ("tool", "tool_fail"):
        stage, step, tool = "tool", kind, _label(raw.get("tool"))
    elif source == "calls":
        stage, step = "model", _label(raw.get("where"), "call")
    elif source == "spend":
        stage, step, usd = "spend", _label(raw.get("feature"), "spend"), _metric(raw.get("usd"))
    else:
        return
    ms = _metric(data.get("ms", data.get("elapsed_ms")))
    seconds = _metric(data.get("seconds", data.get("s")))
    if ms is None and seconds is not None:
        ms = round(seconds * 1000, 3)
    outcome = None
    if stage == "gate" and data.get("unstable"):
        outcome = "unstable"
    elif stage == "gate" and data.get("since") and data.get("exit") == 0:
        outcome = "reused"
    elif stage == "runner" and data.get("stop") == "landed":
        outcome = "landed"
    elif data.get("stop") or step in ("run_stalled", "run_contract_hold", "run_escalated", "lane_train_paused"):
        outcome = "held"
    elif type(data.get("exit")) is int:
        outcome = "failed" if data["exit"] else "ok"
    elif type(data.get("ok")) is bool:
        outcome = "ok" if data["ok"] else "failed"
    elif stage == "tool" and kind == "tool_fail":
        outcome = "failed"
    role = _label(data.get("role"), stage) if stage in ("spend", "steering") else stage
    yield dict(ts=stamp, project=project, stage=stage, task=task, step=step, tool=tool,
               role=role, ms=ms, usd=usd, outcome=outcome)


def timeline(p, until=None, zoom="tool"):
    """T-7193. Read bounded log tails at query time. Unattributed measurements stay machine-wide."""
    items = []
    for source in ("ledger", "cpu", "events", "calls", "spend"):
        base = p.dir if source == "ledger" else c.state_dir()
        path = os.path.join(base, source + ".jsonl")
        for file in ([path + ".1", path] if source in ("cpu", "calls") else [path]):
            for raw in _json_rows(_tail_lines(file, 256 * 1024, complete=True)[-1500:]):
                items.extend(r for r in _activity(p, source, raw) if not until or r["ts"] <= until)
    items.sort(key=lambda r: r["ts"])
    if zoom == "tool":
        return items
    keys = ("project", "stage", "task", "step")[:("fleet", "project", "stage", "lane", "step").index(zoom)]
    groups = {}
    for r in items:
        k = tuple(r[field] for field in keys)
        group = groups.setdefault(k, dict(zip(keys, k), count=0))
        group["count"] += 1
        group["ts"] = r["ts"]
    return sorted(groups.values(), key=lambda g: g["ts"])


def _timeline_view(args):
    from sampo import cli
    if getattr(args, "web", False) or not getattr(args, "timeline", False):
        raise cli.UsageError("use --zoom and --until with watch --timeline only")
    if args.until is not None and not _utc(args.until):
        raise cli.UsageError("use UTC for --until, for example 2026-12-15T18:00:00Z")
    p = cli.resolve(args, create=False)
    zoom = args.zoom or "tool"
    rows = timeline(p, args.until, zoom)
    lines = ["Recent events for " + c.plain(p.slug) + " and unattributed machine activity (last 100 from bounded log tails)"]
    for r in rows[-100:]:
        parts = [r["ts"], r.get("project") or ("fleet" if zoom == "fleet" else "machine")]
        parts += [r[k] for k in ("stage", "task", "step", "tool", "outcome") if r.get(k)]
        if "count" in r:
            parts.append(f"{r['count']} events")
        if r.get("ms") is not None:
            parts.append(f"{r['ms']}ms")
        if r.get("usd") is not None:
            parts.append("$" + str(r["usd"]))
        lines.append(c.plain("  ".join(parts)))
    return cli.out(args, {"zoom": zoom, "until": args.until, "bounded": True, "rows": rows}, "\n".join(lines))


def cmd_watch(args):
    if getattr(args, "timeline", False) or getattr(args, "zoom", None) or getattr(args, "until", None) is not None:
        return _timeline_view(args)
    if getattr(args, "web", False):
        from sampo.factory import serve as fserve  # T-12236: the env var, else the URL `factory install` recorded
        hub = fserve.known_hub_url()
        # T-12236: the Factory is the one web surface; the retired live page server is not started here
        if getattr(args, "url", False):
            if not hub:
                print("no Factory hub configured: run sampo factory install", file=sys.stderr)
                return 1
            print(hub, flush=True)
            return 0
        print("Factory: %s" % hub if hub else "no Factory hub configured: run sampo factory install", flush=True)
        return
    from sampo import cli
    p = cli.resolve(args)
    if args.once:
        print("\n".join(render(gather(p))))
        return
    import curses

    def loop(scr):
        curses.curs_set(0)
        scr.nodelay(True)
        while True:
            h, w = scr.getmaxyx()
            scr.erase()
            for i, line in enumerate(render(gather(p), w - 1)[:h - 1]):
                scr.addnstr(i, 0, line, w - 1)
            scr.addnstr(h - 1, 0, "q quits · refresh %.1fs" % args.interval, w - 1)
            scr.refresh()
            deadline = time.monotonic() + args.interval
            while time.monotonic() < deadline:
                if scr.getch() in (ord("q"), 27):
                    return
                time.sleep(0.05)
    try:
        curses.wrapper(loop)
    except KeyboardInterrupt:
        pass


TYPICAL = ("task_new", "focus", "task_done")  # T-3573: all typical() reads: callers fetch only these


def typical(events):
    """Median minutes from first focus to done per "TYPE/TIER" with 3+ closed tasks, from the ledger: what a size word
    usually means in this project (T-0116)."""
    import statistics
    kind, start, took = {}, {}, {}
    for e in events:
        t, ev = e.get("task"), e.get("event")
        if ev == "task_new" and t:
            d = e.get("data") or {}
            kind[t] = f"{d.get('type')}/{d.get('tier')}"
        elif ev == "focus" and t:
            start.setdefault(t, e.get("ts"))
        elif ev == "task_done" and t in start and t not in took:
            a, b = c.parse_ts(start[t]), c.parse_ts(e.get("ts"))
            if a and b:
                took[t] = (b - a).total_seconds() / 60
    groups = {}
    for t, m in took.items():
        if t in kind:
            groups.setdefault(kind[t], []).append(m)
    return {k: round(statistics.median(v)) for k, v in groups.items() if len(v) >= 3}


_SPLIT_MARKS = (("planning", "task_new"), ("executing", "task_plan"), ("verifying", "ac_check"), ("auditing", "audit"),
                ("closing", "finish"))  # T-1078: the ledger event that starts each stage (stages themselves aren't stored)


def _stage_secs(evs, end):
    """{stage: seconds} for one task's ledger events: each stage runs from its mark to the next mark that came later
    (a stage whose mark is missing or out of order is skipped); the last runs to `end`. T-1137: recorded stage events
    win when the task has any (a stage can recur, so its times add up); older tasks fall back to the proxies."""
    moves = sorted((c.parse_ts(e.get("ts")), (e.get("data") or {}).get("to")) for e in evs if e.get("event") == "stage")
    if moves:
        out = {}
        for i, (t, st) in enumerate(moves):
            if t and st in dict(_SPLIT_MARKS):
                nxt = moves[i + 1][0] if i + 1 < len(moves) else end
                out[st] = out.get(st, 0) + max(0, round((nxt - t).total_seconds()))
        return out
    first = {}
    for e in evs:
        t = c.parse_ts(e.get("ts"))
        if t and (e.get("event") not in first or t < first[e["event"]]):
            first[e["event"]] = t
    marks, last = [], None
    for st, ev in _SPLIT_MARKS:
        if ev in first and (last is None or first[ev] > last):
            marks.append((st, first[ev]))
            last = first[ev]
    return {st: max(0, round(((marks[i + 1][1] if i + 1 < len(marks) else end) - t).total_seconds()))
            for i, (st, t) in enumerate(marks)}


def splits(events, act):
    """T-1078: the active task's seconds in each stage so far against the median for closed tasks of its type and tier
    (3+ samples per stage); sign is "over"/"under"/"even" with a typical, else None."""
    import datetime
    import statistics
    by, kind = {}, {}
    for e in events:
        if e.get("task"):
            by.setdefault(e["task"], []).append(e)
            if e.get("event") == "task_new":
                d = e.get("data") or {}
                kind[e["task"]] = f"{d.get('type')}/{d.get('tier')}"
    want = f"{act.type}/{act.tier}"
    samples = {}
    for t, evs in by.items():
        done = [x for x in evs if x.get("event") == "task_done"]
        if t != act.id and kind.get(t) == want and done:
            for st, s in _stage_secs(evs, max(c.parse_ts(x.get("ts")) for x in done)).items():
                samples.setdefault(st, []).append(s)
    out = []
    for st, s in _stage_secs(by.get(act.id, []), datetime.datetime.now(datetime.timezone.utc)).items():
        v = samples.get(st, [])
        typ = round(statistics.median(v)) if len(v) >= 3 else None
        out.append({"stage": st, "secs": s, "typical": typ, "delta": None if typ is None else s - typ,
                    "sign": None if typ is None else "over" if s > typ * 1.1 else "under" if s < typ * 0.9 else "even"})
    return out


def brainstorm(p):
    """The newest brainstorm (T-0124): while fm ideas runs, how many lens answers are in and the ideas so far; after,
    how many ideas and the first ones. None when the project has none. A run that never wrote ideas.md and started
    over an hour ago counts as stopped."""
    import re
    root = os.path.join(p.dir, "research")
    try:
        name = max(d for d in os.listdir(root) if d.startswith("brainstorm-") and os.path.isdir(os.path.join(root, d)))
    except (OSError, ValueError):
        return None
    d = os.path.join(root, name)
    try:
        with open(os.path.join(d, "status.json"), encoding="utf-8") as f:
            st = json.load(f)
    except (OSError, ValueError):
        st = {}
    answers = sorted(f for f in os.listdir(d) if f.endswith(".md") and f != "ideas.md")
    age_h = round((time.time() - os.path.getmtime(d)) / 3600, 1)  # T-0146: an old one folds to a line in the pane
    if os.path.exists(os.path.join(d, "ideas.md")):
        with open(os.path.join(d, "ideas.md"), encoding="utf-8") as f:
            body = f.read().split("## New ideas per lens")[0]
        ideas = [ln[2:].strip() for ln in body.splitlines() if ln.startswith("- ")]
        made = os.path.getmtime(os.path.join(d, "ideas.md"))  # T-0196: a slate recorded after it grounded its ideas
        grounded = any(f.startswith("brainstorm-") and f.endswith(".md") and os.path.getmtime(os.path.join(root, f)) > made
                       for f in os.listdir(root))
        return {"name": name, "running": False, "answers": len(answers), "count": len(ideas), "ideas": ideas[:8],
                "age_h": age_h, "grounded": grounded}
    ideas = []
    for a in answers:
        with open(os.path.join(d, a), encoding="utf-8") as f:
            ideas += [c.plain(t).strip() for t in re.findall(r"(?m)^\s*[-*]\s*\*\*(.+?)\*\*", f.read())]
    ideas = list(dict.fromkeys(ideas))
    running = (c.age_days(st.get("started")) or 1) * 24 < 1
    return {"name": name, "running": running, "answers": len(answers),
            "expected": len(st.get("lenses") or []) * int(st.get("rounds") or 1), "count": len(ideas), "ideas": ideas[:8],
            "age_h": age_h}


def brainstorm_note(p, after_h=1.0, within_h=24):
    """T-6004: one line for sampo next about the newest brainstorm, once it is an hour old: its ideas wait for a research note
    that grounds them (ideas.md written, nothing newer after it), said until one does, however old; the night's own first
    grounding of it (ideas.ground), for a day; or a run that stopped before its ideas.md, for a day. '' otherwise, and for
    a running one (the facts are brainstorm())."""
    bs = brainstorm(p)
    if not bs or bs["running"] or bs["age_h"] < after_h:
        return ""
    if "grounded" not in bs:  # no ideas.md: a run that died with its status.json and its lens answers
        if bs["age_h"] > within_h:
            return ""
        return (f" · brainstorm {bs['name']} stopped {bs['age_h']:g} h ago after {bs['answers']} lens answer(s) and wrote "
                f"no ideas.md: it died (read its status.json in research/{bs['name']})")
    if bs["grounded"]:
        path = os.path.join(p.dir, "research", f"{bs['name']}-grounded.md")
        try:
            with open(path, encoding="utf-8") as f:
                new = re.match(r"# \S+ grounded by the night: (\d+) of (\d+) ", f.readline())
            fresh = time.time() - os.path.getmtime(path) <= within_h * 3600
        except OSError:
            return ""
        return (f" · the night grounded {bs['name']}: {new[1]} of {new[2]} idea(s) match nothing built or planned "
                f"(sampo research show {bs['name']}-grounded)") if new and fresh else ""
    return (f" · brainstorm {bs['name']}: {bs['count']} idea(s) not grounded {bs['age_h']:g} h after its ideas.md "
            f"(read them: sampo research show {bs['name']})")


LEARNED_TTL_S = 120
SLOW_TTL_S = 900  # T-3580: a week's lessons, the Brier line, muted finders: ~2.5 s CPU to count, the same news 15 min


def _kept(p, name, build, ttl=LEARNED_TTL_S):
    """build(), kept in the project's state for ttl seconds: every pane poll is a new process (no in-process memo
    helps), and a count two minutes old is the same news. T-3542: under cache/, so a rewrite never moves the state
    folder the mod watches (each one woke its next poll)."""
    path = os.path.join(p.dir, "cache", name)
    try:
        with open(path, encoding="utf-8") as f:
            hit = json.load(f)
        if time.time() - hit["at"] < ttl:
            return hit["value"]
    except (OSError, ValueError, KeyError, TypeError):
        pass
    value = build()
    c.write_atomic(path, json.dumps({"at": time.time(), "value": value}))
    return value


def _learned_line(p):
    """T-1045: what Sampo learned this week, the pane's idle line (a week's ledger and briefs cost ~0.45 s to count)."""
    from sampo import cost
    return _kept(p, "learned-line.json", lambda: cost.learned(p, 7, len(cost._week(p, 7)[0]))["line"], SLOW_TTL_S)


_PATHS = ("watch", "watch_now", "trust_file", "risk_files", "root")  # paths a surface stats or writes: kept as they are
_ESCAPES = re.compile(r"\x1b\[[0-?]*[ -/]*[@-~]|\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)?|\x1b.")  # CSI, OSC, ESC x


def _shown(x, key=None):
    """T-1674: every string of the view as plain text (newlines kept): Claude Code refuses the whole pane when a text
    child holds a control character, and a task title or step can hold anything."""
    if key in _PATHS:
        return x
    if isinstance(x, dict):
        return {k: _shown(v, k) for k, v in x.items()}
    if isinstance(x, list):
        return [_shown(v, key) for v in x]
    return c.plain_lines(_ESCAPES.sub("", x)) if isinstance(x, str) else x


def _cpu_series(p):
    from sampo import cpu
    return cpu.series(cpu.goal(p))


def _board_layout(p):
    """T-3739: the Board's layout as the pane reads it: order, hidden, span, height, from (board imports this module)."""
    from sampo import board
    return board.layout_short(p)


def _guarded(fn):
    """A pane section that fails is left out, never the whole view (the mod renders what it gets)."""
    try:
        return fn()
    except Exception:
        return None


def _unproven(got):
    """T-2395: {n, top}: how many done tasks no run proved, and the kind most of them need, from
    c.unproven_summary(p, c.PROOF_DAYS) (the cached rollup; T-3580: read once per view, the band's signal shares it)."""
    counts = got.get("counts") or {}
    return {"n": got["n"], "top": max(counts, key=lambda k: (counts[k], k)) if counts else None}


def _weekly_lean(p):
    from sampo import budget
    return budget.weekly_lean(p)


ALL_IN_TTL_S = 300  # T-14206: today's all-in bill walks the transcripts at most this often; the pane polls far more


def _all_in_today(p):
    """T-14206: today's all-in dollars (every transcript family, allin.rollup over one day), kept in the project's state
    for ALL_IN_TTL_S so a poll reads a file. None when today has no priced reply."""
    from sampo import allin
    day = c.clock().strftime("%Y-%m-%d")
    path = os.path.join(p.dir, "allin-today.json")
    last = None  # today's value last stored, fresh or not
    try:
        with open(path, encoding="utf-8") as f:
            got = json.load(f)
        if got.get("day") == day:
            last = got.get("usd")
            if time.time() - float(got.get("at") or 0) < ALL_IN_TTL_S:
                return last
    except (OSError, ValueError, TypeError, AttributeError):
        pass
    if not os.environ.get("FOREMAN_UI_HEAVY_REFRESH"):  # a poll reads the file; only the detached refresh walks transcripts
        return last
    usd = last
    try:
        r = allin.rollup(p, days=1)
        usd = next((x["usd"] for x in r["per_day"] or [] if x["day"] == day), None)
    except Exception as e:  # noqa: BLE001 - said in the log; the stamp below keeps a failing walk from repeating per refresh
        c.log_event(p, "allin_today_failed", data={"why": c.fit(str(e), 200)})
    c.write_atomic(path, json.dumps({"day": day, "at": time.time(), "usd": usd}), durable=False)
    return usd


def _budget(p=None):
    """T-0228: today's spend against the caps (fm budget), for the pane."""
    from sampo import budget
    rows = budget.ledger(limit=None)
    usd, tokens = budget.spent(rows)
    cur, high = budget.effective(p)
    by = {}
    for e in rows:
        f = by.setdefault(str(e.get("feature")), {"feature": str(e.get("feature")), "usd": 0.0, "runs": 0, "tokens": 0})
        f["usd"] = round(f["usd"] + budget.charged(e), 4)
        f["runs"] += e.get("runs") or 0
        f["tokens"] += e.get("tokens") or 0
    top = sorted(by.values(), key=lambda f: -(f["usd"] + f["tokens"] / 1e6))[:4]
    return {"today_usd": usd, "today_assumed_usd": budget.assumed_in(rows), "subagent_tokens": tokens, "caps": cur, "halved": high,
            "subagents_paused": budget.subagent_pause(p), "top": top,
            "all_in_today_usd": _guarded(lambda: _all_in_today(p))}  # T-14206: the whole bill beside Sampo's runs


def _bench(p, events):
    """T-0228: the bench's case count, its newest run and the latest fm evolve generations, or None."""
    folder = os.path.join(p.dir, "bench")
    try:
        with open(os.path.join(folder, "cases.json"), encoding="utf-8") as f:
            cases = len(json.load(f))
    except (OSError, ValueError, TypeError):
        cases = 0
    last = None
    results = os.path.join(folder, "results")
    names = [n for n in (os.listdir(results) if os.path.isdir(results) else []) if n.endswith(".json")]
    if names:
        newest = max(names, key=lambda n: os.path.getmtime(os.path.join(results, n)))
        try:
            with open(os.path.join(results, newest), encoding="utf-8") as f:
                r = json.load(f)
            rows = r.get("cases") or []
            last = {"label": r.get("label") or newest[:-5], "passed": sum(1 for x in rows if x.get("pass")),
                    "total": len(rows), "cost_usd": round(sum(x.get("cost_usd") or 0 for x in rows), 2),
                    "at": r.get("at")}
            scores = [x["score"] for x in rows if isinstance(x.get("score"), (int, float))]
            if scores:  # T-0280: judged cases' mean score
                last["score"] = round(sum(scores) / len(scores), 1)
            if any("complaints" in x for x in rows):  # a soak: what the shadow user had to repeat
                last["repeats"] = sum(len(x.get("complaints") or []) for x in rows)
        except (OSError, ValueError, AttributeError, TypeError):
            pass
    evolve = [dict({k: (e.get("data") or {}).get(k) for k in ("kept", "branch", "target", "why")}, at=e.get("ts"))
              for e in reversed(events) if e.get("event") == "evolve"][:3]
    verdicts = [{"kind": e["event"][6:], "ok": (e.get("data") or {}).get("ok"),
                 "verdict": (e.get("data") or {}).get("verdict"), "at": e.get("ts")}
                for e in reversed(events) if e.get("event") in ("bench_duel", "bench_versions")][:2]
    return ({"cases": cases, "last": last, "evolve": evolve, "verdicts": verdicts}
            if cases or last or evolve or verdicts else None)


def _research_asks(events):
    """T-0228: the newest fm research ask notes with their claim counts."""
    return [{"name": d.get("name"), "claims": d.get("claims"), "verified": d.get("verified"),
             "not_found": d.get("not found"), "unchecked": d.get("unchecked"), "at": e.get("ts"),
             "conflicts": d.get("conflicts") or 0, "single": d.get("single") or 0}  # T-0277
            for e in reversed(events) if e.get("event") == "research" and "claims" in (d := e.get("data") or {})][:3]


_FRESH = {"at": 0, "ino": None, "head": "", "tail": "", "rows": []}


def _grep_kept(p, name, paths, needle, row, since):
    """row(e) for each JSON object on a line of `paths` holding `needle` (bytes), oldest first, where row keeps it (not
    None) and its first item (a ts or a day) is at or after `since`. T-3580: kept in cache/<name> with how far each file
    was read, so a run parses only what was appended since (each pane poll re-read ~90 MB of ledgers and events whole);
    rows older than `since` are dropped as they age out. A file with another inode, or other first or last-read bytes
    (fm tidy rolled or rotated it, even one that grew back past the offset), is read whole again; a half-written last
    line waits for the next run. Missing files and malformed lines are skipped."""
    cpath = os.path.join(p.dir, "cache", name)
    try:
        with open(cpath, encoding="utf-8") as f:
            kept = json.load(f)
    except (OSError, ValueError):
        kept = {}
    kept, out, now = kept if isinstance(kept, dict) else {}, [], {}
    for path in dict.fromkeys(paths):
        k = kept.get(path)
        k = k if isinstance(k, dict) and isinstance(k.get("at"), int) and isinstance(k.get("head"), str) \
            and isinstance(k.get("tail"), str) and isinstance(k.get("rows"), list) else _FRESH
        head, tail = k["head"].encode("latin-1"), k["tail"].encode("latin-1")
        try:
            with open(path, "rb") as f:
                ino = os.fstat(f.fileno()).st_ino
                same = k["at"] >= len(tail) and k["ino"] == ino and f.read(len(head)) == head
                if same:
                    f.seek(k["at"] - len(tail))
                    same = f.read(len(tail)) == tail
                if not same:
                    k, head, tail = _FRESH, b"", b""
                    f.seek(0)
                data = f.read()
        except OSError:
            continue
        end = data.rfind(b"\n") + 1
        rows = [r for r in k["rows"] if isinstance(r, list) and r and str(r[0] or "") >= since]
        for ln in data[:end].split(b"\n"):
            if needle in ln:
                try:
                    e = json.loads(ln.decode("utf-8", "replace"))
                except (ValueError, RecursionError):
                    continue
                r = row(e) if isinstance(e, dict) else None
                if r is not None and str(r[0] or "") >= since:
                    rows.append(r)
        now[path] = {"at": k["at"] + end, "ino": ino, "head": (head or data[:end][:64]).decode("latin-1"),
                     "tail": (tail + data[:end])[-64:].decode("latin-1"), "rows": rows}
        out += rows
    if now != kept:
        with contextlib.suppress(OSError):
            c.write_atomic(cpath, json.dumps(now))
    return out


def _skills(p):
    """T-0939: this week's Skill tool calls and fm lib card reads (newest first, a name once), uses per name, the map's
    suggested cards and those not read this week. Events without ts or a usable name are skipped; events.jsonl rotated
    by fm tidy (state/logs/) isn't read, so a week straddling a rotation is partial."""
    now = time.time()
    since = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(now - 7 * 86400))
    def call(e):
        mine = e.get("kind") == "tool" and e.get("tool") == "Skill" and e.get("project") == p.slug
        return [e.get("ts"), e.get("target")] if mine else None
    calls = _grep_kept(p, "skill-calls.json", [os.path.join(c.state_dir(), "events.jsonl")], b'"Skill"', call, since)
    ledgers = [os.path.join(p.dir, "archive", f"ledger-{m}.jsonl")
               for m in sorted({since[:7], time.strftime("%Y-%m", time.gmtime(now))})]
    reads = _grep_kept(p, "lib-reads.json", ledgers + [os.path.join(p.dir, "ledger.jsonl")], b'"lib"',
                       lambda e: [e.get("ts"), (e.get("data") or {}).get("cards")] if e.get("event") == "lib" else None,
                       since)
    uses = [(at, i, target, "skill") for i, (at, target) in enumerate(calls)]
    for i, (at, cards) in enumerate(reads):
        uses += [(at, i, n, "card") for n in (cards if isinstance(cards, list) else [])]
    # newest first by ts, then by file order within a second; stable, so one read's cards keep their order
    uses = sorted(((str(at), i, str(n), k) for at, i, n, k in uses if at and n and str(at) >= since),
                  key=lambda u: u[:2], reverse=True)
    counts, recent = {}, []
    for at, _, name, kind in uses:
        counts[name] = counts.get(name, 0) + 1
        if counts[name] == 1 and len(recent) < 8:
            recent.append({"name": c.plain(name)[:80], "kind": kind, "at": at})
    try:
        with open(os.path.join(p.dir, "map.json"), encoding="utf-8") as f:
            suggested = [str(x) for x in json.load(f).get("lib") or []]
    except (OSError, ValueError, AttributeError, TypeError):
        suggested = []
    return {"recent": recent, "counts": counts, "suggested": suggested,
            "unread": [x for x in suggested if x not in counts]}


def _ledger_lines(b):
    """T-0228: the active task's hypotheses, its oracle (example count, open questions) and batch members; T-0261: its
    inconclusive runs and the assumptions nobody checked."""
    hyps = [{"n": n, "status": status, "text": c.plain(text)[:200]} for n, status, text in b.hypotheses()]
    oracle = None
    sec = b.section("Oracle")
    if sec.strip():
        head, _, tail = sec.partition("\nAmbiguities")
        oracle = {"examples": sum(1 for x in head.splitlines() if x.startswith("- ")),
                  "ambiguities": [c.plain(x[2:])[:200] for x in tail.splitlines() if x.startswith("- ")]}
    return {"hypotheses": hyps, "oracle": oracle, "batch": list(b.meta.get("batch") or []),
            "inconclusive": len(b.inconclusive()), "unverified": [c.plain(x)[:200] for x in b.unverified()][:5]}


YOURS = ("user", "steer")  # T-3664: the sources that are the user's own words


def _lanes(p, briefs, sd):
    """T-3664: the open work in lanes, which the queue leaves out: building (a builder is at it), merging (finished,
    its commits wait on a merge) and closing (merged, its close still owed), newest first. The waiting rule is
    live.lanes()'s (T-3170); finished_lanes is cached per lane tip (T-3585), so a poll costs no git call."""
    held = {s["id"] for s in sd["lanes"]}
    finished = set(c.finished_lanes(p, briefs, quiet_min=0))
    out = {"building": [], "merging": [], "closing": []}
    from sampo import bus, lanes
    leased = {}  # T-3701: the files each lane's leases hold, for the pane's LANES picture (one small file read)
    leases = bus._leases()
    for v in leases.values():
        if isinstance(v, dict) and v.get("project") == p.slug and v.get("file") and v.get("task"):
            f = str(v["file"]).partition("::")[0]
            if f not in leased.setdefault(v["task"], []):
                leased[v["task"]].append(f)
    # A finished builder can still be planned. Show its lease wait and the release back to the train.
    for b in sorted((b for b in briefs if b.id in held and (b.status in ("active", "verifying")
                     or b.status == "planned" and lanes._stop(b)[::2] == ("refused", "leased"))),
                    key=lambda b: b.meta.get("updated") or "", reverse=True):
        steps = b.steps()
        lease = lanes.lease_wait(p, b, leases)
        k = ("closing" if str(b.meta.get("lane_stop") or "").startswith("merged ")
             else "merging" if lease or b.id in finished or b.meta.get("builder_returned") else "building")
        title = ("Lease wait · " if lease else "") + c.plain(b.title)
        out[k].append({"id": b.id, "type": b.type, "tier": b.tier, "title": title[:160], "lease_wait": bool(lease),
                       "steps_done": sum(s.done for s in steps), "steps_total": len(steps),
                       "since": b.meta.get("updated"), "files": sorted(c.plain(f)[:120] for f in leased.get(b.id, []))[:12]})
    return out


def _map_core(lanes, by_id):
    """T-12969: the map shows a confirmed running lane, or nothing. Actions still target the lead's focus; a focus with no
    live lane is not drawn as the centre (T-13662 review: an old focus showed for half an hour with no one working it)."""
    from sampo import bus
    for row in (lanes or {}).get("building", ()):
        b = by_id.get(row["id"])
        if not b or b.meta.get("lane_stop"):
            continue
        # A runner's worker stamp supersedes the lead's older builder stamp.
        rec = b.meta.get("worker_proc") or b.meta.get("builder_proc")
        if rec and bus.proc_state(rec) == "alive":
            return dict(id=b.id, stage="building", done=row["steps_done"], total=row["steps_total"])
    return None


def _train(p, briefs):
    """T-3701: the merge train for the pane's MERGE picture, without git: whether one runs (its lock, or a land's, is
    held: a shared lock probe, nothing written), the lanes landed in the last day (the ledger's lane_merge events, and
    when) and the lanes parked in it (a conflict or a refusal on the brief)."""
    import fcntl
    from sampo import lanes as slanes
    running = False
    for name in ("train", "land"):
        try:
            with open(os.path.join(p.dir, name, ".lock"), "rb") as f:
                try:
                    fcntl.flock(f, fcntl.LOCK_SH | fcntl.LOCK_NB)
                    fcntl.flock(f, fcntl.LOCK_UN)
                except BlockingIOError:
                    running = True
        except OSError:
            pass
    now = time.time()
    from sampo import concerns  # T-7779: a merge later undone is no landing (its undo is a lane_merge too)
    events = c.ledger_events(p, ["lane_merge"], c.iso(now - 86400))
    standing = concerns.landed_tasks(events)
    landed = [e for e in events if e.get("task") in standing]
    parked = sum(1 for b in briefs if b.meta.get("lane") and (lambda k: k[0] in ("conflict", "refused") and now - k[1] < 86400)(slanes._stop(b)))
    return {"running": running, "landed": [c.plain(str(e["task"]))[:16] for e in landed[-12:]],
            "landed_at": [str(e.get("ts") or "")[:25] for e in landed[-12:]], "landed_24h": len(landed), "parked": parked,
            "branch": _branch(p.root)}


def _branch(root):
    """T-4008: the branch a train lands on, the main checkout's, read from .git/HEAD without git ('' when detached or
    unreadable): the pane named foreman/build in every repo."""
    try:
        with open(os.path.join(root, ".git", "HEAD"), encoding="utf-8") as f:
            head = f.read().strip()
    except OSError:  # a worktree's .git is a file: the pane runs from the main checkout
        return ""
    return c.plain(head.removeprefix("ref: refs/heads/"))[:60] if head.startswith("ref: refs/heads/") else ""


BOARD_CACHE_S = 30  # T-3701: how often the Board's slow parts are read again for the pane
COMMANDS_TAIL = 120  # T-4008: the events.jsonl lines the 2 s poll reads for the newest sampo commands
COMMANDS_MAX = 12
SAMPO_CMD = re.compile(r"(?:^|\s)(?:\S*/)?(?:sampo|fm)\s+(\S.*)")


def commands(p, tail=1500):
    """The Board's SAMPO part: this project's newest COMMANDS_MAX sampo commands (from the hook's tool events), oldest
    first: each its time, the command from sampo on (the rest of a chain or pipe dropped, redacted) and whether it
    failed. T-4008: here, not in sampo.board, so the 2 s poll reads the newest without importing board (live, urllib)."""
    out, terms = [], None
    for e in c.tail_jsonl(os.path.join(c.state_dir(), "events.jsonl"), tail):
        if not isinstance(e, dict) or e.get("project") != p.slug or e.get("tool") != "Bash" \
                or e.get("kind") not in ("tool", "tool_fail"):
            continue
        m = SAMPO_CMD.search(str(e.get("target") or "").split("\n", 1)[0])
        if m:
            terms = c.private_terms_lenient() if terms is None else terms
            rest = re.split(r"\s*(?:&&|\|\||;|\|)\s*", m.group(1), maxsplit=1)[0]
            cmd = c.fit(c.redact_local(c.cmd_for_log(" ".join(("sampo " + rest).split()), 1 << 20), terms), 96)
            out.append({"at": str(e.get("ts") or ""), "cmd": cmd,
                        "ok": e.get("kind") == "tool" and e.get("ok") is not False})
    return out[-COMMANDS_MAX:]
BOARD_COUNTS_S = 600  # T-3701: … and the card and moon totals, which read every card and moon


def _board_cache_path(p):
    return os.path.join(p.dir, "cache", "board.json")  # cache/: a write at the top would wake the mod's watch


def _board_extras(p):
    """T-3701: the live page Board's slow parts for the pane's LIBRARY, SAMPO, STATE and TESTS panels, as
    cache/board.json holds them. Older than BOARD_CACHE_S (or missing), a detached `fm ui --board-cache` reads them
    again (one at a time: a .building mark as old as that) and this poll answers with what the file holds: the read
    (callcards, card and moon counts, the test modules, live's import) never runs on the 2 s poll."""
    path = _board_cache_path(p)
    try:
        age = time.time() - os.path.getmtime(path)
        with open(path, encoding="utf-8") as f:
            kept = json.load(f)
    except (OSError, ValueError):
        age, kept = None, {}
    if (age is None or not 0 <= age < BOARD_CACHE_S) and os.environ.get("FOREMAN_NO_BACKGROUND"):
        # T-14487: no detached reader will arrive, so rebuild once here and read that back; a failed rebuild keeps the old
        # answer, marked stale, as the heavy part does (T-14265)
        try:
            board_cache(p, nice=False)
            with open(path, encoding="utf-8") as f:
                kept = json.load(f)
        except Exception:
            kept = dict(kept if isinstance(kept, dict) else {}, stale=True)
            with contextlib.suppress(OSError):  # written back: the next retry waits BOARD_CACHE_S, not one poll
                c.write_atomic(path, json.dumps(kept))
    if isinstance(kept, dict):  # T-4008: a sampo command shows within a poll, not up to BOARD_CACHE_S later
        with contextlib.suppress(Exception):
            seen = kept.get("commands") or []
            rows = sorted(seen + [x for x in commands(p, COMMANDS_TAIL) if x not in seen], key=lambda x: str(x.get("at") or ""))
            kept["commands"] = rows[-COMMANDS_MAX:]
    if (age is None or not 0 <= age < BOARD_CACHE_S) and not os.environ.get("FOREMAN_NO_BACKGROUND"):
        mark = path + ".building"
        try:
            fresh = 0 <= time.time() - os.path.getmtime(mark) < BOARD_CACHE_S
        except OSError:
            fresh = False
        if not fresh:
            import subprocess
            with contextlib.suppress(OSError):
                os.makedirs(os.path.dirname(path), exist_ok=True)
                open(mark, "w").close()
                subprocess.Popen([os.path.join(c.PLUGIN_ROOT, "bin", "fm"), "ui", "--board-cache"], cwd=p.root,
                                 stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                 start_new_session=True)
    return kept if isinstance(kept, dict) else {}


def board_cache(p, nice=True):
    """T-3701: `fm ui --board-cache`: the Board's library (calling cards, kept per hour, card and moon counts), state
    tree and newest decision, test modules, newest sampo commands and the CPU by kind, written to cache/board.json
    for the pane. nice=False when it runs inline in the pane's own process (T-14487): os.nice would stay on it."""
    from sampo import board, live
    if nice:
        with contextlib.suppress(OSError):
            os.nice(10)  # a background refresh: never ahead of the work it shows
    path, now = _board_cache_path(p), time.time()
    try:
        with open(path, encoding="utf-8") as f:
            was = json.load(f)
    except (OSError, ValueError):
        was = {}
    out = {"at": c.iso(now)}
    for name, fn in (("library", board.part_library), ("state", board.part_state), ("tests", board.part_tests),
                     ("commands", commands)):
        try:
            out[name] = fn(p)
        except Exception:  # one part down leaves the rest
            out[name] = None
    # the card and moon totals read every card and moon (~8 s here): kept BOARD_COUNTS_S, the rest every refresh
    kept = was.get("counts") if isinstance(was, dict) and isinstance(was.get("counts"), dict) else None
    if kept and isinstance(was.get("counts_at"), (int, float)) and 0 <= now - was["counts_at"] < BOARD_COUNTS_S:
        out["counts"], out["counts_at"] = dict(kept, calling=int((out["library"] or {}).get("calling") or kept.get("calling") or 0)), was["counts_at"]
    else:
        try:
            st = live.stats(p)
            out["counts"] = {"cards": int(st["cards"]["general"]), "ui": int(st["cards"]["ui"]), "moons": int(st["moons"]["candidates"]),
                             "calling": int((out["library"] or {}).get("calling") or 0)}
            out["counts_at"] = now
        except Exception:
            out["counts"] = kept
    try:
        out["cpu"] = _board_cpu(p, was.get("cpu") if isinstance(was, dict) else None)
    except Exception:
        out["cpu"] = None
    os.makedirs(os.path.dirname(path), exist_ok=True)
    c.write_atomic(path, json.dumps(out))
    if not os.environ.get("FOREMAN_NO_BACKGROUND"):
        with contextlib.suppress(Exception):
            from sampo import modkit
            with _build_lock(path + ".kit.lock", wait_s=0) as acquired:
                if acquired:
                    with contextlib.suppress(Exception):
                        from sampo import jobsview
                        jobsview.refresh(p)
                    modkit.refresh(p, out)


def _board_cpu(p, was, proc="/proc"):
    """T-3701: the machine's cores by kind (board.KINDS: tests, claude, models, hooks, other) for the pane's CPU panel,
    as the web Board's: two reads of /proc a second apart (board.cpu_tick), kept with the earlier refreshes' readings
    of the last 30 minutes, averaged a minute a bar. /proc unreadable: the last reading stands."""
    from sampo import board
    board.cpu_tick(proc=proc, every=0)
    time.sleep(1)
    board.cpu_tick(proc=proc, every=0)
    part = board.cpu_part(p)
    if not part["now"]:
        return was
    now, n = time.time(), 1 + len(board.KINDS)
    samples = [x for x in (was or {}).get("samples") or [] if isinstance(x, list) and len(x) == n and 0 <= now - x[0] < 1800]
    samples.append([int(now)] + [part["now"].get(k, 0.0) for k in board.KINDS])
    by = {}
    for x in samples:
        by.setdefault(int(x[0] // 60 * 60), []).append(x[1:])
    minutes = [[m] + [round(sum(col) / len(rows), 2) for col in zip(*rows)] for m, rows in sorted(by.items())]
    return dict(part, minutes=minutes[-30:], samples=samples[-120:])


# The session router writes local wall time. Count generation attempts, including errors, never
# GET probes, POST /count_tokens or a partial line. Its destination is a route, not a model ID.
_ROUTED = re.compile(r"^(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d) to=([a-zA-Z0-9_.-]{1,40}) sess=\S+ POST "
                     r"/v1/(?:messages|chat/completions)(?:\?\S*)? (?:status=\d{3}|failed=\S+)(?: |$)")


def _activity_lines(path, limit, width, since, *, router=False):
    """Expand a bounded, chronological log only when its raw tail may miss the requested window.
    Probes, malformed lines and large records consume space before the display filters run."""
    size = limit * width
    lines = _tail_lines(path, size, complete=router)
    sample = lines[-limit:]
    if since is None:
        return sample
    try:
        if len(lines) <= limit and os.stat(path, follow_symlinks=False).st_size <= size:
            return sample
    except OSError:
        return sample
    if sample:
        try:
            if router:
                import datetime
                first = datetime.datetime.fromisoformat(sample[0][:19])  # router wall time, including non-generation probes
            else:
                first = c.parse_ts(json.loads(sample[0]).get("ts"))
            if first and first.timestamp() < since:
                return sample
        except (AttributeError, OSError, ValueError, OverflowError, RecursionError):
            pass  # an unreadable boundary cannot establish coverage
    return _tail_lines(path, 20000 * width, complete=router)[-20000:]


def _router_rows(limit=2000, *, since=None):
    import datetime
    cache = os.environ.get("XDG_CACHE_HOME") or os.path.expanduser("~/.cache")
    path = os.environ.get("FOREMAN_ROUTER_LOG") or os.path.join(cache, "claude-ops", "llm_router.log")
    if not os.path.isabs(path):  # never read a router log relative to the project, including an override
        return []
    rows = []
    for line in _activity_lines(path, limit, 192, since, router=True):
        m = _ROUTED.match(line)
        if m:
            try:
                at = datetime.datetime.fromisoformat(m[1]).timestamp()
            except (OSError, ValueError, OverflowError):
                continue
            rows.append((at, "sessions", m[2]))
    return rows


def _machine_rows(name, key, limit=2000, *, since=None):
    path = os.path.join(c.state_dir(), name + ".jsonl")
    rows = []
    for e in _json_rows(_activity_lines(path, limit, 256, since)):
        at = c.parse_ts(e.get("ts"))
        a, dest = e.get(key), "claude" if name == "spend" else e.get("to")
        if at and isinstance(a, str) and a and isinstance(dest, str) and dest:
            rows.append((at.timestamp(), a, dest))
    return rows


def _station_calls(now):
    """Expand a busy log independently. Only the router contributes to the 30-minute chart."""
    routed = _router_rows(since=now - 1800)
    rows = list(routed)
    for name, key in (("calls", "from"), ("spend", "feature")):
        rows.extend(_machine_rows(name, key, since=now - 300))
    return rows, routed


def _flows(now=None, rows=None, *, totals=None):
    """The busiest links in the last five minutes and how many calls fell in the last minute."""
    now = time.time() if now is None else now
    since, hot = now - 300, now - 60
    links = {}
    for at, a, to in _station_calls(now)[0] if rows is None else rows:
        if not since <= at <= now:
            continue
        a, to = c.plain(str(a))[:40], c.plain(str(to))[:40]
        link = links.setdefault((a, to), {"from": a, "to": to, "n": 0, "hot": 0})
        link["n"] += 1
        link["hot"] += at >= hot
    if totals is not None:  # T-12969: only the picture has a 16-link cap, never its totals
        totals.update(calls=sum(x["n"] for x in links.values()), hot=sum(x["hot"] for x in links.values()),
                      targets=len({to for _, to in links}), routed=any(a == "sessions" for a, _ in links))
    return sorted(links.values(), key=lambda x: (-x["n"], x["from"], x["to"]))[:16]


def _calls_series(rows, now):
    """UTC minute starts, including this partial minute. No chart without an observed request."""
    first = int(now // 60) - 29
    counts = [0] * 30
    for at, _, _ in rows:
        i = int(at // 60) - first
        if 0 <= i < len(counts) and at <= now:
            counts[i] += 1
    return [[c.iso((first + i) * 60), n] for i, n in enumerate(counts)] if any(counts) else []


def _run_stamp(ts, now):
    """Order a check by its actual time, even when an old cache omits leading zeroes."""
    stamp = c.parse_ts(ts)
    if stamp and int(now) - 86400 <= (at := stamp.timestamp()) <= now:
        return c.iso(at)


def _runs_series(p, now):
    """1 passed, 0 failed, -1 incomplete. An unnamed failure or a missing result cannot turn green."""
    runs = []
    for e in c.ledger_events(p, ["check_run"], c.iso(now - 86400)):
        at, data = _run_stamp(e.get("ts"), now), e.get("data")
        if not at:
            continue
        rows = data.get("results") if isinstance(data, dict) else None
        verdict = -1
        if isinstance(rows, list):
            if any(isinstance(r, dict) and (r.get("failing") or r.get("failing_n")
                   or (type(r.get("exit")) is int and r["exit"] != 0)) for r in rows):
                verdict = 0
            elif (c.check_rows_passed(rows) and not data.get("failed_n") and not data.get("failed")
                  and not data.get("skip_tests") and not any(r.get("since") for r in rows)):
                verdict = 1
        runs.append([at, verdict])
    return sorted(runs, key=lambda row: row[0])[-256:]


def _carry_history(history, prior, now):
    """Keep the last actual observation in each minute. Gaps stay gaps. No titles or session IDs."""
    if not isinstance(prior, dict):
        return
    for key in ("train", "you", "sessions"):
        old = prior.get(key)
        if not isinstance(old, list):
            old = []
        samples = {}
        for point in old[-30:] + history[key]:
            if not isinstance(point, list) or len(point) != 2:
                continue
            at, value = point
            stamp = c.parse_ts(at)
            if not stamp or type(value) is not int or value < 0 or (key == "sessions" and value > 100):
                continue
            epoch = stamp.timestamp()
            minute = int(epoch // 60)
            if (0 <= int(now // 60) - minute < 30 and epoch <= now
                    and (minute not in samples or epoch >= samples[minute][0])):
                samples[minute] = epoch, value
        history[key] = [[c.iso(t), v] for t, v in sorted(samples.values())]


def _context_series(fleet, now):
    """Statusline snapshots already have observation times (fleet.seen). Never re-date an old session on a poll."""
    groups = {}
    for x in fleet:
        if not isinstance(x, dict) or x.get("error") or x.get("session") in (None, "", "-"):
            continue
        value, stamp = x.get("context_pct"), c.parse_ts(x.get("seen"))
        if not stamp or type(value) not in (float, int) or not 0 <= value <= 100:
            continue
        at = stamp.timestamp()
        if 0 <= int(now // 60) - int(at // 60) < 30 and at <= now:
            groups.setdefault(int(at // 60), []).append((at, value))
    return [[c.iso(max(t for t, _ in group)), int(sum(v for _, v in group) / len(group) + 0.5)]
            for _, group in sorted(groups.items())]


def _station_history(p, heavy, rows, now, lanes, fleet, needs, *, publish=False):
    """Plot only recorded readings. The UI publisher saves current waiting counts for the next refresh."""
    if heavy is None:
        tests = _guarded(lambda: _runs_series(p, now)) or []
    else:
        # A detached refresh can be late. Age the bounded result without another ledger scan.
        kept = heavy.get("station_history")
        prior = kept.get("tests") if isinstance(kept, dict) else None
        recent = prior[-256:] if isinstance(prior, list) else []
        tests = [[at, point[1]] for point in recent
                 if isinstance(point, list) and len(point) == 2 and (at := _run_stamp(point[0], now))
                 and type(point[1]) is int and point[1] in (-1, 0, 1)]
        tests.sort(key=lambda row: row[0])  # match cold ordering after normalizing older timestamp spellings
    history = {"models": _calls_series(rows, now), "tests": tests,
               "sessions": _context_series(fleet, now), "train": [], "you": []}
    if publish:
        # Only the short read/modify/write is serialized. A competing reader can use the
        # previous snapshot immediately. Cache hits and detached builders never sample.
        path = _station_path(p)
        with _build_lock(path + ".lock", wait_s=0.0) as acquired:
            if acquired:
                snapshot = _station_snapshot(p, now)
                records, sampled = snapshot.get("station_records", {}), snapshot.get("sampled_at")
                # A slower poll may acquire the lock last. Retain sub-second
                # ordering, but never hold publication behind a clock reset.
                if type(sampled) in (int, float) and now < sampled <= time.time():
                    _carry_history(history, records, now)
                    return history
                observed = snapshot.get("observed_at", {})
                _record_observations(history, records, observed, now, lanes, needs)
                with contextlib.suppress(OSError):
                    c.write_atomic(path, json.dumps({"scope": [p.root, p.lane], "sampled_at": now,
                                                     "observed_at": observed, "station_records": records}))
                return history
    _carry_history(history, _station_records(p, now), now)
    return history


def _record_observations(history, records, observed, now, lanes, needs):
    _carry_history(history, records, now)
    # An idle count is an observation. Only missing readings are gaps.
    records.clear()
    records.update(sessions=history["sessions"], train=[], you=[])
    for key, value in (("train", len(lanes["merging"]) if lanes is not None else None), ("you", needs)):
        if value is not None:
            records[key] = [[c.iso(now), value]]
            observed[key] = now
    _carry_history(records, history, now)


def _worktrees(p, briefs):
    """T-1023: the git worktrees beside the main checkout, for the pane's Agents graph: the branch, the task whose lane
    it is, the Claude Code subagent it was made for (its branch is worktree-agent-<id>), its age and the commits it
    holds that HEAD doesn't."""
    import re
    root = c.git_root(p.root)
    if not root:
        return []
    from sampo import lanes as slanes
    lanes = {os.path.realpath(b.meta["lane"]): b.id for b in briefs if b.meta.get("lane")}
    open_ids = {b.id for b in briefs if b.meta.get("lane") and b.status not in c.CLOSED}  # T-1152
    gone = set(slanes.stopped(p, briefs))  # T-1119: builders whose Claude Code session ended (T-6982: or that returned)
    out = []
    for block in c._git(root, "worktree", "list", "--porcelain").strip().split("\n\n")[1:]:
        f = dict(line.split(" ", 1) for line in block.splitlines() if " " in line)
        path, branch = f.get("worktree"), (f.get("branch") or "").removeprefix("refs/heads/")
        if not path:
            continue
        try:  # the .git file a worktree gets once, when it's made
            age = int(time.time() - os.stat(os.path.join(path, ".git")).st_mtime)
        except OSError:
            age = None
        m = re.fullmatch(r"worktree-agent-([0-9a-f]+)", branch)
        task = lanes.get(os.path.realpath(path))
        out.append({"path": path, "branch": branch, "task": task, "agent": m.group(1) if m else None,
                    "age_s": age, "ahead": None, "stopped": task in gone, "open": task in open_ids})
    out = sorted(out, key=lambda w: w["age_s"] if w["age_s"] is not None else 1 << 40)[:12]  # newest first, then capped
    for w in out:  # one git call each, only for those listed; a detached one's merge state stays unknown (None)
        n = c._git(root, "rev-list", "--count", f"HEAD..refs/heads/{w['branch']}").strip() if w["branch"] else ""
        w["ahead"] = int(n) if n.isdigit() else None
    return out


def _sec(heavy, key, default, build):
    """T-12968: one heavy section. heavy None: built now (the refresh builds every section); a dict: the kept answer
    for `key`, or `default` when the kept answer has none (a poll never builds a heavy section)."""
    return build() if heavy is None else heavy.get(key, default)


def view(p, heavy=None, *, publish=False):
    """The `fm ui --json` view model (v1; its TS twin is mods/sampo-ui/types/index.d.ts): one snapshot for a
    surface to render, built from gather() so it shows what fm watch shows. `heavy`: the kept HEAVY_KEYS answers
    (see _kept_or_built); None builds them."""
    from sampo import doctor, selfcheck
    d = gather(p)
    sd, act = d["sd"], d["active"]
    meta = c.read_meta(p)
    autonomy = sd["autonomy"]
    pending = c.pending_tasks(meta)
    briefs = d["briefs"]
    by_id = {b.id: b for b in briefs}
    active = None
    if act:
        changed = c.last_change(p, act.id)
        pt = c.ptier_hint(p, act)  # T-5715 review: the tier the close will use
        prog = c.audit_progress(act, changed, pt)
        active = dict(c.brief_detail(act), stage=c.stage(act, autonomy, changed, pt, root=p.root), stages=list(c.STAGES),
                      audits={"done": prog["done"], "need": prog["required"]},
                      blockers=act.done_blockers(changed, ptier=pt)[:6], **_ledger_lines(act))
    events = c.ledger_tail(p, 5000)
    if active:
        focused = next((e.get("ts") for e in events if e.get("event") == "focus" and e.get("task") == act.id), None)
        active["on_task_s"] = round((c.age_days(focused) or 0) * 86400) if focused else None
        asked = " ".join(x.lstrip("> ").strip() for x in (act.section("Raw request") or "").splitlines()).strip()
        active["words"] = c.plain(asked or act.title)[:240]  # T-3701: THE LOOP's "you asked", unquoted
        active["splits"] = splits(events, act)
        active["children"] = [{"id": k.id, "title": c.plain(k.title)[:120], "status": k.status,  # T-0711: the tree
                               "steps_done": sum(s.done for s in k.steps()), "steps_total": len(k.steps())}
                              for k in briefs if k.meta.get("parent") == act.id]

    def item(s):
        b = by_id.get(s["id"])
        waits = c.waits_on_user(b, pending, autonomy, p.root) if b else None
        out = {"id": s["id"], "type": s["type"], "tier": s["tier"], "title": s["title"], "status": s["status"],
               "source": s.get("source"), "waits": waits, "steps_done": s["steps_done"], "steps_total": s["steps_total"],
               "age_days": round(c.age_days(s.get("created")) or 0, 1)}
        if waits == "plan approval":  # a yes is given where what it approves is shown
            d = c.brief_detail(b)
            out["plan"] = {"interpretation": c.plain(b.section("Interpretation").strip())[:600],
                           "approach": c.plain(b.section("Approach (options → choice → why)").strip())[:600],
                           "steps": d["steps"], "criteria": d["criteria"]}
        return out

    closed = sorted((b for b in briefs if b.status in c.CLOSED), key=lambda b: b.meta.get("updated") or "",
                    reverse=True)[:5]
    today = time.strftime("%Y-%m-%d", time.gmtime())  # closed today by the ledger, not "saved today" (any later edit)
    done_ids = {b.id for b in briefs if b.status == "done"}
    days = [time.strftime("%Y-%m-%d", time.gmtime(time.time() - 86400 * n)) for n in range(13, -1, -1)]
    closes = _closes_since(p, days[0])
    # T-0909: the pane's day bars, today last; a task counts once a day, and only while it is still done
    done_days = [len({t for dt, t in closes if dt == x} & done_ids) for x in days]
    today_done = done_days[-1] if days[-1] == today else len({t for dt, t in closes if dt == today} & done_ids)
    lat = [ms for vals in d["latency"].values() for ms in vals]
    bs = brainstorm(p)
    resume = meta.get("resume_after_reload") or None
    resume_age = c.age_days(resume.get("at")) if isinstance(resume, dict) else None
    # T-3580: read once each, for the view and the band's signals
    d.update(hook_errors=len(doctor.recent_hook_errors()))
    if heavy is None:  # T-12968: the proof read is a heavy section too (_signals takes it from here when it is built)
        d.update(proof=_guarded(lambda: c.unproven_summary(p, c.PROOF_DAYS)))
    lanes = _guarded(lambda: _lanes(p, briefs, sd))
    fleet = _guarded(_fleet) or []
    needs = len({tid for tid in pending if isinstance(tid, str)}.union(
        s["id"] for s in sd["queue"] if s["id"] in by_id and c.needs_approval(by_id[s["id"]], autonomy)))
    now = time.time()
    rows, routed = _guarded(lambda: _station_calls(now)) or ([], [])
    totals = {}
    flows = _guarded(lambda: _flows(now, rows, totals=totals)) or []
    return _shown({
        "v": 1, "project": p.slug, "root": p.root, "stale": False,  # T-12968: the poll sets it while a heavy part is kept
        "mode": {"autonomy": autonomy, "drive": bool(sd["drive"]), "sensitive": bool(sd["sensitive"]),
                 "trust": bool(c.trusted()), "risk_off": _guarded(lambda: __import__("sampo.risk").risk.off_line(p)),
                 "standing": sorted(meta.get("standing") or {})},
        "active": active,
        "map_core": _guarded(lambda: _map_core(lanes, by_id)),
        "next": _sec(heavy, "next", None, lambda: c.plain(c.next_for(p, briefs)[2])),  # T-14312: None = not read yet
        "genesis": sd.get("genesis"),  # T-2118: the tower's next action (fmgenesis.health)
        "queue": [item(s) for s in sd["queue"][:20]], "queue_total": len(sd["queue"]),  # T-3664: the list is capped
        # T-3664: the user's own asks first (intake rank kept within each part): by rank alone 154 discovered items
        # sat above them; lanes: the work the queue leaves out
        "inbox": [item(s) for s in sorted(sd["inbox"], key=lambda s: s.get("source") not in YOURS)[:10]],
        "inbox_total": len(sd["inbox"]), "inbox_yours": sum(s.get("source") in YOURS for s in sd["inbox"]),
        "lanes": lanes or {"building": [], "merging": [], "closing": []},
        "cpu": _guarded(lambda: _cpu_series(p)),  # T-3701: the pane's CPU panel, from state/cpu.json's samples
        "train": _guarded(lambda: _train(p, briefs)),  # T-3701: the pane's MERGE picture
        "flows": flows, "flow_totals": totals or None,
        "station_history": _station_history(p, heavy, routed, now, lanes, fleet, needs, publish=publish),
        "board": _guarded(lambda: _board_extras(p)) or {},  # T-3701: LIBRARY, SAMPO, STATE, TESTS, from cache/board.json
        # T-3739: the Board's layout (project over global over built-in): the pane draws its panels in this order, skips
        # the hidden ones and widens a spanning one; a broken file reads as built-in (board.layout_view)
        "board_layout": _guarded(lambda: _board_layout(p)),
        "blocked_total": len(sd["blocked"]),  # T-1026: the pane's work bar
        "approvals": [{"task": a.get("task"), "allow": list(a.get("allow") or []), "why": c.plain(a.get("why") or "")}
                      for a in meta.get("pending_approvals") or [] if isinstance(a, dict) and a.get("task")],
        "closed": [{"id": b.id, "status": b.status, "title": c.plain(b.title)[:120],  # T-0473: the close-out card
                    "grade": b.meta.get("verified") if b.status == "done" else None,
                    "lenses": sorted({lens for lens, _, _ in b.audits()}) if b.status == "done" else []}
                   for b in closed],
        "signals": _sec(heavy, "signals", [], lambda: _guarded(lambda: _signals(sd, d, p)) or []),  # T-0472
        "fleet": fleet,  # T-0711
        "models": {"downgraded": _guarded(__import__("sampo.modelup").modelup.downgraded) or []},  # T-3742
        "today_done": today_done,
        "learned": _guarded(lambda: _learned_line(p)),  # T-1045
        "look": _guarded(lambda: __import__("sampo.taste").taste.roll_line()),  # T-1672: the look of the day, once taste exists
        "done_days": done_days,
        "trust_file": c.trust_path(),  # where /fm-trust on writes (the mod, never a tool call)
        "risk_files": [os.path.join(c.state_dir(), "risk_off.json"), os.path.join(p.dir, "risk_off.json")],  # T-3752: /fm-risk off
        # T-0145: a driven turn ended so a session's mod could reload; that mod starts the next turn (fresh ones only)
        "resume_after_reload": resume if resume_age is not None and resume_age * 1440 < 10 else None,
        "typical": typical(events),
        "brainstorm": bs,
        "loop": _guarded(lambda: __import__("sampo.loop").loop.view(p)),  # T-1057: the forever loop's round
        "worktrees": _sec(heavy, "worktrees", [], lambda: _guarded(lambda: _worktrees(p, briefs)) or []),  # T-1023
        "budget": _guarded(lambda: _budget(p)),  # T-0228
        "unproven": _sec(heavy, "unproven", None,  # T-2395: the band's proof line; T-14312: None = not read yet
                         lambda: _guarded(lambda: _unproven(d["proof"])) or {"n": 0, "top": None}),
        "bench": _guarded(lambda: _bench(p, events)),
        "research": _guarded(lambda: _research_asks(events)) or [],
        "vetoes": _guarded(lambda: [c.plain(str(v.get("said", "")))[:200] for v in c.vetoes(p)][::-1][:3]) or [],  # T-0251
        "revisit": _sec(heavy, "revisit", [], lambda: _guarded(lambda: [  # T-0247
        {"date": dt, "decision": c.plain(x)[:200], "why": c.plain(w)} for dt, x, w in c.fired_decisions(p)]) or []),
        "recent": d["recent"],
        "history": _guarded(lambda: _history(events, by_id)) or [],  # T-1026
        "skills": _guarded(lambda: _skills(p))
        or {"recent": [], "counts": {}, "suggested": [], "unread": []},  # T-0939
        "health": {"hook_p95_ms": round(_pct(lat, 0.95)) if lat else None, "guard_blocks": len(d["guard"]),
                   "hook_errors": d["hook_errors"], "paused_hooks": doctor.paused_hooks()},
        "watch": _watch(p)
        + ([os.path.join(p.dir, "research", bs["name"])] if bs and bs["running"] else []),  # each lens answer moves it
        "watch_now": _watch_now(p, act),  # T-3580
        "latency": [round(ms) for ms in d["series"]],
        "palette_custom": _guarded(c.pane_palette) or {},  # T-1717: fm design tokens --to pane --save
        "weekly_lean": _guarded(lambda: _weekly_lean(p)) is not False,  # T-3049: false: the pane's economy mode ignores weekly usage here
        "alerts": _guarded(lambda: selfcheck.alerts(p)) or [],  # T-4118: the day's tells, toasted once
        "checks": d["checks"] and _guarded(lambda: {"at": d["checks"].get("ts"), "results": [
            {"cmd": c.cmd_for_log(r.get("cmd"), 200), "exit": r.get("exit"), "s": r.get("s"), "note": r.get("note")}
            for r in (d["checks"].get("data") or {}).get("results") or []]}),
    })


def _closes_since(p, first):
    """T-0909: {(day, task)} for every task_done from `first` (YYYY-MM-DD) on: the whole ledger, not a tail (a busy
    project's 5000 events spanned six days), and the month `first` falls in from the archive fm tidy rolls past months
    into. Only task_done lines are parsed, and T-3580 only those appended since the last run."""
    rows = _grep_kept(p, "closes.json", [os.path.join(p.dir, "archive", f"ledger-{first[:7]}.jsonl"),
                                         os.path.join(p.dir, "ledger.jsonl")], b'"task_done"',
                      lambda e: [str(e.get("ts") or "")[:10], e.get("task")] if e.get("event") == "task_done" else None,
                      first)
    return {(dt, t) for dt, t in rows}


def _fleet():
    from sampo import bus
    return bus.fleet()


def _signals(sd, d, p=None):
    """T-0472: what the band shows as one quiet glyph, only when something is amber or red: a gate failing now, usage
    ahead of its pace, blocked tasks, hook errors, a finder your drops muted (T-2127). Calm: []."""
    from sampo import budget
    from sampo import find
    out = []
    for r in ((d.get("checks") or {}).get("data") or {}).get("results") or []:
        if r.get("exit"):
            out.append({"level": "red", "text": f"gate failing: {c.plain(str(r.get('cmd')))[:80]}"})
    from sampo import modelup  # T-3742: a session the refusal fallback dropped to a lower model
    for r in modelup.downgraded():
        out.append({"level": "amber", "text": c.plain(modelup.summary(r))[:200]})
    pace = budget.degrade()
    if pace:
        out.append({"level": "amber", "text": f"usage ahead of pace ({c.plain(str(pace))[:80]})"})
    if sd.get("blocked"):
        out.append({"level": "amber", "text": f"{len(sd['blocked'])} blocked"})
    g = sd.get("genesis") or {}
    if g.get("kind") in ("blocked", "stopped", "fatal"):  # T-2118: the tower can't go on by itself
        out.append({"level": "red" if g["kind"] == "fatal" else "amber",
                    "text": f"genesis gen {g['gen']} {g['kind']}: {c.plain(g['action'])[:120]}"})
    from sampo import mandate
    gv = (mandate.fresh_verdict(p) if p else None) or {}  # T-2141: the stored verdict only, no check runs here
    if gv.get("verdict") == "stopped":
        out.append({"level": "amber", "text": c.plain(f"goal stopped: {c.fit(str((gv.get('causes') or ['no cause stored'])[0]), 100)}")})
    from sampo import grants as sgrants  # T-2378: install grants waiting on the user (a brief scan, kept like the others)
    grants = _kept(p, "grants-line.json", lambda: sgrants.line(p)) if p else ""
    if grants:
        out.append({"level": "amber", "text": c.plain(grants)[:200]})
    from sampo import lanes as slanes  # T-10418: the oldest hand close's age (a brief scan, kept like the others)
    hand = _kept(p, "hand-close-line.json", lambda: slanes.hand_close_signal(c.load_briefs(p))) if p else ""
    if hand:
        out.append({"level": "amber", "text": c.plain(hand)})
    proof = d.get("proof")  # T-2395: keyed cache, no TTL; T-3580: view read it
    if proof and proof.get("n"):
        out.append({"level": "amber", "text": c.plain(c.unproven_line(proof["n"], proof.get("counts")))[:200]})
    from sampo import triggers  # T-2364: what ran or waits by itself (lanes and books read), kept like the others
    sr = _kept(p, "self-running-line.json", lambda: triggers.self_running(p)["line"]) if p else ""
    if sr:
        out.append({"level": "amber", "text": c.plain(sr)[:200]})
    from sampo import outcomes  # T-2344: parked doors and a Brier worse than the base rate; outcomes() is slow, so kept
    judged = _kept(p, "judgment-line.json", lambda: outcomes.band_line(p), SLOW_TTL_S) if p else ""
    if judged:
        out.append({"level": "amber", "text": c.plain(judged)[:200]})
    errors = d.get("hook_errors")
    if errors:
        out.append({"level": "amber", "text": f"{errors} hook error(s)"})
    # precision() reads the archive and, once a lead is done, git log for reverts: ~180 ms, kept like the learned line
    muted = _kept(p, "find-muted.json", lambda: sorted(k for k, v in find.precision(p).items() if v < find.FLOOR),
                  SLOW_TTL_S) if p else []
    if muted:
        out.append({"level": "amber", "text": f"fm find muted ({', '.join(muted)}): you dropped most of its leads"})
    return out


def _check_mod(args):
    """Test the installed mod in a temporary home. Only the requested chat preview needs the signed-in prompt."""
    import subprocess
    import tempfile
    from pathlib import Path
    from sampo import cli, train
    mod = Path(__file__).resolve().parents[3] / "mods" / "sampo-ui"
    if not (mod / ".claude-plugin" / "plugin.json").is_file():
        raise cli.UsageError("Sampo's UI mod is missing from this installation")
    env = dict(PATH=os.environ.get("PATH", os.defpath), LANG="C.UTF-8", NO_COLOR="1", TERM="dumb",
               CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC="1", DISABLE_AUTOUPDATER="1")
    pair = args.ui_action == "chat-shot"
    command = ([sys.executable, str(mod / "tools" / "shot.py"), "pair"] if pair else
               ["claude", "plugin", "test", str(mod)])
    with tempfile.TemporaryDirectory(prefix="sampo-mod-") as home:
        env.update(HOME=home, TMPDIR=home)
        if pair:
            account = os.environ.get("HOME", "")
            if not os.path.isabs(account):
                raise cli.UsageError("chat-shot requires an absolute HOME for the signed-in chat prompt")
            env["HOME"] = account
        try:
            with subprocess.Popen(command, env=env,
                                  cwd=home, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                                  errors="replace", start_new_session=True) as child:
                try:
                    out, _ = child.communicate(timeout=120)
                except subprocess.TimeoutExpired:
                    c.kill_group(child)
                    child.wait()
                    raise cli.UsageError("Sampo UI check timed out after 120 s")
        except OSError as exc:
            raise cli.UsageError(f"cannot start the local UI check: {exc.strerror}") from exc
        if pair:
            frames = Path(home, "frames")
            images = [frames / name for name in ("before.png", "after.png")]
            if child.returncode or any(not path.is_file() or not path.stat().st_size for path in images):
                detail = next((line for line in reversed(out.splitlines()) if line.startswith("RuntimeError:")), "")
                raise cli.UsageError(f"no chat preview pair. Check tmux, Pillow and the local chat prompt. {detail}".strip())
            import shutil
            result = Path(tempfile.mkdtemp(prefix="sampo-chat-"))
            for path in images:
                shutil.move(str(path), str(result / path.name))
            return cli.out(args, dict(directory=str(result), files=[p.name for p in images]),
                           f"{result}/before.png and {result}/after.png")
    failures = train.mod_failures(out)
    passed = re.findall(r"(?m)^[ \t]*(\d+) pass[ \t]*$", out)
    failed = re.findall(r"(?m)^[ \t]*(\d+) fail[ \t]*$", out)
    total = re.findall(r"(?m)^Ran (\d+) tests? across ", out)
    ok = (child.returncode == 0 and not failures and len(passed) == 1 and passed == total
          and passed[0] != "0" and failed == ["0"])
    if ok:
        message = f"{passed[0]} pass"
    elif failures:
        message = "\n".join(failures)
    else:
        why = c.fit(c.plain(c.redact(c.first_error_line(out))), 180)
        message = f"mod tests failed or missing a complete result (exit {child.returncode}) {why}".strip()
    cli.out(args, dict(ok=ok, failures=failures, summary=message), message)
    return 0 if ok else 1


def cmd_ui(args):
    """fm ui --json: the view model for the foreman-ui mod and any other surface; {"v": 1, "project": null} outside a
    project (never creates one)."""
    from sampo import cli
    cols, light = getattr(args, "kit", None), bool(getattr(args, "kit_light", False))
    if cols is not None or light or getattr(args, "kit_have", None) is not None or getattr(args, "kit_svg", False):
        from sampo import modkit
        if (cols is None or not modkit.MIN_COLS <= cols <= modkit.MAX_COLS or not args.json or args.follow
                or args.ui_action or args.demo or args.board_cache):
            raise cli.UsageError("use ui --json --kit COLS (20–120) [--kit-have DIGEST] [--kit-svg] [--kit-light]")
    if getattr(args, "ui_action", None):
        if args.demo or args.follow or args.board_cache:
            raise cli.UsageError("UI checks run separately from --demo, --follow and --board-cache")
        return _check_mod(args)
    if getattr(args, "demo", False):  # T-0962: a canned view (ui-demo.json) for building a surface without a project
        with open(os.path.join(os.path.dirname(os.path.abspath(os.path.dirname(__file__))), "ui-demo.json"), encoding="utf-8") as f:
            return print(json.dumps(json.load(f)))
    try:
        p = cli.resolve(args, create=False)
    except cli.UsageError:
        p = None
    if getattr(args, "board_cache", False):  # T-3701: the detached refresh _board_extras starts
        return board_cache(p) if p else None
    if os.environ.get("FOREMAN_UI_HEAVY_REFRESH") and p:  # T-12968: the detached refresh _start_heavy_refresh starts
        return heavy_cache(p)
    if getattr(args, "follow", False) and p:
        return _follow(lambda: view(p), lambda v: v["watch_now"] + v["watch"], args.interval)
    if getattr(args, "json", False):
        if not p:
            return print(json.dumps({"v": 1, "project": None}))
        if cols is not None:
            with contextlib.suppress(Exception):
                modkit.request(p, cols, light)
        with _git_kept(p), c.git_seen():  # T-13806: the view reads and never writes: each git question once a build
            text = _cached_view(p)
        # Resolve scope again even on a kept UI response. Jobs and kit
        # payloads never enter the stale UI cache.
        from sampo import jobsview
        payload = json.loads(text)
        payload["jobs"] = _guarded(lambda: jobsview.cached(p)) or {"rows": [], "more": 0}
        if cols is not None:
            payload["kit"] = modkit.view(p, cols, args.kit_have, args.kit_svg, light)
        return print(json.dumps(payload))
    v = view(p) if p else {"v": 1, "project": None}
    a = v.get("active")
    print(f"{v['project'] or 'not a Sampo project'}" + (f" · {a['id']} {a['stage']}" if a else "")
          + (f"\nNext: {v['next']}" if v.get("next") else ""))


UI_CACHE_S = 10  # T-3542: how long a kept view may stand (FOREMAN_UI_CACHE_S; 0: never kept)
UI_MIN_BUILD_S = 15  # T-13836: the least time a kept view stands after its build ends (FOREMAN_UI_MIN_BUILD_S)
HEAVY_S = 60  # T-12968: how old the heavy sections may be (FOREMAN_UI_HEAVY_S) before a detached refresh reads them again
HEAVY_BUILD_S = 300  # T-12968: the refresh's .building mark stays fresh this long (a build under load took 133 s)
# T-12968: the sections a poll never builds: each reads the lanes, the ledgers or the proof cache (the measured slow ones)
HEAVY_KEYS = ("next", "worktrees", "unproven", "revisit", "signals", "station_history")


def _watch(p):
    """The busy paths a surface stats to know the view moved (a running brainstorm's folder joins them in view): they
    move with every tool call, so the mod reruns fm ui for them at most every 10 s (T-3580). Not the state folder: every
    derived file a reader rewrites there moved it (risk.json, genesis-step.json: several a second while lanes run)."""
    return [os.path.join(p.dir, "tasks"), os.path.join(p.dir, "ledger.jsonl")]


def _watch_now(p, act=None):
    """T-3580: what the user acts on, which the mod reruns fm ui for at once: meta.json (drive, autonomy, a pending
    approval, the pause flag), asks.json, the trust record, the PANIC flag, the Board's two layout files (T-3739: a
    saved layout redraws the pane's panels) and the active task's brief (its focus moving off, a step done)."""
    return [os.path.join(p.dir, "meta.json"), os.path.join(p.dir, "asks.json"), c.trust_path(),
            os.path.join(c.state_dir(), "risk_off.json"), os.path.join(p.dir, "risk_off.json"),
            os.path.join(c.state_dir(), "PANIC"), os.path.join(c.state_dir(), "board-layout.json"),
            os.path.join(p.dir, "board-layout.json")] + ([act.path] if act and act.path else [])


def _ui_key(p, watch):
    """T-3542: what a kept view stands on: the checkout, its lane and HEAD, and (inode, mtime, size) of each watched path
    (T-3580: what the user acts on, then the ledger, the tasks folder, a running brainstorm's). Derived files in the
    state folder follow the keyed inputs, and the rest is bounded by the age."""
    out = [p.root, p.lane, c._git(p.root, "rev-parse", "HEAD").strip()]
    for path in watch:
        try:
            st = os.stat(path)
            out.append([path, st.st_ino, st.st_mtime_ns, st.st_size])
            if path == c.trust_path():  # expiry changes the visible mode even when the file stands still
                out[-1].append(bool(c.trusted()))
        except OSError:
            out.append([path])
    return out


def _cached_view(p):
    """T-3542: json.dumps(view(p)), kept in cache/ui.json while its key holds and for at most FOREMAN_UI_CACHE_S
    seconds: the mod's poll runs fm ui after every tool call, and a rebuild costs ~0.7 s CPU against ~0.1 s for a kept
    one. The age bounds what the key leaves out: clocks, events.jsonl (hook timings, skills), the bus, lane commits.
    The key is taken before the build, so a change while it builds rebuilds next time; cache/ is a subfolder because a
    write at the top would move the folder the mod watches and wake its next poll."""
    try:
        ttl = float(os.environ.get("FOREMAN_UI_CACHE_S", UI_CACHE_S))
    except ValueError:
        ttl = UI_CACHE_S
    path = os.path.join(p.dir, "cache", "ui.json")
    if ttl <= 0:
        return json.dumps(view(p, publish=True))  # an explicit uncached read includes every section
    with _build_lock(path + ".lock", wait_s=0.0) as may_build:
        if may_build:  # the lock was free: this caller builds the view it holds (T-12968)
            return _kept_or_built(p, path, ttl)
        stale = _stale_view(p, path, any_age=True)  # T-13806: another build runs: the kept view now, marked stale, while only busy files moved
        if stale:
            return stale
    with _build_lock(path + ".lock"):  # T-5789: a caller that finds a build running waits for it, then reads its view
        return _kept_or_built(p, path, ttl)


UI_STALE_S = 60  # T-13806: while another build runs, a kept view this young answers at once (FOREMAN_UI_STALE_S)


def _stale_view(p, path, any_age=False):
    """T-13806: the kept view, marked stale, when it is at most FOREMAN_UI_STALE_S old and only busy files moved since
    it was built (a user-facing state that moved still waits for the build); else None. 216 fm ui runs in 15 minutes
    spent 38% of their wall time queued on the build lock (flame report, 2026-12-13). any_age (T-14265): the caller
    that found a build running takes the kept view at any age, as AC2 says ('at once, marked stale'); the busy-only
    rule still holds, so a user-facing move still waits."""
    try:
        max_age = float(os.environ.get("FOREMAN_UI_STALE_S", UI_STALE_S))
        with open(path, encoding="utf-8") as f:
            kept = json.load(f)
    except (OSError, ValueError):
        return None
    born = kept.get("done", kept.get("at")) if isinstance(kept, dict) else None  # T-13836: aged from the build's end
    if not isinstance(born, (int, float)) or time.time() - born < 0 \
            or (not any_age and time.time() - born > max_age):
        return None
    text, watch = kept.get("text"), kept.get("watch")
    if not (isinstance(text, str) and text.startswith('{"') and isinstance(watch, list)
            and all(isinstance(w, str) for w in watch)):
        return None
    key = _ui_key(p, watch)
    if kept.get("key") != key and not _same_but_busy(kept.get("key"), key, set(_watch(p))):
        return None
    try:
        v = json.loads(text)
    except ValueError:
        return None
    v.update(cached=True, stale=True)
    return json.dumps(v)


@contextlib.contextmanager
def _build_lock(path, wait_s=15.0):
    """T-5789: one fm ui build at a time per project. The pane's polls and the mod's run arrive together after a move:
    each used to build the same view (0.7 s CPU, or 3.4 s under load). A caller waits up to `wait_s` for the lock. It
    yields True when the caller may build: it took the lock, or there is no lock to wait on (no folder, or a lock
    that cannot be taken). It yields False when another build still holds the lock after `wait_s` (T-12968: the poll
    passes 0 and hands back the kept view then, rather than wait for the build)."""
    import fcntl
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        # T-6980: O_NOFOLLOW: a symlink planted at the lock path is refused (OSError: no lock, build now), never followed
        fd = os.open(path, os.O_RDWR | os.O_CREAT | os.O_APPEND | getattr(os, "O_NOFOLLOW", 0), 0o666)
        f = os.fdopen(fd, "a+", encoding="utf-8")  # noqa: SIM115 (closed below)
    except OSError:
        yield True
        return
    with f:
        held, busy, until = False, False, time.monotonic() + wait_s
        while True:
            try:
                fcntl.flock(f.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
                held = True
                break
            except OSError as e:  # EWOULDBLOCK: another build runs; ENOLCK or EBADF: no lock to wait on, build now
                if e.errno not in (errno.EWOULDBLOCK, errno.EAGAIN):
                    break
                if time.monotonic() >= until:
                    busy = True
                    break
                time.sleep(0.05)
        try:
            yield not busy
        finally:
            if held:
                fcntl.flock(f.fileno(), fcntl.LOCK_UN)


def _heavy_path(p):
    return os.path.join(p.dir, "cache", "ui-heavy.json")  # cache/: a write at the top would wake the mod's watch


def _kept_heavy(p):
    """T-12968: (the kept HEAVY_KEYS answers, their age in seconds), or (None, None) when there is no readable file."""
    try:
        with open(_heavy_path(p), encoding="utf-8") as f:
            got = json.load(f)
        sections = got.get("sections") if isinstance(got, dict) else None
        if not isinstance(sections, dict) or got.get("key") != _ui_key(p, _watch_now(p)):
            return None, None
        age = time.time() - float(got["at"])
        if not 0 <= age < float("inf"):
            return None, None
        return sections, age
    except (OSError, ValueError, KeyError, TypeError):
        return None, None


def _start_heavy_refresh(p):
    """T-12968: a detached `fm ui --json` (FOREMAN_UI_HEAVY_REFRESH) reads the heavy sections again, one at a time (a
    .building mark as old as HEAVY_BUILD_S), so the poll never waits for them. Off with FOREMAN_NO_BACKGROUND, as the
    board's refresh is. A missing or expired answer is then read once inline (see _kept_or_built). T-14265 pilot:
    the claim on the mark is taken under its own lock (two polls cannot both spawn), and a spawn that fails removes its
    mark, so the next poll retries instead of waiting out HEAVY_BUILD_S with nothing behind the mark"""
    if os.environ.get("FOREMAN_NO_BACKGROUND"):
        return
    mark = _heavy_path(p) + ".building"
    with contextlib.suppress(OSError):
        os.makedirs(os.path.dirname(mark), exist_ok=True)
        with _build_lock(mark + ".lock", wait_s=0.0) as claimed:
            if not claimed:
                return  # another poll is claiming the refresh right now
            try:
                fresh = 0 <= time.time() - os.path.getmtime(mark) < HEAVY_BUILD_S
            except OSError:
                fresh = False
            if fresh:
                return
            _end_stale_refresh(mark)  # T-13928: a refresh that outlived its bound is ended before the next one starts
            import subprocess
            open(mark, "w").close()
            try:
                proc = subprocess.Popen([os.path.join(c.PLUGIN_ROOT, "bin", "fm"), "ui", "--json"], cwd=p.root,
                                        env=dict(os.environ, FOREMAN_UI_HEAVY_REFRESH="1"),  # cmd_ui: the refresh, not a poll
                                        stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                        start_new_session=True)
            except OSError:
                with contextlib.suppress(OSError):
                    os.remove(mark)  # no refresh behind the mark: the next poll tries again
                raise
            _record_refresh(mark, proc.pid)


def _record_refresh(mark, pid):
    """T-13928: the mark names the refresh's pid and its start ticks (a reused pid has other ticks), so a later poll can end
    a refresh that outlived HEAVY_BUILD_S without signalling anything else."""
    from sampo import killsafe
    with open(mark, "w", encoding="utf-8") as f:
        f.write(f"{int(pid)} {killsafe._start_ticks(pid, missing=0)}\n")


def _end_stale_refresh(mark):
    """T-13928: the refresh the mark names is ended past HEAVY_BUILD_S: its group is killed only while its pid still has the
    start ticks the mark recorded (killsafe.killpg_other, a checked record). A mark with no record, or a pid that is gone
    or reused, ends nothing."""
    import signal
    from sampo import killsafe
    try:
        with open(mark, encoding="utf-8") as f:
            pid, ticks = (int(x) for x in f.read().split()[:2])
    except (OSError, ValueError):
        return
    if ticks > 0 and killsafe.safe(pid) and killsafe._start_ticks(pid, missing=None) == ticks:
        with contextlib.suppress(OSError):
            killsafe.killpg_other(pid, signal.SIGKILL)


def heavy_cache(p):
    """T-12968: `fm ui --json` with FOREMAN_UI_HEAVY_REFRESH: every HEAVY_KEYS section, read now and kept in cache/ui-heavy.json for the poll."""
    with contextlib.suppress(OSError):
        os.nice(10)  # a background refresh: never ahead of the work it shows
    _heavy_sections(p)


def _heavy_sections(p):
    """Reads every HEAVY_KEYS section and keeps it in cache/ui-heavy.json, then clears the .building mark. A failure
    leaves the mark standing: the next poll waits out HEAVY_BUILD_S, not one respawn per poll."""
    key = _ui_key(p, _watch_now(p))  # bind to checkout, lane, HEAD and controls before the slow read
    v = view(p)
    _save_heavy(p, v, key)
    with contextlib.suppress(OSError):
        os.remove(_heavy_path(p) + ".building")


def _save_heavy(p, v, key):
    c.write_atomic(_heavy_path(p), json.dumps({"key": key, "at": time.time(),
                                               "sections": {k: v[k] for k in HEAVY_KEYS}}))


def _same_but_busy(was, now, busy):
    """T-5789: a key that moved only in the busy paths (the tasks folder and the ledger, which move with every tool call)
    still answers from the kept view inside its age, so the pane's polls rebuild once per TTL, not once per move. The
    head, the checkout, the lane and every user-facing state must stand. # ponytail: busy moves are served up to the TTL
    late; a per-path floor if a busy file's lag shows up in the pane"""
    if not isinstance(was, list) or len(was) != len(now) or was[:3] != now[:3]:
        return False
    return all(a == b or (isinstance(a, list) and bool(a) and a[0] in busy) for a, b in zip(was[3:], now[3:]))


def _read_ui_cache(path):
    try:
        with c.open_regular(path) as f:
            kept = json.load(f)
        if isinstance(kept, dict):
            return kept
    except (OSError, ValueError, RecursionError):
        pass
    return {}


def _station_path(p):
    """A lane's measurements survive a switch of checkout or a disabled rendered-view cache."""
    import hashlib
    key = hashlib.sha256(json.dumps([p.root, p.lane]).encode()).hexdigest()[:16]
    return os.path.join(p.dir, "cache", "ui-stations-" + key + ".json")


def _station_snapshot(p, now=None):
    """Never seed from a rendered chart. Older views included unrecorded points at poll time."""
    kept = _read_ui_cache(_station_path(p))
    records = kept.get("station_records")
    if kept.get("scope") != [p.root, p.lane] or not isinstance(records, dict):
        return {}
    # T-14660: chart labels round down to seconds. A later poll missing a gauge must not
    # re-date its last reading. Older snapshots only have the publisher's sampled_at time.
    observed = kept.get("observed_at")
    if not isinstance(observed, dict):
        observed = {}
    kept["observed_at"] = {}
    for key in ("train", "you"):
        at = observed.get(key)
        if type(at) not in (int, float) or not 0 < at < float("inf"):
            at = kept.get("sampled_at")
        if type(at) not in (int, float) or not 0 < at < float("inf"):
            continue
        kept["observed_at"][key] = at
        if now is not None and now < at < int(now) + 1:
            points = records.get(key)
            if isinstance(points, list) and points and isinstance(points[-1], list) and points[-1][:1] == [c.iso(now)]:
                points.pop()
    return kept


def _station_records(p, now=None):
    return _station_snapshot(p, now).get("station_records", {})


def _kept_or_built(p, path, ttl):
    """The kept view while its key holds, else a fresh build kept in `path` (see _cached_view)."""
    # ponytail: one file per project (root and lane are in the key): a pane in a lane's own session and the main one
    # would take turns rebuilding; a file per lane if that use shows up
    kept = _read_ui_cache(path) if ttl > 0 else {}
    watch = kept.get("watch")
    watch = watch if isinstance(watch, list) and all(isinstance(w, str) for w in watch) else _watch_now(p) + _watch(p)
    at, key = time.time(), _ui_key(p, watch)
    # T-13836: the age runs from when the build ended ("done"), not when it began: an 8 s build under a 10 s age left its
    # view 2 s to live, so the busy moves (the ledger, the tasks folder) rebuilt it back to back (~1 core, 2026-12-14)
    born = kept.get("done") if isinstance(kept.get("done"), (int, float)) else kept.get("at")
    try:  # T-13836: a poll within the minimum build interval answers the kept view, whatever the TTL
        min_s = float(os.environ.get("FOREMAN_UI_MIN_BUILD_S", UI_MIN_BUILD_S))
    except ValueError:
        min_s = UI_MIN_BUILD_S
    if not 0 <= min_s < float("inf"):
        min_s = UI_MIN_BUILD_S
    limit = max(ttl, min_s) if ttl > 0 else ttl
    if isinstance(born, (int, float)) and 0 <= at - born < limit \
            and (kept.get("key") == key or _same_but_busy(kept.get("key"), key, set(_watch(p)))) \
            and isinstance(kept.get("text"), str) and kept["text"].startswith('{"'):
        return '{"cached": true, ' + kept["text"][1:]  # the mod polls again after a move that a kept view answered
    # T-12968: the heavy sections come from their kept answer; a missing or old one is served marked stale, and a
    # detached refresh reads it again (the poll never waits for it)
    heavy, age = _kept_heavy(p)
    try:
        heavy_s = float(os.environ.get("FOREMAN_UI_HEAVY_S", HEAVY_S))
    except ValueError:
        heavy_s = HEAVY_S
    if not 0 < heavy_s < float("inf"):  # invalid ages must neither flood nor disable refreshes
        heavy_s = HEAVY_S
    stale = heavy is None or age >= heavy_s
    if stale and os.environ.get("FOREMAN_NO_BACKGROUND"):
        # No detached reader will arrive. Build once and return that same view even if caching fails.
        before = _ui_key(p, _watch_now(p))
        v = view(p, publish=True)
        with contextlib.suppress(OSError):
            _save_heavy(p, v, before)
    else:
        if stale:
            _start_heavy_refresh(p)
        v = view(p, heavy=heavy or {}, publish=True)
        v["stale"] = stale
        if stale:
            # A finished refresh supersedes the placeholder immediately, even under a long UI TTL.
            v["watch_now"].append(_heavy_path(p))
    text = json.dumps(v)
    if ttl > 0:  # a new watch list (a brainstorm started or ended, a focus) is keyed from the next build on
        now = v["watch_now"] + v["watch"]
        with contextlib.suppress(OSError):
            c.write_atomic(path, json.dumps({"at": at, "done": time.time(), "key": key if now == watch else None,
                                             "watch": now, "text": text}))
    return text


@contextlib.contextmanager
def _git_kept(p):
    """T-3580: core._git's ref-only answers for this run, kept in cache/git.json while the stamp of what they stand on
    (core.git_stamp) holds: the pane's run started ~20 git processes, nearly all asking what the last run asked."""
    stamp, path, kept = c.git_stamp(p.root), os.path.join(p.dir, "cache", "git.json"), {}
    if stamp:
        try:
            with open(path, encoding="utf-8") as f:
                got = json.load(f)
            if isinstance(got, dict) and got.get("stamp") == stamp and isinstance(got.get("answers"), dict):
                kept = got["answers"]
        except (OSError, ValueError):
            pass
    asked = dict(kept)
    c.GIT_KEPT = kept if stamp else None
    try:
        yield
    finally:
        c.GIT_KEPT = None
    if stamp and kept != asked:  # stamped before the run: a ref that moved during it is asked again next time
        with contextlib.suppress(OSError):
            c.write_atomic(path, json.dumps({"stamp": stamp, "answers": kept}), durable=False)


def _follow(build, paths, interval, refresh=30.0):
    """T-0322: print build() as a JSON line now and again whenever one of paths(view) changes (or every `refresh`
    seconds, for ages and clocks), skipping repeats; ends quietly when the reader goes away (the app, an ssh pipe)."""
    def sig(v):
        out = []
        for path in paths(v):
            try:
                out.append(os.stat(path).st_mtime_ns)
            except OSError:
                out.append(None)
        return out
    last = None
    from sampo import train
    code = train.process_watch()
    try:
        v = build()  # the first build only names the paths to watch
        while True:
            train.unit_boundary(code)  # T-5735: between rounds (a round's line is whole), new code is taken up
            seen, at = sig(v), time.time()
            v = build()  # T-1882: built after the snapshot, so a change while it builds or prints is caught next round
            line = json.dumps(v)
            if line != last:
                print(line, flush=True)
                last = line
            while sig(v) == seen and time.time() - at < refresh:
                time.sleep(interval)
    except (BrokenPipeError, KeyboardInterrupt):
        try:
            sys.stdout = open(os.devnull, "w")  # no second BrokenPipeError when Python flushes at exit
        except OSError:
            pass


def projects():
    """T-0322: every Sampo project on this device with a light summary, most recently active first."""
    from sampo import eco
    out, changes = [], eco.changelog()
    for p, meta in c.all_projects():
        try:
            sd = c.state_dict(p)
        except Exception as e:  # one damaged project never hides the others
            out.append({"project": p.slug, "root": p.root, "error": c.fit(str(e), 200)})
            continue
        a = sd["active"]
        try:
            updated = os.path.getmtime(os.path.join(p.dir, "ledger.jsonl"))
        except OSError:
            updated = None
        out.append({"project": p.slug, "root": p.root, "exists": os.path.isdir(p.root),
                    "active": a and {k: a.get(k) for k in ("id", "type", "tier", "title", "stage", "steps_done",
                                                            "steps_total")},
                    "queue": len(sd["queue"]), "inbox": len(sd["inbox"]), "blocked": len(sd["blocked"]),
                    "waits": len(sd["pending"]) + len(sd["asks"]), "drive": bool(sd["drive"]),
                    "autonomy": sd["autonomy"], "sensitive": sd["sensitive"], "updated": updated,
                    "runner": meta.get("code_runner"),  # T-1345: the app's home card names it
                    # T-0463: the Foreman its last session ran (and on which machine), and the released fixes it lacks
                    "foreman": meta.get("foreman"), "lacks": eco.lacks((meta.get("foreman") or {}).get("version"),
                                                                         changes), "next": _next(sd)})
    return sorted(out, key=lambda r: r.get("updated") or 0, reverse=True)


def _next(sd):
    """T-0890: (rank, line) of a project's next action: waiting on the user 0, active 1, queued 2, inbox 3; None idle."""
    waits = len(sd["pending"]) + len(sd["asks"])
    if waits:
        return 0, f"waiting on you: {waits} ask(s) or approval(s)"
    if a := sd["active"]:
        return 1, f"{a['id']} {a['title']} ({a.get('stage')}, step {a.get('steps_done', 0)}/{a.get('steps_total', 0)})"
    for rank, key, how in ((2, "queue", "queued"), (3, "inbox", "inbox, to plan")):
        if sd[key]:
            b = sd[key][0]
            return rank, f"{b['id']} {b['title']} ({how}{', urgent' if b.get('priority') == 'urgent' else ''})"
    return None


def _usage():
    """T-0346: this device's plan usage (5-hour %, weekly %, share of the week gone) from the newest statusline
    snapshot, for the app's sidebar; {} when no session has reported one. --follow refreshes it every 30 s, not on
    every statusline write."""
    try:
        from sampo import budget
        return budget.rate_limits()
    except Exception:
        return {}


def _project_paths(_v):
    root = c.projects_dir()
    paths = [root]
    for slug in sorted(os.listdir(root)) if os.path.isdir(root) else []:
        d = os.path.join(root, slug)
        paths += [os.path.join(d, "meta.json"), os.path.join(d, "ledger.jsonl"), os.path.join(d, "tasks")]
    return paths


def cmd_projects(args):
    """fm projects [--json] [--follow]: the device-wide list the desktop app's sidebar shows (T-0322)."""
    if getattr(args, "sweep", None):  # T-2461: fm sweep folded in here
        from sampo import eco
        args.fix = args.sweep
        return eco.cmd_sweep(args)
    build = lambda: {"v": 1, "projects": projects(), "usage": _usage()}  # noqa: E731
    if args.follow:
        return _follow(build, _project_paths, args.interval)
    v = build()
    if args.json:
        print(json.dumps(v))
        return
    if args.next:  # T-0890: one list across projects; sorted() keeps most recently active first within a rank
        for i, r in enumerate(sorted((r for r in v["projects"] if r.get("next")), key=lambda r: r["next"][0]), 1):
            print(f"{i}. {r['project']}: {r['next'][1]}")
        return
    for r in v["projects"]:
        a, ran, lacks = r.get("active"), r.get("foreman") or {}, r.get("lacks") or []
        print(f"{r['project']}  {r['root']}" + (f"  · {a['id']} {a['stage']}" if a else "")
              + f"  · queue {r.get('queue', 0)} · inbox {r.get('inbox', 0)}"
              + (f"  · Sampo {ran['version']}" + (f" on {ran['machine']}" if ran.get("machine") else "") if
                 ran.get("version") else "")
              + (f", lacks {len(lacks)} fixes ({', '.join(lacks[:5])}{' …' if len(lacks) > 5 else ''})" if lacks else ""))
