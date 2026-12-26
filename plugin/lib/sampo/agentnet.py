"""T-3033: the agent graph. The agents (the lead and each lane's builder), the models they call and the tools they use, as
one graph of nodes and edges, built from what Sampo already keeps: the model-call log (live._calls), the lanes (live.lanes)
and the tool rows in state/events.jsonl. Edges: delegation (lead → lane), model calls and runs-on (agent → model), tool
calls (agent → tool). Each node has a status (running, waiting, failed, idle, done); each edge a count and its last time.

`sampo graph agents` writes it as one self-contained HTML view (static SVG: no script, no network) and prints the same
model as JSON with --json. Read-only: it never changes how an agent runs. Every label passes c.redact, so no prompt or
secret reaches the view, and only names and counts are shown."""
import html
import math
import os
import time

from sampo import core as c
from sampo import live

WINDOW_S = live.CALL_S  # the model calls and tool rows of the last five minutes
ACTIVE_S = live.FLOW_S  # a node is running while it had traffic in the last minute
PER_KIND = 40  # the busiest nodes of each kind; the rest are counted, not drawn
LEAD = "agent:lead"
STATUS = {"running": "#ffb347", "waiting": "#4d8af0", "failed": "#e8483a", "idle": "#9aa7b5", "done": "#4f5f73"}
COLUMN_X = {"agent": 150, "model": 560, "tool": 970}


def _label(text, n=48):
    return c.fit(c.redact(str(text or "")).replace("\n", " "), n) or "?"


def _tool_rows(p, since):
    """(at, agent, tool, failed) of this project's tool rows since the ISO time; the agent is the subagent's type or id,
    else the lead."""
    out = []
    for e in c.tail_jsonl(os.path.join(c.state_dir(), "events.jsonl"), 4000):
        if e.get("kind") not in ("tool", "tool_fail") or not e.get("tool"):
            continue
        at = str(e.get("ts") or "")
        if at < since or (e.get("project") and e.get("project") != p.slug):
            continue
        who = e.get("agent_type") or e.get("agent_id")
        agent = f"agent:{_label(who, 40)}" if who else LEAD
        out.append((at, agent, _label(e.get("tool"), 40), e.get("kind") == "tool_fail" or e.get("ok") is False))
    return out


def roster(p, sessions):
    """T-12917: every live agent of this project, each once, as rows {id, kind, label, parent, state}: the live sessions
    (`sessions`: the board's session rows, this project's only), their unstopped subagents (a subagent_start with no later
    subagent_stop; the parent is the session whose 8-character id starts its session_id, and one with no listed session
    is left out), the open lane builders (live.lanes) and the live run's worker tasks (serve._run_state; none for a dead
    run). A task that is both a lane and a worker is a worker."""
    from sampo import serve
    rows, parents = [], {}
    for s in sessions:
        sid = str(s.get("id") or "")
        if not s.get("mine") or not sid or sid in parents:
            continue
        parents[sid] = f"session:{sid}"
        active = (s.get("age_s") or 0) < ACTIVE_S
        rows.append({"id": parents[sid], "kind": "session", "label": _label(s.get("task") or s.get("project") or sid, 40),
                     "parent": None, "state": "running" if active else "idle"})
    starts = {}
    for e in c.tail_jsonl(os.path.join(c.state_dir(), "events.jsonl"), 4000):
        if e.get("project") and e.get("project") != p.slug:
            continue
        who = str(e.get("agent_id") or "")
        if e.get("kind") == "subagent_start" and who:
            starts[who] = e
        elif e.get("kind") == "subagent_stop":
            starts.pop(who, None)
    for who, e in starts.items():
        parent = parents.get(str(e.get("session_id") or "")[:8])
        if parent:
            rows.append({"id": f"subagent:{who}", "kind": "subagent", "label": _label(e.get("agent_type") or who, 40),
                         "parent": parent, "state": "running"})
    lanes = {}
    for ln in live.lanes(p):
        lanes[ln["task"]] = {"id": f"lane:{ln['task']}", "kind": "lane", "parent": None,
                             "label": _label(f"{ln['task']} {ln.get('title') or ''}", 40),
                             "state": "waiting" if ln.get("waiting") else "running"}
    for tid in (serve._run_state(p) or {}).get("tasks") or []:
        if isinstance(tid, str):
            lanes.pop(tid, None)  # a lane that is also a run worker shows once, as the worker
            rows.append({"id": f"worker:{tid}", "kind": "worker", "label": _label(tid, 40), "parent": None, "state": "running"})
    return rows + list(lanes.values())


