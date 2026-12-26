"""T-2977: the close-holds verifier. A logistic head that scores a close, P(it holds: not reverted, not fixed later),
from machine signals only: counts and parsed test totals from the brief's evidence, never a word Claude wrote (the
lake's agent text stays off). Trained on the lake's outcome labels with whole projects held out (`sampo exam models
--verifier`); `sampo task finish` logs a close_score event in shadow and asks for the missing evidence only when
models.live names the verifier. A separate friction count can suggest a fresh lens without using a model.
Pure Python (no numpy here): batch gradient descent, L2, balanced class weights."""
import json
import math
import os
import re
from collections import Counter

from sampo import core as c

TYPES = ("FIX", "FEATURE", "CLEAN", "PERF", "SECURITY", "RESEARCH")
FEATURES = ("criteria", "criteria_verified", "steps", "steps_done", "evidence", "red_green", "tests_run",
            "tests_passed", "audits", "lenses", "files", "minutes", "tier_s", "tier_m", "tier_l") + tuple(
    "type_" + t.lower() for t in TYPES)
USE = "verifier"
WEIGHTS = os.path.join("research", "models", "verifier.json")  # in the project's state dir
BENCH = os.path.join("research", "models", "bench.jsonl")  # in the project's state dir (T-3064: not committed), beside the model bench
FALSE_ALARM = 0.10
LIVE_AUC, LIVE_PROJECTS = 0.65, 3  # T-3073: advice only until the held-out AUC over this many projects passes this
ITERS, LR, L2 = 300, 0.5, 0.01
FALSE = ("reverted", "regret")  # a close later reverted or fixed counts as false; "settling" is not yet known

_LINE = re.compile(r"`([^`]*)` → (✗ )?exit (\d+)")
_RAN_N = re.compile(r"\bRan (\d+) tests?\b")
_FAILED = re.compile(r"\bFAILED \((?:failures|errors)=(\d+)(?:, (?:failures|errors)=(\d+))?")
_PASSED = re.compile(r"(\d+) passed")
_BAD = re.compile(r"(\d+) (?:failed|errors?)\b")
_TS = re.compile(r"\((\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ)\)\s*$")
_KIND = re.compile(r"^-\s+\((step|ac|audit)\b")


def _tests(line):
    """(run, passed) the evidence line's output shows: unittest's Ran N / FAILED (failures=k), pytest's N passed, M failed."""
    if m := _RAN_N.search(line):
        bad = sum(int(x) for f in _FAILED.findall(line) for x in f if x)
        return int(m.group(1)), max(0, int(m.group(1)) - bad)
    ok = sum(int(x) for x in _PASSED.findall(line))
    return ok + sum(int(x) for x in _BAD.findall(line)), ok


def features(b, minutes=None):
    """The text-free feature dict of a brief (a done one, or one about to close): numbers only."""
    from sampo import outcomes
    ev = b.evidence()
    f = dict.fromkeys(FEATURES, 0)
    acs, steps = b.acceptance(), b.steps()
    f.update(criteria=len(acs), criteria_verified=sum(1 for a in acs if c.verify_of(a.text)), steps=len(steps),
             steps_done=sum(1 for s in steps if s.done), files=len(b.meta.get("scope") or []))
    seen, last_red, stamps, ran = set(), set(), [], {}
    for line in ev:
        if m := _TS.search(line):
            if t := c.parse_ts(m.group(1)):
                stamps.append(t.timestamp())
        # only what fm ran counts (a typed line is the agent's word), and only the output after the arrow
        if (_KIND.match(line) or [None, None])[1] == "audit" or c._RAN_MARK not in line or not (m := _LINE.search(line)):
            continue
        cmd, red = m.group(1), bool(m.group(2) or int(m.group(3)))
        ran[cmd] = _tests(line[m.end():])  # distinct commands: a retried close's repeat run changes nothing
        if red:
            last_red.add(cmd)
        elif cmd in last_red:
            last_red.discard(cmd)
            seen.add(cmd)
    f.update(evidence=len(ran), red_green=len(seen), tests_run=sum(r for r, _ in ran.values()),
             tests_passed=sum(o for _, o in ran.values()))
    lens = {lens for lens, *_ in b.audits()}  # distinct lenses: add_audit doesn't dedupe a retry
    f["audits"] = len(lens)
    f["lenses"] = len(lens - {"self"})
    f["minutes"] = minutes if minutes is not None else outcomes.active_minutes(sorted(stamps))
    if str(b.tier or "").lower() in ("s", "m", "l"):
        f["tier_" + b.tier.lower()] = 1
    if (b.type or "").upper() in TYPES:
        f["type_" + b.type.lower()] = 1
    return {k: f[k] for k in FEATURES}


