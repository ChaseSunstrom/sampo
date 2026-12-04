---
id: T-6644
type: FIX
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/lanes.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/serve.py, plugin/tests/test_hooks.py, plugin/tests/test_serve.py]
depends_on: [T-6155]
source: discovered
created: 2026-11-26T01:50:00Z
updated: 2026-12-01T04:26:44Z
asked: derived
batch: [T-3392, T-3944, T-5427, T-6078, T-6172, T-6348, T-6556]
inferred_deps: [T-3811]
inferred_why: T-3811: named in its request
---
# Batch: lanes.py:~874 calls next_id with the ne…; Sampo task evidence --run with parenthe…; Quiet sessions (hooks _quiet…
## Raw request
> T-3392: FIX: lanes.py:~874 calls next_id with the network on inside the lane race loop, which may run under a lock a hook holds; pass net=False there once T-3329 lands (T-3329 builder)
> T-3944: sampo task evidence --run with parentheses or other shell syntax in the command string records a ✗ entry (exit 2, shell syntax error) that stays on the task log (T-3811's builder, 2026-11-08); quote the string for the shell or reject unrunnable syntax before running, and let a re-recorded ✓ supersede it
> T-5427: Quiet sessions (hooks _quiet early return) never get the PreToolUse saved or skipped-save note, so a quiet session isn't told a snapshot wasn't made
> T-6078: task_finish's cl_missing PolicyError (a lane close needs its CHANGELOG line) logs no gate event, so sampo gates --evidence never sees that gate
> T-6172: The SessionStart hook tells a builder session to run sampo task finish, which builders never do (they return a commit; the land closes)
> T-6348: Red-first follow-ups after T-6155's rounds: (1) the red run's scratch cap measures only the log folder, not the tree the jailed writer fills (callcards.py ~751/763); (2) a task re-planned with new criteria never gets red tests again because briefed() sees any old lane_redfirst event (redfirst.py ~494/567); (3) gate() switches a class off only after RED_MIN red-first lanes, so a class with fewer never turns off on a falling first-pass rate (redfirst.py ~746)
> T-6556: sampo run worker on a task with stale builder meta cannot finish it: finished work stays active and unmerged
## Interpretation
Reading 1: do T-3392, T-3944, T-5427, T-6078, T-6172, T-6348, T-6556 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6644. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-3392 next_id runs with the network off inside the lane race loop — verify with `python3 plugin/tests/run.py test_lanes -k NetOff`
- [ ] T-3944 shell syntax in task evidence is refused without a log entry — verify with `python3 plugin/tests/run.py test_evidence_lane -k ShellSyntax`
- [ ] T-5427 a quiet session is told the PreToolUse snapshot note — verify with `python3 plugin/tests/run.py test_hooks -k QuietSave`
- [ ] T-6078 the cl_missing refusal logs a gate event — verify with `python3 plugin/tests/run.py test_close_gates -k Changelog`
- [ ] T-6172 a lane builder session gets no close verb in SessionStart — verify with `python3 plugin/tests/run.py test_hooks -k BuilderNoClose`
- [ ] T-6348 the red-first follow-ups hold — verify with `python3 plugin/tests/run.py test_lanes -k RedFirstFollowups`
- [ ] T-6556 a stale builder meta does not block a worker — verify with `python3 plugin/tests/run.py test_serve -k StaleMeta`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: one fix per member, each test-first in the module that already covers its code: test_lanes for T-3392 and T-6348, test_evidence_lane for T-3944, test_close_gates for T-6078, test_hooks for T-5427 and T-6172, test_serve for T-6556. Likely outcome: seven small, separate fixes in plugin/lib/sampo, each with one new class. 2) One shared change for all seven: a single gate module that every verb and hook passes through. Fails if: seven unrelated behaviours change at once and a regression in one hides the others. 3) Do less: split the batch into seven tasks, one per member. Fails if: seven lanes and seven land trains cost more than the fixes, and the shared hooks.py edits still collide. Choice 1 (75%): the fixes touch different functions, so one batch with one gate run is cheapest, and each member keeps its own class.
## Risks and rollback
hooks.py and serve.py run on every tool call and every worker start: a wrong early return there breaks all sessions, so the hook classes run first. T-6172 removes close verbs from builder sessions only; a lead session must keep them. T-3392 moves a call out of a lock path. Rollback: revert the batch's merge commit.
## Execution prompt
## Steps
1. [ ] Write the failing class for each member first, in its module, and run only that class with -k  <- CURRENT
2. [ ] Fix each member in its owning file (lanes.py, cli.py, hooks.py, serve.py), one member per commit
3. [ ] Run the seven criterion commands once together
4. [ ] Check the test_hooks classes that cover every hook still pass before close
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:50:00Z created
- 2026-12-01T03:31:01Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/serve.py', 'plugin/tests/test_hooks.py', 'plugin/tests/test_serve.py']
## Follow-ups captured
- [ ] FIX: DurableWrites.test_hook_caches_are_written_without_fsync: KeyError 'held' at test_hooks.py:7928 in the full test_hooks run (723 tests), passes alone and with the new hook classes; an earlier test leaves state it reads. Base status unverifi… (f-6ba7c2ec discovered) — whole text: audits/T-6644.finding-6ba7c2ec.md
