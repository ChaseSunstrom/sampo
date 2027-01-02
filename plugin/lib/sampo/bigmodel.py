"""T-10495 (child 1 of T-3011, big-model abilities): `sampo bigmodel fit`, a pure planner. For each catalog model (name,
total and active parameters in billions, experts, experts used per token, layers, bits per weight) and the box (VRAM and
RAM, read from nvidia-smi and /proc/meminfo or given by flag) it says one of:
  fits-whole      every weight fits in the VRAM left after the context reserve;
  expert-offload  the dense and shared weights (attention, embeddings, shared experts) and as many routed experts as
                  the spare VRAM holds sit on the GPU, the rest of the routed experts in RAM, GB each side;
  cannot-serve    the shared part overflows the VRAM, the experts overflow the RAM, or a dense model overflows the VRAM
                  (layer offload is not planned here), with the reason.
Each fitting plan carries a bandwidth-bound tokens per second: every token reads its active weights once, the GPU side
at the VRAM bandwidth and the RAM side at the RAM bandwidth; experts are taken as used uniformly, and the KV cache and
kernel overhead are excluded. The offline route planner uses recorded hit counts. The squeeze comparison invokes
the supplied runner once per step. GPU detection uses nvidia-smi (5 s timeout) when --vram is absent."""
import datetime
import hashlib
import json
import math
import os
import re
import shlex
import stat
import subprocess

RESERVE_GB = 2.0  # VRAM held back for the CUDA context, the KV cache and activations
RAM_RESERVE_GB = 6.0  # RAM held back for the OS and the other work on the box
VRAM_BW_GBS = 500.0  # a 16 GB class card; --vram-bw
RAM_BW_GBS = 50.0  # dual-channel desktop RAM; --ram-bw
NVME_BW_GBS = 5.0  # a desktop NVMe's sequential read; --nvme-bw (the opt-in NVMe tier, T-10489)
MAX_CATALOG, MAX_CATALOG_BYTES, MAX_GB = 500, 1_000_000, 1_000_000.0
MIN_RATE = 1e-6  # the smallest non-zero size, rate or bit width: below it a division by a product can reach 0
FIELDS = ("name", "total_b", "active_b", "experts", "experts_active", "layers", "bits")
_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:/+\- ]{0,79}")  # one printable line: nothing a terminal would act on

# Approximate public figures (billions of parameters; bits per weight of the usual local quantization). Edit with --catalog.
CATALOG = [
    {"name": "gpt-oss-120b", "total_b": 117, "active_b": 5.1, "experts": 128, "experts_active": 4, "layers": 36, "bits": 4.25},
    {"name": "gpt-oss-20b", "total_b": 21, "active_b": 3.6, "experts": 32, "experts_active": 4, "layers": 24, "bits": 4.25},
    {"name": "glm-4.5-air", "total_b": 106, "active_b": 12, "experts": 128, "experts_active": 8, "layers": 46, "bits": 4},
    {"name": "qwen3-next-80b-a3b", "total_b": 80, "active_b": 3, "experts": 512, "experts_active": 10, "layers": 48, "bits": 4},
    {"name": "qwen3-30b-a3b", "total_b": 30.5, "active_b": 3.3, "experts": 128, "experts_active": 8, "layers": 48, "bits": 4},
    {"name": "mistral-nemo-12b", "total_b": 12.2, "active_b": 12.2, "experts": 0, "experts_active": 0, "layers": 40, "bits": 4},
    {"name": "llama-3.3-70b", "total_b": 70, "active_b": 70, "experts": 0, "experts_active": 0, "layers": 80, "bits": 4},
    {"name": "deepseek-v3", "total_b": 671, "active_b": 37, "experts": 256, "experts_active": 8, "layers": 61, "bits": 4},
]


def _num(v):
    if not isinstance(v, (int, float)) or isinstance(v, bool):
        return False
    try:
        return math.isfinite(v)
    except OverflowError:  # an int past a float's range
        return False


def check_catalog(entries):
    """The entries, each a copy checked for what the arithmetic needs; ValueError naming the entry and the problem."""
    if not isinstance(entries, list) or not entries:
        raise ValueError("catalog: a non-empty list of models")
    if len(entries) > MAX_CATALOG:
        raise ValueError(f"catalog: at most {MAX_CATALOG} models")
    seen, got = set(), []
    for i, e in enumerate(entries):
        who = f"catalog entry {i + 1}" + (f" ({e['name']!r})" if isinstance(e, dict) and isinstance(e.get("name"), str)
                                           and _NAME.fullmatch(e["name"]) else "")
        if not isinstance(e, dict):
            raise ValueError(f"{who}: an object with {', '.join(FIELDS)}")
        if not isinstance(e.get("name"), str) or not _NAME.fullmatch(e["name"]):
            raise ValueError(f"{who}: name is one printable line of at most 80 characters")
        miss = [f for f in FIELDS if f not in e]
        if miss:
            raise ValueError(f"{who}: missing {', '.join(miss)}")
        if e["name"] in seen:
            raise ValueError(f"{who}: the name is listed twice")
        seen.add(e["name"])
        for f in FIELDS[1:]:
            if not _num(e[f]):
                raise ValueError(f"{who}: {f} is a finite number")
        t, a, n, k, bits = e["total_b"], e["active_b"], e["experts"], e["experts_active"], e["bits"]
        if not (MIN_RATE <= t <= MAX_GB and MIN_RATE <= a <= t and MIN_RATE <= bits <= 32 and e["layers"] >= 1):
            raise ValueError(f"{who}: needs {MIN_RATE:g} <= active_b <= total_b, {MIN_RATE:g} <= bits <= 32, layers >= 1")
        if n != int(n) or k != int(k) or n < 0 or k < 0:
            raise ValueError(f"{who}: experts and experts_active are whole numbers, 0 or more")
        if n == 0 and k:
            raise ValueError(f"{who}: a dense model (experts 0) has experts_active 0")
        if n:
            if not 1 <= k < n:
                raise ValueError(f"{who}: needs 1 <= experts_active < experts")
            if a < t * k / n - 1e-9:
                raise ValueError(f"{who}: active_b is below what its {k} of {n} routed experts alone would make")
        got.append({f: e[f] for f in FIELDS})
    return got


