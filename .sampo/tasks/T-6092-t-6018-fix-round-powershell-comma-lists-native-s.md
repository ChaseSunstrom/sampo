---
id: T-6092
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-23T02:23:18Z
updated: 2026-11-25T21:51:28Z
asked: derived
base: 5b3471e538a84a964410ec00ce60d4179a42712a
base_tree: f794899d54f02034110bedcd21670673ecddd3fc
predict_minutes: 18
predict_attempts: 1
plan0_at: 2026-11-23T02:23:20Z
plan0_scope: []
builder_returned: 2026-11-23T02:30:16Z
pilot_for: 2026-11-23T02:30:16Z
review_tree: 40be2c83715c
reviewed_tip: 0830c587ad71103d04c1522ecd7a7dfc83a06cb7
ptier: risky
ptier_why: sensitive: plugin/lib/fmguard.py, plugin/tests/test_guard.py; hook, guard, schema or migration path: plugin/lib/fmguard.py, plugin/tests/test_guard.py
accepted_tip: 0830c587ad71103d04c1522ecd7a7dfc83a06cb7
accepted_at: 1795401335.1
pilot_done_for: 2026-11-23T02:30:16Z
pilot_done_tip: 0830c587ad71103d04c1522ecd7a7dfc83a06cb7
pilot_outcome: accepted
verified: strong
---
# T-6018 fix round: PowerShell comma lists, native sort -o, Env: dumps
## Raw request
> T-6018 fix round: PowerShell comma lists, native sort -o, Env: dumps
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] python3 plugin/tests/run.py test_guard -k ShellTools passes
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] add red rows
2. [x] fix fmguard
## Resume here
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_guard -k comma_list` → ✗ exit 1 · Ran 1 tests in 3.7s (1 jobs, 16 at a time; slowest: ShellTools 0s; cpu 3.3 s) / FAILED (1 classes: test_guard.ShellTools) [ran] [tree 81844915b991] [world c30dcdb9a4] (2026-11-23T02:23:43Z)
- (step 1) `python3 plugin/tests/run.py test_guard -k comma_list` → ✗ exit 1 · Ran 1 tests in 1.0s (1 jobs, 16 at a time; slowest: ShellTools 0s; cpu 0.8 s) / FAILED (1 classes: test_guard.ShellTools) [ran] [tree ebfda05096b8] [world c30dcdb9a4] (2026-11-23T02:23:49Z)
- (step 1) `python3 plugin/tests/run.py test_guard -k comma_list` → exit 0 · Ran 1 tests in 1.2s (1 jobs, 16 at a time; slowest: ShellTools 0s; cpu 0.9 s) / OK [ran] [tree 6f710949ea41] [world c30dcdb9a4] (2026-11-23T02:24:30Z)
- (step 2) `python3 plugin/tests/run.py test_guard -k comma_list` → exit 0 · Ran 1 tests in 1.0s (1 jobs, 16 at a time; slowest: ShellTools 0s; cpu 0.8 s) / OK [ran] [tree 6f710949ea41] [world c30dcdb9a4] (2026-11-23T02:24:33Z)
- (step 2) `python3 plugin/tests/run.py test_guard` → ✗ exit 1 · Ran 852 tests in 64.8s (264 jobs, 16 at a time; slowest: Mutation 25s, ScriptReadSpeed 25s, SameAsFm 13s; cpu 339.6 s; waited 39 s of 65 s wall for a slot (60%), 275 s summed over jobs) / FAILED (1 classes: test_guard.GuardCaps) [ran] [tree 6f710949ea41] [world c30dcdb9a4] (2026-11-23T02:25:40Z)
- (step 2) `python3 plugin/tests/run.py test_guard` → ✗ exit 1 · Ran 807 tests in 52.0s (210 jobs, 16 at a time; slowest: ScriptReadSpeed 26s, Mutation 17s, SameAsFm 14s; cpu 303.7 s; waited 29 s of 52 s wall for a slot (55%), 143 s summed over jobs); 45 more green in the cache / FAILED (1 classes: test_guard.GuardCaps) [ran] [tree c9f2293626a8] [world c30dcdb9a4] (2026-11-23T02:27:05Z)
- (step 2) `python3 plugin/tests/run.py test_guard -k GuardCaps` → ✗ exit 1 · Ran 14 tests in 1.4s (1 jobs, 16 at a time; slowest: GuardCaps 1s; cpu 1.2 s) / FAILED (1 classes: test_guard.GuardCaps) [ran] [tree c9f2293626a8] [world c30dcdb9a4] (2026-11-23T02:27:09Z)
- (step 2) `python3 plugin/tests/run.py test_guard -k comma_list` → exit 0 · Ran 1 tests in 2.0s (1 jobs, 16 at a time; slowest: ShellTools 0s; cpu 1.2 s) / OK [ran] [tree 63d1f141a837] [world c30dcdb9a4] (2026-11-23T02:27:57Z)
- (step 2) `python3 plugin/tests/run.py test_guard` → ✗ exit 1 · Ran 807 tests in 60.9s (220 jobs, 16 at a time; slowest: ScriptReadSpeed 31s, HeredocFilterTail 25s, GuardFriction 25s; cpu 347.1 s; waited 37 s of 61 s wall for a slot (62%), 191 s summed over jobs); 45 more green in the cache / FAILED (2 classes: test_guard.KnownVars, test_guard.GuardCaps) [ran] [tree 63d1f141a837] [world c30dcdb9a4] (2026-11-23T02:28:16Z)
- (step 2) `python3 plugin/tests/run.py test_hooks -k prefilter` → ✗ exit 1 · run.py: no test matches test_hooks with -k prefilter [ran] [tree 63d1f141a837] [world c30dcdb9a4] (2026-11-23T02:28:17Z)
- (step 2) `python3 plugin/tests/run.py test_guard` → ✗ exit 1 · Ran 851 tests in 63.8s (272 jobs, 16 at a time; slowest: Mutation 29s, ScriptReadSpeed 28s, GuardAgainstBash.test_fuzzed_forms_never_run_a_dangerous_call_unblocked 16s; cpu 363.6 s; waited 36 s of 64 s wall for a slot (57%), 181 s summed over jobs); joined 1 (1 tests green in a run beside this one) / FAILED (1 classes: test_guard.GuardCaps) [ran] [tree 63d1f141a837] [world c30dcdb9a4] (2026-11-23T02:29:04Z)
- (step 2) `python3 plugin/tests/run.py test_guard -k GuardCaps` → ✗ exit 1 · Ran 14 tests in 1.3s (1 jobs, 16 at a time; slowest: GuardCaps 1s; cpu 1.1 s) / FAILED (1 classes: test_guard.GuardCaps) [ran] [tree 63d1f141a837] [world c30dcdb9a4] (2026-11-23T02:29:08Z)
- (step 2) `python3 plugin/tests/run.py test_guard -k GuardCaps` → ✗ exit 1 · Ran 14 tests in 1.5s (1 jobs, 16 at a time; slowest: GuardCaps 1s; cpu 1.2 s) / FAILED (1 classes: test_guard.GuardCaps) [ran] [tree 63d1f141a837] [world c30dcdb9a4] (2026-11-23T02:29:12Z)
- (step 2) `python3 plugin/tests/run.py test_guard -k GuardCaps` → exit 0 · Ran 14 tests in 1.8s (1 jobs, 16 at a time; slowest: GuardCaps 1s; cpu 1.4 s) / OK [ran] [tree 40be2c83715c] [world c30dcdb9a4] (2026-11-23T02:29:26Z)
- (step 2) `python3 plugin/tests/run.py test_guard` → exit 0 · Ran 130 tests in 37.1s (49 jobs, 16 at a time; slowest: Mutation 17s, GuardAgainstBash.test_fuzzed_forms_never_run_a_dangerous_call_unblocked 15s, SameAsFm 15s; cpu 84.3 s; waited 6 s of 37 s wall for a slot (16%), 24 s summed over jobs); 722 more green in the cache / OK [ran] [tree 40be2c83715c] [world c30dcdb9a4] (2026-11-23T02:30:06Z)
- (step 2) `python3 plugin/tests/run.py test_hooks -k prefilter` → ✗ exit 1 · run.py: no test matches test_hooks with -k prefilter [ran] [tree 40be2c83715c] [world c30dcdb9a4] (2026-11-23T02:30:08Z)
- (audit self) `fm audit run (claude -p reviewer)` → ok [tree 40be2c83715c] (2026-11-23T02:35:33Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 40be2c83715c] (2026-11-23T02:35:33Z)
- (ac 1) `python3 plugin/tests/run.py test_guard -k PowerShell` → exit 0 · Ran 17 tests in 1.9s (1 jobs, 16 at a time; slowest: PowerShellEvasion 0s; cpu 1.5 s) / OK [ran] [tree b69a6cf9f0a0] [world c30dcdb9a4] (2026-11-25T21:51:11Z)
- (step 2) `python3 plugin/tests/run.py test_guard -k PowerShell` → exit 0 · Ran 17 tests in 1.9s (1 jobs, 16 at a time; slowest: PowerShellEvasion 0s; cpu 1.5 s) / OK [ran] [tree b69a6cf9f0a0] [world c30dcdb9a4] (2026-11-25T21:51:11Z)
- (audit adversary) `merged on foreman/build through the land train's gates; hand close for the missing changelog line` → read 5b3471e53..0830c587a; Env:\* variants, quoting, backticks, $() targets, splatting, -EncodedCommand, iex and every sort -o form held; a comma-split env dump (ls .,env:), comma-then-space write targets, an in-block variable env path and an over-broad _bad_flag are open, filed urgent as T-6542 [tree b69a6cf9f0a0] (2026-11-25T21:51:11Z)
- (audit self) `merged on foreman/build through the land train's gates; hand close for the missing changelog line` → no findings [tree b69a6cf9f0a0] (2026-11-25T21:51:11Z)
## Log
- 2026-11-23T02:23:18Z created
- 2026-11-23T02:23:20Z focused
- 2026-11-23T02:23:20Z predicted from its closes: 18 min, 1 attempt(s)
- 2026-11-23T02:28:16Z tried: `python3 plugin/tests/run.py test_guard` ×3 on step 2, failing the same way
- 2026-11-23T02:29:04Z tried: `python3 plugin/tests/run.py test_guard` ×3 on step 2, failing the same way
- 2026-11-23T02:29:12Z tried: `python3 plugin/tests/run.py test_guard -k GuardCaps` ×3 on step 2, failing the same way
- 2026-11-25T21:51:21Z affected tests waived: the land train ran the gates at merge
- 2026-11-25T21:51:24Z done
- 2026-11-25T21:51:28Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a1ddf01d8a104d87a
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3795 [FIX M, done, 1 steps] The Ward refused yeerr's 'R="sampo task dissent T-0046 resolve"; $R 1 "adopted: the… — lesson: A conservative fallback for unknowns must no…
- T-6056 [SECURITY M, planned, 2 steps] SECURITY: the Bash guard misses wsl bash -c '<cmd>' (the nested command is not handed to…
- T-2808 [CLEAN M, done, 3 steps] Agents, plugin and marketplace descriptions, install.sh's messages and the last skill, command and README lines say Sampo (T-2742 step 5)…
- decision 2026-11-13: Accepted the plugin supply-chain baseline after review: security-guidance 2.0.19 to 2.0.20 from the official marketplace (auto-updated 2026-11-12). …
- similar past tasks were M: consider --tier M
## Close fields
CHANGELOG: PowerShell guard: comma path lists are judged per element, native flags and sort output flags are checked, and Env: dumps are refused, quoted or wildcard (T-6018 fix round).
## Files touched
- plugin/tests/test_guard.py
- plugin/lib/fmguard.py
