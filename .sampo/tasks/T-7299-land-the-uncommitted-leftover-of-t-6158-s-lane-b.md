---
id: T-7299
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/bus.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanes.py, plugin/agents/fm-builder.md, plugin/tests/run.py]
depends_on: []
source: discovered
created: 2026-11-27T10:31:47Z
updated: 2026-11-29T23:24:55Z
asked: derived
planned_by: run-plan
plan_verify: [python3 -I -m pytest -q plugin/tests/test_lanes.py plugin/tests/test_hooks.py, python3 -I plugin/tests/run.py]
batched_in: T-8268
---
# Land the uncommitted leftover of T-6158's lane: bus.py, hooks.py, lanes.py, fm-builder.md hunks (patch saved)
## Raw request
> Land the uncommitted leftover of T-6158's lane: bus.py, hooks.py, lanes.py, fm-builder.md hunks (patch saved)
## Interpretation
Reading 1: keep the leftover T-6158 hunks in bus.py, hooks.py, lanes.py and fm-builder.md that trunk lacks, test-first, and drop the rest with a logged reason. Reading 2: discard the whole patch and remove the old lane at once; ruled out because the task asks to land what still applies. Reading 1 holds: the criterion accepts either committed hunks or logged drops, so each hunk gets one of the two.
## Assumptions (confidence)
## Acceptance criteria
- [ ] the leftover hunks that still apply are committed with tests green, or each dropped with a reason in the log — verify with `python3 plugin/tests/run.py test_lanes`
## Non-goals
## Approach (options → choice → why)
1. use what exists: run git apply --check on each hunk of the saved patch against trunk, keep the ones that apply, and add tests under test_lanes; fails if: a hunk conflicts with trunk, so that hunk is dropped and logged or rewritten by hand. 2. do less: drop the whole patch with one logged reason; likely outcome: the lane's fixes are lost without review. 3. cherry-pick the old lane's branch; fails if: it carries unrelated commits. Choice 1 (75%): hunk-level apply keeps only what trunk lacks. Before removing .claude/worktrees/agent-a76b40cf13e605892, check its status for changes beyond the patch and confirm with the user if any exist, since removal cannot be undone.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] read ~/.cache/claude-ops/patches/T-6158-leftover.patch against trunk; keep the hunks trunk lacks, test-first; then remove the old lane .claude/worktrees/agent-a76b40cf13e605892  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-27T10:31:47Z created
- 2026-11-27T14:23:23Z planning pass: wrote interpretation, approach from one model call
- 2026-11-27T14:23:35Z planning pass: scope plugin/lib/sampo/bus.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanes.py, plugin/agents/fm-builder.md, plugin/tests/run.py
- 2026-11-29T23:24:55Z batched into T-8268
## Follow-ups captured
