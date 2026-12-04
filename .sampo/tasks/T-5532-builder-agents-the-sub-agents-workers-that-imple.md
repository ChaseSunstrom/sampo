---
id: T-5532
type: FEATURE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-22T03:10:53Z
updated: 2026-11-30T14:39:44Z
steer_method_rate: 0.218
done_in: T-6614
---
# Builder agents (the sub-agents/workers that implement code changes) default to the…
## Raw request
> builders don't need to run on sonnet, they can run on haiku if its good, to help with usage, etc. etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- Builder agents (the sub-agents/workers that implement code changes) default to the cheapest model that can do the job well, Haiku (`claude-haiku-5-5`), rather than Sonnet, to conserve usage and budget.
- Find every place in Sampo where a builder's model is chosen (config defaults, dispatch/spawn code, role-to-model mappings, env vars, CLI flags, docs, examples, tests) and change the default to Haiku in all of them, so no surface still silently resolves to Sonnet.
- Keep this scoped to builders: planners, provers/verifiers, reviewers and finishers keep their current model assignments unless the user says otherwise.
- Make "if it's good" operational: Haiku is the default, and a builder escalates to Sonnet (or higher) only when the task is demonstrably beyond Haiku, e.g. repeated failed attempts or failing proofs/tests on a Haiku run, or a task flagged as large, cross-cutting or high-risk. Record the escalation a…
- Preserve explicit overrides: a model the user or a task sets by hand for a builder wins over the default, and the default only applies when nothing is specified.
- Verify the change: add or update tests asserting that a builder with no override resolves to Haiku, that an override is honored, and that escalation triggers as defined; run the test suite and report the results.
- Update docs, README, config templates and changelog to state the new default and the escalation rule, and remove or correct any text that says builders run on Sonnet.
- Track the outcome: log the model used per builder run, and compare Haiku builders' pass/fail and retry rates against earlier Sonnet runs so the user can see whether the saving costs quality. Report that comparison and revert or adjust the default if quality drops noticeably.
- Apply the same cost-conscious principle going forward: when choosing a model for any new worker role, pick the cheapest tier that does the job reliably, and note the choice.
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
- 2026-11-22T03:10:53Z created
- 2026-11-26T01:49:36Z batched into T-6614
- 2026-11-30T14:39:44Z done in T-6614 (batch)
## Follow-ups captured
