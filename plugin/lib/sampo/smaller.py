"""Measured local serving and matched held-out comparisons for Sampo (T-4318)."""
import contextlib
import json
import math
import os
import re
import shlex
from datetime import datetime, timedelta
import stat
import subprocess
import time
from urllib.parse import urlsplit

from sampo import core as c, models as m


def _capacity():
    """Bytes available for new weights after the scheduler's RAM floor and GPU reserve."""
    try:
        ram = max(0, c._mem_available_mb() - c._mem_floor_default())
    except (OSError, ValueError, StopIteration):
        return 0
    if not ram:
        return 0
    gpu = 0
    try:
        result = subprocess.run(["nvidia-smi", "--query-gpu=memory.free", "--format=csv,noheader,nounits"],
                                capture_output=True, text=True, timeout=3)
        if not result.returncode:
            gpu = max([0] + [int(s) for s in result.stdout.split() if s.isdigit()])
    except (OSError, subprocess.SubprocessError):
        pass
    return int((ram + gpu) * m.GPU_FILL * 2**20)


def _positive(x):
    return type(x) in (int, float) and 0 < x < 2**63


def _rate(n, duration, scale):
    if _positive(n) and _positive(duration):
        rate = n * scale / duration
        if math.isfinite(rate):
            return round(rate, 3)
    return None


def _speeds(reply, wall):
    """Missing counters stay missing. Wall speed includes load and prefill."""
    load = reply.get("load_duration")
    prompt = _rate(reply.get("prompt_eval_count"), reply.get("prompt_eval_duration"), 1e9)
    generation = _rate(reply.get("eval_count"), reply.get("eval_duration"), 1e9)
    source = "ollama"
    if not generation:
        ticks = reply.get("timings") or {}
        def timing(phase):
            speed = ticks.get(phase + "_per_second")
            return speed if _positive(speed) else _rate(ticks.get(phase + "_n"), ticks.get(phase + "_ms"), 1000)
        source, generation = "llama.cpp", timing("predicted")
        prompt = timing("prompt") or prompt
    if not generation:
        usage = reply.get("usage") or {}
        source = "wall"
        generation = _rate(reply.get("eval_count") or usage.get("completion_tokens"), wall, 1)
    return dict(source=source, wall_s=round(wall, 6), load_s=load / 1e9 if _positive(load) or
                (type(load) is int and load == 0) else None, prompt_tps=prompt, generation_tps=generation)


def _find(rows, model):
    return next((r for r in rows if isinstance(r, dict) and
                 m._norm(str(r.get("name") or r.get("id") or r.get("model") or "")) == model), {})


def _footprint(rec):
    size = rec.get("size") or (rec.get("meta") or {}).get("size")
    vram = rec.get("size_vram")
    if type(size) is not int or not _positive(size):
        return {}
    return dict(size=size, vram_share=round(vram / size, 5) if type(vram) is int and 0 <= vram <= size else None)


def _local(profile):
    base = str(profile.get("base_url") or "").rstrip("/")
    url = urlsplit(base)
    if (profile.get("kind") != "openai" or not profile.get("model") or not m._here(profile)
            or url.query or url.fragment or url.path not in ("", "/v1") or m.local_off()):
        raise m.ModelError("requires an enabled loopback chat profile")
    m._check_url(profile, base, None)
    m.refuse_here(profile)
    return base


def probe(profile, timeout=30):
    row = _probe(profile, timeout)
    row.update(size_gb=row["size"] / 1e9 if row["size"] else None, gen_tps=row["generation_tps"],
               counters="server" if row.get("source") in ("ollama", "llama.cpp") else row.get("source"),
               fits=row["status"] == "served", why=row.get("reason"))
    return row


