"""Engine adapters: one per engine, each knowing its knobs, how to probe them and how to build a launch command.

A config is a dict of canonical knob names (prefix_caching, chunked_prefill, max_seqs, max_batched_tokens, gpu_mem,
spec_k, kv_dtype, ...) to values. Each adapter maps those to its engine's flags. The flags are not trusted from memory:
`probe()` reads the build's own --help and marks a knob supported only when one of its flags is in that text; when
--help cannot be read, the adapter falls back to its pinned table and says so (source "pinned"). T-12981 step 1.
"""
import http.client
import json
import re
import time
from dataclasses import dataclass

from . import _http
from .profile import run_cmd


class ConfigError(ValueError):
    """A config the engine cannot express (unknown knob, an off switch that does not exist, no launch command)."""


@dataclass(frozen=True)
class Knob:
    name: str
    flags: tuple            # the flag(s) that set the knob (alternatives, newest first; "all" kinds need every one)
    kind: str               # bool | int | float | choice | choice_all | spec
    lossless: bool
    candidates: tuple = ()  # values the tuner may try, in order
    off_flags: tuple = ()   # bool only: flags that switch it off
    default: object = None  # bool only: the state the engine is in when no flag is given
    note: str = ""


def _k(name, flags, kind, lossless, candidates=(), off=(), default=None, note=""):
    return Knob(name, tuple(flags), kind, lossless, tuple(candidates), tuple(off), default, note)


# The tables follow the T-12980 research (flag names checked there against each engine's docs on 2026-12-13; the probe
# re-checks them against the pinned build). Speculative decoding is listed lossless because rejection sampling keeps
# the output distribution, but the gate still measures it: models advise, proof decides.
VLLM_KNOBS = (
    _k("prefix_caching", ["--enable-prefix-caching"], "bool", True, [True, False], ["--no-enable-prefix-caching"], True),
    _k("chunked_prefill", ["--enable-chunked-prefill"], "bool", True, [True, False], ["--no-enable-chunked-prefill"], True),
    _k("max_seqs", ["--max-num-seqs"], "int", True, [16, 32, 64, 128, 256]),
    _k("max_batched_tokens", ["--max-num-batched-tokens"], "int", True, [2048, 4096, 8192, 16384]),
    _k("gpu_mem", ["--gpu-memory-utilization"], "float", True, [0.85, 0.9, 0.92, 0.95]),
    _k("spec_k", ["--speculative-config"], "spec", True, [0, 1, 2, 3, 4, 5]),
    _k("kv_dtype", ["--kv-cache-dtype"], "choice", False, ["auto", "fp8"]),
)
SGLANG_KNOBS = (
    _k("prefix_caching", [], "bool", True, [True, False], ["--disable-radix-cache"], True),
    _k("chunked_prefill", ["--chunked-prefill-size"], "int", True, [2048, 4096, 8192, 16384]),
    _k("max_seqs", ["--max-running-requests"], "int", True, [16, 32, 64, 128, 256]),
    _k("gpu_mem", ["--mem-fraction-static"], "float", True, [0.8, 0.85, 0.88, 0.9]),
    _k("spec_k", ["--speculative-num-steps"], "spec", True, [0, 1, 2, 3, 4, 5]),
    _k("kv_dtype", ["--kv-cache-dtype"], "choice", False, ["auto", "fp8_e5m2", "fp8_e4m3"]),
)
LLAMA_KNOBS = (
    _k("prefix_caching", ["--cache-prompt"], "bool", True, [True, False], ["--no-cache-prompt"], True),
    _k("cache_reuse", ["--cache-reuse"], "int", True, [0, 256, 1024]),
    _k("max_seqs", ["-np", "--parallel"], "int", True, [1, 2, 4, 6, 8, 16]),
    _k("max_batched_tokens", ["-b", "--batch-size"], "int", True, [512, 1024, 2048, 4096]),
    _k("ubatch", ["-ub", "--ubatch-size"], "int", True, [256, 512, 1024]),
    _k("flash_attn", ["-fa", "--flash-attn"], "choice", True, ["on", "off"]),
    _k("spec_k", ["--spec-draft-n-max", "--draft-max"], "spec", True, [0, 2, 3, 4, 6]),
    _k("kv_dtype", ["-ctk", "-ctv"], "choice_all", False, ["f16", "q8_0", "q4_0"]),
)


