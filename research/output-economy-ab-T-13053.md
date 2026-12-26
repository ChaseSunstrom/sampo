# T-13053: output-economy mode (Ponytail) A/B on one task (2026-12-12)

Verdict: on this task Ponytail's output-economy mode did not reduce output. Output tokens went up about 24% and cost per run went up about 5%. Lines changed were about 6% fewer, inside the noise. The README's ~54% claim is not reproduced here. This is n=3 per arm on one tiny task, so treat it as a weak result.

## Method

- **Arm off:** `claude -p` with `--settings '{"enabledPlugins":{"ponytail@ponytail":false}}'`. The init event lists no `ponytail` plugin, and no `PONYTAIL MODE ACTIVE` context appears in the stream (checked in all 3 files).
- **Arm on:** same command with `"ponytail@ponytail":true`. The init event lists `ponytail`, and the mode context is injected once per run.
- **Model:** `claude-haiku-5-5` for both arms (the README's claim was measured on Haiku 4.5).
- **Task (identical prompt in both arms):** add `median(xs)` to `stats.py`, with the even-length average and `ValueError` on empty input, plus unit tests in `tests/test_stats.py`. Do not change `mean()`. Run `python3 -m unittest discover -s tests`.
- **Fixture:** a two-function Python file with 2 tests, copied fresh for every run. Each run is a separate process with `--no-session-persistence` and `--max-budget-usd 0.5`.
- **Measured per run:** `num_turns`, tokens from the result `usage` block, `total_cost_usd`, lines changed (added plus removed lines in `diff -u` against the fixture), and the unittest exit code.
- **Not controlled:** the global Sampo and plugin context loads in both arms, and it dominates the input tokens (cache reads of 98k to 286k per run). Cache hit rates vary a lot between runs, so total tokens are noisy. Cost and output tokens are the steadier numbers.

## Results

| arm | run | turns | input | cache write | cache read | output | total tokens | lines changed | tests | USD |
|---|---|---|---|---|---|---|---|---|---|---|
| off | 1 | 5 | 6 | 30,472 | 98,914 | 1,904 | 131,296 | 39 | pass | 0.0080 |
| off | 2 | 7 | 14 | 21,356 | 286,480 | 2,822 | 310,672 | 39 | pass | 0.0085 |
| off | 3 | 7 | 10 | 21,373 | 199,101 | 2,807 | 223,291 | 35 | pass | 0.0077 |
| on | 1 | 8 | 12 | 23,865 | 255,079 | 3,567 | 282,523 | 33 | pass | 0.0091 |
| on | 2 | 7 | 10 | 23,264 | 207,398 | 3,055 | 233,727 | 38 | pass | 0.0083 |
| on | 3 | 7 | 10 | 23,712 | 207,447 | 2,716 | 233,885 | 35 | pass | 0.0082 |

Means per arm:

| arm | output tokens | total tokens | lines changed | USD per run | tests passed |
|---|---|---|---|---|---|
| off | 2,511 | 221,753 | 37.7 | 0.00807 | 3 of 3 |
| on | 3,113 (+24%) | 250,045 (+13%) | 35.3 (-6%) | 0.00851 (+5%) | 3 of 3 |

All 6 runs passed their unittest suite. The suite is the agent's own, so this shows the code runs against its own tests, not that the `median` is independently checked. The `on` arm's code is shorter on average, but its run-to-run spread (33 to 38 lines) overlaps with the `off` arm's spread (35 to 39).

## Reading

- The mode did not cut output. Its one measurable effect was more output tokens and a slightly higher cost.
- The lines-changed gap is about 2 lines, and the ranges overlap. It is not evidence of less code.
- The fixture is small and close to minimal. Ponytail's own README says its savings are near zero where the code is already minimal, so this task is a poor test of its claim.
- Input-side overhead (Sampo and plugin context, about 20k cache writes per run) is the same in both arms. The mode's injected text adds to output, not to the fixed overhead.

## Caveats

- n=3 per arm, one synthetic task, one model. The noise in lines and tokens is about as large as the differences.
- The README's measurements (n=4, FastAPI and React repo, Haiku 4.5) are not reproduced here.

## What would settle it

- At least 4 runs per arm on 3 or more real tasks in a real repo (the README's setup).
- Compare output tokens and USD first, since they are steadier than total tokens.

## Decision

Keep Ponytail's output-economy mode out of Sampo. It is already off for this project (T-4130), and this measurement gives no reason to turn it on. The README's savings claim needs the larger test above before anyone adopts it.

Cost of this measurement: about $0.05 in total for the 6 runs in the table. Raw stream files stayed in the lane's `.fm-scratch/ab/out/` (gitignored), and the runner is `.fm-scratch/ab/run_ab.sh`.
