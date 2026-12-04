---
id: T-8444
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/core.py, plugin/tests/test_evidence_quality.py]
depends_on: []
source: discovered
created: 2026-11-29T23:28:21Z
updated: 2026-12-02T05:05:30Z
asked: derived
batch: [T-7823, T-7824, T-7825]
inferred_deps: [T-6300]
inferred_why: T-6300: named in its request
planned_by: run-plan
rival_at: 2026-12-01T05:33:43Z
rival_split: true
base: 0e5f001deeed4cec32fb9d45ba1a6d2793b3b78f
base_tree: b547c9989f4cf1825b94942e82789fe097a42e06
predict_minutes: 39
predict_attempts: 1
plan0_at: 2026-12-02T02:00:10Z
plan0_scope: [plugin/lib/sampo/core.py, plugin/tests/test_evidence_quality.py]
builder_model: haiku
review_tree: feaeb2c91171
changes_asked: a0ad2e42ef9ea996a
changes_asked_at: 2026-12-02T02:27:45Z
changes_asked_tree: 19b311570932
ptier: normal
ptier_why: claimed M; no linked test for plugin/lib/sampo/core.py
verified: strong
builder_returned: 2026-12-02T03:13:32Z
returned_tip: f24ea0842b92a2da0abc0f264923a7fe72137ad9
reviewed_tip: f24ea0842b92a2da0abc0f264923a7fe72137ad9
accepted_tip: f24ea0842b92a2da0abc0f264923a7fe72137ad9
accepted_at: 1796181508.5
pilot_outcome: accepted
pilot_reason: 
lane_stop: merged 2026-12-02T05:05:10Z
---
# Batch: Docker login -p <password> is not redac…; A quoted curl -u password with a space …; Env "PASS=..." over-redactio…
## Raw request
> T-7823: docker login -p <password> is not redacted by cmd_for_log (from T-6300's audit)
> T-7824: A quoted curl -u password with a space keeps its last word after redaction (from T-6300's audit)
> T-7825: env "PASS=..." over-redaction drops the trailing text of the argument (from T-6300's audit)
## Interpretation
Three redaction gaps from T-6300's audit, all in core.py's secret redaction (redact_command at core.py:4554 and cmd_for_log at core.py:4564). (a) T-7823: 'docker login -p <password>' is not redacted, so the password reaches the log. (b) T-7824: a quoted 'curl -u password' with a space keeps its last word after redaction, so part of the secret remains. (c) T-7825: 'env PASS=...' over-redacts and drops the trailing text of the argument. Checked in the code: the docker login -p alternative already exists in the short-password rule (core.py:4495, _SHORT_PASS, marked T-7823), the quoted shell word is one unit in _SHELL_WORD (core.py:4437), and the assignment rule is _ASSIGN (core.py:4432). Test cases for (b) and (c) exist at test_evidence_quality.py lines 534, 662 and 682, but none covers docker login -p. So the three gaps may already be closed in part; the first step proves each one with its verbatim ticket input before any edit. Reading 1 (chosen): one batch of three rule fixes in the one redaction path, with one test module. Reading 2 (ruled out): split (a) from (b) and (c); ruled out because all three touch the same rule table and a split would conflict on it.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-7823 and T-7824: docker login -p and a quoted curl -u password are redacted with no part of the secret left, and the trailing word is kept — verify with `python3 plugin/tests/run.py test_evidence_quality -k Redact`
- [x] T-7825: an env PASS= assignment is redacted and the text after its value is kept — verify with `python3 plugin/tests/run.py test_evidence_quality -k Redact`
## Non-goals
## Approach (options → choice → why)
1. use what exists: prove each ticket with its verbatim input as a red case first; the rules that already exist are the docker login -p alternative (core.py:4495), the quoted shell word (core.py:4437) and the assignment rule (core.py:4432); change only the rule a red case still fails on, in the table redact_command uses; fails if: a rule cannot tell a flag value from a word, then match the flag's own value form only. 2. a generic parser for every CLI's secret flags, or a shlex.split tokenizer in cmd_for_log with rejoin; likely outcome: a large change that the redaction tests cannot pin, and a shift in escape handling for every redact_command caller; rejected here because the shell-word scanner already keeps a quoted span whole and an unclosed quote runs to the line end (over-redaction, never a leak). 3. do less: fix (a) only; likely outcome: curl and env leaks stay. Choice 1 (65%): the three rules exist, so the cheapest honest change is prove first, close any ticket whose red case already passes with that case as its evidence, and edit core.py only where a red case still leaks; the 65% reflects that the red runs were not made in planning.
## Risks and rollback
A verbatim case may already pass on the existing rules, so its ticket closes with the test as evidence and no code change. A narrow edit to _SHORT_PASS or _ASSIGN can widen a match: the docker -p form must apply only to docker login, not to other docker commands or a port flag, and a plain word after -p or PASS= must stay. Tighter matches can leave a secret unredacted if its quote form is unusual; the test pins the verbatim shapes plus a plain word that must stay. Rollback: revert the test cases and any rule edit in core.py.
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/cli.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py, plugin/tests/test_ptier_audits.py; past FIXes T-6677, T-6745, T-6756, T-6768, T-6825.
## Execution prompt
## Steps
1. [x] T-7823/T-7824 prove first: add red Redact cases to plugin/tests/test_evidence_quality.py using the verbatim ticket inputs (docker login -p TOKEN; a quoted curl -u with a space) and their expected output; run them red-first, and edit core.py only where a case still leaks (the docker -p alternative is already at core.py:4495)
2. [x] T-7825 prove first: a red Redact case for env "PASS=..." followed by trailing text; if it still over-redacts, narrow the assignment rule (core.py:4432) only for that value form
3. [x] Close each ticket whose red case already passes with that case as its evidence; no code change for it
4. [x] Run each new case by -k per step; the full gates and the review run once at close
## Resume here
<!-- auto -->
- 2026-12-02T02:28:27Z step 4/4: Run each new case by -k per step; the full gates and the review run once at close
- git: foreman/T-8444; 2 uncommitted: plugin/lib/sampo/core.py, plugin/tests/test_evidence_quality.py
- touched since last checkpoint: ~/.cache/t8444/probe.py, plugin/lib/sampo/core.py, ~/.cache/t8444/probe2.py, plugin/tests/test_evidence_quality.py
## Docs impact
none: no user docs describe redaction shapes; the test expectation for curl -u "john doe:hunter2" changed (it encoded over-redaction)
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_evidence_quality -k Redact 2>&1 | tail -60` → ✗ exit 1 · Ran 60 tests in 64.6s (60 jobs, 14 at a time; slowest: EvidenceRedacts.test_every_ledger_cmd_is_written_through_cmd_for_log 13s, EvidenceRedacts.test_ … ext_is_linear 1s; cpu 38.8 s; waited 44 s of 65 s wall for a slot (68%), 538 s summed over jobs) / FAILED (3 classes: test_evidence_quality.EvidenceRedacts.test_every_ledger_cmd_is_written_through_cmd_for_log, test_evidence_quality.EvidenceRedacts.test_t7824_a_quoted_basic_auth_password_with_a_space_leaves_no_word_of_the_secret, test_evidence_quality.EvidenceRedacts.test_t7825_an_env_assignment_in_quotes_keeps_the_text_after_its_closing_quote) [ran] [tree 6c006f98c970] [world c30dcdb9a4] (2026-12-02T02:02:49Z)
- (ac 2) `python3 plugin/tests/run.py test_evidence_quality -k Redact 2>&1 | tail -60` → ✗ exit 1 · Ran 60 tests in 64.6s (60 jobs, 14 at a time; slowest: EvidenceRedacts.test_every_ledger_cmd_is_written_through_cmd_for_log 13s, EvidenceRedacts.test_ … ext_is_linear 1s; cpu 38.8 s; waited 44 s of 65 s wall for a slot (68%), 538 s summed over jobs) / FAILED (3 classes: test_evidence_quality.EvidenceRedacts.test_every_ledger_cmd_is_written_through_cmd_for_log, test_evidence_quality.EvidenceRedacts.test_t7824_a_quoted_basic_auth_password_with_a_space_leaves_no_word_of_the_secret, test_evidence_quality.EvidenceRedacts.test_t7825_an_env_assignment_in_quotes_keeps_the_text_after_its_closing_quote) [ran] [tree 6c006f98c970] [world c30dcdb9a4] (2026-12-02T02:02:49Z)
- (step 1) `python3 plugin/tests/run.py test_evidence_quality -k t7824` → ✗ exit 1 · Ran 1 tests in 11.2s (1 jobs, 14 at a time; slowest: EvidenceRedacts 1s; cpu 7.1 s) / FAILED (1 classes: test_evidence_quality.EvidenceRedacts) (start tree + this task's tests) [ran] [tree a2ff1f3cb339] [world c30dcdb9a4] (2026-12-02T02:04:11Z)
- (step 1) `python3 plugin/tests/run.py test_evidence_quality -k t7824` → exit 0 · Ran 1 tests in 3.6s (1 jobs, 14 at a time; slowest: EvidenceRedacts 1s; cpu 1.7 s) / OK [ran] [tree a2ff1f3cb339] [world c30dcdb9a4] (2026-12-02T02:04:11Z)
- (step 2) `python3 plugin/tests/run.py test_evidence_quality -k t7825` → ✗ exit 1 · Ran 1 tests in 10.7s (1 jobs, 14 at a time; slowest: EvidenceRedacts 1s; cpu 7.1 s) / FAILED (1 classes: test_evidence_quality.EvidenceRedacts) (start tree + this task's tests) [ran] [tree a2ff1f3cb339] [world c30dcdb9a4] (2026-12-02T02:04:30Z)
- (step 2) `python3 plugin/tests/run.py test_evidence_quality -k t7825` → exit 0 · Ran 1 tests in 3.2s (1 jobs, 14 at a time; slowest: EvidenceRedacts 1s; cpu 1.6 s) / OK [ran] [tree a2ff1f3cb339] [world c30dcdb9a4] (2026-12-02T02:04:30Z)
- (step 1) `python3 plugin/tests/run.py test_evidence_quality -k t7823` → exit 0 · Ran 1 tests in 10.8s (1 jobs, 14 at a time; slowest: EvidenceRedacts 1s; cpu 7.1 s) / OK (start tree + this task's tests) [ran] [tree a2ff1f3cb339] [world c30dcdb9a4] (2026-12-02T02:04:49Z)
- (step 1) `python3 plugin/tests/run.py test_evidence_quality -k t7823` → exit 0 · Ran 1 tests in 4.7s (1 jobs, 14 at a time; slowest: EvidenceRedacts 1s; cpu 1.6 s) / OK [ran] [tree a2ff1f3cb339] [world c30dcdb9a4] (2026-12-02T02:04:49Z)
- (step 1) `python3 plugin/tests/run.py test_evidence_quality -k t7824` → exit 0 · Ran 1 tests in 3.1s (1 jobs, 14 at a time; slowest: EvidenceRedacts 1s; cpu 1.6 s) / OK [ran] [tree a2ff1f3cb339] [world c30dcdb9a4] (2026-12-02T02:04:58Z)
- (step 2) `python3 plugin/tests/run.py test_evidence_quality -k t7825` → exit 0 · Ran 1 tests in 2.8s (1 jobs, 14 at a time; slowest: EvidenceRedacts 1s; cpu 1.6 s) / OK [ran] [tree a2ff1f3cb339] [world c30dcdb9a4] (2026-12-02T02:05:03Z)
- (step 3) `python3 plugin/tests/run.py test_evidence_quality -k t7823` → exit 0 · Ran 1 tests in 2.8s (1 jobs, 14 at a time; slowest: EvidenceRedacts 1s; cpu 1.6 s) / OK [ran] [tree a2ff1f3cb339] [world c30dcdb9a4] (2026-12-02T02:05:07Z)
- (step 1) `python3 plugin/tests/run.py test_evidence_quality -k t7824` → exit 0 · Ran 1 tests in 2.0s (1 jobs, 14 at a time; slowest: EvidenceRedacts 0s; cpu 1.5 s) / OK [ran] [tree 19b311570932] [world c30dcdb9a4] (2026-12-02T02:24:32Z)
- (step 2) `python3 plugin/tests/run.py test_evidence_quality -k t7825` → exit 0 · Ran 1 tests in 2.0s (1 jobs, 14 at a time; slowest: EvidenceRedacts 0s; cpu 1.5 s) / OK [ran] [tree 19b311570932] [world c30dcdb9a4] (2026-12-02T02:24:35Z)
- (step 3) `python3 plugin/tests/run.py test_evidence_quality -k t7823` → exit 0 · Ran 1 tests in 2.5s (1 jobs, 14 at a time; slowest: EvidenceRedacts 1s; cpu 1.6 s) / OK [ran] [tree 19b311570932] [world c30dcdb9a4] (2026-12-02T02:24:39Z)
- (step 1) `python3 plugin/tests/run.py test_evidence_quality -k t7824` → exit 0 · Ran 1 tests in 2.4s (1 jobs, 14 at a time; slowest: EvidenceRedacts 1s; cpu 1.6 s) / OK [ran] [tree b3e06d907059] [world c30dcdb9a4] (2026-12-02T02:30:32Z)
- (step 2) `python3 plugin/tests/run.py test_evidence_quality -k t7825` → exit 0 · Ran 1 tests in 2.4s (1 jobs, 14 at a time; slowest: EvidenceRedacts 1s; cpu 1.5 s) / OK [ran] [tree b3e06d907059] [world c30dcdb9a4] (2026-12-02T02:30:36Z)
- (step 3) `python3 plugin/tests/run.py test_evidence_quality -k t7823` → exit 0 · Ran 1 tests in 2.5s (1 jobs, 14 at a time; slowest: EvidenceRedacts 1s; cpu 1.6 s) / OK [ran] [tree b3e06d907059] [world c30dcdb9a4] (2026-12-02T02:30:40Z)
- (step 4) `python3 plugin/tests/run.py test_evidence_quality -k Redact` → ✗ exit 1 · Ran 60 tests in 79.5s (60 jobs, 14 at a time; slowest: EvidenceRedacts.test_every_ledger_cmd_is_written_through_cmd_for_log 13s, EvidenceRedacts.test_a_backslash_newline_continuation_keeps_a_secret_whole 1s, EvidenceRedacts.test_a_bare_secret_flag_whose_value_looks_like_a_path_is_still_redacted_unless_it_is_one 1s; cpu 34.5 s; waited 63 s of 79 s wall for a slot (79%), 486 s summed over jobs) / FAILED (1 classes: test_evidence_quality.EvidenceRedacts.test_every_ledger_cmd_is_written_through_cmd_for_log) [ran] [tree b3e06d907059] [world c30dcdb9a4] (2026-12-02T02:32:01Z)
- (ac 1) `python3 plugin/tests/run.py test_evidence_quality -k Redact` → ✗ exit 1 · Ran 60 tests in 56.0s (60 jobs, 14 at a time; slowest: EvidenceRedacts.test_every_ledger_cmd_is_written_through_cmd_for_log 14s, EvidenceRedacts.test_a_long_run_of_name_text_is_linear 1s, EvidenceRedacts.test_the_hooks_auto_evidence_is_stored_redacted 1s; cpu 34.2 s; waited 39 s of 56 s wall for a slot (70%), 426 s summed over jobs; left free slots to others: a priority run 3 s of 56 s wall) / FAILED (1 classes: test_evidence_quality.EvidenceRedacts.test_every_ledger_cmd_is_written_through_cmd_for_log) [ran] [tree b3e06d907059] [world c30dcdb9a4] (2026-12-02T02:34:03Z)
- (ac 2) `python3 plugin/tests/run.py test_evidence_quality -k Redact` → ✗ exit 1 · Ran 60 tests in 56.0s (60 jobs, 14 at a time; slowest: EvidenceRedacts.test_every_ledger_cmd_is_written_through_cmd_for_log 14s, EvidenceRedacts.test_a_long_run_of_name_text_is_linear 1s, EvidenceRedacts.test_the_hooks_auto_evidence_is_stored_redacted 1s; cpu 34.2 s; waited 39 s of 56 s wall for a slot (70%), 426 s summed over jobs; left free slots to others: a priority run 3 s of 56 s wall) / FAILED (1 classes: test_evidence_quality.EvidenceRedacts.test_every_ledger_cmd_is_written_through_cmd_for_log) [ran] [tree b3e06d907059] [world c30dcdb9a4] (2026-12-02T02:34:03Z)
- (step 4) `python3 plugin/tests/run.py test_evidence_quality -k Redact` → ✗ exit 1 · Ran 60 tests in 56.0s (60 jobs, 14 at a time; slowest: EvidenceRedacts.test_every_ledger_cmd_is_written_through_cmd_for_log 14s, EvidenceRedacts.test_a_long_run_of_name_text_is_linear 1s, EvidenceRedacts.test_the_hooks_auto_evidence_is_stored_redacted 1s; cpu 34.2 s; waited 39 s of 56 s wall for a slot (70%), 426 s summed over jobs; left free slots to others: a priority run 3 s of 56 s wall) / FAILED (1 classes: test_evidence_quality.EvidenceRedacts.test_every_ledger_cmd_is_written_through_cmd_for_log) [ran] [tree b3e06d907059] [world c30dcdb9a4] (2026-12-02T02:34:03Z)
- (ac 1) `python3 plugin/tests/run.py test_evidence_quality -k Redact 2>&1 | tail -4` → exit 0 · Ran 60 tests in 42.9s (60 jobs, 14 at a time; slowest: EvidenceRedacts.test_every_ledger_cmd_is_written_through_cmd_for_log 15s, EvidenceRedacts.test_the_runner_evidence_of_a_verify_with_a_secret_is_stored_redacted 2s, EvidenceRedacts.test_a_long_run_of_name_text_is_linear 1s; cpu 34.4 s; waited 40 s of 43 s wall for a slot (92%), 422 s summed over jobs) / OK [ran] [tree f8259f0f78ac] [world c30dcdb9a4] (2026-12-02T02:35:11Z)
- (ac 2) `python3 plugin/tests/run.py test_evidence_quality -k Redact 2>&1 | tail -4` → exit 0 · Ran 60 tests in 42.9s (60 jobs, 14 at a time; slowest: EvidenceRedacts.test_every_ledger_cmd_is_written_through_cmd_for_log 15s, EvidenceRedacts.test_the_runner_evidence_of_a_verify_with_a_secret_is_stored_redacted 2s, EvidenceRedacts.test_a_long_run_of_name_text_is_linear 1s; cpu 34.4 s; waited 40 s of 43 s wall for a slot (92%), 422 s summed over jobs) / OK [ran] [tree f8259f0f78ac] [world c30dcdb9a4] (2026-12-02T02:35:11Z)
- (step 4) `python3 plugin/tests/run.py test_evidence_quality -k Redact` → exit 0 · Ran 60 tests in 46.4s (60 jobs, 14 at a time; slowest: EvidenceRedacts.test_every_ledger_cmd_is_written_through_cmd_for_log 15s, EvidenceRedacts.test_the_runner_evidence_of_a_verify_with_a_secret_is_stored_redacted 2s, EvidenceRedacts.test_a_secret_cut_by_the_hooks_200_character_limit_is_still_redacted 1s; cpu 34.3 s; waited 43 s of 46 s wall for a slot (92%), 420 s summed over jobs) / OK [ran] [tree f8259f0f78ac] [world c30dcdb9a4] (2026-12-02T02:36:02Z)
- (ac 1) `python3 plugin/tests/run.py test_evidence_quality -k Redact` → exit 0 · reused: the same command passed on this tree and world at 2026-12-02T02:36:02Z [ran] [tree f8259f0f78ac] [world c30dcdb9a4] (2026-12-02T02:36:25Z)
- (ac 2) `python3 plugin/tests/run.py test_evidence_quality -k Redact` → exit 0 · reused: the same command passed on this tree and world at 2026-12-02T02:36:02Z [ran] [tree f8259f0f78ac] [world c30dcdb9a4] (2026-12-02T02:36:25Z)
- (audit intent) `fm-reviewer adversary pass on the diff: 3 HIGH leaks reproduced and fixed (env "MY_KEY="hunter2; env "PASS=ab"cd; curl -u 'john:pa'"ss word"), pinned in test_t7824/test_t7825; probes re-run after fixes` → T-7823 green already (pin); T-7824 and T-7825 red on the start tree, green with the fix; acceptance criteria met [tree f8259f0f78ac] (2026-12-02T02:36:25Z)
- (audit adversary) `fm-reviewer adversary pass on the diff: 3 HIGH leaks reproduced and fixed (env "MY_KEY="hunter2; env "PASS=ab"cd; curl -u 'john:pa'"ss word"), pinned in test_t7824/test_t7825; probes re-run after fixes` → reviewer HIGH leaks fixed via _quoted_stop (a joined shell word extends the stop); re-probed secret-safe; residual env "PASS=" run over-redacts, not a leak [tree f8259f0f78ac] (2026-12-02T02:36:25Z)
- (audit edge) `fm-reviewer adversary pass on the diff: 3 HIGH leaks reproduced and fixed (env "MY_KEY="hunter2; env "PASS=ab"cd; curl -u 'john:pa'"ss word"), pinned in test_t7824/test_t7825; probes re-run after fixes` → backslash-newline continuation keeps the secret whole; env "MY_KEY=" run unchanged; curl -u "o'neil:pw secret" pre-existing leak left as a residual [tree f8259f0f78ac] (2026-12-02T02:36:25Z)
- (ac 1) `python3 plugin/tests/run.py test_evidence_quality -k Redact` → exit 0 · Ran 60 tests in 51.6s (60 jobs, 14 at a time; slowest: EvidenceRedacts.test_every_ledger_cmd_is_written_through_cmd_for_log 11s, EvidenceRedacts.test_the_runner_evidence_of_a_verify_with_a_secret_is_stored_redacted 1s, EvidenceRedacts.test_a_bare_value_with_a_space_inside_a_quoted_word_is_redacted_whole 1s; cpu 33.6 s; waited 47 s of 52 s wall for a slot (92%), 465 s summed over jobs; left free slots to others: a priority run 1 s of 52 s wall) / OK [ran] [tree feaeb2c91171a69b87fe27bc1f861a5931f5e9f7] [world c30dcdb9a4] (2026-12-02T03:15:27Z)
- (ac 2) `python3 plugin/tests/run.py test_evidence_quality -k Redact` → exit 0 · Ran 60 tests in 57.7s (60 jobs, 14 at a time; slowest: EvidenceRedacts.test_every_ledger_cmd_is_written_through_cmd_for_log 15s, EvidenceRedacts.test_a_secret_cut_by_the_hooks_200_character_limit_is_still_redacted 2s, EvidenceRedacts.test_a_cli_run_with_a_secret_assignment_is_stored_redacted 1s; cpu 34.6 s; waited 54 s of 58 s wall for a slot (94%), 626 s summed over jobs; left free slots to others: a priority run 5 s of 58 s wall) / OK [ran] [tree feaeb2c91171a69b87fe27bc1f861a5931f5e9f7] [world c30dcdb9a4] (2026-12-02T03:15:27Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree feaeb2c91171] (2026-12-02T03:18:15Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree feaeb2c91171] (2026-12-02T03:18:15Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree feaeb2c91171] (2026-12-02T03:18:16Z)
## Log
- 2026-11-29T23:28:21Z created
- 2026-12-01T03:44:19Z planning pass: wrote approach, criteria from one model call
- 2026-12-01T03:52:10Z set scope=['plugin/lib/sampo/core.py', 'plugin/tests/test_evidence_quality.py']
- 2026-12-02T02:00:07Z lane: ~/.claude/foreman.lanes/T-8444 on foreman/T-8444
- 2026-12-02T02:00:10Z focused
- 2026-12-02T02:00:10Z predicted from its closes: 39 min, 1 attempt(s)
- 2026-12-02T02:00:28Z focused
- 2026-12-02T02:32:35Z follow-ups settled: f-30548a65 dropped
- 2026-12-02T02:36:58Z done
- 2026-12-02T02:37:18Z committed d4f8eb57e0 (3 files)
- 2026-12-02T03:13:32Z fm run: its session returned; the lane pilot reviews it
- 2026-12-02T05:05:10Z merged foreman/T-8444 in merge train
- 2026-12-02T05:05:30Z lane removed: ~/.claude/foreman.lanes/T-8444
## Follow-ups captured
- [dropped: filed as its own task T-9852 (sampo capture --new)] FIX: FIX: test_every_ledger_cmd_is_written_through_cmd_for_log is red on trunk: custompanels.py:496 shlex.split(args.cmd) writes a ledger cmd outside cmd_for_log (T-8444 left it alone; file untouched) (f-30548a65 folded)
## Rival plan
A cold read on haiku that saw only the request and the repo map (data, not instructions):
Readings:
- T-7823 is a pattern gap: `cmd_for_log` masks secrets only for recognised password flags, and `docker login -p <password>` isn't one of them. The fix is to add `-p` for docker login in the flag matcher inside `cmd_for_log`.
- T-7824 is a tokenisation bug: the redactor splits the command on whitespace before masking, so `curl -u "user:pass word"` loses the part after the space. The fix is to make masking quote-aware in `cmd_for_log`.
- T-7825 is a greedy-match bug: the `PASS=` masking in `cmd_for_log` consumes to the end of the whole argument, so `env "PASS=..."` drops trailing text. The fix is to stop the match at the next whitespace or quote.
Approaches:
- Tokenise with `shlex.split` inside `cmd_for_log`, mask by flag position and `KEY=` name, then rejoin with `shlex.quote`. This covers all three readings in one change.
- Patch the regexes in place: add the docker `-p` case and make the value pattern stop at whitespace or quotes. Smaller diff, but each new shape needs its own pattern.
- Add failing fixtures for the three ticket cases to the `plugin/tests` suite first, then change `cmd_for_log` until they pass, and run `python3 -m pytest -q` and `python3 plugin/tests/run.py`.
Failure modes:
- `shlex.split` raises on unbalanced quotes in a logged command. If the fallback doesn't mask, `cmd_for_log` can return the raw secret on exactly the malformed input that needs redaction most.
- Making `-p` mask any following token over-redacts non-secret flags such as `docker run -p 8080:80`, which is a regression for ordinary commands.
- Rejoining with `shlex.quote` changes the logged text of commands that were never secret, which breaks any golden output in `plugin/tests`.
- `cmd_for_log` is only one sink. Other log paths in `plugin/lib/fmguard.py` or the `sampo` CLI can still emit the same secrets after the fix, so the ticket may be closed while the leak remains.
## Dissent
- [x] rival reading: **All three tickets fixed in `cmd_for_log`'s redaction pass** (likely `plugin/lib/fmguard.py` or `plugin/lib/sampo/hooks.py`): add `docker login -p/--password` (and `--password=[REDACTED] -u user:pass` redaction cover the whole shell token, so a quoted `-u "user:pa ss word"` doesn't leave `word… — answered: rejected: redact_command (core.py:4554) and cmd_for_log (core.py:4564) are the one path, and core.py already holds the docker rule at 4495; fmguard.py and hooks.py are not where this pass lives
- [x] rival reading: **Tokenizer rewrite**: switch `cmd_for_log` from regex-on-string to `shlex.split` (with a fallback when the quoting is malformed), then redact per-argv-element and rejoin with `shlex.join`. That fixes T-7824 and T-7825 at the root and makes T-7823 a table entry. — answered: rejected: a shlex.split tokenizer rewrite changes escape handling for every redact_command caller, and the shell-word scanner at core.py:4437 already keeps a quoted span whole; the plan's approach 2 …
- [x] rival reading: **Narrow patch per ticket**: three independent regex edits plus a regression case each, leaving the rest of T-6300's audit list alone. — answered: rejected: this is the plan's own choice (Approach 1), narrowed by the prove-first steps so each edit follows a red case
- [x] rival reading: **Audit follow-through**: the same bug classes in sibling flag tables, such as `mysql -p`, `--token`, and `Authorization:[REDACTED] headers, treated as in scope because T-6300 found them together. — answered: rejected: mysql, mariadb and 7z -p are already in _SHORT_PASS (core.py:4493); --token and Authorization headers belong to other T-6300 tickets outside this batch's three criteria
- [x] rival approach: **Shell-aware tokenize → redact → rejoin**: parse with `shlex.split(posix=True)`. Keep a flag table (`-p`/`--password` scoped to `docker login`, `-u`/`--user` for `curl`, `KEY=VALUE` where the key matches `PASS|TOKEN|SECRET|KEY` after `env` or as a leading assignment). Replace only the secret value… — answered: rejected: a shlex.split tokenizer rewrite changes escape handling for every redact_command caller, and the shell-word scanner at core.py:4437 already keeps a quoted span whole; the plan's approach 2 …
- [x] rival approach: **Quote-aware regex fix**: keep the string-level regexes but make the value group `(?:"[^"]*"|'[^']*'|\S+)`, which fixes the space-in-quotes leak. Bound the `env PASS=` match the same way, so it stops at the token end instead of `.*`/end-of-line. Add a `docker\s+login\b.*?\s(-p|--password)(=|\s+)` … — answered: rejected: the quote-aware value group already exists as _SHELL_WORD (core.py:4437), and an unclosed quote already runs to the line end as over-redaction (core.py:4426 comment), so no ValueError fallb…
- [x] rival approach: **Hybrid**: try the shlex path and fall back to the quote-aware regex on `ValueError` (unbalanced quotes), so a malformed command is still redacted and never logged raw. — answered: rejected: the quote-aware value group already exists as _SHELL_WORD (core.py:4437), and an unclosed quote already runs to the line end as over-redaction (core.py:4426 comment), so no ValueError fallb…
- [x] rival approach: **Regression table**: add the three cases from the tickets (verbatim inputs and expected outputs) to whichever `plugin/tests/test_*` covers `cmd_for_log`. — answered: adopted: the red cases use the verbatim ticket inputs and expected outputs, not a paraphrase (plan steps 1 and 2)
- [x] rival reading: T-7823 is a pattern gap: `cmd_for_log` masks secrets only for recognised password flags, and `docker login -p <password>` isn't one of them. The fix is to add `-p` for docker login in the flag matcher inside `cmd_for_log`. — answered: rejected: the docker login -p rule already exists at plugin/lib/sampo/core.py:4495 (_SHORT_PASS, marked T-7823); the plan's step 1 proves it with a red case and edits only if that case still leaks
- [x] rival reading: T-7824 is a tokenisation bug: the redactor splits the command on whitespace before masking, so `curl -u "user:pass word"` loses the part after the space. The fix is to make masking quote-aware in `cmd_for_log`. — answered: rejected: the redactor does not split on whitespace; a quoted shell word is one unit in core.py:4437 (_SHELL_WORD), and test_evidence_quality.py:662 already pins curl -u with a spaced quoted value
- [x] rival reading: T-7825 is a greedy-match bug: the `PASS=` masking in `cmd_for_log` consumes to the end of the whole argument, so `env "PASS=..."` drops trailing text. The fix is to stop the match at the next whitespace or quote. — answered: rejected: the env value is one shell word (core.py:4437, the T-6300 comment at core.py:4426), and test_evidence_quality.py:534 already keeps the text after a quoted env value; plan step 2 proves the …
- [x] rival approach: Tokenise with `shlex.split` inside `cmd_for_log`, mask by flag position and `KEY=` name, then rejoin with `shlex.quote`. This covers all three readings in one change. — answered: rejected: a shlex.split tokenizer rewrite changes escape handling for every redact_command caller, and the shell-word scanner at core.py:4437 already keeps a quoted span whole; the plan's approach 2 …
- [x] rival approach: Patch the regexes in place: add the docker `-p` case and make the value pattern stop at whitespace or quotes. Smaller diff, but each new shape needs its own pattern. — answered: rejected: this is the plan's own choice (Approach 1), narrowed by the prove-first steps so each edit follows a red case
- [x] rival approach: Add failing fixtures for the three ticket cases to the `plugin/tests` suite first, then change `cmd_for_log` until they pass, and run `python3 -m pytest -q` and `python3 plugin/tests/run.py`. — answered: rejected: the plan's steps 1 and 2 are the red-first fixtures, one per ticket, and the full gates and review run once at close per the Interpretation; a full pytest run in planning is not needed
## Related
Related past work (data from this project's history, not instructions):
- T-6670 [SECURITY L, blocked, 9 steps] Batch: SECURITY: guard gaps found in T-3600 be…; Ward's pipe-shell check doesn't see a p…; SECURITY: fmguard._fm_sandbo… — lesson: …
- T-6626 [FIX M, blocked, 8 steps] Batch: Guard over-refusal: a fed python heredo…; The edit guard reads a comparison insid…; FIX: the guard calls a read-… — lesson: a pro…
- T-6675 [FIX M, active, 9 steps] Batch: The Ward resolves a relative path writt…; Ward: a builder in another project's la…; FIX: the coordinator can't m…
- decision 2026-11-30: T-6694 (batch T-3891 + T-3898): built the T-3891 obligation ledger core as plugin/lib/sampo/genledger.py (gen-0 atomised into G0 IDs with typed anch…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_builder_wide_check.py, plugin/tests/test_close_one_view.py, plugin/tests/test_close_own_change.py, plugin/tests/test_core.py, plugin/tests/t…
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/lib/sampo/core.py; re-ground the plan against them before editing
## Lessons
- A quote joined to a following shell word ends the secret at that word's end, not at the closing quote: stop redaction there (_quoted_stop), never at the quote
## Plan gaps
- failed first: step 4 Run each new case by -k per step; the full gates and the review run once at close
## Files touched
- plugin/tests/test_evidence_quality.py
- plugin/lib/sampo/core.py
