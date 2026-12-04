# T-2983 time-travel backtest (code-bench generations)

Source: ~/.claude/foreman/state/code-bench.jsonl (16 runs; 11 with a model). Script: research/models/elo_backtest.py. Output: research/models/T-2983-elo-backtest.txt.

```
BACKTEST: generation g (run order). Decider = eligible model (>=4 valid earlier outcomes) with the best earlier closed-rate.
          Scored only where the decider was itself run at g (no future data used); worse than the last scored g is flagged.
  g00 2026-11-04 run=jarvis           decider: none eligible yet
  g01 2026-11-04 run=gpu-qwen4        decider: none eligible yet
  g02 2026-11-04 run=gpu-gemma4b      decider=gpu-qwen4        rate-earlier=0.80  scored-at-g: n/a (decider not run at g)
  g03 2026-11-04 run=gpu-granite8     decider=gpu-qwen4        rate-earlier=0.80  scored-at-g: n/a (decider not run at g)
  g04 2026-11-04 run=gpu-qwen9        decider=gpu-qwen4        rate-earlier=0.80  scored-at-g: n/a (decider not run at g)
  g05 2026-11-04 run=gpu-ornith9      decider=gpu-qwen4        rate-earlier=0.80  scored-at-g: n/a (decider not run at g)
  g06 2026-11-04 run=gpu-gemma12      decider=gpu-qwen4        rate-earlier=0.80  scored-at-g: n/a (decider not run at g)
  g07 2026-11-04 run=gpu-gptoss20     decider=gpu-qwen4        rate-earlier=0.80  scored-at-g: n/a (decider not run at g)
  g08 2026-11-06 run=jarvis-nothink   decider=gpu-qwen4        rate-earlier=0.80  scored-at-g: n/a (decider not run at g)
  g09 2026-11-06 run=gpu-gemma12-32k  decider=jarvis-nothink   rate-earlier=1.00  scored-at-g: n/a (decider not run at g)
  g10 2026-11-06 run=gpu-mimo9        decider=jarvis-nothink   rate-earlier=1.00  scored-at-g: n/a (decider not run at g)
BACKTEST SUMMARY: 0 of 11 generations scoreable; worse-than-previous generations: none
```

Verdict (criterion 5): NOT-YET. The decider cannot be scored on its own generation in any of the 11 generations (0 of 11 scoreable), so no improvement curve exists to file and no regression can be named. Existing rows are one run per model, so the time-travel test needs repeated generations of the same models.
