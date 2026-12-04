---
id: T-3007
type: RESEARCH
tier: M
status: blocked
priority: normal
scope: [plugin/lib/sampo/localruns.py, plugin/lib/sampo/examgrade.py, plugin/lib/sampo/smith.py, plugin/tests/test_localruns.py]
depends_on: []
source: user
created: 2026-11-04T19:26:31Z
updated: 2026-11-28T13:50:36Z
review_freed: 2026-11-22T14:49:51Z
plan_verify: [python3 -m pytest plugin/tests/test_localruns.py -q, python3 -m pytest plugin/tests/test_exam.py -q]
base: 334865a07e624bec82fb3b9375f0f84c31afbd14
base_tree: c209ea2448c9e8b5e221352135112a1c54ac5aa7
predict_minutes: 7
predict_attempts: 1
plan0_at: 2026-11-28T13:47:36Z
plan0_scope: [plugin/lib/sampo/localruns.py, plugin/lib/sampo/examgrade.py, plugin/lib/sampo/smith.py, plugin/tests/test_localruns.py]
builder_model: haiku
paused_tree: c209ea2448c9e8b5e221352135112a1c54ac5aa7
---
# Confidence from a local model's hidden states: a linear probe on one layer's activations at each Smith turn predicts whether the turn's check will pass, measured on held-out exam scenarios
## Raw request
> Confidence from the model's own hidden states: for each open-weight local model (Qwen3.5 4B/9B, Gemma 4 12B via their HF weights on /models/hf), record one layer's activations at each Smith turn on exam scenarios, label turns by whether the step held (tests, verify, later revert), train a linear probe per model, and serve its calibrated score to the reasoning layer's budget (think more, check, or stop) in place of self-reported confidence; measured by calibration (Brier, AUC) on held-out scenarios against the model's stated confidence (T-3005)
## Interpretation
Reading 1 (chosen): for the open-weight models whose HF weights sit under /models/hf (Qwen3.5 4B and 9B, Gemma 4 12B), replay recorded Smith turns through transformers, record one middle layer's last-token activation per turn, label each turn by its check's outcome (labels from outcomes only), fit a logistic probe per model, and report held-out AUC by scenario family against the model's stated confidence; if a probe beats it by 0.05+ AUC, wire it as the deliberate-turn trigger T-3006's state arm reads. Reading 2: ask the model for its confidence; rejected, stated confidence is what T-3006 already reads and it is poorly calibrated.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a probe per model is fit on recorded Smith turns labelled only by their checks' outcomes, and its held-out AUC (by scenario family, never a turn's own scenario) beside the stated confidence's is in research — verify with `test -f ~/.claude/foreman/state/projects/foreman-4a056f/research/T-3007-hidden-state-probe.md`
- [ ] a decision row: the probe is wired as T-3006's deliberate-turn trigger only if it beats stated confidence by 0.05 AUC held out; otherwise recorded as not yet — verify with `grep -q T-3007 ~/.claude/foreman/state/projects/foreman-4a056f/decisions.md`
## Non-goals
## Approach (options → choice → why)
1. Use what exists: the exam's Smith journals for turns and outcomes, the GPU and HF weights already on /models/hf, scikit-learn if installed else a numpy logistic fit; likely outcome: an AUC table per model, one decision. 2. Do less: probe one model; fails if: a single model's result can't say the method generalises. 3. Fine-tune a confidence head; fails if: it needs far more labelled turns than the journals hold. Choice 1 (65%)
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_smith_keep_passing.py, plugin/lib/sampo/lanes.py, docs/map/ops-2.md, plugin/tests/test_exam_hard_grade.py, plugin/tests/test_proof_red_on_unfixed.py; past FIXes T-5906, T-6698, T-6950, T-7286.
## Execution prompt
## Steps
1. [x] export turns and outcomes from the exam journals
2. [ ] activations per model on the GPU (one model at a time, the GPU share rule)  <- CURRENT
3. [ ] the probes, the held-out table, the decision
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `test -f ~/.claude/foreman/state/projects/foreman-4a056f/research/T-3007-hidden-state-probe.md` → ✗ exit 1 · (no output) [ran] [world c30dcdb9a4] (2026-11-26T22:42:41Z)
- (ac 2) `grep -q T-3007 ~/.claude/foreman/state/projects/foreman-4a056f/decisions.md` → ✗ exit 1 · (no output) [ran] [world c30dcdb9a4] (2026-11-26T22:42:41Z)
- (step 1) `test $(wc -l < ~/.cache/claude-ops/T-3007/turns.jsonl) -gt 26000 && echo exported $(wc -l < ~/.cache/claude-ops/T-3007/turns.jsonl) turns` → exit 0 · exported 26525 turns [ran] [tree c209ea2448c9] [world c30dcdb9a4] (2026-11-28T13:50:09Z)
## Log
- 2026-11-04T19:26:31Z created
- 2026-11-05T04:44:08Z planned from capture
- 2026-11-05T04:44:09Z set approved=True
- 2026-11-05T04:44:09Z blocked: approved; needs the GPU free of the moons embedder and Jeff; after T-3010
- 2026-11-22T14:49:55Z unblocked: blocked review: capacity is never a block (the reason read as capacity only, 95%)
- 2026-11-27T10:11:51Z planning pass: scope plugin/lib/sampo/localruns.py, plugin/lib/sampo/examgrade.py, plugin/lib/sampo/smith.py, plugin/tests/test_localruns.py
- 2026-11-28T13:47:34Z lane: ~/.claude/foreman.lanes/T-3007 on foreman/T-3007
- 2026-11-28T13:47:36Z focused
- 2026-11-28T13:47:36Z predicted from its closes: 7 min, 1 attempt(s)
- 2026-11-28T13:47:47Z focused
- 2026-11-28T13:50:26Z blocked: Step 1 done (26,525 model calls exported from 1,061 exam runs, ~/.cache/claude-ops/T-3007/turns.jsonl; research T-3007-probe-inputs). Step 2 cannot run: (1) the exam keeps no per-turn prompts (no answers/smith/*.journal.jsonl on disk), so hidden states can't be taken on the inputs the model saw; (2) /models/hf is empty (no Qwen3.5 4B/9B or Gemma 4 12B weights); (3) torch, transformers, numpy, sklearn not installed. Criteria 1 and 2 stay red; no AUC or decision recorded. Unblock: keep per-turn prompts, place weights on /models/hf, install torch+transformers.
- 2026-11-28T13:50:36Z lane removed: ~/.claude/foreman.lanes/T-3007; ended 2 leftover processes: python3
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-2981 [SECURITY M, done, 5 steps] Ward risk head: an advisory model that may only turn an allow into an ask, labelled by guard outcomes, probed by a local attacker — le…
- T-7026 [FEATURE M, active, 6 steps] Local models build real lanes in shadow, one local-vs-Claude parity record, and the site shows the measured results
- T-5365 [PERFORMANCE M, done, 2 steps] PERF: a merge train's confirm stage dominates its time: train 7 (2026-11-19, 37 lanes)… — lesson: A rerun that guards against a mas…
- decision 2026-11-05: [costly] Parked T-3006 at a one-way, ambiguous step: failing tests with a fake model: the state message, the deliberate trigger, the check-before-ed…
- similar finished tasks took 2–5 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_localruns.py
## Preflight
Changed in scope since this was planned (2026-11-04): plugin/lib/sampo/examgrade.py, plugin/lib/sampo/localruns.py, plugin/lib/sampo/smith.py, plugin/tests/test_localruns.py; re-ground the plan against them before editing
