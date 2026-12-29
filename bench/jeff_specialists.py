"""Train and compare isolated Jeff task-type and size adapters. See docs/hands.md.

Use PYTHONPATH=plugin/lib. No model is registered, promoted or started as a service.
"""
import argparse
from collections import Counter, defaultdict
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

from sampo import capclass, core, jeffexport as jeff, lake, models

HEADS = ("type", "tier")
FOLDS = ("train", "dev", "temperature", "project")
TESTS = ("prior", "project", "recent")
RECIPE = ["--lora-rank", "16", "--lr", "0.0001", "--batch-size", "8", "--effective-batch-size", "16",
          "--epochs", "3", "--eval-every", "15", "--cpu-threads", "4", "--token-budget", "5400"]


def population():
    for row in lake.collect()[0]:
        if row.get("canary") or row["prov"].get("kind") != "real" or not row["prov"].get("day"):
            continue
        for use, state, label in jeff._rows_of(row):
            if use in ("intake-type", "intake-tier"):
                yield jeff._example(use, row, state, label)


def normalized(row):
    return re.sub(r"\bt-\d+\b", "t-#", " ".join(row["state"].lower().split()))


def split(rows, plan):
    """Deduplicate by the stripped request. Reserve replay examples before assigning any training data."""
    cutoff = dt.date.fromisoformat(plan["recent_from"])
    which = {}
    for fold in FOLDS:
        projects = plan.get(fold)
        if not isinstance(projects, list) or not projects:
            raise ValueError(f"{fold} needs a list of project IDs")
        for family in projects:
            if family in which:
                raise ValueError("each project must appear in exactly one group")
            which[family] = fold
    unknown = set(which) - {r["family"] for r in rows}
    if unknown:
        raise ValueError("project missing from the eligible data")
    prior_ids = plan.get("prior", [])
    by_id = {r["id"]: r for r in rows}
    if len(by_id) != len(rows) or len(set(prior_ids)) != len(prior_ids) or set(prior_ids) - by_id.keys():
        raise ValueError("duplicate or missing example IDs")
    prior = [by_id[i] for i in prior_ids]
    if any(r["family"] not in which for r in prior):
        raise ValueError("replay project outside the plan")
    reserved = {normalized(r) for r in prior}
    groups = defaultdict(list)
    for row in rows:
        group = which.get(row["family"])
        if group is None or normalized(row) in reserved:
            continue
        if group == "train" and dt.date.fromisoformat(row["source"]["day"]) >= cutoff:
            group = "recent"
        groups[group].append(row)
    groups["prior"] = prior
    result = {}
    for head in HEADS:
        seen = set()
        folds = {}
        for group in (*TESTS, "temperature", "dev", "train"):
            out = []
            for row in groups[group]:
                if row["suite"] != f"sampo-intake-{head}":
                    continue
                k = normalized(row)
                if not k or k in seen:
                    continue
                if row["label"] not in row["question"]["criteria"]:
                    raise ValueError("label outside the available choices")
                out.append(row)
                seen.add(k)
            if not out and group != "prior":
                raise ValueError(f"no {head} examples for {group}")
            folds[group] = out
        result[head] = folds
    return result


def encode(rows):
    return "".join(json.dumps(r) + "\n" for r in rows).encode()


def digest(data):
    return hashlib.sha256(data).hexdigest()


def manifest(folds):
    return {h: {name: {"count": len(v), "sha256": digest(encode(v)), "labels": dict(Counter(r["label"] for r in v))}
                for name, v in groups.items()} for h, groups in folds.items()}


def prepare(work, folds):
    for head, groups in folds.items():
        where = work / head
        where.mkdir()
        for group, rows in groups.items():
            (where / f"{group}.jsonl").write_bytes(encode(rows))
        (where / "eval.jsonl").write_bytes(b"".join(encode(groups[k]) for k in TESTS))


