---
id: T-4061
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/miss.py, plugin/lib/sampo/hooks.py, plugin/tests/test_tool_loop.py, CHANGELOG.md]
depends_on: []
source: discovered
created: 2026-11-09T09:39:40Z
updated: 2026-11-11T08:56:34Z
base: a50395d5f14bffb0adf1a6c6e45fc8532e762daf
base_tree: 07c5735bbe236877f00fa57aa0a94cf5df066355
predict_minutes: 22
predict_attempts: 1
plan0_at: 2026-11-09T09:40:33Z
plan0_scope: [plugin/lib/sampo/miss.py, plugin/lib/sampo/hooks.py, plugin/tests/test_tool_loop.py, CHANGELOG.md]
verified: strong
---
# FIX: running a test module the wrong way (python3 -m unittest plugin.tests.test_x from…
## Raw request
> FIX: running a test module the wrong way (python3 -m unittest plugin.tests.test_x from the root) fails with No module named 'helpers' (or test_guard, fmguard, sampo), and the hook logs it as a capability miss that blocks the task's close until that exact command passes; 16 of the ledger's 18 misses are this repo's own modules (T-3387 and T-3671 left for a hand close by it). A module that is a file of the project is a wrong runner, not a missing capability
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a No module named error for a module that is a tracked file of the project (plugin/tests/helpers.py, plugin/lib/sampo/) is not logged as a capability miss, and one already logged no longer blocks the task's close — verify with `python3 plugin/tests/run.py test_miss`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] red: test_miss: an own-module miss neither logs nor blocks
2. [x] fix: miss.own_module (git ls-files NAME.py or NAME/__init__.py) read by open_misses and hooks._capability_miss
## Resume here
## Docs impact
none: the miss rule's docstrings say it
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_tool_loop` → exit 0 · Ran 20 tests in 64.4s (20 jobs, 16 at a time; slowest: MissLoop.test_an_fm_run_closes_it_but_a_red_as_expected_or_typed_run_does_not 8s, MissLoop.test_a_queued_grant_closes_it_only_with_a_green_run_of [ran] [tree 78c4525375e6] [world 3c28630d6b] (2026-11-09T09:45:35Z)
- (step 2) `python3 plugin/tests/run.py test_tool_loop` → exit 0 · Ran 0 tests in 1.6s (0 jobs, 16 at a time; slowest: ; cpu 1.3 s); 20 more green in the cache / OK [ran] [tree 78c4525375e6] [world 3c28630d6b] (2026-11-09T09:45:37Z)
- (ac 1) `python3 plugin/tests/run.py test_tool_loop` → exit 0 · Ran 20 tests in 22.7s (20 jobs, 16 at a time; slowest: MissLoop.test_an_fm_run_closes_it_but_a_red_as_expected_or_typed_run_does_not 5s, MissLoop.test_a_queued_grant_closes_it_only_with_a_green_run_of [ran] [tree 78c4525375e6] [world 3c28630d6b] (2026-11-09T09:46:00Z)
- `python3 plugin/tests/run.py test_tool_loop` → ✗ exit 1 · Ran 20 tests in 43.1s (1 jobs, 16 at a time; slowest: MissLoop 35s; cpu 12.8 s) / FAILED (1 classes: test_tool_loop.MissLoop) (start tree + this task's tests) [ran] [tree 78c4525375e6] [world 3c28630d6b] (2026-11-09T09:46:45Z)
- `python3 plugin/tests/run.py test_tool_loop` → exit 0 · Ran 0 tests in 0.9s (0 jobs, 16 at a time; slowest: ; cpu 0.7 s); 20 more green in the cache / OK [ran] [tree 78c4525375e6] [world 3c28630d6b] (2026-11-09T09:46:45Z)
- (ac 1) `python3 plugin/tests/run.py test_miss` → exit 0 · Ran 31 tests in 9.0s (6 jobs, 16 at a time; slowest: Why 4s, Long 1s, Mission 0s; cpu 9.3 s); 84 more green in the cache / OK [ran] [tree 78c4525375e6] [world 3c28630d6b] (2026-11-09T09:46:57Z)
- (audit edge) `self: read the diff: miss.own_module asks git whether NAME.py or NAME/__init__.py is tracked (the index, or a given commit or tree); the PostToolUseFailure hook skips logging a module miss for a tracked module, and open_misses skips a logged module miss whose module was tracked at the task's start (task_base), so a stub committed after the miss resolves nothing; commands and node modules are untouched` → a dotted or odd name (pkg.sub, a-b) is never own (the regex), so a missing submodule still logs; a module outside git (no repo) is never own; a task with no base keeps its module misses; an untracked file of that name resolves nothing (the existing test_no_file_resolves_a_miss_however_it_is_named still passes) [tree 78c4525375e6] (2026-11-09T09:46:57Z)
- (audit adversary) `self: read the diff: miss.own_module asks git whether NAME.py or NAME/__init__.py is tracked (the index, or a given commit or tree); the PostToolUseFailure hook skips logging a module miss for a tracked module, and open_misses skips a logged module miss whose module was tracked at the task's start (task_base), so a stub committed after the miss resolves nothing; commands and node modules are untouched` → the only way to clear a logged miss this way is a file that was tracked at the task's start, which the task can't add after the fact; the name reaches git only as a pathspec-free ls-files/ls-tree read and is matched in Python, never passed to a shell; git's own timeout bounds the call [tree 78c4525375e6] (2026-11-09T09:46:57Z)
- (audit self) `self: read the diff: miss.own_module asks git whether NAME.py or NAME/__init__.py is tracked (the index, or a given commit or tree); the PostToolUseFailure hook skips logging a module miss for a tracked module, and open_misses skips a logged module miss whose module was tracked at the task's start (task_base), so a stub committed after the miss resolves nothing; commands and node modules are untouched` → no findings [tree 78c4525375e6] (2026-11-09T09:46:57Z)
## Log
- 2026-11-09T09:39:40Z created
- 2026-11-09T09:39:52Z planned: it has criteria and steps
- 2026-11-09T09:40:18Z set status=planned, scope=['plugin/lib/sampo/miss.py', 'plugin/lib/sampo/hooks.py', 'plugin/tests/test_tool_loop.py', 'CHANGELOG.md']
- 2026-11-09T09:40:19Z lane: ~/.claude/foreman.lanes/T-4061 on foreman/T-4061
- 2026-11-09T09:40:33Z focused
- 2026-11-09T09:40:33Z predicted from its closes: 22 min, 1 attempt(s)
- 2026-11-09T09:54:44Z done
- 2026-11-09T09:54:50Z committed 9b5c25c70 (1 file)
- 2026-11-11T08:56:34Z lane removed: ~/.claude/foreman.lanes/T-4061
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- research T-2369-review: Verdict: changes needed.** The core loop works: log the miss, lead in `fm next`, refuse finish and done, resolve by run evidence. But the module-…
- research T-0978-small-models: Measured, not guessed. Sources: two recorded Sonnet demo sessions (T-0979; T-0983/T-0984 were written by them), one [stale: plugin/tests/ru…
- T-2104 [FEATURE M, done, 5 steps] fm genesis drift/sweep — gen-0 MUST/NEVER drift check with a cold read, the §7 sweep in… — lesson: Never write a literal triple backtic…
- decision 2026-11-01: [revisited: free first pass] [cites: user steer 2026-10-30 (fourth): standing rule for #1 detection] [check: python3 plugin/tests/run.py test_find] …
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx, plugin/tests/test_breaker.py, plugin/tests/test_hooks.py
## Close fields
CHANGELOG: a 'No module named X' for a module the project already tracks (a test run the wrong way, as python3 -m unittest plugin.tests.test_x from the root) is no longer a capability miss that blocks the task's close until that exact command passes (T-4061)
TITLE: the project's own modules are never a missing capability (T-4061)
LESSON: a detector keyed on an error's text must ask whether the named thing exists before calling it missing
NUMBERS: 16 of the ledger's 18 capability misses named this repo's own modules (helpers 8, sampo 2, fmguard 2, test_guard, test_code_tui, fmmoonshot); two closes (T-3387, T-3671) left for a hand close by them
DOCS: none: the miss rule's docstrings say it
## Measurements
16 of the ledger's 18 capability misses named this repo's own modules (helpers 8, sampo 2, fmguard 2, test_guard, test_code_tui, fmmoonshot); two closes (T-3387, T-3671) left for a hand close by them
## Lessons
- a detector keyed on an error's text must ask whether the named thing exists before calling it missing
## Files touched
- plugin/lib/sampo/hooks.py
- plugin/lib/sampo/miss.py
- plugin/tests/test_tool_loop.py
