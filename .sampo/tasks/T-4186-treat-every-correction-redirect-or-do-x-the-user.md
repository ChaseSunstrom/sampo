---
id: T-4186
type: FEATURE
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-11T05:44:56Z
updated: 2026-11-26T01:49:21Z
steer_method_rate: 0.218
batched_in: T-6592
---
# Treat every correction, redirect, or "do X" the user gives mid-session as evidence of a…
## Raw request
> like I want YOU to see all of the messages and responses and why I had to keep steering it and telling it to do things, and fix Sampo and what not to make it so I don't need to do that, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- Treat every correction, redirect, or "do X" the user gives mid-session as evidence of a gap in Sampo, not a one-off. Find the pattern behind it and fix the harness so the user doesn't have to say it again.
- Read the full history of the session and prior sessions (every user message and every Sampo response) to find what the user had to steer: repeated nudges, reversals, "you forgot", "also do", "stop doing", and "why didn't you".
- For each steering moment, record what the user wanted, what Sampo did instead, and the root cause, such as a missing check, a weak plan, early stopping, skipped verification, or a misread of intent.
- Group the steering moments into general failure patterns, then fix each pattern at its source. Source changes include prompts, rules, planning and proving steps, completion checks, defaults, and tests of Sampo itself. Don't patch only the case that came up.
- Make each fix complete across every surface it touches: the code, the prompts and rules, the tests, the docs, and the measures that show whether it worked. Don't leave any of these half-updated.
- Make each fix concrete and checkable. Replay or simulate the original steering situations and confirm that Sampo now does the right thing without being told. Report what passed and what didn't, without hedging.
- Act directly on the fixes instead of only advising or listing options. Choose a recommended approach and apply it.
- Turn the user's steers into standing defaults so they apply in future sessions, for example always finishing the whole task, verifying before claiming done, and covering all affected places.
- Ask for the user's grant before anything outward-facing, destructive, or irreversible. This includes publishing, pushing, deleting or overwriting data, and sending content to outside services. Approval in one context doesn't carry over to another.
- Keep the user's personal details out of anything sent to outside services unless they explicitly ask.
- After the fixes, summarize what recurring steering was found, what changed, and what remains unfixed or unverified.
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
- 2026-11-11T05:44:56Z created
- 2026-11-26T01:49:21Z batched into T-6592
## Follow-ups captured