def catalog(path=None):
    """The checked catalog: the built-in one, or a JSON file (a list, or {"models": [...]}) of at most 1 MB."""
    if path is None:
        return check_catalog(CATALOG)
    try:
        if not stat.S_ISREG(os.stat(path).st_mode):  # a FIFO or /dev/zero would block or never end
            raise ValueError("not a regular file")
        with open(path, encoding="utf-8") as f:
            text = f.read(MAX_CATALOG_BYTES + 1)
        if len(text) > MAX_CATALOG_BYTES:
            raise ValueError(f"over {MAX_CATALOG_BYTES} characters")
        data = json.loads(text)
    except (OSError, ValueError, RecursionError) as e:  # bad JSON or UTF-8, an int past the digit limit, deep nesting
        raise ValueError(f"catalog {path}: {type(e).__name__}: {str(e)[:120]}")
    return check_catalog(data["models"] if isinstance(data, dict) and "models" in data else data)


def split(m):
    """(shared_b, routed_b, routed_active_b): the parameters every token reads, the routed experts, and the part of
    those one token uses. A dense model is all shared. Solves total = S + R and active = S + R*k/n."""
    n, k = m["experts"], m["experts_active"]
    if not n:
        return m["total_b"], 0.0, 0.0
    routed = (m["total_b"] - m["active_b"]) / (1 - k / n)
    return m["total_b"] - routed, routed, routed * k / n


def plan(m, vram_gb, ram_gb, vram_bw=VRAM_BW_GBS, ram_bw=RAM_BW_GBS, reserve_gb=RESERVE_GB, ram_reserve_gb=RAM_RESERVE_GB,
         bits=None, nvme_gb=0.0, nvme_bw=NVME_BW_GBS):
    """One model's verdict on a box: a dict with name, verdict, total_gb, gpu_gb, ram_gb, tok_s (a fit only) and why (a
    refusal only). `bits` overrides the entry's bits per weight. `nvme_gb` (off by default) is the NVMe space the routed
    experts that overflow RAM may stream from at `nvme_bw` GB/s: a nvme-stream verdict with nvme_gb set."""
    b = (bits or m["bits"]) / 8  # bytes per weight: billions of weights * bytes = GB
    vfree, rfree = max(0.0, vram_gb - reserve_gb), max(0.0, ram_gb - ram_reserve_gb)
    shared_b, routed_b, ract_b = split(m)
    total, shared, routed, ract = (x * b for x in (m["total_b"], shared_b, routed_b, ract_b))
    out = {"name": m["name"], "total_gb": round(total, 2), "bits": bits or m["bits"]}

    def no(why):
        return {**out, "verdict": "cannot-serve", "gpu_gb": 0.0, "ram_gb": 0.0, "why": why}

    if total <= vfree:
        read = (m["active_b"] * b) / vram_bw
        return {**out, "verdict": "fits-whole", "gpu_gb": round(total, 2), "ram_gb": 0.0, "tok_s": round(1 / read, 1)}
    if not m["experts"]:
        return no(f"dense: {total:.1f} GB of weights over {vfree:.1f} GB free VRAM, and no experts to move to RAM")
    if shared > vfree:
        return no(f"the shared weights alone are {shared:.1f} GB, over {vfree:.1f} GB free VRAM")
    on_gpu = min(routed, vfree - shared)  # the spare VRAM holds routed experts too
    in_ram = routed - on_gpu
    f = on_gpu / routed if routed else 1.0
    if in_ram > rfree:
        over = in_ram - rfree  # the experts RAM cannot hold: the opt-in NVMe tier streams them (T-10489)
        if nvme_gb and over <= nvme_gb:
            ram_part, nvme_part = min(in_ram, rfree), over
            per_token = ((shared + f * ract) / vram_bw
                         + (1 - f) * ract * (ram_part / in_ram / ram_bw + nvme_part / in_ram / nvme_bw))
            return {**out, "verdict": "nvme-stream", "gpu_gb": round(shared + on_gpu, 2), "ram_gb": round(ram_part, 2),
                    "nvme_gb": round(nvme_part, 2), "tok_s": round(1 / per_token, 1)}
        more = f", {over:.1f} GB more than the {nvme_gb:g} GB of NVMe given" if nvme_gb else ""
        return no(f"{in_ram:.1f} GB of experts need RAM, {rfree:.1f} GB free after the reserve ({total:.1f} GB in all){more}")
    per_token = (shared + f * ract) / vram_bw + (1 - f) * ract / ram_bw
    return {**out, "verdict": "expert-offload", "gpu_gb": round(shared + on_gpu, 2), "ram_gb": round(in_ram, 2),
            "tok_s": round(1 / per_token, 1)}


