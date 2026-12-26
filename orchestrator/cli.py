"""The command line (T-12981 step 6): python3 -m orchestrator profile|probe|bench|tune|serve.

Every subcommand is a dry run unless it gets --run: it prints what it would do (commands, files, the endpoint it would
load) as JSON and does none of it. Keys never go on the command line: --key-env NAME names an environment variable.
Every file written goes through `_files` (atomic and 0600; logs 0600 and append-only, never through a symlink).
"""
import argparse
import json
import os
import sys
import time
from urllib.parse import urlsplit

from . import _files, bench, engines, gate, gateway, profile, swap, tune


class CliError(ValueError):
    pass


def _posint(s):
    n = int(s)
    if n < 1:
        raise argparse.ArgumentTypeError(f"{s}: must be a whole number of at least 1")
    return n


def _host_port(url):
    """An upstream's name: host[:port], never the user:password part of a url."""
    try:
        u = urlsplit(url)
        return (u.hostname or "upstream") + (f":{u.port}" if u.port else "")
    except ValueError as e:
        raise CliError(f"bad endpoint url: {e}") from e


def _key(args):
    name = getattr(args, "key_env", None)
    if not name:
        return None
    key = os.environ.get(name, "")
    if not key:
        raise CliError(f"environment variable {name} is not set")
    return key


def _adapter(args):
    if args.engine_file:
        return engines.parse_engine_file(args.engine_file)
    return engines.get_adapter(args.engine)


def _json_file(path):
    try:
        with open(path, encoding="utf-8") as f:
            d = json.load(f)
    except ValueError as e:
        raise CliError(f"{path}: not JSON ({e})") from e
    if not isinstance(d, dict):
        raise CliError(f"{path}: needs a JSON object")
    return d


def _emit(args, out, doc):
    """Print `doc` and, when --out is given, save it atomically. Returns the exit code."""
    text = json.dumps(doc, indent=2, sort_keys=True, default=str)
    print(text, file=out)  # first: a tune's result must reach the screen even when --out cannot be written
    if getattr(args, "out", None):
        _files.atomic_write(args.out, text + "\n")
    return 0


def _plan(args, out, would, **more):
    print(json.dumps({"dry_run": True, "command": args.cmd, "would": would, **more}, indent=2, sort_keys=True), file=out)
    print("orchestrator: dry run, nothing was run or written; add --run to do it", file=sys.stderr)
    return 0


def _workload(args):
    return bench.build_workload(agents=args.agents, turns=args.turns)


# ---- subcommands ---------------------------------------------------------------------------------------------------
def cmd_profile(args, out):
    if not args.run:
        return _plan(args, out, ["run nvidia-smi (read only)", "read /proc/meminfo", "look for engine binaries on PATH"] +
                     ([f"write the profile to {args.out}"] if args.out else []))
    return _emit(args, out, profile.collect())


def cmd_probe(args, out):
    a = _adapter(args)
    if not args.run:
        return _plan(args, out, ["run the engine's --help and read which knobs this build has"] +
                     ([f"GET {args.endpoint}/v1/models and one tiny streamed chat"] if args.endpoint else []),
                     help_commands=[list(c) for c in a.help_cmds], knobs=[k.name for k in a.knobs])
    key = _key(args)
    rep = a.probe(endpoint=args.endpoint, api_key=key)
    if args.endpoint and args.model:
        rep["capabilities"] = engines.capabilities(args.endpoint, args.model, api_key=key)
    return _emit(args, out, rep)


def cmd_bench(args, out):
    levels = tuple(_posint(x) for x in args.levels.split(","))
    cases = _workload(args)
    if not args.run:
        return _plan(args, out, [f"send {len(cases)} streamed chat requests to {args.endpoint} at each of {list(levels)} in flight",
                                 "find the knee: the level past which tok/s gains under 10%"] +
                     ([f"write the result to {args.out}"] if args.out else []), cases=len(cases), levels=list(levels))
    h = engines.health(args.endpoint, api_key=_key(args))
    if not h["ok"]:
        raise CliError(f"{args.endpoint} does not answer /v1/models: {h['error']}")
    knee = bench.find_knee(args.endpoint, args.model, cases, levels=levels, api_key=_key(args))
    return _emit(args, out, {"endpoint": args.endpoint, "model": args.model, "taken": time.strftime("%Y-%m-%dT%H:%M:%S"), **knee})


