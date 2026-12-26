# Compare local Sampo models

These commands measure installed models. They leave role defaults alone. An enabled loopback chat profile is required for inference. Reporting and ranking run offline. The Sampo model switch, job restrictions and GPU lease still apply.

## Measure serving

```sh
sampo smaller serve --profile BASE --profile ACTOR --json
sampo smaller pick --floor 8 --json
```

Use names from models.json. Without a profile, serve checks all configured loopback chat profiles in sequence. One short counting request is capped at 64 generated tokens. The cold Ollama request asks for a 20 second residency. A busy lease, insufficient memory or unknown model size prevents a new load. The size is the resident footprint when available. An unknown VRAM share stays empty. A wall rate includes startup and prefill and is labeled separately from server rates.

The project state directory holds research/models/serve.jsonl and serve-pick.json. A later failed probe disqualifies the previous success. Pick uses the newest valid held-out exam gap row per profile. The default minimum is eight generated tokens per second. Ties on pass rate use the Wilson lower bound, then speed. The paired sign test compares only the common cases in the same run. Different runs cannot establish a gain. Profile names can be reused, so refresh grades and measurements together whenever weights change.

## Supply held-out evidence

Choose a Sampo exam RUN with an existing graded reference and replace the profile placeholders. Run the local exam in a disposable checkout if ordinary Smith answers must be preserved. The normal exam replaces that arm's answer files. Saved grade lines are retained. The gap command below reads existing references.

```sh
sampo exam run RUN --agent smith --model BASE --split holdout
sampo exam run RUN --agent smith --model ACTOR --split holdout
sampo exam gap RUN
sampo smaller pick
```

## Compare compression

```sh
sampo smaller squeeze BASE --variant DRAFT --margin 5
sampo smaller squeeze FULL --level q4_K_M --level q3_K_M --margin 5
```

The first form probes an existing named local alternative and creates no weights. The second explicitly authorizes creation or reuse of quantized Ollama models on that server and registration in models-variants.json. It needs an installed F16 or BF16 source, sufficient disk and a measured and graded base. Smaller eligible sources must have results first. With neither variants nor levels, the ordered levels are q8_0, q6_K, q5_K_M, q4_K_M, q3_K_M and q2_K. Specify levels to bound disk use. Named variants run first.

Each variant must serve and answer exactly the base's held-out IDs on its run. The exam uses temporary answer directories. A grade still contributes a normal exam ledger line. Each complete pair is saved to research/models/squeeze.jsonl before proceeding. A drop strictly over the margin in percentage points stops the sequence before the next creation. Repeating the command initiates a new measurement. No command here removes weights.

## File the report

```sh
sampo smaller report --actor ACTOR --base BASE --days 14 --check
sampo smaller report --blocker actor=T-2971 --check
sampo research show smaller-report
```

The first report starts a fixed window of 14 days unless given a different positive duration. State lives in research/models/smaller.json. The report writes the smaller-report research note and one smaller_report ledger event per invocation. It never starts a model or exam. Each missing part names a command. Use an actual blocker task for actor, pick or squeeze. Inside the window, --check exits 1 for any missing number. At expiry a missing part still appears as missing and must have a named blocker to pass the reporting check. That check certifies disclosure, never model quality or task completion.
