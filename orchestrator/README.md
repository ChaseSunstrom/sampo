# orchestrator

A stdlib-only layer over vLLM, SGLang, llama.cpp and Basalt (T-12981). It measures the box and the engine, finds a faster
launch config that gives the same answers, and routes agent traffic to the engines. It uses each engine's public flags
and its OpenAI-compatible API only: nothing is forked, patched or monkey-patched.

```
python3 -m orchestrator profile|probe|bench|tune|serve [options]        # dry run unless --run
python3 -m unittest discover -s orchestrator/tests                      # fake engines on 127.0.0.1, no GPU, no LAN
```

Every subcommand prints a plan and does nothing until you add `--run`. Keys are never arguments: `--key-env NAME` names
an environment variable. Every file the package writes is created 0600 through a path a symlink cannot redirect
(`_files.py`); a log goes in a private directory the package made.

| Module | What it does |
|---|---|
| `profile.py` | GPUs (nvidia-smi), RAM, engine binaries on PATH; saved as JSON |
| `engines.py` | one adapter per engine: the canonical knobs (prefix caching, chunked prefill, max seqs, batched tokens, GPU memory, speculative k, KV dtype, cache reuse, ubatch, flash attention) mapped to that engine's flags; a probe reads the build's `--help` and says which exist, falling back to a pinned table (marked `source: pinned`) when `--help` is unreadable; Basalt takes its launch template and knob table from an engine file because its flags are not public |
| `bench.py` | agent traffic: one shared system prompt, a context block per agent, several turns, a tool-call JSON every third request, streamed; tok/s, TTFT, errors; `find_knee` is the concurrency past which tok/s gains under 10% |
| `gate.py` | the quality gate. Exact equality at temperature 0 fails even between two runs of one config, so the baseline's own run-to-run agreement (word-level similarity of its two runs) minus 0.01 is the bar (one changed word in a 40-word answer is 0.975, so it fails at a stable baseline), plus tool-call JSON validity and no errors. A baseline that disagrees with itself below 0.5 raises: nothing is tuned against noise |
| `tune.py` | coordinate ascent: the incumbent plus one change per trial, same concurrency, kept only if the gate passes and tok/s gains 5%; lossy knobs only with `--allow-lossy` and still gated; the winner is relaunched once to confirm; a config that cannot launch is a recorded trial |
| `swap.py` | writes a llama-swap config from the tuned argv (one box, several models, one GPU) |
| `gateway.py` | the proxy that replaces `llm_router.py` (below) |
| `cli.py` | the command line |

## Use

```
python3 -m orchestrator profile --run --out box.json
python3 -m orchestrator probe --engine vllm --run --endpoint http://127.0.0.1:8000 --model MODEL
python3 -m orchestrator bench --run --endpoint http://127.0.0.1:8000 --model MODEL --out bench.json   # its "knee" is the cap
python3 -m orchestrator tune  --run --engine vllm --model MODEL --config current.json --out tuned.json
python3 -m orchestrator serve --run --endpoint http://127.0.0.1:8000 --cap-from bench.json
```

`tune --run` starts the engine itself once per trial (two runs for the baseline, one per candidate, one to confirm):
stop the engine that is serving first, a second copy will not fit the GPU. It never edits a running service; it prints
the winning config and the launch command, and `--swap-out FILE` writes the llama-swap entry.

For Basalt (or any server with no public flags) give an engine file:

```json
{"engine": "basalt", "cmd_template": ["basalt", "serve", "{model}", "--port", "{port}"],
 "knobs": [{"name": "max_seqs", "flags": ["--slots"], "kind": "int", "lossless": true, "candidates": [2, 4, 8]}]}
```

Without a template and knob table the adapter probes and benches an endpoint and proposes nothing.

## The gateway and the cutover from llm_router.py

