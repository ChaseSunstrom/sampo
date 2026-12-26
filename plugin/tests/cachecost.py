"""T-5484: what the whole suite costs, read from the run cache (read only). A class whose newest record holds "*" reruns
on every change to the tree (its run read an unfollowed child, so no file list covers it). The report lists those
classes, costliest first, with the cause run.py kept for them (UNRECORDED for a record written before that), and the
suite's CPU s and tests with and without them.

    python3 plugin/tests/cachecost.py [CACHE_FILE]              (default: this repo's run cache)
    python3 plugin/tests/cachecost.py --origins                 (T-6050: this repo's CPU log by origin, JSON)
    python3 plugin/tests/cachecost.py --classes [RUNS_DIR]     (T-6050: actual class misses and CPU by origin, JSON)
    python3 plugin/tests/cachecost.py --builders [PROJECTS_DIR] (T-6052: builder exploration share, JSON)
"""
import json
import os
import re
import stat
import statistics
import subprocess
import sys
import time

import run  # the run cache's reader (T-9091); cachecost.py sits beside run.py

UNRECORDED = "unrecorded"
WHOLE = "*"


def _read(path):
    """({class id: {"tests", "paths", "cpu"}} for each class's newest record, {class id: cause}) from a run cache file;
    ({}, {}) when it is missing or unreadable. The newest record is the first (run.save_cache puts it first); cpu is
    None for a record written without a CPU reading."""
    try:
        _, recs = run.load_cache(path)  # T-9091: the run's own reader (layout 2 or 1), records with paths decoded
        out = {}
        for c, vs in recs.items():
            if not vs:
                continue
            v = vs[0]
            cpu = v[3][0] if len(v) > 3 and v[3] else None
            out[c] = {"tests": int(v[1]), "paths": v[2], "cpu": cpu}
        return out, run.load_why(path)
    except (OSError, ValueError, KeyError, IndexError, TypeError):
        return {}, {}


def wholes(path):
    """The whole-tree classes, costliest first: [{"class", "tests", "cpu", "cause"}]."""
    classes, why = _read(path)
    rows = [{"class": c, "tests": r["tests"], "cpu": r["cpu"], "cause": str(why.get(c, UNRECORDED))}
            for c, r in classes.items() if WHOLE in r["paths"]]
    return sorted(rows, key=lambda row: (-(row["cpu"] or 0), row["class"]))


def summary(path):
    """The counts: classes, whole-tree classes, their tests and CPU s, and the same for all classes."""
    classes, _ = _read(path)
    whole = {c: r for c, r in classes.items() if WHOLE in r["paths"]}
    return {"classes": len(classes), "whole": len(whole),
            "tests": sum(r["tests"] for r in classes.values()), "whole_tests": sum(r["tests"] for r in whole.values()),
            "cpu": sum(r["cpu"] or 0 for r in classes.values()), "whole_cpu": sum(r["cpu"] or 0 for r in whole.values())}


def report(path, top=40):
    """Text: the counts, the whole-tree CPU by cause, then the costliest whole-tree classes."""
    s = summary(path)
    rows = wholes(path)
    lines = [f"{s['whole']} of {s['classes']} classes hold '*' (the whole tree): {s['whole_tests']} of {s['tests']} "
             f"tests, {s['whole_cpu']:.0f} of {s['cpu']:.0f} CPU s"]
    by = {}  # grouped by the cause's first word (its kind: git, browser, runs-python ...), the rest varies per run
    for row in rows:
        key = row["cause"].split(" ", 1)[0]
        n, cpu = by.get(key, (0, 0.0))
        by[key] = (n + 1, cpu + (row["cpu"] or 0))
    if by:
        lines.append("by cause:")
        for cause, (n, cpu) in sorted(by.items(), key=lambda kv: (-kv[1][1], kv[0])):
            lines.append(f"  {cpu:9.1f} s  {n:4d} classes  {cause}")
    lines.append("costliest:")
    for row in rows[:top]:
        lines.append(f"  {row['cpu'] or 0:9.1f} s  {row['tests']:4d} tests  {row['class']}  [{row['cause']}]")
    return "\n".join(lines) + "\n"


