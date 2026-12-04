---
id: T-4423
type: FEATURE
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-12T01:05:33Z
updated: 2026-11-26T01:49:25Z
steer_method_rate: 0.218
batched_in: T-6599
---
# Treat "check out an old Sampo version and have the local model add a feature fully…
## Raw request
> I think a really good way of testing the local models abilities is by checking out old versions of sampo and adding features and whatever completely autonomously
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- Treat "check out an old Sampo version and have the local model add a feature fully autonomously" as a standing eval of local-model capability. When asked to evaluate, compare or qualify a local model, or when a model or harness change needs checking, run this eval instead of relying on toy prompts …
- Run each trial in its own fresh git worktree or clone of a historical Sampo commit or tag, in an empty directory. Never touch the user's main checkout, branches, stashes or remotes.
- Draw tasks from Sampo's real history, such as a feature, fix or refactor that landed after the checked-out commit, so the true diff and tests give ground truth. Also include a few hand-written feature specs. Cover a spread of ages and difficulty (small, medium, cross-cutting) and record the commit …
- Drive the local model through Sampo's normal plan, prove and finish loop with no human help: no hints, no mid-run edits, no retries by hand. If an intervention is unavoidable, log it and mark the run as not autonomous.
- Pin and record everything needed to reproduce a run: model name, quantization and runtime, sampling settings, Sampo harness commit, starting commit, task text, time, token and step limits, and seed where possible. Repeat each task several times to measure variance, and use identical conditions when…
- Score each run with concrete, checkable measures:
- builds and lints cleanly;
- the pre-existing test suite still passes (regressions);
- the new feature's tests pass, including held-out tests the model never saw;
- behavior is verified by actually running the feature;
- the diff is compared to the historical implementation for scope and quality;
- the run's outcome is recorded as finished, gave up, looped or timed out;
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
- 2026-11-12T01:05:33Z created
- 2026-11-26T01:49:25Z batched into T-6599
## Follow-ups captured
