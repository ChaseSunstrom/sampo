---
id: T-4880
type: CLEAN
tier: S
status: dropped
priority: normal
scope: [plugin/agents/fm-builder.md]
depends_on: []
source: discovered
created: 2026-11-17T07:51:12Z
updated: 2026-12-03T06:10:27Z
---
# Builder briefs say run tests in the foreground with Bash timeout 600000, but under load…
## Raw request
> Builder briefs say run tests in the foreground with Bash timeout 600000, but under load the harness moves a foreground command to the background at about 180 s (T-3277's builder: a repo-shape run waited 794 of 803 s for slots). The lane brief and builder prompt should say: start the run with run_in_background and wait with timeout 590 tail --pid=PID, reading its exit from the output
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
- 2026-11-17T07:51:12Z created
- 2026-11-22T22:30:11Z follow-ups settled: f-698883b9 captured T-6015, f-3a36d518 captured T-6016
- 2026-12-03T06:10:27Z dropped: done on trunk: plugin/agents/fm-builder.md:60-61 (T-4826) tells builders to wait on a moved-to-background run with timeout 590 tail --pid=PID
## Follow-ups captured
- [captured T-6015] PERFORMANCE: PERF: builder tool calls per lane — builders make 32-256 tool calls, each re-reading the whole growing context (T-5982's builder read 14.3M cached tokens, T-5985's 10.3M); meter tool calls and cache-read tokens per lane in the cost-per-lan… (f-698883b9 discovered) — whole text: audits/T-4880.finding-698883b9.md
- [captured T-6016] PERFORMANCE: PERF: agent definition changes (fm-builder.md, fm-reviewer.md) reach only sessions started after them — T-5963/T-5965's builder cuts did nothing for the running lead's builders; detect a changed agents/*.md against the running session's st… (f-3a36d518 discovered) — whole text: audits/T-4880.finding-3a36d518.md
- [captured T-10316] FEATURE: test_close_fields_trailer ContractAsksForTrailers is red on trunk cf9751cfd: plugin/agents/fm-builder.md lacks the phrase it asserts (f-d76e1bff discovered)
