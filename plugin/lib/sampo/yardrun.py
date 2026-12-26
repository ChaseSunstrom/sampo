"""T-5205: pin cached benchmark IDs, run one explicitly selected arm, pair only its own returned results."""
import hashlib
import json
import os
import re
import subprocess
import uuid

from sampo import bench_swe, benchtb, budget, core as c, long, models, yardstick

SUITES = ("swe", "tbench", "replay")
MAX_IDS = 30
ARMS = ("local", "claude")


class _Unavailable(ValueError):
    """A bounded diagnostic suitable for the run record."""


def _problem(error):
    if isinstance(error, _Unavailable):
        return str(error)
    if isinstance(error, budget.BudgetError):
        return "budget refused the benchmark"
    if isinstance(error, models.ModelError):
        return "model profile or key unavailable"
    if isinstance(error, (bench_swe.Stop, benchtb.Stop)):
        for cause in ("docker", "disk", "space", "dataset"):
            if cause in str(error).lower():
                return f"{cause} unavailable"
        return "benchmark runner stopped"
    return f"runner unavailable ({type(error).__name__})"


def _path(name):
    return os.path.join(c.state_dir(), "bench", name)


def _catalog(suite):
    """Pin is offline. Neither a missing cache nor a malformed one should trigger a download."""
    if suite == "swe":
        rows = yardstick._read_json(bench_swe.cache_path())
        if isinstance(rows, list) and rows:
            return None, rows
    else:
        for url in benchtb.REPOS:
            root = os.path.join(benchtb.cache_dir(), os.path.basename(url)[:-4])
            folder = os.path.join(root, "tasks") if os.path.isdir(os.path.join(root, "tasks")) else root
            if os.path.isdir(folder) and (rows := benchtb.load_tasks(folder)):
                return folder, rows
    raise _Unavailable(f"no cached {suite} dataset")


def _ids(values):
    if (not isinstance(values, list) or len(values) > MAX_IDS
            or not all(isinstance(i, str) and re.fullmatch(r"[\w-][\w.+-]{0,199}", i) for i in values)
            or len(set(values)) != len(values)):
        raise _Unavailable("invalid or duplicate benchmark ids")
    return values


def _goals(p, replay):
    meta = long._load(p, replay)
    if not meta.get("src") or os.path.realpath(meta["src"]) != os.path.realpath(p.root):
        raise _Unavailable("the long exam must come from this project")
    ids = _ids([s["id"] for s in meta["scenarios"]])
    if not ids:
        raise _Unavailable("no goals in replay")
    keys = [long._key(p, replay, sid) for sid in ids]
    return ids, hashlib.sha256(json.dumps(keys, sort_keys=True).encode()).hexdigest()


def pin(p, swe=0, tbench=0, replay=None):
    """One current set. A failed pin preserves the previous one. Identical repins start independent comparisons."""
    data = dict(project=p.slug, at=c.now(), key=uuid.uuid4().hex, swe=[], tbench=[], replay=replay, goals=[])
    for suite, n in (("swe", swe), ("tbench", tbench)):
        if type(n) is not int or not 0 <= n <= MAX_IDS:
            raise _Unavailable(f"{suite} count must be 0 through {MAX_IDS}")
        if n:
            _, rows = _catalog(suite)
            if suite == "swe":
                data[suite] = _ids([r["instance_id"] for r in bench_swe.pick(rows, n)])
            else:
                data[suite] = _ids([r["id"] for r in benchtb.pick(rows, n=n)])
            if len(data[suite]) != n:
                raise _Unavailable(f"not enough cached {suite} tasks")
    if replay:
        data["goals"], data["digest"] = _goals(p, replay)
    if not any(data[s] for s in SUITES):
        raise _Unavailable("pin needs --swe N, --tbench N or --replay RUN")
    with c.lock(_path("yardstick-lock"), timeout=0):
        c.write_atomic(_path("yardstick-set.json"), json.dumps(data), mode=0o600)
    return data


