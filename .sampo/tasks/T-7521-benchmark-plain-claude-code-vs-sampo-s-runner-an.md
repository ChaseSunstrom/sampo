---
id: T-7521
type: RESEARCH
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-28T00:08:17Z
updated: 2026-11-28T00:40:20Z
asked: derived
base: b451dd86290f3418789356324b1041043dcbbb08
base_tree: cfcc001fd95a6323cf40eb09f69f5a285ea84bce
predict_minutes: 6
predict_attempts: 1
plan0_at: 2026-11-28T00:08:32Z
plan0_scope: []
ptier: normal
ptier_why: claimed M; no files to measure; 593 changed lines
verified: strong
unproven: [research-uncited]
---
# Benchmark: plain Claude Code vs Sampo's runner and pilot on 5 landed tasks (cost, time, landed-test pass rate, blind judge)
## Raw request
> Benchmark: plain Claude Code vs Sampo's runner and pilot on 5 landed tasks (cost, time, landed-test pass rate, blind judge)
## Interpretation
Reading 1 (chosen): measure what Sampo costs per task today, counting only the runner's builder and the pilot's reviewers and fixers, against plain Claude Code doing the same task from the same brief, graded by the tests Sampo landed. Reading 2 (ruled out): include the lead and its subagents; the user said not to, since the runner and pilot are what Sampo is now.
## Assumptions (confidence)
## Acceptance criteria
- [x] each of the 5 cases has a result file with native cost, F2P/P2P and a judge verdict — verify with `ls ~/.cache/claude-ops/native2/T-*.json`
## Non-goals
## Approach (options → choice → why)
1) Native from the raw request only: likely outcome: an unfair arm, since the builder worked from the full brief. 2) Native from the same pre-work brief (title, raw request through steps, checks reset), graded by landed tests with a control at the merge plus a blind judge: likely outcome: a fair cost and quality comparison. 3) use what exists: the 3-case native/run.py from earlier: fails if: medium effort, raw request only, no control, so its hidden-test reds were not attributable. 4) do less: compare cost only, no grading: fails if: a cheap wrong answer would read as a win. Choice 2 (85%): same input as the builder, graded by tests that exist, a control removes environment noise, and the judge covers API-name mismatches the tests cannot.
## Risks and rollback
## Execution prompt
## Steps
1. [x] Run the native arm and grade it (native2/run.py)
2. [x] Price the Sampo arm from lane transcripts and review_cost
3. [x] Write the comparison table for the website task
## Resume here
<!-- auto -->
- 2026-11-28T00:38:48Z steps 3/3 done
- git: foreman/build; 0 uncommitted
- touched since last checkpoint: /tmp/claude-1000/-home-~--claude-foreman/e43fecc5-2e6f-4d14-965a-f698ee9bb28c/scratchpad/intake-site.txt, /tmp/claude-1000/-home-~--claude-foreman/e43fecc5-2e6f-4d14-965a-f698ee9bb28c/scratchpad/intake-site2.txt, ~/.cache/claude-ops/native2/table.py, ~/.cache/claude-ops/native2/publish.py
## Docs impact
none: the website page is T-7529, its data is native-bench.json
## Verification evidence
- (step 1) `ls ~/.cache/claude-ops/native2/T-6239.json ~/.cache/claude-ops/native2/T-6495.json ~/.cache/claude-ops/native2/T-7148.json ~/.cache/claude-ops/native2/T-5042.json ~/.cache/claude-ops/native2/T-5241.json` → exit 0 · ~/.cache/claude-ops/native2/T-6495.json / ~/.cache/claude-ops/native2/T-7148.json [ran] [tree 2962fdc3a20a] [world c30dcdb9a4] (2026-11-28T00:38:33Z)
- (step 2) `python3 -I ~/.cache/claude-ops/native2/price.py` → exit 0 · {"task": "T-5042", "sampo_usd": 0.8661, "builder_usd": 0.7313, "fixer_usd": 0.024, "reviewer_usd": 0.1108, "calls": 250, "models": {"claude-haiku-5-5" … o wired, and pass when the count is equal, lower, missing or has no previous. A's tests are stronger: scan_full is patched to fail in every test, a test runs outcomes.census twice and gets WARN, which proves the writer and reader formats match, and a test checks run_all calls the check. A misses RecursionError on deeply nested JSON. B handles that, but its weak '4'/'7' asserts, Base import from test_outcomes and missing wiring test cost it."}} [ran] [tree 2962fdc3a20a] [world c30dcdb9a4] (2026-11-28T00:38:35Z)
- (step 3) `python3 -I ~/.cache/claude-ops/native2/publish.py` → exit 0 · {"sampo_usd": 1.5608, "native_usd": 4.7818, "ratio": 3.06, "judge_wins": {"native": 4, "sampo": 1}, "sampo_score_mean": 5.8, "native_score_mean": 8.0} [ran] [tree 2962fdc3a20a] [world c30dcdb9a4] (2026-11-28T00:38:37Z)
- (ac 1) `ls ~/.cache/claude-ops/native2/T-*.json` → exit 0 · ~/.cache/claude-ops/native2/T-6495.json / ~/.cache/claude-ops/native2/T-7148.json [ran] [tree 2962fdc3a20a] [world c30dcdb9a4] (2026-11-28T00:40:16Z)
- (audit edge) `native arm graded by the landed tests against a control run plus a blind Opus 5.5 judge with alternating A/B order; Sampo arm repriced per call at verified 5.5 prices, and the reviewer formula reproduces the ledger review_cost exactly` → T-7148 has no accepted outcome, so no elapsed time; the landed tests favour Sampo's API names, so the judge is the fairer quality measure [tree 2962fdc3a20a] (2026-11-28T00:40:16Z)
- (audit intent) `native arm graded by the landed tests against a control run plus a blind Opus 5.5 judge with alternating A/B order; Sampo arm repriced per call at verified 5.5 prices, and the reviewer formula reproduces the ledger review_cost exactly` → per-task cost, time, landed tests and judge for 5 landed tasks, runner and pilot only, no lead or subagents [tree 2962fdc3a20a] (2026-11-28T00:40:16Z)
## Log
- 2026-11-28T00:08:17Z created
- 2026-11-28T00:08:30Z guard authorization added: rm-outside
- 2026-11-28T00:08:32Z focused
- 2026-11-28T00:08:32Z predicted from its closes: 6 min, 1 attempt(s)
- 2026-11-28T00:40:20Z done
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- decision 2026-11-28: [costly] Native arm of the 5-task benchmark: plain Claude Code on Opus 5.5 at high effort (the user's own default), safe mode, given the same pre-wo…
- T-5960 [PERFORMANCE M, active, 3 steps] Lanes run end to end without the lead: headless builders, the pilot runs review, fix rounds and accept, the lead gets one digest
- T-7026 [FEATURE M, active, 6 steps] Local models build real lanes in shadow, one local-vs-Claude parity record, and the site shows the measured results
- T-5884 [FEATURE M, blocked, 5 steps] Local builders: sampo lane brief ID --model local runs an S lane's builder headless as sampo code on a JARVIS model (cards are nativ…
## Decision
Recommendation: Sampo's runner and pilot cost 3.06x less than plain Claude Code on Opus 5.5 high (1.56 vs 4.78 USD over 5 tasks), but the blind judge preferred plain Claude Code on 4 of 5 (mean 8.0 vs 5.8). Lift review quality before claiming parity: T-7536 makes the pilot check every brief step and run the changed loop. Would change if: a rerun after T-7536 lands shows Sampo's judge mean within 1 point of the plain arm.
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Lessons
- price from transcripts deduped on message id with the current generation's table; Sampo's model-prices.json was a generation stale (T-7526), so its own cost figures read about 10x high for Haiku