def environment(work):
    scratch = work / "scratch"
    scratch.mkdir(exist_ok=True)
    env = dict(PATH="/usr/bin:/bin", HOME=str(scratch), TMPDIR=str(work), HF_HUB_OFFLINE="1",
               TRANSFORMERS_OFFLINE="1", HF_HUB_DISABLE_TELEMETRY="1", PYTHONDONTWRITEBYTECODE="1",
               OMP_NUM_THREADS="4", MKL_NUM_THREADS="4")
    # The offline environment must preserve an operator's device limits, including an empty CUDA mask.
    for name in ("JEFF_DEVICE", "CUDA_VISIBLE_DEVICES"):
        if name in os.environ:
            env[name] = os.environ[name]
    if env.get("JEFF_DEVICE") == "cpu":
        env["CUDA_VISIBLE_DEVICES"] = ""
    return env


def train(home, work, head):
    """Use only the local frozen base. Fail before touching a served adapter."""
    if why := jeff.busy_gpu(("nvidia-smi",)):
        raise RuntimeError(why)
    where = work / head
    base = home / jeff.BASE
    argv = [home / ".venv/bin/jeff-train", "--train", where / "train.jsonl", "--development", where / "dev.jsonl",
            "--temperature", where / "temperature.jsonl", "--run", where / "run", "--output", where / "out",
            "--initial-checkpoint", base, *RECIPE, *jeff._identity(str(home))]
    env = dict(environment(work), JEFF_EVENTS=str(where / "events.jsonl"))
    subprocess.run(argv, cwd=home, env=env, check=True)


def verify_training(work, head, config):
    directory = work / head
    summary = json.loads((directory / "run/summary.json").read_text())
    if (not summary["complete"] or summary["best_step"] != config["step"]
            or summary["selected_temperature"] != config["temperature"]):
        raise ValueError("incomplete run or wrong checkpoint selection")
    for key, fold in (("train", "train"), ("development", "dev"), ("temperature", "temperature")):
        expected = digest((directory / f"{fold}.jsonl").read_bytes())
        if summary["data_sha256"][key] != expected:
            raise ValueError(f"training input mismatch for {key}")
    return {k: summary[k] for k in ("steps", "planned_steps", "examples_seen", "elapsed_seconds")}


def publish_candidate(work, output, head):
    """Copy only the dev-selected weights and loading metadata into a fresh offline directory."""
    folder = work / head / "out"
    pick = (folder / "selected").resolve(strict=True)
    if pick.parent != folder.resolve() or not re.fullmatch(r"step-\d+", pick.name):
        raise ValueError("expected a selected checkpoint inside this run")
    config = json.loads((pick / "decision_config.json").read_text())
    if config["step"] != int(pick.name[5:]):
        raise ValueError("selected step disagrees with the saved weights")
    verify_training(work, head, config)
    dest = output / ("sampo-intake-" + head)
    dest.mkdir()
    for name in ("decision_config.json", "adapter_config.json", "adapter_model.safetensors", "readout.safetensors"):
        path = pick / name
        if path.is_symlink() or not path.is_file() or not path.stat().st_size:
            raise ValueError(f"missing or invalid {name}")
        shutil.copyfile(path, dest / name)
    return dest


# Transformers can pick an installed Flash Linear Attention kernel even without a GPU.
# Hide only that optional accelerator in the CPU evaluator child so it selects the reference PyTorch path.
_CPU_EVALUATOR = """import sys
sys.modules["fla"] = None
from jeff.evaluate import main
sys.exit(main())
"""


def evaluate(home, work, checkpoint, data, name):
    output = work / (name + ".json")
    env = environment(work)
    argv = [home / ".venv/bin/jeff-evaluate"]
    if env.get("JEFF_DEVICE") == "cpu":
        env["USE_HUB_KERNELS"] = "NO"
        argv = [home / ".venv/bin/python", "-I", "-c", _CPU_EVALUATOR]
    argv.extend(["--local", "--checkpoint", checkpoint, "--data", data, "--batch-size", "8", "--output", output])
    subprocess.run(argv, cwd=home, env=env, check=True, stdout=subprocess.DEVNULL)
    if json.loads(output.read_text())["dataset_sha256"] != digest(data.read_bytes()):
        raise ValueError("Jeff evaluated a different dataset")
    return output.with_suffix(".predictions.jsonl")