def build(p):
    """The graph: {"at", "window_s", "nodes": [{id, kind, label, status, …}], "edges": [{from, to, kind, count, last,
    failed}], "truncated": {kind: n}}. The same model renders as the HTML view."""
    since = c.iso(time.time() - WINDOW_S)
    nodes, edges = {}, {}
    nodes[LEAD] = {"id": LEAD, "kind": "agent", "label": "lead", "status": "running", "model": None}

    def node(nid, kind, label, status="idle", **kw):
        n = nodes.setdefault(nid, {"id": nid, "kind": kind, "label": label, "status": status, "calls": 0, "model": None})
        n.update(kw)
        return n

    def edge(a, b, kind, at, failed=False):
        e = edges.setdefault((a, b, kind), {"from": a, "to": b, "kind": kind, "count": 0, "last": "", "failed": 0})
        e["count"] += 1
        e["last"] = max(e["last"], at or "")
        e["failed"] += 1 if failed else 0

    for ln in live.lanes(p):  # delegation: the lead gives each lane's brief to its builder, which runs on its model
        aid = f"agent:{ln['task']}"
        status = "waiting" if ln.get("waiting") else "running"
        node(aid, "agent", _label(f"{ln['task']} {ln.get('title') or ''}", 40), status, model=ln.get("model"),
             step=ln.get("step"))
        edge(LEAD, aid, "delegation", ln.get("since") or "")
        if ln.get("model"):
            mid = f"model:{_label(ln['model'], 40)}"
            node(mid, "model", _label(ln["model"], 40))
            edge(aid, mid, "runs on", ln.get("since") or "")

    for at, frm, to, kind, _where in live._calls(p):  # model calls the code logged (the call log, spend, flows)
        if not to:
            continue
        a = f"agent:{_label(frm, 40)}" if frm and frm != "claude" else LEAD
        mid = f"model:{_label(to, 40)}"
        node(a, "agent", _label(frm or "lead", 40))
        node(mid, "model", _label(to, 40))
        edge(a, mid, "model call", at)

    for at, agent, tool, failed in _tool_rows(p, since):  # tool calls: the agent that made each one, the tool it used
        tid = f"tool:{tool}"
        node(agent, "agent", agent[6:] if agent != LEAD else "lead")
        node(tid, "tool", tool)
        edge(agent, tid, "tool call", at, failed)

    for n in nodes.values():  # status from traffic: a model or tool that is busy now runs, one that failed shows it
        mine = [e for e in edges.values() if e["to"] == n["id"] or e["from"] == n["id"]]
        n["calls"] = sum(e["count"] for e in mine if e["kind"] != "delegation")
        last = max((e["last"] for e in mine), default="")
        busy = last >= c.iso(time.time() - ACTIVE_S) if last else False
        if n["kind"] == "agent" and n["status"] != "waiting" and n["id"] != LEAD:
            n["status"] = "running" if busy or n["status"] == "running" else "done"
        elif n["kind"] != "agent":
            failed = any(e["failed"] for e in mine)
            n["status"] = "failed" if failed else "running" if busy else "idle"
    truncated = {}
    for kind in ("agent", "model", "tool"):
        ids = sorted((i for i, n in nodes.items() if n["kind"] == kind and i != LEAD),
                     key=lambda i: (-nodes[i]["calls"], i))
        for i in ids[PER_KIND:]:
            truncated[kind] = truncated.get(kind, 0) + 1
            del nodes[i]
    keep = [e for e in edges.values() if e["from"] in nodes and e["to"] in nodes]
    linked = {e["from"] for e in keep} | {e["to"] for e in keep}  # the lead and any node with no traffic are not drawn
    nodes = {i: n for i, n in nodes.items() if i in linked}
    return {"at": c.iso(time.time()), "window_s": WINDOW_S,
            "nodes": sorted(nodes.values(), key=lambda n: (n["kind"], -n["calls"], n["id"])),
            "edges": sorted(keep, key=lambda e: (-e["count"], e["from"], e["to"])), "truncated": truncated}