# ---------------------------------------------------------------- the head
def _x(feats):
    return [math.log1p(max(0, feats.get(k) or 0)) for k in FEATURES]


def _sig(z):
    return 1 / (1 + math.exp(-max(-30.0, min(30.0, z))))


def labelled(rows):
    """Real closes with known outcomes. Older exports lack lake.kind_of's provenance field."""
    samples = []
    for r in rows:
        if not isinstance(r, dict) or not isinstance(r.get("features"), dict):
            continue
        prov = r.get("prov", {})
        if not isinstance(prov, dict) or prov.get("kind", "real") != "real":
            continue
        if r.get("label") in FALSE or r.get("label") == "held":
            samples.append((prov.get("project"), r["features"], int(r["label"] == "held")))
    return samples


def train(rows):
    """The head on rows (lake rows): {features, mu, sd, w, b}; None when a class is missing. Deterministic."""
    return _fit([(_x(f), y) for _, f, y in labelled(rows)])


def _fit(xy):
    pos = sum(y for _, y in xy)
    if not xy or pos in (0, len(xy)):
        return None
    n, d = len(xy), len(FEATURES)
    mu = [sum(x[i] for x, _ in xy) / n for i in range(d)]
    sd = [math.sqrt(sum((x[i] - mu[i]) ** 2 for x, _ in xy) / n) or 1.0 for i in range(d)]
    cw = {1: n / (2 * pos), 0: n / (2 * (n - pos))}  # balanced: 92 false against ~500 held weigh the same
    z = [([(x[i] - mu[i]) / sd[i] for i in range(d)], y) for x, y in xy]
    w, b = [0.0] * d, 0.0
    for _ in range(ITERS):
        gw, gb = [0.0] * d, 0.0
        for x, y in z:
            e = (_sig(b + sum(wi * xi for wi, xi in zip(w, x))) - y) * cw[y]
            gb += e
            for i in range(d):
                gw[i] += e * x[i]
        w = [wi - LR * (g / n + L2 * wi) for wi, g in zip(w, gw)]
        b -= LR * gb / n
    return {"features": list(FEATURES), "mu": mu, "sd": sd, "w": w, "b": b}


def score(model, feats):
    """P(the close holds), 0..1."""
    x = _x(feats)
    z = model["b"] + sum(w * (xi - m) / s for w, xi, m, s in zip(model["w"], x, model["mu"], model["sd"]))
    if not math.isfinite(z):
        raise ValueError("nonfinite close score")
    return _sig(z)


def auc(scores, labels):
    """P(a held close outscores a false one), ties half; None without both classes."""
    hi = [s for s, y in zip(scores, labels) if y]
    lo = [s for s, y in zip(scores, labels) if not y]
    if not hi or not lo:
        return None
    return round(sum((h > l) + 0.5 * (h == l) for h in hi for l in lo) / (len(hi) * len(lo)), 4)


def threshold(scores, labels, fa=FALSE_ALARM):
    """The score below which a close is flagged so that at most `fa` of the held ones are (a false alarm)."""
    hi = sorted(s for s, y in zip(scores, labels) if y)
    return hi[int(fa * len(hi))] if hi else None


def caught(scores, labels, thr):
    """The share of false closes under thr; None when there are none (or no threshold)."""
    lo = [s for s, y in zip(scores, labels) if not y]
    return None if not lo or thr is None else round(sum(s < thr for s in lo) / len(lo), 4)


def _bound_ok(wrong, k, precision):
    """The conformal-style finite-sample check: k verdicts with `wrong` errors are within the target when the corrected
    error share (wrong + 1) / (k + 1) is at most 1 - precision."""
    return (wrong + 1) / (k + 1) <= 1 - precision