def _probe(profile, timeout):
    """One bounded synthetic request. No project data, alternate server, key, downloads or retry."""
    row = dict(at=c.now(), profile=profile["name"], model=profile.get("model"), status="skipped",
               size=None, vram_share=None, generation_tps=None, prompt_tps=None, load_s=None)
    try:
        base = _local(profile)
        row["base_url"] = base
        m._require_job(profile, "text")
        model = m._norm(profile["model"])
        token, _ = m._gpu_take(base, model, exclusive=True)
    except (m.ModelError, ValueError) as exc:
        return dict(row, reason=c.fit(c.redact(str(exc)), 160))
    try:
        ps = m._ollama_ps(profile)
        if ps is not None:
            before = _find(ps[1], model)
            tag = _find(m._tags(base), model)
            row.update(_footprint(before) or _footprint(tag))
            row["quant"] = (tag.get("details") or {}).get("quantization_level")
            url = ps[0] + "/api/chat"
            opts = dict(num_predict=64, temperature=0, num_thread=m.GPU_THREADS)
            body = dict(options=opts, think=False)
            if not before:
                body["keep_alive"] = "20s"
        else:
            with m._open_probe(base + "/models", timeout=2) as res:
                rec = _find(json.loads(res.read(1 << 20)).get("data", []), model)
            row.update(_footprint(rec))
            before = rec  # already served by this endpoint
            url = base + "/chat/completions"
            body = dict(max_tokens=64, temperature=0)
        if not row["size"]:
            return dict(row, status="cannot-serve", reason="installed model or footprint unavailable")
        room = _capacity()
        if room <= 0 or (not before and row["size"] > room):
            return dict(row, status="cannot-serve", reason="insufficient free memory after reserves")
        body.update(model=profile["model"], stream=False, messages=[dict(role="user", content=
                    "Write the integers from 1 to 40 separated by spaces. No explanation.")])
        single = m._SINGLE_ATTEMPT.set(True)
        try:
            start = time.monotonic()
            reply = m._send(url, body, {}, timeout, None, m._LOCAL_OPENER)
            wall = time.monotonic() - start
        finally:
            m._SINGLE_ATTEMPT.reset(single)
        msg = reply.get("message") or ((reply.get("choices") or [{}])[0].get("message") or {})
        if reply.get("error") or not isinstance(msg.get("content"), str) or not msg["content"].strip():
            return dict(row, status="error", reason="no usable chat reply")
        if ps is not None and (loaded := m._ollama_ps(profile)):
            row.update(_footprint(_find(loaded[1], model)))
        row.update(_speeds(reply, wall), status="served")
        return row
    except (OSError, ValueError, TypeError, AttributeError, KeyError, IndexError, RecursionError, m.ModelError) as exc:
        return dict(row, status="error", reason="local probe failed (" + type(exc).__name__ + ")")
    finally:
        m._gpu_give(token, model, base)


@contextlib.contextmanager
def _store(p, directories=("research", "models")):
    """Only fixed filenames under real research/models directories may be read or written."""
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    fd = os.open(p.dir, flags)
    try:
        for name in directories:
            with contextlib.suppress(FileExistsError):
                os.mkdir(name, mode=0o700, dir_fd=fd)
            child = os.open(name, flags, dir_fd=fd)
            os.close(fd)
            fd = child
        yield fd
    finally:
        os.close(fd)


def _open(fd, name, mode):
    def opener(file, flags):
        handle = os.open(file, flags | os.O_NOFOLLOW | os.O_NONBLOCK, 0o600, dir_fd=fd)
        info = os.fstat(handle)
        if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
            os.close(handle)
            raise ValueError(f"refusing linked or special file {name}")
        return handle
    return open(name, mode, opener=opener, encoding="utf-8")


def _append(p, filename, row):
    import fcntl
    text = json.dumps(row, allow_nan=False, sort_keys=True) + "\n"
    with _store(p) as fd, _open(fd, filename, "a") as out:
        fcntl.flock(out, fcntl.LOCK_EX)
        out.write(text)
        out.flush()
        os.fsync(out.fileno())


def serve(p, names=()):
    profiles = m.configured()[1]
    chosen = list(dict.fromkeys(names or [name for name, prof in profiles.items()
                                        if prof["kind"] == "openai" and m._here(prof)]))
    if not chosen or any(name not in profiles or not m._here(profiles[name]) or
                         profiles[name]["kind"] != "openai" for name in chosen):
        raise ValueError("serve requires enabled loopback chat profiles in models.json")
    rows = []
    for name in chosen:
        row = probe(profiles[name])
        _append(p, "serve.jsonl", row)
        rows.append(row)
    return rows