def _profile(p, arm, model, count):
    profile = models.resolve(model, purpose="code")
    name = profile.get("name")
    if not isinstance(name, str) or not name or (model and name != model) or profile.get(models.CLI_FALLBACK):
        raise _Unavailable("profile mismatch or automatic escalation enabled")
    if any("haiku" in str(x).lower() for x in (name, profile.get("model"))):
        raise _Unavailable("Haiku is only a smoke test")
    if arm == "local":
        if not models.purpose_pool({name: profile}) or models.is_claude(profile):
            raise _Unavailable("local requires an unpriced loopback code profile without a key")
    else:
        if c.read_meta(p).get("sensitive") or profile.get("kind") != "anthropic" or models.profile_local(profile):
            raise _Unavailable("Claude requires an eligible Anthropic profile and a non-sensitive project")
        models.claude_gate(p, "bench yardstick", profile=profile)
        if not models._key(profile):
            raise _Unavailable("Claude API key unavailable")
        if budget.usage_high(p):
            raise _Unavailable("high usage")
        budget.check("bench", budget.estimate("bench", count, 0.5), "pin fewer tasks")
    return profile


def _suite(p, data, suite, arm, profile, tag, final):
    """Use runner returns directly. A later unrelated run, including one for the same ID, cannot alter the pair."""
    name = profile["name"]
    if suite == "replay":
        agent = "smith" if arm == "local" else "foreman"
        if agent == "foreman" and not final:
            raise _Unavailable("Claude session replay requires --final")
        run = data["replay"]
        ids, digest = _goals(p, run)
        if ids != data["goals"] or digest != data["digest"]:
            raise _Unavailable("pinned replay changed")
        stamp = name if agent == "smith" else profile.get("model")
        if agent == "foreman" and (not stamp or yardstick.arm_of(stamp) != "claude"):
            raise _Unavailable("Claude replay requires an explicit Claude model")
        with long.replica(p, run, ids) as private:
            long.run(private, run, agent, model=stamp, limit=len(ids), jobs=1)
            result = long.grade(private, run, agent)
        if result.get("model") != stamp or result.get("agent") != agent or result.get("run") != run:
            raise _Unavailable("unexpected replay identity")
        tiers = {}
        for goal in result["goals"]:
            sid = goal["id"]
            if sid in ids and not goal.get("error"):
                yield sid, yardstick._replay_tier(c.state_dir(), p.slug, sid, tiers), goal["true_done"]
        return
    ids = data[suite]
    folder, tasks = _catalog(suite)
    key = "instance_id" if suite == "swe" else "id"
    chosen = [r for r in tasks if r[key] in ids]
    if sorted(r[key] for r in chosen) != sorted(ids):
        raise _Unavailable("cached catalog lost pinned ids")
    if suite == "swe":
        result = bench_swe.run(model=name, n=len(ids), rows=chosen, ids=ids,
                               out_dir=os.path.join(c.state_dir(), "bench-swe", tag), harnesses=("sampo",))
        if result.get("model") != name:
            raise _Unavailable("unexpected SWE model")
        for item in result["results"]:
            if item.get("model") == name and item.get("harness") == "sampo" and not yardstick._swe_infra(item):
                yield item[key], item["repo"], item["resolved"]
    else:
        result = benchtb.run_bench(name, folder, _path(os.path.join("tbench", tag)), n=len(ids),
                                   only=ids, harnesses=("sampo",))
        if result.get("model") != name:
            raise _Unavailable("unexpected Terminal-Bench model")
        for item in result["tasks"]:
            if item.get("harness") == "sampo" and item.get("ended") not in yardstick.INFRA_TBENCH:
                yield item[key], item["category"], item["passed"]


