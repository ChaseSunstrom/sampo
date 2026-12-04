---
id: T-8359
type: SECURITY
tier: M
status: planned
priority: urgent
scope: [plugin/lib/fmguard.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/cli.py, plugin/tests/test_guard.py, plugin/tests/test_guard_sampo.py, plugin/tests/test_guard_verb.py, plugin/tests/test_guard_overrefusal.py, plugin/tests/test_guard_read_modes.py]
depends_on: []
source: discovered
created: 2026-11-29T23:26:39Z
updated: 2026-12-03T06:24:32Z
asked: derived
batch: [T-6949, T-7206]
inferred_deps: [T-5379]
inferred_why: T-5379: named in its request
planned_by: run-plan
rival_at: 2026-11-30T02:28:11Z
rival_split: true
plan_verify: [python3 plugin/tests/run.py test_lane_train -k shape_run, sampo decide --list -n 100000 | grep -ci 'Standing: treat the GIL' | grep -qx '[1-9][0-9]*', ! grep -q '^<<<<<<<' MASTER.md && test "$(git rev-list --parents -n1 HEAD | wc -w)" -eq 3]
lane_branch: foreman/T-8359
base: cf3fd0a180523d49d29f2e49a8365f5762a016b6
base_tree: 4e5615f16f87e9389d0856bddd5ada66b885426f
predict_minutes: 52
predict_attempts: 1
plan0_at: 2026-11-30T04:06:21Z
plan0_scope: [plugin/lib/fmguard.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/cli.py]
builder_model: sonnet
review_tree: a023df79c6d0
recoveries: [run_unfinished@2026-11-30T05:06:29Z, run_unfinished@2026-11-30T16:40:01Z, run_unfinished@2026-11-30T21:21:42Z]
ptier: risky
ptier_why: SECURITY; sensitive: plugin/lib/fmguard.py, plugin/tests/test_guard.py, plugin/tests/test_guard_overrefusal.py, 2 left out; hook, guard, schema or migration path: plugin/lib/fmguard.py, plugin/tests/test_guard.py, plugin/tests/test_guard_overrefusal.py, 3 left out
verified: strong
unproven: [meaning]
pilot_for: tip:e83bb6b44ce64d352b23359dd4cc0ce0e6fbeac5
pilot_reason: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
pilot_done_at: 2026-12-01T12:54:01Z
pilot_exc_tip: e83bb6b44ce64d352b23359dd4cc0ce0e6fbeac5
pilot_exc_tries: 2
pilot_exc_code: 576f6194dca2
pilot_exc_at: 2026-12-01T15:49:03Z
pilot_inputs: ff175ce00e9be82d0359bf82fe5e2283225a21a0d3d16579ae6387154a1d67ad
pilot_ok: [intent:6a424a4d791a497ed7129f186189250326540435, edge:6a424a4d791a497ed7129f186189250326540435, operator:6a424a4d791a497ed7129f186189250326540435]
pilot_started: 1796017007
resolves: [changes_asked@2026-11-30T05:36:48Z, changes_asked@2026-11-30T05:40:12Z]
resolve_reported: cap
run_kept: ~/.claude/foreman.lanes/T-8359
changes_asked: a0b5bfa8cce6a44e2
changes_asked_at: 2026-11-30T22:09:40Z
changes_asked_tree: 425c2e2daade
pilot_done_for: tip:e83bb6b44ce64d352b23359dd4cc0ce0e6fbeac5
pilot_done_tip: e83bb6b44ce64d352b23359dd4cc0ce0e6fbeac5
pilot_outcome: exception
---
# Batch: A command name split across a substitut…; The state-env ask (T-5379) misses indir…
## Raw request
> T-6949: SECURITY: a command name split across a substitution passes the guard: $(echo r)m -rf ~, $(echo tm)ux kill-server, $(echo pki)ll -f claude, $(echo tmux kill)-server all pass. Read a substitution's literal echo/printf output glued to the words it touches as the command, or refuse an unreadable command word whose glued readings name a dangerous command (found closing T-6925)
> T-7206: SECURITY: the state-env ask (T-5379) misses indirect forms: a command word from a variable (FOREMAN_STATE=/tmp/s $CMD status), a shell body from a variable or decoded text (bash -c "$BODY", eval), a set with no = (read/printf -v/mapfile/for/declare -n), an ANSI-C word ($'\x73ampo'), and interpreter -c bodies that set os.environ. Add ask cases for each, test first. CLAUDE_CONFIG_DIR and CLAUDE_PLUGIN_DATA: decide whether they join the watched names. Found by the adversary pass on fed9936e0.
## Interpretation
Reading 1: do T-6949, T-7206 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8359. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-6949: A command name split across a substitution passes the guard: $(echo r)m -rf ~, $(echo… works — verify with `python3 plugin/tests/run.py test_guard -k Substitution`
- [x] T-7206: The state-env ask (T-5379) misses indirect forms: a command word from a variable… works — verify with `python3 plugin/tests/run.py test_guard -k StateEnv`
## Non-goals
## Approach (options → choice → why)
1. use what exists: extend the existing guard tests and the state-env ask (T-5379) with one case per listed form; fails if: a form is caught only by a literal-string match and the ask still misses it. 2. do less: fix only the substitution case of T-6949 and the variable-command case of T-7206; likely outcome: the ANSI-C, eval and set-without-= forms stay open. 3. add a separate word resolver that expands substitutions and variables before the guard reads command words; fails if: it changes results for ordinary commands and breaks existing guard tests. Choice 1 (65%): the guard and the ask already parse command words, so new cases there are the smallest change; the resolver is held back unless the cases keep growing.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_hooks.py, plugin/tests/test_guard_sampo.py, plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py, plugin/lib/sampo/core.py; past FIXes T-3538, T-6188, T-6441, T-6677, T-6689.
## Execution prompt
## Steps
1. [x] T-6949: A command name split across a substitution passes the guard: $(echo r)m -rf ~, $(echo…
2. [x] T-7206: The state-env ask (T-5379) misses indirect forms: a command word from a variable…
## Resume here
<!-- auto -->
- 2026-11-30T23:37:58Z steps 2/2 done
- git: foreman/T-8359; 2 uncommitted: plugin/lib/fmguard.py, plugin/tests/test_guard_sampo.py
- failures met: sampo.core.policyerror: sampo won't run the stored command `sampo check rm 0`: ward: bloc…; stderr:sampo: refused: t-0: capacity is never a block (a builder slot, the lane count, th…; sampo: refused: t-0 is done in t-0: a builder takes a task nobody is working on
## Docs impact
none: the watched-name list and the glue pass are guard internals (plugin/lib/fmguard.py), no user doc lists them
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_guard -k Substitution` → exit 0 · Ran 2 tests in 1.8s (1 jobs, 16 at a time; slowest: SubstitutionGlue 0s; cpu 1.3 s) / OK [ran] [tree 9ac4602cdca5] [world c30dcdb9a4] (2026-11-30T04:31:27Z)
- (step 2) `python3 plugin/tests/run.py test_guard -k StateEnv` → exit 0 · Ran 82 tests in 34.4s (82 jobs, 16 at a time; slowest: StateEnvAsk.test_a_huge_word_is_searched_for_the_program_not_returned_whole 10s, StateEnvAsk.test_round9_each_process_substitution_slice_is_length_bounded 10s, StateEnvAsk.test_round8_a_name_inside_the_first_1_mb_of_a_big_script_asks 8s; cpu 47.7 s; waited 33 s of 34 s wall for a slot (95%), 301 s summed over jobs; left free slots to others: a priority run 5 s of 34 s wall) / OK [ran] [tree 9ac4602cdca5] [world c30dcdb9a4] (2026-11-30T04:32:03Z)
- (ac 1) `python3 plugin/tests/run.py test_guard -k Substitution` → exit 0 · Ran 2 tests in 1.7s (1 jobs, 16 at a time; slowest: SubstitutionGlue 0s; cpu 1.4 s) / OK [ran] [tree 9c7c8c9ad7f0] [world c30dcdb9a4] (2026-11-30T05:18:00Z)
- (ac 2) `python3 plugin/tests/run.py test_guard -k StateEnv` → exit 0 · Ran 84 tests in 24.7s (84 jobs, 16 at a time; slowest: StateEnvAsk.test_round9_each_process_substitution_slice_is_length_bounded 10s, StateEnvAsk.test_a_huge_word_is_searched_for_the_program_not_returned_whole 10s, StateEnvAsk.test_round8_a_name_inside_the_first_1_mb_of_a_big_script_asks 8s; cpu 48.2 s; waited 21 s of 25 s wall for a slot (86%), 275 s summed over jobs; left free slots to others: a priority run 4 s of 25 s wall) / OK [ran] [tree 9c7c8c9ad7f0] [world c30dcdb9a4] (2026-11-30T05:18:00Z)
- (audit intent) `one sampo:fm-reviewer pass (intent, adversary, edge, operator, maintainer) on the round-2 diff; adversary HIGH (wrapper operand before $S, timeout 60 $S) reproduced by trace and fixed with a test; intent MEDIUM (for / printf -v) checked by test rows, pass; the lead read both test-file diffs; full test_guard: 938/940, the 2 red rows also fail on the committed guard (T-8589)` → ok; for FOREMAN_STATE and printf -v HOME now asked, rows in test_t8359 and test_t7206 [tree 9c7c8c9ad7f0] (2026-11-30T05:18:00Z)
- (audit adversary) `one sampo:fm-reviewer pass (intent, adversary, edge, operator, maintainer) on the round-2 diff; adversary HIGH (wrapper operand before $S, timeout 60 $S) reproduced by trace and fixed with a test; intent MEDIUM (for / printf -v) checked by test rows, pass; the lead read both test-file diffs; full test_guard: 938/940, the 2 red rows also fail on the committed guard (T-8589)` → HOME=/x timeout 60 $S status asked (was missed: wrapper operand); nice -n 5, sudo -u bob, timeout -s KILL too; CLAUDE_CONFIG_DIR/CLAUDE_PLUGIN_DATA watched in _GEN_NAMES; each new row asserted [tree 9c7c8c9ad7f0] (2026-11-30T05:18:00Z)
- (audit edge) `one sampo:fm-reviewer pass (intent, adversary, edge, operator, maintainer) on the round-2 diff; adversary HIGH (wrapper operand before $S, timeout 60 $S) reproduced by trace and fixed with a test; intent MEDIUM (for / printf -v) checked by test rows, pass; the lead read both test-file diffs; full test_guard: 938/940, the 2 red rows also fail on the committed guard (T-8589)` → ok; empty $() and unbalanced quotes fall back to the raw reading in _glue_printed [tree 9c7c8c9ad7f0] (2026-11-30T05:18:00Z)
- (audit operator) `one sampo:fm-reviewer pass (intent, adversary, edge, operator, maintainer) on the round-2 diff; adversary HIGH (wrapper operand before $S, timeout 60 $S) reproduced by trace and fixed with a test; intent MEDIUM (for / printf -v) checked by test rows, pass; the lead read both test-file diffs; full test_guard: 938/940, the 2 red rows also fail on the committed guard (T-8589)` → ok; glue pass measured 0.3-7 us per Bash call, the extra check_bash on the glued reading runs only when a literal echo/printf substitution is present; the new state regexes run on every Bash call and were not timed [tree 9c7c8c9ad7f0] (2026-11-30T05:18:00Z)
- (audit maintainer) `one sampo:fm-reviewer pass (intent, adversary, edge, operator, maintainer) on the round-2 diff; adversary HIGH (wrapper operand before $S, timeout 60 $S) reproduced by trace and fixed with a test; intent MEDIUM (for / printf -v) checked by test rows, pass; the lead read both test-file diffs; full test_guard: 938/940, the 2 red rows also fail on the committed guard (T-8589)` → ok; test-file diffs read by the lead; rows that changed meaning are commented [tree 9c7c8c9ad7f0] (2026-11-30T05:18:00Z)
- (ac 1) `python3 plugin/tests/run.py test_guard -k Substitution` → exit 0 · Ran 2 tests in 1.7s (1 jobs, 16 at a time; slowest: SubstitutionGlue 0s; cpu 1.4 s) / OK [ran] [tree f0ac884f253a97b3c179999a54c68014f7501199] [world c30dcdb9a4] (2026-11-30T05:22:54Z)
- (ac 2) `python3 plugin/tests/run.py test_guard -k StateEnv` → exit 0 · Ran 84 tests in 24.4s (84 jobs, 16 at a time; slowest: StateEnvAsk.test_round9_each_process_substitution_slice_is_length_bounded 10s, StateEnvAsk.test_a_huge_word_is_searched_for_the_program_not_returned_whole 9s, StateEnvAsk.test_round8_a_name_inside_the_first_1_mb_of_a_big_script_asks 7s; cpu 47.8 s; waited 21 s of 24 s wall for a slot (86%), 236 s summed over jobs) / OK [ran] [tree f0ac884f253a97b3c179999a54c68014f7501199] [world c30dcdb9a4] (2026-11-30T05:22:54Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree f0ac884f253a] (2026-11-30T05:28:25Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree f0ac884f253a] (2026-11-30T05:33:26Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree f0ac884f253a] (2026-11-30T05:33:26Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree f0ac884f253a] (2026-11-30T05:33:26Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 072eb3e4589d] (2026-11-30T05:36:14Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 0d30ea605dea] (2026-11-30T06:12:06Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 0d30ea605dea] (2026-11-30T06:12:06Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 0d30ea605dea] (2026-11-30T06:12:06Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 9a93513b6368] (2026-11-30T06:24:00Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 9a93513b6368] (2026-11-30T06:24:01Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 9a93513b6368] (2026-11-30T06:24:01Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 9a93513b6368] (2026-11-30T06:25:01Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 9a93513b6368] (2026-11-30T06:25:01Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 9a93513b6368] (2026-11-30T06:25:02Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 9bac8249fb86] (2026-11-30T06:42:17Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 9bac8249fb86] (2026-11-30T06:42:17Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 9bac8249fb86] (2026-11-30T06:42:18Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree e3201137432e] (2026-11-30T21:52:34Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree e3201137432e] (2026-11-30T21:52:35Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree e3201137432e] (2026-11-30T21:52:37Z)
## Log
- 2026-11-29T23:26:39Z created
- 2026-11-30T02:25:54Z planning pass: wrote approach, criteria from one model call
- 2026-11-30T03:37:29Z planning pass: wrote dissent from one model call
- 2026-11-30T03:37:57Z planning pass: scope plugin/lib/fmguard.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/cli.py
- 2026-11-30T04:06:15Z lane: ~/.claude/foreman.lanes/T-8359 on foreman/T-8359
- 2026-11-30T04:06:21Z focused
- 2026-11-30T04:06:21Z predicted from its closes: 52 min, 1 attempt(s)
- 2026-11-30T04:06:35Z focused
- 2026-11-30T04:14:13Z hypothesis: wiring _glue_printed in findings()'s Bash branch makes the glued forms get their plain-text verdict; test with -k Substitution
- 2026-11-30T04:25:08Z scope widened to plugin/tests/test_guard*.py: the test rows that used a literal echo as the 'cannot read' example now read as its printed text (T-6949), so those rows use a real unreadable substitution (cat); the state-env residual rows that became asks moved to the T-7206 ask test
- 2026-11-30T04:39:00Z scope: plugin/tests/test_guard_sampo.py and test_guard.py widened into for the T-7206 and T-6949 rows (the test that asserts each fix)
- 2026-11-30T05:08:55Z set scope=['plugin/lib/fmguard.py', 'plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_guard.py', 'plugin/tests/test_guard_sampo.py', 'plugin/tests/test_guard_verb.py', 'plugin/tests/test_guard_overrefusal.py', 'plugin/tests/test_guard_read_modes.py']
- 2026-11-30T05:08:57Z scope: T-8359 widened into the five guard test files (the rows that assert T-6949 and T-7206, and the CLAUDE_CONFIG_DIR case) that the previous session edited
- 2026-11-30T05:18:26Z done
- 2026-11-30T05:18:42Z committed 74222a7b58 (7 files)
- 2026-11-30T05:22:26Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T05:33:27Z lane pilot: tip moved during review (lane was at 74222a7b58cd, now 58b0dbfe7215); nothing accepted, rerun the pilot
- 2026-11-30T05:46:52Z lane pilot: a headless agent resolved the changes the review asked for; it returns to the review
- 2026-11-30T06:25:04Z lane pilot: changes needed: adversary, maintainer after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-30T07:08:02Z lane pilot: lane pilot resolve gave up on the changes the review asked for after 2 tries (causes: unknown, unknown): the lane waits for a person
- 2026-11-30T07:10:46Z lane pilot: reviewed at 6a424a4d791a, changes needed: waiting for the builder's next commit
- 2026-11-30T08:08:28Z lane pilot: reviewed at 6a424a4d791a, changes needed: waiting for the builder's next commit
- 2026-11-30T12:17:03Z lane pilot: reviewed at 6a424a4d791a, changes needed: waiting for the builder's next commit
- 2026-11-30T14:29:50Z lane pilot: reviewed at 6a424a4d791a, changes needed: waiting for the builder's next commit
- 2026-11-30T16:25:32Z lane pilot: reviewed at 6a424a4d791a, changes needed: waiting for the builder's next commit
- 2026-11-30T17:55:19Z lane pilot: reviewed at 6a424a4d791a, changes needed: waiting for the builder's next commit
- 2026-11-30T19:01:42Z lane pilot: reviewed at 6a424a4d791a, changes needed: waiting for the builder's next commit
- 2026-11-30T21:32:48Z follow-ups settled: f-a43b5548 x
- 2026-11-30T21:33:37Z round 3: fixed last review's real findings: computed command word anywhere in word + backtick (_INDIRECT_RUN), nameref computed/first-assignment target and no blanket rescan (_nameref_sets), linear _indirect_body (sh -c x3000 was >40 s, now 0.3 s), _GLUE_SUBST path prefix + empty body (10.7 s -> <50 ms), docstrings name the computed-run over-ask
- 2026-11-30T21:38:17Z scope widened to CHANGELOG.md: the task's own changelog line (already in this lane's diff) names the round-3 forms
- 2026-11-30T21:52:39Z lane pilot: tip moved during review (lane was at 6a424a4d791a, now 6a424a4d791a); nothing accepted, rerun the pilot
- 2026-11-30T21:58:57Z steer: folded f-dd9268c9 — PluginChanges row fm run --service=$S was stale at HEAD (expected system, guard gives the stricter user-only plugin); row updated
- 2026-11-30T22:12:18Z round 4: audit found HOME= $S (empty value) and >12 wrapper words hiding the computed word / piped shell; fixed (_STATE_RAW empty value, _indirect_run + pipe-wrapper scan linear, uncapped), CLAUDE_ hint added; select/getopts setter gap filed T-9095; PluginChanges stale row fixed (f-dd9268c9)
- 2026-11-30T22:12:19Z follow-ups settled: f-dd9268c9 x
- 2026-11-30T23:41:58Z lane pilot: tip moved during review (lane was at e4a1094d6aa1, now 423775e6fa71); nothing accepted, rerun the pilot
- 2026-12-01T00:15:11Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-12-01T01:40:35Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-12-01T03:29:39Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-12-01T12:54:02Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-12-03T06:24:32Z lane removed: ~/.claude/foreman.lanes/T-8359 (branch foreman/T-8359 kept: not merged)
## Follow-ups captured
- [x] PERFORMANCE: fmguard _state_a (_STATE_CODE_A finditer) takes >20 s on a Bash command of '$(x/' repeated 20000 times (80 KB): state_env_run -> _state_walk -> _state_read -> _state_flat -> _state_code -> _state_a stalls the guard on every Bash call; pre-… (f-a43b5548 folded) — whole text: audits/T-8359.finding-a43b5548.md
- [x] FEATURE: test_guard.PluginChanges fails at lane T-8359 HEAD (pre-existing, not from T-8359's diff): 'fm run --service=$S' returns 'plugin' but the T-7822 row expects 'system' (a shell-filled --service value); trunk copy also returns 'plugin' (f-dd9268c9 folded)
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- **Both tickets as one guard hardening pass in `plugin/lib/fmguard.py`.** T-6949: when a command word contains `$(...)` or backticks glued to literal text, statically evaluate `echo`/`printf` bodies, concatenate them with the adjacent literal, and re-check the result against the dangerous-command li…
- **T-6949 needs only the fail-closed branch.** Any command word built from a substitution, variable or ANSI-C quoting is "unreadable" and gets refused or asked. No echo/printf evaluator.
- **Gap-closing without full evaluation.** T-6949 evaluates only literal `echo`/`printf` with no flags or simple `%s`. T-7206 asks on every indirect form, including `$CMD`, `bash -c "$BODY"`, `eval`, `read`/`printf -v`/`mapfile`/`for`/`declare -n`, `$'\x73ampo'`, and `python -c`/`node -e` bodies that…
- **Guard logic may live elsewhere.** Part of it may sit in `plugin/lib/sampo/hooks.py` (PreToolUse Bash) or the Rust fast path `plugin/native/crates/sampo-fast/src/main.rs`, and both would need the change. Grep for the T-5379 ask and the `kill-server` and `pkill` patterns before deciding.
Approaches:
- **Normalising pre-pass in `fmguard.py`.** Tokenise the command, then decode ANSI-C `$'…'` words (`\x`, octal, `\u`). Replace each `$(echo X)`, `$(printf 'X')` or backtick form with its literal output, glued to neighbouring characters, so `$(echo tmux kill)-server` becomes `tmux kill-server`. Re-spl…
- **Fail-closed classifier, no evaluation.** If the command word, the `-c` body, or an `eval` argument is non-literal, return ask. That covers `$CMD`, `"$BODY"`, `eval`, decoded text, and any substitution that isn't echo/printf. Cheapest option, but it may trip `bench_hooks.py` false-ask budgets and …
- **Hybrid (recommended).** Evaluate literal echo/printf so the T-6949 strings are recognised as deny. Fail closed (ask) on anything unreadable when a glued reading or prefix could name a watched command or env name. For T-7206, add a set-without-`=` detector (`read`, `printf -v`, `mapfile`/`readarra…
- **Mirror in the Rust fast path.** If `sampo-fast` pre-screens Bash, either port the same normalisation there, or have it defer to Python whenever the command contains `$(`, a backtick, `$'` or `eval`. Otherwise the fast path will answer allow first.
Failure modes:
- **Glue lost by re-splitting before substitution.** If tokenising happens first, `$(echo r)m` stays `r` + `m` as separate tokens, or `$(echo tmux kill)-server` yields `tmux` with argument `kill-server` and misses the joined form. The case-four pattern (a space inside the substitution) must produce a…
- **Evaluator drift from real shell semantics.** Examples: `printf '%s' r`, `echo -n`, `echo -e '\x72'`, nested `$(echo $(echo r))m`, and `$(echo r)"m"` with mixed quoting. Approximating any of these silently lets one through. Unhandled shapes must route to the fail-closed branch, not to allow.
- **State-env ask over-firing.** Asking on any `$VAR` command word or any `python -c` would hit routine `fm`/`sampo` invocations in `plugin/tests/run.py` and `fm replay` fixtures, and blow the `bench_hooks.py` latency or false-positive budgets. The ask has to be scoped to watched names, or to unreada…
- **Watched-name list divergence.** If `CLAUDE_CONFIG_DIR` and `CLAUDE_PLUGIN_DATA` are added in `fmguard.py` but not in the hook, the Rust crate or docs (or the reverse), the forms stay inconsistent. The decision should be written down in the ticket's resolution and in `CHANGELOG.md`.
## Dissent
- [x] rival reading: **Both tickets as one guard hardening pass in `plugin/lib/fmguard.py`.** T-6949: when a command word contains `$(...)` or backticks glued to literal text, statically evaluate `echo`/`printf` bodies, concatenate them with the adjacent literal, and re-check the result against the dangerous-command li… — answered: rejected: an echo/printf evaluator is the resolver that choice 1 holds back. The glued-reading case is covered by the fail-closed branch in #2 instead. Rival: **Both tickets as one guard hardening pa…
- [x] rival reading: **T-6949 needs only the fail-closed branch.** Any command word built from a substitution, variable or ANSI-C quoting is "unreadable" and gets refused or asked. No echo/printf evaluator. — answered: adopted: T-6949 asks for refusal of an unreadable command word, which is cheap and fails closed. The echo/printf evaluator is left out (see #1). Rival: **T-6949 needs only the fail-closed branch.** A…
- [x] rival reading: **Gap-closing without full evaluation.** T-6949 evaluates only literal `echo`/`printf` with no flags or simple `%s`. T-7206 asks on every indirect form, including `$CMD`, `bash -c "$BODY"`, `eval`, `read`/`printf -v`/`mapfile`/`for`/`declare -n`, `$'\x73ampo'`, and `python -c`/`node -e` bodies that… — answered: adopted: one case per listed form is choice 1. Rival: **Gap-closing without full evaluation.** T-6949 evaluates only literal `echo`/`printf` with no flags or simple `%s`. T-7206 asks on every indirec…
- [x] rival reading: **Guard logic may live elsewhere.** Part of it may sit in `plugin/lib/sampo/hooks.py` (PreToolUse Bash) or the Rust fast path `plugin/native/crates/sampo-fast/src/main.rs`, and both would need the change. Grep for the T-5379 ask and the `kill-server` and `pkill` patterns before deciding. — answered: adopted: the grep has to happen before editing, so any second guard path is found and not missed. Rival: **Guard logic may live elsewhere.** Part of it may sit in `plugin/lib/sampo/hooks.py` (PreTool…
- [x] rival approach: **Normalising pre-pass in `fmguard.py`.** Tokenise the command, then decode ANSI-C `$'…'` words (`\x`, octal, `\u`). Replace each `$(echo X)`, `$(printf 'X')` or backtick form with its literal output, glued to neighbouring characters, so `$(echo tmux kill)-server` becomes `tmux kill-server`. Re-spl… — answered: rejected: normalising ANSI-C and substitutions into a pre-pass is the resolver that choice 1 holds back. Rival: **Normalising pre-pass in `fmguard.py`.** Tokenise the command, then decode ANSI-C `$'……
- [x] rival approach: **Fail-closed classifier, no evaluation.** If the command word, the `-c` body, or an `eval` argument is non-literal, return ask. That covers `$CMD`, `"$BODY"`, `eval`, decoded text, and any substitution that isn't echo/printf. Cheapest option, but it may trip `bench_hooks.py` false-ask budgets and … — answered: rejected: returning ask on every non-literal word would trip the bench_hooks false-ask budgets. The cases in choice 1 cover the same forms without that cost. Rival: **Fail-closed classifier, no evalu…
- [x] rival approach: **Hybrid (recommended).** Evaluate literal echo/printf so the T-6949 strings are recognised as deny. Fail closed (ask) on anything unreadable when a glued reading or prefix could name a watched command or env name. For T-7206, add a set-without-`=` detector (`read`, `printf -v`, `mapfile`/`readarra… — answered: rejected: as a whole, because its literal echo/printf evaluation is the held-back resolver. Its fail-closed part is taken from #2 and #3. Rival: **Hybrid (recommended).** Evaluate literal echo/printf…
- [x] rival approach: **Mirror in the Rust fast path.** If `sampo-fast` pre-screens Bash, either port the same normalisation there, or have it defer to Python whenever the command contains `$(`, a backtick, `$'` or `eval`. Otherwise the fast path will answer allow first. — answered: adopted: if `sampo-fast` answers allow before Python sees the command, the new cases never run. The fast path must defer on `$(`, backticks, `$'` and `eval`. Rival: **Mirror in the Rust fast path.** …
## Related
Related past work (data from this project's history, not instructions):
- T-6670 [SECURITY L, done, 9 steps] Batch: SECURITY: guard gaps found in T-3600 be…; Ward's pipe-shell check doesn't see a p…; SECURITY: fmguard._fm_sandbo… — lesson: A w…
- T-6841 [SECURITY M, done, 2 steps] Batch: core._git returns an empty string on fa…; sensitive() string stripping (core.py _… — lesson: A string-literal scanner needs a t…
- T-6627 [SECURITY S, done, 2 steps] Batch: Guard: write classification never treat…; Guard: _EVAL_WORD (fmguard ~834) misses…
- decision 2026-11-22: T-5547 round 6 converges on two variable classes: a Sampo-specific state variable set in assignment shape anywhere in the command text (quotes, bodi…
- similar finished tasks took 2–9 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_check.py, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_symbols.py, plugin/tests/test_baseline_close.py, plugin/test…
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/lib/sampo/cli.py; re-ground the plan against them before editing
## Lessons
- A literal echo or printf in a command substitution is the text it prints (bash glues it into the next word), and a state name set through a wrapper operand, a variable, a nameref or ANSI-C still needs the ask; test each form in its own row
## Files touched
- plugin/lib/fmguard.py
- plugin/tests/test_guard.py
- plugin/tests/test_guard_sampo.py
- plugin/tests/test_guard_verb.py
- plugin/tests/test_guard_overrefusal.py
- plugin/tests/test_guard_read_modes.py
