---
id: T-5596
type: PERFORMANCE
tier: M
status: planned
priority: normal
scope: []
depends_on: [T-5593]
source: user
created: 2026-11-22T06:07:15Z
updated: 2026-11-26T01:51:31Z
builder: 2026-11-22T06:23:39Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|5376|721280
inferred_deps: [T-5500]
inferred_why: T-5500: named in its request
batched_in: T-6812
---
# Self-healing refusals: when the guard or a gate refuses a call it names the exact…
## Raw request
> PERFORMANCE: Self-healing refusals: when the guard or a gate refuses a call it names the exact corrected command, and where safe the PreToolUse hook rewrites the call through updatedInput instead of refusing: the pgrep self-match bracket (T-5500), a write target in a loop variable named literally. 251 flagged calls and 65 near-identical retries in the lead (~2M a day with kith)
> CONTEXT: the user 2026-11-22: "read all of your past tool calls and turns and all of the other sessions too, and see how we can automate as much as possible with cards, hooks, etc. So you dont get fed unnecessary context and waste turns, same with builders" and "I want to hit the pedal to the metal". Mined in ~/.cache/claude-ops/automation-lead.md and automation-sessions.md (savings in input-equivalent tokens a day; the lead spends ~31M a day, kith ~166M).
## Interpretation
Reading 1 (chosen): the two named heals, plus exact commands in the refusal text. (a) A pgrep/pkill -f that matches its own shell (plugin/lib/sampo/hooks.py:4301 _self_match, today a deny) is rewritten through updatedInput to the bracketed pattern when the permission mode is bypass and every alternative starts with a plain character; elsewhere the refusal prints the exact corrected command. (b) A command whose write target or sampo argument is a shell variable the same line set to a literal (the guard's 'system' refusals, plugin/lib/fmguard.py:8602 and :8663) is refused with the command rewritten with the value written in, printed only when the guard passes that command; never auto-run, since a deny turned into an allow is not safe to do silently. Reading 2: also rewrite refused plan-gate and close refusals: ruled out, plan_gaps already lists every missing piece with its sampo task set command (plugin/lib/sampo/core.py:6460, :6249-6279), and a state-changing sampo verb is not ours to rewrite.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a pgrep/pkill -f that matches its own shell is rewritten through updatedInput to the bracketed pattern (pgrep -f 'fm check' becomes pgrep -f '[f]m check') in bypass mode, and the rewritten call passes the guard and _self_match — verify with `python3 plugin/tests/run.py test_self_heal -k test_pgrep_pattern_is_bracketed_by_rewrite`
- [ ] where the rewrite does not apply (other modes, a pattern starting with a regex character, the pattern also held in other text) the refusal names the exact corrected command, not a general hint — verify with `python3 plugin/tests/run.py test_self_heal -k test_refusal_names_the_corrected_command`
- [ ] a write target or sampo argument in a variable the line set to a literal: the guard's refusal prints the command with the value written in, only when the guard passes that command — verify with `python3 plugin/tests/run.py test_self_heal -k test_variable_refusal_prints_the_literal_command`
- [ ] the existing refusals still refuse in the default mode — verify with `python3 plugin/tests/run.py test_hooks -k test_a_process_match_on_its_own_command_is_refused`
## Non-goals
No rewrite of any refusal other than the bracketed pgrep, and no auto-run of a variable substitution. The 251 flagged calls and 65 near-identical retries in the lead (~2M a day with kith) are the motive and the figure to re-measure after a day, not a number a test asserts. Plan-gate and close refusals already come as one message with their commands (core.py:6460) and are not touched.
## Approach (options → choice → why)
1) use what exists: _rm_var and _rm_fix (hooks.py:4219, :4256) already scan NAME=literal assignments and print the rewritten command; extract that scan as _known_literals(cmd) and reuse it for (b) in the block branch (hooks.py:3328, after `reason = guard.message(block, ctx)`), re-running _guard_decision on the substituted command; _self_match (hooks.py:4301) returns (allow, text, {command: fixed}) through the 3-tuple print that T-5593 adds at the decision block (hooks.py:3465). fails if: the substituted command is not semantically the same (the variable is reassigned or set in a loop), so only a name assigned once to a literal with no $, backtick or glob counts, and the guard must pass the result. 2) rewrite every refusal class the lead hit (Ward system, core, state, no active task) generically. fails if: a rewrite changes what the guard judged, turning a refusal into an allow of text the user never saw, the guard's whole point. 3) do less: only make the refusal texts name the corrected command and rewrite nothing. fails if: each pgrep self-match still costs a retry turn (5 of the 65 near-identical retries). Choice 1 (80%): a bracketed pgrep is provably equivalent and only the self-matching shell line is removed; the literal-value text is advice the guard has already re-checked; the generic rewrite in option 2 is the unsafe one.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing tests first in a new plugin/tests/test_self_heal.py (HookCase, plugin/tests/test_hooks.py:261; the existing pgrep cases are at test_hooks.py:3388-3430): the three tests the criteria name  <- CURRENT
2. [ ] hooks.py: extract _known_literals(cmd) from _rm_var (hooks.py:4219-4254) and keep _rm_var's behaviour (python3 plugin/tests/run.py test_hooks -k rm_var if such tests exist)
3. [ ] hooks.py: _self_match (hooks.py:4301) builds the bracketed command (first character of each alternative, plain characters only) and returns the allow 3-tuple when permission_mode is bypassPermissions, else the deny with the exact `pgrep -f '[f]m check'` line; reuse T-5593's decision print, so T-5593 lands first
4. [ ] hooks.py: the block branch (hooks.py:3328) appends 'with the value written in: <cmd[:300]>' when _known_literals gives a different command and _guard_decision passes it (cost only on refusals)
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-22T06:07:15Z created
- 2026-11-22T06:23:01Z set depends_on=['T-5593']
- 2026-11-22T06:23:39Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5596.builder.md
- 2026-11-26T01:51:31Z batched into T-6812
## Follow-ups captured
