---
id: T-3919
type: FEATURE
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-08T15:05:36Z
updated: 2026-12-02T22:30:21Z
steer_method_rate: 0.218
batched_in: T-6615
---
# Resume the interrupted or in-progress work now. Pick up from the last completed step…
## Raw request
> continue, you don't need to hold off that much either, my other account still has 30% usage left as well
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- Resume the interrupted or in-progress work now. Pick up from the last completed step without re-asking or re-planning what is already settled.
- Stop holding off, pausing, or rationing work to conserve usage. Run the full plan across every surface it touches: code, tests, docs, and verification.
- Don't cut scope, skip checks, or defer steps just to save tokens or quota. Use the verification the task needs, such as tests, builds, and review passes, and report any step actually skipped.
- Treat the user's remaining usage on the other account (about 30%) as headroom they have accepted. It is not a reason to slow down, and it is not a limit to plan around.
- Don't use, switch to, or touch the other account's credentials, sessions, or config unless the user explicitly directs it. Their mention of it is context, not a grant.
- Keep working autonomously across steps. Pause only for outward-facing, destructive, or irreversible actions (pushes, publishing, deletions, overwrites, spending beyond the stated budget) that haven't been authorized.
- If a hard quota or rate limit is actually hit, say so plainly with the evidence, state what is done and what remains, and stop. Don't quietly degrade the work.
- Report outcomes faithfully when done: what was completed and verified, what failed with its output, and what was skipped.
## Assumptions (confidence)
## Acceptance criteria
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Look at the real surface first (K-9F78FF): open the real thing the user looks at (the agent workflow) and record what you see (sampo shot URL, curl); the earlier cause was wrong or incomplete, so find the cause there before changing anything  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-08T15:05:36Z created
- 2026-11-26T01:49:37Z batched into T-6615
- 2026-12-02T22:30:21Z reported again on 2026-11-08T19:05:15Z (K-9F78FF, said 3x: controlling usage burn) while open; the work goes on
## Follow-ups captured