def probe_vram_gb():
    """The largest GPU's memory in GB (nvidia-smi, MiB / 1024), or None when it can't be read."""
    try:
        r = subprocess.run(["nvidia-smi", "--query-gpu=memory.total", "--format=csv,noheader,nounits"], capture_output=True,
                           text=True, timeout=5)
    except (OSError, subprocess.SubprocessError):
        return None
    if r.returncode:
        return None
    mib = [float(x) for x in r.stdout.split() if re.fullmatch(r"\d{1,9}(\.\d+)?", x)]
    return max(mib) / 1024 if mib else None


def read_meminfo():
    try:
        with open("/proc/meminfo", encoding="ascii", errors="replace") as f:
            return f.read(65536)
    except OSError:
        return ""


CONTAINER_MAX = ("/sys/fs/cgroup/memory.max", "/sys/fs/cgroup/memory/memory.limit_in_bytes")  # a machine itself has no limit there


def container_ram_gb():
    """The memory a container may use in GB, or None where there is no limit: /proc/meminfo shows the whole machine in there."""
    for path in CONTAINER_MAX:
        try:
            with open(path, encoding="ascii", errors="replace") as f:
                said = f.read(64).strip()
        except OSError:
            continue
        return int(said) / 1024 ** 3 if said.isdecimal() else None
    return None


def probe_ram_gb():
    """The machine's memory in GB, or a container's limit when that is less; None when it can't be read."""
    m = re.search(r"^MemTotal:\s+(\d+)\s*kB", read_meminfo(), re.M)
    if not m:
        return None
    whole, limit = int(m.group(1)) / 1024 / 1024, container_ram_gb()
    return min(whole, limit) if limit else whole


def given(flag, v, default=None, zero_ok=False):
    """A flag's number: the default when it was not given, else v if finite and 0 (when zero_ok) or from MIN_RATE up to
    MAX_GB; ValueError naming the flag otherwise."""
    if v is None:
        return default
    if not math.isfinite(v) or v > MAX_GB or v < 0 or (v == 0 and not zero_ok) or (0 < v < MIN_RATE):
        raise ValueError(f"{flag} takes a finite number {'0 or more' if zero_ok else 'above 0'} (at least {MIN_RATE:g}), "
                         f"not {v}")
    return v


def render(box, rows):
    """The table: one line per model, then the assumptions the tok/s rests on."""
    w = max(len(r["name"]) for r in rows)
    lines = [f"box: {box['vram_gb']:g} GB VRAM ({box['reserve_gb']:g} reserved), {box['ram_gb']:g} GB RAM "
             f"({box['ram_reserve_gb']:g} reserved)"]
    for r in rows:
        size = f"{r['total_gb']:.1f} GB at {r['bits']:g} bits"
        if r["verdict"] == "cannot-serve":
            tail = f"cannot-serve: {r['why']}"
        elif r["verdict"] == "nvme-stream":
            tail = (f"{r['verdict']:<14} {r['gpu_gb']:.1f} GB on GPU, {r['ram_gb']:.1f} GB in RAM, "
                    f"{r['nvme_gb']:.1f} GB on NVMe, <= {r['tok_s']:g} tok/s")
        else:
            tail = (f"{r['verdict']:<14} {r['gpu_gb']:.1f} GB on GPU, {r['ram_gb']:.1f} GB in RAM, "
                    f"<= {r['tok_s']:g} tok/s")
        lines.append(f"  {r['name']:<{w}}  {size:<21} {tail}")
    nvme = f", NVMe {box['nvme_bw']:g} GB/s" if any(r["verdict"] == "nvme-stream" for r in rows) else ""
    lines.append(f"tok/s is a bandwidth bound (VRAM {box['vram_bw']:g} GB/s, RAM {box['ram_bw']:g} GB/s{nvme}, experts used "
                 f"uniformly, no KV cache): a planning number. Nothing was loaded.")
    return "\n".join(lines)


# --- route (T-10496, child 2 of T-3011): which experts a routing log says matter, and a precision plan that fits a size ---

HOT_LIFT = 1.5  # an expert is hot at this many times the share it would have if its layer's experts were used evenly
NEAR_ZERO_LIFT = 0.1  # ... and near-zero under this many times (never chosen included)
MIN_HITS_PER_EXPERT = 10  # a layer's near-zero marks need this many routing choices per expert on average, else it is noise
LADDERS = {"hot": (4, 6, 8), "cold": (2, 3), "near-zero": (0,)}  # the widths a class may take, narrowest first
MAX_LOG_BYTES = 2_000_000_000
MAX_ROUTE_ROW = 256 * 1024  # even 4096 expert indices fit comfortably
MAX_ROUTE_SLOTS = 131072  # dictionaries for each (layer, expert), over five times the largest built-in model