def cmd_smaller(args):
    from sampo import cli
    p = cli.resolve(args)
    try:
        if args.action == "report":
            if args.base or args.variant or args.level or args.margin is not None or args.profile:
                raise ValueError("report accepts --actor and --base for the pair")
            summary = report(p, actor=args.actor, base=args.report_base, days=args.days,
                             blockers=args.blocker or (), floor=args.floor)
            cli.out(args, summary, summary["note"])
            return int(args.check and not summary["ok"])
        if args.actor or args.report_base or args.days is not None or args.blocker or args.check:
            raise ValueError("--actor, --base, --days, --blocker and --check apply to report")
        if args.action == "squeeze":
            if args.profile or not args.base:
                raise ValueError("squeeze requires BASE, use --variant to compare existing profiles")
            rows = squeeze(p, args.base, levels=args.level, named=args.variant or (),
                           margin=5 if args.margin is None else args.margin)
            cli.out(args, rows, "\n".join(f"{r['profile']} passed {r['hits']}/{r['n']} "
                                         f"(drop {r['drop_points']:.2f} points)" + (" STOP" if r["stop"] else "")
                                         for r in rows))
            return 0
        if args.base or args.variant or args.level or args.margin is not None:
            raise ValueError("BASE, --variant, --level and --margin apply to squeeze")
        if args.action == "pick":
            if args.profile:
                raise ValueError("--profile applies to serve")
            ranking = pick(p, args.floor)
            best = ranking["best"]
            lines = [f"{best['profile']} passed {best['passed']}/{best['n']} on {best['run']}, "
                     f"Wilson lower bound {best['wilson']:.1%}" if best else "No scored profiles above the floor.",
                     ranking["comparison"]]
            lines.extend(f"{name} unscored. Run {cmd}" for name, cmd in ranking["unscored"].items())
            lines.extend(f"{name} excluded ({why})" for name, why in ranking["excluded"].items())
            cli.out(args, ranking, "\n".join(lines))
            return 0 if best else 1
        rows = serve(p, args.profile)
        text = []
        for row in rows:
            if row["status"] == "served":
                text.append(f"{row['profile']}  {row['size']} bytes  {row['source']}  "
                            f"{row['generation_tps'] or 'unknown'} generated tokens/s")
            else:
                text.append(f"{row['profile']}  {row['status']}  {row['reason']}")
        cli.out(args, rows, "\n".join(text))
        return 0 if any(r["status"] == "served" for r in rows) else 1
    except (m.ModelError, OSError, ValueError) as exc:
        raise cli.UsageError(str(exc)) from None


def _rows(p, filename):
    with _store(p) as fd:
        try:
            with _open(fd, filename, "r") as source:
                for line in source:
                    try:
                        row = json.loads(line)
                    except (ValueError, RecursionError):
                        continue
                    if isinstance(row, dict):
                        yield row
        except FileNotFoundError:
            return


def _save(p, filename, data):
    with _store(p) as fd:
        c.write_atomic(filename, json.dumps(data, allow_nan=False, sort_keys=True, indent=2) + "\n", mode=0o600, dirfd=fd)


def _grade(row):
    """Recompute rates from unique scenario IDs. A rounded percentage cannot establish a paired result."""
    answered, closed = row.get("answered"), row.get("closed")
    if (not isinstance(row.get("run"), str) or not row["run"] or not isinstance(answered, list) or not answered
            or not isinstance(closed, list) or not all(isinstance(x, str) and x for x in answered + closed)
            or len(set(answered)) != len(answered) or len(set(closed)) != len(closed)
            or row.get("n", len(answered)) != len(answered) or not set(closed) <= set(answered)):
        return None
    return dict(run=row["run"], n=len(answered), hits=len(closed), answered=sorted(answered), closed=sorted(closed))


def _grades(p):
    from sampo import louhi
    return {row["profile"]: g for row in louhi.gap_load(p) if isinstance(row.get("profile"), str) and (g := _grade(row))}


def _pair(a, b):
    from sampo.callcards import sign_test
    if not a or not b or a["run"] != b["run"]:
        return None
    common = set(a["answered"]) & set(b["answered"])
    if not common:
        return None
    left, right = (common.intersection(g["closed"]) for g in (a, b))
    wins, losses = len(left - right), len(right - left)
    return dict(run=a["run"], n=len(common), wins=wins, losses=losses, p=sign_test(wins, losses),
                lift_points=100 * (wins - losses) / len(common))


