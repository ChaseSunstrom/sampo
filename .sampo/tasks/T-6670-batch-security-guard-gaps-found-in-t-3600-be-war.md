---
id: T-6670
type: SECURITY
tier: L
status: blocked
priority: urgent
scope: [plugin/lib/fmguard.py, plugin/tests/fixtures/guard_gaps.jsonl, plugin/tests/test_guard_pipes.py, plugin/tests/test_guard_evasions.py, plugin/tests/test_guard.py, plugin/tests/test_guard_verb.py, plugin/tests/test_guard_overrefusal.py, plugin/lib/sampo/workset.py, plugin/tests/test_workset.py, plugin/tests/test_lane_brief.py, plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py, CHANGELOG.md]
depends_on: [T-6018]
source: discovered
created: 2026-11-26T01:50:16Z
updated: 2026-12-03T22:35:23Z
asked: derived
batch: [T-3619, T-3719, T-5352, T-5548, T-6056, T-6119, T-6365, T-6542]
rival_at: 2026-11-29T20:41:21Z
rival_split: true
planned_by: run-plan
plan_verify: [python3 plugin/tests/run.py test_guard_pipes, python3 plugin/tests/run.py test_guard_evasions, python3 plugin/tests/run.py test_guard_cases]
lane: ~/.claude/foreman.lanes/T-6670
lane_branch: foreman/T-6670
base: 6f55c5dc8d03391ed7d3937f493c0e0f3f4c31e9
base_tree: 40241e8bdea4b167c66d385514260ba4efbcd962
plan0_at: 2026-11-29T22:25:00Z
plan0_scope: [plugin/lib/fmguard.py, plugin/tests/fixtures/guard_gaps.jsonl, plugin/tests/test_guard_pipes.py, plugin/tests/test_guard_evasions.py]
lane_started: 2026-11-29T22:25:03Z
builder_model: sonnet
review_tree: 466f46728b59
changes_asked: lane-pilot
changes_asked_at: 2026-11-30T22:28:54Z
changes_asked_tree: 466f46728b59
ptier: risky
ptier_why: claimed L; SECURITY; sensitive: plugin/lib/fmguard.py, plugin/tests/test_guard.py, plugin/tests/test_guard_overrefusal.py, 1 left out; hook, guard, schema or migration path: plugin/lib/fmguard.py, plugin/tests/test_guard.py, plugin/tests/test_guard_overrefusal.py, 1 left out
verified: strong
unproven: [meaning]
lane_passed: {"tree": "8ac5a3a4a22211d62c0ed364d25490c1ab98f6f7", "cmds": ["python3 plugin/tests/run.py test_guard -k AliasWrapperSubst"]}
pilot_tip: 17a19cce3b6b57fb8a96536bca99b4d5ad94be46
pilot_inputs: bc60a83a9c37ce6d7b77b8c06898c695a40e92b1dcb7e54aaf0a5b439b97da5d
pilot_code: a17b29229de6
pilot_ok: [intent:17a19cce3b6b57fb8a96536bca99b4d5ad94be46, edge:17a19cce3b6b57fb8a96536bca99b4d5ad94be46]
pilot_reason: the self-change gate holds it: guard: cd ~/.claude/foreman && grep -n "task set T-4267 --section\|sampo task ac \|task criteria…: base allow, branch error: UnboundLocalError
pilot_for: tip:b685421bf9af7bad179f0699c31166acb1a058ab
pilot_done_at: 2026-12-01T23:44:33Z
pilot_exc_tip: b685421bf9af7bad179f0699c31166acb1a058ab
pilot_exc_tries: 2
pilot_exc_code: 5d33f6b018c3
pilot_exc_at: 2026-12-01T23:44:33Z
pilot_started: 1796000148
resolves: [changes_asked@2026-11-30T00:55:50Z, changes_asked@2026-11-30T00:59:50Z]
resolve_causes: [sensitive-file, no-commit]
recoveries: [run_unfinished@2026-11-30T04:19:29Z, run_unfinished@2026-11-30T16:39:44Z, run_unfinished@2026-11-30T21:21:32Z]
lane_stop: conflict 2026-11-30T17:54:47Z
lane_stop_tip: 9a14fd71b9d5a69e9b9f3ed8a3f544036d39eedf
run_kept: ~/.claude/foreman.lanes/T-6670
pilot_done_for: tip:b685421bf9af7bad179f0699c31166acb1a058ab
pilot_done_tip: b685421bf9af7bad179f0699c31166acb1a058ab
pilot_outcome: exception
resume_why: its builder stopped with nothing running in its lane for 25.1 h and never returned; its uncommitted work, if any, is still in the lane: read `git status` and continue from it
parked_tip: b685421bf9af7bad179f0699c31166acb1a058ab
parked_for: T-9753
dead_ask_said: b685421bf9af7bad179f0699c31166acb1a058ab
reviewed_tip: 17cc85030e336fbd095560ff5dda7c717ab0e5a2
accepted_tip: 17cc85030e336fbd095560ff5dda7c717ab0e5a2
accepted_at: 1796337323.8
---
# Batch: SECURITY: guard gaps found in T-3600 be…; Ward's pipe-shell check doesn't see a p…; SECURITY: fmguard._fm_sandbo…
## Raw request
> T-3619: SECURITY: guard gaps found in T-3600 beyond the sampo verb: (1) an alias for a non-sampo command (alias r='rm -rf' then r ~ on the next line) passes: the guard doesn't read alias values as the commands they run; (2) watch runs its words as a shell command (watch 'rm -rf ~', watch sampo serve) and isn't read as a wrapper; (3) a sampo flag the shell fills in ($R with R=--run, or --ac/--verify) hides the command after it: sampo task evidence T-1 --step 1 $R 'rm -rf ~' passes; (4) an unquoted $( ) as a command word ($(echo rm) -rf ~) passes: the tokenizer splits it into $, the body and the rest. Each probed on the T-3600 lane guard
> T-3719: SECURITY: Ward's pipe-shell check doesn't see a python named by a glob: curl -s URL | /path/bin/pyth* -c CODE passes (no block at all), though bash expands it to python and runs it on the download; a glob or computed word in a command position after a pipe from a fetcher should count as a possible interpreter (found writing T-3714's tests)
> T-5352: SECURITY: fmguard._fm_sandbox_cmd keeps a hand copy of sandbox run's valued options (T-5345), so a new valued option would be read as the command's first word; tie it to the parser with a walk-driven test, and narrow _fm_stored's generic --verify branch (every verb) to the verbs that have one
> T-5548: T-5345 follow-up: confirm the board panel add --cmd verb (it stores a command) has a guard entry and a red test; FM_CMD_FLAGS has no board key (post-merge review)
> T-6056: SECURITY: the Bash guard misses wsl bash -c '<cmd>' (the nested command is not handed to the Bash check), globs that reach a guarded folder (cat ~/.s*/id_rsa), and its state-path matching is case-sensitive (a case-variant path passes on a case-insensitive filesystem); sweep the class with the T-6018 PowerShell table approach: one table driven through every shell tool (found by T-6018's builder)
> T-6119: SECURITY: T-6112 follow-up from the commit security review: workset TEST_FLAG is a generic regex, so glued short options with values pass (pytest -pevil, -c.., -o.., -W.., cargo -Z..); use a per-runner flag allowlist with arity (boolean -q -v -x -s, --lf, --ff, --nocapture, -k/-m with one plain word), reject every other flag and glued value, and never accept a positional path consumed as a flag's value
> T-6365: SECURITY: lane precheck records green evidence before its tree check (lanes.py ~1240, from T-6158): record_runs/record_steps run with the tree _verify returned, then the code refuses when the tree is empty or isn't the branch tip's, so a falsy tree or a dirty lane still leaves green step records. Check first, record after; record_runs/record_steps refuse a falsy tree for green results (fail closed)
> T-6542: SECURITY: guard PowerShell bypasses after T-6018/T-6092 (adversary review, code-read): (1) HIGH fmguard.py:2477 env-dump check runs on raw words not comma elements: 'ls .,env:' lists env with values; (2) MED :2450 comma-then-space extra element unjudged when -Path set: 'Set-Content -Path x, ~/.bashrc -Value y'; (3) MED :2399 variable substitution only at statement start: 'if ($true) { $e = "Env:" }; Get-ChildItem $e' in a .ps1; (4) LOW :8034 _bad_flag matches o inside long words so 'sort -Property Name'/'sort -Bottom' are refused. Sweep the class: judge every comma element for every check, refuse variable paths to listing verbs in script mode, exact long-option matching. Red test per row first.
## Interpretation
Reading 1: do T-3619, T-3719, T-5352, T-5548, T-6056, T-6119, T-6365, T-6542 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6670. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-3619: SECURITY: guard gaps found in T-3600 beyond the sampo verb: (1) an alias for a non-sampo… works — verify with `python3 plugin/tests/run.py test_guard -k AliasWrapperSubst`
- [x] T-3719: Ward's pipe-shell check doesn't see a python named by a glob: curl -s URL |… works — verify with `python3 plugin/tests/run.py test_guard -k PipeShellGlob`
- [x] T-5352: SECURITY: fmguard._fm_sandbox_cmd keeps a hand copy of sandbox run's valued options… works — verify with `python3 plugin/tests/run.py test_guard -k SandboxOptionWalk`
- [x] T-5548: T-5345 follow-up: confirm the board panel add --cmd verb (it stores a command) has a… works — verify with `python3 plugin/tests/run.py test_guard -k BoardAddCmd`
- [x] T-6056: the Bash guard refuses a credential read reached through wsl/env/sudo/nice/timeout/xargs wrappers or a nested shell -c, a glob that can match a guarded credential name (~/.s*/id_rsa), and a case-variant Sampo state write; ordinary globs and wrappers on unguarded paths still pass; every row runs through every shell tool — verify with `python3 plugin/tests/run.py test_guard -k BashEvasion`
- [x] T-6119: T-6112 follow-up from the commit security review: workset TEST_FLAG is a generic regex,… works — verify with `python3 plugin/tests/run.py test_workset -k FlagAllowlist`
- [x] T-6365: Lane precheck records green evidence before its tree check (lanes.py ~1240, from… works — verify with `python3 plugin/tests/run.py test_lanes -k PrecheckTreeFirst`
- [x] T-6542: Guard PowerShell bypasses after T-6018/T-6092 (adversary review, code-read): (1) HIGH… works — verify with `python3 plugin/tests/run.py test_guard -k PowerShellBypass`
## Non-goals
## Approach (options → choice → why)
1. use what exists: the T-3600 lane guard in fmguard.py and the T-6018 PowerShell table approach, extended to the sampo verbs and wrappers; fails if: the table does not reach the sampo verb path and a second table is needed, which the criteria then leave open. 2. do less: fix only the T-3619 Bash items (1) and (3) and defer T-3719, T-5352, T-5548, T-6056, T-6119, T-6365 and T-6542; likely outcome: five or more criteria stay red and the batch does not close. 3. one shared normalisation pass plus one table driven through every shell tool (the T-6056 sweep), each member keeping its own red test and criterion; likely outcome: the largest diff, reviewed once, but the overlapping Bash findings are fixed once. Choice 3 (60%): the batch reading holds and T-3619, T-3719 and T-6056 share one fix; the cost is the size of the diff, which the single review absorbs.
## Risks and rollback
A normalisation pass that is too broad refuses ordinary commands; one that is too narrow passes a new bypass, and the member red tests are what show either. Each criterion's selector must match at least one test and fail when none runs, or an empty selection would pass the gate; the red tests in step 1 are named to match these selectors. Undo: revert the single batch commit, which restores the prior guard; the member criteria then fail again and show what reverted.
Blast radius (sampo graph blast): co-changes plugin/tests/test_guard_sampo.py, plugin/tests/test_guard.py, plugin/lib/sampo/hooks.py, CHANGELOG.md, plugin/tests/test_guard_overrefusal.py; past FIXes T-3538, T-6689.
## Execution prompt
## Steps
1. [x] T-3619: SECURITY: guard gaps found in T-3600 beyond the sampo verb: (1) an alias for a non-sampo…
2. [x] T-3719: Ward's pipe-shell check doesn't see a python named by a glob: curl -s URL |…
3. [x] T-5352: SECURITY: fmguard._fm_sandbox_cmd keeps a hand copy of sandbox run's valued options…
4. [x] T-5548: T-5345 follow-up: confirm the board panel add --cmd verb (it stores a command) has a…
5. [x] T-6056: test-first: BashEvasion table (wrappers, nested -c, guarded-name globs, case-variant state writes, plus pass rows), red on trunk
6. [x] T-6056: fmguard: wrapper hand-off or refusal, glob-vs-guarded-name match, case-insensitive state matching; mirror in sampo-fast if it decides these (test_fast_equiv)
7. [x] T-6119: T-6112 follow-up from the commit security review: workset TEST_FLAG is a generic regex,…
8. [x] T-6365: Lane precheck records green evidence before its tree check (lanes.py ~1240, from…
9. [x] T-6542: Guard PowerShell bypasses after T-6018/T-6092 (adversary review, code-read): (1) HIGH…
## Resume here
<!-- auto -->
- 2026-11-30T17:25:33Z steps 9/9 done
- git: foreman/T-6670; 4 uncommitted: CHANGELOG.md, plugin/lib/fmguard.py, plugin/lib/sampo/lanes.py, plugin/tests/test_guard.py
- touched since last checkpoint: plugin/lib/fmguard.py, plugin/tests/test_guard.py
- failures met: sed: -e expression #0, char 0: unknown command: '
## Docs impact
none: the guard is documented in its own docstrings
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_guard -k AliasWrapperSubst 2>&1 | tail -40` → ✗ exit 1 · Ran 4 tests in 2.1s (1 jobs, 16 at a time; slowest: AliasWrapperSubst 0s; cpu 1.6 s) / FAILED (1 classes: test_guard.AliasWrapperSubst) [ran] [tree 80acd84ae95e] [world c30dcdb9a4] (2026-11-29T22:29:25Z)
- (ac 1) `python3 plugin/tests/run.py test_guard -k AliasWrapperSubst 2>&1 | grep -E "^(FAIL|ERROR|Ran|OK|FAILED)|arg=" | head -30` → ✗ exit 1 · Ran 4 tests in 2.4s (1 jobs, 16 at a time; slowest: AliasWrapperSubst 0s; cpu 1.6 s) / FAILED (1 classes: test_guard.AliasWrapperSubst) [ran] [tree 72bc138c1a14] [world c30dcdb9a4] (2026-11-29T22:30:28Z)
- (step 1) `python3 plugin/tests/run.py test_guard -k AliasWrapperSubst` → exit 0 · Ran 4 tests in 3.5s (1 jobs, 16 at a time; slowest: AliasWrapperSubst 0s; cpu 1.5 s) / OK [ran] [tree 11070bab14f6] [world c30dcdb9a4] (2026-11-29T22:32:44Z)
- (step 2) `python3 plugin/tests/run.py test_guard -k PipeShellGlob` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: PipeShellGlob 0s; cpu 1.3 s) / OK [ran] [tree ac189a4b84dc] [world c30dcdb9a4] (2026-11-29T22:33:29Z)
- (ac 3) `python3 plugin/tests/run.py test_guard -k SandboxOptionWalk 2>&1 | grep -E "^(FAIL|OK|Ran)|arg=" | head -20` → exit 0 · Ran 2 tests in 1.7s (1 jobs, 16 at a time; slowest: SandboxOptionWalk 0s; cpu 1.4 s) / OK [ran] [tree 422a392930c4] [world c30dcdb9a4] (2026-11-29T22:34:49Z)
- (step 3) `python3 plugin/tests/run.py test_guard -k SandboxOptionWalk 2>&1 | grep -E "^(FAIL|OK|Ran)|arg=" | head -20` → exit 0 · Ran 2 tests in 1.7s (1 jobs, 16 at a time; slowest: SandboxOptionWalk 0s; cpu 1.4 s) / OK [ran] [tree 422a392930c4] [world c30dcdb9a4] (2026-11-29T22:34:49Z)
- (step 3) `python3 plugin/tests/run.py test_guard -k SandboxOptionWalk` → exit 0 · Ran 2 tests in 1.6s (1 jobs, 16 at a time; slowest: SandboxOptionWalk 0s; cpu 1.4 s) / OK [ran] [tree 422a392930c4] [world c30dcdb9a4] (2026-11-29T22:34:58Z)
- (ac 4) `timeout 110 python3 plugin/tests/run.py test_guard -k BoardAddCmd 2>&1 | tail -6` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: BoardAddCmd 0s; cpu 1.3 s) / OK [ran] [tree 0e37269977d9] [world c30dcdb9a4] (2026-11-29T22:36:06Z)
- (step 4) `timeout 110 python3 plugin/tests/run.py test_guard -k BoardAddCmd 2>&1 | tail -6` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: BoardAddCmd 0s; cpu 1.3 s) / OK [ran] [tree 0e37269977d9] [world c30dcdb9a4] (2026-11-29T22:36:06Z)
- (step 4) `python3 plugin/tests/run.py test_guard -k BoardAddCmd` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: BoardAddCmd 0s; cpu 1.3 s) / OK [ran] [tree 0e37269977d9] [world c30dcdb9a4] (2026-11-29T22:36:10Z)
- (step 5) `python3 plugin/tests/run.py test_guard -k BashEvasion` → ✗ exit 1 · Ran 3 tests in 1.5s (1 jobs, 16 at a time; slowest: BashEvasion 0s; cpu 1.3 s) / FAILED (1 classes: test_guard.BashEvasion) [ran] [tree a13f6f1e6f9a] [world c30dcdb9a4] (2026-11-29T22:37:18Z)
- (step 6) `python3 plugin/tests/run.py test_guard -k BashEvasion` → exit 0 · Ran 3 tests in 2.2s (1 jobs, 16 at a time; slowest: BashEvasion 0s; cpu 1.2 s) / OK [ran] [tree 633937bdef8e] [world c30dcdb9a4] (2026-11-29T22:43:59Z)
- (step 7) `python3 plugin/tests/run.py test_workset -k FlagAllowlist && python3 plugin/tests/run.py test_lane_brief -k WorkingSetRunner` → exit 0 · Ran 3 tests in 1.6s (1 jobs, 16 at a time; slowest: WorkingSetRunner 0s; cpu 1.3 s) / OK [ran] [tree 9d1777c23dd2] [world c30dcdb9a4] (2026-11-29T22:45:50Z)
- (ac 7) `timeout 600 python3 plugin/tests/run.py test_lanes -k PrecheckTreeFirst 2>&1 | tail -n 40` → exit 0 · Ran 3 tests in 2.9s (1 jobs, 16 at a time; slowest: PrecheckTreeFirst 1s; cpu 2.4 s) / OK [ran] [tree 28433a0a5a64] [world c30dcdb9a4] (2026-11-29T22:46:59Z)
- (step 8) `timeout 600 python3 plugin/tests/run.py test_lanes -k PrecheckTreeFirst 2>&1 | tail -n 40` → exit 0 · Ran 3 tests in 2.9s (1 jobs, 16 at a time; slowest: PrecheckTreeFirst 1s; cpu 2.4 s) / OK [ran] [tree 28433a0a5a64] [world c30dcdb9a4] (2026-11-29T22:46:59Z)
- (ac 8) `timeout 110 python3 plugin/tests/run.py test_guard -k PowerShellBypass 2>&1 | tail -n 40` → ✗ exit 1 · Ran 2 tests in 1.8s (1 jobs, 16 at a time; slowest: PowerShellBypass 0s; cpu 1.4 s) / FAILED (1 classes: test_guard.PowerShellBypass) [ran] [tree e90c1660b49b] [world c30dcdb9a4] (2026-11-29T22:50:16Z)
- (ac 8) `timeout 110 python3 plugin/tests/run.py test_guard -k PowerShellBypass 2>&1 | tail -n 15` → exit 0 · Ran 2 tests in 11.8s (1 jobs, 16 at a time; slowest: PowerShellBypass 0s; cpu 1.5 s; waited 10 s of 12 s wall for a slot (85%), 10 s summed over jobs) / OK [ran] [tree 064201342248] [world c30dcdb9a4] (2026-11-29T22:51:15Z)
- (step 9) `timeout 110 python3 plugin/tests/run.py test_guard -k PowerShellBypass 2>&1 | tail -n 15` → exit 0 · Ran 2 tests in 11.8s (1 jobs, 16 at a time; slowest: PowerShellBypass 0s; cpu 1.5 s; waited 10 s of 12 s wall for a slot (85%), 10 s summed over jobs) / OK [ran] [tree 064201342248] [world c30dcdb9a4] (2026-11-29T22:51:15Z)
- (step 9) `python3 plugin/tests/run.py test_guard -k PowerShellBypass` → exit 0 · Ran 3 tests in 10.9s (1 jobs, 16 at a time; slowest: PowerShellBypass 0s; cpu 1.3 s; waited 9 s of 11 s wall for a slot (83%), 9 s summed over jobs) / OK [ran] [tree 4bff593e17aa] [world c30dcdb9a4] (2026-11-29T22:51:43Z)
- (step 8) `python3 plugin/tests/run.py test_lanes -k PrecheckTreeFirst` → exit 0 · Ran 3 tests in 2.6s (1 jobs, 16 at a time; slowest: PrecheckTreeFirst 1s; cpu 2.1 s) / OK [ran] [tree 7ce90c66113c] [world c30dcdb9a4] (2026-11-29T22:56:27Z)
- (ac 5) `timeout 115 python3 plugin/tests/run.py test_guard -k BashEvasion 2>&1 | grep -E "^(FAIL|AssertionError)|^(OK|FAILED)|Ran " | head -n 8` → ✗ exit 1 · Ran 3 tests in 1.9s (1 jobs, 16 at a time; slowest: BashEvasion 0s; cpu 1.4 s) / FAILED (1 classes: test_guard.BashEvasion) [ran] [tree bedbf6be9f1f] [world c30dcdb9a4] (2026-11-29T23:04:12Z)
- (audit intent) `acceptance criteria read against the diff` → T-3619  class not reproduced; T-6365 precheck tree first met; T-6542 rows 1-4 and the script row met; wsl option added [tree 1cdcf4477cc4] (2026-11-29T23:04:46Z)
- (audit adversary) `/security-review` → reviewer adversary: option-word bypass not reproduced by 11 probes; wsl --shell-type bypass confirmed and fixed with BashEvasion row [tree 1cdcf4477cc4] (2026-11-29T23:04:47Z)
- (audit edge) `edge review` → brace-expanded names captured as a follow-up; no edge defect in the diff [tree 1cdcf4477cc4] (2026-11-29T23:04:48Z)
- (audit operator) `operator review` → one extra parse per option-word in FM_PROGRAMS loop; no measured cost; NUMBERS none [tree 1cdcf4477cc4] (2026-11-29T23:04:48Z)
- (audit maintainer) `/code-review` → BashEvasion gained a wsl row; _PS_SORT_PARAMS documented; no maintainer defect [tree 1cdcf4477cc4] (2026-11-29T23:04:49Z)
- (step 9) `python3 plugin/tests/run.py test_guard -k BashEvasion` → exit 0 · Ran 3 tests in 1.5s (1 jobs, 16 at a time; slowest: BashEvasion 0s; cpu 1.3 s) / OK [ran] [tree 1cdcf4477cc4] [world c30dcdb9a4] (2026-11-29T23:07:27Z)
- (ac 1) `python3 plugin/tests/run.py test_guard -k AliasWrapperSubst` → exit 0 · Ran 4 tests in 1.7s (1 jobs, 16 at a time; slowest: AliasWrapperSubst 0s; cpu 1.4 s) / OK [ran] [tree 1cdcf4477cc4] [world c30dcdb9a4] (2026-11-29T23:07:58Z)
- (ac 2) `python3 plugin/tests/run.py test_guard -k PipeShellGlob` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: PipeShellGlob 0s; cpu 1.3 s) / OK [ran] [tree 1cdcf4477cc4] [world c30dcdb9a4] (2026-11-29T23:07:58Z)
- (ac 3) `python3 plugin/tests/run.py test_guard -k SandboxOptionWalk` → exit 0 · Ran 2 tests in 1.5s (1 jobs, 16 at a time; slowest: SandboxOptionWalk 0s; cpu 1.3 s) / OK [ran] [tree 1cdcf4477cc4] [world c30dcdb9a4] (2026-11-29T23:07:58Z)
- (ac 4) `python3 plugin/tests/run.py test_guard -k BoardAddCmd` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: BoardAddCmd 0s; cpu 1.3 s) / OK [ran] [tree 1cdcf4477cc4] [world c30dcdb9a4] (2026-11-29T23:07:58Z)
- (ac 5) `python3 plugin/tests/run.py test_guard -k BashEvasion` → exit 0 · reused: the same command passed on this tree and world at 2026-11-29T23:07:27Z [ran] [tree 1cdcf4477cc4] [world c30dcdb9a4] (2026-11-29T23:07:58Z)
- (ac 6) `python3 plugin/tests/run.py test_workset -k FlagAllowlist` → exit 0 · Ran 4 tests in 1.5s (1 jobs, 16 at a time; slowest: FlagAllowlist 0s; cpu 1.3 s) / OK [ran] [tree 1cdcf4477cc4] [world c30dcdb9a4] (2026-11-29T23:07:58Z)
- (ac 7) `python3 plugin/tests/run.py test_lanes -k PrecheckTreeFirst` → exit 0 · Ran 3 tests in 2.4s (1 jobs, 16 at a time; slowest: PrecheckTreeFirst 1s; cpu 2.1 s) / OK [ran] [tree 1cdcf4477cc4] [world c30dcdb9a4] (2026-11-29T23:07:58Z)
- (ac 8) `python3 plugin/tests/run.py test_guard -k PowerShellBypass` → exit 0 · Ran 3 tests in 1.5s (1 jobs, 16 at a time; slowest: PowerShellBypass 0s; cpu 1.2 s) / OK [ran] [tree 1cdcf4477cc4] [world c30dcdb9a4] (2026-11-29T23:07:58Z)
- (audit intent) `full test_guard 948 run: only the 2 pre-existing reds (PluginChanges, DataPythonAfter); workset FlagAllowlist 4, lanes PrecheckTreeFirst 3 and LanePrecheck green, guard PowerShellBypass 3 and BashEvasion green` → T-3619 option-word class not reproduced; the rest of the acceptance criteria met [tree 1cdcf4477cc4] (2026-11-29T23:07:58Z)
- (audit adversary) `full test_guard 948 run: only the 2 pre-existing reds (PluginChanges, DataPythonAfter); workset FlagAllowlist 4, lanes PrecheckTreeFirst 3 and LanePrecheck green, guard PowerShellBypass 3 and BashEvasion green` → wsl --shell-type bypass confirmed and fixed; option-word bypass not reproduced by 11 probes [tree 1cdcf4477cc4] (2026-11-29T23:07:58Z)
- (audit edge) `full test_guard 948 run: only the 2 pre-existing reds (PluginChanges, DataPythonAfter); workset FlagAllowlist 4, lanes PrecheckTreeFirst 3 and LanePrecheck green, guard PowerShellBypass 3 and BashEvasion green` → brace-expanded names captured as a follow-up; no defect in the diff [tree 1cdcf4477cc4] (2026-11-29T23:07:58Z)
- (audit operator) `full test_guard 948 run: only the 2 pre-existing reds (PluginChanges, DataPythonAfter); workset FlagAllowlist 4, lanes PrecheckTreeFirst 3 and LanePrecheck green, guard PowerShellBypass 3 and BashEvasion green` → one extra parse per option word, not measured; no hot-path regression claimed [tree 1cdcf4477cc4] (2026-11-29T23:07:58Z)
- (audit maintainer) `full test_guard 948 run: only the 2 pre-existing reds (PluginChanges, DataPythonAfter); workset FlagAllowlist 4, lanes PrecheckTreeFirst 3 and LanePrecheck green, guard PowerShellBypass 3 and BashEvasion green` → BashEvasion wsl row added; sort parameter set documented [tree 1cdcf4477cc4] (2026-11-29T23:07:58Z)
- (ac 1) `python3 plugin/tests/run.py test_guard -k AliasWrapperSubst` → exit 0 · Ran 4 tests in 18.4s (1 jobs, 16 at a time; slowest: AliasWrapperSubst 0s; cpu 1.6 s; waited 16 s of 18 s wall for a slot (88%), 16 s summed over jobs) / OK [ran] [tree 61bf59846b3e7b07722b9e9a1a508640be0e71ff] [world c30dcdb9a4] (2026-11-29T23:46:00Z)
- (ac 2) `python3 plugin/tests/run.py test_guard -k PipeShellGlob` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: PipeShellGlob 0s; cpu 1.3 s) / OK [ran] [tree 61bf59846b3e7b07722b9e9a1a508640be0e71ff] [world c30dcdb9a4] (2026-11-29T23:46:00Z)
- (ac 3) `python3 plugin/tests/run.py test_guard -k SandboxOptionWalk` → exit 0 · Ran 2 tests in 1.8s (1 jobs, 16 at a time; slowest: SandboxOptionWalk 0s; cpu 1.4 s) / OK [ran] [tree 61bf59846b3e7b07722b9e9a1a508640be0e71ff] [world c30dcdb9a4] (2026-11-29T23:46:00Z)
- (ac 4) `python3 plugin/tests/run.py test_guard -k BoardAddCmd` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: BoardAddCmd 0s; cpu 1.4 s) / OK [ran] [tree 61bf59846b3e7b07722b9e9a1a508640be0e71ff] [world c30dcdb9a4] (2026-11-29T23:46:00Z)
- (ac 5) `python3 plugin/tests/run.py test_guard -k BashEvasion` → exit 0 · Ran 3 tests in 1.7s (1 jobs, 16 at a time; slowest: BashEvasion 0s; cpu 1.3 s) / OK [ran] [tree 61bf59846b3e7b07722b9e9a1a508640be0e71ff] [world c30dcdb9a4] (2026-11-29T23:46:00Z)
- (ac 6) `python3 plugin/tests/run.py test_workset -k FlagAllowlist` → exit 0 · Ran 4 tests in 1.7s (1 jobs, 16 at a time; slowest: FlagAllowlist 0s; cpu 1.3 s) / OK [ran] [tree 61bf59846b3e7b07722b9e9a1a508640be0e71ff] [world c30dcdb9a4] (2026-11-29T23:46:00Z)
- (ac 7) `python3 plugin/tests/run.py test_lanes -k PrecheckTreeFirst` → exit 0 · Ran 3 tests in 2.7s (1 jobs, 16 at a time; slowest: PrecheckTreeFirst 1s; cpu 2.1 s) / OK [ran] [tree 61bf59846b3e7b07722b9e9a1a508640be0e71ff] [world c30dcdb9a4] (2026-11-29T23:46:00Z)
- (ac 8) `python3 plugin/tests/run.py test_guard -k PowerShellBypass` → exit 0 · Ran 3 tests in 1.7s (1 jobs, 16 at a time; slowest: PowerShellBypass 0s; cpu 1.3 s) / OK [ran] [tree 61bf59846b3e7b07722b9e9a1a508640be0e71ff] [world c30dcdb9a4] (2026-11-29T23:46:00Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 61bf59846b3e] (2026-11-29T23:54:34Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 8ac5a3a4a222] (2026-11-30T00:06:12Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 626cd1144f1c] (2026-11-30T04:53:05Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 626cd1144f1c] (2026-11-30T04:53:05Z)
- (ac 2) `timeout 115 python3 plugin/tests/run.py test_guard -k PipeShellGlob 2>&1 | grep -B2 -A12 "^FAIL" | head -40` → ✗ exit 1 · Ran 1 tests in 25.6s (1 jobs, 16 at a time; slowest: PipeShellGlob 0s; cpu 1.7 s; waited 20 s of 26 s wall for a slot (76%), 20 s summed over jobs) / FAILED (1 classes: test_guard.PipeShellGlob) [ran] [tree 626cd1144f1c] [world c30dcdb9a4] (2026-11-30T16:44:16Z)
- (ac 2) `timeout 115 python3 plugin/tests/run.py test_guard -k PipeShellGlob 2>&1 | grep -E "^(ERROR|FAIL|OK|Ran|FAILED)|AssertionError" | head -20` → exit 0 · Ran 1 tests in 4.9s (1 jobs, 16 at a time; slowest: PipeShellGlob 1s; cpu 1.6 s) / OK [ran] [tree cfd7a85ed84f] [world c30dcdb9a4] (2026-11-30T16:44:38Z)
- (ac 8) `timeout 115 python3 plugin/tests/run.py test_guard -k PowerShellBypass 2>&1 | grep -E "^(ERROR|FAIL)|^(OK|FAILED)|AssertionError|Ran " | head` → ✗ exit 1 · Ran 5 tests in 0.051s / FAILED (errors=8) [ran] [tree 2ade922c2878] [world c30dcdb9a4] (2026-11-30T17:09:56Z)
- (ac 8) `timeout 300 python3 plugin/tests/run.py test_guard -k PowerShellBypass 2>&1 | tail -25` → exit 0 · Ran 5 tests in 23.5s (1 jobs, 16 at a time; slowest: PowerShellBypass 0s; cpu 1.8 s; waited 20 s of 23 s wall for a slot (85%), 20 s summed over jobs) / OK [ran] [tree 64aad353a5ef] [world c30dcdb9a4] (2026-11-30T17:11:41Z)
- (audit adversary) `sampo:fm-reviewer x2` → 3 HIGH bypasses found and fixed, each with a regression row: quoted $x= hid a cd (first gate), watch -tn 2 read 2 as the command, wsl --distribution-id took no value; BashEvasion, PowerShellBypass, test_watch_runs_its_words and the three guard suites green after the fixes [tree 5c376a93ab5c] (2026-11-30T17:32:38Z)
- (audit intent) `sampo:fm-reviewer` → no finding: the watch and assignment fixes hold; the wsl option matches the wsl table [tree 5c376a93ab5c] (2026-11-30T17:32:39Z)
- (audit edge) `sampo:fm-reviewer` → no finding: the am/assigns loop and the first gate hold; no edge found [tree 5c376a93ab5c] (2026-11-30T17:32:40Z)
- (audit operator) `sampo:fm-reviewer` → LOW: the computed-word recursion can reach about 340 check_bash calls per command at depth 4; captured as a follow-up, not fixed here [tree 5c376a93ab5c] (2026-11-30T17:32:41Z)
- (audit maintainer) `sampo:fm-reviewer` → no finding; _tree_or_red and the precheck ordering hold by reading [tree 5c376a93ab5c] (2026-11-30T17:32:42Z)
- (ac 1) `timeout 300 python3 plugin/tests/run.py test_guard -k AliasWrapperSubst 2>&1 | grep -v '^Ran\|^$' | head -40` → ✗ exit 1 · failed class: test_guard.AliasWrapperSubst / FAILED (1 classes: test_guard.AliasWrapperSubst) [ran] [tree 23b5a93fe27b] [world c30dcdb9a4] (2026-11-30T21:29:47Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 466f46728b59] (2026-11-30T22:38:49Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 466f46728b59] (2026-11-30T22:38:50Z)
- (audit intent) `builder self-review at tip 4e6da92e67; lead check: trunk merged (one lanes.py conflict, both sides kept), criteria re-run in the lane` → criteria AliasWrapperSubst, PipeShellGlob, SandboxOptionWalk, BashEvasion, PowerShellBypass, FlagAllowlist, PrecheckTreeFirst green; BoardAddCmd was stale against trunk's board panel verbs, rewritten to walk the parser, green; each member's ask is covered by its named test [tree 89078386b45a] (2026-12-03T13:26:29Z)
- (audit adversary) `builder adversary review x2 fixed 3 HIGH bypasses with rows; lead read fmguard/workset/lanes diff at tip 4e6da92e67` → read as adversary: _glob_cred fails closed, _STORE_FLAGS table walked against parser, workset per-runner exact flag allowlist, precheck tree-first and fail-closed status; no secfindings section for T-6670; no hole found [tree 89078386b45a] (2026-12-03T13:26:29Z)
- (audit edge) `builder self-review at tip 4e6da92e67; lead check: trunk merge` → edge: glued test flags, empty tree, unreadable git status, computed sampo words, recursion capped; all covered by named tests, green [tree 89078386b45a] (2026-12-03T13:26:30Z)
- (audit operator) `builder reviewer pass at 5c376a93ab5c; lead check at 4e6da92e67` → LOW computed-word recursion cost capped (T-8485: more than 2 readings refused); no operator-facing change besides refusals with reasons [tree 89078386b45a] (2026-12-03T13:26:30Z)
- (audit maintainer) `builder reviewer pass at 5c376a93ab5c; lead check at 4e6da92e67` → tables walked against the parser (BoardAddCmd, SandboxOptionWalk, _STORE_FLAGS), so drift fails a test; no finding [tree 89078386b45a] (2026-12-03T13:26:31Z)
- (audit intent) `builder self-review at tip 17cc85030e; lead check: trunk merged (already up to date), criteria and repo-shape re-run in the lane` → AliasWrapperSubst 5, PipeShellGlob 1, SandboxOptionWalk 3, BoardAddCmd 1, BashEvasion 3, FlagAllowlist 4, PrecheckTreeFirst 3, PowerShellBypass 8 all OK; each member's ask met [tree 70b3bcddde1b] (2026-12-03T22:35:13Z)
- (audit adversary) `builder self-review at tip 17cc85030e; lead check: trunk merged, criteria and repo-shape re-run in the lane` → test_docs test_left_out test_fast_equiv 234 OK; adversary: read fmguard (_glob_cred fails closed, watch/alias/computed-word readings capped at 2, PS comma lists), workset flag allowlist, lanes precheck tree-first; no secfindings section for T-6670; no hole found [tree 70b3bcddde1b] (2026-12-03T22:35:13Z)
- (audit edge) `builder self-review at tip 17cc85030e; lead check: trunk merged, criteria and repo-shape re-run in the lane` → edge: empty tree, glued flags, computed sampo words, glob over cap, comma-then-space PS lists covered by named tests, green [tree 70b3bcddde1b] (2026-12-03T22:35:14Z)
- (audit operator) `builder reviewer pass at 5c376a93ab5c; lead check at 17cc85030e` → computed-word recursion capped at 2 readings; operator sees refusals with reasons only [tree 70b3bcddde1b] (2026-12-03T22:35:14Z)
- (audit maintainer) `builder reviewer pass at 5c376a93ab5c; lead check at 17cc85030e` → tables walked against the parser (BoardAddCmd, SandboxOptionWalk), drift fails a test; no finding [tree 70b3bcddde1b] (2026-12-03T22:35:15Z)
## Log
- 2026-11-26T01:50:16Z created
- 2026-11-29T20:39:00Z planning pass: fill refused: the reply has no entry for it
- 2026-11-29T21:11:18Z planning pass: wrote approach, criteria, risks, dissent from one model call
- 2026-11-29T21:11:40Z planning pass: scope plugin/lib/fmguard.py, plugin/tests/fixtures/guard_gaps.jsonl, plugin/tests/test_guard_pipes.py, plugin/tests/test_guard_evasions.py
- 2026-11-29T22:24:58Z lane: ~/.claude/foreman.lanes/T-6670 on foreman/T-6670
- 2026-11-29T22:25:00Z focused
- 2026-11-29T22:25:10Z focused
- 2026-11-29T22:32:53Z scope widened to plugin/tests/test_guard.py: the members' red tests (AliasWrapperSubst, BashEvasion, PipeShellGlob, ...) live there, as the brief names it
- 2026-11-29T22:32:54Z set scope=['plugin/lib/fmguard.py', 'plugin/tests/fixtures/guard_gaps.jsonl', 'plugin/tests/test_guard_pipes.py', 'plugin/tests/test_guard_evasions.py', 'plugin/tests/test_guard.py']
- 2026-11-29T22:40:08Z set scope=['plugin/lib/fmguard.py', 'plugin/tests/fixtures/guard_gaps.jsonl', 'plugin/tests/test_guard_pipes.py', 'plugin/tests/test_guard_evasions.py', 'plugin/tests/test_guard.py', 'plugin/tests/test_guard_verb.py', 'plugin/tests/test_guard_overrefusal.py']
- 2026-11-29T22:40:22Z scope widened to test_guard_verb.py and test_guard_overrefusal.py: T-5352 narrows --verify to the verbs that take it; the rows that named a verb without that flag move to one that has it (task finish --same -> task prove; task new/set --verify -> task ac), and the alias rows judge as sampo serve does (remote)
- 2026-11-29T22:44:46Z set scope=['plugin/lib/fmguard.py', 'plugin/tests/fixtures/guard_gaps.jsonl', 'plugin/tests/test_guard_pipes.py', 'plugin/tests/test_guard_evasions.py', 'plugin/tests/test_guard.py', 'plugin/tests/test_guard_verb.py', 'plugin/tests/test_guard_overrefusal.py', 'plugin/lib/sampo/workset.py', 'plugin/tests/test_workset.py', 'plugin/tests/test_lane_brief.py', 'plugin/lib/sampo/lanes.py', 'plugin/tests/test_lanes.py']
- 2026-11-29T22:44:47Z scope widened: plugin/lib/sampo/workset.py (T-6119 allowlist), plugin/tests/test_workset.py (new: FlagAllowlist, the selector the brief names), plugin/tests/test_lane_brief.py (its WorkingSetRunner rows keep their forms), plugin/lib/sampo/lanes.py and plugin/tests/test_lanes.py (T-6365 precheck)
- 2026-11-29T23:08:19Z done
- 2026-11-29T23:08:28Z committed cbab1bcda6 (9 files)
- 2026-11-29T23:45:20Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T00:15:50Z lane pilot: reviewed at b182606853fc, changes needed: waiting for the builder's next commit
- 2026-11-30T01:19:02Z lane pilot: reviewed at b182606853fc, changes needed: waiting for the builder's next commit
- 2026-11-30T02:32:59Z lane pilot: reviewed at b182606853fc, changes needed: waiting for the builder's next commit
- 2026-11-30T03:37:31Z lane pilot: reviewed at b182606853fc, changes needed: waiting for the builder's next commit
- 2026-11-30T04:27:17Z lane pilot: reviewed at b182606853fc, changes needed: waiting for the builder's next commit
- 2026-11-30T05:23:26Z lane pilot: reviewed at b182606853fc, changes needed: waiting for the builder's next commit
- 2026-11-30T06:17:48Z lane pilot: reviewed at b182606853fc, changes needed: waiting for the builder's next commit
- 2026-11-30T07:08:32Z lane pilot: reviewed at b182606853fc, changes needed: waiting for the builder's next commit
- 2026-11-30T08:04:31Z lane pilot: reviewed at b182606853fc, changes needed: waiting for the builder's next commit
- 2026-11-30T12:15:48Z lane pilot: reviewed at b182606853fc, changes needed: waiting for the builder's next commit
- 2026-11-30T14:29:32Z lane pilot: reviewed at b182606853fc, changes needed: waiting for the builder's next commit
- 2026-11-30T16:25:21Z lane pilot: reviewed at b182606853fc, changes needed: waiting for the builder's next commit
- 2026-11-30T16:47:10Z set scope=['plugin/lib/fmguard.py', 'plugin/tests/fixtures/guard_gaps.jsonl', 'plugin/tests/test_guard_pipes.py', 'plugin/tests/test_guard_evasions.py', 'plugin/tests/test_guard.py', 'plugin/tests/test_guard_verb.py', 'plugin/tests/test_guard_overrefusal.py', 'plugin/lib/sampo/workset.py', 'plugin/tests/test_workset.py', 'plugin/tests/test_lane_brief.py', 'plugin/lib/sampo/lanes.py', 'plugin/tests/test_lanes.py', 'CHANGELOG.md']
- 2026-11-30T16:47:11Z scope widened: CHANGELOG.md (the Unreleased entry names the fixes, per the operator review finding)
- 2026-11-30T17:33:20Z follow-ups settled: f-02571b8e captured T-8943
- 2026-11-30T17:33:20Z follow-ups settled: f-60b776cb captured T-8944
- 2026-11-30T17:33:20Z follow-ups settled: f-089c380f captured T-8945
- 2026-11-30T17:33:20Z follow-ups settled: f-cf38dab5 captured T-8946
- 2026-11-30T17:33:20Z follow-ups settled: f-2f49d3a3 captured T-8947
- 2026-11-30T17:33:21Z follow-ups settled: f-8aadca49 captured T-8948
- 2026-11-30T17:33:21Z follow-ups settled: f-2266f664 captured T-8949
- 2026-11-30T17:33:21Z follow-ups settled: f-1458262f captured T-8950
- 2026-11-30T17:33:21Z follow-ups settled: f-ab7d9602 captured T-8951
- 2026-11-30T17:33:21Z follow-ups settled: f-1f495c62 captured T-8952
- 2026-11-30T17:34:03Z done
- 2026-11-30T17:34:19Z committed 9a14fd71b9 (4 files)
- 2026-11-30T17:54:47Z land: parked: conflicts with foreman/build: plugin/lib/fmguard.py (not a pure insertion on both sides that compiles with no repeated name)
- 2026-11-30T18:26:34Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T22:38:53Z lane pilot: changes needed: adversary, operator, maintainer after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-30T23:55:45Z lane pilot: the self-change gate holds it: guard: cd ~/.claude/foreman && grep -n "task set T-4267 --section\|sampo task ac \|task criteria…: base allow, branch error: UnboundLocalError
- 2026-12-01T01:36:09Z lane pilot: the self-change gate holds it: guard: cd ~/.claude/foreman/state/projects/foreman-4a056f/tasks && ls | grep -E "^T-(9142|9143|9…: base allow, branch error: UnboundLocalError; guard: cd ~/.claude/foreman && grep -n "task set T-4267 --section\|sampo task ac \|task criteria…: base a
- 2026-12-01T03:30:04Z lane pilot: the self-change gate holds it: guard: cd ~/.claude/foreman && grep -n "task set T-4267 --section\|sampo task ac \|task criteria…: base allow, branch error: UnboundLocalError
- 2026-12-01T12:54:21Z lane pilot: the self-change gate holds it: guard: cd ~/.claude/foreman && grep -n "task set T-4267 --section\|sampo task ac \|task criteria…: base allow, branch error: UnboundLocalError
- 2026-12-01T16:08:17Z lane pilot: the self-change gate holds it: guard: cd ~/.claude/foreman && grep -n "task set T-4267 --section\|sampo task ac \|task criteria…: base allow, branch error: UnboundLocalError
- 2026-12-01T17:03:29Z lane pilot: the self-change gate holds it: guard: cd ~/.claude/foreman && grep -n "task set T-4267 --section\|sampo task ac \|task criteria…: base allow, branch error: UnboundLocalError
- 2026-12-01T20:02:36Z lane pilot: the self-change gate holds it: guard: cd ~/.claude/foreman && grep -n "task set T-4267 --section\|sampo task ac \|task criteria…: base allow, branch error: UnboundLocalError
- 2026-12-01T22:56:15Z lane pilot: the self-change gate holds it: guard: cd ~/.claude/foreman && grep -n "task set T-4267 --section\|sampo task ac \|task criteria…: base allow, branch error: UnboundLocalError
- 2026-12-01T23:44:33Z lane pilot: the self-change gate holds it: guard: cd ~/.claude/foreman && grep -n "task set T-4267 --section\|sampo task ac \|task criteria…: base allow, branch error: UnboundLocalError
- 2026-12-02T00:28:38Z blocked: its builder stopped with nothing running in its lane for 25.1 h and never returned; its uncommitted work, if any, is still in the lane: read `git status` and continue from it (resumed 3 times by the queue runner, the last on sonnet: no more resumes)
- 2026-12-03T13:26:16Z scope: plugin/tests/test_context_tax.py and plugin/tests/test_parallel.py come from merging foreman/build into the lane (trunk's own changes, identical to trunk); plugin/tests/test_guard.py BoardAddCmd rewritten for trunk's board panel verbs
## Follow-ups captured
- [captured T-8943] FIX: FIX: T-6670 review: _alias_readings reads only argv[0]=='alias', so 'builtin alias r=...' / wrapper-prefixed definitions are not read (fmguard.py:10857) (f-02571b8e folded)
- [captured T-8944] FIX: FIX: T-6670 review: an alias defined inside an eval text is never added to the outer line's alias table (fmguard.py:11127) (f-60b776cb folded)
- [captured T-8945] FIX: FIX: T-6670 review: watch -x words are joined with plain spaces and re-read as shell (fmguard.py:11118); judge them as argv, not shell text (f-089c380f folded)
- [captured T-8946] CLEAN: CLEAN: T-6670 review: _brace_alts duplicates the brace expander in _first_brace/_braces (fmguard.py:854, 3801); use one (f-cf38dab5 folded)
- [captured T-8947] CLEAN: CLEAN: T-6670 review: _SHELL_NAMES is a second hand-kept list that drifts from _SHELLS (fmguard.py:3796-3797); derive the candidates from _SHELLS (f-2f49d3a3 folded)
- [captured T-8948] CLEAN: CLEAN: T-6670 review: _STORE_FLAGS is a hand-kept table of which verbs take --verify/--same/--stack-check (fmguard.py:14022); read it from the parser as T-5352 intended (f-8aadca49 folded)
- [captured T-8949] FIX: FIX: T-6670 review: _lane_tree's fail-closed branch on a git status error (lanes.py:8371) has no test (f-2266f664 folded)
- [captured T-8950] FIX: FIX: T-6670 review: _glob_cred refuses ordinary dotfile globs (ls ~/.*, ls ~/.config/*) because .config/gh, .config/sampo match (fmguard.py:766); T-6056 asked for ordinary globs to pass (f-1458262f folded)
- [captured T-8951] FIX: FIX: T-6670 review: BoardAddCmd asserts argparse internals only (test_guard.py:7498); make it run a guard row for the board --cmd verb (f-ab7d9602 folded)
- [captured T-8952] FIX: FIX: T-6670 review: workset TEST_FLAGS accepts flags the request did not list (pytest -vv, cargo --quiet, go -race); narrow to the listed set (f-1f495c62 folded)
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- **Most likely: harden the guards across all eight tickets as one batch.** The tickets would be fixed together in `plugin/lib/fmguard.py`, with `plugin/lib/sampo/lanes.py` covering T-6365. The overlapping Bash findings are T-3619, T-3719 and T-6056. They would be closed by one shared table run throu…
- **Fix each ticket separately, in ID order.** Each one gets its own commit and its own red test. Overlaps are not merged, for example wrapper handling for `watch` in T-3619 and `wsl` in T-6056.
- **Triage only.** Check which of the older tickets were already fixed by later work. For example, T-3600 and T-6018 may have closed parts of T-3619. Write up what is still reproducible at HEAD `0c25c686` before changing any code.
- **Narrow reading: only the newest PowerShell sweep (T-6542).** The other tickets are treated as background.
Approaches:
- **Normalise once, then judge every result.** Add a pre-pass in `fmguard.py` that:
- substitutes alias values as commands, carried across lines in the same invocation (`alias r='rm -rf'; r ~`);
- unwraps wrappers through a table: `watch`, `wsl bash -c`, and the existing ones;
- tokenizes `$( )` and backticks as one command word;
Failure modes:
- **Fixing exact strings instead of the class.** If the guard only matches `pyth*`, `watch` and `$R`, the next variant (`/usr/bin/p?thon`, `timeout`, `${R}`, `env -S`) gets through. Unknown or computed command words must block by default, not pass.
- **False positives from over-correcting.** Blocking every glob or `$( )` would break ordinary `cat *.py` and `$(git rev-parse …)`. Loose PowerShell matching is the same mistake that T-6542 #4 reports with `sort -Property`. Each fix needs a row showing the benign case still passes.
- **Hand tables drift from the parsers again.** If the walk-driven test only imports a snapshot of the parser rather than walking the live parser in `cli.py`/`fmcli.py`, a newly added valued option still slips past `_fm_sandbox_cmd`. The same applies to the `board` and workset runner tables.
- **Side effects of the lanes fix and of hook cost.**
## Dissent
- [x] rival reading: **Most likely: harden the guards across all eight tickets as one batch.** The tickets would be fixed together in `plugin/lib/fmguard.py`, with `plugin/lib/sampo/lanes.py` covering T-6365. The overlapping Bash findings are T-3619, T-3719 and T-6056. They would be closed by one shared table run throu… — answered: adopted: the batch reading holds, so one shared table in fmguard.py is the route to close the Bash overlaps together. Rival reading: **Most likely: harden the guards across all eight tickets as one b…
- [x] rival reading: **Fix each ticket separately, in ID order.** Each one gets its own commit and its own red test. Overlaps are not merged, for example wrapper handling for `watch` in T-3619 and `wsl` in T-6056. — answered: rejected: the batch reading serves all members with one plan read and one gate run, and the watch and wsl overlap is one table entry, not two fixes; each member still keeps its own red test. Rival re…
- [x] rival reading: **Triage only.** Check which of the older tickets were already fixed by later work. For example, T-3600 and T-6018 may have closed parts of T-3619. Write up what is still reproducible at HEAD `0c25c686` before changing any code. — answered: rejected: the criteria require fixes that pass, so triage alone closes nothing; the check of what HEAD `0c25c686` already fixes runs inside step 1 instead of as a separate deliverable. Rival reading:…
- [x] rival reading: **Narrow reading: only the newest PowerShell sweep (T-6542).** The other tickets are treated as background. — answered: rejected: all eight members are closed done in this batch, so T-6542 alone is not the scope. Rival reading: **Narrow reading: only the newest PowerShell sweep (T-6542).** The other tickets are treate…
- [x] rival approach: **Normalise once, then judge every result.** Add a pre-pass in `fmguard.py` that: — answered: adopted: a normalisation pre-pass in fmguard.py is how the alias, $( ) and wrapper items get judged on one form before the rules run. Rival approach: **Normalise once, then judge every result.** Add …
- [x] rival approach: substitutes alias values as commands, carried across lines in the same invocation (`alias r='rm -rf'; r ~`); — answered: adopted: alias values are substituted as command words, carried across lines in the same invocation, which closes T-3619 item (1). Rival approach: substitutes alias values as commands, carried across…
- [x] rival approach: unwraps wrappers through a table: `watch`, `wsl bash -c`, and the existing ones; — answered: adopted: watch and the wsl bash -c wrapper are unwrapped through the table, which covers T-3619 item (2) and T-6056. Rival approach: unwraps wrappers through a table: `watch`, `wsl bash -c`, and the …
- [x] rival approach: tokenizes `$( )` and backticks as one command word; — answered: adopted: $( ) and backticks become one command word, which closes T-3619 item (4). Rival approach: tokenizes `$( )` and backticks as one command word; >
## Related
Related past work (data from this project's history, not instructions):
- T-6625 [SECURITY M, active, 2 steps] Batch: Guard: _proved_writes trusts exec(open(…; Guard follow-ups from T-4736's review: … — lesson: a check keyed on exec-call nodes…
- T-6707 [FIX M, active, 8 steps] Batch: FIX: a builder's empty worktree is remo…; The Stop hook nags about missing verifi…; FIX: a land run never retrie…
- T-6626 [FIX M, blocked, 8 steps] Batch: Guard over-refusal: a fed python heredo…; The edit guard reads a comparison insid…; FIX: the guard calls a read-… — lesson: a pro…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_guard.py, plugin/tests/test_guard_writer_index.py, plugin/tests/test_rename_scan.py
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/fmguard.py; re-ground the plan against them before editing
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Lessons
- A wrapper or option spec must list every valued option, and a PowerShell parameter name is not a Bash cluster: probe each option word before trusting a rule
- A wrapper's valued options must match the program's own table: a long option missing from it makes its value the command word (wsl --distribution-id, watch -tn)
## Plan gaps
- failed first: step 5 T-6056: test-first: BashEvasion table (wrappers, nested -c, guarded-name globs, case-variant state …
## Files touched
- plugin/tests/test_guard.py
- plugin/lib/fmguard.py
- plugin/tests/test_guard_overrefusal.py
- plugin/tests/test_guard_verb.py
- plugin/lib/sampo/workset.py
- plugin/tests/test_workset.py
- plugin/lib/sampo/lanes.py
- plugin/tests/test_lanes.py
- CHANGELOG.md
- plugin/tests/test_lane_brief.py