def predictions(path, expected):
    results = {}
    with path.open() as lines:
        for line in lines:
            row = json.loads(line)
            uid = row["id"]
            if uid in results:
                raise ValueError("duplicate prediction")
            results[uid] = row
    if len(results) != len(expected) or set(results) != {r["id"] for r in expected}:
        raise ValueError("missing or unexpected prediction")
    for r in expected:
        p = results[r["id"]]
        if (p["label"] != r["label"] or p["suite"] != r["suite"] or p["family"] != r["family"]
                or p["prediction"] not in r["question"]["criteria"]
                or type(p["confidence"]) not in (int, float) or not 0 <= p["confidence"] <= 1):
            raise ValueError("prediction does not match example")
    return results


def measures(rows, head, original, candidate):
    by_label = defaultdict(Counter)
    totals = Counter(dict.fromkeys(("n", "rule", "old", "candidate", "wins", "losses", "confident",
                                   "confident_correct", "with_fallback"), 0))
    for row in rows:
        uid = row["id"]
        pred = candidate[uid]["prediction"]
        label = row["label"]
        rule = capclass.TYPE_RULE if head == "type" else core.guess_tier(capclass.TYPE_RULE, row["state"])
        old = original[uid]["prediction"] == label
        hit = pred == label
        confident = candidate[uid]["confidence"] >= capclass.BAR
        totals.update(n=1, rule=int(rule == label), old=int(old), candidate=int(hit),
                      wins=int(hit and not old), losses=int(old and not hit),
                      confident=int(confident), confident_correct=int(confident and hit),
                      with_fallback=int(hit if confident else rule == label))
        by_label[label].update(n=1, correct=int(hit), old=int(old))
    return {**totals, "labels": dict(by_label)}


def compare(groups, head, original, candidate):
    result = {}
    for group in TESTS:
        if not groups[group]:
            continue
        rows = groups[group]
        result[group] = measures(rows, head, original, candidate)
        if group == "project":
            result[group]["projects"] = {
                p: measures([r for r in rows if r["family"] == p], head, original, candidate)
                for p in sorted({r["family"] for r in rows})}
    return result


def read_examples(path):
    with path.open() as stream:
        return [json.loads(line) for line in stream]


def score_head(home, work, output, groups, head, old):
    dest = publish_candidate(work, output, head)
    cfg = json.loads((dest / "decision_config.json").read_text())
    data = work / head / "eval.jsonl"
    examples = [r for k in TESTS for r in groups[k]]
    if data.read_bytes() != encode(examples):
        raise ValueError("evaluation inputs changed after splitting")
    path = evaluate(home, work, dest, data, head + "-candidate")
    pred = predictions(path, examples)
    scores = compare(groups, head, old, pred)
    print(head, "selected step", cfg["step"], flush=True)
    for name, score in scores.items():
        print(name, "correct", score["candidate"], "of", score["n"], "old", score["old"], "rules", score["rule"])
    return dict(step=cfg["step"], temperature=cfg["temperature"], scores=scores,
                training=verify_training(work, head, cfg), files={p.name: digest(p.read_bytes()) for p in dest.iterdir()})


def intake_state(text, chosen=None, *, request_only=False):
    """Match capclass.classify for a plain, untagged capture with a systemone backend."""
    body = core.fit(core.redact(core.plain(text.strip())), capclass.TEXT)
    if request_only:
        return body
    if chosen is None:
        return f"What kind of work is this request? Request: {body!r}"
    return f"How big is this {chosen} request? Request: {body!r}"


