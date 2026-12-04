---
id: T-4826
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-16T19:12:41Z
updated: 2026-11-16T19:18:51Z
base: f51d797617d24370ea9022a07d53c4a721ce50e7
base_tree: 4118dbe40d437b9cdb6a351ddfed3bac7299d5f8
predict_minutes: 18
predict_attempts: 1
plan0_at: 2026-11-16T19:12:43Z
plan0_scope: []
verified: strong
unproven: [docs]
---
# fm-builder and fm-reproducer: pass the Bash tool's timeout parameter explicitly and wait for a call the harness moved to the background with tail --pid, never by ending the turn (T-4816 follow-up: the harness moves long calls to the background, which the rule forbade without saying what to do)
## Raw request
> fm-builder and fm-reproducer: pass the Bash tool's timeout parameter explicitly and wait for a call the harness moved to the background with tail --pid, never by ending the turn (T-4816 follow-up: the harness moves long calls to the background, which the rule forbade without saying what to do)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] the builder contract and the reproducer rules name the explicit timeout parameter and the tail --pid wait — verify with `python3 plugin/tests/run.py test_lanes -k foreground`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] Add the explicit timeout and tail --pid wait to both agent files and the test
## Resume here
## Docs impact
## Verification evidence
- `python3 plugin/tests/run.py test_lanes -k foreground` → ✗ exit 1 · Ran 1 tests in 3.5s (1 jobs, 8 at a time; slowest: BuilderContractOneSource 0s; cpu 3.1 s) / FAILED (1 classes: test_lanes.BuilderContractOneSource) (start tree + this task's tests) [ran] [tree 105c39efcf58] [world c30dcdb9a4] (2026-11-16T19:13:08Z)
- `python3 plugin/tests/run.py test_lanes -k foreground` → exit 0 · Ran 1 tests in 0.7s (1 jobs, 8 at a time; slowest: BuilderContractOneSource 0s; cpu 0.6 s) / OK [ran] [tree 105c39efcf58] [world c30dcdb9a4] (2026-11-16T19:13:08Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k BuilderContract` → exit 0 · Ran 2 tests in 0.9s (1 jobs, 8 at a time; slowest: BuilderContractOneSource 0s; cpu 0.6 s) / OK [ran] [tree 105c39efcf58] [world c30dcdb9a4] (2026-11-16T19:13:18Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k foreground` → exit 0 · reused: the same command passed on this tree and world at 2026-11-16T19:13:08Z [ran] [tree 105c39efcf58] [world c30dcdb9a4] (2026-11-16T19:13:27Z)
- (audit edge) `self: read both agent files' rule against the T-4820 builder's note that the harness moved its 180 s call to the background; the contract text in lane briefs is built from fm-builder.md (lanes.contract), and the test reads both the built contract and the reproducer file` → a call the harness backgrounds is now waited on with tail --pid in the foreground, so the rule against ending a turn on a running job is followable; the explicit timeout parameter keeps most runs from being moved at all [tree 105c39efcf58] (2026-11-16T19:13:27Z)
- (audit self) `self: read both agent files' rule against the T-4820 builder's note that the harness moved its 180 s call to the background; the contract text in lane briefs is built from fm-builder.md (lanes.contract), and the test reads both the built contract and the reproducer file` → no findings [tree 105c39efcf58] (2026-11-16T19:13:27Z)
## Log
- 2026-11-16T19:12:41Z created
- 2026-11-16T19:12:43Z focused
- 2026-11-16T19:12:43Z predicted from its closes: 18 min, 1 attempt(s)
- 2026-11-16T19:18:47Z done
- 2026-11-16T19:18:51Z committed 973bbdc0d (3 files)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4399 [FIX S, done, 3 steps] FIX: plugin/tests/run.py killed from outside (the shell's timeout, exit 143) prints… — lesson: a run ended from outside must say so and kee…
- T-2790 [FIX M, done, 2 steps] The Stop drive ignores a background Bash job or Monitor the main thread is waiting on (a… — lesson: Background work has three starts (run_i…
- T-1129 [FIX S, done, 1 steps] Builders report a 'python3 - <<EOF' heredoc hanging the shell tool until timeout (T-1047 a — lesson: Validate a new pre-run check by replay…
- decision 2026-11-13: T-4547: the 30-runs-without-a-prompt clause of its criterion is dropped; the fallback with a seen stamp now compares whole seconds and counts the se…
## Lessons
- a rule that forbids an action must say what to do when the harness forces the forbidden state
## Files touched
- plugin/tests/test_lanes.py
- plugin/agents/fm-builder.md
- plugin/agents/fm-reproducer.md
