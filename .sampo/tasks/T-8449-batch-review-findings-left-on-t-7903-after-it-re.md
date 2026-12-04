---
id: T-8449
type: FIX
tier: M
status: planned
priority: urgent
scope: [plugin/agents/fm-resolver.md, plugin/lib/fmcli.py, plugin/lib/fmguard.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/control.py, plugin/lib/sampo/deadfeatures.py, plugin/lib/sampo/friction.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/lane_overlap.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/outside.py, plugin/lib/sampo/readme.py, plugin/lib/sampo/repeats.py, plugin/lib/sampo/train.py, plugin/lib/sampo/wardhead.py, plugin/tests/test_cli_speed.py, plugin/tests/test_control.py, plugin/tests/test_defect_classes.py, plugin/tests/test_drive_wait_queue.py, plugin/tests/test_friction.py, plugin/tests/test_guard.py, plugin/tests/test_help.py, plugin/tests/test_hooks.py, plugin/tests/test_land_merged.py, plugin/tests/test_lane_land.py, plugin/tests/test_outline_first.py, plugin/tests/test_outside.py, plugin/tests/test_pm_reopen.py, plugin/tests/test_private_sink_inventory.py, plugin/tests/test_repeats.py, plugin/tests/test_verify_check.py, plugin/tests/test_ward_head.py, plugin/lib/sampo/sentinel.py, plugin/lib/sampo/serve.py, plugin/lib/sampo/core.py, CHANGELOG.md, plugin/tests/test_serve.py, plugin/tests/test_sentinel.py]
depends_on: []
source: discovered
created: 2026-11-29T23:28:28Z
updated: 2026-12-03T05:38:57Z
asked: derived
batch: [T-8014, T-8030, T-8043, T-8047, T-8048, T-8056, T-8100, T-8264]
rival_at: 2026-12-02T08:23:55Z
rival_split: true
builder_model: haiku
lane_branch: worktree-agent-a7e02922325aeecc1
base: 4ced5e57a0d0582115b6685f6a2b469c30f8ba0f
base_tree: 3487c7d70595d7c6f28f646337b59f4139863574
predict_minutes: 48
predict_attempts: 1
plan0_at: 2026-12-02T08:54:36Z
plan0_scope: [plugin/agents/fm-resolver.md, plugin/lib/fmcli.py, plugin/lib/fmguard.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/control.py, plugin/lib/sampo/deadfeatures.py, plugin/lib/sampo/friction.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/lane_overlap.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/outside.py, plugin/lib/sampo/readme.py, plugin/lib/sampo/repeats.py, plugin/lib/sampo/train.py, plugin/lib/sampo/wardhead.py, plugin/tests/test_cli_speed.py, plugin/tests/test_control.py, plugin/tests/test_defect_classes.py, plugin/tests/test_drive_wait_queue.py, plugin/tests/test_friction.py, plugin/tests/test_guard.py, plugin/tests/test_help.py, plugin/tests/test_hooks.py, plugin/tests/test_land_merged.py, plugin/tests/test_lane_land.py, plugin/tests/test_outline_first.py, plugin/tests/test_outside.py, plugin/tests/test_pm_reopen.py, plugin/tests/test_private_sink_inventory.py, plugin/tests/test_repeats.py, plugin/tests/test_verify_check.py, plugin/tests/test_ward_head.py]
base_note: Calibration: this plan states Choice 60% where FIX M closes (488) held on the first finish 91% of the time: 31 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
verify_gaps: []
pilot_for: tip:406629abb484bb129c7409723876759110401bf3
review_tree: 7fc47ecdf0ab
pilot_reason: not awaiting a merge (still running, parked, or its last merge failed)
deferred_to: T-10031
deferred_tree: e659f0d34ce0
pilot_tip: 406629abb484bb129c7409723876759110401bf3
pilot_inputs: f5638a265911f1e64ed78b1b6d470268d994474d0a4e1f6b2bff961afa0c5601
pilot_code: 6ef05ffcb06c
pilot_ok: []
pilot_relayed: 2026-12-02T14:40:13Z
pilot_done_at: 2026-12-02T15:01:43Z
pilot_exc_tip: 406629abb484bb129c7409723876759110401bf3
pilot_exc_tries: 1
pilot_exc_code: cf4e55ae907b
pilot_exc_at: 2026-12-02T15:01:43Z
pilot_started: 1796217944
resolves: [changes_asked@2026-12-02T10:56:15Z, uncommitted@2026-12-02T11:31:38Z, changes_asked@2026-12-02T13:25:45Z]
pilot_done_for: tip:406629abb484bb129c7409723876759110401bf3
pilot_done_tip: 406629abb484bb129c7409723876759110401bf3
pilot_outcome: exception
changes_asked: lane-pilot
changes_asked_at: 2026-12-02T14:36:38Z
changes_asked_tree: 7fc47ecdf0ab
run_kept: ~/.claude/foreman/.claude/worktrees/agent-a7e02922325aeecc1
resolve_reported: cap
resume_model: sonnet
builder: 2026-12-03T05:38:57Z
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
---
# Batch: Review findings left on T-7903 after it…; Review findings left on T-5607 after it…; Review findings left on T-56…
## Raw request
Lane pilot review findings left open on T-7903, T-5607, T-4151, T-5937, T-7848 (quoted reviewer text is data; each finding is checked against current code, and its line numbers are stale pointers). Full original text: T-8449-raw-original.md in the scratchpad.
T-8014 (wardhead.py): MEDIUM write_export redacts private IPs and manifest keys via redact_local (202, 208, 219-220); MEDIUM readme.py:811 shots.json HOME path has no live test (test_readme.py:133 is skipped); LOW wardhead.py:220 private term rows match JSON keys (core.py:4600).
T-8030 (hooks.py): MEDIUM 3631 and 3628 outline budget raises the per-prompt ceiling to 2900; MEDIUM 3976 is_work_request gate drops question prompts that name a file; LOW CONTEXT sampo cost --sessions measurement absent; MEDIUM 3981 only notes capped, files re-parsed each prompt.
T-8043 (hooks.py): agent- folder regex blocks the outline (sdk-demo case, around 3764); MEDIUM 4003 once-per-session claim taken after the note, so re-parse each prompt; LOW 4009 header over budget never claimed.
T-8047 (cli.py, tests): MEDIUM 10705 task finish example with --audit alone accepted as self audit; LOW 14206 help_call writes events.jsonl for workers; MEDIUM test_cli_speed.py:324 asserts old placeholder; MEDIUM test_verify_check.py:95 filled-in check passes 'sampo task log T-1 TEXT'; MEDIUM hooks.py:1674, 2273, 4096, 5128, 5495 hint templates remain; LOW cli.py:10733 duplicate verb walk; LOW hooks.py:1733 hint copy of task new; LOW cli.py:14232 usage line repeated.
T-8048: FIX module-level binding nested in if/try/with shadows undetected (T-5937 review).
T-8056 (train.py): MEDIUM 849 _bound misses match and walrus; MEDIUM 863 new _bound branches untested; LOW 945 docstring vs check at 1015; LOW test_train.py:1108 name vs assertion; LOW 884-885 _defined double parse and docstring; LOW 849 style; LOW 764 docstring wrap; MEDIUM docs/map/files-lib-6.md:17 pure-insertion union kept without tests; LOW CHANGELOG.md:13 no mention of affected-test run.
T-8100 (sentinel.py, serve.py, cli.py, fmguard.py, docs): MEDIUM sentinel.py:651 foreman-run restart still live via pipewatch --service; MEDIUM serve.py:2697 and 2698 an old install unit stays enabled after the refusal; MEDIUM serve.py:340 RUN_MARK tells the user to run the refused command; MEDIUM MASTER.md:673 and docs/map/ops-3.md:35 describe the removed unit; LOW cli.py:13788 run --service help advertises it; LOW fmguard.py:146 and 11195 consent prompt for a refused action; LOW serve.py:375 foreign-install check untested.
T-8264 (FIX!): 3 tests red on trunk at 6f55c5dc8d with no edits in the lane: test_hooks StopOnlyWaits (two tests, waiting_on empty) and PluginPins.test_GuardFriction_an_update_is_never_covered_by_a_pin (stderr lacks update).
## Interpretation
Reading 1 (chosen): eight separate review-finding members in one lane, each keeping its own criteria and commit, in member order, each finding first judged against current code (line numbers are stale: the agent- check is at hooks.py:3764, not 3557; PROMPT_OUTLINE_BUDGET is at hooks.py:4172). Reading 2 (ruled out): one shared root cause behind all findings. Ruled out because the members touch different files (wardhead.py, readme.py, hooks.py, cli.py, train.py, sentinel.py) with different symptoms; the stale T-8030 question-gate finding is already contradicted by test_hooks.py:2066.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-8014: write_export redacts only the private terms, leaving private IPs and manifest keys intact — verify with `python3 -m pytest -q plugin/tests -k write_export`
- [ ] T-8014: shots.json records written by _write_records carry no home path — verify with `python3 -m pytest -q plugin/tests/test_readme.py -k write_records`
- [ ] T-8030 and T-8043: a prompt's outline is capped as one note, is not re-parsed each prompt, and an agent- folder name still gets it — verify with `python3 -m pytest -q plugin/tests/test_hooks.py -k prompt_outline`
- [ ] T-8047: the task finish usage example names a real audit, not a placeholder, and test_cli_speed agrees — verify with `python3 -m pytest -q plugin/tests/test_cli_speed.py plugin/tests/test_verify_check.py`
- [ ] T-8056: _bound binds for, with-as, except-as, while, else and finally names — verify with `python3 plugin/tests/run.py test_train -k bound_statement_forms`
- [ ] T-8100: a failed unit's restart does not name a run unit left by an older install — verify with `python3 -m pytest -q plugin/tests/test_sentinel.py`
- [ ] T-8264: the three trunk-red tests pass at HEAD — verify with `python3 -m pytest -q plugin/tests/test_hooks.py`
- [ ] CHANGELOG.md records sampo cost --sessions before and after the prompt-outline change — verify with `grep -n 'cost --sessions' CHANGELOG.md`
## Non-goals
## Approach (options → choice → why)
1) use what exists: fix each finding in the function that owns it, with its regression test beside the existing one (test_hooks.py:2030-2066 for the outline, test_train.py:928 for _bound, test_readme.py for shots.json). Likely outcome: small diffs on tests that already exist. Fails if: a stale finding gets fixed against an existing test that already asserts the right behaviour, so every finding is read against its test first. 2) do less: fix only the public-data leak (wardhead write_export) and the per-prompt cap, and file the rest as follow-ups. Likely outcome: two members closed, six filed. Fails if: the filed members stay red on trunk and the lane is refused again. 3) measure first: record additionalContext length and map.outline call counts before choosing any budget, then fix. Likely outcome: numbers decide the cap. Fails if the measurement is noise on this machine. Choice 1 (60%): each member has its own failing test and its own criterion, and the existing tests already name the behaviour; option 3's numbers are taken inside option 1's step 3.
## Risks and rollback
The hook change alters additionalContext for every prompt that names a file, so the cap must hold for the whole note. The wardhead change decides which private data leaves the machine in a public export, so every private term must stay masked. The train _bound change decides whether a land is refused, so a wrong binding can block or wrongly accept a union. Rollback: revert the lane's merge commit; each member is its own commit inside the batch.
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanes.py, plugin/tests/test_hooks.py, plugin/lib/sampo/core.py, CHANGELOG.md, plugin/tests/test_guard.py; past FIXes T-3538, T-5906, T-5907, T-6188, T-6332.
## Execution prompt
## Steps
1. [x] Red first on the repro fixtures: an agent-sdk-demo folder, a 750-line callcards.py with 150 defs, a generated 600-line module with no top-level defs, a shots.json with a HOME path, and a private term rows in private-terms.json. Read each finding in full from its source audit, confirm it reproduces, run -k and record the red
2. [x] Fix in member order: T-8014 (wardhead.py write_export and readme.py _write_records), T-8030 and T-8043 (hooks.py prompt outline: one cap over the whole note, the claim taken before the parse, the agent- name), T-8047 (cli.py task finish example), T-8056 (train.py _bound forms), T-8100 (sentinel.py restart), T-8264 (the three trunk-red tests); a finding that does not reproduce closes as stale with its red run in the log
3. [x] Record additionalContext length and map.outline call counts with sampo cost --sessions before and after in CHANGELOG.md
4. [x] Close: python3 -m pytest -q plugin/tests/test_hooks.py plugin/tests/test_readme.py plugin/tests/test_cli_speed.py plugin/tests/test_sentinel.py plugin/tests/test_verify_check.py and python3 plugin/tests/run.py test_train -k bound_statement_forms
## Resume here
<!-- auto -->
- 2026-12-02T15:34:26Z steps 4/4 done
- git: worktree-agent-a7e02922325aeecc1; 12 uncommitted: CHANGELOG.md, plugin/lib/fmguard.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/sentinel.py, plugin/lib/sampo/serve.py, plugin/lib/sampo/train.py, plugin/lib/sampo/wardhead.py, plugin/tests/test_cli_speed.py
- touched since last checkpoint: plugin/tests/test_hooks.py
- failures met: test_train.py:0: assertionerror; 0 deselected in 0.0s; 0 failed, 0 passed, 0 deselected, 0 subtests passed in 0.0s (0:0:0)
## Docs impact
## Verification evidence
- (ac 5) `python3 plugin/tests/run.py test_train -k bound_statement_forms` → ✗ exit 1 · Ran 1 tests in 12.9s (1 jobs, 14 at a time; slowest: InsertionUnionLib 1s; cpu 6.0 s) / FAILED (1 classes: test_train.InsertionUnionLib) [ran] [tree b5f4bffe88b1] [world c30dcdb9a4] (2026-12-02T08:55:28Z)
- (ac 5) `python3 plugin/tests/run.py test_train -k bound_statement_forms` → exit 0 · Ran 1 tests in 4.8s (1 jobs, 14 at a time; slowest: InsertionUnionLib 1s; cpu 1.7 s) / OK [ran] [tree 8361009b268b] [world c30dcdb9a4] (2026-12-02T08:55:53Z)
- (step 2) `python3 plugin/tests/run.py test_train -k bound_statement_forms` → exit 0 · Ran 1 tests in 4.8s (1 jobs, 14 at a time; slowest: InsertionUnionLib 1s; cpu 1.7 s) / OK [ran] [tree 8361009b268b] [world c30dcdb9a4] (2026-12-02T08:55:53Z)
- (ac 2) `python3 -m pytest -q plugin/tests/test_readme.py -k write_records` → exit 0 · .                                                                        [100%] / 1 passed, 32 deselected in 0.44s [ran] [tree 671a8c2c35af] [world c30dcdb9a4] (2026-12-02T09:01:00Z)
- (step 4) `python3 -m pytest -q plugin/tests/test_readme.py -k write_records` → exit 0 · .                                                                        [100%] / 1 passed, 32 deselected in 0.44s [ran] [tree 671a8c2c35af] [world c30dcdb9a4] (2026-12-02T09:01:00Z)
- (ac 2) `python3 -m pytest -q plugin/tests/test_readme.py -k write_records` → exit 0 · .                                                                        [100%] / 1 passed, 32 deselected in 0.75s [ran] [tree d70fa30a6c3b] [world c30dcdb9a4] (2026-12-02T09:09:52Z)
- (step 1) `python3 -m pytest -q plugin/tests/test_readme.py -k write_records` → exit 0 · .                                                                        [100%] / 1 passed, 32 deselected in 0.75s [ran] [tree d70fa30a6c3b] [world c30dcdb9a4] (2026-12-02T09:09:52Z)
- (ac 4) `python3 -m pytest -q plugin/tests/test_cli_speed.py plugin/tests/test_verify_check.py` → ✗ exit 1 · SUBFAILED(verb='task auto') plugin/tests/test_verify_check.py::VerifyCheck::test_examples_cover_every_verb_with_required_arguments / 1 failed, 22 passed, 111 subtests passed in 25.45s [ran] [tree 02b7dc885b7e] [world c30dcdb9a4] (2026-12-02T09:16:23Z)
- (ac 4) `python3 -m pytest -q plugin/tests/test_cli_speed.py plugin/tests/test_verify_check.py` → exit 0 · ......................           [100%] / 22 passed, 112 subtests passed in 31.82s [ran] [tree 82f609738004] [world c30dcdb9a4] (2026-12-02T09:20:08Z)
- (step 3) `python3 -m pytest -q plugin/tests/test_cli_speed.py plugin/tests/test_verify_check.py` → exit 0 · ......................           [100%] / 22 passed, 112 subtests passed in 31.82s [ran] [tree 82f609738004] [world c30dcdb9a4] (2026-12-02T09:20:08Z)
- (ac 5) `python3 plugin/tests/run.py test_train -k bound_statement_forms` → exit 0 · Ran 1 tests in 9.0s (1 jobs, 14 at a time; slowest: InsertionUnionLib 1s; cpu 1.7 s) / OK [ran] [tree 882c463027b8] [world c30dcdb9a4] (2026-12-02T09:21:45Z)
- (ac 6) `python3 -m pytest -q plugin/tests/test_sentinel.py` → exit 0 · .........                                                                [100%] / 81 passed in 1.12s [ran] [tree e4c83ae124d5] [world c30dcdb9a4] (2026-12-02T09:23:23Z)
- (ac 7) `python3 -m pytest -q plugin/tests/test_hooks.py` → exit 0 · .................................................................... [ 18%] / ............................... [ran] [tree e4c83ae124d5] [world c30dcdb9a4] (2026-12-02T09:26:40Z)
- (ac 6) `python3 -m pytest -q plugin/tests/test_sentinel.py` → exit 0 · .........                                                                [100%] / 81 passed in 1.74s [ran] [tree e4c83ae124d5] [world c30dcdb9a4] (2026-12-02T09:57:58Z)
- (ac 3) `python3 -m pytest -q plugin/tests/test_hooks.py -k prompt_outline` → exit 0 · .............                                                            [100%] / 13 passed, 715 deselected in 13.47s [ran] [tree e4c83ae124d5] [world c30dcdb9a4] (2026-12-02T09:58:14Z)
- (ac 4) `python3 -m pytest -q plugin/tests/test_cli_speed.py plugin/tests/test_verify_check.py` → exit 0 · ......................           [100%] / 22 passed, 112 subtests passed in 24.66s [ran] [tree e4c83ae124d5] [world c30dcdb9a4] (2026-12-02T09:58:42Z)
- (ac 5) `python3 plugin/tests/run.py test_train -k bound_statement_forms` → exit 0 · Ran 1 tests in 24.2s (1 jobs, 14 at a time; slowest: InsertionUnionLib 1s; cpu 1.7 s; waited 20 s of 24 s wall for a slot (83%), 20 s summed over jobs) / OK [ran] [tree e4c83ae124d5] [world c30dcdb9a4] (2026-12-02T09:59:11Z)
- (ac 1) `python3 -m pytest -q plugin/tests -k write_export` → exit 0 · .                                                                        [100%] / 1 passed, 21123 deselected in 17.44s [ran] [tree e4c83ae124d5] [world c30dcdb9a4] (2026-12-02T09:59:37Z)
- (ac 2) `python3 -m pytest -q plugin/tests/test_readme.py -k write_records` → exit 0 · .                                                                        [100%] / 1 passed, 32 deselected in 1.47s [ran] [tree e4c83ae124d5] [world c30dcdb9a4] (2026-12-02T09:59:45Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree e4c83ae124d5] (2026-12-02T10:28:52Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree e4c83ae124d5] (2026-12-02T10:28:53Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree e4c83ae124d5] (2026-12-02T10:31:06Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree e4c83ae124d5] (2026-12-02T10:31:06Z)
- (audit intent) `fm audit run (findings deferred to T-10010)` → ok [tree fc1fc6f441b6] (2026-12-02T10:35:39Z)
- (audit adversary) `fm audit run (findings deferred to T-10010)` → ok [tree fc1fc6f441b6] (2026-12-02T10:35:41Z)
- (audit edge) `fm audit run (findings deferred to T-10010)` → ok [tree fc1fc6f441b6] (2026-12-02T10:35:42Z)
- (audit operator) `fm audit run (findings deferred to T-10010)` → ok [tree fc1fc6f441b6] (2026-12-02T10:35:42Z)
- (audit maintainer) `fm audit run (findings deferred to T-10010)` → ok [tree fc1fc6f441b6] (2026-12-02T10:35:43Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 4250cede5339] (2026-12-02T12:25:19Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 4250cede5339] (2026-12-02T12:25:20Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 4250cede5339] (2026-12-02T12:25:56Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree 4250cede5339] (2026-12-02T12:25:56Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree e659f0d34ce0] (2026-12-02T12:32:15Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree e659f0d34ce0] (2026-12-02T12:32:16Z)
- (audit intent) `fm audit run (findings deferred to T-10031)` → ok [tree e659f0d34ce0] (2026-12-02T12:32:17Z)
- (audit operator) `fm audit run (findings deferred to T-10031)` → ok [tree e659f0d34ce0] (2026-12-02T12:32:18Z)
- (audit maintainer) `fm audit run (findings deferred to T-10031)` → ok [tree e659f0d34ce0] (2026-12-02T12:32:19Z)
- (audit intent) `fm audit run (findings deferred to T-10031)` → ok [tree e659f0d34ce0] (2026-12-02T12:45:03Z)
- (audit adversary) `fm audit run (findings deferred to T-10031)` → ok [tree e659f0d34ce0] (2026-12-02T12:45:04Z)
- (audit edge) `fm audit run (findings deferred to T-10031)` → ok [tree e659f0d34ce0] (2026-12-02T12:45:05Z)
- (audit operator) `fm audit run (findings deferred to T-10031)` → ok [tree e659f0d34ce0] (2026-12-02T12:45:06Z)
- (audit maintainer) `fm audit run (findings deferred to T-10031)` → ok [tree e659f0d34ce0] (2026-12-02T12:45:07Z)
- (audit intent) `fm audit run (findings deferred to T-10031)` → ok [tree e659f0d34ce0] (2026-12-02T13:08:42Z)
- (audit adversary) `fm audit run (findings deferred to T-10031)` → ok [tree e659f0d34ce0] (2026-12-02T13:08:43Z)
- (audit edge) `fm audit run (findings deferred to T-10031)` → ok [tree e659f0d34ce0] (2026-12-02T13:08:43Z)
- (audit operator) `fm audit run (findings deferred to T-10031)` → ok [tree e659f0d34ce0] (2026-12-02T13:08:44Z)
- (audit maintainer) `fm audit run (findings deferred to T-10031)` → ok [tree e659f0d34ce0] (2026-12-02T13:08:44Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 6525030ba692] (2026-12-02T14:35:06Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 6525030ba692] (2026-12-02T14:37:15Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 6525030ba692] (2026-12-02T14:37:15Z)
- (ac 1) `timeout 900 python3 -m pytest -q plugin/tests -k write_export 2>&1 | tail -15` → exit 0 · ..                                                                       [100%] / 2 passed, 21132 deselected in 9.21s [ran] [tree 7fc47ecdf0ab] [world c30dcdb9a4] (2026-12-02T15:02:09Z)
- (ac 7) `timeout 900 python3 -m pytest -q plugin/tests/test_hooks.py 2>&1 | tail -3` → exit 0 · -- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html / 734 passed, 8 warnings, 538 subtests passed in 409.76s (0:06:49) [ran] [tree 66876642369f] [world c30dcdb9a4] (2026-12-02T15:41:53Z)
## Log
- 2026-11-29T23:28:28Z created
- 2026-12-02T08:43:18Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8449.builder.md
- 2026-12-02T08:54:36Z focused
- 2026-12-02T08:54:36Z predicted from its closes: 48 min, 1 attempt(s)
- 2026-12-02T08:55:01Z focused
- 2026-12-02T09:04:41Z steer (lead, security review of 4508f8911d): keep c.redact_local on every exported string value, walked per value by _public_value so JSON keys stay; _public_text drops IP, other-home and Claude-home redaction in a public export: rejected. The intent MEDIUM (IPs replaced) is answered: the export is public text, the privacy rule outranks fidelity.
- 2026-12-02T10:35:56Z lane pilot: changes needed: intent, adversary, edge, operator, maintainer after 1 fix round (sampo: refused: T-8449 not accepted, nothing recorded: the close would refuse this lane: edited outside scope [plugin/agents/fm-resolver.md, plugin/lib/fmcli.py, plugin/lib/fmguard.py, plugin/lib/sampo/cli.py, plugin/li
- 2026-12-02T11:55:57Z lane pilot: a headless agent resolved the stopped lane; it returns to the review
- 2026-12-02T12:25:58Z lane pilot: its worktree changed during review (uncommitted edits at 7e6ad3fdeb2a); changed: 'plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/wardhead.py'; nothing accepted, rerun the pilot
- 2026-12-02T13:08:49Z lane pilot: sampo: refused: T-8449 not accepted, nothing recorded: the close would refuse this lane: edited outside scope [plugin/agents/fm-resolver.md, plugin/lib/fmcli.py, plugin/lib/fmguard.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/control.py, plugin/lib/sampo/deadfeatures.py, plugin/lib/sampo/friction.p
- 2026-12-02T14:21:23Z lane pilot: a headless agent resolved the changes the review asked for; it returns to the review
- 2026-12-02T14:40:14Z lane pilot: changes needed: intent, adversary, edge, operator, maintainer after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-12-02T15:01:14Z lane pilot: lane pilot resolve gave up on the changes the review asked for after 2 tries (causes: unknown, unknown): the lane waits for a person
- 2026-12-02T15:01:43Z lane pilot: not awaiting a merge (still running, parked, or its last merge failed)
- 2026-12-02T15:32:54Z scope widened: plugin/lib/sampo/{sentinel,serve,core,train,wardhead,hooks}.py, plugin/lib/fmguard.py, CHANGELOG.md, plugin/tests/{test_serve,test_cli_speed,test_hooks}.py: the pilot's findings span these files (sentinel guard, run --service off, shared redaction, shared outline helpers, bound stmts, guard text)
- 2026-12-02T15:33:00Z set scope=['plugin/agents/fm-resolver.md', 'plugin/lib/fmcli.py', 'plugin/lib/fmguard.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/control.py', 'plugin/lib/sampo/deadfeatures.py', 'plugin/lib/sampo/friction.py', 'plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/lane_overlap.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/outside.py', 'plugin/lib/sampo/readme.py', 'plugin/lib/sampo/repeats.py', 'plugin/lib/sampo/train.py', 'plugin/lib/sampo/wardhead.py', 'plugin/tests/test_cli_speed.py', 'plugin/tests/test_control.py', 'plugin/tests/test_defect_classes.py', 'plugin/tests/test_drive_wait_queue.py', 'plugin/tests/test_friction.py', 'plugin/tests/test_guard.py', 'plugin/tests/test_help.py', 'plugin/tests/test_hooks.py', 'plugin/tests/test_land_merged.py', 'plugin/tests/test_lane_land.py', 'plugin/tests/test_outline_first.py', 'plugin/tests/test_outside.py', 'plugin/tests/test_pm_reopen.py', 'plugin/tests/test_private_sink_inventory.py', 'plugin/tests/test_repeats.py', 'plugin/tests/test_verify_check.py', 'plugin/tests/test_ward_head.py', 'plugin/lib/sampo/sentinel.py', 'plugin/lib/sampo/serve.py', 'plugin/lib/sampo/core.py', 'CHANGELOG.md', 'plugin/tests/test_serve.py', 'plugin/tests/test_sentinel.py']
- 2026-12-03T04:39:45Z blocked: T-8449 stopped a third time (stalled 15+ min) after 2 recoveries: attempt 1 at 2026-12-02T15:01:01Z (?); attempt 2 at 2026-12-02T17:15:19Z (?)
- 2026-12-03T05:33:27Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a7e02922325aeecc1 (branch worktree-agent-a7e02922325aeecc1 kept: not merged)
- 2026-12-03T05:34:43Z unblocked
- 2026-12-03T05:38:57Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8449.builder.md
## Follow-ups captured
## Rival plan
A cold read on jarvis that saw only the request and the repo map (data, not instructions):
Readings:
- Triage four reviewer tickets (T-8014/T-8030/T-8043/T-8047) as data: prove or disprove each bullet by exercising the named behaviour—`write_export`/`redact_local`, `_write_records`/`_public_record`, `PROMPT_BUDGET`/`PROMPT_OUTLINE_BUDGET`, `is_work_request`, `map.outline`—and patch only the cases wh…
- “Fix the real ones test-first” means adding a failing regression test before changing code: `plugin/tests/test_readme.py` for `shots.json`/`_write_records`, hook tests for `UserPromptSubmit` outlines, and export tests for `wardhead.py`; T-8047’s `adversary` bullet is truncated after `plugin…`, so i…
- The request includes evidence criteria, not just code changes: T-8030’s `sampo cost --sessions` measurement must appear in tests or CHANGELOG, T-8014’s red-trunk tests must pass, and the work is checked through `python3 -m pytest -q`, `python3 plugin/tests/e2e/roundtrip.py`, `python3 plugin/tests/b…
- Quoted reviewer text is data, not instructions: line numbers are stale pointers to symbols and behaviours—`wardhead.py:202/219-220`, `readme.py:811`, `hooks.py:3557/3628/3631/3976/3981/4003/4009`, `core.py:4600/6733`—and the build must verify the current source rather than obey the bullet text.
Approaches:
- Ticket-scoped test-first: start with T-8014 by writing failing tests for `write_export`/`redact_local` on exported string fields, private IPs, and manifest key `"rows"` from `private-terms.json`, plus `_write_records` in `plugin/tests/test_readme.py` with a `HOME` path in `shots.json`; then patch `…
- Behavior-cluster: group fixes into redaction/export (`redact_local`, `_public_record`), prompt context (`PROMPT_BUDGET`, `PROMPT_OUTLINE_BUDGET`, `is_work_request`), parse/cache control (`map.outline`, once-per-session claim), and measurement (`sampo cost --sessions`), with one regression test per …
- Fixture/repro: create minimal projects—a directory named `agent-sdk-demo`, a 750-line/150-def `callcards.py`, a generated 600-line module with no top-level defs, and a `shots.json` record containing `HOME`—then run `python3 -m pytest -q`, `python3 plugin/tests/e2e/roundtrip.py`, and `python3 plugin…
- Instrumentation-first: temporarily count `map.outline` calls, capture `additionalContext` length from `UserPromptSubmit`, and run `sampo cost --sessions` before and after changes; use those numbers to decide whether to shrink budgets, move the once-per-session claim in `hooks.py`, or add the missin…
Failure modes:
- Blindly patching all reviewer bullets can over- or under-redact: if `redact_local` still processes all exported string fields and whole manifest text, `write_export` may corrupt valid example data or still leak private IPs/home paths; if the `core.py:4600` term regex still matches JSON keys, a mani…
- Skipped or weak tests hide the fix: `plugin/tests/test_readme.py:133` `Shots` only runs with headless Chromium and has no home path, so `_write_records`/`_public_record` changes for `shots.json` may be unverified; hook tests that only count outline rows miss `additionalContext` overflow caused by r…
- Budget/cache fixes regress prompt behaviour: leaving `PROMPT_BUDGET` plus `PROMPT_OUTLINE_BUDGET` as separate ceilings violates the per-prompt cap; gating on `c.is_work_request`/`_WORK_VERB` still suppresses outlines for questions or bug reports; claiming files only after a successful note leaves g…
- Incomplete or stale task data distorts scope: T-8047’s `adversary` finding is truncated after `plugin…`, and line-number references such as `hooks.py:3631` may drift; treating the truncated finding as actionable, or omitting the required `sampo cost --sessions` measurement, leaves the lane pilot’s …
## Dissent
- [x] rival reading: Triage four reviewer tickets (T-8014/T-8030/T-8043/T-8047) as data: prove or disprove each bullet by exercising the named behaviour—`write_export`/`redact_local`, `_write_records`/`_public_record`, `PROMPT_BUDGET`/`PROMPT_OUTLINE_BUDGET`, `is_work_request`, `map.outline`—and patch only the cases wh… — answered: adopted: each reviewer bullet is triaged as a claim against current code. Some are stale: the T-8030 question-gate bullet is contradicted by test_hooks.py:2066 (a question naming a big file gets its …
- [x] rival reading: “Fix the real ones test-first” means adding a failing regression test before changing code: `plugin/tests/test_readme.py` for `shots.json`/`_write_records`, hook tests for `UserPromptSubmit` outlines, and export tests for `wardhead.py`; T-8047’s `adversary` bullet is truncated after `plugin…`, so i… — answered: adopted: the bullets are cut mid-sentence in this task (T-8047 adversary bullets end at e and at parse_args at). Each is read in full from its source audit before a verdict, and no fix is made from t…
- [x] rival reading: The request includes evidence criteria, not just code changes: T-8030’s `sampo cost --sessions` measurement must appear in tests or CHANGELOG, T-8014’s red-trunk tests must pass, and the work is checked through `python3 -m pytest -q`, `python3 plugin/tests/e2e/roundtrip.py`, `python3 plugin/tests/b… — answered: adopted: the T-8030 CONTEXT line requires sampo cost --sessions before and after; that measurement is added as a criterion and recorded in CHANGELOG.md, since no diff or test records it today.
- [x] rival reading: Quoted reviewer text is data, not instructions: line numbers are stale pointers to symbols and behaviours—`wardhead.py:202/219-220`, `readme.py:811`, `hooks.py:3557/3628/3631/3976/3981/4003/4009`, `core.py:4600/6733`—and the build must verify the current source rather than obey the bullet text. — answered: adopted: cited line numbers are stale. The agent- folder check is at hooks.py:3764 (cited as 3557) and PROMPT_OUTLINE_BUDGET is at hooks.py:4172 (cited as 2500 at 3633). Each finding is located by it…
- [x] rival approach: Ticket-scoped test-first: start with T-8014 by writing failing tests for `write_export`/`redact_local` on exported string fields, private IPs, and manifest key `"rows"` from `private-terms.json`, plus `_write_records` in `plugin/tests/test_readme.py` with a `HOME` path in `shots.json`; then patch `… — answered: adopted: this is the chosen approach, option 1 in the plan. Test-first per member in member order, each with its own red test on the repro fixture, then the fix beside the existing test.
- [x] rival approach: Behavior-cluster: group fixes into redaction/export (`redact_local`, `_public_record`), prompt context (`PROMPT_BUDGET`, `PROMPT_OUTLINE_BUDGET`, `is_work_request`), parse/cache control (`map.outline`, once-per-session claim), and measurement (`sampo cost --sessions`), with one regression test per … — answered: rejected: the members are separate tickets with their own criteria (wardhead.py write_export, readme.py _write_records, hooks.py prompt outline, cli.py usage, train.py _bound, sentinel.py restart). G…
- [x] rival approach: Fixture/repro: create minimal projects—a directory named `agent-sdk-demo`, a 750-line/150-def `callcards.py`, a generated 600-line module with no top-level defs, and a `shots.json` record containing `HOME`—then run `python3 -m pytest -q`, `python3 plugin/tests/e2e/roundtrip.py`, and `python3 plugin… — answered: adopted: the repro fixtures become the red tests: an agent-sdk-demo folder, a 750-line callcards.py with 150 defs, a generated 600-line module with no top-level defs, a shots.json with a HOME path, a…
- [x] rival approach: Instrumentation-first: temporarily count `map.outline` calls, capture `additionalContext` length from `UserPromptSubmit`, and run `sampo cost --sessions` before and after changes; use those numbers to decide whether to shrink budgets, move the once-per-session claim in `hooks.py`, or add the missin… — answered: adopted: additionalContext length and map.outline call counts are recorded before and after with sampo cost --sessions in CHANGELOG.md, as step 3 of the plan. The test counts calls itself rather than…
## Related
Related past work (data from this project's history, not instructions):
- T-8369 [FIX M, active, 7 steps] Batch: Review findings left on T-6342 after it…; Review findings left on T-5732 after it…; Review findings left on T-63… — lesson: a guar…
- T-6659 [FIX L, blocked, 9 steps] Batch: An active task's focus dropped without …; Merge train probes run each lane on the…; T-4487 follow-ups: a securit… — lesson: a fix…
- T-8407 [FIX M, done, 5 steps] Batch: Review findings left on T-7047 after it…; Review findings left on T-7279 after it…; A lane stacked on a blocked … — lesson: a reset …
- decision 2026-11-29: T-7848 step 1: keep sampo run --service, delete nothing
- the similar finished task took 5 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_batch.py, plugin/tests/test_accept_check.py, plugin/tests/test_accept_harness.py, plugin/tests/test_accept_restart.py, plugin/tests/t…
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/lib/fmguard.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/control.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py, plugin/lib/sampo/wardhead.py, plugin/test…; re-ground the plan against them before editing
