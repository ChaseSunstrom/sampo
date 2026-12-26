# Planning memory and comparing model variants

## Estimate memory

```
sampo bigmodel fit [--model TEXT] [--vram GB] [--ram GB] [--nvme GB] [--bits N] [--catalog FILE]
```

Use a catalog or one of the built-in models. The estimate divides shared weights and routed experts between VRAM and RAM. NVMe streaming is opt-in. The result shows where the weights could fit and an upper bound on tokens per second based on bandwidth. Allow room for the runtime, active contexts and other processes. A memory estimate cannot predict code quality.

## Inspect expert usage

```
sampo bigmodel route LOG --model NAME --target GB [--catalog FILE] [--json]
```

The routing log uses one JSON object per token and layer, such as `{"layer":3,"experts":[17,90]}`. Use a representative workload. The reader accepts at most 131,072 combinations of layers and experts, 256 KiB per row and 2 GB per log. Check skipped records and layers without observations before interpreting the result.

Experts with at least 1.5 times their even share start at 4 bits. Other experts start at 2 bits. Below one tenth of the even share the planner may propose pruning, provided the layer has at least ten routing choices per expert on average. Remaining space raises precision for frequently used experts first. A target below the minimum returns exit 1 with the shortfall. This command changes no weights.

## Compare held-out outcomes

```
sampo bigmodel squeeze PLAN --runner CMD [--margin POINTS] [--vram GB] [--ram GB] [--timeout S] [--out FILE]
```

Use a JSON list of at least two steps, for example `[{"name":"base","footprint_gb":28},{"name":"q4","footprint_gb":16}]`. The first step supplies the baseline. Footprints may stay constant or decrease. They are inputs to the estimate. Measure actual peak memory separately.

Supply a trusted local evaluation command. It runs once per step and receives that step as JSON on standard input. Return one JSON object on standard output, for example `{"rename":true,"retry":false}`. The order can change. Every step must supply the same IDs exactly once. Each row stores a digest of the sorted IDs. Keep the scenarios and grading rules fixed throughout the comparison.

For older runners, arrays of booleans still work. They pair by position and cannot establish scenario identity. Keep exactly the same order for every step. Switching formats within one comparison stops the run.

The default log is a `bigsqueeze.jsonl` file that the run writes under research/models. Each row records the pass rate, paired wins and losses, exact sign-test probability and Wilson lower bound. The comparison stops at the first loss of more than five percentage points against the base by default. A runner failure leaves earlier rows intact. Keep the JSON reply within 1 MiB. A timeout or oversize response stops the runner process group. Use the results for review. No step changes the active model or deploys a compressed variant.

## Follow-up work

- T-10488 covers speculative decoding and measured speed against the same model without a draft.
- T-10489 covers distillation and comparison with a frontier model by scenario type.
