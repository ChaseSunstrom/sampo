---
id: T-3836
type: FEATURE
tier: L
status: captured
priority: normal
scope: []
depends_on: [T-3845]
source: user
created: 2026-11-08T04:38:13Z
updated: 2026-11-26T01:50:26Z
batched_in: T-6688
---
# FEATURE: an overseer keeps the sessions doing the work on the user's direction: a…
## Raw request
> FEATURE: an overseer keeps the sessions doing the work on the user's direction: a watching session (sampo oversee) reads each worker's recent tool calls, briefs and closes (headless sampo run workers, fm-builder lanes, other Claude sessions) against the mandate, the profile and the user's recent steers, steers on drift with sampo conductor steer or bus send, and turns each correction into a standing rule plus a check; the user asked 2026-11-08 'how can I have an orchestrator watch over you, or you watch over an orchestrator that does all of the work, to make sure sampo starts going the direction I want'
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] sampo scorecard prints the direction's measures (user asks not landed: count and oldest; landed not shipped; lanes waiting; agent CPU share; tokens per closed task; steers per day; Kalevala towers climbing) with each one's bar from research/direction.md, model-free — verify with `nice -n 10 python3 plugin/tests/run.py test_scorecard`
- [ ] the hourly tick turns a measure past its bar for two ticks into one open task naming the measure, its value and its bar (model-free, deduped) — verify with `nice -n 10 python3 plugin/tests/run.py test_scorecard -k drift_becomes_work`
- [ ] an overseer pass (sampo oversee, the night and on demand) reads each live session's recent turns and the last day's closes against the direction's Never list and the user's steers, and sends each drifting session one steer through the bus; each correction it makes twice becomes a standing rule with a check — verify with `nice -n 10 python3 plugin/tests/run.py test_oversee`
- [ ] the profile digest leads with the direction's one line, and brainstorm packs and the intent audit lens carry it — verify with `nice -n 10 python3 plugin/tests/run.py test_profile -k direction_leads`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-08T04:38:13Z created
- 2026-11-08T04:45:58Z scope (T-3839): the overseer reads research/direction.md (its section 8 measures table is the drift scorecard), and brainstorm packs and the intent audit lens should get the direction's one line too; the profile digest shows only its first ~8 items, so the direction (item 10) needs a lead place there
- 2026-11-08T05:18:14Z set depends_on=['T-3845']
- 2026-11-08T05:18:14Z split: T-3845 (scorecard and drift captures, builder-sized) and T-3846 (direction leads the profile digest); T-3836 keeps the overseer pass that reads sessions and steers
- 2026-11-26T01:50:26Z batched into T-6688
## Follow-ups captured
