---
id: T-8383
type: FIX
tier: M
status: active
priority: urgent
scope: [plugin/lib/fmguard.py, plugin/lib/sampo/callcards.py, plugin/tests/test_callcards.py, plugin/tests/test_guard_hardening.py]
depends_on: []
source: discovered
created: 2026-11-29T23:27:10Z
updated: 2026-12-04T00:20:36Z
asked: derived
batch: [T-7058, T-7229, T-7230, T-7328, T-7695, T-7989, T-8036, T-8182]
inferred_deps: [T-5001, T-6678, T-8155]
inferred_why: T-5001: named in its request; T-6678: named in its request; T-8155: named in its request
rival_at: 2026-12-02T02:31:45Z
rival_split: true
builder_model: haiku
lane_branch: worktree-wf_4ccf9b8e-ff2-142
base: edfdf46c8314fb0fd09d10b4fb57d0263822e213
base_tree: e7c9c1531afd618580bcf1a82cb45749b7ac1752
predict_minutes: 48
predict_attempts: 1
plan0_at: 2026-12-02T08:54:52Z
plan0_scope: [plugin/lib/fmguard.py, plugin/lib/sampo/callcards.py, plugin/tests/test_callcards.py, plugin/tests/test_guard_hardening.py]
base_note: Calibration: this plan states Choice 65% where FIX M closes (506) held on the first finish 91% of the time: 26 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
builder_returned: 2026-12-02T09:58:44Z
returned_tip: d9d4f2187a384ca43a1f5f8d65c25d082bdf82dd
verify_gaps: []
pilot_for: 2026-12-02T09:58:44Z
pilot_reason: a private term (sampo private list) or a secrets-file value is in commit d547c679 and file plugin/tests/test_guard_hardening.py (lines plugin/tests/test_guard_hardening.py:506); left out: redact it in the lane and amend the commits that carry it, then land it again
pilot_done_at: 2026-12-03T03:45:18Z
pilot_exc_tip: d9d4f2187a384ca43a1f5f8d65c25d082bdf82dd
pilot_exc_tries: 3
pilot_exc_code: 689ba8f5e534
pilot_exc_at: 2026-12-03T03:45:18Z
pilot_done_for: 2026-12-02T09:58:44Z
pilot_done_tip: d9d4f2187a384ca43a1f5f8d65c25d082bdf82dd
pilot_outcome: exception
builder: 2026-12-03T15:03:12Z
builder_proc: archbox-hardened|pid:[4026531836]|4374|1448734
lane: ~/.claude/foreman/.claude/worktrees/wf_4ccf9b8e-ff2-142
lane_started: 2026-12-03T15:05:54Z
reviewed_tip: e8c0d67915f9b00a0b6385d6c5922eed665f8e71
ptier: risky
ptier_why: sensitive: plugin/lib/fmguard.py, plugin/tests/test_guard_hardening.py; hook, guard, schema or migration path: plugin/lib/fmguard.py, plugin/tests/test_guard_hardening.py
accepted_tip: e8c0d67915f9b00a0b6385d6c5922eed665f8e71
accepted_at: 1796343636.4
---
# Batch: Sampo card suggest outside a git worktr…; Sampo card suggest --json: json.dumps e…; Sampo card suggest counts un…
## Raw request
> T-7058: FIX: sampo card suggest outside a git worktree walks the whole cwd: the 100k cap is per directory and .gitignore is lost; refuse with 'not a git worktree' (callcards.py:587-593)
> T-7229: sampo card suggest --json: json.dumps escapes non-ASCII, so ten 60-character non-ASCII purposes break the 2 KB bound (callcards.py:2312); emit ensure_ascii=False with a byte cap and a test
> (a follow-up captured on T-5658)
> T-7230: sampo card suggest counts untracked, non-ignored files, but the request says tracked files (callcards.py:581 via repo_files); decide and test the tracked-only rule for suggest
> (a follow-up captured on T-5658)
> T-7328: FIX: guard sweep: a glob or $ in the verb or panel word of other FM_CMD_FLAGS verbs (task, capture, ship, goal) is read as grantable system, not self-authorize (T-5001 review)
> T-7695: FIX: the state-moving Bash guard refuses the test runner's own command (python3 plugin/tests/run.py test_run_cache, no TMPDIR set in the shell) with 'this command sets TMPDIR and runs Sampo's code', so no sampo run worker can run its tests (T-6678 blocked on it). Repro: the bare command from the lane root, no pipe, no cd. Expected: the runner's own command passes Rule A as its docstring says (state_env_run, plugin/lib/fmguard.py:8617).
> T-7989: FIX: guard false positive: a background test run whose stdout redirects into the harness scratchpad (/tmp/claude-1000/...) is refused as 'sets TMPDIR and runs Sampo's code' though nothing sets TMPDIR; the guard should read an actual TMPDIR= assignment, not a path under the temp folder
> T-8036: FIX: guard false positive: during a running land, a builder's 'env -C <lane worktree> git commit …' is refused as a main-checkout commit while 'git -C <lane worktree> commit …' passes; the commit-target reader should take env's -C/--chdir directory as the cwd (T-8029's builder could not commit)
> T-8182: FIX: the state guard blocks ./plugin/bin/sampo (a Python launcher) as 'a name built at run time': fmguard _state_read (line ~8498, reached from the path-program call at ~8598) walks a non-shell-shebang script's text as shell, so Python like == [...] reads as a computed name (line ~8521). Fix: skip _state_walk when _shebang_interp(head) names a non-shell interpreter, keeping Rule A and _state_code; test in test_guard (StateEnv): ./plugin/bin/sampo next gives no finding, a sh-shebang script setting FOREMAN_STATE still names it. Touches the same function as T-8155: build on top of it. Guard change: adversary review.
## Interpretation
Reading 1 (chosen): one batch lane for the eight FIX members, each with its own criteria and commit, in member order; five guard members share plugin/lib/fmguard.py and three card members share plugin/lib/sampo/callcards.py. Reading 2 (ruled out): one root cause for all guard tickets. Ruled out because the readers are separate functions with separate messages (state_env_run at fmguard.py:9278 with its TMPDIR exclusion at 9314; _state_read at fmguard.py:8747 with its walk at 8795), so one tokenizer fix has no shared root. T-7230 is decided as tracked-only for suggest alone.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-7058: card suggest outside a git worktree refuses with not a git worktree — verify with `python3 plugin/tests/run.py test_callcards -k suggest_outside_worktree`
- [ ] T-7229: card suggest --json keeps ten 60-character non-ASCII purposes inside the 2 KB bound, counted in UTF-8 bytes — verify with `python3 plugin/tests/run.py test_callcards -k suggest_json_ascii_cap`
- [ ] T-7230: card suggest counts tracked files only; check_inputs keeps the untracked list — verify with `python3 plugin/tests/run.py test_callcards -k suggest_tracked_only`
- [ ] T-7328: a glob or dollar in another FM_CMD_FLAGS verb word is not read as grantable system — verify with `python3 plugin/tests/run.py test_guard_hardening -k sweep_flag_verb_words`
- [ ] T-7695: the bare test runner command without TMPDIR set passes the state guard — verify with `python3 plugin/tests/run.py test_guard_hardening -k runner_command_no_tmpdir`
- [ ] T-7989: a background test run redirected into the harness scratchpad is not refused as a TMPDIR assignment — verify with `python3 plugin/tests/run.py test_guard_hardening -k scratchpad_redirect_not_tmpdir`
- [ ] T-8036: env -C lane worktree git commit is read as a commit in the lane worktree — verify with `python3 plugin/tests/run.py test_guard_hardening -k env_chdir_commit_target`
- [ ] T-8182: ./plugin/bin/sampo, a Python launcher, passes the state guard — verify with `python3 plugin/tests/run.py test_guard_hardening -k python_launcher_state_read`
## Non-goals
## Approach (options → choice → why)
1) use what exists: fix each reader where it already is: callcards _listing (callcards.py:591) and the suggest verb (2613-2625) for T-7058, T-7229, T-7230; the TMPDIR reader in state_env_run (fmguard.py:9278-9316) for T-7695 and T-7989; the env -C commit target (fmguard.py:7130-7138) for T-8036; _state_read's shebang skip (fmguard.py:8747-8795) for T-8182; the FM_CMD_FLAGS sweep (fmguard.py:14206-14225) for T-7328. Likely outcome: small diffs beside existing tests. Fails if: the TMPDIR reader accepts a quoted temp-folder path as an assignment, so the runner stays blocked or the guard weakens. 2) do less: fix the callcards cluster (T-7058, T-7229, T-7230) and the two runner false positives (T-7695, T-7989); file T-7328, T-8036 and T-8182 as follow-ups. Likely outcome: four members closed, three filed. Fails if: the filed guard members stay red on trunk and the batch is refused again. 3) measure first: record the guard refusal count on the repro commands before and after each change, then choose the order. Likely outcome: the counts set the order of the guard members. Fails if: the counts are noise on this machine. Choice 1 (65%): each member already names its reader and its red test, so the cheapest proof is the test pair; option 3's counts are taken inside step 3 of option 1.
## Risks and rollback
The Bash guard runs before every command in Sampo, so loosening a reader lets state-moving commands pass and tightening it refuses legitimate builder commands. Each change needs the existing guard cases (plugin/tests/test_guard*.py) to stay green, and T-8182 must keep Rule A for Python launchers. The card-suggest walk change alters what files a suggestion sees, so the tracked-only rule needs a test that fails on the old walk. Rollback: revert the lane's merge commit; each member is a separate commit inside the batch so one member can be reverted alone.
Blast radius (sampo graph blast): co-changes plugin/tests/test_guard.py, plugin/tests/test_guard_sampo.py, plugin/lib/sampo/hooks.py, CHANGELOG.md, plugin/tests/test_guard_overrefusal.py; past FIXes T-3538, T-6668, T-6689, T-8406, T-8892.
## Execution prompt
## Steps
1. [x] Red first on the repro fixtures: a plain folder outside any repo (T-7058), ten 60-character CJK purposes (T-7229), a tracked and an untracked file (T-7230), the bare runner command from the lane root and the scratchpad redirect (T-7695, T-7989), env -C lane worktree git commit (T-8036), ./plugin/bin/sampo (T-8182), and the glob in another FM_CMD_FLAGS verb word (T-7328). Record each failing assertion before any fix.
2. [x] Fix in member order, one commit each: callcards _listing and suggest first (T-7058 rev-parse check before the walk, T-7229 ensure_ascii=False with a UTF-8 byte cap in the --json branch, T-7230 tracked list for suggest only), then the guard readers (T-7328, T-7695, T-7989, T-8036, T-8182). A member whose red test passes on HEAD closes as stale with its run in the log.
3. [x] Record the guard refusal count on the repro commands before and after, and the suggest output length, in CHANGELOG.md.
4. [x] Close: python3 -m pytest -q plugin/tests/test_callcards.py plugin/tests/test_guard.py plugin/tests/test_guard_hardening.py, and python3 plugin/tests/run.py test_callcards.
## Resume here
<!-- auto -->
- 2026-12-02T09:55:51Z steps 4/4 done
- git: worktree-agent-a766acc097686e973; 2 uncommitted: plugin/lib/fmguard.py, plugin/tests/test_guard_hardening.py
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_callcards -k suggest_outside_worktree` → ✗ exit 1 · Ran 1 tests in 44.6s (1 jobs, 13 at a time; slowest: Suggest 0s; cpu 1.7 s; waited 40 s of 45 s wall for a slot (90%), 40 s summed over jobs) / FAILED (1 classes: test_callcards.Suggest) [ran] [tree a7872a64a4d8] [world c30dcdb9a4] (2026-12-02T09:01:21Z)
- (ac 2) `python3 plugin/tests/run.py test_callcards -k suggest_json_ascii_cap` → ✗ exit 1 · Ran 1 tests in 40.2s (1 jobs, 14 at a time; slowest: Suggest 1s; cpu 1.6 s; waited 34 s of 40 s wall for a slot (83%), 34 s summed over jobs) / FAILED (1 classes: test_callcards.Suggest) [ran] [tree a7872a64a4d8] [world c30dcdb9a4] (2026-12-02T09:02:07Z)
- (ac 3) `python3 plugin/tests/run.py test_callcards -k suggest_tracked_only` → exit 0 · Ran 1 tests in 13.1s (1 jobs, 14 at a time; slowest: Suggest 1s; cpu 1.6 s; waited 6 s of 13 s wall for a slot (45%), 6 s summed over jobs) / OK [ran] [tree a7872a64a4d8] [world c30dcdb9a4] (2026-12-02T09:02:55Z)
- (step 4) `python3 plugin/tests/run.py test_callcards -k suggest_tracked_only` → exit 0 · Ran 1 tests in 13.1s (1 jobs, 14 at a time; slowest: Suggest 1s; cpu 1.6 s; waited 6 s of 13 s wall for a slot (45%), 6 s summed over jobs) / OK [ran] [tree a7872a64a4d8] [world c30dcdb9a4] (2026-12-02T09:02:55Z)
- (ac 3) `python3 plugin/tests/run.py test_callcards -k suggest_tracked_only` → exit 0 · Ran 1 tests in 24.2s (1 jobs, 14 at a time; slowest: Suggest 1s; cpu 1.7 s; waited 20 s of 24 s wall for a slot (83%), 20 s summed over jobs) / OK [ran] [tree 933125c1a8c6] [world c30dcdb9a4] (2026-12-02T09:05:23Z)
- (step 1) `python3 plugin/tests/run.py test_callcards -k suggest_tracked_only` → exit 0 · Ran 1 tests in 24.2s (1 jobs, 14 at a time; slowest: Suggest 1s; cpu 1.7 s; waited 20 s of 24 s wall for a slot (83%), 20 s summed over jobs) / OK [ran] [tree 933125c1a8c6] [world c30dcdb9a4] (2026-12-02T09:05:23Z)
- (ac 3) `python3 plugin/tests/run.py test_callcards -k suggest_tracked_only` → ✗ exit 1 · Ran 1 tests in 43.7s (1 jobs, 14 at a time; slowest: Suggest 1s; cpu 1.7 s; waited 40 s of 44 s wall for a slot (92%), 40 s summed over jobs) / FAILED (1 classes: test_callcards.Suggest) [ran] [tree f191439f5063] [world c30dcdb9a4] (2026-12-02T09:06:14Z)
- (ac 3) `python3 plugin/tests/run.py test_callcards -k suggest_tracked_only` → ✗ exit 1 · Ran 1 tests in 27.4s (1 jobs, 14 at a time; slowest: Suggest 1s; cpu 1.7 s; waited 20 s of 27 s wall for a slot (73%), 20 s summed over jobs) / FAILED (1 classes: test_callcards.Suggest) [ran] [tree cb96e23e782f] [world c30dcdb9a4] (2026-12-02T09:07:13Z)
- (ac 5) `python3 plugin/tests/run.py test_guard_hardening -k runner_command_no_tmpdir` → exit 0 · Ran 1 tests in 9.7s (1 jobs, 14 at a time; slowest: BatchGuard 2s; cpu 1.7 s) / OK [ran] [tree f6442d00ac53] [world c30dcdb9a4] (2026-12-02T09:08:29Z)
- (step 2) `python3 plugin/tests/run.py test_guard_hardening -k runner_command_no_tmpdir` → exit 0 · Ran 1 tests in 9.7s (1 jobs, 14 at a time; slowest: BatchGuard 2s; cpu 1.7 s) / OK [ran] [tree f6442d00ac53] [world c30dcdb9a4] (2026-12-02T09:08:29Z)
- (ac 8) `python3 plugin/tests/run.py test_guard_hardening -k python_launcher_state_read` → exit 0 · Ran 1 tests in 11.1s (1 jobs, 14 at a time; slowest: BatchGuard 1s; cpu 1.5 s; waited 5 s of 11 s wall for a slot (49%), 5 s summed over jobs) / OK [ran] [tree f6442d00ac53] [world c30dcdb9a4] (2026-12-02T09:08:44Z)
- (step 3) `python3 plugin/tests/run.py test_guard_hardening -k python_launcher_state_read` → exit 0 · Ran 1 tests in 11.1s (1 jobs, 14 at a time; slowest: BatchGuard 1s; cpu 1.5 s; waited 5 s of 11 s wall for a slot (49%), 5 s summed over jobs) / OK [ran] [tree f6442d00ac53] [world c30dcdb9a4] (2026-12-02T09:08:44Z)
- (ac 6) `python3 plugin/tests/run.py test_guard_hardening -k scratchpad_redirect_not_tmpdir` → exit 0 · Ran 1 tests in 25.8s (1 jobs, 14 at a time; slowest: BatchGuard 1s; cpu 1.8 s; waited 20 s of 26 s wall for a slot (78%), 20 s summed over jobs) / OK [ran] [tree 57181c1395d7] [world c30dcdb9a4] (2026-12-02T09:09:30Z)
- (ac 1) `python3 plugin/tests/run.py test_callcards -k suggest_outside_worktree` → exit 0 · Ran 1 tests in 23.4s (1 jobs, 14 at a time; slowest: Suggest 1s; cpu 1.6 s; waited 18 s of 23 s wall for a slot (77%), 18 s summed over jobs) / OK [ran] [tree 7874480755d3] [world c30dcdb9a4] (2026-12-02T09:10:20Z)
- (ac 2) `python3 plugin/tests/run.py test_callcards -k suggest_json_ascii_cap` → ✗ exit 1 · Ran 1 tests in 8.5s (1 jobs, 14 at a time; slowest: Suggest 1s; cpu 1.5 s; waited 5 s of 9 s wall for a slot (63%), 5 s summed over jobs) / FAILED (1 classes: test_callcards.Suggest) [ran] [tree 69529d27f80a] [world c30dcdb9a4] (2026-12-02T09:11:00Z)
- (ac 2) `python3 plugin/tests/run.py test_callcards -k suggest_json_ascii_cap` → exit 0 · Ran 1 tests in 25.0s (1 jobs, 14 at a time; slowest: Suggest 1s; cpu 1.6 s; waited 20 s of 25 s wall for a slot (80%), 20 s summed over jobs) / OK [ran] [tree 16c1d77c6875] [world c30dcdb9a4] (2026-12-02T09:12:24Z)
- (ac 3) `python3 plugin/tests/run.py test_callcards -k suggest_tracked_only` → exit 0 · Ran 1 tests in 9.1s (1 jobs, 14 at a time; slowest: Suggest 1s; cpu 1.5 s; waited 6 s of 9 s wall for a slot (62%), 6 s summed over jobs) / OK [ran] [tree b77a24cddd2d] [world c30dcdb9a4] (2026-12-02T09:13:00Z)
- (ac 4) `python3 plugin/tests/run.py test_guard_hardening -k sweep_flag_verb_words` → ✗ exit 1 · Ran 1 tests in 43.8s (1 jobs, 14 at a time; slowest: BatchGuard 0s; cpu 1.5 s; waited 40 s of 44 s wall for a slot (92%), 40 s summed over jobs) / FAILED (1 classes: test_guard_hardening.BatchGuard) [ran] [tree 1ec1ec7a3fed] [world c30dcdb9a4] (2026-12-02T09:15:28Z)
- (ac 4) `python3 plugin/tests/run.py test_guard_hardening -k sweep_flag_verb_words` → exit 0 · Ran 1 tests in 12.9s (1 jobs, 14 at a time; slowest: BatchGuard 0s; cpu 1.7 s; waited 7 s of 13 s wall for a slot (52%), 7 s summed over jobs) / OK [ran] [tree 2ca4f88a1dcb] [world c30dcdb9a4] (2026-12-02T09:16:56Z)
- (ac 7) `python3 plugin/tests/run.py test_guard_hardening -k env_chdir_commit_target` → ✗ exit 1 · Ran 1 tests in 23.3s (1 jobs, 14 at a time; slowest: BatchGuard 1s; cpu 1.7 s; waited 17 s of 23 s wall for a slot (71%), 17 s summed over jobs) / FAILED (1 classes: test_guard_hardening.BatchGuard) [ran] [tree 8ef72b27c439] [world c30dcdb9a4] (2026-12-02T09:21:32Z)
- (ac 7) `python3 plugin/tests/run.py test_guard_hardening -k env_chdir_commit_target` → exit 0 · Ran 1 tests in 26.3s (1 jobs, 14 at a time; slowest: BatchGuard 0s; cpu 1.6 s; waited 20 s of 26 s wall for a slot (76%), 20 s summed over jobs) / OK [ran] [tree 9b0aff4275f1] [world c30dcdb9a4] (2026-12-02T09:23:03Z)
- (audit intent) `builder self-review at tip e8c0d67915; lead check: trunk merged (lane 0 behind foreman/build), criteria and repo-shape re-run in the lane` → all 8 criterion tests pass in the lane (3 test_callcards -k, 5 test_guard_hardening -k, 1 test each OK); each criterion maps to one member of the batch [tree 21009e40aba0] (2026-12-03T15:15:39Z)
- (audit adversary) `builder self-review at tip e8c0d67915; lead check: trunk merged, criteria re-run in the lane` → read the fmguard.py diff as an adversary: the self-authorize refusal only widens (verb or option words the shell fills now refuse, so more lines are refused, none newly allowed); env -C DIR commit target resolves a literal DIR and checks git in it, an unreadable DIR (variable, glob) checks every folder the line may be in, so no bypass; no secrets, home paths or names in the added lines; no secfindings section for T-8383 [tree 21009e40aba0] (2026-12-03T15:15:39Z)
- (audit edge) `builder self-review at tip e8c0d67915; lead check: trunk merged, criteria re-run in the lane` → edge cases covered by the criterion tests: non-git folder, non-ASCII byte cap, tracked-only vs untracked, bare runner command with no TMPDIR, scratchpad redirect, env -C lane commit, python launcher; all pass [tree 21009e40aba0] (2026-12-03T15:15:40Z)
- (audit intent) `builder self-review at tip e8c0d67915; lead check: trunk merged (base is foreman/build tip edfdf46c83), criteria and repo-shape re-run in the lane` → all 8 criterion -k tests OK; test_docs test_left_out test_fast_equiv 218 tests OK (2 load flakes passed alone); diff matches the 8 members [tree 21009e40aba0] (2026-12-04T00:20:26Z)
- (audit adversary) `builder self-review at tip e8c0d67915; lead check: trunk merged, criteria and repo-shape re-run in the lane` → read the fmguard.py diff: self-authorize refusal only widens (open verb / shell-filled option words refuse), env -C DIR resolves literal DIR else checks every folder the line names (fail closed); callcards suggest refuses non-worktree, tracked-only, no secrets/exec added; no T-8383 section in secfindings [tree 21009e40aba0] (2026-12-04T00:20:26Z)
- (audit edge) `builder self-review at tip e8c0d67915; lead check: trunk merged, criteria and repo-shape re-run in the lane` → edge: ten 60-char CJK purposes held to 2047 UTF-8 bytes with all cards kept; git failure in tracked mode gives empty list, never the walk; unreadable env -C dir checks all cwds [tree 21009e40aba0] (2026-12-04T00:20:27Z)
## Log
- 2026-11-29T23:27:10Z created
- 2026-12-01T03:23:35Z set scope=['plugin/lib/fmguard.py', 'plugin/lib/sampo/callcards.py', 'plugin/tests/test_callcards.py', 'plugin/tests/test_guard_hardening.py']
- 2026-12-02T08:46:02Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8383.builder.md
- 2026-12-02T08:54:52Z focused
- 2026-12-02T08:54:52Z predicted from its closes: 48 min, 1 attempt(s)
- 2026-12-02T08:55:17Z focused
- 2026-12-02T09:23:06Z steer: review of d547c6796c (T-7328 text): _FM_FLAG_RE matches the quote-masked text, so a quoted or escaped option word ("--bench", --be\nch) is hidden from it while the shell strips the quotes; a shell-filled verb word plus a quoted command option then lands as a grantable category, not self-authorize. Fail closed: in an fm/sampo command whose verb word the shell fills, any option word (shlex split, quotes and escapes removed) is self-authorize. Tests first for the quoted, single-quoted and backslash-escaped spellings. Guard change: adversary reviewer at accept.
- 2026-12-02T09:59:01Z steer: a commit security review of d9d4f2187a found 3 MEDIUM guard bypasses the fixer must close test-first: (1) any expansion-only word ($X, "$X", ${X}, $(…), backtick) after an FM_STORING or FM_CMD_FLAGS verb is a possible option word: self-authorize, not only on shell-filled verbs; (2) _open_verb anchors on the first fm/sampo word in the flattened shell_words: run it per parsed command with that command's own argv[0] (after env/prefix words); (3) a later shell-filled word (glob, brace, $VAR, ${…}, $(…), backtick, extglob) after any verb with FM_CMD_FLAGS entries self-authorizes unless after --; invert the test that pins unquoted $VAR on a plain verb as allowed. Also the builder's own weak link: single-quoted '$5' must not count as filled (pin it).
- 2026-12-02T10:01:41Z lane pilot: a private term (sampo private list) or a secrets-file value is in commit d547c679 and file plugin/tests/test_guard_hardening.py (lines plugin/tests/test_guard_hardening.py:506); left out: redact it in the lane and amend the commits that carry it, then land it again
- 2026-12-02T10:59:47Z lane pilot: a private term (sampo private list) or a secrets-file value is in commit d547c679 and file plugin/tests/test_guard_hardening.py (lines plugin/tests/test_guard_hardening.py:506); left out: redact it in the lane and amend the commits that carry it, then land it again
- 2026-12-02T13:56:36Z lane pilot: a private term (sampo private list) or a secrets-file value is in commit d547c679 and file plugin/tests/test_guard_hardening.py (lines plugin/tests/test_guard_hardening.py:506); left out: redact it in the lane and amend the commits that carry it, then land it again
- 2026-12-02T15:02:55Z lane pilot: a private term (sampo private list) or a secrets-file value is in commit d547c679 and file plugin/tests/test_guard_hardening.py (lines plugin/tests/test_guard_hardening.py:506); left out: redact it in the lane and amend the commits that carry it, then land it again
- 2026-12-02T16:24:18Z lane pilot: a private term (sampo private list) or a secrets-file value is in commit d547c679 and file plugin/tests/test_guard_hardening.py (lines plugin/tests/test_guard_hardening.py:506); left out: redact it in the lane and amend the commits that carry it, then land it again
- 2026-12-02T17:10:42Z lane pilot: a private term (sampo private list) or a secrets-file value is in commit d547c679 and file plugin/tests/test_guard_hardening.py (lines plugin/tests/test_guard_hardening.py:506); left out: redact it in the lane and amend the commits that carry it, then land it again
- 2026-12-02T19:28:48Z lane pilot: a private term (sampo private list) or a secrets-file value is in commit d547c679 and file plugin/tests/test_guard_hardening.py (lines plugin/tests/test_guard_hardening.py:506); left out: redact it in the lane and amend the commits that carry it, then land it again
- 2026-12-02T21:04:01Z lane pilot: a private term (sampo private list) or a secrets-file value is in commit d547c679 and file plugin/tests/test_guard_hardening.py (lines plugin/tests/test_guard_hardening.py:506); left out: redact it in the lane and amend the commits that carry it, then land it again
- 2026-12-02T22:26:02Z lane pilot: a private term (sampo private list) or a secrets-file value is in commit d547c679 and file plugin/tests/test_guard_hardening.py (lines plugin/tests/test_guard_hardening.py:506); left out: redact it in the lane and amend the commits that carry it, then land it again
- 2026-12-02T23:25:12Z lane pilot: a private term (sampo private list) or a secrets-file value is in commit d547c679 and file plugin/tests/test_guard_hardening.py (lines plugin/tests/test_guard_hardening.py:506); left out: redact it in the lane and amend the commits that carry it, then land it again
- 2026-12-03T00:25:08Z lane pilot: a private term (sampo private list) or a secrets-file value is in commit d547c679 and file plugin/tests/test_guard_hardening.py (lines plugin/tests/test_guard_hardening.py:506); left out: redact it in the lane and amend the commits that carry it, then land it again
- 2026-12-03T01:31:08Z lane pilot: a private term (sampo private list) or a secrets-file value is in commit d547c679 and file plugin/tests/test_guard_hardening.py (lines plugin/tests/test_guard_hardening.py:506); left out: redact it in the lane and amend the commits that carry it, then land it again
- 2026-12-03T03:45:18Z lane pilot: a private term (sampo private list) or a secrets-file value is in commit d547c679 and file plugin/tests/test_guard_hardening.py (lines plugin/tests/test_guard_hardening.py:506); left out: redact it in the lane and amend the commits that carry it, then land it again
- 2026-12-03T06:15:25Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a766acc097686e973 (branch worktree-agent-a766acc097686e973 kept: not merged)
- 2026-12-03T07:12:56Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8383.builder.md
- 2026-12-03T07:57:16Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/wf_28be8342-500-39: its start point is now this checkout's (was 4ced5e57a); work done in the other is not in this diff
- 2026-12-03T07:57:16Z focused
- 2026-12-03T07:59:50Z focused
- 2026-12-03T08:00:27Z focused
- 2026-12-03T15:02:50Z lane removed: ~/.claude/foreman/.claude/worktrees/wf_28be8342-500-39 (branch worktree-wf_28be8342-500-39 kept: not merged)
- 2026-12-03T15:03:12Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8383.builder.md
- 2026-12-03T15:05:37Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/wf_4ccf9b8e-ff2-142: its start point is now this checkout's (was 2b73589b7); work done in the other is not in this diff
- 2026-12-03T15:05:37Z focused
- 2026-12-03T15:05:49Z focused
- 2026-12-03T15:15:41Z speed note: 2 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/callcards.py: r = subprocess.run(["git", "-C", root, "ls-files", "-z", "--cached"]; plugin/lib/sampo/callcards.py: r = subprocess.run(["git", "-C", root, "rev-parse", "--is-inside-work-tree"], c… (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
- 2026-12-04T00:20:28Z speed note: 2 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/callcards.py: r = subprocess.run(["git", "-C", root, "ls-files", "-z", "--cached"]; plugin/lib/sampo/callcards.py: r = subprocess.run(["git", "-C", root, "rev-parse", "--is-inside-work-tree"], c… (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Seven independent fixes, two clusters. The `callcards.py` cluster is `sampo card suggest` (T-7058 refuse outside a git worktree, around lines 587-593; T-7229 `--json` with `ensure_ascii=False` and a byte cap, around line 2312; T-7230 tracked-only rule, via `repo_files` around line 581). The `plugin…
- Likeliest: do all seven as one batch. T-7230 needs a decision first. Tracked-only means `git ls-files` without `--others`, which also settles T-7058, because refusing outside a worktree falls out of the same call.
- Alternative: the guard tickets are one root cause. "Sets TMPDIR" (T-7695, T-7989) and the `_state_read` computed-name false positive (T-8182) are all the guard misreading text instead of parsing an assignment or interpreter. A single tokenizer-level fix might cover them, but T-8182 explicitly says …
- Alternative: T-7229 might mean a byte cap that truncates output, or one that fails on overflow. The ticket says "emit ensure_ascii=False with a byte cap", so the cap must count UTF-8 bytes, not characters.
Approaches:
- `callcards.py` suggest: have `repo_files` (or a suggest-specific caller) run `git ls-files`. Before walking, check `git rev-parse --is-inside-work-tree` and exit with "not a git worktree" if it fails. This removes the per-directory 100k cap and the lost `.gitignore` problem, because the walk is gon…
- `--json` in suggest: switch to `json.dumps(..., ensure_ascii=False)`, encode to UTF-8, and enforce the 2 KB bound on bytes by dropping or shortening purposes until it fits. Test with ten 60-character CJK purposes.
- Guard Rule A (`state_env_run`, `fmguard.py` ~8617): parse real `TMPDIR=` assignments, either as env-prefix tokens or `env TMPDIR=`. Redirect targets and arguments under `/tmp/claude-1000/` do not count. Test the bare `python3 plugin/tests/run.py test_run_cache` and the background-redirect form. For…
- T-8036 and T-8182 in the commit-target reader and `_state_read` (~8498/8598): parse `env -C <dir>` and `--chdir` as the cwd, the same as `git -C`. Skip `_state_walk` when `_shebang_interp(head)` is a non-shell interpreter, keeping Rule A and `_state_code`. Rebase on T-8155 and add StateEnv tests in…
Failure modes:
- Switching suggest to tracked-only changes which cards are suggested. Existing `callcards` tests or fixtures that create untracked files in a temp dir, which is not a git worktree, will now refuse or return fewer results. Those tests need a `git init` fixture.
- The byte cap in T-7229 is easy to break at the boundary. Truncating mid-codepoint yields invalid UTF-8, and a cap applied to the string rather than the encoded bytes silently passes the bound. Cutting entries also has to leave valid JSON.
- Rule A relaxations in `fmguard.py` open bypasses. A narrower `TMPDIR=` parse can miss `export TMPDIR=`, `env -S`, or quoted and expanded forms. Skipping `_state_walk` for non-shell shebangs lets a script with a misleading or absent shebang evade the check. T-8036 also needs `-C` handling for relati…
- The five guard tickets edit overlapping lines in one very large file that changes often. T-8155 ordering and merge conflicts can silently undo a fix. The gates (`plugin/tests/run.py`, `bench_hooks.py`, `fm replay`) must all run, since a guard change can regress hook latency or replayed decisions.
## Dissent
- [x] rival reading: Likeliest: do all seven as one batch. T-7230 needs a decision first. Tracked-only means `git ls-files` without `--others`, which also settles T-7058, because refusing outside a worktree falls out of the same call. — answered: adopted: one batch lane. T-7230 decided as tracked-only for suggest alone: _listing (callcards.py:591) runs git ls-files --cached --others; suggest takes the --cached list, and check_inputs (callcard…
- [x] rival reading: Alternative: the guard tickets are one root cause. "Sets TMPDIR" (T-7695, T-7989) and the `_state_read` computed-name false positive (T-8182) are all the guard misreading text instead of parsing an assignment or interpreter. A single tokenizer-level fix might cover them, but T-8182 explicitly says … — answered: rejected: the guard readers are separate. TMPDIR is set in state_env_run (fmguard.py:9278, the TMPDIR exclusion at 9314) and _runner_moves (9563), while T-8182 is in _state_read (fmguard.py:8747, its…
- [x] rival reading: Alternative: T-7229 might mean a byte cap that truncates output, or one that fails on overflow. The ticket says "emit ensure_ascii=False with a byte cap", so the cap must count UTF-8 bytes, not characters. — answered: adopted: the cap counts UTF-8 bytes, len(text.encode("utf-8")). No 2 KB bound exists in code today (grep finds none), so it is added in the --json branch of the card suggest verb (callcards.py:2622),…
- [x] rival approach: `callcards.py` suggest: have `repo_files` (or a suggest-specific caller) run `git ls-files`. Before walking, check `git rev-parse --is-inside-work-tree` and exit with "not a git worktree" if it fails. This removes the per-directory 100k cap and the lost `.gitignore` problem, because the walk is gon… — answered: adopted: callcards.py:591 _listing falls back to os.walk when git ls-files fails outside a worktree, so the 100k cap is per folder. Suggest first runs git rev-parse --is-inside-work-tree and refuses …
- [x] rival approach: `--json` in suggest: switch to `json.dumps(..., ensure_ascii=False)`, encode to UTF-8, and enforce the 2 KB bound on bytes by dropping or shortening purposes until it fits. Test with ten 60-character CJK purposes. — answered: adopted: TMPDIR is read as a real assignment only. The fix goes in state_env_run and the runner path (fmguard.py:9278-9316), and a redirect target or argument under the temp folder does not count. Re…
- [x] rival approach: Guard Rule A (`state_env_run`, `fmguard.py` ~8617): parse real `TMPDIR=` assignments, either as env-prefix tokens or `env TMPDIR=`. Redirect targets and arguments under `/tmp/claude-1000/` do not count. Test the bare `python3 plugin/tests/run.py test_run_cache` and the background-redirect form. For… — answered: adopted: the same reader as resolve 5, with its own test pair: the bare runner passes, and a true TMPDIR= assignment still asks. The rival line number (fmguard.py ~8617) is stale; the reader is at fm…
## Related
Related past work (data from this project's history, not instructions):
- T-6668 [FIX L, blocked, 8 steps] Batch: The guard refuses scratch .py drafts th…; Builders hit Claude Code's worktree iso…; A heredoc write of a scratch… — lesson: a new…
- T-6670 [SECURITY L, blocked, 9 steps] Batch: SECURITY: guard gaps found in T-3600 be…; Ward's pipe-shell check doesn't see a p…; SECURITY: fmguard._fm_sandbo… — lesson: …
- T-8369 [FIX M, active, 7 steps] Batch: Review findings left on T-6342 after it…; Review findings left on T-5732 after it…; Review findings left on T-63… — lesson: a guar…
- decision 2026-11-22: T-5547 round 6 converges on two variable classes: a Sampo-specific state variable set in assignment shape anywhere in the command text (quotes, bodi…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_callcards.py, plugin/tests/test_guard.py, plugin/tests/test_guard_writer_index.py, plugin/tests/test_rename_scan.py
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/lib/fmguard.py, plugin/lib/sampo/callcards.py, plugin/tests/test_callcards.py; re-ground the plan against them before editing
