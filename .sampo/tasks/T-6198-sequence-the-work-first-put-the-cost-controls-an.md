---
id: T-6198
type: FEATURE
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-23T05:52:15Z
updated: 2026-11-26T01:50:08Z
asked: derived
steer_method_rate: 0.218
batched_in: T-6655
---
# Sequence the work: first put the cost controls and the performance controls fully in…
## Raw request
> and before the generallity or whatever, make sure all cost stuff is in place, and performance stuff too, because we want sampo to be able to make those changes quickly, cost effectively, and with high quality, etc. once the usage resets on wednesday, you can go ham with everything, but in the correct order and making sure cost still stays 10x cheaper than plain claude code, etc. all improvements still need to be there, but we don't need to be as worried about running out of usage immediately, which allows things to get done quicker in the short term etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- Sequence the work: first put the cost controls and the performance controls fully in place, and only then take up the generality work (generalizing past the specific instance). Do not start generality work until the cost and performance foundations are done and verified.
- Cost foundation: make sure every cost-saving mechanism in Sampo is implemented, enabled and measured. That covers budget and usage tracking, model routing to cheaper models where quality allows, caching, context trimming, and avoiding redundant calls. Add a check that reports Sampo's cost per task …
- Hold the cost target as a standing invariant: Sampo stays at least 10x cheaper than plain Claude Code. Check it after every change, and treat any change that breaks the ratio as a regression to fix before moving on. Do not trade it away for speed.
- Performance foundation: make sure the performance mechanisms are in place and measured. That covers latency per task, parallel work where steps are independent, avoiding redundant work, and fast turnaround on changes. Sampo should make changes quickly, cost-effectively and with high quality all at …
- Keep every planned improvement in scope. Nothing is dropped because of the usage limit. The limit only changes the pacing and the order of the work.
- Until the usage limit resets on Wednesday, work in conservative mode. Spend usage frugally, prefer cheap models and small steps, and avoid expensive exploratory runs, so the session does not run out of usage early.
- When the usage resets on Wednesday, switch to full pace. Run everything in the correct order, parallelize freely, and use the larger budget to finish the remaining improvements faster. Keep the 10x cost invariant in force at full pace too.
- Track the plan in writing: record what is done, what is waiting for the reset, and the order of the remaining work. Re-check the date on resume so the switch from conservative to full pace happens when Wednesday arrives and not before.
- Report outcomes faithfully with the measured numbers (cost ratio, latency, quality). If a foundation item is skipped or fails, say so plainly and do not move on to generality work as if it were done.
- Keep anything outward-facing, destructive or irreversible (publishing, deleting, spending beyond the stated budget) behind the user's explicit approval. The "go ham" permission covers pace and parallelism, not those actions.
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
- 2026-11-23T05:52:15Z created
- 2026-11-26T01:50:08Z batched into T-6655
## Follow-ups captured