def _usable_peer(row, data):
    """Only complete grades from the pinned set. Missing cases can be paired on a later run."""
    if not all(isinstance(row.get(key), str) and row[key].strip() for key in ("at", "model", "run")):
        return False
    if not isinstance(row.get("results"), dict):
        return False
    for suite, items in row["results"].items():
        if suite not in SUITES or not isinstance(items, dict):
            return False
        ids = data.get("goals" if suite == "replay" else suite)
        if not isinstance(ids, list) or any(sid not in ids for sid in items):
            return False
        for item in items.values():
            if (not isinstance(item, dict) or type(item.get("passed")) is not bool
                    or not isinstance(item.get("kind"), str)):
                return False
    return True


def _compare(p, data, current):
    path = _path("yardstick-runs.jsonl")
    c.append_line(path, json.dumps(current), nofollow=True)
    latest = {current["arm"]: current}
    for row in reversed(c.tail_jsonl(path, 256)):
        if (isinstance(row, dict) and row.get("set") == data["key"] and row.get("project") == p.slug
                and row.get("arm") in ARMS and row["arm"] != current["arm"]):
            # The newest attempt owns this slot even when a budget stop prevented grading.
            # An older success would turn an unavailable comparison into fresh evidence.
            if _usable_peer(row, data):
                latest[row["arm"]] = row
            break
    rows, names = [], {}
    for arm, row in latest.items():
        names[arm] = row["model"]
        for suite, items in row["results"].items():
            ids = data["goals" if suite == "replay" else suite]
            for sid, item in items.items():
                if sid in ids and type(item["passed"]) is bool:
                    rows.append(yardstick._row(suite, row["run"], p.slug, sid, item["kind"], row["model"],
                                               "sampo", item["passed"], row["at"], {}, arm=arm))
    scores = yardstick.gap(rows, "sampo")
    if len(names) == 2:
        yardstick.record(p, scores, "sampo", pin=data["key"], arms=names)
    return dict(current, gap=scores, models=names)


def run(p, arm, model=None, suites=SUITES, *, final=False):
    from sampo import cli
    if arm not in ARMS or not suites or any(s not in SUITES for s in suites):
        raise _Unavailable("choose local or claude and a non-empty selection of swe,tbench,replay")
    c.refuse_if_paused(p)
    with c.lock(_path("yardstick-lock"), timeout=0):
        data = yardstick._read_json(_path("yardstick-set.json"))
        if not isinstance(data, dict) or data.get("project") != p.slug or not data.get("key"):
            raise _Unavailable("pin a set for this project first")
        requested = {s: _ids(data.get("goals" if s == "replay" else s)) for s in dict.fromkeys(suites)}
        tag = "yard-" + uuid.uuid4().hex
        record = dict(project=p.slug, set=data["key"], run=tag, arm=arm, model=None, results={}, skipped={})
        try:
            profile = _profile(p, arm, model, sum(map(len, requested.values())))
        except (ValueError, models.ModelError, cli.UsageError, OSError) as error:
            reason = _problem(error)
            record["skipped"] = dict.fromkeys(requested, reason)
            record["at"] = c.now()
            c.append_line(_path("yardstick-runs.jsonl"), json.dumps(record), nofollow=True)
            return record
        record["model"] = profile["name"]
        for suite, ids in requested.items():
            if not ids:
                record["skipped"][suite] = "no pinned ids"
                continue
            c.refuse_if_paused(p)
            try:
                items = {}
                for sid, kind, passed in _suite(p, data, suite, arm, profile, tag, final):
                    if sid not in ids or sid in items or type(passed) is not bool:
                        raise _Unavailable("unexpected or duplicate task result")
                    items[sid] = dict(kind=c.fit(c.plain(str(kind)), yardstick.KIND_WIDTH), passed=passed)
                record["results"][suite] = items
                if len(items) != len(ids):
                    record["skipped"][suite] = f"{len(ids)-len(items)} tasks without a graded result"
            except (ValueError, OSError, KeyError, TypeError, subprocess.SubprocessError, models.ModelError,
                    bench_swe.Stop, benchtb.Stop, cli.UsageError) as error:
                record["skipped"][suite] = _problem(error)
        record["at"] = c.now()
        return _compare(p, data, record)
