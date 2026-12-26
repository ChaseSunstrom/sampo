"""T-5133 (child h9 of T-4316): which yardstick task kinds the calling cards serve. A card.json may carry "kinds", a list
of suite:kind strings (exam:bug, exam:vuln, exam:none, cases:TYPE); carded_kinds(root) is their union over every loaded
card (Sampo's own, the admitted store, a SAMPO_CALLCARDS folder). A card whose kinds entry is no suite:kind is left out
whole, and report() says why. The gap also reads recorded trials and exam grades."""
import re

from sampo import callcards, louhi, yardstick

EXAM_KINDS = louhi.KINDS  # the exam suite's task kinds (the one list: louhi.KINDS, which rune and fm exam share)
CASES_TYPE = re.compile(r"[a-z][a-z0-9_-]{0,30}")  # a cases suite's TYPE: one lowercase word


def kind_problem(entry):
    """Why entry is no suite:kind, or None when it is one. T-14203: the entry is shown cut to 60 characters, so a
    kinds list of huge entries gives a short reason that still names the cause."""
    shown = repr(entry)[:60]
    if not isinstance(entry, str):
        return f"{shown} is not a string"
    suite, sep, kind = entry.partition(":")
    if not sep or not suite or not kind:
        return f"{shown} is not suite:kind"
    if suite == "exam":
        return None if kind in EXAM_KINDS else f"{shown}: exam kinds are " + ", ".join(EXAM_KINDS)
    if suite == "cases":
        return None if CASES_TYPE.fullmatch(kind) else f"{shown}: a cases TYPE is a lowercase word"
    return f"{shown}: the suite is exam or cases"


def card_kinds(spec):
    """(kinds, why): a card's kinds, or ([], the reason) when its entry is not a list of suite:kind; no kinds is ([], None)."""
    if "kinds" not in spec:
        return [], None
    kinds = spec["kinds"]
    if not isinstance(kinds, list):
        return [], "kinds is not a list of suite:kind strings"
    for entry in kinds:
        why = kind_problem(entry)
        if why:
            return [], f"kinds entry {why}"
    return sorted(set(kinds)), None


def report(root=None):
    """{by_kind: {suite:kind: [card names]}, left_out: {card name: why its kinds count for nothing}} over the loaded cards."""
    found, _broken = callcards.cards(root)
    by_kind, left_out = {}, {}
    for name in sorted(found):
        kinds, why = card_kinds(found[name])
        if why:
            left_out[name] = why
        for k in kinds:
            by_kind.setdefault(k, []).append(name)
    return {"by_kind": by_kind, "left_out": left_out}


def carded_kinds(root=None):
    """The set of suite:kind some loaded card names."""
    return set(report(root)["by_kind"])


# T-5143. Pair only measured card arms against graded reference work.
MIN_N = yardstick.MIN_PAIRED


def _reference(name, profiles):
    return (isinstance(name, str) and yardstick.arm_of(name, profiles) == "claude"
            and bool(re.search(r"(?<![a-z])(sonnet|opus)(?![a-z])", name.lower())))


def _references(p, profiles):
    """Only successfully graded holdouts. A recorded answer can still be ungraded."""
    from sampo import rune
    for line in rune.exam_rows(p):
        name, run = line.get("model"), line.get("run")
        if (line.get("agent") != "foreman" or not _reference(name, profiles)
                or not isinstance(run, str) or not louhi.RUN_ID.fullmatch(run)):
            continue
        answered, closed, errors = line.get("answered"), line.get("closed"), line.get("ungraded", [])
        if not isinstance(answered, dict) or not isinstance(closed, dict):
            continue
        ids, wins = answered.get("holdout"), closed.get("holdout")
        if not all(isinstance(xs, list) and all(isinstance(x, str) for x in xs) for xs in (ids, wins, errors)):
            continue
        excluded = {x.partition(":")[0] for x in errors}
        for sid in sorted(set(ids) - excluded):
            yield run, sid, sid in wins, name, line.get("at")


def _profiles():
    from sampo import models
    try:
        return models.configured()[1]
    except (models.ModelError, OSError):
        return {}


