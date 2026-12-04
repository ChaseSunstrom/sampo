---
id: T-4157
type: RESEARCH
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-11T05:03:28Z
updated: 2026-11-11T05:15:29Z
---
# Analyze the behavior and the user's steers of the long Sampo session that ended…
## Raw request
> RESEARCH: analyze the behavior and the user's steers of the long Sampo session that ended 2026-11-10, of this session and of the JARVIS session, and why each didn't figure out by itself what it needed to; every root cause becomes a fix. User 2026-11-10: 'and also analyze the behavior, my steers of that session, and this one, and why it didn't just figure everything out that it needed to, for this session and JARVIS, etc.'
## Interpretation
Reading 1 (taken): mine the three sources (the long session's transcript after the T-4115 audit, this session, the JARVIS sessions and ledger) for every steer and for stretches of wasted work; classify whether the agent already had what it needed; group into root causes; each becomes a task. Reading 2 (ruled out): only extend the T-4115 count: the user asks why, not how many.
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
- 2026-11-11T05:03:28Z created
- 2026-11-11T05:04:01Z a Sonnet agent mines the transcripts into ~/.cache/claude-ops/steer-analysis (report.md, steers.jsonl); the main thread writes the root causes and captures the fixes
- 2026-11-11T05:15:09Z mined (Sonnet agent, 575 classified rows in ~/.cache/claude-ops/steer-analysis/steers.jsonl; labels are regex-based, about +-20%): session 1 160 steers of 390 messages, 72% repeats; JARVIS 50 of 183, 68% repeats; ~97% already knowable. 13 root causes; biggest RC2 unverified 'fixed' (54). Already queued: T-4119 T-4120 T-4121 T-4122 T-4124 T-4125 T-4131 T-4132 T-4153 T-4158 and the guard findings; six new captures made.
- 2026-11-11T05:15:29Z dropped: mined: 13 root causes, report given in the session of 2026-11-10; fixes are T-4160..T-4165 plus those already queued (T-4119..T-4125, T-4131, T-4132, T-4153, T-4158); data in ~/.cache/claude-ops/steer-analysis
## Follow-ups captured
