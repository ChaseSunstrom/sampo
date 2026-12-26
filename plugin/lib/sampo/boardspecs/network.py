"""T-5173. Recent calls in three ranks. Never draw guessed task or job connections."""
import re
from collections import Counter


def network(snapshot, ctx):
    clean = ctx["clean"]
    focus = (snapshot.get("focus") or {}).get("id") or ""
    routes = []
    for f in (snapshot.get("flows") or [])[:120]:
        model = str(f.get("to") or "").strip()
        if not model:
            continue
        source = str(f.get("from") or "")
        match = re.search(r"\bT-\d+\b", source, re.I)
        caller = match[0].upper() if match else focus if re.match(r"\s*session\b", source, re.I) else ""
        # Keep only a tool verb, never a command line or its arguments.
        verb = re.match(r"\s*([a-z][a-z0-9_-]*)\b", re.sub(r"\bT-\d+\b", "", source, flags=re.I), re.I)
        routes.append((caller or "Unattributed", verb[1] if verb else "Direct", model))
    if not routes:
        return {"empty": "Waiting for model calls", "stat": "No recent calls"}

    nodes, ids = [], {}
    for col, (role, limit) in enumerate((("agent", 2), ("tool", 4), ("model", 2))):
        names = Counter(route[col] for route in routes)
        groups = {}
        for i, (name, n) in enumerate(names.most_common()):
            key = f"r{col}_{min(i, limit-1)}"
            ids[col, name] = key
            groups[key] = groups.get(key, 0) + n
            if i >= limit:
                continue
            label = clean(name)[:16] or role
            if i == limit - 1 and len(names) > limit:
                label = f"+{len(names)-i} {role}s"
            whole = clean(name)[:80]
            nodes.append(dict(id=key, column=col, label=label, **({"full": whole} if whole[:16] == label != whole else {})))
        for node in nodes[-len(groups):]:
            n = groups[node["id"]]
            node["sub"] = f"{n} call" + ("s" if n != 1 else "")
    jobs = Counter(j.get("kind") or "other" for j in (snapshot.get("jobs") or [])[:100] if not j.get("ended"))
    for i, (kind, n) in enumerate(jobs.most_common(2)):
        if i and len(jobs) > 2:
            kind, n = "other", sum(jobs.values()) - jobs.most_common(1)[0][1]
        nodes.append(dict(id=f"job{i}", column=1, label=clean(kind)[:16] or "other",
                          sub=f"{n} running job" + ("s" if n != 1 else "")))
    # Only the second leg carries a packet. At most 2×4 + 4×2 distinct connections.
    links = Counter()
    for agent, tool, model in routes:
        links[ids[0, agent], ids[1, tool]] = 0
        links[ids[1, tool], ids[2, model]] += 1
    edges = [{"from": a, "to": b, "calls": n} for (a, b), n in links.items()]
    return {"data": {"nodes": nodes, "edges": edges},
            "stat": f"{len(routes)} recent call" + ("s" if len(routes) != 1 else ""),
            "foot": "Latest 120 calls" if len(routes) == 120 else "One packet per call"}


PANELS = [dict(key="network", title="Network", what="Recent calls by agent, tool and model", accent=0,
               kind="arch", view="net", build=network)]
