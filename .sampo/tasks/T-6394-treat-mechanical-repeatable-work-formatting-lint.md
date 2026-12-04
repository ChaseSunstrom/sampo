---
id: T-6394
type: FEATURE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-25T12:50:43Z
updated: 2026-11-30T14:39:44Z
asked: derived
steer_method_rate: 0.218
group: user steers on cost and automation
done_in: T-6614
---
# Treat mechanical, repeatable work (formatting, linting, running tests and builds, file…
## Raw request
> like almost none of this stuff you're doing needs to be done by you, it should be automated, etc. and should we switch your model to haiku so its cheaper? basically every turn, I see the cost go up by a $1
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- Treat mechanical, repeatable work (formatting, linting, running tests and builds, file and dependency checks, boilerplate generation, release and chore steps) as something to automate, not something to do by hand each turn.
- When a step would be done by hand a second time, write the script, task-runner target, git hook or CI job that does it, run it once to prove it works, and use it from then on.
- Document each automation where the project keeps its instructions (README, CLAUDE.md or the task runner's help) with its exact invocation, and add tests when it contains real logic.
- Save model turns for judgment work (design, debugging, review, tradeoffs) and hand deterministic work to tools. Prefer targeted search and partial reads over re-reading whole files or re-deriving known facts.
- Treat cost as a standing constraint. When per-turn spend is high, name the likely drivers (large context, repeated reads, long outputs, parallel agents) and cut them, then compare cost before and after to check the change helped.
- Use the cheapest model that can do the task well. Recommend Haiku for routine or mechanical turns and the stronger model for hard reasoning or risky changes. Give a concrete recommendation for the current work rather than a survey.
- Switching the session model is the user's setting (`/model`), so recommend the switch and leave it to them unless they say to make it.
- Add local automation (scripts, hooks, task targets) directly and list what was added. Keep anything outward-facing or irreversible (deploys, publishing, pushes, scheduled jobs that act on shared systems, deletions) behind the user's explicit approval.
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
- 2026-11-25T12:50:43Z created
- 2026-11-26T01:49:36Z batched into T-6614
- 2026-11-30T14:39:44Z done in T-6614 (batch)
## Follow-ups captured
