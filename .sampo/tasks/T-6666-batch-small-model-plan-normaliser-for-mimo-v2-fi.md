---
id: T-6666
type: FEATURE
tier: L
status: blocked
priority: normal
scope: [docs/hands.md, plugin/cards/model-tags/card.json, plugin/cards/model-tags/check.py, plugin/cards/model-tags/prompt.txt, plugin/cards/model-tags/tests.json, plugin/lib/sampo/ahead.py, plugin/lib/sampo/modelcard.py, plugin/lib/sampo/modelup.py, plugin/lib/sampo/playbooks.py, plugin/lib/sampo/smith.py, plugin/lib/sampo/steermeter.py, plugin/tests/fixtures/model_cards, plugin/tests/test_hands_doc.py, plugin/tests/test_modelcard.py, plugin/tests/test_purpose_text_jobs.py, plugin/tests/test_smith_armdefault.py]
depends_on: [T-5069, T-5131, T-5132, T-5135, T-5145]
source: user
created: 2026-11-26T01:50:14Z
updated: 2026-12-03T12:50:21Z
asked: derived
batch: [T-3567, T-3569, T-4877, T-5071, T-5134, T-5137, T-5138, T-5146]
---
# Batch: Small-model plan normaliser for mimo-v2…; Findings precision for review requests …; Verifier-guided search (T-30…
## Raw request
> T-3567: FEATURE: small-model plan normaliser for mimo-v2.6:9b: no valid plan ends 27-30 of 44 exam scenarios (type outside the enum: PERF, None; tier not S or M; M plan without readings); map unambiguous enum aliases (PERF->PERFORMANCE, SEC->SECURITY) before check_plan and ask a missing M field once, measured paired on s28 (T-2878 step 2 data)
> T-3569: FEATURE: findings precision for review requests in small-model mode: qwen3.8-27b's remaining hollow closes are review requests (docs, vuln, slow, untested) closed as RESEARCH whose findings miss or add false alarms (40 false alarms in 88 scenarios at step 1); a findings check against the files and lines before the answer (T-2878 step 2)
> T-4877: Verifier-guided search (T-3010) fires on 1 of 3 live scenarios: gemma 12B spends its 64 turns before reaching a step whose check runs, so no candidates are drawn (research t3010-live-search). Trigger the search on a failing check of any step and when half the turn budget passes with no green check; rerun the arms on the frontier's 12 scenarios
> T-5071: Child c2 of T-4313 (The reasoning layer is the default and it works): A local model's default arm falls back to the A/B pick
> T-5134: Child h2 of T-4316 (Hands): Model-tags card: a model calling card reads a model card into purposes, sampling and avoid
> T-5137: Child h2b of T-4316 (Hands): Tagging a profile: sampo models tag writes a model card's purposes, sampling and avoid into that profile
> T-5138: Child h3b of T-4316 (Hands): Look-ahead, steers and playbooks name their model jobs
> T-5146: Child h11 of T-4316 (Hands): One page on hands: how any model calls cards and skills, routing and the cards gap
## Interpretation
Reading 1: do T-3567, T-3569, T-4877, T-5071, T-5134, T-5137, T-5138, T-5146 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6666. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-3567: Small-model plan normaliser for mimo-v2.6:9b: no valid plan ends 27-30 of 44 exam… works
- [ ] T-3569: Findings precision for review requests in small-model mode: qwen3.8-27b's remaining… works
- [ ] T-4877: Verifier-guided search (T-3010) fires on 1 of 3 live scenarios: gemma 12B spends its 64… works
- [ ] T-5071: think_arm and think_ran use the picked arm when the exam kept none, and the exam's kept arm still wins — verify with `python3 plugin/tests/run.py test_smith_armdefault`
- [ ] T-5134: with a stub model the model-tags card turns each fixture model card into purposes, body and avoid that pass its schema and checker, and an unknown purpose is refused — verify with `python3 plugin/tests/run.py test_modelcard`
- [ ] T-5137: with a stub model, sampo models tag NAME FILE writes purposes, body and avoid into that profile of a temp models.json so models.route reads them, keeps the profile's other keys and refuses an unknown profile; sampo models tag with no NAME lists each configured profile with its purposes and avoid and exits 1 when a local one has none — verify with `python3 plugin/tests/run.py test_modelcard`
- [ ] T-5138: with a complete stub that records each call, every model call in ahead, steermeter and playbooks sends the purpose its job is (text, structured or reasoning) and picks through moonscale's picker or route for it, never a profile whose avoid names it — verify with `python3 plugin/tests/run.py test_purpose_text_jobs`
- [ ] T-5146: docs/hands.md names each MCP card tool, sampo card call, gap and bench --held, sampo models tag and every models.PURPOSES entry, and the test fails when one of them is missing or a named verb is unknown to the CLI — verify with `python3 plugin/tests/run.py test_hands_doc`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] T-3567: Small-model plan normaliser for mimo-v2.6:9b: no valid plan ends 27-30 of 44 exam…  <- CURRENT
2. [ ] T-3569: Findings precision for review requests in small-model mode: qwen3.8-27b's remaining…
3. [ ] T-4877: Verifier-guided search (T-3010) fires on 1 of 3 live scenarios: gemma 12B spends its 64…
4. [ ] T-5071: test first with stub rows, then make think_arm fall back to armpick.pick_arm over the state dir rows
5. [ ] T-5134: test first with a stub model and two fixture model cards
6. [ ] T-5134: the card folder (kind model, output schema over models.PURPOSES, tests.json with a refused case)
7. [ ] T-5137: test first over a temp models.json
8. [ ] T-5137: modelcard.tags and apply, the tag words in modelup.cmd_models and its usage and typo lines
9. [ ] T-5138: test first with stub profiles and a recording complete
10. [ ] T-5138: purpose at each call site
11. [ ] T-5146: test first reading the doc and the CLI parser
12. [ ] T-5146: write docs/hands.md task-first, with examples that run
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:50:14Z created
- 2026-12-03T12:50:21Z blocked: L task: lane brief refuses L tiers until T-10304 (lane brief takes an L task) lands; it is accepted and in the priority landing wave; unblock and brief it to a Sonnet builder then
## Follow-ups captured
