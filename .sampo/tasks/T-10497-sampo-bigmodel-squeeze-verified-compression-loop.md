---
id: T-10497
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/bigmodel.py, plugin/tests/test_bigmodel_squeeze.py, plugin/tests/test_bigmodel_cli.py, docs]
depends_on: [T-10495,T-10496]
source: discovered
created: 2026-12-03T19:02:30Z
updated: 2026-12-03T19:02:32Z
asked: derived
---
# sampo bigmodel squeeze: verified compression loop that stops when the held-out pass rate drops past a margin, plus docs
## Raw request
> Child 3 of T-3011 (big-model abilities). Action squeeze of sampo bigmodel and the how-to; follow-ups T-10488 and T-10489.
## Interpretation
Reading 1 (chosen): walk a precision plan down step by step through an injected runner on held-out scenarios, one row per step in research/models/bigsqueeze.jsonl (footprint, pass, n, paired wins and losses, sign-test p, Wilson bound), stop at the first step whose pass rate drops more than the margin (default 5 points) under the base, report the last kept step and whether it fits the GPU. Reading 2 (ruled out): wiring the real llama.cpp runner and Louhi bench now, because no 100B model is served here; the injected runner is the seam.
## Assumptions (confidence)
## Acceptance criteria
- [ ] sampo bigmodel squeeze PLAN with a fake runner whose pass rate holds then drops past the margin records one row per step in research/models/bigsqueeze.jsonl, stops at the first step past the margin and reports the last kept step and whether it fits the GPU — verify with `python3 plugin/tests/run.py test_bigmodel_squeeze`
- [ ] the bigmodel docs how-to names fit, route and squeeze and the follow-ups T-10488 (speculative decoding) and T-10489 (distillation and frontier MoEs) — verify with `python3 plugin/tests/run.py test_bigmodel_cli`
## Non-goals
## Approach (options → choice → why)
Option 1: squeeze in bigmodel.py reusing models.wilson_lower and callcards.sign_test; likely outcome: offline testable, same stop rule as T-5220. Option 2: use-what-exists: T-5220 smaller squeeze; likely outcome: smaller.py is not on trunk yet, so reuse its helpers only and note unification. Option 3: do-less: no loop, a plan only; fails if: the held-out stop rule is the user's core ask. Option 4: bisect instead of linear descent; fails if: a non-monotone drop hides a bad step. Choice 1 (75%): linear, simple, safe.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing tests test_bigmodel_squeeze (fake runner holds then drops) and test_bigmodel_cli (docs names the actions and follow-ups)  <- CURRENT
2. [ ] squeeze in plugin/lib/sampo/bigmodel.py with rows and the stop rule, then the how-to doc
3. [ ] run both tests and sampo check --affected, then sampo task finish
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T19:02:30Z created
## Follow-ups captured
