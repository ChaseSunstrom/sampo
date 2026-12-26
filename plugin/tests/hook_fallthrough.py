"""T-6051: the share of PreToolUse calls that sampo-fast answered and that fell through to the Python hook, read from an
events.jsonl. A measurement for the tests folder, not shipped code (moved from sampo/hooksmoke.py, T-8069).

    PYTHONPATH=plugin/lib python3 plugin/tests/hook_fallthrough.py --fallthrough [EVENTS]
"""
import json
import math
import os
import sys

# T-6051: the tools plugin/native/crates/sampo-fast answers when it can (its Read, Agent/Task and OUTWARD arms; a
# scheduler and every guarded tool go to Python always). The docs connector's tools count only by the eight names the
# crate's DOCS_TOOLS lists.
FAST_TOOLS = ("Read", "Agent", "Task", "Artifact", "ArtifactComments", "ArtifactData", "PushNotification", "SendMessage")
DOCS_PREFIX = "mcp__claude_ai_Claude_Docs__"
DOCS_TOOLS = ("batch", "create", "delete", "export", "guide", "query", "read", "update")


def fallthrough(rows):
    """T-6051: the PreToolUse hook_ms rows of events.jsonl, read only: calls, the ones sampo-fast answered (a row with
    fast true), the ones the Python hook answered, the eligible calls (FAST_TOOLS and the docs connector) and the share
    of those that fell through to Python, with each group's ms. ms is the hook's wall time; cpu_s is its CPU seconds
    per group, summed from the rows that carry a usable cpu (T-6051), and rows without one are counted, not zeroed."""
    def _ms(r):  # a torn, foreign or non-finite ms value counts as 0, never aborts the report or prints Infinity
        try:
            v = float(r.get("ms") or 0)
        except (TypeError, ValueError):
            return 0.0
        return v if math.isfinite(v) else 0.0

    def _cpu(r):  # the row's cpu in ms when it is a finite, non-negative number; None when missing or unusable
        v = r.get("cpu")
        if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) or v < 0:
            return None
        return float(v)

    def _cpu_s(rs):  # (seconds over the rows that carry cpu or None when none does, how many do not)
        vals = [c for c in (_cpu(r) for r in rs) if c is not None]
        return (round(sum(vals) / 1000.0, 3) if vals else None), len(rs) - len(vals)

    pre = [r for r in rows if isinstance(r, dict) and r.get("kind") == "hook_ms" and r.get("event") == "PreToolUse"]
    fast = [r for r in pre if r.get("fast")]
    elig = [r for r in pre if _eligible(r.get("tool"))]
    elig_fast = [r for r in elig if r.get("fast")]
    e, ef = len(elig), len(elig_fast)
    by = {}
    for r in pre:
        t = str(r.get("tool") or "-")
        b = by.setdefault(t, {"calls": 0, "fast": 0, "ms": 0.0})
        b["calls"] += 1
        b["fast"] += 1 if r.get("fast") else 0
        b["ms"] += _ms(r)
    for b in by.values():
        b["ms"] = round(b["ms"], 1)
    fast_cpu, _ = _cpu_s(fast)
    python_cpu, _ = _cpu_s([r for r in pre if not r.get("fast")])
    fell_cpu, _ = _cpu_s([r for r in elig if not r.get("fast")])
    unmeasured = sum(1 for r in pre if _cpu(r) is None)
    return {"pre_tool_use": len(pre), "fast": len(fast), "python": len(pre) - len(fast),
            "eligible": e, "eligible_fast": ef, "eligible_fell_through": e - ef,
            "fell_through_share": round((e - ef) / e, 4) if e else None,
            "python_ms": round(sum(_ms(r) for r in pre if not r.get("fast")), 1),
            "python_ms_eligible": round(sum(_ms(r) for r in elig if not r.get("fast")), 1),
            "fast_ms": round(sum(_ms(r) for r in fast), 1),
            "cpu_s": None if unmeasured == len(pre) else
            {"fast": fast_cpu, "python": python_cpu, "eligible_fell_through": fell_cpu},
            "cpu_unmeasured_rows": unmeasured,
            "ms_note": "ms is the hook's wall time per call; cpu_s is the hook's CPU seconds per group (the rows' cpu, "
                       "a group with none is null; a Python row's cpu includes interpreter start)",
            "install_caveat": "a row without fast true may be a call sampo-fast declined (stale build, knobs set, or a "
                              "watched file differs from its build), not only a call it cannot answer; the share is "
                              "unverified until a live probe (T-8065)",
            "by_tool": dict(sorted(by.items(), key=lambda kv: -kv[1]["calls"]))}


def _eligible(tool):
    if not isinstance(tool, str):
        return False
    return tool in FAST_TOOLS or (tool.startswith(DOCS_PREFIX) and tool[len(DOCS_PREFIX):] in DOCS_TOOLS)


def _events(path):
    """The events.jsonl rows (a torn or foreign line is skipped); a missing file is no rows."""
    rows = []
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            for line in f:
                try:
                    rows.append(json.loads(line))
                except ValueError:
                    continue
    except OSError:
        pass
    return rows


if __name__ == "__main__":  # PYTHONPATH=plugin/lib python3 plugin/tests/hook_fallthrough.py --fallthrough [EVENTS]
    if sys.argv[1:2] == ["--fallthrough"]:
        from sampo import core as _core
        path = sys.argv[2] if len(sys.argv) > 2 else os.path.join(_core.state_dir(), "events.jsonl")
        sys.stdout.write(json.dumps(fallthrough(_events(path)), indent=2, sort_keys=True) + "\n")
    else:  # a mistyped flag is refused, not answered as if it were a run
        sys.stderr.write("usage: PYTHONPATH=plugin/lib python3 plugin/tests/hook_fallthrough.py --fallthrough [EVENTS]\n")
        sys.exit(2)
