---
id: T-5563
type: FEATURE
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-22T04:59:56Z
updated: 2026-12-02T22:30:45Z
steer_method_rate: 0.218
batched_in: T-6607
---
# **Lift the usage cap until Wednesday (2026-11-25, end of day).** In this project and in…
## Raw request
> and actually, remove the usage limit until wednesday, just keep improving performance and cost, effeciency, etc. etc. here, and remove the limit on kith as well, use as many subagents as needed, but I want to make sure kith gets everything done as well, before usage runs out, so keep doing the improvements, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- **Lift the usage cap until Wednesday (2026-11-25, end of day).** In this project and in kith, remove or raise the self-imposed usage, budget, token, and subagent limits in the config or harness settings I control. Record each prior value so I can restore it, and restore them when the window ends. T…
- **Keep improving continuously through the window.** Work on performance, cost, and efficiency in both projects, covering runtime speed, token and API spend, build and test time, dead code, redundant work, caching, and dependency weight. Don't stop after one pass.
- **Back each improvement with a measurement.** Take a before/after benchmark or cost figure, run the full test suite, and update the affected docs and configs. Keep only changes that measurably help and break nothing. Revert the rest.
- **Use as many subagents as the work needs.** Parallelize independent tasks and give each a scoped brief. Check their results before accepting them, and keep their edits from colliding.
- **Make kith's completion the first priority.** Finish everything outstanding in kith before usage runs out. Put kith's remaining work ahead of optional improvements here, and keep a running list of what's left.
- **Pace against the usage remaining.** Check usage regularly. Reserve enough to finish kith's required work, and spend the rest on the improvements. If usage runs low, drop the optional work first and say so.
- **Keep a progress log.** Note what changed, the measured gains, what's still open, and what's blocked. Report results as they are: failures, skipped steps, and unverified claims included.
- **Keep outward and irreversible actions behind your approval.** Don't push, publish, deploy, send anything to external services, delete data, or overwrite anything you haven't looked at without asking. The lifted limits cover usage only, not these actions.
- **Stay inside the two projects.** Don't touch other repos or systems, and don't share private details such as your email with outside services.
- **Return to normal on Wednesday.** Restore the original limits, then give a final summary covering gains, kith's status, and leftover work.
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
- 2026-11-22T04:59:56Z created
- 2026-11-26T01:49:30Z batched into T-6607
- 2026-12-02T22:30:45Z reported again on 2026-11-22T07:26:33Z (K-91AACF, said 2x: Maximizing performance and removing usage limits) while open; the work goes on
## Follow-ups captured
