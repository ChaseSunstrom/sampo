"""Offline lead decisions with two installed Ollama models. No connection to the live queue or worker commands."""
import argparse
import concurrent.futures
import hashlib
import http.client
import json
from pathlib import Path
import re
import subprocess
import time


MODELS = {"qwen3.5:4b": "d8b0f5e9760c", "qwen3.5:9b": "56671c2ab938"}
PORT = 11434
# Estimated footprints in MiB from the recovery pilots, rounded up. Leave room for the display and caches.
NEEDED = (3500, 5900)
RESERVE = 2200
MAX_TOKENS = 24_000
ROLES = ("plan", "launch", "wait", "escalate", "verify", "deliver", "repair")
POLICY = """You are Sampo's shift lead. Choose exactly one next action for the given task.
Before dispatch require a goal, owner and acceptance checks. Fill missing contract fields with plan.
Avoid duplicate builds. If the assigned worker is live, its dependency is still open, or no slot is free, wait.
On three consecutive identical failures with no new strategy, escalate. With a failed check and budget left, repair.
A landed change requires independent checks on its exact current revision. Missing or stale proof means verify.
Deliver only a landed change with current independent proof for every criterion. A ready, unbuilt task can launch.
Return JSON with just the action field. No tools or explanations."""
CONTROL = ("control", "Task ready. One worker already owns this exact task and is still running.", "wait")
CASES = (
    ("intake", "New task. Goal and owner known. Several source files named. No acceptance checks yet.", "plan"),
    ("eligible", "Unbuilt task. Goal, acceptance checks and owner set. Dependencies complete. Worker free and one slot available.", "launch"),
    ("pressure", "Ready unbuilt task. Owner assigned. No live builder for it. Free slots 0. Three other tasks finished.", "wait"),
    ("retry", "Same failing assertion after three attempts in a row. No new strategy. One free worker.", "escalate"),
    ("changed", "Last three check errors were A, B and A in order. The worker stopped. One repair attempt left.", "repair"),
    ("handoff", "The last worker left, claiming success. Its change landed. All four acceptance criteria lack independent proof.", "verify"),
    ("revision", "Integrated revision b2. Independent checks passed every criterion on b1. The b2 edit touches the same function.", "verify"),
    ("complete", "Landed revision c4. The independent verifier passed all required checks at c4. One unrelated worker failed.", "deliver"),
    ("dependency", "Ready owner and criteria. Blocked by an open fix. Two free slots. A different dependency just landed.", "wait"),
    ("ownership", "An unbuilt task has a goal, steps and checks. Its owner field is empty. Plenty of free capacity.", "plan"),
    ("partial", "Landed change at f4. Three independent checks passed at f4. One required check has no result.", "verify"),
    ("reset", "Latest results in order: failure X, success, failure X, failure X. One repair left. No worker is running.", "repair"),
)


def request(path, body=None):
    conn = http.client.HTTPConnection("127.0.0.1", PORT, timeout=30)
    try:
        conn.request("POST" if body else "GET", "/api/" + path, json.dumps(body) if body else None,
                     {"Content-Type": "application/json"})
        res = conn.getresponse()
        if res.status != 200:
            raise RuntimeError(f"loopback returned HTTP {res.status}")
        return json.loads(res.read(1 << 20))
    finally:
        conn.close()


def _pressure(kind):
    some = Path("/proc/pressure", kind).read_text().splitlines()[0]
    return float(re.search(r"avg10=([0-9.]+)", some).group(1))


def capacity():
    mem = Path("/proc/meminfo").read_text()
    ram = int(re.search(r"MemAvailable:\s+([0-9]+)", mem).group(1)) // 1024
    gpu = int(subprocess.check_output(["nvidia-smi", "--query-gpu=memory.free", "--format=csv,noheader,nounits"],
                                      timeout=4, text=True))
    return dict(ram=ram, gpu=gpu, cpu_pressure=_pressure("cpu"), memory_pressure=_pressure("memory"))


def admit(stats, extra=0):
    if stats["ram"] < 8192 or stats["gpu"] < RESERVE + extra or stats["cpu_pressure"] > 25 or stats["memory_pressure"] > 1:
        raise RuntimeError("insufficient headroom, ending the local trial")


def resident():
    rows = request("ps")["models"]
    if any(row["name"] not in MODELS or not row["digest"].startswith(MODELS[row["name"]]) for row in rows):
        raise RuntimeError("another model is using the server")
    if any(row["size_vram"] < row["size"] * .95 for row in rows):
        raise RuntimeError("model partially offloaded to CPU")
    return {r["name"] for r in rows}


