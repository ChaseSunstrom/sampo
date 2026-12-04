---
id: T-10168
type: FIX
tier: M
status: active
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-12-02T18:37:50Z
updated: 2026-12-03T19:39:36Z
asked: derived
builder: 2026-12-03T18:32:43Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|4374|1448734
lane: ~/.claude/foreman/.claude/worktrees/wf_9d2a4fda-4f5-82
lane_branch: worktree-wf_9d2a4fda-4f5-82
base: edfdf46c8314fb0fd09d10b4fb57d0263822e213
base_tree: e7c9c1531afd618580bcf1a82cb45749b7ac1752
predict_minutes: 57
predict_attempts: 1
plan0_at: 2026-12-03T18:46:13Z
plan0_scope: []
lane_started: 2026-12-03T18:46:29Z
reviewed_tip: 56f6439eea5df5e495c408278ec1941405d856d9
ptier: normal
ptier_why: claimed M; 140 changed lines; no linked test for plugin/lib/sampo/hooks.py
accepted_tip: 56f6439eea5df5e495c408278ec1941405d856d9
accepted_at: 1796326776.2
---
# PreToolUse rules' except (hooks.py ~5671) sets decision None on any exception, so one…
## Raw request
> FIX: PreToolUse rules' except (hooks.py ~5671) sets decision None on any exception, so one raising rule allows the call (fail open); deny on error instead, with a test
## Interpretation
Reading 1 (chosen): in plugin/lib/sampo/hooks.py _pre_tool_use (the try around _record_asks and the chain _ask_prompt or _taint_check or _gate_pipe_deny or _builder_check_deny or _wait_loop or _rm_var or _self_match or _stdin_hang or _state_env_ask, near line 5711), an exception from any one rule logs and sets decision None, which lets the call through; the guard rules must fail closed: an exception in a rule denies the call with a reason naming the rule, and the other rules still run. Reading 2 (ruled out): make every except in the PreToolUse path deny, including the bus lease, intent, snapshot and note builders, because those are advisory notes and denying on them would block work for a cosmetic failure; _ward_tighten also keeps its own documented fail-to-allow (it can only tighten).
## Assumptions (confidence)
## Acceptance criteria
- [ ] A PreToolUse Bash call where a guard rule (for example _gate_pipe_deny patched to raise RuntimeError) raises is denied: permission decision deny, exit code 2, reason names the rule, and the error is logged to hooks.log — verify with `python3 -m pytest plugin/tests/test_pretool_rule_error.py -q -k raising_rule_denies`
- [ ] A raising rule does not hide a later rule's own decision order: with the first rules returning None and a later one raising, the call is denied; with an earlier rule returning an ask, that ask still wins and the later rule is not needed — verify with `python3 -m pytest plugin/tests/test_pretool_rule_error.py -q -k order`
- [ ] A read-only tool (Read, Grep, Glob) is not denied by a raising rule, and a call where no rule raises behaves as before — verify with `python3 -m pytest plugin/tests/test_pretool_rule_error.py -q -k read_tools_pass`
- [ ] The existing hook and guard suites stay green — verify with `python3 -m pytest plugin/tests/test_hooks.py plugin/tests/test_ward_head.py plugin/tests/test_piped_gate_hint.py -q`
## Non-goals
## Approach (options → choice → why)
Option 1: change the single except to a deny decision. likely outcome: one raising rule, or a bug in _record_asks, denies; simple, but a persistent bug in any rule blocks every tool call including Read and the call needed to fix it, and the reason cannot say which rule broke. Option 2: use-what-exists: reuse the existing deny-with-reason print path (decision tuple of deny and reason, then return 2) and the fail-closed Monitor precedent in _pre_tool_use; evaluate the rules one at a time in an ordered list of (name, callable), catching per rule, so a raising rule yields ('deny', 'Sampo: the guard rule <name> failed (<ExcType>) so this call is refused; ...') and log_error still records the traceback. likely outcome: closes the hole, names the culprit, keeps first-match order identical. Option 3: do-less: leave fail open and only log louder. fails if: any rule that raises (a bad payload shape, a read error) still allows an rm or a gated call; this is the reported hole. Option 4: ask instead of deny. fails if: headless and bypass sessions have no user to answer, so ask degrades to allow or a hang; the request says deny. Choice 2 (80%): per-rule try keeps decision order and names the rule; limit the fail-closed to Bash and the file tools (Write, Edit, MultiEdit, NotebookEdit, Agent, Monitor-as-Bash) and let pure read tools (Read, Grep, Glob) pass, so a broken rule cannot lock the session out of reading the code and the log needed to repair it; _record_asks keeps its fail-open (it only records).
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/core.py, plugin/tests/test_lanes.py, CHANGELOG.md, plugin/tests/test_cost.py, plugin/lib/sampo/lanes.py; past FIXes T-10048, T-6441, T-6668, T-6689, T-6693.
## Execution prompt
## Steps
1. [ ] Write plugin/tests/test_pretool_rule_error.py first (red today): drive _pre_tool_use with a Bash payload and patch one rule (_gate_pipe_deny, then _taint_check, then _ask_prompt) to raise; assert deny, exit 2, the rule's name in the reason and a hooks.log line; add the order case and the read-tool case; copy the HookCase setup from plugin/tests/test_hooks.py PreToolUse.
2. [ ] In plugin/lib/sampo/hooks.py _pre_tool_use replace the one chained expression with an ordered list of (name, lambda) rules run first-match-wins, each in its own try; on an exception log_error and return the deny decision naming the rule, unless the tool is Read, Grep or Glob (then that rule counts as None); keep _record_asks and _ward_tighten as they are (their failure stays an allow, with a comment saying why).  <- CURRENT
3. [ ] Run the new test and the existing hooks, ward and piped-gate suites in the foreground, then sampo check --affected; add a one-line CHANGELOG note and capture any rule found that raises on real payloads (log scan of hooks.log for PreToolUse tracebacks) as a discovered task.
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 -m pytest plugin/tests/test_pretool_rule_error.py -q -k raising_rule_denies` → ✗ exit 4 (never ran: no tests ran) · ERROR: file or directory not found: plugin/tests/test_pretool_rule_error.py / no tests ran in 0.00s [ran] [world c30dcdb9a4] (2026-12-03T18:32:26Z)
- (ac 2) `python3 -m pytest plugin/tests/test_pretool_rule_error.py -q -k order` → ✗ exit 4 (never ran: no tests ran) · ERROR: file or directory not found: plugin/tests/test_pretool_rule_error.py / no tests ran in 0.00s [ran] [world c30dcdb9a4] (2026-12-03T18:32:26Z)
- (ac 3) `python3 -m pytest plugin/tests/test_pretool_rule_error.py -q -k read_tools_pass` → ✗ exit 4 (never ran: no tests ran) · ERROR: file or directory not found: plugin/tests/test_pretool_rule_error.py / no tests ran in 0.00s [ran] [world c30dcdb9a4] (2026-12-03T18:32:26Z)
- (ac 4) `python3 -m pytest plugin/tests/test_hooks.py plugin/tests/test_ward_head.py plugin/tests/test_piped_gate_hint.py -q` → ✗ exit 124 (timed out after 235.291s) · ............................................................................................................................................................................................................ / timed out after 235.291s [ran] [world c30dcdb9a4] (2026-12-03T18:32:26Z)
- `python3 -m pytest plugin/tests/test_pretool_rule_error.py -q` → ✗ exit 1 · SUBFAILED(tool='NotebookEdit') plugin/tests/test_pretool_rule_error.py::RuleError::test_raising_rule_denies_the_file_tools_too / 16 failed, 6 passed, 27 subtests passed in 2.16s (start tree + this task's tests) [ran] [tree c0307507b75b] [world c30dcdb9a4] (2026-12-03T19:39:17Z)
- `python3 -m pytest plugin/tests/test_pretool_rule_error.py -q` → exit 0 · .........                        [100%] / 9 passed, 40 subtests passed in 1.21s [ran] [tree c0307507b75b] [world c30dcdb9a4] (2026-12-03T19:39:17Z)
- (audit intent) `builder self-review at tip 56f6439eea; lead check: trunk merged (already up to date), criteria re-run in the lane` → criteria 1-3: test_pretool_rule_error 9 passed; criterion 4: test_hooks, test_ward_head, test_piped_gate_hint 822 passed; red-green proved (16 fail on start tree); diff matches the brief [tree c0307507b75b] (2026-12-03T19:39:26Z)
- (audit adversary) `builder self-review at tip 56f6439eea; lead check: trunk merged, criteria re-run in the lane` → read the hooks.py diff as an adversary: a raising rule now denies with the rule named (fail closed); Read, Grep, Glob stay allowed; _ward_tighten failure keeps the rules' deny, with no decision allows as documented (only tightens); _record_asks failure only skips recording; no secfindings section for this task; no bypass found [tree c0307507b75b] (2026-12-03T19:39:26Z)
- (audit edge) `builder self-review at tip 56f6439eea; lead check: criteria re-run in the lane` → edge cases: first rule raises, later raises, earlier ask wins over a later raise, read tools with every rule raising, state_dir failure while naming the log (falls back to hooks.log): covered, tests pass [tree c0307507b75b] (2026-12-03T19:39:27Z)
## Log
- 2026-12-02T18:37:50Z created
- 2026-12-03T18:32:43Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-10168.builder.md
- 2026-12-03T18:46:13Z focused
- 2026-12-03T18:46:13Z predicted from its closes: 57 min, 1 attempt(s)
- 2026-12-03T18:46:24Z focused
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5730 [FIX M, active, 3 steps] PreToolUse hooks time out and block commands under load: measure the hook's p50/p99 at…
- T-6689 [FIX L, done, 10 steps] Batch: Failure recall: a JSONDecodeError trace…; Guard blocks become fixes where the fix…; `sampo outline` ends a Rust,… — lesson: a crite…
- T-6620 [FIX M, done, 8 steps] Batch: A builder edited a file whose lease ano…; A lane's edits are credited to the sess…; A whole-file lease on cli.py… — lesson: A state …
- decision 2026-12-01: [cites: plugin/lib/sampo/wardhead.py tighten] The hook's shadow ward_score row is written with wait=False
- similar finished tasks took 8–10 steps
