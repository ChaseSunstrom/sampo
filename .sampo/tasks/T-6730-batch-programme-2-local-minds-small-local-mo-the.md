---
id: T-6730
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: [T-5006, T-5069, T-5070, T-5071, T-5072, T-5120, T-5121, T-5122, T-5123, T-5124, T-5125, T-5126, T-5127, T-5128, T-5129, T-5130, T-5131, T-5132, T-5133, T-5134, T-5135, T-5136, T-5137, T-5138, T-5139, T-5140, T-5141, T-5142, T-5143, T-5144, T-5145, T-5146, T-5203, T-5204, T-5205, T-5206, T-5207, T-5208, T-5209, T-5210, T-5211, T-5212, T-5213, T-5214, T-5215, T-5216, T-5217, T-5218, T-5219, T-5220, T-5221]
source: user
created: 2026-11-26T01:50:47Z
updated: 2026-11-26T01:50:47Z
asked: derived
batch: [T-4233, T-4313, T-4314, T-4315, T-4316, T-4317, T-4318, T-5009]
---
# Batch: PROGRAMME 2 Local minds: small local mo…; The reasoning layer is the default and …; The yardstick; The steward; …
## Raw request
> T-4233: PROGRAMME 2 Local minds: small local models finish real tasks alone (the AI architecture)
> T-4313: Milestone m1 of T-4233 (PROGRAMME 2 Local minds: small local models finish real tasks alone (the AI architecture)): The reasoning layer is the default and it works. Outcome: local models finish 3 of the 5 measured tasks alone; the default arm comes from the A/B; the explore budget counts read-only runs and then forces 'run the test', then 'edit the source' (T-4206); one carry-on when turns run out; every stop reason seen has a fix
> T-4314: Milestone m2 of T-4233 (PROGRAMME 2 Local minds: small local models finish real tasks alone (the AI architecture)): The yardstick. Outcome: one bench runs the same tasks on local models and on Claude through Sampo (this project's closed tasks replayed, SWE-bench and Terminal-Bench slices); the gap per task kind is the number every other milestone moves
> T-4315: Milestone m3 of T-4233 (PROGRAMME 2 Local minds: small local models finish real tasks alone (the AI architecture)): The steward. Outcome: Sampo's own tiny models (milliseconds, CPU) classify, tier, fold, dedupe, triage, pick the gate and watch the event stream for stalls; trained here; a new project works at once
> T-4316: Milestone m4 of T-4233 (PROGRAMME 2 Local minds: small local models finish real tasks alone (the AI architecture)): Hands. Outcome: verified calling cards and skills any model calls by name, purpose routing per model card, verifier-guided search, art cards; a small model with the cards matches the yardstick's Claude row on the carded task kinds
> T-4317: Milestone m5 of T-4233 (PROGRAMME 2 Local minds: small local models finish real tasks alone (the AI architecture)): The council. Outcome: a small and a big model check each other at the plan, the claim of done and each destructive or outward step, with a disagreement rule that decides who is asked next; orchestrators hand work to orchestrators; agents message each other with read receipts
> T-4318: Milestone m6 of T-4233 (PROGRAMME 2 Local minds: small local models finish real tasks alone (the AI architecture)): Smaller and as able. Outcome: a time-boxed research milestone reports numbers: a Smith actor distilled from verified runs, the best model this machine can serve, compression experiments
> T-5009: Yardstick verb: sampo bench yardstick shows the gap per task kind and records it (slice of T-4314)
## Interpretation
Reading 1: do T-4233, T-4313, T-4314, T-4315, T-4316, T-4317, T-4318, T-5009 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6730. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-4233: local models finish at least 3 of the 5 measured tasks with no Claude call — verify with `python3 ~/.cache/claude-ops/scripts/local_score.py`
- [ ] T-4313: local models finish at least 3 of the 5 measured tasks with no Claude call — verify with `python3 ~/.cache/claude-ops/scripts/local_score.py`
- [ ] T-4313: the default thinking arm of a local model comes from the local-runs A/B rows when the exam kept none — verify with `python3 plugin/tests/run.py test_armpick test_smith_armdefault`
- [ ] T-4313: every loop-fault stop reason in the local-runs rows names a Sampo fix that has a regression test — verify with `python3 plugin/tests/run.py test_stop_fixes`
- [ ] T-4313: a run stopped by its deadline or time limit with a green step keeps that step as a commit instead of losing it — verify with `python3 plugin/tests/run.py test_smith_deadline_keep`
- [ ] T-4314: one bench runs the same tasks on local models and on Claude through Sampo (this project's closed tasks replayed, SWE-bench and Terminal-Bench slices); the gap per task kind is the number every other milestone moves
- [ ] T-4314: the yardstick reads this project closed tasks replayed (the long exam graded goals: smith on a local profile, foreman and plain as Claude) as kind replay:SIZE, keeps Haiku rows off the Claude side, and gap with paired on counts only tasks both arms ran — verify with `python3 plugin/tests/run.py test_yardstick_replay`
- [ ] T-4314: sampo bench yardstick pin keeps one task set (SWE ids, Terminal-Bench ids, a long exam run) and sampo bench yardstick run --arm local or --arm claude runs exactly that set through the existing runners, skips a suite it cannot run with its reason, and records a paired gap — verify with `python3 plugin/tests/run.py test_yardrun`
- [ ] T-4314: sampo measure yardstick-gap, yardstick-gap:KIND and yardstick-suites read the newest recorded gap in the window (gap in percentage points) and exit 1 past --max, under --min or with no row — verify with `python3 plugin/tests/run.py test_measure_yardstick`
- [ ] T-4315: Sampo own tiny models (milliseconds, CPU) classify, tier, fold, dedupe, triage, pick the gate and watch the event stream for stalls; trained here; a new project works at once
- [ ] T-4315: every learned steward decision answers in milliseconds on the CPU with no model call, from one shared hashed feature step and one abstaining head kit
- [ ] T-4315: training rows come from what happened: type as closed, tier from the size that shipped (not the guessed tag), triage from finder outcomes, the gate from audits that found fixes, dedupe from tasks dropped as duplicates
- [ ] T-4315: triage: each lead sampo find --rank lists gets real or noise from the triage head, recorded beside the finder-precision rule
- [ ] T-4315: pick the gate: the gate head adds a review lens the rules missed when the history says that lens pays off, and never removes a lens the floor requires
- [ ] T-4315: a new project works at once: with no finished tasks it answers from a shared model trained over every non-sensitive project on this machine, then the priors; its own rows take over as they come
- [ ] T-4315: trained here with no clock: every head retrains itself after enough new closes, bounded, in the background
- [ ] T-4315: live only when measured: each head is scored held out (time split, leave-one-project-out, cold start) against the rule it replaces, and answers live in models.decide only when it wins and a decision row cites that exam; otherwise its guess rides in the shadow rows
- [ ] T-4315: seen: sampo steward status shows every head (rows, held-out score against the rule, live or shadow, median ms), and sampo measure reads steward-ms and steward-heldout
- [ ] T-4315: docs/steward.md names every steward verb, decision and measure
- [ ] T-4316: verified calling cards and skills any model calls by name, purpose routing per model card, verifier-guided search, art cards; a small model with the cards matches the yardstick's Claude row on the carded task kinds
- [ ] T-4316: a calling card is verified twice: its own tests in the confined runner, and a second writer's generator agreeing with it on its cases and schema-generated inputs; a disagreement holds the card provisional, offered after proven cards — verify with `python3 plugin/tests/run.py test_carddiff`
- [ ] T-4316: any model calls cards and skills by name: Sampo Code's card and skill tools, sampo card call, and the MCP tools card_pick, card_show and card_call — verify with `python3 plugin/tests/run.py test_mcp_cards`
- [ ] T-4316: every model job names its purpose and goes only to a model whose card lists that job and does not warn against it, best exam score first; profiles get purposes, sampling and warnings from the model-tags card — verify with `python3 plugin/tests/run.py test_purpose_route test_modelcard test_purpose_named test_smith_purpose`
- [ ] T-4316: verifier-guided search fires on any step's failing check and at half the turn budget with no green check, and is the local default only when its paired exam rows beat search 1 — verify with `python3 plugin/tests/run.py test_vsearch_trigger`
- [ ] T-4316: art cards deliver: their SVGs are rendered dark and light and gated by works outside the jail before any byte is written — verify with `python3 plugin/tests/run.py test_card_render`
- [ ] T-4316: sampo card gap shows, per carded task kind, the local-with-cards pass rate beside the yardstick's Claude row and exits 1 when one trails or is unmeasured — verify with `python3 plugin/tests/run.py test_cardgap test_card_kinds`
- [ ] T-4317: a small and a big model check each other at the plan, the claim of done and each destructive or outward step, with a disagreement rule that decides who is asked next; orchestrators hand work to orchestrators; agents message each other with read receipts
- [ ] T-4317: in a sampo code run with two models, the other model checks the plan before any step runs and an objected plan is re-planned once with the objection quoted — verify with `python3 plugin/tests/run.py test_council_smith`
- [ ] T-4317: a claim of done is checked by the other model after the parse, keep and proof checks pass; an objection sends it back once and a green proof stands over a split vote — verify with `python3 plugin/tests/run.py test_council_smith`
- [ ] T-4317: each destructive or outward step runs only when the checker agrees; a vote still split refuses it, with the reason sent back to the model — verify with `python3 plugin/tests/run.py test_council_steps`
- [ ] T-4317: a disagreement rule decides who is asked next: the author once, the checker once, the tie seat when one is set, the seat with the better proved record, else the cautious side wins — verify with `python3 plugin/tests/run.py test_council`
- [ ] T-4317: every council check is a ledger event and sampo council shows checks, objections, split votes and who was right where proof later decided — verify with `python3 plugin/tests/run.py test_council`
- [ ] T-4317: an agent is addressed by the task it works, and a sampo code run's model is shown its mail; the read receipt says read only once it was shown — verify with `python3 plugin/tests/run.py test_bus_agents`
- [ ] T-4317: an orchestrator hands a task to another orchestrator, which can hand parts onward; each link shows sent, read, taken and done, and the giver hears once when its piece is done — verify with `python3 plugin/tests/run.py test_handover`
- [ ] T-4317: sampo run takes the hand-offs addressed to it before its queue and reports back to the giver — verify with `python3 plugin/tests/run.py test_handover_run`
- [ ] T-4318: a time-boxed research milestone reports numbers: a Smith actor distilled from verified runs, the best model this machine can serve, compression experiments
- [ ] T-4318: sampo smaller serve records each local profile's footprint (size, share in VRAM), load seconds and prompt and generation tokens per second from the server's own counters, under the GPU lease, and records a model too big for this box as cannot-serve without loading or pulling it — verify with `python3 plugin/tests/run.py test_smaller_serve`
- [ ] T-4318: sampo smaller pick names the best model this machine can serve: the highest held-out pass rate from exam gap rows among profiles that fit and reach the speed floor, with its Wilson bound, and lists each unscored profile with the exam command that scores it — verify with `python3 plugin/tests/run.py test_smaller_pick`
- [ ] T-4318: sampo smaller squeeze BASE measures compression variants (quantisation levels made from an f16 or bf16 source, and named variant profiles such as a draft-model server or expert offload) with the same probe and the base's held-out scenarios, small bases first, and stops at the first variant whose paired pass rate falls more than the margin under its base — verify with `python3 plugin/tests/run.py test_smaller_squeeze`
- [ ] T-4318: sampo smaller report files the research note smaller-report inside a time box: the distilled actor's paired held-out lift over its base (wins, losses, sign test p), the pick and the compression table, each part numbers or not-yet naming the command that makes them; after the box ends the note is final and --check exits 1 while a part has neither numbers nor a named blocker — verify with `python3 plugin/tests/run.py test_smaller`
- [ ] T-5009: sampo bench yardstick prints the gap table and appends one row to the state ledger — verify with `python3 plugin/tests/run.py test_yardstick_cli`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] T-4233: M1 the reasoning layer as the default; explore budget; forced test and edit moves; 3 of 5 tasks finished alone  <- CURRENT
2. [ ] T-4233: M5 the yardstick: local vs Claude on the same tasks
3. [ ] T-4233: M2 the steward: tiny models for every non-coding decision
4. [ ] T-4233: M4 hands: calling cards, skills, purpose routing, verifier-guided search
5. [ ] T-4233: M3 the council: mutual checks, orchestrators of orchestrators, agent messages
6. [ ] T-4233: M6 smaller and as able: distillation and compression, time-boxed
7. [ ] T-4313: write the full plan: sampo big plan T-4313, then sampo big check T-4313
8. [ ] T-4314: write the full plan: sampo big plan T-4314, then sampo big check T-4314
9. [ ] T-4315: write the full plan: sampo big plan T-4315, then sampo big check T-4315
10. [ ] T-4316: write the full plan: sampo big plan T-4316, then sampo big check T-4316
11. [ ] T-4317: write the full plan: sampo big plan T-4317, then sampo big check T-4317
12. [ ] T-4318: write the full plan: sampo big plan T-4318, then sampo big check T-4318
13. [ ] T-5009: failing CLI test
14. [ ] T-5009: add yardstick subparser in cli.py and a dispatch in bench.cmd_bench calling yardstick.gap/table
15. [ ] T-5009: docs map and MASTER line
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:50:47Z created
## Follow-ups captured