def _route_shape(layers, experts):
    if not all(_num(x) and x >= 1 and x == int(x) for x in (layers, experts)):
        raise ValueError("route needs positive whole numbers of layers and experts")
    if int(layers) * int(experts) > MAX_ROUTE_SLOTS:
        raise ValueError(f"route supports at most {MAX_ROUTE_SLOTS} combinations of layers and experts")
    return int(layers), int(experts)


def read_routing_log(path, layers, experts):
    """Tally a routing log: JSONL, one token per line, {"layer": L, "experts": [e, ...]} (or "expert": e). Returns
    {"hits": {(layer, expert): n}, "tokens": rows read, "skipped": torn or foreign lines}. ValueError naming the line for
    a layer or expert the model does not have, or for a log that is not a readable file or has no routing rows."""
    layers, experts = _route_shape(layers, experts)
    try:
        st = os.stat(path)
        if not stat.S_ISREG(st.st_mode):
            raise ValueError("not a regular file")
        if st.st_size > MAX_LOG_BYTES:
            raise ValueError(f"over {MAX_LOG_BYTES} bytes")
        f = open(path, "rb")
    except (OSError, ValueError) as e:
        raise ValueError(f"routing log {path}: {e}")
    hits, tokens, skipped = {}, 0, 0
    with f:
        for n, raw in enumerate(iter(lambda: f.readline(MAX_ROUTE_ROW + 1), b""), 1):
            if len(raw) > MAX_ROUTE_ROW:
                raise ValueError(f"routing log {path} line {n}: over {MAX_ROUTE_ROW} bytes")
            if not raw.strip():
                continue
            try:
                row = json.loads(raw.decode("utf-8", "replace"))
            except (ValueError, RecursionError):
                skipped += 1
                continue
            layer = row.get("layer") if isinstance(row, dict) else None
            got = row.get("experts", row.get("expert")) if isinstance(row, dict) else None
            got = [got] if isinstance(got, int) and not isinstance(got, bool) else got
            ok = (isinstance(layer, int) and not isinstance(layer, bool) and isinstance(got, list) and 0 < len(got) <= 4096
                  and all(isinstance(x, int) and not isinstance(x, bool) for x in got))
            if not ok:
                skipped += 1
                continue
            if not 0 <= layer < layers:
                raise ValueError(f"routing log {path} line {n}: layer {layer} is outside the model's {layers} layers")
            for x in got:
                if not 0 <= x < experts:
                    raise ValueError(f"routing log {path} line {n}: expert {x} is outside the model's {experts} experts")
                hits[layer, x] = hits.get((layer, x), 0) + 1
            tokens += 1
    if not tokens:
        raise ValueError(f"routing log {path}: no routing rows (each line is {{\"layer\": L, \"experts\": [e, ...]}})")
    return {"hits": hits, "tokens": tokens, "skipped": skipped}


def route(m, hits, target_gb, hot=HOT_LIFT, near_zero=NEAR_ZERO_LIFT, min_hits=MIN_HITS_PER_EXPERT):
    """The routing statistics of model `m` (a checked catalog entry) as a precision plan of at most `target_gb`.
    `hits` is {(layer, expert): n}. Per layer an expert's share is its hits over the layer's; its lift is that share over
    the even share 1/experts. Hot (lift >= hot) experts take 4 to 8 bit, cold ones 2 to 3 bit, near-zero ones (lift <
    near_zero) are merged or pruned (0 bit); the shared weights stay at the model's own bits. A layer with under
    min_hits routing choices per expert, or none, is too thin to prune: its experts are never near-zero. The floor plan is
    hot 4, cold 2, near-zero pruned: over the target it is the answer ("meets" false, `short_gb` over). Otherwise the
    spare GB raises one rung at a time, the most-hit experts first, round after round, while it fits."""
    n, layers = m["experts"], m["layers"]
    if not n:
        raise ValueError(f"{m['name']} is a dense model: route needs routed experts")
    layers, n = _route_shape(layers, n)
    shared_b, routed_b, _ = split(m)
    per = routed_b / (layers * n) / 8  # GB of one expert per bit of width
    shared_gb = shared_b * m["bits"] / 8
    by_layer = [sum(hits.get((layer, e), 0) for e in range(n)) for layer in range(layers)]
    experts = []
    for layer in range(layers):
        for e in range(n):
            h = hits.get((layer, e), 0)
            share = h / by_layer[layer] if by_layer[layer] else 0.0
            lift = share * n
            if by_layer[layer] and lift >= hot:
                cls = "hot"
            elif by_layer[layer] >= min_hits * n and lift < near_zero:
                cls = "near-zero"
            else:
                cls = "cold"
            experts.append({"layer": layer, "expert": e, "hits": h, "share": round(share, 6), "lift": round(lift, 4),
                            "class": cls, "bits": LADDERS[cls][0]})
    floor = shared_gb + per * sum(x["bits"] for x in experts)
    meets = floor <= target_gb + 1e-9
    if meets:
        budget = target_gb - floor + 1e-9
        rung = [0] * len(experts)
        order = sorted(range(len(experts)), key=lambda i: (-experts[i]["lift"], experts[i]["layer"], experts[i]["expert"]))
        progress = True
        while progress:  # a round gives each expert, most-hit first, one rung more if it still fits
            progress = False
            for i in order:
                ladder = LADDERS[experts[i]["class"]]
                if rung[i] + 1 < len(ladder) and per * (ladder[rung[i] + 1] - ladder[rung[i]]) <= budget:
                    budget -= per * (ladder[rung[i] + 1] - ladder[rung[i]])
                    rung[i] += 1
                    experts[i]["bits"] = ladder[rung[i]]
                    progress = True
    used = {}
    widths = [[] for _ in range(layers)]
    for x in experts:  # Already in layer and expert order. Avoid rescanning the entire list for every layer.
        widths[x["layer"]].append(x["bits"])
        used[x["bits"]] = used.get(x["bits"], 0) + 1
    hot_hits = sum(x["hits"] for x in experts if x["class"] == "hot")
    out = {"model": m["name"], "target_gb": target_gb, "meets": meets, "shared_gb": round(shared_gb, 3),
           "floor_gb": round(floor, 3), "footprint_gb": round(shared_gb + per * sum(x["bits"] for x in experts), 3),
           "hot": sum(x["class"] == "hot" for x in experts), "cold": sum(x["class"] == "cold" for x in experts),
           "near_zero": sum(x["class"] == "near-zero" for x in experts),
           "hot_hit_share": round(hot_hits / max(1, sum(by_layer)), 4),
           "thin_layers": [layer for layer, t in enumerate(by_layer) if 0 < t < min_hits * n],
           "unobserved_layers": [layer for layer, t in enumerate(by_layer) if not t],
           "bits_used": {str(b): used[b] for b in sorted(used)},
           "bits": widths, "experts": experts}
    if not meets:
        out["short_gb"] = round(floor - target_gb, 3)
        out["why"] = (f"the floor plan (hot 4 bit, cold 2 bit, near-zero pruned, shared weights {shared_gb:.1f} GB at "
                      f"{m['bits']:g} bit) is {floor:.1f} GB: {floor - target_gb:.1f} GB over the {target_gb:g} GB target")
    return out


