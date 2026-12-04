---
id: T-3848
type: FEATURE
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: steer
created: 2026-11-08T05:36:09Z
updated: 2026-11-27T03:39:02Z
steer_method_rate: 0.218
done_in: T-6611
---
# Treat Claude and Claude Code as having no 5-hour usage window. Sampo must not model,…
## Raw request
> claude no longer has a 5 hour usage window, so that shouldn't apply to CC
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- Treat Claude and Claude Code as having no 5-hour usage window. Sampo must not model, display, enforce, or plan around a rolling 5-hour limit, reset timer, or session window for CC.
- Find every place that assumes this window and remove it, or make it not apply to CC. Search for `5 hour`, `5h`, `five_hour`, `18000`, `300 min`, "session window", "window resets", and similar, across code, config, defaults, prompts, schemas, UI text, docs, comments, and fixtures.
- Cover each surface the assumption reaches: budgeting and quota math, pacing or throttling, scheduling that waits for a reset, "time until reset" displays, warnings and error messages, retry or backoff tied to the window, and usage reporting.
- Update tests to match. Remove or rewrite tests that assert 5-hour behavior for CC, and add a check that CC paths never create, read, or enforce such a window.
- Update docs, README, changelog, and help text so none still describe a 5-hour window for CC. Keep the wording neutral rather than inventing a replacement limit.
- Scope the change to the 5-hour window only. Leave other limits alone, such as weekly caps, per-request rate limits, token or context limits, and the USD budget, unless the user says otherwise. If a limit is ambiguous, ask or flag it rather than guessing.
- Leave any 5-hour logic that applies to other providers or products intact, and gate it explicitly so it can't reach CC. Don't delete it wholesale.
- Make the edits directly rather than only advising. Then verify by re-running the search, running the tests, and reporting what changed, what remains, and anything that couldn't be verified.
- Any outward or irreversible step, such as pushing, publishing, or changing external or user-level settings, still needs the user's explicit grant.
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
- 2026-11-08T05:36:09Z created
- 2026-11-08T05:43:54Z set priority=urgent
- 2026-11-26T01:49:33Z batched into T-6611
- 2026-11-27T03:39:02Z done in T-6611 (batch)
## Follow-ups captured
