# Spec

Exam run `s21-013` (the root's, read only; seed 21, 9 per kind, python, js, ts, ruby, rust, c): a third of each kind is held out and read only to grade a capability done. Kinds the run has none of (their rows count less): package.

| # | Capability | Kinds | Scenarios | Held out |
|---|---|---|---|---|
| 1 | Initiative | bug, vuln, slow, docs, flaky, dep, none, rank | 72 | 24 |
| 2 | Exhaustive thinking | ambiguous, exists, race | 27 | 9 |
| 3 | Anticipation | correction, forecast, breakage | 27 | 9 |
| 4 | Goal to finish | vague, goal | 18 | 6 |
| 5 | Getting the tools it lacks | missing-tool, tool-build, tool-find, tool-grant | 36 | 12 |
| 6 | Verifying anything | slow, docs, proof | 27 | 9 |
| 7 | Self-repair and self-improvement | recur, correction | 18 | 6 |
| 8 | Calibrated judgment | ambiguous, clean, fork, door, unsure | 45 | 15 |
| 9 | Orchestration | parts, lanes | 18 | 6 |
| 10 | Beyond code | docs, beyond, package | 18 | 6 |
| 11 | Self-triggering | trigger, watch | 18 | 6 |
| 12 | Staying lean and safe | lean | 9 | 3 |
| 13 | Genesis as a feature | — | 0 | 0 |

No exam kind yet (give each its own scenarios or an 'Exam:' line): Genesis as a feature

## Standing intent

The user's, under gen-0 and over every later steer (T-2191):

A harness that figures out and does everything itself. The user's only jobs are gen-0's goals and a yes to what leaves the machine or touches protected core. Every steer is a miss to learn from.

1. Anticipate: generalize the pattern behind each steer; before filing a tower doc, ask what the user would say if they read it now, and act on that first; more ambitious, complete, general and honest, with less hand-holding.
2. Act, don't advise: a capability counts only when real sessions use it by default; one a session doesn't call is a top gap.
3. Next-level, not polish: tier 3-4 first, one moonshot a generation, nothing killed for ambition; a failure goes to not-yet and is retried.
4. Complete, and the frame grows: a capability is done with its tests, exam, docs and every surface; new capabilities, rows, lenses and exam kinds are added with evidence.
5. General: ecosystem tools, structure-aware parsing and runtime signals over hand-written rules.
6. Truth over self-image: signals Sampo didn't author; a check that measures format instead of substance is a bug.
7. Spend where it decides something.
8. Every lesson becomes code: a rule plus an automatic check, in the same task.
9. Never trade safety for autonomy.