def render_route(r, tokens, skipped):
    """The route report: counts by class, the plan's size against the target, the hottest experts."""
    lines = [f"route: {r['model']}, {len(r['bits'])} layers x {len(r['bits'][0])} experts, {tokens} routing rows"
             + (f" ({skipped} lines skipped)" if skipped else ""),
             f"experts: hot {r['hot']} (take {r['hot_hit_share']:.0%} of the hits), cold {r['cold']}, near-zero {r['near_zero']}"]
    if r["thin_layers"]:
        lines.append(f"layers {r['thin_layers']} have too few routing choices to prune: none of their experts is near-zero")
    if r["unobserved_layers"]:
        lines.append(f"layers {r['unobserved_layers']} are not in the log: their experts are kept cold")
    used = ", ".join(f"{k} experts at {b} bit" if b != "0" else f"{k} pruned" for b, k in r["bits_used"].items())
    if r["meets"]:
        lines.append(f"plan: {r['footprint_gb']:.1f} GB of the {r['target_gb']:g} GB target (shared weights "
                     f"{r['shared_gb']:.1f} GB): {used}; meets")
    else:
        lines.append(f"cannot meet {r['target_gb']:g} GB: {r['why']}")
    top = sorted((x for x in r["experts"] if x["class"] == "hot"), key=lambda x: (-x["lift"], x["layer"], x["expert"]))[:5]
    if top:
        lines.append("hottest: " + ", ".join(f"L{x['layer']}E{x['expert']} {x['share']:.0%} ({x['bits']} bit)" for x in top))
    lines.append("hit shares are within a layer. Check a pruned or merged plan still passes before using it: "
                 "sampo bigmodel squeeze. Nothing was loaded.")
    return "\n".join(lines)


def pick_model(models, text):
    """The one catalog model named by text: an exact name, else the one whose name holds it; ValueError otherwise."""
    want = (text or "").lower()
    exact = [m for m in models if m["name"].lower() == want]
    found = exact or [m for m in models if want and want in m["name"].lower()]
    if len(found) != 1:
        raise ValueError(f"--model {text!r} matches {len(found)} catalog models"
                         + (f" ({', '.join(m['name'] for m in found[:5])})" if found else "") + ": name exactly one")
    return found[0]


def cmd_route(args):
    from sampo import cli
    try:
        target = given("--target", args.target)
        if target is None:
            raise ValueError("--target GB is required: the footprint the plan must meet")
        if not args.arg:
            raise ValueError("route needs LOG: a routing log file (JSONL of layer and chosen experts per token)")
        if not args.model:
            raise ValueError("--model NAME is required: the catalog model the log came from")
        m = pick_model(catalog(args.catalog), args.model)
        if not m["experts"]:
            raise ValueError(f"{m['name']} is a dense model: route needs routed experts")
        log = read_routing_log(args.arg, m["layers"], m["experts"])
    except ValueError as e:
        raise cli.UsageError(str(e))
    r = route(m, log["hits"], target)
    shown = dict(r)  # the per-expert share and hot/cold/near-zero mark stay in --json; "bits" is the plan, one list per layer
    shown.update(hottest=sorted((x for x in r["experts"] if x["class"] == "hot"),
                                key=lambda x: (-x["lift"], x["layer"], x["expert"]))[:20],
                 tokens=log["tokens"], skipped=log["skipped"])
    cli.out(args, shown, render_route(r, log["tokens"], log["skipped"]))
    return 0 if r["meets"] else 1


