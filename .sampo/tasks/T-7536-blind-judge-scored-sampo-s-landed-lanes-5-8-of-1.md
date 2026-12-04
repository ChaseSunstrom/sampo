---
id: T-7536
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-28T00:38:49Z
updated: 2026-11-29T23:28:02Z
asked: derived
batched_in: T-8427
---
# Blind judge scored Sampo's landed lanes 5.8 of 10 against plain Claude Code's 8.0 on 5…
## Raw request
> Blind judge scored Sampo's landed lanes 5.8 of 10 against plain Claude Code's 8.0 on 5 tasks (research native-bench-2026-11-27): the pilot accepted a lane that skipped a brief step (T-6495, placebench untouched), one whose next runner pass crashed (T-7148, fixed later by T-7284) and one naming the wrong path (T-6239). Make the pilot's review check each brief step has its change and test, and run the changed loop once, so these classes fail review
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
- 2026-11-28T00:38:49Z created
- 2026-11-28T01:25:40Z steer: the reviewer also runs with Bash denied (lanepilot JUDGE_TOOLS) and at low effort for small lanes (PILOT_EFFORT), so it cannot run the changed loop; T-7148's crash only shows on the runner's second pass and its tests never ran the pool
- 2026-11-29T23:28:02Z batched into T-8427
## Follow-ups captured
