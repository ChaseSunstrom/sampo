"""Read only completed Sampo tasks and measure CPU intake choices. No weights or requests are saved."""
import collections
import hashlib
import math
from pathlib import Path
import time

from sampo import capclass, core as c, intakehead as model, louhi


def read(tasks):
    rows = []
    for path in sorted(tasks.glob("T-*-*.md")):
        if path.is_symlink() or not path.is_file():
            continue
        brief = c.Brief.parse(path.read_text(), str(path))
        if brief.status == "done" and (raw := louhi._raw(brief)):
            rows.append((brief.id, raw, brief.type, brief.tier))
    return rows


def split(rows, newest=False):
    """Keep Sampo's frozen test IDs. Exclude their normalized duplicates from both development groups."""
    fit, cal, held = [], [], []
    if len({r[0] for r in rows}) != len(rows):
        raise ValueError("duplicate task ID")
    keys = [tuple(model.words(r[1])) for r in rows]
    test = {r[0] for r in rows if louhi.holdout(r[0])}
    if newest:
        order = sorted((r[0] for r in rows), key=lambda tid: int(tid.split("-")[1]), reverse=True)
        test = set(order[:len(test)])
    excluded = {key for key, r in zip(keys, rows) if r[0] in test}
    for key, row in zip(keys, rows):
        if row[0] in test:
            held.append(row)
        elif key and key not in excluded:
            bucket = int(hashlib.sha256(" ".join(key).encode()).hexdigest()[:8], 16) % 5
            (fit if bucket else cal).append((model.features(key), *row[2:]))
    return fit, cal, held


def measure(rows, newest=False):
    start = time.perf_counter()
    fit, cal, held = split(rows, newest)
    if not held:
        raise ValueError("no test cases")
    heads = model.train(fit, cal)
    train_s = time.perf_counter() - start
    tm, both = [], collections.Counter()
    scores = {k: collections.Counter() for k in model.HEADS}
    majority = [collections.Counter(r[i] for r in fit).most_common(1)[0][0] for i in (1, 2)]
    for _, text, kind, tier in held:
        start = time.perf_counter()
        result = model.predict(heads, text)
        tm.append((time.perf_counter()-start)*1000)
        default = capclass.TYPE_RULE
        base = [default, c.guess_tier(default, text)]
        selected = result.get("type", {}).get("choice") or default
        chosen = [selected, result.get("tier", {}).get("choice") or c.guess_tier(selected, text)]
        truth = [kind, tier]
        both["rules"] += base == truth
        both["majority"] += majority == truth
        both["unconditional"] += [result.get(k, {}).get("top") for k in model.HEADS] == truth
        mix = [result.get(k, {}).get("choice") or majority[i] for i, k in enumerate(model.HEADS)]
        both["majority_fallback"] += mix == truth
        both["assisted"] += chosen == truth
        both["gains"] += chosen == truth and base != truth
        both["losses"] += chosen != truth and base == truth
        if all(result.get(k, {}).get("choice") for k in model.HEADS):
            both["all_confident"] += 1
            both["both_correct_confident"] += chosen == truth
        for i, name in enumerate(model.HEADS):
            tally = scores[name]
            pred = result.get(name, {})
            tally["majority"] += majority[i] == truth[i]
            tally["majority_fallback"] += mix[i] == truth[i]
            tally["rules"] += base[i] == truth[i]
            tally["assisted"] += chosen[i] == truth[i]
            tally["gains"] += chosen[i] == truth[i] and base[i] != truth[i]
            tally["losses"] += chosen[i] != truth[i] and base[i] == truth[i]
            if pred:
                hit = pred["top"] == truth[i]
                tally["scored"] += 1
                tally["top"] += hit
                tally["squared_error"] += (pred["probability"] - hit)**2
                if pred["choice"]:
                    tally["confident_vs_majority_gains"] += hit and majority[i] != truth[i]
                    tally["confident_vs_majority_losses"] += not hit and majority[i] == truth[i]
                    tally["confident"] += 1
                    tally["correct_confident"] += hit
    tm.sort()
    for name, tally in scores.items():
        if tally["scored"]:
            tally["confidence_brier"] = round(tally.pop("squared_error")/tally["scored"], 5)
            tally["temperature"] = heads[name]["temp"]
    return dict(split="highest IDs" if newest else "ID hash", total=len(rows), fit=len(fit), calibration=len(cal), test=len(held), threshold=capclass.BAR,
                excluded=len(rows)-len(fit)-len(cal)-len(held), training_s=round(train_s, 3), heads=scores,
                joint=both, predict_ms={p: round(tm[math.ceil(len(tm)*p/100)-1], 4) for p in (50, 95, 99)})


def report(p, args):
    """A local diagnostic, separate from the promotion table and network-backed contestants."""
    from sampo import cli
    rows = read(Path(p.dir) / "tasks")
    results = [measure(rows), measure(rows, newest=True)]
    lines = ["CPU intake, both labels correct with abstentions falling back to rules"]
    for r in results:
        joint = r["joint"]
        lines.append(f"{r['split']}, {r['test']} held out, rules {joint['rules']}, majority {joint['majority']}, "
                     f"assisted {joint['assisted']}, {joint['gains']} gained, {joint['losses']} lost, "
                     f"p95 {r['predict_ms'][95]} ms")
    return cli.out(args, {"cpu_intake": results}, "\n".join(lines))
