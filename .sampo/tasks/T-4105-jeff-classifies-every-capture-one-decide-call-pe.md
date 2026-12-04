---
id: T-4105
type: FEATURE
tier: L
status: captured
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-10T14:07:55Z
updated: 2026-11-27T00:06:17Z
batched_in: T-7027
---
# Jeff classifies every capture: one decide() call per new request answers type, tier and…
## Raw request
> FEATURE!: Jeff classifies every capture: one decide() call per new request answers type, tier and where it goes (joins an open task, merges with one, is a duplicate, or is new), with Jeff's trained adapter (jeff-sampo-decide) first and the rule as the fallback below its confidence bar; each use goes live on its own when the bench shows it beats the rule, and a weekly re-bench keeps it honest
> CONTEXT: The user, 2026-11-10, verbatim: "can we have a way to classify everything with jeff? and is it even being used yet? also tasks take forever, there's no point where tasks get reclassified or merged together, everything becomes a task, even small, that has to do the whole process, instead of being added to other ones, etc."
> CONTEXT: Measured 2026-11-10: fm doctor lists jeff, jeff-triage, jeff-code-router and jeff-sampo-decide as local backends, but live: none; models.decide() is called live only from mcp.py; intake writes its type and tier calls to shadow.jsonl (838 each, dedupe 4, lead-triage 20) and nothing reads Jeff's answer at capture. The last bench (2026-11-04, 148 held-out asks): rule path type 72%, tier 37%; Jeff base 49% and 26%; jeff-sampo-decide 76% and 64% where it answers, but it answers 17%; promotion needs a hand-written model-live decision row, and none exists
> MUST: the user's rule stands (T-2486): a use goes live only when the bench shows it beats the path it replaces; promotion and demotion are automatic from the bench, never a hand-written row; below the bar the rule answers, as now
> DONE-WHEN: a capture's type, tier and placement come from one classifier call with its backend and probability on the brief; fm doctor shows which uses are live and why; the bench reruns weekly and on a new adapter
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
- 2026-11-10T14:07:55Z created
- 2026-11-10T14:08:00Z set tier=L
- 2026-11-10T14:11:42Z found: nothing schedules the classifier re-bench: night runs 'exam models run --night' (Louhi's coding exam, once a Rune generation); 'exam models --loo --adopt', the scoring that promotes a use, only ever ran by hand (last 2026-11-04); started it by hand 2026-11-10
- 2026-11-10T14:14:32Z steer (user 2026-11-10): the classifier is whichever backend wins the bench, not Jeff only: T-4109 builds a millisecond-scale head of Sampo's own as decide()'s first backend, Jeff the second opinion
- 2026-11-10T14:19:13Z rescore m20261110-081044128 (2026-11-10, 159 held-out items, 9 projects): intake-type rule 70.4%; tev1:4b 83.5% on 53.5% coverage (gain lower bound +0.027), d3:4b 78.6% on 70.4% (+0.021); kev:4b adopted (100% on 3.8%) then demoted at once by live agreement 160/280 under 0.964; intake-tier: nothing beats the rule (38.4% = majority). All four Jeff profiles errored 159/159: jeff-serve on 127.0.0.1:8766 is not running. No use is live.
- 2026-11-10T14:22:03Z the weekly exam models --loo --adopt must start jeff-serve first (its venv and the GPU are there; it was simply not running on 2026-11-10) and stop it after, else Jeff is never measured; T-4111 makes a down server show as down instead of zeros
- 2026-11-10T14:43:49Z steer (user 2026-11-10): "why does everything have to be nightly, what if the user only has sessions open during the day" -> no clock schedules: cheap work runs at its event, retraining after enough new examples, heavy work in the next idle stretch with a deadline (see the need-and-idle task)
- 2026-11-26T01:49:32Z batched into T-6610
- 2026-11-27T00:06:16Z unbatched: T-6610 was dropped
- 2026-11-27T00:06:17Z batched into T-7027
## Follow-ups captured