The gateway keeps what `llm_router.py` does: a conversation sticks to one upstream (`metadata.user_id`, else a hash of
the system prompt and first message), a new conversation goes to the upstream with the fewest active conversations per
slot, an upstream that refuses or answers 5xx before the first byte is marked down for a while and the request moves on,
one log line per request. It adds:

- The gateway reserves upload space before reading a body and releases it after the last attempt. The default
  `max_buffer_bytes` is 536870912 (512 MiB) across concurrent requests. This counts raw bodies only.
  A single request above 256 MiB or the configured budget gets 413. A busy buffer returns 429 with a retry delay.
  Uploads have 30 seconds to finish. Status exposes `buffered_bytes` and `max_buffer_bytes`.
- **admission at the knee**: each upstream takes at most `cap` requests at once; the rest wait in a bounded queue
  (`max_queue`, `queue_timeout`; past either the client gets a 429 with `retry-after`, and a 502 when no upstream is left);
- **priorities**: `x-agent-priority: lead|builder|shadow` (default `builder`; the header is not forwarded). Lead is served
  before builder before shadow, first come first served inside one; a request that fails over keeps its place;
- **multi-box**: any number of upstreams from a JSON file, each with its own cap and, optionally, `key_env`;
- `GET /gateway/status`: upstreams, in flight, queue, counters, answered locally.

The client's `authorization` and `x-api-key` pass through to a loopback upstream without a `key_env`. An upstream with a
`key_env` gets its key instead (`llm_router.py` swapped in a backend key; a missing variable is an error, never a keyless
call). An upstream off loopback without a `key_env` gets neither header: the client's key never crosses the LAN to a box
it did not name, so that box answers with its own auth or a 401, and it needs a `key_env` to be used. The gateway checks no key
itself: keep `--host 127.0.0.1` unless a firewall does. With any upstream `key_env` (or `--key-env`) the gateway refuses
to listen beyond loopback at all, since anyone reaching the port would spend that key. A key is never sent over plain
`http://` beyond loopback, by any command: the gateway, `probe`, `bench` and `tune` refuse it, so a LAN box with a key
needs an `https://` url (a TLS-terminating proxy in front of the engine does it). `tune --run` starts the engine itself,
probes it without the key, and checks that the listening socket on its port belongs to the process it started (Linux
`/proc`) before any keyed request; an engine started inside a container is refused for that reason.

`gateway.json`:

```json
{"upstreams": [{"name": "local", "url": "http://127.0.0.1:8000", "cap_from": "bench-local.json"},
               {"name": "lan", "url": "https://192.168.1.50:8000", "cap": 4, "key_env": "LAN_BOX_KEY"}],
 "queue_timeout": 120, "max_queue": 256, "down_secs": 60, "sticky_wait": 10, "log": "/path/gateway.log"}
```

Cutover, one step at a time, with `llm_router.py` left in place as the fallback:

1. `bench --run --out bench-NAME.json` against each engine; the `knee` is its cap.
2. `serve --config gateway.json` (the dry run) and read the plan; fix what it names.
3. Start the gateway on a spare port (`serve --run --config gateway.json --port 8793`) beside the router on 8792, and run
   `bench` through each front (`--endpoint http://127.0.0.1:8792`, then `:8793`) with the same `--levels`. The gateway
   replaces the router only when it matches or beats it on tok/s and p95 TTFT at the levels the agents really run at.
4. Then change the line in `run_keeper_local.sh` that starts `llm_router.py` to
   `python3 -m orchestrator serve --run --config gateway.json` (default port 8792, so no client changes). To go back,
   restore that line: the router and its log are untouched.

## Not covered by the tests (needs a run on the LAN box)

The tests use fake engines. Still to confirm live: the real `--help` flags of each installed engine (the pinned table is
a fallback, marked as such), `ProcessLauncher` on a real GPU, Basalt's actual flags, the gateway under real Claude
traffic (long streams, client hang-ups, the LAN box's shorter context), and cap values from a bench knee on real hardware.