def reference_ids(p, run):
    """Held-out IDs with a Sonnet or Opus grade for the requested run, without probing a model."""
    return {sid for key, sid, *_ in _references(p, _profiles()) if key == run}


def rows(p):
    """Yardstick rows plus this project's cards-on trials and graded exam holdouts. No live probes."""
    import os
    profiles = _profiles()
    out = [r for r in yardstick.rows(profiles=profiles) if r.get("project") == p.slug and (
        (r.get("arm") == "claude" and _reference(r.get("model"), profiles))
        or (r.get("arm") == "local" and r.get("harness") == "cards"))]
    manifests = {}
    for run, sid, passed, model, at in _references(p, profiles):
        if run not in manifests:
            try:
                scenarios = louhi.load(p, run)["scenarios"]
                manifests[run] = {s["id"]: s["kind"] for s in scenarios if s.get("split") == "holdout"}
            except (ValueError, TypeError, OSError, KeyError, AttributeError):
                manifests[run] = {}
        kind = manifests[run].get(sid)
        if kind in EXAM_KINDS:
            out.append(yardstick._row("exam", run, p.slug, sid, kind, model, "sampo", passed, at, profiles))
    for r in callcards.bench_rows(os.path.join(p.root, "research", "callcards", "bench.jsonl")):
        model, run, sid = r.get("model"), r.get("run"), r.get("scenario")
        if (r.get("arm") != "on" or type(r.get("passed")) is not bool or r.get("project", p.slug) != p.slug
                or not isinstance(run, str) or not louhi.RUN_ID.fullmatch(run) or not isinstance(sid, str)
                or not isinstance(r.get("kind"), str) or r["kind"] not in EXAM_KINDS
                or yardstick.arm_of(model, profiles) != "local"):
            continue
        out.append(yardstick._row("exam", run, p.slug, sid, r["kind"], model, "cards", r["passed"],
                                  r.get("at"), profiles, excluded="error" if r.get("error") else ""))
    return out


def gap(rows, kinds):
    """Use yardstick's pairing and rates. Preserve run identity for exam scenarios whose IDs repeat."""
    matched = []
    for r in rows:
        if r.get("kind") not in kinds or type(r.get("passed")) is not bool or "haiku" in str(r.get("model")).lower():
            continue
        if r.get("arm") == "local":
            if r.get("harness") != "cards":
                continue
        elif r.get("arm") != "claude" or r.get("harness") not in yardstick.PLAIN_HARNESSES:
            continue
        sid = (r["run"], r["id"]) if r["suite"] == "exam" else r["id"]
        matched.append(dict(r, id=sid, harness="cards", excluded=r.get("excluded", "")))
    paired = yardstick.gap(sorted(matched, key=lambda r: str(r.get("at") or "")), harness="cards")
    return {kind: paired.get(kind, {"paired": 0, "claude": None, "local": None, "gap": None})
            for kind in sorted(kinds)}


def comparison(p, *, include=None):
    """Worst kind controls the verdict. Missing pairs cannot become a passing zero."""
    data = rows(p)
    if include is not None:
        data = [r for r in data if r["arm"] != "local" or include(r)]
    table = gap(data, carded_kinds(p.root))
    missing = [k for k, v in table.items() if v["paired"] < MIN_N]
    worst = None if missing or not table else max(v["gap"] for v in table.values())
    return dict(by_kind=table, min_n=MIN_N, unmeasured=missing, gap=worst, ok=worst is not None and worst <= 0)


def text(result):
    lines = [f"Carded kinds (minimum {MIN_N} pairs each)"]
    for kind, v in result["by_kind"].items():
        n = v["paired"]
        rates = f"cards {v['local']:.1%}, Claude {v['claude']:.1%}" if n else "no pairs"
        lines.append(f"{kind}  n={n}  {rates}" + ("  insufficient" if n < MIN_N else ""))
    lines += [f"left out: {name}: {why}" for name, why in sorted(result.get("left_out", {}).items())]
    return "\n".join(lines + ["pass" if result["ok"] else "insufficient pairs or cards trail Claude"])