def replay(home, work, paths, folds, name, *, request_only=False):
    """Simulate the two decisions in order, including the confidence fallback. No task or route changes."""
    def ask(head, inputs):
        data = work / f"{name}-{head}.jsonl"
        data.write_bytes(encode(inputs))
        path = evaluate(home, work, paths[head], data, f"{name}-{head}")
        return predictions(path, inputs)

    def state(text, chosen=None):
        return intake_state(text, chosen, request_only=request_only)

    typed = [r for k in TESTS for r in folds["type"][k]]
    sized = [r for k in TESTS for r in folds["tier"][k]]
    # A size-only example still needs an upstream type. Its placeholder target is never scored.
    type_question = jeff._choice("intake-type")
    first = [dict(r, state=state(r["state"])) for r in typed]
    # A shared task must use one type decision. Repeating it in another batch can shift
    # borderline scores across the threshold even if the winning label stays the same.
    def task(row):
        return row["family"], row["id"].split(":", 1)[1]

    labeled = {task(r): r for r in typed}
    upstream_ids = {}
    for r in sized:
        shared = labeled.get(task(r))
        if shared:
            if shared["state"] != r["state"]:
                raise ValueError("conflicting requests for the same task")
            upstream_ids[r["id"]] = shared["id"]
        else:
            uid = "upstream-" + r["id"]
            first.append(dict(r, id=uid, state=state(r["state"]), suite="sampo-intake-type",
                              question=type_question, label=capclass.TYPE_RULE, target=capclass.TYPE_RULE))
            upstream_ids[r["id"]] = uid
    type_preds = ask("type", first)

    def chosen(uid):
        pred = type_preds[uid]
        return pred["prediction"] if pred["confidence"] >= capclass.BAR else capclass.TYPE_RULE

    upstream = {uid: chosen(first_id) for uid, first_id in upstream_ids.items()}
    second = [dict(r, state=state(r["state"], upstream[r["id"]])) for r in sized]
    tier_preds = ask("tier", second)
    scores = {}
    for head, preds in (("type", type_preds), ("tier", tier_preds)):
        scores[head] = {}
        for k in TESTS:
            counts = Counter(dict.fromkeys(("n", "raw", "cleared", "correct_cleared", "baseline", "fallback", "routed"), 0))
            for r in folds[head][k]:
                pred = preds[r["id"]]
                fallback = core.guess_tier(upstream[r["id"]], r["state"]) if head == "tier" else capclass.TYPE_RULE
                baseline = core.guess_tier(capclass.TYPE_RULE, r["state"]) if head == "tier" else capclass.TYPE_RULE
                ok = pred["prediction"] == r["label"]
                cleared = pred["confidence"] >= capclass.BAR
                counts.update(n=1, raw=int(ok), cleared=int(cleared), correct_cleared=int(cleared and ok),
                              baseline=int(baseline == r["label"]), fallback=int(fallback == r["label"]),
                              routed=int(ok if cleared else fallback == r["label"]))
            scores[head][k] = dict(counts)
    joint = Counter(n=0, baseline=0, routed=0)
    for r in sized:
        if (shared := labeled.get(task(r))) is None:
            continue
        kind = upstream[r["id"]]
        pred = tier_preds[r["id"]]
        size = pred["prediction"] if pred["confidence"] >= capclass.BAR else core.guess_tier(kind, r["state"])
        rule = core.guess_tier(capclass.TYPE_RULE, r["state"])
        joint.update(n=1, baseline=int(shared["label"] == capclass.TYPE_RULE and rule == r["label"]),
                     routed=int(shared["label"] == kind and size == r["label"]))
    scores["joint"] = dict(joint)
    return scores


def run(home, work, output, plan):
    folds = split(list(population()), plan)
    prepare(work, folds)
    all_tests = [r for head in HEADS for group in TESTS for r in folds[head][group]]
    both = work / "both.jsonl"
    both.write_bytes(encode(all_tests))
    reference = home / "adapters" / jeff.NAME
    old = predictions(evaluate(home, work, reference, both, "old"), all_tests)
    report = dict(recipe=RECIPE, base=jeff.BASE, folds=manifest(folds), plan=plan,
                  reference=jeff.NAME, confidence_bar=capclass.BAR, candidates={})
    for head in HEADS:
        train(home, work, head)
        report["candidates"][head] = score_head(home, work, output, folds[head], head, old)
    installed = {h: reference for h in HEADS}
    specialists = {h: output / ("sampo-intake-" + h) for h in HEADS}
    report["replay"] = {
        "old": replay(home, work, installed, folds, "replay-old"),
        "specialists": replay(home, work, specialists, folds, "replay-new"),
        "old_request_only": replay(home, work, installed, folds, "replay-plain-old", request_only=True),
        "request_only": replay(home, work, specialists, folds, "replay-plain", request_only=True),
    }
    (output / "report.json").write_text(json.dumps(report, indent=2) + "\n")


