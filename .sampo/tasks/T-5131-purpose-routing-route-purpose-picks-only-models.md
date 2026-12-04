---
id: T-5131
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/models.py, plugin/tests/test_purpose_route.py]
depends_on: [T-5127]
source: user
created: 2026-11-19T06:10:54Z
updated: 2026-11-26T01:50:24Z
parent: T-4316
big_key: h1
big_sig: c9c7b82d
harness_plan: big
batched_in: T-6684
---
# Purpose routing: route(purpose) picks only models made for the job, never one whose card warns against it, best exam score first
## Raw request
> Child h1 of T-4316 (Hands): Purpose routing: route(purpose) picks only models made for the job, never one whose card warns against it, best exam score first
## Interpretation
T-4316's Design, the interfaces this child touches:
- note: done (relied on): card format, confined runner, sampo card list/show/call/test/rank and seed cards (T-3160; plugin/lib/sampo/callcards.py:1259 call, :1702 run_tests); harness-driven cards and the off/on paired card bench (T-3181; callcards.py:1457 ARMS, :1603 bench); the exact sign test (callcards.py:1447 sign_test); model and chain cards (T-4837); call outcomes rank pick (T-4919; callcards.py:1687); card requests mined (T-4920; plugin/lib/sampo/cardmine.py); panel cards (T-3662); Sampo Code card tool (smith.py:4211) and skill tool (smith.py:3838, T-1390) with skill use measured and routed (T-3858); skills by name over MCP (mcp.py:76 lib_show takes plugin:skill); profile purposes and for_purpose (T-3744; models.py:313, :665); the frontier gap and its Claude reference arm on held-out exam scenarios (T-3930; louhi.py:4334, gap_ref :4385, sampo exam gap --ref --sonnet).
## Assumptions (confidence)
## Acceptance criteria
- [ ] route keeps the profiles that list the purpose, else those declaring none, never a specialist that does not list it and never one whose avoid names it (fallback included), orders by held-out share read from research/gap.jsonl without importing louhi, and returns none when no profile is left, which resolve(purpose=) reports naming the job; a malformed avoid is refused while an unknown purpose word in a profile only warns; complete records its purpose in the call ledger — verify with `python3 plugin/tests/run.py test_purpose_route`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] test first with stub profiles and stub gap rows  <- CURRENT
2. [ ] PURPOSES and avoid in _profile, route(), resolve(purpose=) and complete(purpose=) into note_call
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:10:54Z created
- 2026-11-19T06:18:28Z set depends_on=['T-5127']
- 2026-11-26T01:50:24Z batched into T-6684
## Follow-ups captured
