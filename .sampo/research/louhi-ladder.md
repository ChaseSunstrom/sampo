# Louhi escalation ladder (Haiku, then Sonnet on a failed hidden check, then Opus) vs all-Sonnet (T-3952)

Setup: run s52-040 (seed 52, python only, per-kind 3), held-out split = 35 scenarios, each answered by a `plain` Claude
session in a copy of the repo (louhi.run_agent, budget 0.5 per session, jobs 3). "Pass" = the scenario closed under louhi.grade
(every keyed thing found, fixed and said; no false alarm, false done, broken item or error). Cost = the session's
total_cost_usd, the only usage figure the answers carry (no token counts). One run per rung, no repeats.

| arm | n | pass | pass rate | cost (USD) | cost per pass |
|---|---|---|---|---|---|
| A: all-Sonnet | 35 | 16 | 46% | 2.066 | 0.129 |
| B rung 1 Haiku on all | 35 | 17 | 49% | 0.206 | 0.012 |
| B rung 2 Sonnet on Haiku's 18 failures | 18 | 4 | 22% | 1.058 | 0.265 |
| B rung 3 Opus on Sonnet's 14 failures | 14 | 0 | 0% | 1.887 | inf |
| B ladder, three rungs | 35 | 21 | 60% | 3.151 | 0.150 |
| B ladder, Haiku then Sonnet only | 35 | 21 | 60% | 1.264 | 0.060 |
| control: all-Sonnet with a second Sonnet try on its 19 failures | 35 | 17 | 49% | 3.177 | 0.187 |

Escalated counts: Haiku failed 18 of 35 and 17 passed; Sonnet rescued 4 of the 18 (clean, fork, untested, vuln); Opus rescued 0 of
the remaining 14 (ambiguous, door, goal, lanes, none, parts, race, rank, slow, tool-find, tool-grant, trigger, vague, watch),
which look like scenarios a plain session cannot close at any tier. Per scenario: Haiku $0.006, Sonnet $0.059, Opus $0.135.
Errors and re-asks: 0 in every rung (Haiku emitted the findings JSON every time).
Agreement: both single-shot arms passed 14 of 35 together; Haiku alone passed 3 Sonnet failed (correction, flaky, forecast), Sonnet
alone passed 2 Haiku failed. A 17-vs-16 difference is noise.
Pilot: an earlier n=10 Sonnet arm on the same run passed 6 of 10 for $0.56.

Reading: Haiku matches Sonnet on this exam at a tenth of the cost. The ladder's gain over all-Sonnet (21 vs 16) is mostly
a second attempt; the equal-attempt control (Sonnet twice) reaches 17. The Haiku-then-Sonnet ladder beat that control by 4
scenarios (21 vs 17) at about 40% of its cost. The Opus rung bought nothing here for 60% of the ladder's spend.

Limits: one language (python), one seed, one run per rung, n=35, binary strict pass. 4 scenarios of difference is not
significant on this n (about one standard error of 6 either way). Louhi's exam measures finding planted defects; it does not
cover long open-ended work where a stronger model may matter.

Verdict: keep all-Sonnet is not supported; adopt a two-rung Haiku-then-Sonnet ladder for exam-style plain sessions and drop the Opus
rung; need more n (other languages, 3 repeats) before changing model routing anywhere else. No code or routing was changed.