def pick(p, floor=8):
    """T-5219. A recommendation only. Keep the last measurement, including unsuccessful attempts."""
    if type(floor) not in (int, float) or not math.isfinite(floor) or floor < 0:
        raise ValueError("--floor must be a finite, non-negative generation rate")
    measured = {r["profile"]: r for r in _rows(p, "serve.jsonl") if isinstance(r.get("profile"), str)}
    grades = _grades(p)
    ranked, excluded, unscored = [], {}, {}
    for name, row in measured.items():
        speed = row.get("generation_tps")
        if row.get("status") != "served" or not _positive(row.get("size")):
            excluded[name] = "not served with known footprint"
        elif not _positive(speed) or speed < floor:
            excluded[name] = "generation rate below floor or missing"
        elif name not in grades:
            unscored[name] = f"sampo exam run RUN --agent smith --model {shlex.quote(name)} --split holdout && sampo exam gap RUN"
        else:
            g = grades[name]
            ranked.append(dict(profile=name, run=g["run"], generation_tps=speed, n=g["n"], passed=g["hits"],
                               rate=g["hits"] / g["n"], wilson=m.wilson_lower(g["hits"], g["n"])))
    ranked.sort(key=lambda r: (-r["rate"], -r["wilson"], -r["generation_tps"], r["profile"]))
    pair, comparison = None, "fewer than two scored profiles"
    if len(ranked) >= 2:
        a, b = [grades[r["profile"]] for r in ranked[:2]]
        pair = _pair(a, b)
        comparison = (f"paired on {a['run']} ({pair['n']} common, {pair['wins']} wins, {pair['losses']} losses, "
                      f"p={pair['p']:.5g})" if pair else f"unpaired runs or scenarios ({a['run']} and {b['run']})")
    report = dict(at=c.now(), floor=floor, best=ranked[0] if ranked else None, ranked=ranked, paired=bool(pair), pair=pair,
                  comparison=comparison, excluded=excluded, unscored=unscored)
    _save(p, "serve-pick.json", report)
    return report


LEVELS = ("q8_0", "q6_K", "q5_K_M", "q4_K_M", "q3_K_M", "q2_K")


def _candidate(profile):
    _local(profile)
    m._require_job(profile, "agent")
    m._require_job(profile, "text")
    selected = m.resolve(profile["name"])
    if (selected["model"], _local(selected)) != (profile["model"], _local(profile)):
        raise ValueError(f"{profile['name']} resolves to a different model or server")


def _ready(row, profile):
    return (row.get("model") == profile["model"] and row.get("profile") == profile["name"]
            and row.get("status") == "served" and _positive(row.get("size")))


def _source(p, profiles, base, measured, grades):
    src = profiles[base]
    ps = m._ollama_ps(src)
    if ps is None or m._show_quant(ps[0], src["model"]) not in m._FULL_PRECISION:
        raise ValueError(f"{base} needs an installed F16 or BF16 source for quantization")
    tried = {(r.get("base"), r.get("run")) for r in _rows(p, "squeeze.jsonl")
             if r.get("level") in LEVELS and type(r.get("hits")) is int and _positive(r.get("n"))
             and isinstance(r.get("base"), str) and isinstance(r.get("run"), str) and 0 <= r["hits"] <= r["n"]}
    for name, row in measured.items():
        if (name in profiles and name in grades and row.get("quant") in m._FULL_PRECISION
                and _ready(row, profiles[name]) and row["size"] < measured[base]["size"]
                and (name, grades[name]["run"]) not in tried):
            raise ValueError(f"measure smaller base {name} before {base}")


def _paired(p, runner, profile, g):
    result = runner(p, g["run"], "smith", model=profile["name"], split="holdout",
                    limit=g["n"], ids=set(g["answered"]), reference=True)
    if (isinstance(result, dict) and result.get("run") == g["run"] and result.get("model") == profile["name"]
            and not result.get("ungraded") and isinstance(result.get("answered"), dict)
            and isinstance(result.get("closed"), dict)):
        grade = _grade(dict(run=g["run"], answered=result["answered"].get("holdout"),
                            closed=result["closed"].get("holdout")))
        if grade and grade["answered"] == g["answered"]:
            return grade
    raise ValueError(f"{profile['name']} requires a full paired grade on {g['run']}")


