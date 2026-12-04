---
id: T-4151
type: FIX
tier: M
status: done
priority: normal
scope: [plugin/lib/fmguard.py, plugin/tests/test_guard.py, plugin/tests/test_help.py, plugin/lib/sampo/cli.py, plugin/tests/test_cli_speed.py, plugin/tests/test_verify_check.py, plugin/lib/sampo/friction.py, plugin/tests/test_friction.py]
depends_on: []
source: self
created: 2026-11-11T04:53:43Z
updated: 2026-11-30T19:23:01Z
predict_minutes: 35
predict_attempts: 1
plan0_at: 2026-11-11T07:26:51Z
plan0_scope: []
base: bb7eb764be5532f62c3f7cb2996be7ca3e2a1914
base_tree: f6b074118588cd2ad99a59a8847d48a904fdca0c
builder_model: haiku
plan_verify: [python3 -m pytest plugin/tests/test_help.py -q, python3 -m pytest plugin/tests/test_guard.py -q]
recoveries: [run_unfinished@2026-11-29T13:38:02Z, run_unfinished@2026-11-29T19:37:13Z]
run_kept: ~/.claude/foreman.lanes/T-4151
review_tree: a2ab73335a54
changes_asked: addf7ded1dd428032
changes_asked_at: 2026-11-29T13:48:48Z
changes_asked_tree: 9493a1e4454c
pilot_for: tip:3fd6726bc28543e4dabe3faff92b9246a37566cc
reviewed_tip: 3fd6726bc28543e4dabe3faff92b9246a37566cc
ptier: normal
ptier_why: claimed M; 5 files; 163 changed lines; no linked test for plugin/lib/sampo/cli.py, plugin/lib/sampo/friction.py
accepted_tip: 3fd6726bc28543e4dabe3faff92b9246a37566cc
accepted_at: 1795985664.7
pilot_outcome: accepted
pilot_reason: 
pilot_done_for: tip:3fd6726bc28543e4dabe3faff92b9246a37566cc
pilot_done_tip: 3fd6726bc28543e4dabe3faff92b9246a37566cc
pilot_done_at: 2026-11-29T20:54:28Z
deferred_to: T-8216
deferred_tree: a2ab73335a54
lane_stop: merged 2026-11-29T21:50:23Z
resume_why: its builder stopped with nothing running in its lane for 4.9 h and never returned; its uncommitted work, if any, is still in the lane: read `git status` and continue from it
verified: strong
unproven: [meaning]
---
# FIX: the session ran --help 605 times in 8,950 sampo calls (task ac 120, task finish 56,…
## Raw request
> FIX: the session ran --help 605 times in 8,950 sampo calls (task ac 120, task finish 56, task prove 41); print a one-line usage example inside each refusal and hook hint CONTEXT: from mining the JARVIS session's logs 2026-11-10 (T-4134; data ~/.cache/claude-ops/jarvis-data); not yet checked against current code: prove it first
## Interpretation
Reading 1 (taken): one session ran --help 605 times in 8,950 sampo calls (task ac 120, task finish 56, task prove 41): a refusal or usage error says what is wrong but not the exact call, so the model asks --help next. Every usage error, refusal and hook hint that names a verb carries one filled-in example line for that verb. Reading 2 (ruled out): shorten --help output: the cost is the extra call and turn, not its length.
A complete version has: an examples table (verb path → one canonical example, e.g. `sampo task ac T-1 add "done when" --verify "cmd"`), generated or checked against the argparse tree so it can't drift (a test fails for a verb with required arguments and no example, and runs each example through the parser); argparse usage errors print 'e.g.: <example>' after the error; PolicyError/UsageError texts that name a verb the caller should run next use the table's form with the caller's task id filled in; `sampo which` keeps working; the ledger counts --help calls per verb (it does if the mined count came from it: check) and `sampo friction` surfaces the top ones.
## Assumptions (confidence)
## Acceptance criteria
- [x] a usage error prints a filled-in example that parses — verify with `python3 plugin/tests/run.py test_cli_speed test_verify_check -k example`
- [x] every verb with required arguments has a parsing example — verify with `python3 plugin/tests/run.py test_verify_check -k examples_cover`
## Non-goals
## Approach (options → choice → why)
1) One examples table checked by a parser test, appended to usage errors centrally (the parser's error hook); fails if: an example goes stale after a flag rename, which the parser test catches.
2) Put examples into each argparse epilog only; fails if: an error doesn't print the epilog, the model still calls --help.
3) use what exists: sampo which and the command docs already hold example lines; likely outcome: seed the table from them.
4) do less: examples for the top three verbs (task ac, task finish, task prove) only; fails if: the long tail (485 calls) stays.
Choice: 1 seeded by 3 (80%).
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_guard_sampo.py, plugin/lib/sampo/hooks.py, CHANGELOG.md, plugin/tests/test_guard_overrefusal.py, plugin/tests/test_guard_option_inventory.py; past FIXes T-3538.
## Execution prompt
## Steps
1. [x] red tests: a usage error for task ac/finish/prove prints a runnable example; every verb with required arguments has one that parses
2. [x] the table, the parser hook, refusal texts use it
3. [x] friction surfaces the top --help verbs; cli suites green
## Resume here
<!-- auto -->
- 2026-11-29T13:35:15Z step 3/3: friction surfaces the top --help verbs; cli suites green
- git: foreman/T-4151; 5 uncommitted: plugin/lib/sampo/cli.py, plugin/lib/sampo/friction.py, plugin/tests/test_cli_speed.py, plugin/tests/test_friction.py, plugin/tests/test_verify_check.py
- touched since last checkpoint: plugin/tests/test_cli_speed.py, plugin/tests/test_verify_check.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/friction.py, plugin/tests/test_friction.py
## Docs impact
none: the lane's commits change no docs file (drafted by the land)
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_cli_speed test_verify_check -k example` → ✗ exit 1 · run.py: no test matches test_cli_speed, test_verify_check with -k example [ran] [tree dab0948b9f2c] [world c30dcdb9a4] (2026-11-11T07:26:57Z)
- (ac 2) `python3 plugin/tests/run.py test_verify_check -k examples_cover` → ✗ exit 1 · run.py: no test matches test_verify_check with -k examples_cover [ran] [tree dab0948b9f2c] [world c30dcdb9a4] (2026-11-11T07:26:57Z)
- (ac 1) `python3 plugin/tests/run.py test_cli_speed test_verify_check -k example 2>&1 | tail -60` → ✗ exit 1 · Ran 2 tests in 6.3s (2 jobs, 16 at a time; slowest: UsageExample 0s, VerifyCheck 0s; cpu 5.9 s) / FAILED (2 classes: test_verify_check.VerifyCheck, test_cli_speed.UsageExample) [ran] [tree b07a37f9dff2] [world c30dcdb9a4] (2026-11-29T13:29:43Z)
- (step 1) `python3 plugin/tests/run.py test_cli_speed test_verify_check -k example` → ✗ exit 1 · Ran 2 tests in 2.0s (2 jobs, 16 at a time; slowest: UsageExample 0s, VerifyCheck 0s; cpu 1.6 s) / FAILED (2 classes: test_verify_check.VerifyCheck, test_cli_speed.UsageExample) [ran] [tree b07a37f9dff2] [world c30dcdb9a4] (2026-11-29T13:29:49Z)
- (ac 2) `python3 plugin/tests/run.py test_verify_check -k examples_cover 2>&1 | grep -v "^$" | head -40` → ✗ exit 1 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: VerifyCheck 0s; cpu 1.3 s) / FAILED (1 classes: test_verify_check.VerifyCheck) [ran] [tree b07a37f9dff2] [world c30dcdb9a4] (2026-11-29T13:29:54Z)
- (ac 1) `python3 plugin/tests/run.py test_cli_speed test_verify_check -k example 2>&1 | grep -v "^$" | tail -60` → exit 0 · Ran 2 tests in 1.0s (2 jobs, 16 at a time; slowest: UsageExample 0s, VerifyCheck 0s; cpu 1.0 s) / OK [ran] [tree 221610433b79] [world c30dcdb9a4] (2026-11-29T13:30:57Z)
- (step 2) `python3 plugin/tests/run.py test_cli_speed test_verify_check -k example` → exit 0 · Ran 2 tests in 1.0s (2 jobs, 16 at a time; slowest: UsageExample 0s, VerifyCheck 0s; cpu 1.0 s) / OK [ran] [tree 51c11cda2edd] [world c30dcdb9a4] (2026-11-29T13:33:22Z)
- (step 3) `python3 plugin/tests/run.py test_friction test_gate_friction test_cli test_cli_ergonomics test_cli_speed test_verify_check test_help test_sampo_spelling` → exit 0 · Ran 21 tests in 21.5s (18 jobs, 16 at a time; slowest: Journey 2s, Sample 2s, UserPromptSubmit 1s; cpu 25.2 s); 300 more green in the cache / OK [ran] [tree 9493a1e4454c] [world c30dcdb9a4] (2026-11-29T13:36:54Z)
- `python3 plugin/tests/run.py test_cli_speed test_verify_check -k example` → ✗ exit 1 · Ran 2 tests in 8.3s (2 jobs, 16 at a time; slowest: UsageExample 0s, VerifyCheck 0s; cpu 6.5 s) / FAILED (2 classes: test_verify_check.VerifyCheck, test_cli_speed.UsageExample) (start tree + this task's tests) [ran] [tree 9493a1e4454c] [world c30dcdb9a4] (2026-11-29T13:37:11Z)
- `python3 plugin/tests/run.py test_cli_speed test_verify_check -k example` → exit 0 · Ran 2 tests in 2.9s (2 jobs, 16 at a time; slowest: UsageExample 1s, VerifyCheck 0s; cpu 1.7 s) / OK [ran] [tree 9493a1e4454c] [world c30dcdb9a4] (2026-11-29T13:37:11Z)
- (ac 1) `python3 plugin/tests/run.py test_cli_speed test_verify_check -k example` → exit 0 · Ran 2 tests in 2.2s (2 jobs, 16 at a time; slowest: UsageExample 0s, VerifyCheck 0s; cpu 1.6 s) / OK [ran] [tree 9493a1e4454c] [world c30dcdb9a4] (2026-11-29T13:38:37Z)
- (ac 2) `python3 plugin/tests/run.py test_verify_check -k examples_cover` → exit 0 · Ran 1 tests in 2.0s (1 jobs, 16 at a time; slowest: VerifyCheck 0s; cpu 1.3 s) / OK [ran] [tree 9493a1e4454c] [world c30dcdb9a4] (2026-11-29T13:38:41Z)
- (step 1) `python3 plugin/tests/run.py test_cli_speed test_verify_check -k example` → exit 0 · Ran 2 tests in 4.9s (2 jobs, 16 at a time; slowest: UsageExample 0s, VerifyCheck 0s; cpu 1.6 s) / OK [ran] [tree 9493a1e4454c] [world c30dcdb9a4] (2026-11-29T13:41:02Z)
- (step 1) `python3 plugin/tests/run.py test_verify_check -k examples_cover` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: VerifyCheck 0s; cpu 1.3 s) / OK [ran] [tree 9493a1e4454c] [world c30dcdb9a4] (2026-11-29T13:41:06Z)
- (step 2) `python3 plugin/tests/run.py test_cli_speed test_verify_check -k example` → exit 0 · Ran 2 tests in 2.3s (2 jobs, 16 at a time; slowest: UsageExample 0s, VerifyCheck 0s; cpu 1.6 s) / OK [ran] [tree 9493a1e4454c] [world c30dcdb9a4] (2026-11-29T13:44:31Z)
- (step 3) `python3 plugin/tests/run.py test_friction` → exit 0 · Ran 2 tests in 13.9s (2 jobs, 16 at a time; slowest: UserPromptSubmit 1s, BoardIdeas 0s; cpu 12.2 s); 60 more green in the cache / OK [ran] [tree 9493a1e4454c] [world c30dcdb9a4] (2026-11-29T13:44:47Z)
- (ac 1) `python3 plugin/tests/run.py test_cli_speed test_verify_check -k example` → exit 0 · Ran 2 tests in 1.9s (2 jobs, 16 at a time; slowest: UsageExample 0s, VerifyCheck 0s; cpu 1.5 s) / OK [ran] [tree 7beb447ff8b6] [world c30dcdb9a4] (2026-11-29T13:49:36Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 7beb447ff8b6] (2026-11-29T14:45:02Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 7beb447ff8b6] (2026-11-29T14:45:03Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 7beb447ff8b6] (2026-11-29T14:45:24Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 7beb447ff8b6] (2026-11-29T14:45:25Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 7beb447ff8b6] (2026-11-29T14:45:25Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree f7ebd45e1b85] (2026-11-29T14:50:27Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree f7ebd45e1b85] (2026-11-29T14:50:31Z)
- (audit intent) `fm audit run (findings deferred to T-8047)` → ok [tree f7ebd45e1b85] (2026-11-29T14:50:34Z)
- (audit adversary) `fm audit run (findings deferred to T-8047)` → ok [tree f7ebd45e1b85] (2026-11-29T14:50:37Z)
- (audit maintainer) `fm audit run (findings deferred to T-8047)` → ok [tree f7ebd45e1b85] (2026-11-29T14:50:39Z)
- (step 1) `python3 plugin/tests/run.py test_cli_speed test_verify_check -k example` → exit 0 · Ran 2 tests in 2.1s (2 jobs, 16 at a time; slowest: UsageExample 0s, VerifyCheck 0s; cpu 1.7 s) / OK [ran] [tree f7ebd45e1b85] [world c30dcdb9a4] (2026-11-29T19:37:56Z)
- (ac 2) `python3 plugin/tests/run.py test_verify_check -k examples_cover` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: VerifyCheck 0s; cpu 1.3 s) / OK [ran] [tree f7ebd45e1b85] [world c30dcdb9a4] (2026-11-29T19:37:59Z)
- (ac 1) `python3 plugin/tests/run.py test_cli_speed test_verify_check -k example` → exit 0 · Ran 2 tests in 2.1s (2 jobs, 16 at a time; slowest: UsageExample 0s, VerifyCheck 0s; cpu 1.6 s) / OK [ran] [tree f7ebd45e1b85] [world c30dcdb9a4] (2026-11-29T19:38:02Z)
- (step 1) `python3 plugin/tests/run.py test_cli_speed test_verify_check -k example` → exit 0 · Ran 2 tests in 3.7s (2 jobs, 16 at a time; slowest: UsageExample 0s, VerifyCheck 0s; cpu 1.6 s) / OK [ran] [tree a2ab73335a54] [world c30dcdb9a4] (2026-11-29T19:43:20Z)
- (ac 1) `python3 plugin/tests/run.py test_cli_speed test_verify_check -k example` → exit 0 · Ran 2 tests in 1.9s (2 jobs, 16 at a time; slowest: UsageExample 0s, VerifyCheck 0s; cpu 1.6 s) / OK [ran] [tree a2ab73335a54] [world c30dcdb9a4] (2026-11-29T19:43:23Z)
- (ac 2) `python3 plugin/tests/run.py test_verify_check -k examples_cover` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: VerifyCheck 0s; cpu 1.3 s) / OK [ran] [tree a2ab73335a54] [world c30dcdb9a4] (2026-11-29T19:43:25Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree a2ab73335a54] (2026-11-29T20:53:59Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree a2ab73335a54] (2026-11-29T20:54:00Z)
- (audit intent) `fm audit run (findings deferred to T-8216)` → ok [tree a2ab73335a54] (2026-11-29T20:54:02Z)
- (ac 1) `python3 plugin/tests/run.py test_cli_speed test_verify_check -k example` → exit 0 · Ran 2 tests in 4.2s (2 jobs, 16 at a time; slowest: UsageExample 1s, VerifyCheck 0s; cpu 1.9 s) / OK [ran] [tree b8765664ac54] [world c30dcdb9a4] (2026-11-30T04:07:28Z)
- (ac 2) `python3 plugin/tests/run.py test_verify_check -k examples_cover` → exit 0 · Ran 1 tests in 3.3s (1 jobs, 16 at a time; slowest: VerifyCheck 0s; cpu 1.4 s) / OK [ran] [tree b8765664ac54] [world c30dcdb9a4] (2026-11-30T04:07:28Z)
- `fm prove --infra` → exit 0 · pass     research/formal/run.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree b8765664ac54] [world c30dcdb9a4] (2026-11-30T04:07:28Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3fd6726bc2)` → as recorded before the merge, after lane tip 3fd6726bc2 [tree b8765664ac54] (2026-11-30T04:07:28Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3fd6726bc2)` → as recorded before the merge, after lane tip 3fd6726bc2 [tree b8765664ac54] (2026-11-30T04:07:28Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3fd6726bc2)` → as recorded before the merge, after lane tip 3fd6726bc2 [tree b8765664ac54] (2026-11-30T04:07:28Z)
## Log
- 2026-11-11T04:53:43Z created
- 2026-11-11T05:03:09Z planned: it has criteria and steps
- 2026-11-11T07:26:39Z lane: ~/.claude/foreman.lanes/T-4151 on foreman/T-4151
- 2026-11-11T07:26:51Z focused
- 2026-11-11T07:26:51Z predicted from its closes: 35 min, 1 attempt(s)
- 2026-11-11T07:33:43Z lane removed: ~/.claude/foreman.lanes/T-4151
- 2026-11-11T07:33:47Z lane: ~/.claude/foreman.lanes/T-4151 on foreman/T-4151
- 2026-11-11T07:39:54Z focused
- 2026-11-14T01:09:36Z land --merged: left active: its lane has uncommitted work (lugin/tests/test_verify_check.py): commit it or remove it, nothing is discarded
- 2026-11-19T18:14:28Z lane removed: ~/.claude/foreman.lanes/T-4151
- 2026-11-19T18:14:29Z lane removed: it held only an uncommitted draft from 2026-11-11 (saved as research/T-4151-draft.md); the task goes back to the queue unbuilt
- 2026-11-19T18:14:36Z set status=planned
- 2026-11-22T08:32:46Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4151.builder.md
- 2026-11-27T12:25:42Z planning pass: scope plugin/lib/fmguard.py, plugin/tests/test_guard.py, plugin/tests/test_help.py
- 2026-11-29T13:28:05Z lane: ~/.claude/foreman.lanes/T-4151 on foreman/T-4151
- 2026-11-29T13:28:06Z focused
- 2026-11-29T13:28:18Z focused
- 2026-11-29T13:29:07Z set scope=['plugin/lib/fmguard.py', 'plugin/tests/test_guard.py', 'plugin/tests/test_help.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_cli_speed.py', 'plugin/tests/test_verify_check.py']
- 2026-11-29T13:29:07Z scope widened: the usage-error hook lives in plugin/lib/sampo/cli.py (_Parser.error); the criteria's tests are in test_cli_speed and test_verify_check
- 2026-11-29T13:33:56Z set scope=['plugin/lib/fmguard.py', 'plugin/tests/test_guard.py', 'plugin/tests/test_help.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_cli_speed.py', 'plugin/tests/test_verify_check.py', 'plugin/lib/sampo/friction.py', 'plugin/tests/test_friction.py']
- 2026-11-29T13:33:57Z scope widened: the --help digest lives in plugin/lib/sampo/friction.py (friction's digest), its test in test_friction.py (step 3: friction surfaces the top --help verbs)
- 2026-11-29T13:49:29Z review fix: hypothesis: -p SLUG before the verb drops the e.g. line on UsageError and --help counting (main used the raw words); a shared _typed_words filter fixes it; ruled out: the argparse path (already skips -p values); PolicyError refusals also print the example now
- 2026-11-29T15:42:55Z merged foreman/T-4151 in merge train
- 2026-11-29T20:54:14Z speed note: 2 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/lanepilot.py: so, se = pr.communicate(timeout=FIX_TIMEOUT); plugin/lib/sampo/shadow.py: proc = subprocess.Popen(argv(tid, sys.executable, c.PLUGIN_ROOT), cwd=wt, env=e… (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
- 2026-11-29T21:50:23Z merged foreman/T-4151 in merge train
- 2026-11-30T00:13:29Z land --merged: left active: the trunk's gates are red, so no close rides on them: ✗ fm doctor → ✗ exit 1 · FAIL steer checks 2026-11-27 Supersedes the Parallel Missions 5-8 rows: an L no longer stays in the main thr…: no check (sampo decide … --cit … user steer …" --check CMD --revisited WORDS); 2026-11-27 a builder's first R…
- 2026-11-30T04:06:27Z follow-ups settled (land): f-e3065d7d captured T-8567
- 2026-11-30T04:06:27Z follow-ups settled (land): f-598678d2 captured T-8568
- 2026-11-30T04:06:27Z follow-ups settled (land): f-d12e9837 captured T-8569
- 2026-11-30T04:07:51Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-30T04:07:59Z done
- 2026-11-30T04:07:59Z land: close commit pending
- 2026-11-30T04:21:13Z committed e536acd1a2 (1 file)
- 2026-11-30T04:21:14Z land: close committed
- 2026-11-30T19:23:01Z lane removed: ~/.claude/foreman.lanes/T-4151
## Follow-ups captured
- [captured T-8567] FIX: the state walker's -c/-e code-flag detection (fmguard.py ~8521-8525) reads a glued cluster like -IWc as a code flag: the next word is walked as code (over-judges; fails closed). Use _short_word there too. (f-e3065d7d discovered)
- [captured T-8568] FIX: FIX: test_guard PluginChanges (fm run --service=$S expected category system, got pipe-shell) and DataPythonAfter (BASH_ENV= prefixed curl|python3 expected system) fail in the full suite; fmguard.py and test_guard.py unchanged by T-4151 (f-598678d2 folded)
- [captured T-8569] FIX: FIX: the hook hints that name a verb (hooks.py: the task finish hint near :1673, the prompt-hook call shapes near :2273 and :2363) print no filled-in example; T-4151 covers only usage errors and refusals (source: T-4151 review, intent lens) (f-d12e9837 folded)
## Related
Related past work (data from this project's history, not instructions):
- T-4139 [FIX M, planned, 4 steps] FIX: worktree agents lose turns to the harness's isolation refusals: text-free evidence forms and the passing shapes told up front
- T-2847 [FEATURE M, done, 3 steps] Hook, guard, drive and Next-line messages print sampo spellings (sampo focus, sampo ask… — lesson: a scripted respell splits producers …
- T-4147 [FIX M, active, 4 steps] FIX: sampo task finish refuses one class at a time (64 nothing ran, 28 missing lens, 21…
- decision 2026-11-01: [costly] [cites: user steer 2026-11-01: cross-cutting review, gap map redraw, lean substance, proof before presentation, sealed prediction and blind…
- the similar finished task took 3 steps
## Preflight
Changed in scope since this was planned (2026-11-11): plugin/lib/fmguard.py, plugin/tests/test_guard.py; re-ground the plan against them before editing
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Why not caught
none: not given by the lane's builder (drafted by the land; no catch-it-earlier follow-up is filed)
## Lessons
- none: not given by the lane's builder (drafted by the land; its code is on trunk)
## Files touched
- plugin/tests/test_cli_speed.py