def _rows(nodes, kind):
    return [n for n in nodes if n["kind"] == kind]


def render_html(g):
    """One self-contained page: three columns (agents, models, tools), an edge per call path with its width by count,
    each node's status colour and a title with its details. No script, no network, no external font."""
    nodes = g["nodes"]
    pos = {}
    for kind in COLUMN_X:
        for i, n in enumerate(_rows(nodes, kind)):
            pos[n["id"]] = (COLUMN_X[kind], 70 + i * 44)
    height = max([70 + len(_rows(nodes, k)) * 44 for k in COLUMN_X] + [240])
    parts = []
    for e in g["edges"]:
        if e["from"] not in pos or e["to"] not in pos:
            continue
        (x1, y1), (x2, y2) = pos[e["from"]], pos[e["to"]]
        w = round(1 + math.log2(1 + e["count"]), 2)
        dash = ' stroke-dasharray="4 4"' if e["kind"] == "delegation" else ""
        color = "#e8483a" if e["failed"] else "#7d8ea6"
        parts.append(f'<path class="edge" d="M{x1 + 150},{y1 + 14} C{(x1 + x2) / 2 + 75},{y1 + 14} '
                     f'{(x1 + x2) / 2 + 75},{y2 + 14} {x2},{y2 + 14}" stroke="{color}" stroke-width="{w}"{dash}>'
                     f'<title>{html.escape(e["kind"])}: {e["count"]} ({e["failed"]} failed), last {html.escape(e["last"])}'
                     f'</title></path>')
    for n in nodes:
        if n["id"] not in pos:
            continue
        x, y = pos[n["id"]]
        col = STATUS.get(n["status"], "#9aa7b5")
        detail = f'{n["kind"]} · {n["status"]} · {n["calls"]} calls' + (f' · {n["model"]}' if n.get("model") else "")
        parts.append(f'<g class="node {n["kind"]} {n["status"]}"><rect x="{x}" y="{y}" width="300" height="28" rx="6" '
                     f'fill="#18202a" stroke="{col}" stroke-width="2"><title>{html.escape(detail)}</title></rect>'
                     f'<circle cx="{x + 14}" cy="{y + 14}" r="5" fill="{col}"/>'
                     f'<text x="{x + 26}" y="{y + 18}">{html.escape(n["label"])}</text></g>')
    empty = "" if nodes else '<p class="empty">No agent traffic in the last five minutes.</p>'
    cut = ", ".join(f"{v} more {k}" for k, v in sorted(g.get("truncated", {}).items()))
    cut = f'<p class="cut">Not drawn: {html.escape(cut)}.</p>' if cut else ""
    head = {"agent": "Agents", "model": "Models", "tool": "Tools"}
    heads = "".join(f'<text class="head" x="{COLUMN_X[k]}" y="48">{head[k]}</text>' for k in COLUMN_X)
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>Sampo agent graph</title>
<style>
body{{margin:0;background:#0d1013;color:#dbe3ee;font:14px/1.4 system-ui,sans-serif;padding:20px}}
h1{{font-size:18px;margin:0 0 4px}} .sub{{color:#7d8ea6;margin:0 0 12px}}
svg{{background:#0d1013;max-width:100%}} svg text{{fill:#dbe3ee;font:12px system-ui,sans-serif}}
svg .head{{fill:#7d8ea6;font-size:13px;font-weight:600}} svg rect{{cursor:default}}
path.edge{{fill:none;opacity:.7}} .empty,.cut{{color:#7d8ea6}}
</style></head><body>
<h1>Sampo agent graph</h1>
<p class="sub">{len(_rows(nodes, "agent"))} agents · {len(_rows(nodes, "model"))} models · {len(_rows(nodes, "tool"))} tools · last {g["window_s"] // 60} min · {html.escape(g["at"])}</p>
{empty}
<svg width="1260" height="{height}" viewBox="0 0 1260 {height}" role="img" aria-label="agents, models and tools">
{heads}{''.join(parts)}
</svg>
{cut}
</body></html>
"""


def write(g, path=None):
    """Write the graph's HTML view (default: the state folder's agents.html) and return its path."""
    path = path or os.path.join(c.state_dir(), "agents.html")
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8", opener=c.nofollow) as f:
        f.write(render_html(g))
    os.replace(tmp, path)
    return path