def squeeze(p, base, *, levels=None, named=(), margin=5, runner=None):
    """T-5220. Only create the next variant after the previous one passed the paired stop rule."""
    from sampo import louhi
    if levels is None:
        levels = () if named else LEVELS
    if not levels and not named:
        raise ValueError("choose at least one variant or level")
    if list(levels) != [x for x in LEVELS if x in levels]:
        raise ValueError("choose unique levels in order from " + ", ".join(LEVELS))
    if type(margin) not in (int, float) or not 0 <= margin <= 100:
        raise ValueError("expected a margin from 0 to 100 points")
    profiles = m.configured()[1]
    names = [base, *named]
    if len(set(names)) != len(names) or any(name not in profiles for name in names):
        raise ValueError("base and named variants must be distinct configured profiles")
    for name in names:
        _candidate(profiles[name])
    measured = {r["profile"]: r for r in _rows(p, "serve.jsonl") if isinstance(r.get("profile"), str)}
    grades = _grades(p)
    if base not in grades or not _ready(measured.get(base, {}), profiles[base]):
        raise ValueError(f"{base} needs a serving measurement and a graded holdout in exam gap")
    if levels:
        _source(p, profiles, base, measured, grades)

    def candidates():
        for name in named:
            yield profiles[name], None
        for level in levels:
            yield m.quant_variant(profiles[base], level)[0], level

    g, rows = grades[base], []
    for profile, level in candidates():
        _candidate(profile)
        measurement = probe(profile)
        if not _ready(measurement, profile):
            raise ValueError(f"{profile['name']} serving probe failed ({measurement.get('reason', 'unknown')})")
        grade = _paired(p, runner or louhi.run_agent, profile, g)
        drop = 100 * (g["hits"] - grade["hits"]) / g["n"]
        row = dict(at=c.now(), base=base, profile=profile["name"], level=level, run=g["run"], n=g["n"],
                   base_hits=g["hits"], hits=grade["hits"], drop_points=drop, margin=margin, stop=drop > margin,
                   measurement=measurement, answered=g["answered"], closed=grade["closed"], base_closed=g["closed"])
        pair = _pair(grade, g)
        row.update(variant=profile["name"], how=level or "named", size_gb=measurement["size"] / 1e9,
                   gen_tps=measurement.get("generation_tps"), wins=pair["wins"], losses=pair["losses"], p=pair["p"],
                   kept=not row["stop"], base_pass=100 * g["hits"] / g["n"], **{"pass": 100 * grade["hits"] / g["n"]})
        _append(p, "squeeze.jsonl", row)
        rows.append(row)
        if row["stop"]:
            break
    return rows


_PARTS = ("actor", "pick", "squeeze")
_STAMP = "%Y-%m-%dT%H:%M:%SZ"


def _window(p, now, days, actor, base, blockers):
    from sampo import modelcard
    with _store(p) as fd:
        try:
            with _open(fd, "smaller.json", "r") as source:
                box = json.load(source, object_pairs_hook=modelcard._unique)
        except FileNotFoundError:
            box = dict(start=now, days=14 if days is None else days)
    if (not isinstance(box, dict) or not isinstance(box.get("start"), str) or type(box.get("days")) is not int
            or not 1 <= box["days"] <= 3650 or not isinstance(box.get("blockers", {}), dict)):
        raise ValueError("invalid smaller.json window")
    if days is not None and (type(days) is not int or box["days"] != days):
        raise ValueError("--days is set on the first report only")
    for key, name in (("actor", actor), ("base", base)):
        if name is not None:
            box[key] = name
        if key in box and (not isinstance(box[key], str) or not re.fullmatch(r"[a-zA-Z0-9_][\w.:-]{0,127}", box[key])):
            raise ValueError(f"invalid {key} profile")
    if "actor" in box and box["actor"] == box.get("base"):
        raise ValueError("actor and base must be different profiles")
    reasons = box.setdefault("blockers", {})
    for assignment in blockers:
        part, _, task = assignment.partition("=")
        reasons[part] = task
    if any(k not in _PARTS or not isinstance(v, str) or not re.fullmatch(r"T-[0-9]+", v) for k, v in reasons.items()):
        raise ValueError("name the blocker as actor=T-2971, pick=T-NNNN or squeeze=T-NNNN")
    try:
        deadline = datetime.strptime(box["start"], _STAMP) + timedelta(days=box["days"])
    except OverflowError:
        raise ValueError("invalid smaller.json deadline") from None
    return box, deadline.strftime(_STAMP)