def probe(home, work, bundle, request, *, request_only=False):
    """Ask both offline adapters. Dummy targets only satisfy Jeff's evaluation input schema."""
    text = lake.clean(jeff.untagged(request))
    if not text:
        raise ValueError("empty request")
    results = {}
    chosen = None
    for head in HEADS:
        use = f"intake-{head}"
        state = intake_state(text, chosen, request_only=request_only)
        labels = jeff._choice(use)["criteria"]
        example = jeff._example(use, {"prov": {"task": "probe", "project": "offline"}}, state, next(iter(labels)))
        data = work / (head + ".jsonl")
        data.write_bytes(encode([example]))
        path = evaluate(home, work, bundle / ("sampo-intake-" + head), data, head)
        row = predictions(path, [example])[example["id"]]
        cleared = row["confidence"] >= capclass.BAR
        fallback = capclass.TYPE_RULE if head == "type" else core.guess_tier(chosen, text)
        results[head] = dict(label=row["prediction"], confidence=row["confidence"], clears_bar=cleared,
                             with_fallback=row["prediction"] if cleared else fallback)
        chosen = results[head]["with_fallback"]
    return results


def parse_date(value):
    when = dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
    if when.tzinfo is None:
        raise ValueError("a timezone is required")
    return when.astimezone(dt.timezone.utc)


def after_freeze(rows, created, cutoff):
    """Exclude exact and normalized repeats from before the cutoff, including uncertain dates."""
    old, fresh = set(), []
    for row in rows:
        key = normalized(row)
        timestamp = created.get((row["family"], row["id"].split(":", 1)[1]))
        if timestamp is None or timestamp <= cutoff:
            old.add(key)
        elif key and row["suite"] == "sampo-intake-type":
            fresh.append(row)
    kept = []
    for row in fresh:
        key = normalized(row)
        if key not in old:
            kept.append(row)
            old.add(key)
    return kept


def future_examples(cutoff):
    # Lake exports retain only a day. Look up the exact timestamp for matching eligible projects.
    rows = list(population())
    projects = {r["family"] for r in rows if r["suite"] == "sampo-intake-type"}
    dates = {}
    for project, _ in core.all_projects():
        family = lake._h(os.path.realpath(project.root))
        if family not in projects:
            continue
        for brief in core.load_briefs(project, include_archive=True):
            try:
                stamp = parse_date(str(brief.meta.get("created") or ""))
            except ValueError:
                continue
            dates[family, lake._h(family + brief.id)] = stamp
    return after_freeze(rows, dates, cutoff)


def intake_examples(cutoff):
    """Separate prospective check. A raw type tag is observable even before the task closes.

    Never add open work to the training lake. Check project consent before reading briefs and
    exclude prior requests even if the prior copy was untagged or the timestamp is missing.
    """
    import getpass

    projects = [(p, os.path.realpath(p.root)) for p, _ in core.all_projects()]
    denied, names = set(), {getpass.getuser(), os.path.basename(os.path.expanduser("~"))}
    for project, root in projects:
        try:
            meta = core.read_meta(project)
            if meta.get("lake_optout") or meta.get("sensitive") or core.detect_sensitive(root):
                denied.add(root)
        except (core.CorruptState, OSError):
            denied.add(root)
        names.update({project.slug, os.path.basename(root)} - {"foreman", "sampo"})
    names.update(lake.identity_names(root for _, root in projects))
    names.discard("")
    mods = lake._modules()
    prior, fresh = set(), []
    seen = set()
    for project, root in projects:
        if root in denied or lake.kind_of(root) != "real":
            continue
        family = lake._h(root)
        for brief in core.load_briefs(project, include_archive=True):
            raw = lake._request(brief)
            text = lake.clean(raw, {root, project.root}, names, mods)
            body = intake_state(jeff.untagged(text), request_only=True)
            key = normalized({"state": body})
            if not key:
                continue
            try:
                when = parse_date(str(brief.meta.get("created") or ""))
            except ValueError:
                when = None
            if when is None or when <= cutoff:
                prior.add(key)
                continue
            if not jeff.TAG.match(raw):
                continue
            row = {"prov": dict(project=family, task=lake._h(family + brief.id), day=when.date().isoformat()),
                   "fields": {"request": {"text": text}}}
            for use, state, label in jeff._rows_of(row):
                if use == "intake-type":
                    fresh.append((when, key, jeff._example(use, row, state, label)))
    result = []
    for _, key, example in sorted(fresh, key=lambda x: (x[0], x[2]["id"])):
        if key not in prior and example["id"] not in seen:
            result.append(example)
            prior.add(key)
            seen.add(example["id"])
    return result


