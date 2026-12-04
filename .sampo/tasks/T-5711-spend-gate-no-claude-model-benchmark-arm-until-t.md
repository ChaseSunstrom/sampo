---
id: T-5711
type: FEATURE
tier: S
status: dropped
priority: normal
scope: [plugin/lib/sampo/spendgate.py, plugin/lib/sampo/bench.py, plugin/lib/sampo/kalevala.py, plugin/tests/test_spendgate.py]
depends_on: []
source: self
created: 2026-11-22T06:29:14Z
updated: 2026-11-22T06:35:19Z
builder: 2026-11-22T06:32:11Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|5376|721280
---
# Spend gate: no Claude-model benchmark arm until the local arm is ready
## Raw request
> Spend gate: no Claude-model benchmark arm until the local arm is ready
## Interpretation
Reading 1 (chosen): one function spendgate.check(p, model, why) that every Claude-model benchmark or exam start calls; it refuses while the local/Sampo arm's readiness metric (a row in plugin/data/spend-ready.json read against sampo bench runs) is below its target or missing, and an explicit --claude-ok WHY runs it and logs a spend_shift event.
Reading 2 (ruled out): a budget cap on benchmark spend (budget.check). Ruled out: the user's rule is about when (before Sampo is ready), not how much; a cap would still allow the spend.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a benchmark or exam arm on a Claude model is refused with the reason and the readiness number unless the project's local/Sampo arm reached its target; --claude-ok WHY lets it run and logs a spend_shift event — verify with `python3 plugin/tests/run.py test_spendgate`
- [ ] the gate is the one function every Claude-model benchmark start calls (bench _turn, kalevala, benchtb), so no arm starts around it — verify with `python3 plugin/tests/run.py test_spendgate -k every_path`
## Non-goals
## Approach (options → choice → why)
1) A shared spendgate.check called at each argv builder. fails if: a new benchmark entry point builds its own argv (the every_path test greps for claude argv builders so a new one fails the test). 2) use what exists: budget.check (budget.py) caps USD per command and day. fails if: a cap allows the spend: the user's rule is about WHEN (before Sampo is ready), not how much. 3) do less: a note in memory and the bench docs. fails if: that is today's state (a memory note, and the benchmark got planned anyway). Choice 1 (80%): one function, one override flag that leaves a ledger row; readiness is a data file so the bar moves without code. Risk: 'ready' needs a measurable metric; until one exists the file's default is 'not ready', which blocks all Claude arms, which is the user's stated wish.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Test first: Claude arm refused while the readiness row is below target or missing; allowed with --claude-ok WHY (event logged); a local model arm is never gated; every starter calls the gate (an AST or grep test over bench.py, bench_swe.py, benchtb.py, kalevala.py for 'claude' argv builders)  <- CURRENT
2. [ ] New plugin/lib/sampo/spendgate.py check(p, model, why=None): Claude model names (opus, sonnet, haiku, fable, claude-*) are paid arms; readiness = the newest local/Sampo row in sampo bench runs against plugin/data/spend-ready.json {metric, target} (the user's 2026-11-22 bar: not just match plain Claude Code's cost, beat it massively); missing data is 'not ready'; raises c.PolicyError naming the number and --claude-ok
3. [ ] Call it at bench.py:599 (_turn, before the argv is built), kalevala.py:383 (session_argv: the 'claude' argv builder; its _spawn at :453 also checks argv[0] == 'claude'), and in bench_swe.py and benchtb.py wherever a models profile of kind 'anthropic' (models.py:100) is chosen for an arm (read how each picks its profile; they do not build a claude argv themselves); add --claude-ok WHY to the bench, bench swe/tbench and kalevala parsers; log spend_shift {model, why} on an override
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-22T06:29:14Z created
- 2026-11-22T06:29:39Z step 3 text: Call it at bench.py:599 (_turn, before the argv is built), kalevala.py:383 (session argv), benchtb.py and bench_swe.py where they start a claude -p; add --claude-ok WHY to the bench and kalevala parsers; log spend_shift {model, why} on an override → Call it at bench.py:599 (_turn, before the argv is built), kalevala.py:383 (session_argv: the 'claude' argv builder; its _spawn at :453 also checks argv[0] == 'claude'), and in bench_swe.py and benchtb.py wherever a models profile of kind 'anthropic' (models.py:100) is chosen for an arm (read how each picks its profile; they do not build a claude argv themselves); add --claude-ok WHY to the bench, bench swe/tbench and kalevala parsers; log spend_shift {model, why} on an override
- 2026-11-22T06:32:11Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5711.builder.md
- 2026-11-22T06:35:19Z dropped: duplicate of T-5584: only the user lifts the Claude bench ban (user-only sampo claude-bench on); a readiness gate with an agent --claude-ok override contradicts that; the every-path test idea moves to T-5584
## Follow-ups captured