def band(scores, labels, precision=0.9):
    """The abstain band (lo, hi) of a ledger: a score >= hi is a pass, <= lo a fail, between them abstain. The pass set
    is the widest top set of scores whose held-out error (a reverted close passed) passes _bound_ok, the fail set the
    widest bottom set whose error (a held close failed) does; the two never overlap. A side with no valid set is
    unbounded (lo -inf, or hi inf), so too little data abstains on everything. The bound is over the rows the band was
    fit on: read on fresh closes it is a claim about new data only if the rows are exchangeable with them (the test
    fits one half of a ledger and reads the other)."""
    pairs = sorted(zip(scores, labels), key=lambda p: -p[0])  # highest score first
    hi, held = math.inf, 0
    for k, (s, y) in enumerate(pairs, 1):
        held += bool(y)
        if (k == len(pairs) or pairs[k][0] < s) and _bound_ok(k - held, k, precision):
            hi = s  # the largest valid pass set; its cut is its lowest score
    lo, held = -math.inf, 0
    for j, (s, y) in enumerate(reversed(pairs), 1):  # lowest score first
        held += bool(y)
        if s < hi and (j == len(pairs) or pairs[len(pairs) - j - 1][0] > s) and _bound_ok(held, j, precision):
            lo = s  # the largest valid fail set below the pass cut
    return lo, hi


def verdict(score, bnd):
    """pass, fail or abstain for a score against a band from band()."""
    lo, hi = bnd
    if score >= hi:
        return "pass"
    if score <= lo:
        return "fail"
    return "abstain"


def agreement(samples):
    """The share of the samples that agree with the most common one (0 with none). Kept out of features(): the head
    is trained on that fixed set, so a new column needs a retrained head first."""
    if not samples:
        return 0
    keys = []
    for x in samples:  # a list or dict sample is no hash key: its canonical JSON, or its repr when JSON cannot order it
        try:
            keys.append(json.dumps(x, sort_keys=True, default=repr))
        except (TypeError, ValueError):
            keys.append(repr(x))
    return max(Counter(keys).values()) / len(samples)


PRECISION = 0.9  # the verdicts a band gives meet this held-out precision (the conformal-style bound in band())


def read_band(model):
    """(lo, hi) of a weights file's band; a missing side is unbounded (None in the file), and a file with no band
    abstains on everything."""
    b = (model or {}).get("band") or {}
    lo = b.get("lo") if b.get("lo") is not None else -math.inf
    hi = b.get("hi") if b.get("hi") is not None else math.inf
    return lo, hi


def verdict_for(p, b):
    """The advice for one close from the trained head and its band: {id, score, verdict, band} or None without a head.
    Read only: nothing is logged and no close changes (the close path stays shadow)."""
    try:
        model = _close_weights(p)
        band = model.get("band")
        if band is not None:
            if not isinstance(band, dict):
                return None
            for edge in (band.get("lo"), band.get("hi")):
                if edge is not None and (type(edge) not in (int, float) or not math.isfinite(edge)):
                    return None
        bnd = read_band(model)
        if bnd[0] >= bnd[1]:
            return None
        s = score(model, features(b))
    except (OSError, ValueError, KeyError, TypeError, AttributeError, IndexError, ArithmeticError):
        return None
    return {"id": b.id, "score": round(s, 4), "verdict": verdict(s, bnd),
            "band": [None if math.isinf(x) else x for x in bnd]}


def _metrics(scores, labels):
    thr = threshold(scores, labels)
    return {"n": len(labels), "false_done": sum(1 for y in labels if not y), "auc": auc(scores, labels),
            "caught_at_10pct_false_alarms": caught(scores, labels, thr)}


def evaluate(rows):
    """Leave one project out: train on the others, score it; each project's AUC and false-done caught at 10% false
    alarms, and the same pooled over every held-out score. `today` is the false-done share a rule-only close lets by."""
    data = labelled(rows)
    out, pool_s, pool_y = {}, [], []
    for proj in sorted({p for p, _, _ in data if p}):
        held = [(f, y) for p, f, y in data if p == proj]
        model = _fit([(_x(f), y) for p, f, y in data if p != proj])
        if model is None:
            out[proj] = _metrics([], [y for _, y in held])
            continue
        s = [score(model, f) for f, _ in held]
        out[proj] = _metrics(s, [y for _, y in held])
        pool_s += s
        pool_y += [y for _, y in held]
    ys = [y for _, _, y in data]
    # T-14193: the band is fit on every other pooled held-out score and checked on the rest: a band fit and read on the
    # same rows claims its precision on rows it has already seen.
    bnd = band(pool_s[0::2], pool_y[0::2], PRECISION) if pool_s else (-math.inf, math.inf)
    return {"projects": out, "pooled": _metrics(pool_s, pool_y), "threshold": threshold(pool_s, pool_y),
            "band": [None if math.isinf(x) else x for x in bnd], "precision": PRECISION,  # unrounded: the verdict compares these
            "band_check": _band_check(bnd, pool_s[1::2], pool_y[1::2]),
            "today": round(sum(1 for y in ys if not y) / len(ys), 4) if ys else None, "rows": len(ys)}