def _num(v, kind=float):
    """A log field as a number; a torn or foreign value counts as 0 (it never aborts the report)."""
    try:
        return kind(v or 0)
    except (TypeError, ValueError):
        return kind(0)


def origins(rows):
    """T-6050: the CPU log (run.log_cpu rows) by origin, who started the run: runs, CPU s, the CPU the cache saved,
    tests run (a cache miss) and tests cached, the miss share (run over run plus cached; None with no tests), and
    CPU s per run. A row with no origin counts as "unknown"."""
    out = {}
    for r in rows:
        a = out.setdefault(str(r.get("origin") or "unknown"),
                           {"runs": 0, "cpu_s": 0.0, "saved_cpu_s": 0.0, "ran": 0, "cached": 0})
        a["runs"] += 1
        a["cpu_s"] += _num(r.get("cpu_s"))
        a["saved_cpu_s"] += _num(r.get("saved_cpu_s"))
        a["ran"] += _num(r.get("ran"), int)
        a["cached"] += _num(r.get("cached"), int)
    for a in out.values():
        tests = a["ran"] + a["cached"]
        a["miss_share"] = round(a["ran"] / tests, 4) if tests else None
        a["cpu_s_per_run"] = round(a["cpu_s"] / a["runs"], 2)
        a["cpu_s"] = round(a["cpu_s"], 1)
        a["saved_cpu_s"] = round(a["saved_cpu_s"], 1)
    return out


_DECISIONS = ("cold", "changed", "hit", "sampled", "forced", "bypass", "joined")


def _record(path):
    """T-6050: a retained run or its optional costs. Never block on a FIFO or follow a planted link."""
    try:
        fd = os.open(path, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0))
        try:
            limit = 8 << 20
            if not stat.S_ISREG(os.fstat(fd).st_mode):
                return {}
            with os.fdopen(fd, "rb", closefd=False) as f:
                raw = f.read(limit + 1)
            data = json.loads(raw) if len(raw) <= limit else None
            return data if isinstance(data, dict) else {}
        finally:
            os.close(fd)
    except (OSError, ValueError, RecursionError, OverflowError):
        return {}


def _valid_class(name, data):
    if not (len(name) <= 200 and re.fullmatch(r"\w+(?:\.\w+)+", name, re.ASCII)
            and isinstance(data, list) and len(data) == 5):
        return False
    kind, cpu, jobs, missing, remote = data
    if not (kind in _DECISIONS and run._finite(cpu) and 0 <= cpu <= run.HELD_MAX_S
            and all(type(n) is int and 0 <= n <= 10**7 for n in (jobs, missing, remote)) and missing <= jobs):
        return False
    if kind in ("hit", "joined"):
        return cpu == jobs == remote == 0
    return jobs + remote > 0 and (jobs > missing or cpu == 0)


def _charge(counts, row):
    kind, cpu, jobs, missing, remote = row
    counts[kind] += 1
    counts["cpu_s"] += cpu
    counts["attempts"] += jobs
    counts["missing_cpu"] += missing
    counts["remote_jobs"] += remote
    if kind in ("cold", "changed"):
        counts["miss_cpu_s"] += cpu
        counts["misses"] += 1
        counts["miss_attempts"] += jobs
        counts["miss_missing_cpu"] += missing
        counts["miss_remote_jobs"] += remote


def _counts():
    return dict.fromkeys((*_DECISIONS, "misses", "cpu_s", "attempts", "missing_cpu", "remote_jobs",
                          "miss_cpu_s", "miss_attempts", "miss_missing_cpu", "miss_remote_jobs"), 0)