def _flag_in(text, flag):
    return re.search(r"(?<![\w-])" + re.escape(flag) + r"(?![\w-])", text) is not None


class Adapter:
    """Base adapter. Subclasses set name, knobs, launch/help commands and the model/port/served-name flags."""
    name = ""
    knobs = ()
    launch = ()                 # argv prefix that starts the server
    help_cmds = ()              # argv lists tried in order until one prints text
    version_cmd = ()
    model_args = ("--model",)   # argv words that precede the model path
    host_flag = "--host"
    port_flag = "--port"
    served_flag = "--served-model-name"
    default_spec_method = "ngram"

    def __init__(self, launch=None, extra_knobs=None):
        if launch:
            self.launch = tuple(launch)
        if extra_knobs:
            self.knobs = tuple(self.knobs) + tuple(extra_knobs)

    def knob(self, name):
        for k in self.knobs:
            if k.name == name:
                return k
        raise ConfigError(f"{self.name}: unknown knob {name!r}")

    # ---- probing -------------------------------------------------------------------------------------------------
    def read_help(self, runner=run_cmd):
        """The build's --help text (stdout and stderr), or (None, why)."""
        why = "no help command"
        for argv in self.help_cmds:
            rc, out, err = runner(list(argv), 30)
            text = (out or "") + "\n" + (err or "")
            if rc == 0 and len(text.strip()) > 40:
                return text, ""
            why = f"{' '.join(argv)}: rc={rc} {(err or out or '').strip()[:120]}"
        return None, why

    def probe_text(self, help_text):
        """Knob capability table from --help text. A knob is supported when one of its flags (or off flags) is listed."""
        table = {}
        for k in self.knobs:
            have = [f for f in k.flags if _flag_in(help_text, f)]
            off = [f for f in k.off_flags if _flag_in(help_text, f)]
            ok = (len(have) == len(k.flags)) if k.kind == "choice_all" else bool(have or off)
            table[k.name] = {"supported": ok, "flag": have[0] if have else None, "flags": have, "off_flag": off[0] if off else None,
                             "lossless": k.lossless, "candidates": list(k.candidates), "kind": k.kind, "default": k.default}
        return table

    def pinned(self):
        """The pinned table: every knob taken as supported with its first flag. Used only when --help cannot be read."""
        table = {}
        for k in self.knobs:
            table[k.name] = {"supported": True, "flag": k.flags[0] if k.flags else None, "flags": list(k.flags), "off_flag": k.off_flags[0] if k.off_flags else None,
                             "lossless": k.lossless, "candidates": list(k.candidates), "kind": k.kind, "default": k.default}
        return table

    def probe(self, runner=run_cmd, help_text=None, endpoint=None, api_key=None):
        """The capability report: knob table (from --help, else pinned), version and, with an endpoint, its health."""
        notes, source = [], "help"
        if help_text is None:
            help_text, why = self.read_help(runner)
            if help_text is None:
                notes.append(f"help unreadable ({why}); knob table is pinned, not verified against this build")
        if help_text is not None:
            table = self.probe_text(help_text)
            if not any(v["supported"] for v in table.values()) and self.knobs:
                notes.append("help text lists none of the known flags; knob table is pinned, not verified against this build")
                table, source = self.pinned(), "pinned"
        else:
            table, source = self.pinned(), "pinned"
        version = ""
        if self.version_cmd:
            rc, out, err = runner(list(self.version_cmd), 15)
            version = ((out or err or "").strip().splitlines() or [""])[-1][:80] if rc == 0 else ""
        rep = {"engine": self.name, "source": source, "version": version, "knobs": table, "notes": notes}
        if endpoint:
            rep["health"] = health(endpoint, api_key=api_key)
        return rep

    def candidates(self, probe, lossless_only=True):
        """[(knob, [values])] the tuner may try: supported knobs only, each value one the engine can express."""
        out = []
        for name, info in probe["knobs"].items():
            if not info["supported"] or (lossless_only and not info["lossless"]):
                continue
            vals = [v for v in info["candidates"] if self.expressible(name, v, info)]
            if vals:
                out.append((name, vals))
        return out

    def expressible(self, name, value, info):
        if info["kind"] == "bool":
            if value == info.get("default"):
                return True
            return bool(info["flag"]) if value else bool(info["off_flag"])
        return True

    # ---- launching -----------------------------------------------------------------------------------------------
    def spec_args(self, flag, k, method, config):
        raise ConfigError(f"{self.name}: no speculative decoding mapping")

    def command(self, model, host, port, config, probe=None):
        """The argv that starts this engine on `model` with `config`. A knob set to a value the build cannot express
        raises ConfigError; it is never dropped silently."""
        if not self.launch:
            raise ConfigError(f"{self.name}: no launch command known (give --binary)")
        table = (probe or {}).get("knobs") or self.pinned()
        argv = list(self.launch) + list(self.model_args) + [str(model), self.host_flag, host, self.port_flag, str(port)]
        if config.get("served_name") and self.served_flag:
            argv += [self.served_flag, str(config["served_name"])]
        for name, value in config.items():
            if name in ("served_name", "spec_method", "spec_draft_model", "extra_args") or value is None:
                continue
            k = self.knob(name)
            info = table.get(name) or {}
            if not info.get("supported"):
                raise ConfigError(f"{self.name}: knob {name} is not supported by this build")
            argv += self._emit(k, value, info, config)
        argv += [str(a) for a in config.get("extra_args") or []]
        return argv

    def _emit(self, k, value, info, config):
        if k.kind == "bool":
            value = bool(value)
            flag = info.get("flag") if value else info.get("off_flag")
            if not flag:
                if value == k.default:
                    return []
                raise ConfigError(f"{self.name}: {k.name}={value} cannot be expressed by this build")
            return [flag]
        if k.kind == "spec":
            if not value:
                return []
            return self.spec_args(info.get("flag") or k.flags[0], int(value), config.get("spec_method") or self.default_spec_method, config)
        if k.kind == "choice_all":
            return [w for f in k.flags for w in (f, str(value))]
        return [info.get("flag") or k.flags[0], str(value)]