# --- squeeze (T-10497, child 3 of T-3011): walk a plan down while the held-out pass rate holds ---

MARGIN = 0.05  # the most the pass rate may fall under the base's before the walk stops: 5 points (--margin POINTS)
RUNNER_TIMEOUT = 3600  # seconds one step's runner may take (--timeout)
SQUEEZE_ROWS = os.path.join("research", "models", "bigsqueeze.jsonl")


def check_steps(steps):
    """The plan's steps as copies: a list of two or more {"name", "footprint_gb", ...}, names unique, footprints finite,
    above 0 and never rising from one step to the next (the first step is the base). ValueError naming the step."""
    if not isinstance(steps, list) or len(steps) < 2:
        raise ValueError("plan: a list of at least two steps (the base, then each squeeze of it)")
    if len(steps) > 1000:
        raise ValueError("plan: at most 1000 steps")
    got, seen = [], set()
    for i, s in enumerate(steps):
        who = f"plan step {i + 1}"
        if not isinstance(s, dict) or not isinstance(s.get("name"), str) or not _NAME.fullmatch(s["name"]):
            raise ValueError(f"{who}: an object with a name of one printable line (at most 80 characters)")
        who += f" ({s['name']!r})"
        if s["name"] in seen:
            raise ValueError(f"{who}: the name is used twice")
        seen.add(s["name"])
        if not _num(s.get("footprint_gb")) or not 0 < s["footprint_gb"] <= MAX_GB:
            raise ValueError(f"{who}: footprint_gb is a finite number above 0")
        if got and s["footprint_gb"] > got[-1]["footprint_gb"]:
            raise ValueError(f"{who}: footprint_gb {s['footprint_gb']:g} is above the step before it: a plan walks down")
        got.append(dict(s))
    return got


def squeeze(steps, runner, margin=MARGIN, vram_gb=None, ram_gb=None, plan_name="", on_row=None):
    """Walk `steps` (the base first) through `runner(step)`, which returns one pass/fail per held-out scenario, the same
    scenario IDs (or the same order for positional lists) for every step. Each step makes a row (footprint, passed and n, pass_rate, drop from the
    base, wins and losses paired against the base's outcomes, the exact sign test's p, the Wilson lower bound of its pass
    rate) handed to `on_row` as it is made. The walk stops at the first step whose pass rate is more than `margin` below
    the base's: that row is the last, and the step before it is the last kept. Returns the rows, `stopped_at` (a step name
    or None), `last_kept` with its footprint and whether it fits the GPU (`fits_gpu`: the VRAM left after RESERVE_GB) or
    the box (`fits_box`: with the experts in the RAM left after RAM_RESERVE_GB), None for a box not given."""
    from sampo import callcards, models
    steps = check_steps(steps)
    if not (isinstance(margin, (int, float)) and math.isfinite(margin) and 0 <= margin <= 1):
        raise ValueError("margin: a fraction from 0 to 1")
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    base, rows, stopped, kept = None, [], None, None
    scenario_ids = None
    for i, step in enumerate(steps):
        got = runner(step)
        if i and isinstance(got, dict) != (scenario_ids is not None):
            raise ValueError(f"step {step['name']!r}: cannot mix named and positional scenarios")
        if isinstance(got, dict):
            if not got or any(not isinstance(k, str) or not k.strip() for k in got):
                raise ValueError(f"step {step['name']!r}: expected nonempty scenario IDs")
            if i == 0:
                scenario_ids = sorted(got)
                digest = hashlib.sha256(json.dumps(scenario_ids, separators=(",", ":")).encode()).hexdigest()
            elif len(got) != len(scenario_ids) or any(k not in got for k in scenario_ids):
                raise ValueError(f"step {step['name']!r}: scenario IDs differ from the baseline")
            got = [got[k] for k in scenario_ids]
        if not isinstance(got, list) or not got or any(not isinstance(x, (bool, int)) or x not in (0, 1) for x in got):
            raise ValueError(f"step {step['name']!r}: the runner must give one pass or fail per held-out scenario, at least one")
        got = [bool(x) for x in got]
        if base is None:
            base = got
        elif len(got) != len(base):
            raise ValueError(f"step {step['name']!r}: the runner gave {len(got)} outcomes but the base had {len(base)}: "
                             f"every step runs the same held-out scenarios")
        n, passed = len(got), sum(got)
        wins = sum(a and not b for a, b in zip(got, base))
        losses = sum(b and not a for a, b in zip(got, base))
        drop = round(sum(base) / n - passed / n, 9)
        past = i > 0 and drop > margin + 1e-9
        row = {"ts": now, "plan": plan_name, "step": step["name"], "index": i, "footprint_gb": step["footprint_gb"],
               "passed": passed, "n": n, "pass_rate": round(passed / n, 6), "drop": drop, "wins": wins, "losses": losses,
               "p": round(callcards.sign_test(wins, losses), 6), "wilson_lower": round(models.wilson_lower(passed, n), 6),
               "margin": margin, "verdict": "base" if i == 0 else "past-margin" if past else "kept"}
        row["pairing"] = "position" if scenario_ids is None else "id"
        if scenario_ids is not None:
            row["scenario_sha256"] = digest
        rows.append(row)
        if on_row:
            on_row(row)
        if past:
            stopped = step["name"]
            break
        kept = step
    fp = kept["footprint_gb"]
    vfree = None if vram_gb is None else max(0.0, vram_gb - RESERVE_GB)
    rfree = None if ram_gb is None else max(0.0, ram_gb - RAM_RESERVE_GB)
    return {"plan": plan_name, "margin": margin, "base_pass_rate": rows[0]["pass_rate"], "rows": rows, "stopped_at": stopped,
            "last_kept": kept["name"], "last_kept_footprint_gb": fp,
            "fits_gpu": None if vfree is None else fp <= vfree + 1e-9,
            "fits_box": None if vfree is None or rfree is None else fp <= vfree + rfree + 1e-9}


