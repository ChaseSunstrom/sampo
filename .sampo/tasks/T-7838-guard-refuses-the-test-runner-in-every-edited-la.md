---
id: T-7838
type: SECURITY
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-29T03:01:56Z
updated: 2026-11-29T03:09:15Z
asked: derived
base: 1ae5ee9fa44122a67d93157c084b70c147a81489
base_tree: 1a93bd215ca845a98aa9f8b577d60dc203b0637c
done_in: T-7801
---
# Guard refuses the test runner in every edited lane or builder worktree (fmguard._same_runner wants the whole plugin byte-identical, and any __pycache__ fails it), so builders can't run their tests
## Raw request
> Guard refuses the test runner in every edited lane or builder worktree (fmguard._same_runner wants the whole plugin byte-identical, and any __pycache__ fails it), so builders can't run their tests
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] python3 plugin/tests/run.py in a worktree of this repo with an edited module or test and a __pycache__ passes state_env_run, while an edited run.py, a symlinked run.py and a tree outside the repo still ask — verify with `python3 plugin/tests/run.py test_guard_sampo test_hooks`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] fmguard._same_runner judges only the runner file itself (plugin/tests/run.py byte-identical to the guard's own) for a worktree of the same repo; the main checkout already runs edited tests and modules, so the stricter worktree rule protected nothing it gives up; tests for edited module, pycache, edited run.py, symlinked run.py  <- CURRENT
2. [ ] the deny text names the evidence path (sampo task evidence ID --step N --run CMD) as the way forward when it does refuse
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-29T03:01:56Z created
- 2026-11-29T03:03:21Z set priority=urgent
- 2026-11-29T03:06:00Z lane: ~/.claude/foreman.lanes/T-7838 on foreman/T-7838
- 2026-11-29T03:09:13Z done in T-7801: duplicate: T-7801 (peer lane, accepted at 1f092fa4c2) replaces _same_runner with _plain_runner, which judges run.py's own text; that holds in 74 of 75 lanes where a run.py identity check would not (lane run.py files differ from the installed one)
- 2026-11-29T03:09:15Z lane removed: ~/.claude/foreman.lanes/T-7838
## Follow-ups captured