def cmd_tune(args, out):
    a = _adapter(args)
    current = _json_file(args.config) if args.config else {}
    knobs = [k for k in args.knobs.split(",") if k] if args.knobs else None
    try:
        argv = a.command(args.model, "127.0.0.1", args.port, current, {"knobs": a.pinned()})
    except engines.ConfigError as e:
        argv = f"not buildable: {e}"
    if not args.run:
        names = [(n, v) for n, v in a.candidates({"knobs": a.pinned()}, lossless_only=not args.allow_lossy) if knobs is None or n in knobs]
        return _plan(args, out, ["probe the engine's --help", "START THE ENGINE on this machine once per trial (stop the one serving first: a second copy "
                                 "will not fit the GPU)", "gate every trial against the current config's own run-to-run agreement",
                                 "keep a change only if it passes the gate and gains 5% tok/s"] +
                     ([f"write the result to {args.out}"] if args.out else []) + ([f"write the llama-swap config to {args.swap_out}"] if args.swap_out else []),
                     current_config=current, current_argv=argv, candidates_if_pinned=dict(names), concurrency=args.concurrency, allow_lossy=args.allow_lossy)
    key = _key(args)
    probe = a.probe(api_key=key)
    launcher = tune.ProcessLauncher(lambda cfg, host, port: a.command(args.model, host, port, cfg, probe), api_key=key, ready_timeout=args.ready_timeout)
    res = tune.tune(a, args.model, current, launcher, probe, _workload(args), args.concurrency, api_key=key, allow_lossy=args.allow_lossy,
                    knobs=knobs, max_trials=args.max_trials, port=args.port)
    res["probe_source"] = probe["source"]
    if args.swap_out:
        swap.write(args.swap_out, swap.render([swap.entry(args.name, a, args.model, res["config"], probe)]))
    return _emit(args, out, res)


def _gateway_setup(args):
    """(Gateway, log path or None) from the serve arguments, nothing opened. Raises CliError / GatewayError on a bad setup."""
    if args.config and args.endpoint:
        raise CliError("give --config or --endpoint, not both")
    if args.config:
        gw = gateway.load_config(args.config)
        log_path = args.log or gw.log_path
    elif args.endpoint:
        cap = args.cap
        if cap is None and args.cap_from:
            cap = _json_file(args.cap_from).get("knee")
        if cap is None:
            raise CliError("an --endpoint needs its admission cap: --cap N, or --cap-from bench.json (the knee `bench` measured)")
        ups = [gateway.Upstream(_host_port(u), u, cap, _key(args) or "") for u in args.endpoint]  # Upstream refuses user:pass@ urls
        gw, log_path = gateway.Gateway(ups), args.log
    else:
        raise CliError("serve needs --endpoint URL (with --cap or --cap-from) or --config FILE")
    return gw, log_path


def build_gateway(args):
    """The Gateway the serve arguments describe, its log open (a new private directory when none is named)."""
    gw, log_path = _gateway_setup(args)
    gateway.check_bind(gw, args.host)  # before any log file is made
    if not log_path:
        log_path = os.path.join(_files.private_dir("orchestrator-gateway-"), "gateway.log")
    gw.log = gateway.file_logger(log_path)
    gw.log_path = log_path
    return gw


def cmd_serve(args, out):
    if not args.run:
        # a dry run still reads the config (so a bad one fails here) but opens no log and binds nothing
        gw, log_path = _gateway_setup(args)
        ups = gw.upstreams
        gateway.check_bind(gw, args.host)  # the dry run refuses what --run would refuse
        note = [] if gateway.is_loopback(args.host) else ["--host is not loopback: the gateway checks no key of its own, anyone who reaches it reaches the engines"]
        return _plan(args, out, [f"listen on {args.host}:{args.port}", f"send each conversation to one of {len(ups)} upstream(s), at most `cap` requests each, the rest queued",
                                 f"serve lead before builder before shadow, from the {gateway.PRIORITY_HEADER} header; GET /gateway/status answers locally"],
                     upstreams=[{"name": u.name, "url": u.url, "cap": u.cap} for u in ups], log=log_path or "(a new private directory)", warnings=note)
    gw = build_gateway(args)
    srv = gateway.make_server(gw, args.host, args.port)
    print(f"orchestrator: gateway on {args.host}:{srv.server_address[1]}, log {gw.log_path}", file=sys.stderr)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        srv.server_close()
        gw.log.close()
    return 0


