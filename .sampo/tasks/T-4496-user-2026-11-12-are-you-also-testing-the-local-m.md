---
id: T-4496
type: RESEARCH
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-12T16:18:41Z
updated: 2026-12-02T17:38:04Z
done_in: T-6751
---
# User 2026-11-12: 'Are you also testing the local model writing the plan? etc.? and you…
## Raw request
> user 2026-11-12: 'Are you also testing the local model writing the plan? etc.? and you can use the smaller local models on this machine along with the 27b one': measure every role split on the hard exam's six problems with today's code and the same 2x clock: (1) the 27B plans and works (the 21 was measured before the fixes), (2) the 27B plans and a smaller on-machine model works, (3) a smaller model alone, (4) Sonnet plans and a smaller model works; then use the small models beside the 27B inside one run (side jobs: summaries, the adversary lens, reads) where the numbers say they hold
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
- 2026-11-12T16:18:41Z created
- 2026-11-12T18:57:32Z split-j27-g12 (27B plans, on-machine 12B works, jobs 2, trunk-4445 copy): 0 of 74. Ends: invoice totals: the model server truncated the prompt at 1311 tokens with about 22860 of 24576 sent (the profile's context is larger than what the server gives a request); file service: the 27B planner gave no valid plan after 2 repairs and field by field (criterion 2 without a verify), twice spending its whole output budget thinking; work queue: keep check red after 3 mends, 87.6 min; scheduler out of clock; log rollup and inventory not read yet.
- 2026-11-13T14:05:09Z cascade9 (2026-11-13, 27B plans and works, trunk 28ba534e7 copy) was started with the wrong settings: 1x clock instead of 2x and all 14 packs instead of the six: 15 of 238, and 6 of 74 on the six. Not comparable with the 21, 36, 69 and 65; cascade10l repeats it at 2x on the six with trunk b874db70a
- 2026-11-13T16:01:46Z cascade10l (2026-11-13, 27B plans and works alone, trunk b874db70a, 2x clock, six packs): 12 of 74 (2/10, 2/23, 0/16, perf-log-rollup see rows, 1/12, 7/9), six false dones, against 21 earlier. Read migrate-inventory-v4 by hand: the survey's SPEC field came inline in a one-line summary, spec_docs did not recognise it, the planner got a summary that dropped the spec's warehouses command, the run closed its own three criteria green and every hidden check fails on 'invalid choice: warehouses'. Fix: T-4566 (built, 6dae4b461; tests_line gets the same fix). Rerun the six packs with it before the other arms
- 2026-11-13T17:15:36Z cascade11l (T-4566 lane code, 27B alone) so far: feat-scheduler-calendars 20 of 23 with one keep check broken (cascade10l: 2 of 23); conc-work-queue 0 of 10 because the plan was refused for a multi-line verify (T-4571, built). Four packs still running
- 2026-11-13T17:22:46Z cascade11l rows so far: scheduler 20/23 (was 2), migrate 13/16 (was 0), perf 0/4, sec 0/12 (request judged not find-and-fix: captured), conc 0/10 (T-4571). 33 of 65 with one pack running, against 12 of 74 for the whole of cascade10l
- 2026-11-13T17:37:41Z cascade11l final (T-4566 lane code, 27B plans and works alone, 2x clock): 40 of 74 (conc 0/10, scheduler 20/23, migrate 13/16, perf 0/4, sec 0/12, symptom 7/9), two packs broke a keep check, three false dones; cascade10l on the code before: 12 of 74. Causes of the three zeros read by hand: T-4571 (multi-line verify, built), T-4576 (hardening request judged one change), perf not read yet
- 2026-11-13T19:16:33Z cascade12l (lane-4571 code, 27B plans and works, 2x clock) five of six rows: conc 5/10, scheduler 7/23 (clock out; was 20 in 11l), migrate 15/16, perf 4/4 (was 0), sec 0/12 (focus refused the plan: missing Undo line), 0 keep checks broken so far; symptom pending
- 2026-11-13T19:25:23Z false done read by hand (cascade12l conc-work-queue): 3 of the run's 4 own regression tests pass on the unfixed source, so its criteria proved nothing; captured as the red-on-unfixed-code task. Scheduler 7/23: 54 of 90 min went to planning (T-4588). sec 0/12: focus refused the plan for a missing Undo line (T-4586).
- 2026-11-13T19:26:25Z cascade12l final: 39/74 (11l: 40, 10l: 12); conc 5/10, scheduler 7/23, migrate 15/16, perf 4/4 (clean), sec 0/12, symptom 8/9; 0 keep checks broken (11l: 2 packs), 1 false done (11l: 3); 261 pack-min. Three causes read by hand hold 30 of the 35 misses: T-4586 (sec), T-4588 (scheduler), T-4590 (conc). Held-out run (eight untouched packs, after then before) queued behind it.
- 2026-11-13T22:54:24Z held-out, today's code (trunk 5f4f1fdf4), eight untouched packs: 40 of 164; build-paragraph 11/37 (said done), conc-replicated 0/32 (no valid plan at 10 min: T-4594), diag 0/13 (close blocked on doc drift), fore 2/13 (said done), gen-tariff 14/18 (close blocked on a capability miss: T-4593), meterbus 13/15, ideas judged 0/12, legacy 0/36 (256 turns used, stalled at step 4); 0 keep checks broken, 4 false dones. The before arm (trunk-b874) restarted as heldout-before2 after the pause.
- 2026-11-14T01:56:23Z held-out before-arm (trunk-b874, the code before the 2026-11-13 fixes; eight packs, 27B plans and works, 2x clock): 25 of 164, 6 keep checks broken in 3 packs, 1 said done (diag 13/13). After-arm (5f4f1fdf4): 40 of 164, 0 keeps broken. One run per arm; per-pack swings are large (diag 13 then 0, meterbus 0 then 13), so the total gap is weak evidence; keeps broken 6 to 0 is the firmer difference. Both arms ran under machine load 30 to 70.
- 2026-11-14T07:26:21Z 2026-11-14 run all14-04f8 (trunk 04f8bf347, jarvis worker, HARD_TIME_X=2, machine load 50-150 throughout): 73 of 238 checks over 14 packs. The six tuned packs 38 of 74 (39 and 40 in the two earlier runs); the eight held-out packs 35 of 164 (40 on trunk 5f4f, 25 on b874). Keeps broken: 5 (held-out 4: build-paragraph-setter 1, conc-replicated-ledger 1, legacy-survey-archive 2; tuned: feat-scheduler-calendars 1) against 0 in the 5f4f held-out run. Read by hand: all four of those runs ended 'stopped: out of time' (deadline 5640 s, legacy 11040 s; feat-scheduler hit the harness's 5700 s cap after model-call timeouts) with edits mid-flight; build's keep check was green before the work. So the breaks are unfinished work left in the tree at a time stop, and the run is confounded by load (model calls timed out). No evidence of a gain from the trunk's changes since 5f4f on these packs; within the per-pack noise seen before.
- 2026-11-26T01:50:58Z batched into T-6751
- 2026-12-02T17:38:04Z done in T-6751 (batch)
## Follow-ups captured
