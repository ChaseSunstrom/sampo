---
id: T-4434
type: FEATURE
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-12T04:16:13Z
updated: 2026-12-02T22:30:45Z
steer_method_rate: 0.218
batched_in: T-6592
---
# Stop running any tests, evals, benchmarks, smoke checks or verification passes against…
## Raw request
> stop testing fable, there's no need for it
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- Stop running any tests, evals, benchmarks, smoke checks or verification passes against Fable (the Fable model or target, e.g. `claude-fable-5-2`, and any other identifier that resolves to it). This holds for the rest of the work, not just the current task.
- Remove Fable from every place where it is exercised. That means test matrices, parametrized model lists, CI workflow jobs, fixtures and snapshots, eval or benchmark configs, scripts and Makefile targets, and cost or budget estimates. Edit these in the working tree, and search the repo for every spe…
- Don't add Fable back into new tests, new matrices or new verification plans. When proving work, use the remaining targets only, and don't substitute another expensive run just to fill the gap.
- Leave non-test uses of Fable alone (production config, defaults, application code, docs that describe the model) unless the user says otherwise. Only the testing of it is dropped.
- Update the docs and comments that describe test coverage, so they no longer claim Fable is tested.
- After the change, check it. A search for Fable identifiers should find no test, CI or eval references, and the remaining suite should still run and pass. Report any failure with its output, and say plainly if a step was skipped.
- If "fable" matches more than one thing in the project (a model, a package, a directory), say which one was found and removed rather than guessing silently.
- Don't delete files outright, push or merge the CI changes, or cancel jobs on an external service until the user approves. Prefer editing entries out over deleting whole files.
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
- 2026-11-12T04:16:13Z created
- 2026-11-26T01:49:21Z batched into T-6592
- 2026-12-02T22:30:45Z reported again on 2026-11-12T16:21:23Z (K-5F6D3C, said 2x: Do not run Fable tests) while open; the work goes on
## Follow-ups captured
