---
id: T-4021
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-09T01:47:14Z
updated: 2026-11-09T04:51:12Z
base: 980336296966bf312809873c05726cbf6c800dbe
verified: strong
base_tree: e133b6f89949ef844e47a8ef4d118929c846a57e
lane_stop: merged 2026-11-09T04:48:14Z
lane_verified: 1baace398d5c96330b93c74f644b5aa4d58bb650
---
# In the re-recorded demo the SAMPO panel counted a refused sampo task finish as ok: find…
## Raw request
> In the re-recorded demo the SAMPO panel counted a refused sampo task finish as ok: find which finish refusal exits 0 (the missing --audit one exits 1) and make every refusal exit non-zero
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a sampo command whose output is a refusal counts as failed in the SAMPO panel even when a pipe hides its exit — verify with `python3 plugin/tests/run.py test_hooks`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] failing test, then post_tool_use marks a sampo command's refusal output not ok
## Resume here
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_hooks.PostToolUse.test_a_piped_sampo_refusal_is_not_an_ok_command` → ✗ exit 1 · Ran 1 tests in 2.5s (1 jobs, 16 at a time; slowest: PostToolUse 0s; cpu 2.2 s) / FAILED (1 classes: test_hooks.PostToolUse) [ran] [tree 0be786e23238] [world 3c28630d6b] (2026-11-09T03:13:54Z)
- (step 1) `python3 plugin/tests/run.py test_hooks test_board test_ui test_anergy` → exit 0 · Ran 416 tests in 114.1s (193 jobs, 16 at a time; slowest: UiView 13s, NoTaskGateMulti 10s, Approvals 10s; cpu 178.8 s); 39 more green in the cache / OK [ran] [tree 57c5d26b026f] [world 3c28630d6b] (2026-11-09T03:16:14Z)
- `python3 plugin/tests/run.py test_hooks.PostToolUse.test_a_piped_sampo_refusal_is_not_an_ok_command` → ✗ exit 1 · Ran 1 tests in 31.2s (1 jobs, 16 at a time; slowest: PostToolUse 0s; cpu 3.8 s) / FAILED (1 classes: test_hooks.PostToolUse) (start tree + this task's tests) [ran] [tree 57c5d26b026f] [world 3c28630d6b] (2026-11-09T03:16:54Z)
- `python3 plugin/tests/run.py test_hooks.PostToolUse.test_a_piped_sampo_refusal_is_not_an_ok_command` → exit 0 · Ran 0 tests in 1.3s (0 jobs, 16 at a time; slowest: ; cpu 1.1 s); 7 more green in the cache / OK [ran] [tree 57c5d26b026f] [world 3c28630d6b] (2026-11-09T03:16:54Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks` → exit 0 · Ran 4 tests in 62.7s (4 jobs, 16 at a time; slowest: PromptLock 1s, ReviewNits 0s, Checks 0s; cpu 4.7 s); 315 more green in the cache / OK [ran] [tree 57c5d26b026f] [world 3c28630d6b] (2026-11-09T03:18:07Z)
- (audit edge) `self: read the diff: a regex on the command's first line picks sampo/fm runs, a second on stdout+stderr (first 20 kB) finds a refusal line; only rec ok flips, kind stays tool so the fixes and evidence paths that read kind are unchanged; the commands panel is the only reader of a tool event's ok (grep)` → a sampo warning line stays ok; a grep that prints a refusal line is not a sampo run; output past 20 kB is not scanned (refusals print first); both the sampo: and old fm: prefixes count [tree 57c5d26b026f] (2026-11-09T03:18:07Z)
- (audit adversary) `self: read the diff: a regex on the command's first line picks sampo/fm runs, a second on stdout+stderr (first 20 kB) finds a refusal line; only rec ok flips, kind stays tool so the fixes and evidence paths that read kind are unchanged; the commands panel is the only reader of a tool event's ok (grep)` → a command can only make its own panel row read failed; no exec, path or permission change [tree 57c5d26b026f] (2026-11-09T03:18:07Z)
- (audit self) `self: read the diff: a regex on the command's first line picks sampo/fm runs, a second on stdout+stderr (first 20 kB) finds a refusal line; only rec ok flips, kind stays tool so the fixes and evidence paths that read kind are unchanged; the commands panel is the only reader of a tool event's ok (grep)` → no findings [tree 57c5d26b026f] (2026-11-09T03:18:07Z)
## Log
- 2026-11-09T01:47:14Z created
- 2026-11-09T03:13:41Z lane: ~/.claude/foreman.lanes/T-4021 on foreman/T-4021
- 2026-11-09T03:13:51Z planned: it has criteria and steps
- 2026-11-09T03:13:54Z start point recorded late (no focus had kept one): its diff starts at afbe9be
- 2026-11-09T03:24:39Z done
- 2026-11-09T03:24:42Z committed 95f61acdc (3 files)
- 2026-11-09T04:48:14Z merged foreman/T-4021 in merge train
- 2026-11-09T04:48:16Z lane removed: ~/.claude/foreman.lanes/T-4021
- 2026-11-09T04:51:12Z verified: the full suite is green on ce048ca6f, which contains 1baace398
## Follow-ups captured
## Close fields
CHANGELOG: the SAMPO panel counts a sampo command as failed when its output is a refusal, even when a pipe such as | tail hid the exit code (T-4021).
## Lessons
- an exit code read through a pipe is the pipe's: a verdict on a tool run also reads what the tool printed
## Plan gaps
- failed first: step 1 failing test, then post_tool_use marks a sampo command's refusal output not ok
## Files touched
- plugin/lib/sampo/hooks.py
- plugin/tests/test_hooks.py