class VLLM(Adapter):
    name = "vllm"
    knobs = VLLM_KNOBS
    launch = ("vllm", "serve")
    help_cmds = (("vllm", "serve", "--help=all"), ("vllm", "serve", "--help"))
    version_cmd = ("vllm", "--version")
    model_args = ()
    default_spec_method = "ngram"

    def spec_args(self, flag, k, method, config):
        spec = {"method": method, "num_speculative_tokens": k}
        if config.get("spec_draft_model"):
            spec["model"] = config["spec_draft_model"]
        return [flag, json.dumps(spec, separators=(",", ":"))]


class SGLang(Adapter):
    name = "sglang"
    knobs = SGLANG_KNOBS
    launch = ("python3", "-m", "sglang.launch_server")
    help_cmds = (("python3", "-m", "sglang.launch_server", "--help"),)
    version_cmd = ("python3", "-m", "sglang.launch_server", "--version")
    model_args = ("--model-path",)
    default_spec_method = "NGRAM"

    def spec_args(self, flag, k, method, config):
        argv = ["--speculative-algorithm", method, flag, str(k)]
        if config.get("spec_draft_model"):
            argv += ["--speculative-draft-model-path", str(config["spec_draft_model"])]
        return argv


class LlamaServer(Adapter):
    name = "llama"
    knobs = LLAMA_KNOBS
    launch = ("llama-server",)
    help_cmds = (("llama-server", "--help"),)
    version_cmd = ("llama-server", "--version")
    model_args = ("-m",)
    served_flag = "--alias"
    default_spec_method = "ngram-mod"

    def spec_args(self, flag, k, method, config):
        argv = ["--spec-type", method, flag, str(k)]
        if config.get("spec_draft_model"):
            argv += ["-md", str(config["spec_draft_model"])]
        return argv


class OpenAICompat(Adapter):
    """Basalt, or any OpenAI-compatible server whose source and flags are not public: no pinned flags. The knob table and
    the launch template come from the caller (a JSON file); without them the adapter probes and benches an endpoint
    but proposes nothing, which is the honest answer for a build whose knobs nobody has read."""
    name = "basalt"
    help_cmds = ()

    def __init__(self, launch=None, extra_knobs=None, help_cmd=None, cmd_template=None):
        super().__init__(launch, extra_knobs)
        if help_cmd:
            self.help_cmds = (tuple(help_cmd),)
        self.cmd_template = list(cmd_template or [])

    def command(self, model, host, port, config, probe=None):
        if not self.cmd_template:
            raise ConfigError("basalt: no launch template (give cmd_template in the engine file)")
        subst = {"model": str(model), "host": host, "port": str(port)}
        argv = [re.sub(r"\{(model|host|port)\}", lambda m: subst[m.group(1)], a) for a in self.cmd_template]
        table = (probe or {}).get("knobs") or self.pinned()
        for name, value in config.items():
            if name in ("served_name", "spec_method", "spec_draft_model", "extra_args") or value is None:
                continue
            k = self.knob(name)
            info = table.get(name) or {}
            if not info.get("supported"):
                raise ConfigError(f"{self.name}: knob {name} is not supported by this build")
            argv += self._emit(k, value, info, config)
        return argv + [str(a) for a in config.get("extra_args") or []]

    def spec_args(self, flag, k, method, config):
        return [flag, str(k)]


