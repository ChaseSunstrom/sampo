---
id: T-5515
type: FEATURE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-22T01:51:27Z
updated: 2026-11-30T14:39:44Z
steer_method_rate: 0.218
done_in: T-6614
---
# Before an agent turn is spent on work a deterministic tool can do, automate it:…
## Raw request
> and more stuff should be automated to help with cost and speed, so agents don't need to do things, as much as possible, and prevent turns, etc. etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- Before an agent turn is spent on work a deterministic tool can do, automate it: formatting, linting, type-checking, test runs, builds, codegen, dependency and lockfile syncs, file moves and renames, search-and-replace, version bumps, changelog and doc regeneration, and status or log collection. Use…
- Run the automation yourself and do not hand it back as advice. When you spot a repeated manual step, write the script or hook in the same session, commit it to the repo's own tooling directory, and use it from then on.
- Make each automation a single command. It should run the full check (format, lint, types, tests, docs) in one call, return a short pass/fail summary with only the failing output, and exit nonzero on failure, so agents do not spend turns on exploratory commands or on re-reading large output.
- Cut turns and tokens. Batch independent tool calls in parallel. Have scripts pre-gather the context an agent would otherwise fetch piecemeal (changed files, failing tests, diff stats). Trim output to what is actionable. Cache or skip work that has not changed, such as incremental builds and test se…
- Use the cheapest tool that is adequate. Prefer a script over an agent, a smaller model over a larger one for mechanical or routine steps, and the dedicated file/search tools over shell pipelines. Reserve full-capability agents for judgment, design, and debugging that tooling cannot settle.
- Move recurring verification into hooks or CI (pre-commit, post-edit, pre-push), so a failure is caught automatically and mechanical fixes (autoformat, import sorting, autofix lint) apply without an agent turn.
- Make automations deterministic and idempotent, so repeat runs are safe and cheap. They must not need interactive input, and they should fail fast with a clear, one-line reason.
- Cover every surface the work touches, not just the case at hand: source, tests, docs, configs, generated files, and the build and CI definitions. Keep the automation current when those change, and delete scripts that become dead.
- Measure the effect. Record the cost and speed baseline (turns, tokens, wall time) where it is practical, compare it after adding automation, and report the saving or the lack of one. Do not claim a saving you did not check.
- Test each new automation by running it on a passing and a failing case before relying on it. Document how to invoke it in the repo's existing docs (README, CLAUDE.md, or Makefile help) so later sessions find and use it instead of re-deriving the steps.
- Keep outward-facing, destructive, or irreversible actions behind the user's explicit grant. Automation may prepare these (build a release, draft a PR, stage a deploy), but it must not push, publish, deploy, delete, force-overwrite, or spend money beyond the budget unless the user has authorized tha…
- When automating would cost more than it saves (a one-off task, or a step that needs judgment), do the work directly and say so briefly instead of building tooling.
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
- 2026-11-22T01:51:27Z created
- 2026-11-26T01:49:36Z batched into T-6614
- 2026-11-30T14:39:44Z done in T-6614 (batch)
## Follow-ups captured