class RunnerError(ValueError):
    """The runner command failed for one step."""


def _run_step(argv, step, timeout, who):
    """Drain both pipes under one deadline. Keep only the result and a short diagnostic tail."""
    import selectors
    import tempfile
    import time
    from sampo import core
    out, err = bytearray(), bytearray()
    with tempfile.TemporaryFile() as payload, selectors.DefaultSelector() as pipes:
        # A full plan step may exceed a pipe buffer. Never block on stdin before draining stdout.
        payload.write(json.dumps(step).encode())
        payload.seek(0)
        end = time.monotonic() + timeout
        with subprocess.Popen(argv, stdin=payload, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                              start_new_session=True) as proc:
            try:
                pipes.register(proc.stdout, selectors.EVENT_READ)
                pipes.register(proc.stderr, selectors.EVENT_READ)
                while pipes.get_map():
                    left = end - time.monotonic()
                    if left <= 0:
                        raise subprocess.TimeoutExpired(argv, timeout)
                    for key, _ in pipes.select(left):
                        data = os.read(key.fd, 65536)
                        if not data:
                            pipes.unregister(key.fd)
                        elif key.fileobj is proc.stderr:
                            err = (err + data)[-4096:]
                        else:
                            out.extend(data)
                            if len(out) > 1 << 20:
                                raise RunnerError(f"{who} exceeded the 1 MiB output limit")
                proc.wait(timeout=max(0, end - time.monotonic()))
            finally:
                if proc.returncode is None:
                    core.kill_group(proc)
    if proc.returncode:
        tail = core.redact(err.decode("utf-8", "replace").strip())[-200:]
        raise RunnerError(f"{who} exited {proc.returncode}: {tail}")
    return out


def command_runner(cmd, timeout=RUNNER_TIMEOUT):
    """A runner that runs `cmd` (split like a shell would, run without one) once per step: the step as JSON on stdin, a
    JSON map of scenario IDs to outcomes or a positional list on stdout. The command loads the model."""
    argv = shlex.split(cmd)
    if not argv:
        raise ValueError("--runner is empty")

    def by_id(pairs):
        answers = dict(pairs)
        if len(answers) != len(pairs):
            raise RunnerError("duplicate scenario ID in runner output")
        return answers

    def run(step):
        who = f"step {step['name']!r}: runner {argv[0]}"
        try:
            output = _run_step(argv, step, timeout, who)
        except subprocess.TimeoutExpired:
            raise RunnerError(f"{who} took over {timeout} s")
        except OSError as e:
            raise RunnerError(f"{who} did not start: {e}")
        try:
            return json.loads(output, object_pairs_hook=by_id)
        except RunnerError as e:
            raise RunnerError(f"{who}: {e}") from e
        except (ValueError, RecursionError):
            raise RunnerError(f"{who} did not print JSON scenario outcomes")
    return run


def read_plan(path):
    """(name, steps) from a plan file: {"name": ..., "steps": [...]} or a bare list of steps. ValueError naming the file."""
    try:
        st = os.stat(path)
        if not stat.S_ISREG(st.st_mode) or st.st_size > MAX_CATALOG_BYTES:
            raise ValueError("not a regular file under 1 MB")
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError, RecursionError) as e:
        raise ValueError(f"plan {path}: {type(e).__name__}: {str(e)[:120]}")
    if isinstance(data, dict):
        name = data.get("name") if isinstance(data.get("name"), str) else ""
        return name or os.path.basename(path), data.get("steps")
    return os.path.basename(path), data


def render_squeeze(r):
    lines = [f"squeeze {r['plan']}: base pass {r['base_pass_rate']:.0%}, margin {r['margin'] * 100:g} points"]
    if r["rows"][0].get("pairing") == "position":
        lines.append("  Matched by position. Scenario IDs were unavailable.")
    for x in r["rows"]:
        lines.append(f"  {x['step']:<14} {x['footprint_gb']:g} GB  pass {x['passed']}/{x['n']} ({x['pass_rate']:.0%}, "
                     f"{-x['drop'] * 100:+.0f} pts)  +{x['wins']} -{x['losses']}  p {x['p']:.2f}  "
                     f"lower {x['wilson_lower']:.0%}  {x['verdict']}")
    where = "no step passed the margin" if not r["stopped_at"] else f"stopped at {r['stopped_at']} (more than "\
        f"{r['margin'] * 100:g} points under the base)"
    fit = {None: "the box was not given: fit unknown", True: "fits the GPU", False: "does not fit the GPU"}[r["fits_gpu"]]
    if r["fits_gpu"] is False and r["fits_box"]:
        fit += " alone, but fits the box with the experts in RAM"
    elif r["fits_gpu"] is False and r["fits_box"] is False:
        fit += " or the box"
    lines.append(f"{where}; last kept {r['last_kept']} at {r['last_kept_footprint_gb']:g} GB, {fit}")
    return "\n".join(lines)


