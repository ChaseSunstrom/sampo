# Local builder timing, 2026-11-22 (T-6090)

Three headless local builder runs (`sampo code --task ID --model <local profile> --lane --plain --restart --deadline 1800`)
on the local endpoint. T-5949 returned a commit; T-5965 and T-5907 stopped at the 1800 s deadline. Source: each
run's `code/<ID>.events.jsonl` (timestamps between events; a model call's time is the gap before its `tokens` event).

## Where the wall time went

| run | wall | calls | tokens in (sum) | tokens out | context first -> last | out tok/s (calls of 300+ out) | small calls (under 150 out) |
|---|---|---|---|---|---|---|---|
| T-5965 | 1818 s | 34 | 742,451 | 24,605 | 3,144 -> 39,839 | 47.0 (15 calls) | 12, median 2.7 s |
| T-5907 | 1805 s | 49 | 940,141 | 34,564 | 3,134 -> 33,348 | 41.3 (21 calls) | 22, median 2.9 s |
| T-5949 (returned) | 920 s | 21 | 364,610 | 16,928 | 3,120 -> 25,001 | 45.4 (9 calls) | 9, median 3.2 s |

| share of the wall | T-5965 | T-5907 | T-5949 |
|---|---|---|---|
| first (cold) call | 235 s (13%) | 168 s (9%) | 177 s (19%) |
| calls that timed out (300 s then 600 s retry) | 600 s (33%) | 300 s (17%) | 0 s |
| "whole output budget thinking, no text" retries | 311 s (17%) | 316 s (17%) | 165 s (18%) |
| other model calls | 647 s (36%) | 892 s (49%) | 403 s (44%) |
| tool runs and verify | 19 s (1%) | 112 s (6%) | 160 s (17%) |
| other | 6 s | 18 s | 15 s |

Findings:

- Generation speed is steady, 41 to 47 output tokens/s; a small call is about 3 s. Speed is not the cause.
- Stalls are: the first call (168 to 235 s, the model loading cold, with 82 to 295 output tokens), call timeouts
  (300 s each; two in T-5965 cost 600 s together) and thinking-only calls (the whole output budget spent thinking, then a
  retry with thinking off, 125 to 186 s each). Together 43% (T-5949), 59% (T-5907) and 63% (T-5965) of the wall.
  A run with two stalls gets under 1000 s of useful model time out of 1800 s.
- Tools and verify are 1 to 17% of the wall. Running the tests is not what is slow.
- The context grows from about 3k to 33k to 40k tokens; the sum sent is 364k to 940k tokens per run, so each of
  the later calls re-reads 25k to 40k tokens. That is why the late calls are slow, and why a call near the end of
  a long step can time out.
- Both failed briefs have one step ("test-first ... implement"), and the deadline is a flat 1800 s whatever the plan
  holds.
- The deadline stop exits 1, so `local_run` reads it as a failed lane. smith.py's own text on the stop says
  `fm code --resume ID carries on`, but nothing resumes.
- T-5965's verify `python3 plugin/tests/run.py test_lanes -k BriefRanges` named a class that did not exist yet (the
  test is the thing the step writes). Its exit 1 ("no test matches") was counted as a failing fix, not a missing test:
  the stop line reads "with the verify still failing after 0 fix rounds".
  T-5907 had the same shape (`-k LaneRm`), but the model wrote the class itself.

## Fixes (T-6090)

1. A deadline scaled to the plan: 1800 s floor, plus 600 s per step past the first, capped at 5400 s.
2. A deadline stop (exit 75) resumes once with `--resume`; a second stop fails the lane as before.
3. A verify whose run says no test matches is a step to write the test, not a fix round.
4. A smaller per-step context for a local profile: fewer whole results kept, and a shorter read.

## Replay

The two briefs could not be replayed from this lane. T-5965 and T-5907 are both merged (the lane pilot resolved the
stopped lanes by hand), `sampo lane brief` refuses a closed task, and a replay in a scratch clone would register a
second project in shared state and hold one of the endpoint's two box-wide session slots for 30 to 90 minutes a run.
The fixes are proved by stub-server tests instead (the no-test round, the 75 exit, the resume that finishes with a
lane commit). What the replay would have to beat, from the three measured runs: a run with two stalls got under
1000 s of useful model time out of 1800 s; the deadline for a one-step brief stays 1800 s, so the resume (a second
window of up to 1800 s, the journal kept) is what gives the cut run its time; and the no-test verify that cost
T-5965 its fix rounds is now a write-the-test round. Left to run after the merge: `sampo lane local` on the next two
one-step briefs and read `local-run` for `local_resume`.

replay: cause: not run, both briefs are merged and cannot be re-briefed; measured stalls were 43 to 63% of an 1800 s wall (1 cold call 168 to 235 s, 300 s call timeouts, 125 to 186 s thinking-only retries), so the resume adds up to 1800 s of window for a stalled run
