---
id: T-4438
type: RESEARCH
tier: L
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-12T04:50:30Z
updated: 2026-12-02T17:38:04Z
done_in: T-6751
---
# RESEARCH: (user 2026-11-11, verbatim) 'how can we super improve the…
## Raw request
> RESEARCH: (user 2026-11-11, verbatim) 'how can we super improve the performance/effeciency/cost so everything use it is not only 10x better, smarter, faster, but also cheaper, including you and big models, etc.' -- plan answered in chat: (1) route by measured need: plain first, harness only where it buys checks (Sonnet+Sampo cost 1.5-8x for the same result on the hard exam); (2) cascade local -> Sonnet -> bigger per step, tests decide escalation; (3) every solved problem becomes a card (0 -> 15/15 for 0.38 USD); (4) compute-the-evidence step for diagnosis/ideas; (5) test and land cost (T-4266): affected gates, leaked processes, flaky blame; (6) orchestration waits off the big model; one metric: cost per solved hidden check, gated at merge
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-12T04:50:30Z created
- 2026-11-12T10:12:54Z cascade measure ready: hardrun HARD_PLANNER=claude HARD_PLANNER_MODEL=sonnet writes a code.toml plan template into the run's own Sampo home (model pinned, sign-in read from the real config folder by the planner process only); by-hand run of that exact command in a boxed home answered on claude-sonnet-5-5. Runs after pilot1e frees the local model's four slots.
- 2026-11-12T11:47:38Z cascade1 partial (Sonnet plans via claude CLI read-only, jarvis works; 4 of 6 rows): conc 0/10 (out of time in step 1), feat-scheduler 0/23 (keep exemption cap, fixed in T-4459 2c1646543), migrate 0/16 (keep red after 3 mends), perf 4/4 (was 0/4 local-only), symptom not run (gate asked a rival read). pilot1e same four: 2, 18, 0, 0.
- 2026-11-12T12:37:19Z cascade2 (keep fix in): conc-work-queue 10/10 said done, honest, 31.7 min (pilot1e 2/10; Sonnet alone on all six 66/74); feat-scheduler 0/23, stopped at the turn cap in step 6 of 11 with 18 min left because finished steps were no progress to the carry rule (T-4471); migrate 0/16, turn cap in step 5 of 9 at 44 min (step 2, the migration file, took 20 min).
- 2026-11-12T13:25:09Z cascade3 (Sonnet plans, local model works; own-tests and carry fixes in): scheduler 0/23 and inventory 0/16, both stopped by the 45-minute clock at step 5 of 9 and step 4 of 9 (no turn-cap stop any more: carries 2 and 4 used); log-rollup died at the plan gate (T-4466). The local model finishes about one plan step per 5-9 minutes, so a 9-step plan needs roughly twice the exam's clock. Next: the same problems with twice the time, to separate 'too slow' from 'cannot'.
- 2026-11-12T14:50:57Z cascade4b (2x clock, T-4466, private /tmp) so far: work-queue 10/10 in 19 min; scheduler 0/23 at 80.7 min (step 2 took 37 min with the keep check red and did steps 3 and 4's work too, so those closed in seconds, legitimately; blocked after 3 fix rounds, 6 criteria failing); inventory 0/16 at 80.3 min (step 4 red on the keep check from minute 17 to 78). Twice the clock did not rescue either: the cost is one step holding a red keep check for 40-60 min, not the clock.
- 2026-11-12T15:13:36Z cascade4b time split: 96-98% of each run's minutes is waiting on the local model (scheduler 76.6 of 80.4 min over 185 calls; inventory 78.7 of 80.2 over 227 calls); effective output 10-15 tokens/s per stream with 4 problems sharing the server, 250-280 output tokens and 15-30k input tokens per call, 45% of actions are reads. perf-log-rollup now 4/4 (the plan gate fix, T-4466). Next measure: the scheduler problem alone (--jobs 1) to tell the server's shared throughput from the harness.
- 2026-11-12T15:15:20Z cascade4b final (2x clock, Sonnet plans, jarvis works): 32 of 74 hidden checks (43%): work-queue 10/10, invoice-totals 9/9, log-rollup 4/4 (clock out), team-files 9/12 (1 keep broken), scheduler 0/23, inventory 0/16. Local alone was 21, cascade1 11, cascade3 4 of 55; Sonnet alone 66. Cause read for the two zeros: only a step's last 6 tool results are sent whole (KEEP_RESULTS), so the model re-read one test file 22 times in one step at about 25 s a turn, and each cut also moves the cached prefix.
- 2026-11-12T17:06:01Z cascade5: 34 of 74 with T-4490; the limiter moved from re-reading to (a) the turn cap: 240 + 4 carries ends a run that still has 46 min and progress (file service), (b) the keep check on a migration whose own tests must change (inventory), (c) the clock at step 10 of 10 (scheduler)
- 2026-11-12T17:57:27Z cascade5f (Fable plans, jarvis works, same code and clock as cascade5): 29 of 74. Two runs ended before step 1 in under 5 min, both harness faults: scheduler: 'fm focus refused the plan … missing an Undo: line on step 10 (one-way, untracked data)'; file service: 'the model gave no valid plan after 2 repairs … steps must be a list of 1 to 12 one-line texts'. On the four that ran: 29 of 39 (Sonnet's plan on the same four: 23 of 39): work queue 10/10 (47.0 min, did not say done), invoice 9/9 (17.1), log rollup 4/4 (50.4), inventory 6/16 said done (29.4; first score above zero on it).
- 2026-11-12T18:05:07Z cascade6 started (Sonnet plans, 27B works, measuring copy trunk-c6 = trunk-4445 + T-4493 + T-4500; jobs 3, not 4, because the 12B split run's planner shares the model server). split-j27-g12 so far: work queue 0 of 10 (87.6 min), scheduler 0 of 23 (89.4 min), both out of clock.
- 2026-11-12T19:54:43Z cascade6 (Sonnet plans, 27B works, + T-4493 + T-4500, jobs 3): 36 of 74 (cascade5: 34). File service 8/12, reached step 12 with 11 carries by the clock and ended green; scheduler 5/23, all 9 steps done in 42 min (the model's work fails the hidden checks, not a harness stop); inventory 0/16, step 4, keep check red, 260 turns (T-4501); work queue 10/10 in 34 min (12 before: slower), log rollup 4/4, invoice 9/9.
- 2026-11-12T21:20:00Z cascade7f (Fable plans, 27B works, + T-4506 + T-4507, jobs 3): 69 of 74 (first Fable-plan run 29; Sonnet plan 36; Sonnet alone 66). Scheduler 21/23, inventory 16/16 said done, file service 11/12 (stopped at step 10 of 12, 280 turns), work queue 8/10 (10 before), log rollup 4/4, invoice 9/9; broke nothing. One run; plans are 12 to 14 exact steps.
- 2026-11-12T22:55:01Z planner cost, measured from the runs' token events (calls before the first plan event): cascade7f (Fable plans, local model works, 69 of 74): planner 840k tokens in and 99k out over six problems (about 140k in, 16k out each); worker 37.7M in, 283k out on the local model (free). cascade6 (Sonnet plans, 36 of 74): planner 858k in, 51k out; worker 57.5M in. Dollar cost is not in the rows: the planner CLI's own cost figure is not recorded by the harness
- 2026-11-12T23:54:40Z cascade8f, the Fable-plan arm a second time on the same code: 65 of 74 (first run 69): work queue 10/10, scheduler 17/23 (broke one keep check), inventory 15/16 (said done), log rollup 4/4, file service 10/12 (broke one keep check), invoice 9/9; 249 worker minutes. The result holds at 65 to 69, level with Sonnet alone (66); the second run broke something in two problems and gave one false done
- 2026-11-26T01:50:58Z batched into T-6751
- 2026-12-02T17:38:04Z done in T-6751 (batch)
## Follow-ups captured