# ---- parser --------------------------------------------------------------------------------------------------------
def parse(argv):
    p = argparse.ArgumentParser(prog="python3 -m orchestrator", description="Measure, tune and route local LLM engines. Dry run unless --run.")
    sub = p.add_subparsers(dest="cmd", required=True)

    def common(s, endpoint=False, engine=False, out=True):
        s.add_argument("--run", action="store_true", help="do it (the default prints the plan and does nothing)")
        s.add_argument("--key-env", metavar="NAME", help="environment variable holding the API key (never put a key on the command line)")
        if out:
            s.add_argument("--out", metavar="FILE", help="also save the result here (atomic, 0600)")
        if endpoint:
            s.add_argument("--endpoint", required=True, metavar="URL", help="OpenAI-compatible server, e.g. http://127.0.0.1:8000")
        if engine:
            s.add_argument("--engine", default="vllm", choices=sorted(engines.ADAPTERS))
            s.add_argument("--engine-file", metavar="FILE", help="JSON engine file (launch, cmd_template, help_cmd, knobs); needed for basalt")

    s = sub.add_parser("profile", help="the box: GPUs, memory, engine binaries")
    common(s)
    s.set_defaults(fn=cmd_profile)

    s = sub.add_parser("probe", help="which knobs this engine build has; with --endpoint, what the running server does")
    common(s, engine=True)
    s.add_argument("--endpoint", metavar="URL")
    s.add_argument("--model", help="with --endpoint: also ask the server one tiny streamed chat")
    s.set_defaults(fn=cmd_probe)

    s = sub.add_parser("bench", help="agent-traffic benchmark; finds the knee (the gateway's admission cap)")
    common(s, endpoint=True)
    s.add_argument("--model", required=True)
    s.add_argument("--levels", default="1,2,4,8,16,32", help="concurrencies to try, comma separated")
    s.add_argument("--agents", type=_posint, default=8)
    s.add_argument("--turns", type=_posint, default=3)
    s.set_defaults(fn=cmd_bench)

    s = sub.add_parser("tune", help="lossless-first search for a faster config that passes the quality gate (starts the engine)")
    common(s, engine=True)
    s.add_argument("--model", required=True, help="model path or name, as the engine takes it")
    s.add_argument("--config", metavar="FILE", help="JSON object: the config in use now (canonical knob names)")
    s.add_argument("--concurrency", type=_posint, default=8)
    s.add_argument("--agents", type=_posint, default=8)
    s.add_argument("--turns", type=_posint, default=3)
    s.add_argument("--knobs", help="only these knobs, comma separated")
    s.add_argument("--allow-lossy", action="store_true", help="also try lossy knobs (kv_dtype); still gated")
    s.add_argument("--max-trials", type=_posint, default=30)
    s.add_argument("--port", type=int, default=8000, help="port written into the printed launch command")
    s.add_argument("--ready-timeout", type=_posint, default=600)
    s.add_argument("--swap-out", metavar="FILE", help="also write a llama-swap config for the winner")
    s.add_argument("--name", default="model", help="the model's name in that llama-swap config")
    s.set_defaults(fn=cmd_tune)

    s = sub.add_parser("serve", help="the gateway: sticky routing, admission at the knee, priorities, failover")
    common(s, out=False)
    s.add_argument("--endpoint", action="append", metavar="URL", help="an upstream (repeat for more); needs --cap or --cap-from")
    s.add_argument("--cap", type=_posint, help="requests in flight per upstream (the knee)")
    s.add_argument("--cap-from", metavar="FILE", help="a bench result file; its knee is the cap")
    s.add_argument("--config", metavar="FILE", help="JSON gateway config (several upstreams, each with its own cap and key_env)")
    s.add_argument("--host", default="127.0.0.1")
    s.add_argument("--port", type=int, default=8792)
    s.add_argument("--log", metavar="FILE", help="request log (default: a new private directory)")
    s.set_defaults(fn=cmd_serve)
    return p.parse_args(argv)


def main(argv=None, out=None):
    out = out or sys.stdout
    try:
        args = parse(sys.argv[1:] if argv is None else argv)
        return args.fn(args, out)
    except (CliError, argparse.ArgumentTypeError, engines.ConfigError, gate.GateError, gateway.GatewayError, swap.SwapError, tune.LaunchError, OSError, ValueError) as e:
        print(f"orchestrator: {type(e).__name__}: {e}", file=sys.stderr)
        return 2