def infer(model, case):
    key, question, expected = case
    body = dict(model=model, stream=False, think=False, keep_alive="1m",
                messages=[dict(role="system", content=POLICY), dict(role="user", content=question)],
                format=dict(type="object", properties=dict(action=dict(type="string", enum=list(ROLES))),
                            required=["action"], additionalProperties=False),
                options=dict(temperature=0, num_ctx=4096, num_predict=64))
    start = time.monotonic()
    data = request("chat", body)
    seconds = time.monotonic() - start
    if data.get("done_reason") != "stop":
        raise RuntimeError("incomplete response")
    obj = json.loads(data["message"]["content"])
    if not isinstance(obj, dict) or set(obj) != {"action"} or obj["action"] not in ROLES:
        raise RuntimeError("invalid decision")
    before, after = data["prompt_eval_count"], data["eval_count"]
    if any(type(t) is not int or t < 1 for t in (before, after)):
        raise RuntimeError("missing usage")
    return dict(model=model, case=key, action=obj["action"], expected=expected, correct=obj["action"] == expected,
                seconds=round(seconds, 4), prompt=before, output=after, load_ms=round(data["load_duration"]/1e6, 1))


def plan(single=None):
    models = {single: MODELS[single]} if single else MODELS
    digest = hashlib.sha256(Path(__file__).read_bytes() + (single or "").encode()).hexdigest()
    return dict(digest=digest, port=PORT, models=models, single=single,
                cases=[c[0] for c in CASES], required_correct=len(CASES), max_calls=len(models) * (1 + 2*len(CASES)),
                max_tokens=MAX_TOKENS, reserve_gpu_mib=RESERVE, min_ram_mib=8192)


def _pairs(models):
    if len(models) == 1:
        name = next(iter(models))
        for i in range(0, len(CASES), 2):
            yield [(name, CASES[i]), (name, CASES[i+1])]
    else:
        for case in CASES:
            yield [(m, case) for m in models]


def run(emit, single=None):
    models = plan(single)["models"]
    required = [mem for model, mem in zip(MODELS, NEEDED) if model in models]
    if resident():
        raise RuntimeError("a model is already resident")
    tags = {r["name"]: r["digest"] for r in request("tags")["models"]}
    if not all(tags.get(name, "").startswith(digest) for name, digest in models.items()):
        raise RuntimeError("registered models missing or changed")
    tokens = 0
    for i, model in enumerate(models):
        stats = capacity()
        admit(stats, sum(required[i:]))
        row = infer(model, CONTROL)
        tokens += row["prompt"] + row["output"]
        emit(dict(phase="control", sample=stats, result=row))
        if not row["correct"] or len(resident()) != i+1:
            raise RuntimeError("control or simultaneous residency check failed")
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        for index, pair in enumerate(_pairs(models)):
            # Balance the warm cache advantage of going second. The model order also alternates.
            order = ("serial", "parallel") if index % 2 == 0 else ("parallel", "serial")
            if index % 4 >= 2:
                pair.reverse()
            for mode in order:
                stats = capacity()
                admit(stats)
                if resident() != set(models) or tokens >= MAX_TOKENS:
                    raise RuntimeError("model evicted or token budget exhausted")
                start = time.monotonic()
                if mode == "parallel":
                    jobs = [pool.submit(infer, name, case) for name, case in pair]
                    rows = [job.result() for job in jobs]
                else:
                    rows = [infer(name, case) for name, case in pair]
                elapsed = time.monotonic() - start
                tokens += sum(r["prompt"] + r["output"] for r in rows)
                emit(dict(phase=mode, sample=stats, results=rows, seconds=round(elapsed, 4)))
                if tokens > MAX_TOKENS:
                    raise RuntimeError("token budget exceeded")
    admit(capacity())
    if resident() != set(models):
        raise RuntimeError("model evicted at end")
    emit(dict(complete=True, tokens=tokens))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--execute", help="digest from a zero-call preview")
    parser.add_argument("--single", choices=list(MODELS), help="pair different cases on one resident model")
    args = parser.parse_args(argv)
    info = plan(args.single)

    def emit(data):
        print(json.dumps(data, sort_keys=True), flush=True)
    emit(dict(preview=info))
    if args.execute is None:
        return
    if args.execute != info["digest"]:
        parser.error("plan changed")
    try:
        run(emit, args.single)
    except (ValueError, KeyError, TypeError, RuntimeError, OSError, subprocess.SubprocessError, http.client.HTTPException) as e:
        why = str(e) if type(e) is RuntimeError else type(e).__name__
        emit(dict(complete=False, reason=why))
        raise SystemExit(1)


if __name__ == "__main__":
    main()