def _table(p):
    """Reconstruct counts and stop decisions from matched IDs, ignoring torn or inconsistent records."""
    rows = []
    for r in _rows(p, "squeeze.jsonl"):
        if not all(isinstance(r.get(k), str) and r[k] for k in ("base", "profile", "run")):
            continue
        grade = _grade(r)
        base = _grade(dict(r, closed=r.get("base_closed")))
        pair = _pair(grade, base)
        mrow, margin = r.get("measurement"), r.get("margin")
        if (not pair or not isinstance(mrow, dict) or mrow.get("profile") != r["profile"]
                or mrow.get("status") != "served" or not _positive(mrow.get("size"))
                or r.get("hits") != grade["hits"] or r.get("base_hits") != base["hits"]
                or type(margin) not in (int, float) or not 0 <= margin <= 100
                or r.get("stop") is not (-pair["lift_points"] > margin)):
            continue
        rows.append(dict(pair, base=r["base"], variant=r["profile"], hits=grade["hits"], base_hits=base["hits"],
                         stop=r["stop"], size=mrow["size"], generation_tps=mrow.get("generation_tps")))
    return rows


def _note(box, result):
    actor, base = box.get("actor", "ACTOR"), box.get("base", "BASE")
    lines = ["# Smaller models · " + ("final" if result["final"] else "in progress"),
             f"Window {box['start']} to {result['deadline']}"]
    def pending(part, cmd):
        tag = box["blockers"].get(part)
        lines.append("not-yet" + (f", blocked by {tag}" if tag else "") + f". Run `{cmd}`.")
    lines.extend(["", f"## Actor {actor} against {base}"])
    if (a := result["actor"]):
        lines.append(f"{a['run']} over {a['n']} common scenarios, {a['lift_points']:+.2f} points, "
                     f"{a['wins']} wins and {a['losses']} losses, exact sign test p={a['p']:.6g}.")
    else:
        pending("actor", " && ".join(f"sampo exam run RUN --agent smith --model {shlex.quote(x)} --split holdout"
                                    for x in (base, actor)) + " && sampo exam gap RUN")
        lines.append("Use one run with a graded reference. Set the pair with "
                     f"`sampo smaller report --actor {actor} --base {base}`.")
    lines.extend(["", "## Serving choice"])
    if (b := result["pick"]):
        lines.append(f"{b['profile']} passed {b['passed']}/{b['n']} on {b['run']}, Wilson lower bound "
                     f"{b['wilson']:.1%}, {b['generation_tps']:.3f} generated tokens/s. {result['comparison']}.")
    else:
        pending("pick", f"sampo smaller serve && sampo smaller pick --floor {result['floor']:g}")
    lines.extend(["", "## Compression"])
    if result["squeeze"]:
        lines.extend(["|Base|Variant|Run|Base hits|Variant hits|Wins|Losses|Generated tokens/s|Decision|",
                      "|---|---|---|---:|---:|---:|---:|---:|---|"])
        for r in result["squeeze"]:
            lines.append(f"|{r['base']}|{r['variant']}|{r['run']}|{r['base_hits']}/{r['n']}|{r['hits']}/{r['n']}|"
                         f"{r['wins']}|{r['losses']}|{r['generation_tps'] or 'unknown'}|{'stop' if r['stop'] else 'keep'}|")
    else:
        pending("squeeze", f"sampo smaller squeeze {shlex.quote(base)}")
    return c.defang(c.redact("\n".join(lines) + "\n"))


def report(p, *, actor=None, base=None, days=None, blockers=(), floor=8):
    """T-5221. Reporting is local and never creates a model, launches an exam or promotes a profile."""
    with c.lock(p.dir):
        now = c.now()
        box, deadline = _window(p, now, days, actor, base, blockers)
        grades = _grades(p)
        ranking = pick(p, floor)
        result = dict(actor=_pair(grades.get(box.get("actor")), grades.get(box.get("base"))),
                      pick=ranking["best"], squeeze=_table(p), comparison=ranking["comparison"], floor=floor,
                      deadline=deadline, final=now >= deadline, blockers=box["blockers"],
                      actor_name=box.get("actor"), base_name=box.get("base"))
        result["missing"] = [part for part in _PARTS if not result[part]]
        result["ok"] = all(result["final"] and k in box["blockers"] for k in result["missing"])
        note = _note(box, result)
        _save(p, "smaller.json", box)
        with _store(p, ("research",)) as fd:
            c.write_atomic("smaller-report.md", note, mode=0o600, dirfd=fd)
        c.log_event(p, "smaller_report", data=result)
        return dict(result, note=note)
