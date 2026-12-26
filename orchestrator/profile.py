"""Hardware profile: what the box has, as one JSON document (T-12981 step 1).

Every probe goes through one injectable `runner(argv, timeout) -> (rc, stdout, stderr)`, so tests feed canned text and
no test touches a GPU. A probe that fails is recorded under "errors", never replaced by a made-up value.
"""
import csv
import io
import json
import os
import platform
import shutil
import subprocess
import time

from . import _files

SCHEMA = 1
GPU_QUERY = "index,name,memory.total,memory.used,driver_version,compute_cap"
# the engine launchers the box may carry; the key is the adapter name, the value the binaries looked up on PATH
ENGINE_BINARIES = {
    "vllm": ("vllm",),
    "sglang": ("sglang",),
    "llama": ("llama-server",),
    "basalt": ("basalt", "basalt-server"),
}


def run_cmd(argv, timeout=15):
    """Run argv; return (rc, stdout, stderr). A missing binary is rc 127, a timeout rc 124, any other OSError rc 126."""
    try:
        p = subprocess.run(argv, capture_output=True, text=True, errors="replace", timeout=timeout, stdin=subprocess.DEVNULL)
    except FileNotFoundError:
        return 127, "", f"{argv[0]}: not found"
    except subprocess.TimeoutExpired:
        return 124, "", f"{argv[0]}: timed out after {timeout}s"
    except OSError as e:
        return 126, "", f"{argv[0]}: {e}"
    return p.returncode, p.stdout, p.stderr


def parse_gpus(text):
    """nvidia-smi --query-gpu csv (noheader, nounits) -> list of dicts. A row that does not parse is skipped and named."""
    gpus, bad = [], []
    for row in csv.reader(io.StringIO(text), skipinitialspace=True):
        if not row:
            continue
        try:
            idx, name, total, used, driver, cap = [c.strip() for c in row[:6]] + [""] * (6 - len(row[:6]))
            gpus.append({"index": int(idx), "name": name, "mem_total_mb": int(float(total)), "mem_used_mb": int(float(used)),
                         "driver": driver, "compute_cap": cap})
        except ValueError:
            bad.append(",".join(row))
    return gpus, bad


def parse_meminfo(text):
    """/proc/meminfo text -> {"ram_total_mb", "ram_available_mb"}; a missing key is absent, not 0."""
    out = {}
    for line in text.splitlines():
        k, _, v = line.partition(":")
        parts = v.split()
        if k in ("MemTotal", "MemAvailable") and parts and parts[0].isdigit():
            out["ram_total_mb" if k == "MemTotal" else "ram_available_mb"] = int(parts[0]) // 1024
    return out


def read_meminfo():
    try:
        with open("/proc/meminfo", encoding="utf-8") as f:
            return f.read()
    except OSError:
        return ""


def collect(runner=run_cmd, meminfo=None, which=shutil.which, cpus=None):
    """The profile dict. `meminfo` is the /proc/meminfo text (read when None); `which` finds the engine binaries."""
    errors = []
    rc, out, err = runner(["nvidia-smi", f"--query-gpu={GPU_QUERY}", "--format=csv,noheader,nounits"], 15)
    gpus = []
    if rc != 0:
        errors.append(f"gpu: nvidia-smi rc={rc}: {(err or out).strip()[:200]}")
    else:
        gpus, bad = parse_gpus(out)
        errors += [f"gpu: unparsed row: {b[:80]}" for b in bad]
    mem = parse_meminfo(read_meminfo() if meminfo is None else meminfo)
    if "ram_total_mb" not in mem:
        errors.append("ram: no MemTotal in meminfo")
    found = {}
    for engine, names in ENGINE_BINARIES.items():
        found[engine] = next((p for p in (which(n) for n in names) if p), None)
    prof = {"schema": SCHEMA, "taken": time.strftime("%Y-%m-%dT%H:%M:%S"), "host": platform.node(), "os": platform.system(),
            "cpus": cpus or os.cpu_count() or 0, "gpus": gpus, "gpu_mem_total_mb": sum(g["mem_total_mb"] for g in gpus),
            "engines": found, "errors": errors}
    prof.update(mem)
    return prof


def save(prof, path):
    _files.atomic_write(path, json.dumps(prof, indent=2, sort_keys=True) + "\n")


def load(path):
    with open(path, encoding="utf-8") as f:
        prof = json.load(f)
    if not isinstance(prof, dict) or prof.get("schema") != SCHEMA:
        raise ValueError(f"{path}: not a schema-{SCHEMA} hardware profile")
    return prof
