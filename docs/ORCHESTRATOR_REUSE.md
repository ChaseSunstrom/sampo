# Inference layers Sampo can reuse

T-12980 research supplement, 18 December 2026

Keep [Sampo’s gateway](../orchestrator/README.md#the-gateway-and-the-cutover-from-llm_routerpy)
in charge of conversation affinity, admission by measured concurrency, priority and
failover before the first response byte. For several models sharing one GPU,
[Sampo already generates a llama-swap configuration](../orchestrator/swap.py).
That is the first integration to use when only one model fits at a time.

## Layer decisions

A reuse decision applies under the condition in its row. The router selects a
worker. A cache keeps previously computed attention keys and values (KV) available
to a worker. Either can be useful on its own.

| Component | Verdict | What it adds and when it helps |
| --- | --- | --- |
| llm-d | Skip | [llm-d](https://github.com/llm-d/llm-d) coordinates distributed inference on Kubernetes. The two-host design has no Kubernetes scheduling requirement. |
| vLLM production-stack router | Skip | Its [router](https://github.com/vllm-project/production-stack#router) discovers backends on Kubernetes and can route by session. The mixed-engine gateway already handles affinity and failure recovery. |
| SGLang router | Reuse | Behind one gateway upstream, use [cache-aware routing](https://docs.sglang.io/docs/advanced_features/dp_dpa_router_guide) if several SGLang workers serve the same model and tokenizer. Worker KV events can guide prefix placement. One worker gives the router no choice to make. |
| SGLang HiCache | Reuse | For repeated long prefixes evicted from GPU memory, evaluate [HiCache](https://docs.sglang.io/docs/advanced_features/hicache_best_practices) on the SGLang worker. Each instance has its own host cache. Only the optional storage tier supports sharing between instances. Check host memory pressure and p95 time to first token including transfers. |
| NVIDIA Dynamo | Skip | [Dynamo](https://github.com/ai-dynamo/dynamo) can schedule prefill and decode independently. Reconsider if there are dedicated GPU pools for these phases. |
| LMCache | Reuse | If vLLM repeatedly evicts useful prefixes, evaluate its [KV transfer connector](https://docs.lmcache.ai/getting_started/quickstart.html) after checking [compatibility across the runtime, connector and backend](https://docs.lmcache.ai/getting_started/compatibility.html). Measure retrieval time against recomputing the prefix. Cross-engine KV compatibility remains unverified. |
| AIBrix | Skip | [AIBrix](https://github.com/vllm-project/aibrix) manages inference workloads and autoscaling on Kubernetes. Fixed upstreams have no demand for replica autoscaling. |
| LiteLLM | Reuse | If clients need separate credentials, consider [virtual keys](https://docs.litellm.ai/docs/proxy/virtual_keys) at the client boundary. Keep one owner of retries and avoid adding a second [load balancer](https://docs.litellm.ai/docs/proxy/load_balancing). |
| GPUStack | Skip | [GPUStack](https://github.com/gpustack/gpustack) manages GPU workers and model deployment across a cluster, including vLLM and SGLang. Reconsider if provisioning workers becomes a requirement beyond routing to configured endpoints. |
| llama-swap | Reuse | [llama-swap](https://github.com/mostlygeek/llama-swap) starts the requested model on demand. Use the existing configuration writer for exclusive GPU use. Interleaved model requests can incur repeated cold starts. |

For a cache or router trial, compare the same prompt mix and concurrency with
the feature off and on. Separate repeated prefixes from fresh prefixes. Check
throughput, p95 time to first token, errors and peak memory before expanding use.
The [gateway cutover procedure](../orchestrator/README.md) requires matching or
beating both throughput and p95 latency at the concurrency agents actually use.

## Build evidence

The available Sampo records do not establish current installations on either
host. Unknown includes both an unrecorded build and an unconfirmed installation.
The release references below document public interfaces only.

| Engine | This box now | JARVIS now | Evidence available to Sampo |
| --- | --- | --- | --- |
| vLLM | Unknown | Unknown | [Adapter and help commands](../orchestrator/engines.py#L213-L227) |
| SGLang | Unknown | Unknown | [Adapter and help commands](../orchestrator/engines.py#L228-L242) |
| llama.cpp | Unknown | Unknown | [Server adapter](../orchestrator/engines.py#L243-L257) |
| Basalt | Unknown | Unknown | [Local run](LOCAL_EVAL.md) and [local inventory](SAMPO_MAP.md#L203) record historical use of Basalt 0.7.3. |

To verify each row, obtain dated, redacted version and help output from the
owner of each host, using the executable and environment that serve the model.
Record the host, engine, package or build ID, command, exit status and evidence
link together. Omit credentials, endpoints and private paths. An absent package
in one environment says nothing about another environment.

1. For vLLM collect `vllm --version` and `vllm serve --help=all`. If only
   `vllm serve --help` works, mark its coverage as partial.
2. For SGLang collect `python3 -m pip show sglang` (name and version only)
   and `python3 -m sglang.launch_server --help` using the same interpreter.
3. For llama.cpp keep the full build number and commit from
   `llama-server --version` with `llama-server --help`.
4. For Basalt obtain the build identifier and the maintainer’s supported
   interface for that build. Request documented help output if available.

Match the release documentation to each build, then compare the captured text
offline with [`Adapter.probe_text`](../orchestrator/engines.py#L104-L152).
The adapter falls back to its pinned table on unreadable help or no known flag
matches. Leave support unverified in either case. A flag match alone cannot
prove accepted values, defaults, model compatibility or support for an entire
group of flags. Check these against the corresponding build before use.

## Public controls by reference release

These examples cover [Sampo’s built-in tuning controls](../orchestrator/engines.py#L41-L68)
and related limits. Keep candidate settings separate from deployment defaults.
The [tuner](../orchestrator/tune.py#L34-L92) requires a throughput gain above
5% by default and confirms the winner on a fresh launch. Its [quality checks](../orchestrator/gate.py)
cover answer agreement, valid tool JSON and errors. KV precision changes require
explicit permission for lossy trials and still undergo those checks.

### vLLM v0.12.0

The [v0.12.0 server CLI](https://docs.vllm.ai/en/v0.12.0/cli/serve/) exposes
`--enable-prefix-caching` and `--no-enable-prefix-caching` for prefix reuse,
and `--enable-chunked-prefill` and `--no-enable-chunked-prefill` for dividing
prefill work. `--max-num-seqs` limits sequences per iteration and
`--max-num-batched-tokens` limits tokens per iteration. `--max-model-len`
bounds context length. `--gpu-memory-utilization` budgets GPU memory and
`--kv-cache-dtype` selects KV precision. `--speculative-config` takes a
structured speculative decoding configuration. `--kv-transfer-config` selects
a KV transfer configuration. Confirm connector support separately for this build.

### SGLang v0.5.9

The [v0.5.9 server argument definitions](https://github.com/sgl-project/sglang/blob/v0.5.9/python/sglang/srt/server_args.py)
include `--disable-radix-cache` for switching off prefix reuse and
`--chunked-prefill-size` for prefill chunks. `--max-running-requests` caps
active requests, `--max-total-tokens` bounds the token pool and
`--context-length` controls context length. `--mem-fraction-static` budgets
static memory and `--kv-cache-dtype` selects KV precision.
`--speculative-algorithm` and `--speculative-num-steps` select a method and
step count. `--enable-hierarchical-cache` enables HiCache. Check
`--hicache-ratio` and `--hicache-size` for host cache sizing on this release.

### llama.cpp b9000

The [b9000 server options](https://github.com/ggml-org/llama.cpp/blob/b9000/tools/server/README.md)
include `--cache-prompt` and `--no-cache-prompt`. `--cache-reuse` requires
prompt caching. `--parallel` controls slots and `--ctx-size` controls context.
`--batch-size` sets the logical batch and `--ubatch-size` the physical batch.
`--gpu-layers` controls GPU offload and `--flash-attn` selects flash attention.
Specify both `-ctk` and `-ctv` for key and value cache types. Check
`--spec-type` and `--draft-max` for speculative decoding. The latter is the
spelling documented here among the adapter’s alternative draft limits.

### Basalt 0.7.3 historical run

The [local evaluation](LOCAL_EVAL.md#L76) recorded one slot, context 4096,
direct PLE reads, NVFP4 KV and disabled speculative decoding and extended
thinking. It used 8192 MiB RAM and 2048 MiB VRAM reserves. The service reached
its temporary 15 GiB memory limit. These are observations from one trial.
Public flag spellings and ranges remain unknown. The [engine file example](../orchestrator/README.md)
illustrates the configuration format. Keep the [Basalt adapter](../orchestrator/engines.py#L258-L290)
without tuning candidates until a verified launch template and supported knob
definitions are available.