def knobs_from_json(rows):
    """Caller-supplied knob rows [{"name","flags","kind","lossless","candidates","off_flags"}] -> Knob tuple."""
    out = []
    for r in rows:
        if r.get("kind") not in ("bool", "int", "float", "choice", "choice_all", "spec") or not r.get("flags") or not r.get("name"):
            raise ConfigError(f"bad knob row: {json.dumps(r)[:120]}")
        out.append(_k(r["name"], r["flags"], r["kind"], bool(r.get("lossless", False)), r.get("candidates", ()), r.get("off_flags", ()), r.get("default")))
    return tuple(out)


ADAPTERS = {"vllm": VLLM, "sglang": SGLang, "llama": LlamaServer, "basalt": OpenAICompat}


def get_adapter(name, **kw):
    try:
        return ADAPTERS[name](**kw)
    except KeyError:
        raise ConfigError(f"unknown engine {name!r}; one of {', '.join(sorted(ADAPTERS))}") from None


def health(endpoint, timeout=3.0, api_key=None):
    """GET /v1/models. {"ok", "status", "models", "secs", "error"}; never raises."""
    t0 = time.time()
    try:
        status, body = _http.request(endpoint, "GET", "/v1/models", headers=_http.auth_headers(api_key, endpoint), timeout=timeout)
    except (OSError, ValueError, http.client.HTTPException) as e:
        return {"ok": False, "status": None, "models": [], "secs": round(time.time() - t0, 3), "error": f"{type(e).__name__}: {str(e)[:160]}"}
    models, err = [], ""
    try:
        data = json.loads(body)
        models = [str(m.get("id")) for m in (data.get("data") or []) if isinstance(m, dict) and m.get("id")]
    except (ValueError, AttributeError):
        err = "answer is not an OpenAI model list"
    ok = status == 200 and not err
    return {"ok": ok, "status": status, "models": models, "secs": round(time.time() - t0, 3), "error": err or ("" if ok else f"status {status}")}


def capabilities(endpoint, model, api_key=None, timeout=30.0):
    """What the running endpoint does, by asking: one tiny streamed chat. {"chat", "stream", "usage_in_stream", "error"}."""
    body = {"model": model, "messages": [{"role": "user", "content": "Say ok."}], "max_tokens": 4, "temperature": 0, "stream": True,
            "stream_options": {"include_usage": True}}
    out = {"chat": False, "stream": False, "usage_in_stream": False, "error": ""}
    try:
        status, raw = _http.request(endpoint, "POST", "/v1/chat/completions", body, _http.auth_headers(api_key, endpoint), timeout)
    except (OSError, ValueError, http.client.HTTPException) as e:
        out["error"] = f"{type(e).__name__}: {str(e)[:160]}"
        return out
    if status != 200:
        out["error"] = f"status {status}: {raw[:120].decode('utf-8', 'replace')}"
        return out
    text = raw.decode("utf-8", "replace")
    out["chat"] = True
    out["stream"] = "data:" in text
    out["usage_in_stream"] = '"usage"' in text and '"completion_tokens"' in text
    return out


def parse_engine_file(path):
    """An engine file (JSON): {"engine": "basalt", "launch": [...], "cmd_template": [...], "help_cmd": [...], "knobs": [...]}."""
    with open(path, encoding="utf-8") as f:
        d = json.load(f)
    if not isinstance(d, dict) or "engine" not in d:
        raise ConfigError(f"{path}: needs an object with an 'engine' key")
    kw = {}
    if d.get("launch"):
        kw["launch"] = d["launch"]
    if d.get("knobs"):
        kw["extra_knobs"] = knobs_from_json(d["knobs"])
    if d["engine"] == "basalt":
        kw["help_cmd"] = d.get("help_cmd")
        kw["cmd_template"] = d.get("cmd_template")
    return get_adapter(d["engine"], **kw)

