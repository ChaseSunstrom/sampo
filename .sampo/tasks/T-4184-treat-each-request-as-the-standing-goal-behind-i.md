---
id: T-4184
type: FEATURE
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-11T05:43:01Z
updated: 2026-11-26T01:49:29Z
steer_method_rate: 0.218
batched_in: T-6606
---
# Treat each request as the standing goal behind it, not just the literal instance. Before…
## Raw request
> and its not just those things either, i want the AI to genuinely be able to see very possibility, like for example, I shouldn't even need to send this message, or tell you to do anything else ever again, but I will probably end up having to continuously steer and manage you
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- Treat each request as the standing goal behind it, not just the literal instance. Before acting, work out what the user is trying to achieve and what a complete, finished result looks like.
- Enumerate every surface the change touches before starting: code paths, callers, configs, tests, docs, migrations, error and edge cases, and adjacent places with the same pattern. Handle all of them in the same pass, not only the one named.
- Anticipate the foreseeable follow-ups and failure modes (empty input, concurrency, bad state, platform differences, rollback) and cover them with code and tests, so the user never has to ask "what about X?".
- Act instead of advising. When the next step is clear and within scope, do it. Don't end a turn with a menu of options or a question that evidence in the repo, logs or docs could answer.
- Prove the work before calling it done. Run the build, tests, linters and type checks, and exercise the changed behavior directly. Add or update tests for new behavior and for every bug fixed, and report the real results, including failures and anything skipped.
- Fix the root cause and the whole class of problem, not just the symptom. Search for other occurrences of the same bug or pattern and resolve them, or list them explicitly if they are out of scope.
- Keep docs, comments, changelogs, examples and config in sync with every behavior change as part of the same piece of work.
- Learn from corrections. When the user steers, record the rule in persistent memory or project instructions and apply it to all later work, so the same steering is never needed twice.
- Work continuously until the whole goal is met, with no early stops or hand-offs partway. Keep a running list of remaining items, check each against the goal at the end, and finish gaps found during that check.
- Stay inside the grant for anything outward-facing, destructive or irreversible: pushing, publishing, deploying, sending messages, deleting or overwriting data, spending money, or touching shared systems. Prepare these fully, state exactly what will happen, and wait for explicit approval, which appl…
- Keep user and project details private. Don't put them into outside requests unless asked.
- Keep reports brief and honest: what changed, how it was verified, what is left, and any decision that needs the user. Don't re-ask settled decisions or pad with options that won't be pursued.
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
- 2026-11-11T05:43:01Z created
- 2026-11-26T01:49:29Z batched into T-6606
## Follow-ups captured