def _band_check(bnd, scores, labels):
    """T-14193: how the band's pass and fail verdicts did on the held-out rows it was not fit on (precision None: none)."""
    out = {"n": len(labels)}
    for name, holds in (("pass", 1), ("fail", 0)):
        got = [y for s, y in zip(scores, labels) if verdict(s, bnd) == name]
        out[name] = {"n": len(got), "precision": round(sum(y == holds for y in got) / len(got), 4) if got else None}
    return out


def held_band(res):
    """T-14193 (T-11565): the band a head is written with: a side whose verdicts missed the precision on the held-out half,
    or decided nothing there, is left out, so the head abstains there instead of giving advice nothing has borne out."""
    def side(edge, name):
        got = res["band_check"][name]["precision"]
        return edge if got is not None and got >= res["precision"] else None
    return {"lo": side(res["band"][0], "fail"), "hi": side(res["band"][1], "pass")}


def check_note(chk):
    """The held-out check in words: how many rows, and per verdict how many it gave and how many of them held."""
    return f"band checked on {chk['n']} other held-out closes: " + ", ".join(
        f"{name} {chk[name]['n']}" + ("" if chk[name]["precision"] is None else f" ({chk[name]['precision']:.0%} right)")
        for name in ("pass", "fail"))


def gate_open(model):
    """T-3073: may the head be live at all: its pooled held-out AUC, over LIVE_PROJECTS+ projects, passes LIVE_AUC."""
    t = (model or {}).get("trained") or {}
    return (t.get("projects") or 0) >= LIVE_PROJECTS and (t.get("auc") or 0) > LIVE_AUC


def auc_note(model):
    t = (model or {}).get("trained") or {}
    return f"pooled held-out AUC {t['auc']}" if t.get("auc") is not None else "pooled held-out AUC unmeasured"


def ask(tid, s, model, feats):
    """The fixed ask: the features whose weight pulls the score up and that this close is furthest under typical."""
    x = _x(feats)
    gap = sorted(((model["w"][i] * (model["mu"][i] - x[i]) / model["sd"][i], k) for i, k in enumerate(FEATURES)), reverse=True)
    want = [f"{k} (has {feats.get(k) or 0})" for g, k in gap[:3] if g > 0 and model["w"][FEATURES.index(k)] > 0]
    return (f"{tid}: close score {s:.2f} is under {model.get('threshold', 0):.2f}: closes like this were reverted or fixed "
            f"later ({auc_note(model)}, advice only). Record more evidence, then finish again: " + (", ".join(want) or "more passing runs and audits"))


def run(p):
    """sampo exam models --verifier: the held-out numbers to bench.jsonl (one row per project, one pooled) and the head,
    trained on every project, with its flag threshold to the project's state. No weights when a class is missing."""
    from sampo import lake
    rows = [r for r in lake.collect()[0] if not r.get("canary")]
    res = evaluate(rows)
    stamp = c.now()
    path = c.bench_path(p)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    for name, m in list(res["projects"].items()) + [("pooled", res["pooled"])]:
        c.append_line(path, json.dumps({"arm": "verifier", "use": USE, "backend": "logistic", "heldout": name,
                                        "run": "verifier-" + stamp, "stamp": stamp, "today_false_done": res["today"], **m}) + "\n")
    model = train(rows)
    if model:
        model["threshold"] = res["threshold"]  # the pooled held-out scores' 10% false-alarm cut, not the head's own training rows
        model["band"] = dict(held_band(res), precision=PRECISION, check=res["band_check"])  # T-8992: abstain between them
        model["trained"] = {"rows": res["rows"], "at": stamp, "auc": res["pooled"].get("auc"),
                            "projects": sum(m.get("auc") is not None for m in res["projects"].values())}
        c.write_atomic(os.path.join(p.dir, WEIGHTS), json.dumps(model, indent=2, sort_keys=True) + "\n")
    wp = os.path.join(p.dir, WEIGHTS)
    if model is None and os.path.exists(wp):
        os.remove(wp)  # a stale head must stop scoring
    return dict(res, weights=bool(model))