def _finish(counts):
    lookups = counts["misses"] + counts["hit"] + counts["sampled"] + counts["forced"]
    counts["miss_share"] = round(counts["misses"] / lookups, 4) if lookups else None
    for prefix in ("", "miss_"):
        key = prefix + "cpu_s"
        n = counts[prefix + "attempts"]
        unknown = (n or counts[prefix + "remote_jobs"]) and n == counts[prefix + "missing_cpu"]
        counts[key] = None if unknown else round(counts[key], 4)
    return counts


def class_report(folder):
    """T-6050: CPU and decisions per origin and class in retained runs. A miss is an executed lookup
    with no matching digest. A matching record that was sampled or forced is still a matching lookup.
    Joins, bypassed lookups and unstarted work supply no denominator. CPU sums cover measured local
    attempts only. spawn_attempts counts only local attempts that reported all executable groups.
    The CPU log, latest cache writer and truncated reused list cannot fill missing records."""
    by, times, covered, unreadable = {}, [], [], 0
    try:
        names = sorted(n for n in os.listdir(folder) if run.RUN_NAME.fullmatch(n))
    except OSError:
        names = []
    for name in names[-(run.KEEP_RUNS + run.KEEP_WHOLE):]:
        path = os.path.join(folder, name)
        rec = _record(path)
        t, label = rec.get("t"), rec.get("origin")
        if not run._finite(t) or not 0 <= t <= run.MAX_T:
            unreadable += 1
            continue
        times.append(t)
        origin = label if label in run.ORIGINS else ("other" if label else "unknown")
        group = by.setdefault(origin, {"runs": 0, "covered_runs": 0, "totals": None, "classes": {}})
        group["runs"] += 1
        side = _record(path + ".classes")
        rows = side.get("classes")
        if not (side.get("origin") == label and run._finite(side.get("t")) and side["t"] == t
                and isinstance(rows, dict) and len(rows) <= 16384 and all(_valid_class(*r) for r in rows.items())):
            continue
        covered.append(t)
        group["covered_runs"] += 1
        if group["totals"] is None:
            group["totals"] = _counts()
        classes = group["classes"]
        starts = side.get("starts")
        if side.get("spawn_kinds") != list(run.SPAWN_KINDS) or not isinstance(starts, dict):
            starts = {}
        for cid, data in rows.items():
            if cid not in classes:
                classes[cid] = _counts()
            _charge(classes[cid], data)
            _charge(group["totals"], data)
            counts = starts.get(cid)
            if run.valid_starts(counts, data[2]):
                for entry in (classes[cid], group["totals"]):
                    entry["spawn_attempts"] = entry.get("spawn_attempts", 0) + counts[0]
                    by_kind = entry.setdefault("spawns", dict.fromkeys(run.SPAWN_KINDS, 0))
                    for kind, n in zip(run.SPAWN_KINDS, counts[1:]):
                        by_kind[kind] += n
    for group in by.values():
        if group["totals"] is not None:
            _finish(group["totals"])
        totals = [(sum(row["spawns"].values()), cid) for cid, row in group["classes"].items() if "spawns" in row]
        if totals:
            order = sorted(totals, key=lambda pair: (-pair[0], pair[1]))
            group["top_spawns"] = [{"class": cid, "starts": n} for n, cid in order[:20]]
        ordered = sorted(group["classes"].items(), key=lambda kv: (-kv[1]["cpu_s"], kv[0]))
        group["classes"] = {cid: _finish(counts) for cid, counts in ordered}
    return {"window": [min(times), max(times)] if times else None, "unreadable": unreadable,
            "covered_window": [min(covered), max(covered)] if covered else None, "by_origin": by,
            "miss_share": "(cold + changed) / (cold + changed + hit + sampled + forced) by class lookup",
            "cpu_scope": "measured local attempts only, excluding runner and missing or remote readings"}


