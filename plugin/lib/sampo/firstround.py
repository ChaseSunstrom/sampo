"""T-10163. Cheap signals on the exact diff about to go to review. These checks never approve a lane."""
import re

from sampo import core as c

CHECKS = ("empty-diff", "scope", "changelog", "numbers", "batch-member")
MEASURE = re.compile(r"\b(?:before\s*(?:/|and)\s*after|measure|benchmark\s+(?:the|this|our)|"
                     r"(?:record|report|show|compare|give|provide)\s+(?:the\s+)?(?:timings?|latency|measurements?)|"
                     r"timings?\s+(?:is|are|must be)\s+recorded)\b", re.I)
NEGATED = re.compile(r"\b(?:not|never|without|no|skip|avoid|don['’]t)\b", re.I)
TASK = re.compile(r"\bT-[0-9]+\b", re.I)


def asks_numbers(b):
    """Require an explicit request. A latency label, old measurement or negative instruction alone is insufficient."""
    return any(MEASURE.search(part) and not NEGATED.search(part)
               for section in ("Raw request", "Acceptance criteria")
               for part in re.split(r"[.!?;\n]", b.section(section) or ""))


def check(b, names, raw, numbers, msgs="", members=()):
    """Return each issue and a bounded, actionable fix. None denotes unavailable evidence, unlike an empty result."""
    if names is None:
        return []
    if not names:
        return [("empty-diff", "the diff is empty. Check the branch and commit the requested change.")]
    fails = []
    scope = b.meta.get("scope")
    if (isinstance(scope, (list, tuple)) and scope and all(isinstance(s, str) and s.strip() for s in scope)
            and not any(c.in_scope(b, n) for n in names)):
        fails.append(("scope", "No changed file matches the scope. Check the selected files and any scope change."))
    from sampo import lanes
    line = lanes.close_fields(b.section("Close fields")).get("changelog", "")
    if ("CHANGELOG.md" not in names and not line and any(
            n.startswith("plugin/lib/") and not n.endswith((".md", ".rst", ".txt")) for n in names)):
        fails.append(("changelog", "Add the missing CHANGELOG line for the library change."))
    if numbers is not None and re.match(r"\s*(?:none\b|$)", str(numbers), re.I) and asks_numbers(b):
        fails.append(("numbers", "Record the requested measurements in NUMBERS, including the before and after values."))
    if (isinstance(members, (list, tuple)) and members and isinstance(msgs, str) and isinstance(raw, bytes)
            and all(isinstance(m, str) and TASK.fullmatch(m) for m in members)):
        named = {m.upper() for text in (msgs, raw.decode("utf-8", "replace"), line) for m in TASK.findall(text)}
        missing = [m for m in members if m.upper() not in named]
        if missing:
            fails.append(("batch-member", f"Account for {c.joinmore(missing, 3)} in the commits, CHANGELOG or diff."))
    return fails


def replay(rows):
    """One row per first review at its original tip. Require an explicit intent rejection or a clean review.
    The caller must leave missing first-round evidence unknown. A later landing cannot establish a clean first pass."""
    out = {"assessed": 0, "unknown": 0, "rows": 0, "caught": 0, "wrong": 0,
           "by_check": dict.fromkeys(CHECKS, 0), "wrong_by_check": dict.fromkeys(CHECKS, 0)}
    for r in rows:
        fails, changes, clean = r.get("fails"), r.get("changes"), r.get("clean")
        if (r.get("unassessed") or not isinstance(fails, (list, tuple)) or any(name not in CHECKS for name in fails)
                or type(changes) is not bool or type(clean) is not bool or changes == clean):
            out["unknown"] += 1
            continue
        out["assessed"] += 1
        if fails:
            out["rows"] += 1
            out["caught" if changes else "wrong"] += 1
            for name in set(fails):
                out["by_check"][name] += 1
                out["wrong_by_check"][name] += clean
    return out