# ---------------------------------------------------------------- at close
_FRICTION = {"guard_block": 3, "gate_refused": 2, "pilot_changes": 1, "task_block": 1}


def _friction_time(value):
    """Order the instants before retaining only the latest threshold events."""
    if not isinstance(value, str):
        return None
    try:
        stamp = value if len(value) == 20 and value.endswith("Z") else c.utc_iso(value)
    except OverflowError:
        return None
    return stamp if c.parse_ts(stamp) else None


def _advance_friction(state, events):
    """Keep only the most recent threshold timestamps per task and signal, including out-of-order appends."""
    changed = False
    for event in events:
        tid, kind = event.get("task"), event["event"]
        if not isinstance(tid, str) or not tid:
            continue
        stamp = _friction_time(event.get("ts"))
        if stamp is None:
            continue
        times = state.setdefault(tid, {}).setdefault(kind, [])
        times.append(stamp)
        times.sort(reverse=True)
        del times[_FRICTION[kind]:]
        changed = True
    return changed


def _close_friction(p, b):
    """Each signal contributes once. Do not count events before this task existed."""
    created = b.meta.get("created")
    since = _friction_time(created) if created else ""
    if since is None:
        raise c.PolicyError("cannot date the start of this task")
    # The old checkpoint could already have lost valid rows to offset or malformed timestamps.
    state = c.ledger_totals(p, "close-friction-v2.json", tuple(_FRICTION), _advance_friction)
    signals = state.get(b.id, {})
    return [kind for kind, minimum in _FRICTION.items()
            if len(signals.get(kind, ())) == minimum and signals[kind][-1] >= since]


def _close_weights(p):
    """A truncated vector silently shortens zip in score, and a nonfinite logit can look certain."""
    with open(os.path.join(p.dir, WEIGHTS), encoding="utf-8") as f:
        model = json.load(f)

    def finite(value):
        return type(value) in (int, float) and math.isfinite(value)

    if ("features" in model and model["features"] != list(FEATURES)) or not finite(model["b"]):
        raise ValueError("invalid close model")
    for name in ("mu", "sd", "w"):
        vector = model[name]
        if not isinstance(vector, list) or len(vector) != len(FEATURES) or not all(map(finite, vector)):
            raise ValueError("invalid close model vector")
    if min(model["sd"]) <= 0:
        raise ValueError("invalid close model scale")
    trained = model.get("trained") or {}
    projects = trained.get("projects")
    if projects is not None and (type(projects) is not int or projects < 0):
        raise ValueError("invalid project count")
    for value in (model.get("threshold"), trained.get("auc")):
        if value is not None and not (finite(value) and 0 <= value <= 1):
            raise ValueError("invalid close model calibration")
    return model


def close_score(p, b):
    """Record a close even without a trained head. Advice never starts a review or decides whether a task closes."""
    try:
        signals = _close_friction(p, b)
    except (OSError, c.PolicyError):
        signals = None  # no evidence of a quiet close when the ledger could not be read
    friction = len(signals) if signals is not None else None
    data = {"score": None, "threshold": None, "live": False, "low": False, "auc": None,
            "friction": friction, "friction_signals": signals}
    advice = []
    try:
        model = _close_weights(p)
        feats = features(b)
        s = score(model, feats)
        thr = model.get("threshold")
        from sampo import models
        live = bool(models.live(p, USE)) and gate_open(model)  # T-3073: a decision row alone can't make a weak head live
        low = thr is not None and s < thr
        data.update(score=round(s, 4), threshold=thr, live=live, low=low, auc=(model.get("trained") or {}).get("auc"),
                    features=feats)
        if live and low:
            advice.append(ask(b.id, s, model, feats))
    except (OSError, ValueError, KeyError, TypeError, AttributeError, IndexError, ArithmeticError):
        pass  # missing or damaged weights leave the independent friction check in effect
    if friction is not None and friction >= 4:
        advice.append(f"{b.id} had {friction} friction signals. Ask for a fresh second lens on this close.")
    try:
        c.log_event(p, "close_score", b.id, data)
    except (OSError, c.LockTimeout):
        pass  # a failed advisory write must not change the close
    return " ".join(advice) or None