def passed_land_worktrees(rows):
    """T-6050's narrower diagnostic. A successful gate on a worktree does not establish a merge."""
    landed = {r.get("worktree") for r in rows if r.get("origin") == "land" and r.get("ok") and r.get("worktree") is not None}
    cpu = sum(_num(r.get("cpu_s")) for r in rows if r.get("worktree") in landed)
    n = len(landed)
    return {"worktrees": n, "cpu_s": round(cpu, 1), "cpu_s_per_worktree": round(cpu / n, 1) if n else None}


def landed_lanes(rows, project=None):
    """T-8064: measured runs since the first retained row. No linked project means no landing evidence."""
    from sampo import core, cost
    now = time.time()
    measured = [r for r in rows if cost.cpu_row(r, now)]
    if project is None or not measured:
        return {"source": "unavailable", "lanes": None, "cpu_s": round(sum(r["cpu_s"] for r in measured), 1),
                "cpu_s_per_lane": None}
    floor = core.iso(min(r["t"] for r in measured))[:19]
    report = cost.cpu_origin_rows(project, measured, floor)
    return {"source": report["source"], "since": floor, "lanes": report["landed"],
            "cpu_s": report["cpu_s"], "cpu_s_per_lane": report["per_lane_cpu_s"]}


def origin_report(rows, project=None):
    """T-6050: the measurement document: the rows read, their window (first and last t), the origins and the landed
    lanes. Read only; the log is trimmed at run.CPU_LOG_MAX, so the window is the log's, not the project's."""
    ts = [float(r["t"]) for r in rows if isinstance(r.get("t"), (int, float))]
    return {"rows": len(rows), "window": [min(ts), max(ts)] if ts else None,
            "by_origin": origins(rows), "per_landed_lane": landed_lanes(rows, project),
            "passed_land_worktrees": passed_land_worktrees(rows)}


BUILDER = "sampo:builder"
EDITS = ("Edit", "Write", "MultiEdit", "NotebookEdit")
# T-6052: the token fields each definition adds up (cache reads are the bulk of a long run's input)
TOKEN_DEFINITIONS = {
    "all": ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens", "output_tokens"),
    "uncached": ("input_tokens", "cache_creation_input_tokens", "output_tokens"),
    "fresh": ("input_tokens", "output_tokens"),
}


def _turns(path):
    """The assistant messages of a subagent transcript, each once (a message split over several content blocks repeats
    its id and usage): [{"usage", "tools"}] in order, a torn or foreign line skipped."""
    seen = {}
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            for line in f:
                try:
                    r = json.loads(line)
                except ValueError:
                    continue
                if not isinstance(r, dict) or r.get("type") != "assistant":
                    continue
                msg = r.get("message") or {}
                mid = msg.get("id") or r.get("uuid")
                tools = [b.get("name") for b in (msg.get("content") or [])
                         if isinstance(b, dict) and b.get("type") == "tool_use"]
                if mid not in seen:
                    seen[mid] = {"usage": msg.get("usage") or {}, "tools": []}
                seen[mid]["tools"].extend(t for t in tools if t)
    except OSError:
        pass
    return list(seen.values())


def _tokens(turns, fields):
    return sum(int(t["usage"].get(k) or 0) for t in turns for k in fields)


