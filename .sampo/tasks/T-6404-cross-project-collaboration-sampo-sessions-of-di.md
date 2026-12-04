---
id: T-6404
type: FEATURE
tier: L
status: blocked
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-25T13:45:03Z
updated: 2026-11-30T09:55:48Z
asked: verbatim
batched_in: T-6687
---
# Cross-project collaboration: Sampo sessions of different projects (kith, foreman,…
## Raw request
> FEATURE: Cross-project collaboration: Sampo sessions of different projects (kith, foreman, parlor, the JARVIS box) plan and build features together: a shared proposal/plan thread with owners per repo, requests filed straight into the other project's queue with a back-link, status flowing back when the other side lands, contracts (an API or file format one side exposes) checked by both sides' tests, and a joint view on the live page. Builds on bus.py, claims (T-3321), T-3933 and the machine-wide server (T-3023). Must not launch any session: queued work waits until the user starts them.
> CONTEXT: the user, 2026-11-25: "I have another account who's usage resets Saturday 9 am, also is everything being automated? Etc? Also can we have the ability for multiple sampo sessions to collaborate and work together on features for their own projects and planning/communicating? For example, kith being able to work with you, parlor, and Jarvis to implement features that make those things compatible with kith, stuff like that, dont launch those sessions yet though. And also sampo working with any harness like codex, any API, etc. Every feature, not just a few things"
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
- 2026-11-25T13:45:03Z created
- 2026-11-26T01:50:26Z batched into T-6687
- 2026-11-30T09:55:48Z blocked: Not built in this batch: cross-project collaboration spans bus.py, claims (T-3321), T-3933 and the machine-wide server (T-3023), and needs design decisions across kith, foreman, parlor and the JARVIS box (thread ownership, the contract format, how a session is started without launching it). No code exists for the shared thread, the back-linked request or the status flow-back; the follow-ups are captured separately.
## Follow-ups captured
