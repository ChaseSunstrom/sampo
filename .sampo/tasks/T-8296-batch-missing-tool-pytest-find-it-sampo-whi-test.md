---
id: T-8296
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/tests/test_guard_script_scale.py, plugin/lib/sampo/find.py, plugin/tests/test_find.py, plugin/lib/sampo/hooks.py, plugin/tests/test_hooks.py]
depends_on: []
source: self
created: 2026-11-29T23:25:26Z
updated: 2026-12-04T00:23:30Z
asked: derived
batch: [T-5917, T-8162]
inferred_deps: [T-7796]
inferred_why: T-7796: named in its request
planned_by: run-plan
plan_verify: [python3 plugin/tests/run.py test_draft_verify]
lane_branch: foreman/T-8296
base: 908979dc4053452603a4148857e4c503b3f830df
base_tree: 63e26186246df5ff246401aae9dd0fe7540c606b
lane_born: 2026-12-02T19:37:19Z
predict_minutes: 38
predict_attempts: 1
plan0_at: 2026-12-02T19:37:26Z
plan0_scope: [plugin/tests/test_guard_script_scale.py, plugin/lib/sampo/find.py, plugin/tests/test_find.py]
builder_model: haiku
paused_tree: e5a559aa9811ea03dd5d4b879e8adf6fbc2d6917
run_kept: ~/.claude/foreman.lanes/T-8296
pilot_for: tip:f0cda5d6a78631a86602d73d9676f2f4ac98bedd
review_tree: b5a6c2181519
deferred_to: T-10436
deferred_tree: b5a6c2181519
reviewed_tip: 0aa2b08bded235b9b76baea85236028a5b1b0467
ptier: risky
ptier_why: sensitive: plugin/tests/test_guard_script_scale.py; hook, guard, schema or migration path: plugin/tests/test_guard_script_scale.py
accepted_tip: 0aa2b08bded235b9b76baea85236028a5b1b0467
accepted_at: 1796315336.0
pilot_outcome: accepted
pilot_reason: 
pilot_done_for: tip:f0cda5d6a78631a86602d73d9676f2f4ac98bedd
pilot_done_tip: f0cda5d6a78631a86602d73d9676f2f4ac98bedd
pilot_done_at: 2026-12-03T16:28:56Z
---
# Batch: Missing tool pytest: find it (sampo whi…; Test name: test_guard_script_scale best…
## Raw request
> T-5917: Missing tool pytest: find it (sampo which pytest) or build it (script + test)
> capability-miss: pytest
> T-8162: Test name: test_guard_script_scale best-of-3 test name is misleading (T-7796)
## Interpretation
Two members. T-8162: rename the long-script read test to say it reads in time within up to five tries; done on the kept branch foreman/T-8296 (plugin/tests/test_guard_script_scale.py), not yet on trunk. T-5917: the first plan was wrong about the source of the 'capability-miss: pytest' capture. find.py has no pytest rung (TOOLS runs only ruff, go vet, gosec) and _tool_env already keeps absolute PATH entries outside the tree. The capture comes from hooks.py _capability_miss when 'python3 -m pytest' fails with 'No module named pytest' although a pytest executable is installed on the caller's PATH: a wrong-interpreter miss, no capability is missing. T-5917 moves to hooks.py with tests in plugin/tests/test_hooks.py class CapabilityMiss; find.py and test_find.py stay as on trunk (the two ruff tests the first builder added to test_find.py are removed).
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-5917: a 'No module named pytest' failure while a pytest executable is on PATH files no capability_miss event and no capture, and the note says to run pytest directly — verify with `python3 plugin/tests/run.py -k pytest_on_path test_hooks`
- [ ] T-5917: a module miss with no such executable on PATH is still logged and a second session still captures it (positive control) — verify with `python3 plugin/tests/run.py -k module_miss_with_no_executable test_hooks`
- [ ] T-8162: the long-script read test is named for reading in time within up to five tries, and still runs — verify with `python3 plugin/tests/run.py -k in_up_to_five_tries test_guard_script_scale`
## Non-goals
## Approach (options → choice → why)
Option 1 use what exists: in _capability_miss, when the miss is a module miss (regex group 3) and shutil.which(name) finds an executable on the hook's PATH, log no capability_miss event, file no capture, and return a one-line note to run the tool directly; fails if the hook's PATH differs from the caller's, which only under-reports a miss; likely green, local to one function. Option 2 add pytest to the find.py TOOLS ladder; fails because it runs the tree's own tests under the trusted-tree rung (a design and security decision) and does not touch the real source. Option 3 drop T-5917 and keep only the rename; fails because the wrong-interpreter capture keeps filing a bogus FEATURE task. Choice 1 (80%)
## Risks and rollback
The T-5917 test must not depend on the real user bin directory: it puts a fake pytest executable in a temp directory outside the tree on PATH. The positive control (no pytest on PATH) keeps the capture working for a truly missing module. The T-8162 rename already sits on the lane branch; the old name must have no reference left in plugin or docs. The fix only suppresses a miss for a tool that is installed, so the worst case is an under-reported miss.
## Execution prompt
## Steps
1. [ ] Test-first: in plugin/tests/test_hooks.py class CapabilityMiss add test_a_module_miss_with_a_pytest_on_path_is_no_miss (a temp directory outside the tree with an executable named pytest first on PATH via mock.patch.dict(os.environ); self.miss("ModuleNotFoundError: No module named 'pytest'") in two sessions; assert no capability_miss event, no 'Missing tool' task, and a note naming running pytest directly) and test_a_module_miss_with_no_executable_is_still_filed (a PATH holding no pytest; the event is logged and the second session captures one task). Run both -k lines: the first red on trunk code, the control green.  <- CURRENT
2. [ ] Fix in plugin/lib/sampo/hooks.py _capability_miss: after the own_module check, if m is not None and m.lastindex == 3 and shutil.which(name) returns a path, return a short note (the tool is installed at that directory; run it directly, not as python3 -m NAME) before the ledger event and the capture. Other kinds unchanged. Re-run both -k lines.
3. [x] T-8162: grep the repo (plugin, docs) for test_a_long_script_is_read_inside_the_hard_budget and record every hit; then rename it in plugin/tests/test_guard_script_scale.py line 97 to test_a_long_script_reads_in_time_in_up_to_five_tries and fix its docstring to say up to five tries and the minimum read. Run the step's -k line and test_guard_script_scale once.
4. [ ] Cleanup: in plugin/tests/test_find.py remove the two tests the first builder left (test_pytest_on_caller_path_runs_from_the_callers_path and test_capability_miss_still_filed_when_the_tool_is_absent: they test ruff, not this task) so test_find.py and find.py match trunk; confirm with git diff foreman/build -- plugin/lib/sampo/find.py plugin/tests/test_find.py showing nothing.
5. [ ] Run python3 plugin/tests/run.py test_hooks.CapabilityMiss, python3 plugin/tests/run.py test_find, python3 plugin/tests/run.py -k in_up_to_five_tries test_guard_script_scale, then grep -rn test_a_long_script_is_read_inside_the_hard_budget plugin docs and confirm no hit.
## Resume here
## Docs impact
## Verification evidence
- (step 3) `python3 plugin/tests/run.py -k in_up_to_five_tries test_guard_script_scale` → exit 0 · Ran 1 tests in 27.3s (1 jobs, 14 at a time; slowest: ScriptScale 6s; cpu 8.1 s) / OK [ran] [tree e5a559aa9811] [world c30dcdb9a4] (2026-12-02T19:41:03Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree e819476ba317] (2026-12-03T16:21:13Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree e819476ba317] (2026-12-03T16:21:15Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree e819476ba317] (2026-12-03T16:21:18Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree e819476ba317] (2026-12-03T16:21:20Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree b5a6c2181519] (2026-12-03T16:28:13Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree b5a6c2181519] (2026-12-03T16:28:14Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree b5a6c2181519] (2026-12-03T16:28:15Z)
- (audit intent) `fm audit run (findings deferred to T-10436)` → ok [tree b5a6c2181519] (2026-12-03T16:28:15Z)
- (audit maintainer) `fm audit run (findings deferred to T-10436)` → ok [tree b5a6c2181519] (2026-12-03T16:28:17Z)
## Log
- 2026-11-29T23:25:26Z created
- 2026-12-01T03:39:35Z planning pass: wrote approach, criteria from one model call
- 2026-12-01T03:40:33Z planning pass: scope plugin/tests/test_guard_script_scale.py, pytest.ini
- 2026-12-01T03:50:02Z set scope=['plugin/tests/test_guard_script_scale.py', 'plugin/lib/sampo/find.py', 'plugin/tests/test_find.py']
- 2026-12-02T19:37:19Z lane: ~/.claude/foreman.lanes/T-8296 on foreman/T-8296
- 2026-12-02T19:37:26Z focused
- 2026-12-02T19:37:26Z predicted from its closes: 38 min, 1 attempt(s)
- 2026-12-02T19:38:12Z focused
- 2026-12-02T19:43:17Z blocked: T-8162 done (rename + docstring; -k in_up_to_five_tries and the full test_guard_script_scale module green, evidence step 3). T-5917 not built: its premise does not match the code. find.py's tool rung runs only ruff, go vet and gosec (TOOLS, find.py:886), so no pytest rung exists for a test to exercise, and _tool_env already keeps ~/.local/bin (absolute, outside the tree). The 'capability-miss: pytest' capture comes from the caller hook (hooks.py:8469) on a 'python3 -m pytest' module miss, a per-interpreter environment issue. Making pytest a ladder tool would run the tree's own tests under the trusted-tree rung: needs your decision (decision recorded, T-8296).
- 2026-12-03T17:09:59Z unblocked
- 2026-12-03T17:10:48Z criterion 1 verify: `python3 plugin/tests/run.py -k pytest_on_caller_path test_find` → `python3 plugin/tests/run.py -k pytest_on_path test_hooks`
- 2026-12-03T17:10:48Z criterion 1 text: T-5917: a pytest found on the caller's PATH outside the tree runs and files no capability-miss capture → T-5917: a 'No module named pytest' failure while a pytest executable is on PATH files no capability_miss event and no capture, and the note says to run pytest directly
- 2026-12-03T17:10:52Z criterion 2 verify: `python3 plugin/tests/run.py -k capability_miss_still_filed test_find` → `python3 plugin/tests/run.py -k module_miss_with_no_executable test_hooks`
- 2026-12-03T17:10:52Z criterion 2 text: T-5917: a tool on no PATH at all still files its capability-miss capture → T-5917: a module miss with no such executable on PATH is still logged and a second session still captures it (positive control)
- 2026-12-03T17:10:57Z step 1 text: T-5917 (red first): in plugin/tests/test_find.py add pytest_on_caller_path (a temp directory outside the tree holds a fake pytest on the caller's PATH; the tool rung must run it and file no capability-miss) and capability_miss_still_filed (no PATH holds pytest; the capture is still filed). Run both -k lines and confirm pytest_on_caller_path is red on trunk. → Test-first: in plugin/tests/test_hooks.py class CapabilityMiss add test_a_module_miss_with_a_pytest_on_path_is_no_miss (a temp directory outside the tree with an executable named pytest first on PATH via mock.patch.dict(os.environ); self.miss("ModuleNotFoundError: No module named 'pytest'") in two sessions; assert no capability_miss event, no 'Missing tool' task, and a note naming running pytest directly) and test_a_module_miss_with_no_executable_is_still_filed (a PATH holding no pytest; the event is logged and the second session captures one task). Run both -k lines: the first red on trunk code, the control green.
- 2026-12-03T17:10:59Z step 2 text: T-5917 fix: in plugin/lib/sampo/find.py resolve each selected tool first on the restricted PATH from _tool_env (line 937), then on the caller's absolute PATH entries outside the tree with the same commonpath filter; capture the miss only when neither holds it. Keep the in-tree rejection in the tool rung (lines ~1044-1068). Re-run both step-1 -k lines. → Fix in plugin/lib/sampo/hooks.py _capability_miss: after the own_module check, if m is not None and m.lastindex == 3 and shutil.which(name) returns a path, return a short note (the tool is installed at that directory; run it directly, not as python3 -m NAME) before the ledger event and the capture. Other kinds unchanged. Re-run both -k lines.
- 2026-12-03T17:11:08Z set scope=['plugin/tests/test_guard_script_scale.py', 'plugin/lib/sampo/find.py', 'plugin/tests/test_find.py', 'plugin/lib/sampo/hooks.py', 'plugin/tests/test_hooks.py']
- 2026-12-03T17:11:15Z replan: T-5917 source is hooks.py _capability_miss (wrong interpreter), not find.py; criteria, steps, scope rewritten; T-8162 rename kept from branch foreman/T-8296
- 2026-12-04T00:23:30Z lane removed: ~/.claude/foreman.lanes/T-8296 (branch foreman/T-8296 kept: not merged)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6675 [FIX M, blocked, 9 steps] Batch: The Ward resolves a relative path writt…; Ward: a builder in another project's la…; FIX: the coordinator can't m…
- T-6668 [FIX L, blocked, 8 steps] Batch: The guard refuses scratch .py drafts th…; Builders hit Claude Code's worktree iso…; A heredoc write of a scratch… — lesson: a new…
- T-6761 [FEATURE M, done, 4 steps] Batch: run.py` and `lanes.py` carry two copies…; - `~/.claude/foreman/plugin/t…; plugin/tests/run.py:2717-276… — lesson: A te…
- decision 2026-11-26: [confidence: 90%] Snapshot before a one-way step: T-6118: test first, plugin/tests/test_judgment.py class T6118ProseIsNotACommand: the step 'Run rm …
- the similar finished task took 4 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_find.py