def builder_exploration(root):
    """T-6052: how much of a builder's tokens come before its first edit (exploration: reads, greps, outline calls).
    Every builder transcript under root (meta agentType BUILDER); the ones with an edit give the shares, the total
    per definition in TOKEN_DEFINITIONS (all, uncached, fresh) with the medians of the total, the exploration and the
    share (exploration over total, the edit message itself in the total only). Read only."""
    builders = with_edit = 0
    cols = {d: {"total": [], "explore": [], "share": []} for d in TOKEN_DEFINITIONS}
    for dirpath, _, files in os.walk(os.path.expanduser(root)):
        if os.path.basename(dirpath) != "subagents":
            continue
        for name in files:
            if not name.endswith(".meta.json"):
                continue
            try:
                with open(os.path.join(dirpath, name), encoding="utf-8", errors="replace") as f:
                    agent = json.load(f).get("agentType")
            except (OSError, ValueError, AttributeError):
                continue
            if agent != BUILDER:
                continue
            builders += 1
            turns = _turns(os.path.join(dirpath, name[:-len(".meta.json")] + ".jsonl"))
            cut = next((i for i, t in enumerate(turns) if any(n in EDITS for n in t["tools"])), None)
            if cut is None:
                continue
            with_edit += 1
            for d, fields in TOKEN_DEFINITIONS.items():
                total = _tokens(turns, fields)
                explore = _tokens(turns[:cut], fields)
                cols[d]["total"].append(total)
                cols[d]["explore"].append(explore)
                cols[d]["share"].append(explore / total if total else 0.0)
    out = {}
    for d, c in cols.items():
        shares = c["share"]
        out[d] = {"median_total": statistics.median(c["total"]) if c["total"] else None,
                  "median_exploration": statistics.median(c["explore"]) if c["explore"] else None,
                  "median_share": round(statistics.median(shares), 4) if shares else None,
                  "mean_share": round(sum(shares) / len(shares), 4) if shares else None}
    return {"builders": builders, "with_edit": with_edit, "without_edit": builders - with_edit, "definitions": out,
            "note": "all = input + cache creation + cache read + output; uncached = input + cache creation + output; "
                    "fresh = input + output. Exploration = the messages before the first edit message."}


def default_cache():
    """This repo's run cache file, the one the suite writes (run.cache_path of the git common dir)."""
    import run  # the suite's own module, found beside this file
    common = subprocess.run(["git", "rev-parse", "--path-format=absolute", "--git-common-dir"], capture_output=True,
                            text=True, check=True, cwd=os.path.dirname(os.path.abspath(__file__))).stdout.strip()
    return run.cache_path(os.path.realpath(common))


def origins_json():
    """The CPU log of this repo (run.read_cpu_log) as the origin report, JSON text (T-6050)."""
    import run
    common = subprocess.run(["git", "rev-parse", "--path-format=absolute", "--git-common-dir"], capture_output=True,
                            text=True, check=True, cwd=os.path.dirname(os.path.abspath(__file__))).stdout.strip()
    here = os.path.dirname(os.path.abspath(__file__))
    lib = os.path.join(os.path.dirname(here), "lib")
    if lib not in sys.path:
        sys.path.insert(0, lib)
    from sampo import core
    rows = run.read_cpu_log(os.path.realpath(common))
    return json.dumps(origin_report(rows, core.find_project(here)), indent=2, sort_keys=True) + "\n"


if __name__ == "__main__":
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    if sys.argv[1:] == ["--origins"]:
        sys.stdout.write(origins_json())
    elif sys.argv[1:2] == ["--classes"] and len(sys.argv) <= 3:
        if len(sys.argv) == 3:
            folder = sys.argv[2]
        elif common := run._common():
            folder = run.runs_dir(common)
        else:
            sys.exit("cachecost.py: no repository found. Supply a run-record folder after --classes.")
        print(json.dumps(class_report(folder), indent=2, allow_nan=False))
    elif sys.argv[1:2] == ["--builders"]:  # T-6052: python3 plugin/tests/cachecost.py --builders [PROJECTS_DIR]
        root = sys.argv[2] if len(sys.argv) > 2 else "~/.claude/projects"
        sys.stdout.write(json.dumps(builder_exploration(root), indent=2, sort_keys=True) + "\n")
    elif sys.argv[1:2] and sys.argv[1].startswith("-"):  # a mistyped flag is refused, not read as a cache path
        sys.stderr.write(__doc__)
        sys.exit(2)
    else:
        sys.stdout.write(report(sys.argv[1] if len(sys.argv) > 1 else default_cache()))
