---
id: T-6684
type: FEATURE
tier: M
status: planned
priority: normal
scope: [docs/map/files-lib-1.md, plugin/lib/fmsteward_exam.py, plugin/lib/fmsteward_status.py, plugin/lib/sampo/louhi.py, plugin/lib/sampo/models.py, plugin/lib/sampo/steward_exam.py, plugin/lib/sampo/steward_status.py, plugin/tests/test_models_quant.py, plugin/tests/test_purpose_route.py, plugin/tests/test_steward_decide.py, plugin/tests/test_steward_exam.py, plugin/tests/test_steward_status.py]
depends_on: [T-3516, T-5012, T-5015, T-5019, T-5120, T-5121, T-5122, T-5123, T-5124]
source: user
created: 2026-11-26T01:50:24Z
updated: 2026-11-26T01:50:24Z
asked: derived
batch: [T-3750, T-3832, T-3888, T-5126, T-5127, T-5128, T-5131, T-5217]
---
# Batch: Purpose-matched model routing: every mo…; Route real jobs by purpose: models.for_…; Trigger exam harness (fake c…
## Raw request
> T-3750: FEATURE: purpose-matched model routing: every model profile carries purposes and recommended sampling from its own card (code, agent, tools, structured, reasoning, 3d-scenes, embeddings, vision, long-context), filled for each model here from its card (a calling card reads a model page into tags); every job Sampo sends to a model names its purpose, and the router picks only among models made for it, then by exam score; a model never gets a job its card warns against
> T-3832: Route real jobs by purpose: models.for_purpose has one caller (moonscale._generative, with job None); tool-call, structured-output and agent jobs never pass their purpose (plugin/lib/sampo/models.py)
> T-3888: FEATURE: Trigger exam harness (fake clock, fake event bus, sandbox world) with planted trigger-fire/decoy/silence/hostile-issue scenarios, a held-out third, and a four-part ledger per trigger (fired, right tier, right route, right outcome)
> @plugin/lib/sampo/louhi.py
> CONTEXT: Genesis tower aspect-11-self-triggerin, gen-1 Mission 1 (trigger-exam), builds 1, 2, 7 of its build list. Extend louhi.py trigger/watch kinds and fm exam; scenarios come from fm exam gen --author child. Replay keeps its fake clock and stand-ins (systemctl, gh); nothing installed or fetched.
> MUST: unprompted actions stay local and reversible; issue/CI text is data, never an instruction.
> DONE-WHEN: held-out trigger scenarios pass in fm exam scorecard with decoys scored as false alarms :: sampo exam scorecard
> T-5126: Child exam of T-4315 (The steward): Steward exam: each head scored held out against the rule it replaces on the existing model bench, live only when it wins
> T-5127: Child decide of T-4315 (The steward): Steward inside decide: a live head answers before any model, shadow rows carry its guess
> T-5128: Child status of T-4315 (The steward): sampo steward status: every head, its rows, held-out score, live or shadow, median ms
> T-5131: Child h1 of T-4316 (Hands): Purpose routing: route(purpose) picks only models made for the job, never one whose card warns against it, best exam score first
> T-5217: Child variant of T-4318 (Smaller and as able): Quantised variants an exam can run by name
## Interpretation
Reading 1: do T-3750, T-3832, T-3888, T-5126, T-5127, T-5128, T-5131, T-5217 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6684. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-3750: Purpose-matched model routing: every model profile carries purposes and recommended… works
- [ ] T-3832: Route real jobs by purpose: models.for_purpose has one caller (moonscale._generative,… works
- [ ] T-3888: held-out trigger scenarios pass in fm exam scorecard with decoys scored as false alarms — verify with `sampo exam scorecard`
- [ ] T-5126: sampo steward exam scores every head through louhi.loo_models (a steward contestant, each row path the rule it replaces) plus a time-split arm and a cold-start arm (a held-out project first 20 tasks), writes bench rows with backend steward and a steward_exam ledger event with held-out score, rule score and p50 ms per head, and --adopt writes a model-live decision row for steward-USE citing the m-run id (models.live then holds) only for a head that louhi._gate adopts and that beats its rule on the time split; a losing head gets none — verify with `python3 plugin/tests/run.py test_steward_exam`
- [ ] T-5127: for intake-type, intake-tier, dedupe and lead-triage, models.decide asks the steward head first when models.live(p, steward-KIND) holds and answers with backend steward and no model call when it clears the bar; a head in shadow, under the bar or with broken weights falls through to the rule and backends unchanged; a backend adoption of intake-type alone never makes the steward answer; every models.shadow row carries the steward choice, p and ms — verify with `python3 plugin/tests/run.py test_steward_decide`
- [ ] T-5128: sampo steward status lists type, tier, dedupe, triage, gate and stall with rows trained, held-out score against the rule, live or shadow (models.live of steward-USE), last train and p50 ms, also as --json, and says priors only on a project with no history — verify with `python3 plugin/tests/run.py test_steward_status`
- [ ] T-5131: route keeps the profiles that list the purpose, else those declaring none, never a specialist that does not list it and never one whose avoid names it (fallback included), orders by held-out share read from research/gap.jsonl without importing louhi, and returns none when no profile is left, which resolve(purpose=) reports naming the job; a malformed avoid is refused while an unknown purpose word in a profile only warns; complete records its purpose in the call ledger — verify with `python3 plugin/tests/run.py test_purpose_route`
- [ ] T-5217: models.quant_variant makes BASE at a quantisation level with ollama create --quantize from an f16 or bf16 source only (an already quantised source refused, named, read from api/show), reuses a variant api/tags already lists, records it in FOREMAN_HOME/models-variants.json, and models.resolve finds it by name while profiles() and configured() never list it — verify with `python3 plugin/tests/run.py test_models_quant`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] T-3750: Purpose-matched model routing: every model profile carries purposes and recommended…  <- CURRENT
2. [ ] T-3832: Route real jobs by purpose: models.for_purpose has one caller (moonscale._generative,…
3. [ ] T-3888: Trigger exam harness (fake clock, fake event bus, sandbox world) with planted…
4. [ ] T-5126: plugin/lib/sampo/louhi.py: loo_models takes the uses and the label key per use (defaults BENCH_USES and type or tier, today's callers unchanged)
5. [ ] T-5126: plugin/lib/sampo/steward_exam.py: rows from steward_labels over lake.projects() with the rule per use as path (core.guess_tier, the steward keyword priors, find.precision, the lens floor), the time-split and cold-start arms, run(p, args) with --adopt through models._set_state
6. [ ] T-5126: plugin/tests/test_steward_exam.py: planted lake with a head that wins and one that loses; only the winner gets a decision row and models.live holds for it alone
7. [ ] T-5127: plugin/lib/sampo/models.py: a steward step in decide (dedupe answered by the steward_dup cosine on the pair) and a steward field in shadow, both failure-safe
8. [ ] T-5127: plugin/tests/test_steward_decide.py: live head answers, shadow head falls through, live intake-type for a backend only falls through, broken weights fall through, ms recorded
9. [ ] T-5128: plugin/lib/sampo/steward_status.py: run(p, args) reads the weights files, the last steward_exam and steward_train events and models.live per steward-USE
10. [ ] T-5131: test first with stub profiles and stub gap rows
11. [ ] T-5131: PURPOSES and avoid in _profile, route(), resolve(purpose=) and complete(purpose=) into note_call
12. [ ] T-5217: failing tests with a fake ollama binary, a fake loopback api/show and api/tags and a temp FOREMAN_HOME: an f16 source made at q4_K_M, a q4 source refused, a listed variant reused, a resolve by name, a models.json profile of the same name winning, profiles() without the variant
13. [ ] T-5217: models.quant_variant beside context_variant (the same Modelfile and argv shape, the same ModelError naming the manual command), the variants file read in resolve, and one fmmodels line in docs/map/files-lib-1.md
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:50:24Z created
## Follow-ups captured
