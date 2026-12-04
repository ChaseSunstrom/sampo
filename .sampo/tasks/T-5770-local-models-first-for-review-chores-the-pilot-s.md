---
id: T-5770
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/agents/fm-reviewer.md, plugin/workflows/review.js, plugin/lib/sampo/localruns.py, plugin/lib/sampo/risk.py, plugin/lib/sampo/lanepilot.py, plugin/skills/playbooks/references/review/code-reviewer.md]
depends_on: []
source: user
created: 2026-11-22T08:17:47Z
updated: 2026-12-02T17:16:28Z
inferred_deps: [T-5719]
inferred_why: T-5719: named in its request
done_in: T-6823
plan_verify: [python3 -m unittest plugin.tests.test_lanepilot_trigger]
changes_asked: a0a77b118779b435c
changes_asked_at: 2026-12-02T17:16:27Z
changes_asked_tree: 92d9ea0cbe9d
---
# Local models first for review chores. The pilot's low-risk lens and the capture…
## Raw request
> FEATURE: Local models first for review chores. The pilot's low-risk lens and the capture placement verdict (T-5011) first run on the JARVIS local models through models.py. Claude runs only on a typed failure, low confidence, or a local verdict of "changes needed". Before the switch, `sampo localruns` scores local-versus-recorded agreement on the last 50 recorded review verdicts (local models only, no Claude benchmark). The default flips only above 85% agreement on "changes needed".
> CONTEXT: the user 2026-11-22 02:15: "I want everything to be super super cheap, fast, efficient, smarter, etc. you can do brainstorms for all of these, and then implement as much as possible within the next 10 hours, without getting stuck in analysis paralysis and micro optimizations instead of genuine useful things and the rest of the queue and cards and skills and moons". At 02:20: "I genuinely want to be shocked and surprised when I wake up with how much better everything is". Brainstorm research/brainstorm-20261122-005149 (T-5719, 259 ideas). The strongest clusters are: take the lead out of the chore loop; risk-scaled ceremony; one spawn chokepoint; a compact lead context; local models first; a no-lead drill. Measured: the lead's turns cap throughput near 125 lanes a day, and each lane costs ~256 core-minutes.
## Interpretation
Reading 1: the bulk review chores (the pilot's low-risk lens and the capture placement verdict) run first on the free local JARVIS models. Claude runs only on a typed failure, low confidence, or a 'changes needed' verdict. The default flips only after local agreement with recorded verdicts is measured above 85%. Reading 2: switch every review to local models now. Chosen: Reading 1, because quality must not drop, and the agreement gate proves it from records.
## Assumptions (confidence)
## Acceptance criteria
- [ ] The low-risk lens and placement run local first and escalate to Claude on parse failure, low confidence or changes needed — verify with `python3 plugin/tests/run.py test_audit_run -k local_first`
- [ ] sampo localruns --agreement replays recorded verdicts through the local model, and the local-first setting is refused below 85% — verify with `python3 plugin/tests/run.py test_localruns -k agreement`
## Non-goals
## Approach (options → choice → why)
1) use what exists: models.py profiles and `sampo localruns` (T-5017) to score local runs. Outcome: scoring exists. Fails because nothing routes the pilot or placement through local models yet. 2) do less: local models for capture placement only. Outcome: small saving. Fails because review lenses are the bulk of the tokens. 3) a local-first wrapper in auditrun for the low-risk depth (T-5767) and in the placement verdict. It calls the local profile with the same prompt, parses the same verdict form, and escalates to Claude on a parse failure, confidence under the threshold, or 'changes needed', which Claude then confirms. `sampo localruns --agreement` replays the last 50 recorded review verdicts through the local model (local only, no Claude call) and prints agreement on 'changes needed'. The flip is a project setting that is refused below 85%. Outcome: low-risk reviews become free when they agree. Fails when the JARVIS box is down; then it goes straight to Claude after one 2 s probe shared through the backoff file. Choice 3 (80%): quality-gated by measured agreement, falls back to Claude, saves the bulk.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write red tests with a stub local profile for escalation and the agreement gate  <- CURRENT
2. [ ] Add the local-first wrapper in auditrun and the placement verdict
3. [ ] Add sampo localruns --agreement and the setting refused below 85%, with docs/map and MASTER.md
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-22T08:17:47Z created
- 2026-11-22T08:19:36Z steer (the user 2026-11-22 02:30): "everything shouldn't be specific to Claude code but all of sampo". The headless agent is a models.py profile (the Claude CLI, or sampo code with a local model), not a hard-coded claude -p, so it works in every Sampo harness.
- 2026-11-22T22:26:50Z brainstorm: catalogue brainstorm-catalogue-20261122 cluster L1 (value 5, 24 ideas, partial). Built: router probing down a tier T-2353, escalation by outcome T-2739, local builder for S tasks T-5884, local cards T-4838. Missing: sampo audit run has no local path (auditrun.py model defaults to the depth map's haiku/sonnet) and no per-stack certification matrix beyond the pilot's low-risk lens; add both here.
- 2026-11-26T01:51:38Z batched into T-6823
- 2026-12-01T06:32:10Z done in T-6823 (batch)
- 2026-12-01T06:32:17Z planning pass: scope plugin/agents/fm-reviewer.md, plugin/workflows/review.js, plugin/lib/sampo/localruns.py, plugin/lib/sampo/risk.py, plugin/lib/sampo/lanepilot.py, plugin/skills/playbooks/references/review/code-reviewer.md
## Follow-ups captured
