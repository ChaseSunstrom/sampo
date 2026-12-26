"""Offline scoring of Steward's saved classifiers. No deployment or provider calls."""
import hashlib
import json
import math
import os
import re
import statistics
import time

from sampo import core as c, steward_head as head, steward_labels as labels

BAR = .8
MAX_PROJECTS = 12
MAX_SHARED = 500
MIN_TEST = 20  # held-out outcomes a head without a cross-project exam needs before its win over the rule counts
INTAKE = ("intake-type", "intake-tier")


def _path(name, text):
    from sampo import capclass
    return capclass.TYPE_RULE if name == "intake-type" else c.guess_tier(capclass.TYPE_RULE, text)


def fingerprint(model):
    return hashlib.sha256(json.dumps(model, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def _finder_rule(trained, facts, cut):
    """T-4315: sampo find's own rule as it stood at `cut`: a lead is noise when its finder's precision is under find.FLOOR."""
    from sampo import find
    real, n, now = {}, {}, c.parse_ts(cut)
    for text, label, at, *_ in trained:
        if fd := facts.get(text):
            w = .5 ** (max((now - c.parse_ts(at)).total_seconds(), 0) / 86400 / find.HALF_LIFE)
            n[fd], real[fd] = n.get(fd, 0) + w, real.get(fd, 0) + w * (label == "real")
    muted = {fd for fd, k in n.items() if (real[fd] + 5) / (k + 10) < find.FLOOR}
    return lambda text: "noise" if facts.get(text) in muted else "real"


def _title_rule(facts):
    """T-4315: the capture's own rule: two titles are one request when recall.near_share says so."""
    from sampo import recall

    def rule(text):
        a, b = map(recall._title_tokens, facts[text]) if text in facts else (None, None)
        return "same" if a and recall.near_share(*a, (), *b, ()) is not None else "different"
    return rule


RULED = {"lead-triage": "finder precision", "dedupe": "title rule"}


def beats_rule(p, name):
    """T-4315: whether the newest exam has this head ahead of the rule it would replace, on at least MIN_TEST held-out
    outcomes. A missing, damaged or older kind of exam is no win."""
    try:
        row = recent(p, "steward_exam")["data"]["heads"][name]
        scores, counts = (row["heldout"], row["rule"]), (row["test"], row["answered"])
        return (row["baseline"] == RULED[name] and all(type(s) in (int, float) and 0 <= s <= 1 for s in scores)
                and all(type(n) is int for n in counts) and counts[0] >= MIN_TEST and counts[1] > 0 and scores[0] > scores[1])
    except (KeyError, TypeError):
        return False


def _score(name, rows, facts=None):
    """Keep equal timestamps on the same side. An abstention inherits the baseline."""
    classes = head.HEADS[name]
    ordered = sorted((r for r in rows if r[1] in classes and c.parse_ts(r[2])), key=lambda r: r[2])
    cut = len(ordered) * 4 // 5
    while cut and ordered[cut - 1][2] == ordered[cut][2]:
        cut -= 1
    result = {"rows": len(ordered), "train": cut, "test": 0, "answered": 0, "bar": BAR,
              "baseline": "intake rule" if name in INTAKE else "skip lens" if name.startswith("audit-")
              else RULED[name] if facts else "training majority", "heldout": None, "rule": None, "p50_ms": None}
    if not cut:
        return result
    model = head.train(ordered[:cut], classes)
    if not model["docs"]:
        return result
    majority = max(model["docs"], key=model["docs"].get)
    ruled = None
    if facts and name in RULED:
        ruled = _finder_rule(ordered[:cut], facts, ordered[cut][2]) if name == "lead-triage" else _title_rule(facts)
    elapsed = []
    correct = baseline = 0
    for text, label, *_ in ordered[cut:]:
        rule = _path(name, text) if name in INTAKE else "miss" if name.startswith("audit-") else ruled(text) if ruled else majority
        start = time.perf_counter()
        answer = head.predict(model, text, BAR)
        elapsed.append(1000 * (time.perf_counter() - start))
        result["answered"] += int(bool(answer))
        correct += (answer["choice"] if answer else rule) == label
        baseline += rule == label
    n = len(elapsed)
    result.update(test=n, p50_ms=statistics.median(elapsed))
    # Preserve actual shadow timings and answer counts. A constant prediction on an all-positive
    # duplicate history earns 100% without demonstrating any ability to distinguish a match.
    if name in RULED and len(model["docs"]) < 2:
        result["reason"] = "training data has only one label"
    else:
        result.update(heldout=correct / n, rule=baseline / n)
    return result


def _shared_rows():
    """Read eligible state only. Never rebuild another project's indexes or read its checkout."""
    from sampo import steward_base
    seen = set()
    for p, real in steward_base.kept():
        if len(seen) >= MAX_PROJECTS:
            break
        if real in seen or os.path.islink(p.dir):
            continue
        seen.add(real)
        root = os.path.realpath(p.dir)
        ledger = os.path.join(root, "ledger.jsonl")
        if not os.path.isfile(ledger) or os.path.islink(ledger):
            continue
        rx = re.compile(rb'"event"\s*:\s*"(?:task_done|task_done_in|task_drop)"')
        events = c._tail_matches(ledger, MAX_SHARED, rx, cap=4 << 20)
        latest = labels._last((e for e in events if isinstance(e, dict) and not c.probe_row(e)),
                              "task_done", "task_done_in", "task_drop")
        if not latest:
            continue
        for path in c.brief_paths(p, include_archive=True):
            key = c._BRIEF_FILE.match(os.path.basename(path))[1]
            if key not in latest or os.path.realpath(path) != path or not path.startswith(root + os.sep):
                continue
            try:
                if not os.path.isfile(path) or os.stat(path).st_size > 1 << 20:
                    continue
                b = c._read_brief(path)
            except (OSError, ValueError):
                continue
            ev = latest.pop(key)
            data = labels._data(ev)
            typ, tier = data.get("type"), labels._tier(b, data)
            if (ev["event"] != "task_done" or b.id != key or b.status != "done" or typ not in head.HEADS["intake-type"]
                    or not c.parse_ts(ev.get("ts")) or not labels._int(data.get("changed")) or not tier):
                continue
            text = labels._body(b)
            if text:
                yield dict(text=text, project=p.slug, type=typ, tier=tier, at=ev["ts"],
                           path={use: _path(use, text) for use in INTAKE})


def contestant(train, use):
    """T-4109: the steward head as a --loo contestant: trained on the train rows for an intake use, predicting one text."""
    attr = use[7:]
    model = head.train([(r["text"], r[attr]) for r in train], head.HEADS[use])

    def predict(text):
        result = head.predict(model, text, 0)
        return (result["choice"], result["p"]) if result else None
    return predict


def _shared(p):
    from sampo import louhi
    rows = sorted(_shared_rows(), key=lambda r: r["at"])
    bench = louhi.loo_models(p, rows=rows, contestants={"steward": contestant}, thresholds=(BAR,))
    report = {}
    for use in INTAKE:
        correct = baseline = n = 0
        for project in sorted({r["project"] for r in rows}):
            first = [r for r in rows if r["project"] == project][:20]
            trained = [r for r in rows if r["project"] != project and r["at"] < first[0]["at"]]
            if not trained:
                continue
            predict = contestant(trained, use)
            for row in first:
                rule = row["path"][use]
                got = predict(row["text"])
                correct += (got[0] if got and got[1] >= BAR else rule) == row[use[7:]]
                baseline += rule == row[use[7:]]
                n += 1
        report[use] = {"loo": bench["adopt"].get(use),
                       "cold": dict(test=n, model=correct / n if n else None, rule=baseline / n if n else None)}
    return bench["run"], report


def examine(p, shared=False):
    from sampo import louhi
    run, extra = _shared(p) if shared else (louhi._new_run("m"), {})
    briefs, events = labels._context(p)
    results = {}
    for name, classes in head.HEADS.items():
        use, lens = ("audit-LENS", name[6:]) if name.startswith("audit-") else (name, None)
        facts = {} if name in RULED else None
        rows = labels._rows(p, use, lens, briefs, events, facts=facts)
        result = _score(name, rows, facts)
        result.update(extra.get(name, {}))
        if name in INTAKE and result["test"]:
            result["digest"] = fingerprint(head.train(rows, classes))
        results[name] = result
    data = dict(run=run, at=time.time(), heads=results)
    c.log_event(p, "steward_exam", data=data)
    return data


def recent(p, kind):
    """A missing, damaged or rolled-out record gives no authority. Never skip over a damaged latest row."""
    rx = re.compile(rb'"event"\s*:\s*"' + re.escape(kind.encode()) + b'"')
    rows = c._tail_matches(os.path.join(p.dir, "ledger.jsonl"), 1, rx, cap=4 << 20)
    row = rows[-1] if rows else None
    if not isinstance(row, dict) or row.get("event") != kind or c.probe_row(row):
        return {}
    return row if isinstance(row.get("data"), dict) else {}


def approved(p, name, model, decision, data):
    """Only a decision for this head and the latest winning exam of these exact local counts can replace a rule."""
    # Triage and dedupe are compared with their rules on this project alone (beats_rule), not
    # across projects, so a citation cannot activate them here.
    if name not in INTAKE or not model or not decision:
        return False
    match = re.fullmatch(r"model-live: steward-" + re.escape(name) + r": exam (m[0-9]{8}-[0-9]{9})", decision.strip())
    if not match or data.get("run") != match[1]:
        return False
    try:
        row = data["heads"][name]
        loo, cold = row["loo"], row["cold"]
        scores = (row["heldout"], row["rule"], cold["model"], cold["rule"])
        return (row["baseline"] == "intake rule" and row["bar"] == BAR and row["digest"] == fingerprint(model)
                and all(type(s) in (int, float) and 0 <= s <= 1 for s in scores)
                and all(type(n) is int and n > 0 for n in (row["test"], row["answered"], cold["test"]))
                and row["answered"] <= row["test"]
                and row["heldout"] > row["rule"] and cold["model"] > cold["rule"]
                and row["heldout"] - row["rule"] <= row["answered"] / row["test"] + 1e-12
                and loo["backend"] == "steward" and loo["baseline"] == "path" and loo["thr"] == BAR
                and loo["adopt"] is True and type(loo["projects"]) is int and loo["projects"] >= 3
                and type(loo["delta_lb"]) in (float, int) and 0 < loo["delta_lb"] <= 1
                and type(loo["delta"]) in (float, int) and 0 < loo["delta"] <= 1)
    except (KeyError, TypeError):
        return False


def adopt(p, data):
    """T-5126 (T-6684): with --adopt, each intake head whose new exam wins under approved() gets the live decision row that
    answer() reads, citing this run. Returns the names adopted; a head that does not win writes nothing."""
    from sampo import models
    adopted = []
    for name in INTAKE:
        decision = f"model-live: steward-{name}: exam {data.get('run')}"
        if approved(p, name, head.load(p, name), decision, data):
            models._set_state(p, "live", "steward-" + name, f"exam {data['run']}")
            adopted.append(name)
    return adopted


def answer(p, name, prompt, bar):
    from sampo import models
    decision = models.live_decision(p, "steward-" + name)
    if not decision or name not in INTAKE or not math.isfinite(bar) or not 0 <= bar <= 1:
        return None
    model = head.load(p, name)
    if approved(p, name, model, decision, recent(p, "steward_exam").get("data", {})):
        return head.predict(model, prompt, max(bar, BAR))
    return None


def cmd_steward(args):
    from sampo import cli
    if getattr(args, "adopt", False) and not args.shared:
        raise cli.UsageError("--adopt applies only to sampo steward exam --shared")
    p = cli.resolve(args)
    data = examine(p, shared=args.shared)
    adopted = adopt(p, data) if getattr(args, "adopt", False) else None
    lines = [f"Steward exam {data['run']} (no adoption)" if adopted is None else
             f"Steward exam {data['run']} adopted: {', '.join(adopted) or 'none'}"]
    for name, row in data["heads"].items():
        lines.append(f"{name}  " + (f"{row['heldout']:.1%} vs {row['rule']:.1%} ({row['baseline']}, "
                                    f"{row['test']} held out, {row['answered']} answered, {row['p50_ms']:.3f} ms)"
                                    if row["heldout"] is not None else row.get("reason", "no chronological holdout")))
    return cli.out(args, data, "\n".join(lines))


def _number(value, limit=1):
    return value if type(value) in (int, float) and 0 <= value <= limit else None


def status(p):
    """Project-local counts and the latest exam. An absent measurement is never zero."""
    from sampo import models, steward_base
    last = recent(p, "steward_train").get("ts")
    data = recent(p, "steward_exam").get("data", {})
    scores = data.get("heads")
    decisions = dict(models.live_decisions(p))
    heads = {}
    for name in head.HEADS:
        model = head.load(p, name)
        count = sum(model["docs"].values()) if model else 0
        decision = decisions.get("steward-" + name)
        active = approved(p, name, model, decision, data)
        row = scores.get(name) if isinstance(scores, dict) else None
        row = row if isinstance(row, dict) else {}
        basis = row.get("baseline")
        heads[name] = dict(rows=count, mode="live" if active else "shadow", cited=bool(decision),
                           heldout=_number(row.get("heldout")), rule=_number(row.get("rule")),
                           baseline=basis if basis in ("intake rule", "skip lens", "training majority") else None,
                           p50_ms=_number(row.get("p50_ms"), 86400000), test=_number(row.get("test"), labels.MAX_ROWS))
    shared = steward_base.load()
    shared_count = max(shared["trained_on"].get(k, 0) for k in ("type", "tier")) if shared else 0
    source = "local" if any(row["rows"] for row in heads.values()) else "shared" if shared_count else "priors only"
    run = data.get("run")
    return dict(heads=heads, source=source, shared_rows=shared_count, last_train=last if c.parse_ts(last) else None,
                exam=run if isinstance(run, str) and re.fullmatch(r"m[0-9]{8}-[0-9]{9}", run) else None,
                rules={"stall": "event gaps", "dup": "similarity", "gate": "review floor and per-lens checks"})


def cmd_status(args):
    from sampo import cli
    result = status(cli.resolve(args))
    lines = [f"Steward  {result['source']}  last train {result['last_train'] or 'unknown'}  exam {result['exam'] or 'none'}"]
    for name, row in result["heads"].items():
        metric = (f"{row['heldout']:.1%} vs {row['rule']:.1%} ({row['baseline'] or 'baseline'})"
                  if row["heldout"] is not None and row["rule"] is not None else "unscored")
        latency = f"{row['p50_ms']:.3f} ms" if row["p50_ms"] is not None else "untimed"
        mode = row["mode"] + (" (lens decision on file)" if name.startswith("audit-") and row["cited"] else "")
        lines.append(f"{name:<18} {row['rows']:>6} rows  {metric}  {latency}  {mode}")
    lines.extend(f"{name:<18} {rule}" for name, rule in result["rules"].items())
    return cli.out(args, result, "\n".join(lines))
