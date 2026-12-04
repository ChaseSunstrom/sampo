---
id: T-3901
type: FEATURE
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-08T07:39:50Z
updated: 2026-11-26T01:49:25Z
steer_method_rate: 0.218
batched_in: T-6599
---
# Before starting each unit of work, and at regular points during long sessions, read…
## Raw request
> please also monitor usage and control that session accordingly , and remember to keep improving Sampo based on it and local models behavior, etc. I still want it to keep super improving and such, but I don't want all of the weekly usage to get burned
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- Before starting each unit of work, and at regular points during long sessions, read current usage: tokens, cost, and the share of the weekly allowance already used and remaining. Record it in a visible usage log.
- Keep a weekly budget plan that spreads the allowance across the days left in the week, with a reserve (about 20%) held back for user-requested work. If usage runs ahead of pace, throttle automatically without waiting to be asked.
- Throttle in graded steps. In order: shorten context and cut redundant reads and re-derivations; batch and parallelize tool calls; move routine work (search, summarizing, formatting, simple edits, first-pass checks) to cheaper or local models; lengthen intervals between autonomous cycles; pause auto…
- Run the improvement work as a metered background job with its own per-session and per-day spending cap. It must never consume the reserve or crowd out work the user has asked for.
- Keep improving Sampo continuously, but pick each improvement by expected value per unit of usage. Rank candidates by evidence: failures, retries, wasted tokens, slow or low-quality local-model runs, and repeated manual corrections. Do the highest-value ones first.
- Record local-model behavior as data: which tasks each model handles well or badly, its failure modes, its latency, and its quality compared with the hosted models. Use these records to tune routing (what goes local and what goes hosted), prompts, and fallbacks.
- Verify every improvement by measurement before keeping it. Run tests and compare before/after cost and quality, and revert any change that doesn't clearly help or that raises usage without a matching gain.
- Update the docs and tests for each change: usage-monitor behavior, thresholds, routing rules, and what was learned. Keep this where the user can review it.
- At the end of each session, and at least daily, report usage against the plan: spent, remaining, pace, throttle level in effect, and the improvements made with their measured effect.
- If usage can't be read or measured, assume the conservative throttle level and say so. Don't keep running at full rate.
- Do not change the user's limits, plan, billing, or credentials, and do not take any outward-facing, destructive, or irreversible action in the name of saving usage or improving Sampo without the user's explicit grant. Changing budget thresholds is the user's decision. Propose changes instead of app…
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
- 2026-11-08T07:39:50Z created
- 2026-11-26T01:49:25Z batched into T-6599
## Follow-ups captured
