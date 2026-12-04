---
id: T-3863
type: FEATURE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-08T06:10:09Z
updated: 2026-11-27T03:39:02Z
steer_method_rate: 0.218
done_in: T-6611
---
# For every task, work out the full set of surfaces the change touches before acting:…
## Raw request
> and skills on making sure everything is covered, unasked stuff, exhaustive thinking/reasoning, etc. etc. so I don't need to ask you to do everything, and you're smarter, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- For every task, work out the full set of surfaces the change touches before acting: code, callers and dependents, tests, docs, config, migrations, types, error handling, edge cases and adjacent files. Then handle all of them without waiting to be asked for each one.
- Do the obviously implied follow-through unprompted: update or add tests, fix references broken by the change, update docs and changelogs, and remove dead code the change creates. Add a regression test for any bug fixed.
- Before starting, list the explicit requirements and the unstated ones (conventions, compatibility, performance, security, accessibility, failure modes). Check the finished work against that list.
- Reason exhaustively on non-trivial work. Consider alternatives and failure modes, look for what could be missed, and re-check the result against the original intent. Keep the effort in proportion: depth for hard or risky work, brevity for trivial work.
- Prove completion with evidence: run the tests, build, linters and type checks, and exercise the behavior directly. Report what was run and the actual results, including failures and anything skipped.
- Act rather than advise. If a step is within scope and reversible, do it instead of proposing it or asking permission, and don't make the user prompt for each piece.
- Look for related problems while working (same bug pattern elsewhere, inconsistent siblings, latent issues). Fix the small ones in scope. Report larger ones separately and don't fold them silently into the change.
- Finish with a short account of what was done and what was found but left alone, so the user can see it was covered.
- Treat this as a standing, reusable way of working. Encode it as built-in skills, checklists or prompts in Sampo (completeness sweep, unasked-but-needed work, exhaustive review, final verification), so it applies by default and the user doesn't have to restate it.
- Keep anything outward-facing, destructive or irreversible behind the user's explicit grant, even when being thorough: pushing, publishing, sending messages, deleting or overwriting data, spending money, and changes to shared or production systems. Ask first, and a grant for one action doesn't exten…
- Don't let thoroughness become scope creep. Extra work must serve the user's evident goal, stay reversible, and be easy to review or undo. Flag anything large or ambiguous instead of doing it silently.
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
- 2026-11-08T06:10:09Z created
- 2026-11-26T01:49:33Z batched into T-6611
- 2026-11-27T03:39:02Z done in T-6611 (batch)
## Follow-ups captured