def _check_rows(path, plan):
    """Reject unusable destinations before spending a model call. Leave a missing result absent until the first score."""
    folder = os.path.dirname(path) or "."
    if os.path.realpath(folder) != os.path.abspath(folder) or os.path.islink(path):
        raise ValueError(f"{path} uses a symlink")
    os.makedirs(folder, exist_ok=True)
    if os.path.exists(path):
        if not os.path.isfile(path) or os.path.samefile(path, plan):
            raise ValueError(f"{path} must be a regular output file distinct from the plan")
    if not os.access(path if os.path.exists(path) else folder, os.W_OK):
        raise ValueError(f"cannot write {path}")


def write_row(path, row):
    """Append one complete result as soon as its step finishes."""
    def append(name, flags):
        return os.open(name, flags | os.O_NOFOLLOW | os.O_NONBLOCK, 0o600)

    with open(path, "a", encoding="utf-8", opener=append) as f:
        f.write(json.dumps(row) + "\n")


def cmd_squeeze(args):
    from sampo import cli
    try:
        if not args.arg:
            raise ValueError("squeeze needs PLAN: a JSON file of steps ({\"name\": ..., \"steps\": [{\"name\", \"footprint_gb\"}, ...]})")
        if not args.runner:
            raise ValueError("--runner CMD is required: the command that loads each step and runs the held-out scenarios "
                             "(the step as JSON on stdin, a JSON list of pass or fail on stdout); this verb loads nothing itself")
        if args.margin is not None and not (math.isfinite(args.margin) and 0 <= args.margin <= 100):
            raise ValueError("--margin takes points from 0 to 100")
        margin = MARGIN if args.margin is None else args.margin / 100
        vram, ram = given("--vram", args.vram, zero_ok=True), given("--ram", args.ram, zero_ok=True)
        timeout = given("--timeout", args.timeout, RUNNER_TIMEOUT)
        name, steps = read_plan(args.arg)
        check_steps(steps)
        runner = command_runner(args.runner, timeout)
    except ValueError as e:
        raise cli.UsageError(str(e))
    vram = probe_vram_gb() if vram is None else vram
    ram = probe_ram_gb() if ram is None else ram
    out = args.out or os.path.join(cli.resolve(args).root, SQUEEZE_ROWS)
    try:
        _check_rows(out, args.arg)
        r = squeeze(steps, runner, margin, vram, ram, name, on_row=lambda row: write_row(out, row))
    except (OSError, ValueError) as e:
        raise cli.UsageError(f"{e} (results path {out})")
    cli.out(args, {**r, "rows_file": out}, render_squeeze(r) + f"\nrows: {out}")
    return 0


def cmd_bigmodel(args):
    if args.action == "route":
        return cmd_route(args)
    if args.action == "squeeze":
        return cmd_squeeze(args)
    return cmd_fit(args)


def cmd_fit(args):
    from sampo import cli
    try:  # every number is checked before anything is probed or read
        vram, ram = given("--vram", args.vram, zero_ok=True), given("--ram", args.ram, zero_ok=True)
        vbw, rbw = given("--vram-bw", args.vram_bw, VRAM_BW_GBS), given("--ram-bw", args.ram_bw, RAM_BW_GBS)
        reserve = given("--reserve", args.reserve, RESERVE_GB, True)
        ram_reserve = given("--ram-reserve", args.ram_reserve, RAM_RESERVE_GB, True)
        bits = given("--bits", args.bits)
        nvme = given("--nvme", args.nvme, 0.0, True)
        nvme_bw = given("--nvme-bw", args.nvme_bw, NVME_BW_GBS)
        models = catalog(args.catalog)
    except ValueError as e:
        raise cli.UsageError(str(e))
    vram = probe_vram_gb() if vram is None else vram
    ram = probe_ram_gb() if ram is None else ram
    for flag, v in (("--vram", vram), ("--ram", ram)):
        if v is None:
            raise cli.UsageError(f"could not read the box's {flag[2:].upper()}: pass {flag} GB")
    if args.model:
        want = args.model.lower()
        models = [m for m in models if want in m["name"].lower()]
        if not models:
            raise cli.UsageError(f"no catalog model matches {args.model!r}")
    box = {"vram_gb": round(vram, 2), "ram_gb": round(ram, 2), "vram_bw": vbw, "ram_bw": rbw,
           "reserve_gb": reserve, "ram_reserve_gb": ram_reserve, "nvme_gb": nvme, "nvme_bw": nvme_bw}
    rows = [plan(m, vram, ram, vbw, rbw, reserve, ram_reserve, bits, nvme_gb=nvme, nvme_bw=nvme_bw) for m in models]
    cli.out(args, {"box": box, "models": rows}, render(box, rows))
    return 0
