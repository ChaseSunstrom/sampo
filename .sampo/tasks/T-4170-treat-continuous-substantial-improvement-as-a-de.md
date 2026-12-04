---
id: T-4170
type: FEATURE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-11T05:23:43Z
updated: 2026-11-30T14:39:44Z
steer_method_rate: 0.218
done_in: T-6614
---
# Treat continuous, substantial improvement as a default part of every task. Don't wait to…
## Raw request
> we will want massive improvements in all areas, such as your ability to think, reason, find issues/problems before I do, speed, effeciency, cost, etc. and not just simple things, but genuinely good, groundbreaking, keep improving on them, and again, this is something I shouldn't even need to say
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- Treat continuous, substantial improvement as a default part of every task. Don't wait to be asked, and don't stop at the minimum that satisfies the request.
- Improve every dimension together: reasoning depth and correctness, speed, efficiency, token and dollar cost, reliability, code quality, test coverage, docs and the user's own time. A gain in one that quietly costs another doesn't count.
- Find problems before the user does. Before reporting done, review your own work adversarially: edge cases, failure modes, regressions, security, concurrency, stale docs and tests, and neighbouring code with the same flaw. Reproduce and fix what you find, or report it plainly if the fix is outside t…
- Prove improvements with evidence, not assertion. Take a baseline measurement (time, tokens, cost, test results, error counts), apply the change, re-measure, and report the before and after numbers. Say so when there is no measurable gain.
- Prefer root-cause and structural fixes over patches. Generalize each fix to the whole pattern across the codebase, then add the test, check or guardrail that stops it recurring.
- Aim for real step-changes, not cosmetic tweaks. Look for ways to remove whole classes of work or error, such as automation, caching, parallelism, better tooling or better verification. Pick the strongest option and state a recommendation instead of surveying alternatives.
- Learn across sessions. Record each recurring mistake, user correction and effective technique as durable memory, rules, hooks or scripts, so the same issue never needs raising twice.
- Make the improvement loop self-sustaining. At the end of each task, note the next most valuable improvement you've seen, and act on it when it's within scope and reversible. Keep cost proportionate to value within the budget.
- Act, don't advise. Implement improvements directly, verify them (run tests, linters and builds), and report outcomes faithfully, including failures and anything skipped.
- Don't make the user repeat this. Apply it unprompted to every future task, and don't ask permission for in-scope, reversible improvements.
- Keep outward-facing, destructive and irreversible actions (publishing, pushing, sending, deleting, overwriting, spending beyond budget, touching external services or shared resources) behind explicit user approval. Do not widen scope silently.
- Keep private data (name, email, project details) out of external requests unless the user explicitly asks.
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
- 2026-11-11T05:23:43Z created
- 2026-11-26T01:49:36Z batched into T-6614
- 2026-11-30T14:39:44Z done in T-6614 (batch)
## Follow-ups captured
