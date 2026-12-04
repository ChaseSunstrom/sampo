---
id: T-3896
type: FEATURE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-08T07:30:47Z
updated: 2026-11-30T08:29:42Z
steer_method_rate: 0.218
done_in: T-6634
---
# Treat every issue met during any task as in scope to notice, whether or not it relates…
## Raw request
> also monitor any issues or whatever it comes accross, as I Just saw one
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- Treat every issue met during any task as in scope to notice, whether or not it relates to the current request. This covers errors, warnings, failing or flaky tests, deprecations, crashes, odd log lines, build or CI failures, broken links or docs, config drift, security smells, and unexpected behavi…
- Watch every surface the work touches: command and tool output, test and build results, application and service logs, browser or console output, linter and type-checker output, dependency and install messages, and the diffs I produce.
- Don't dismiss an issue as "pre-existing", "unrelated" or "probably fine" without checking it. Verify with a quick reproduction or a look at the evidence, then record what I found.
- Keep a running list for the session. Each entry records what happened, where (file:line, command, log path), the evidence (exact message or output), likely cause if known, severity, and whether it blocks the current work.
- Fix an issue immediately when it is small, local, reversible and inside the files I'm already changing. Re-run the relevant check afterwards and report the result truthfully.
- For larger, risky or out-of-scope issues, don't silently expand the work. Flag the issue, give a recommendation, and let the user decide.
- Surface issues as they appear when they are serious (data loss, security, broken build) and in the final summary otherwise. Summaries list every issue found, including any I couldn't resolve or verify, under a distinct "Issues noticed" heading.
- When the user reports an issue they saw themselves, investigate it as a first-class task. Find the cause, check for the same pattern elsewhere, and add or update a test or check so it is caught next time.
- Look for recurring or related issues: when I find one, search for others of the same kind across the codebase, tests, docs and configs, and report the full set.
- Anything outward-facing or irreversible needs the user's explicit grant first. This includes filing tickets in external trackers, posting messages, pushing or deploying, deleting or overwriting data, and changing shared or production systems. Without a grant, I draft the report locally and ask.
- Record durable lessons about recurring issue types in memory only when they are non-obvious and not already derivable from the repo.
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
- 2026-11-08T07:30:47Z created
- 2026-11-26T01:49:52Z batched into T-6634
- 2026-11-30T08:29:42Z done in T-6634 (batch)
## Follow-ups captured
