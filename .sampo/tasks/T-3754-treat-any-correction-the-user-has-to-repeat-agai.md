---
id: T-3754
type: FEATURE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-07T22:58:48Z
updated: 2026-11-30T02:45:28Z
steer_method_rate: 0.218
done_in: T-6656
---
# Treat any correction the user has to repeat ("again…") as a standing rule for all later…
## Raw request
> again, I shouldnt even need to say stuff like that
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- Treat any correction the user has to repeat ("again…") as a standing rule for all later work, not a one-off fix. Apply it everywhere it fits, without waiting to be asked again.
- When the user says "I shouldn't need to say that", find the specific behavior they mean in their previous message or my last action. Name it in the reply, correct it at once, and carry it forward as a default.
- Anticipate the obvious and implied parts of a request and do them as part of the work. That covers every file, surface, test, doc, config, and caller the change touches, plus verification that it works.
- Before finishing, check the result against what a careful engineer would expect without being told. Run the relevant tests, type checks, and linters, and confirm the change behaves as intended. Report outcomes faithfully, including failures and anything skipped.
- Act rather than advise. Where the next step is clear and within scope, do it instead of asking permission or listing options.
- Save the repeated instruction as a durable feedback memory, with the reason and how to apply it, so it carries across sessions. Update any existing memory on the same point instead of duplicating it.
- Keep the apology and acknowledgment short, with no defensiveness and no long explanation. The fix and the new default matter more.
- Do not widen the rule into outward-facing, destructive, or irreversible actions (pushing, publishing, deleting, sending, spending). Those still need the user's explicit grant.
- If the referent is truly unclear after checking recent context, ask one short question naming my best guess. Do not guess silently or ask a broad open-ended one.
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
- 2026-11-07T22:58:48Z created
- 2026-11-26T01:50:08Z batched into T-6656
- 2026-11-30T02:45:28Z done in T-6656 (batch)
## Follow-ups captured
