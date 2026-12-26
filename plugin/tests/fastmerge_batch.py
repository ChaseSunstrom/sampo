"""T-10707: record a real fast-merge batch as a replay fixture (plugin/tests/fixtures/fastmerge/).

A batch is read from git and the run cache, not synthesised: each lane's tip is the second parent of its `Merge T-N`
commit on trunk's first-parent line, its files are the diff from its fork point, and the run-cache snapshot holds the
records of the classes the batch forgave as trunk reds (the ledger's `fast_merge` event names them). Only `record()` reads
git and the cache; `load()` reads the fixture and needs neither, so the replay test runs in any checkout that has the
recorded commits.
"""
import json
import os
import re
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
FIXTURE = os.path.join(HERE, "fixtures", "fastmerge", "fm-2026-12-04.json")
MERGE = re.compile(r"^Merge (T-\d+)")


def _git(root, *args):
    return subprocess.run(["git", "-C", root, *args], capture_output=True, text=True, check=True).stdout.strip()


def _lanes(root, base, trunk_tip):
    """{id: (tip, fork)} for each `Merge T-N` on trunk's first-parent line between base and trunk_tip."""
    out = {}
    for line in _git(root, "log", "--first-parent", "--merges", "--format=%H %P %s", f"{base}..{trunk_tip}").splitlines():
        _, first, tip, subject = (line.split(" ", 3) + [""])[:4]
        m = MERGE.match(subject)
        if m and tip:
            out[m.group(1)] = (tip, _git(root, "merge-base", first, tip))
    return out


def _snapshot(root, classes):
    """The run cache's records for `classes` (ids as the cache keys them), with the paths table they index into."""
    from sampo import map as m  # the cache reader, read late: the fixture recorder is the only caller that needs sampo
    got = m._run_cache(root)
    if not got:
        return {"paths": [], "classes": {}}
    paths, table = got
    keep = {k: table[k] for k in classes if k in table}
    used = sorted({i for recs in keep.values() for r in recs for i in r[2]})  # only the paths the kept records index
    at = {old: new for new, old in enumerate(used)}
    return {"paths": [paths[i] for i in used], "classes": {k: [[*r[:2], [at[i] for i in r[2]]] for r in recs]
                                                              for k, recs in keep.items()},
            "absent": sorted(k for k in classes if k not in table)}


def record(root, event, out=FIXTURE):
    """Write the fixture for one ledger `fast_merge` event (its data: base, tip, merged, refused, forgiven, secs, judged)."""
    d = event["data"]
    base, trunk_tip = d["base"], d["tip"]
    lanes = _lanes(root, base, trunk_tip)
    rows = []
    for lid in d["merged"]:
        tip, fork = lanes[lid]
        rows.append({"id": lid, "tip": tip, "fork": fork,
                     "files": _git(root, "diff", "--name-only", fork, tip).splitlines()})
    fixture = {"source": f"ledger fast_merge {event['ts']}", "why": d["why"],
               "template": "python3 plugin/tests/run.py {names}", "base": base, "trunk_tip": trunk_tip,
               "merged": rows, "refused": d["refused"], "trunk_reds": d.get("forgiven", []), "judged": d.get("judged", {}),
               "secs": d.get("secs"), "run_cache": _snapshot(root, d.get("forgiven", []))}
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        json.dump(fixture, f, indent=1, sort_keys=True)
        f.write("\n")
    return fixture


def load(path=FIXTURE):
    with open(path, encoding="utf-8") as f:
        return json.load(f)