def confirm(home, work, bundle, cutoff, *, at_intake=False):
    """Compare both type adapters using only new labels. No threshold tuning or size inference."""
    rows = intake_examples(cutoff) if at_intake else future_examples(cutoff)
    report = dict(after=cutoff.isoformat(), n=len(rows), confidence_bar=capclass.BAR,
                  example_sha256=digest(encode(rows)), status="empty" if not rows else "scored")
    if at_intake:
        report["cohort"] = "intake_including_open"
    if not rows:
        return report
    candidate = bundle / "sampo-intake-type"
    files = json.loads((bundle / "report.json").read_text())["candidates"]["type"]["files"]
    for filename in ("adapter_model.safetensors", "readout.safetensors", "adapter_config.json", "decision_config.json"):
        if digest((candidate / filename).read_bytes()) != files[filename]:
            raise ValueError("candidate changed since evaluation")
    for name in ("intake", "request_only"):
        tests = [dict(r, state=intake_state(r["state"], request_only=name == "request_only")) for r in rows]
        data = work / f"{name}.jsonl"
        data.write_bytes(encode(tests))
        original = home / "adapters" / jeff.NAME
        old = predictions(evaluate(home, work, original, data, name + "-old"), tests)
        new = predictions(evaluate(home, work, candidate, data, name + "-new"), tests)
        report[name] = dict(installed=measures(rows, "type", old, old), specialist=measures(rows, "type", old, new))
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_mutually_exclusive_group(required=True)
    actions.add_argument("--inventory", action="store_true", help="List eligible project hashes and counts only")
    actions.add_argument("--plan", type=Path, help="JSON grouping distinct project hashes for both training runs")
    actions.add_argument("--probe", type=Path, help="Read one untagged request on stdin and try this offline bundle")
    actions.add_argument("--confirm", type=Path, help="Test a frozen bundle on newer tagged tasks")
    parser.add_argument("--at-intake", action="store_true", help="Separately test new explicit labels including open tasks")
    parser.add_argument("--after", type=parse_date, help="Exclusive creation time for --confirm, with time zone")
    parser.add_argument("--request-only", action="store_true", help="Probe with just the clipped request as state")
    parser.add_argument("--output", type=Path, help="New private output directory for candidates and aggregate scores")
    parser.add_argument("--allow-local-eval", action="store_true", help="Permit this offline run when local models are off")
    args = parser.parse_args()
    if args.at_intake and not args.confirm:
        parser.error("--at-intake requires --confirm and --after")
    if bool(args.confirm) != bool(args.after):
        parser.error("--confirm and --after must be supplied together")
    if args.request_only and not args.probe:
        parser.error("--request-only requires --probe")
    if args.output and not args.plan:
        parser.error("--output requires --plan")
    if args.inventory:
        counts = defaultdict(Counter)
        for r in population():
            counts[r["family"]][r["suite"]] += 1
        print(json.dumps(counts, indent=2))
        return
    if models.local_off() and not args.allow_local_eval:
        parser.error("local models are off. An isolated run requires explicit --allow-local-eval consent.")
    home = Path(jeff.jeff_home()).resolve()
    os.umask(0o077)
    with tempfile.TemporaryDirectory(prefix="sampo-intake-") as folder:
        work = Path(folder)
        if args.confirm:
            print(json.dumps(confirm(home, work, args.confirm.resolve(), args.after, at_intake=args.at_intake), indent=2))
            return
        if args.probe:
            import sys
            result = probe(home, work, args.probe.resolve(), sys.stdin.read(), request_only=args.request_only)
            print(json.dumps(result, indent=2))
            return
        if not args.output:
            parser.error("training requires --output")
        output = args.output.resolve()
        if output.is_relative_to((home / "adapters").resolve()):
            parser.error("choose a private directory outside the served adapter folder")
        plan = json.loads(args.plan.read_text())
        output.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=output.parent) as staging:
            if output.exists():
                parser.error("use a fresh output directory")
            run(home, work, Path(staging), plan)
            if output.exists():
                raise FileExistsError(output)
            Path(staging).rename(output)


if __name__ == "__main__":
    main()
