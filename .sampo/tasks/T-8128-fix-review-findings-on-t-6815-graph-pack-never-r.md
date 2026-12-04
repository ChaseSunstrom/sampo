---
id: T-8128
type: FIX
tier: S
status: blocked
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-29T18:00:59Z
updated: 2026-12-01T15:46:06Z
asked: derived
lane: ~/.claude/foreman.lanes/T-6815
lane_branch: foreman/T-6815
base: 86b806ae4b1aed1df7131f2626276090bc8c01c9
base_tree: e4da1050f7898c9b8d16bd46b163a7bd9db50795
predict_minutes: 12
predict_attempts: 1
plan0_at: 2026-11-29T18:01:05Z
plan0_scope: []
lane_started: 2026-11-29T18:01:19Z
review_tree: e0285be73ab4
run_kept: ~/.claude/foreman.lanes/T-6815
resume_why: the land parked the lane: red_after_merge; its andon: # ANDON: scope of the idempotence check (callcards.py:257, :2544) (decide it with your default, record it with sampo decide, then run sampo lane andon in the lane)
recoveries: [run_unfinished@2026-11-29T19:22:41Z, run_unfinished@2026-11-29T19:37:20Z, run_unfinished@2026-11-30T16:39:55Z]
pilot_for: 2026-11-30T19:41:19Z
pilot_tip: e826ee38fa4c0a07acd44f95bed6addbe3ceedb6
pilot_inputs: 0a7d484e82f4583f3a54150a04ee0f8ffd64c9a08db5dd1cb299d68f925f0e04
pilot_code: a17b29229de6
pilot_ok: [operator:e826ee38fa4c0a07acd44f95bed6addbe3ceedb6]
pilot_reason: 
pilot_done_at: 2026-11-30T19:58:24Z
pilot_exc_tip: e826ee38fa4c0a07acd44f95bed6addbe3ceedb6
pilot_exc_tries: 1
pilot_exc_code: a17b29229de6
pilot_exc_at: 2026-11-30T19:34:56Z
resume_model: sonnet
deferred_to: T-9040
deferred_tree: e0285be73ab4
reviewed_tip: 9b074bd257d89f878f0866eb9b9cf43fbbc29fa9
ptier: risky
ptier_why: sensitive: plugin/lib/fmguard.py, plugin/tests/test_guard.py, plugin/tests/test_guard_cases.py, 5 left out; hook, guard, schema or migration path: plugin/hooks/compact, plugin/lib/fmguard.py, plugin/tests/test_guard.py, 4 left out
accepted_tip: 9b074bd257d89f878f0866eb9b9cf43fbbc29fa9
accepted_at: 1796068702.8
pilot_started: 1796067387
resolves: [merge_conflict@2026-11-30T19:01:27Z, changes_asked@2026-11-30T19:36:27Z, changes_asked@2026-11-30T19:36:51Z]
builder_returned: 2026-11-30T19:41:19Z
returned_tip: 9159c18bab60418ffe6dbf7baab4039559876271
lane_passed: {"tree": "469c4585fe68dbfce9aa25ca85c4bdb603f310c5", "cmds": ["python3 plugin/tests/run.py -k test_graph -k test_callcards -k test_instruments -k test_dataproof"]}
pilot_done_for: 2026-11-30T19:41:19Z
pilot_done_tip: 9159c18bab60418ffe6dbf7baab4039559876271
pilot_outcome: accepted
inferred_deps: [T-6815]
inferred_why: T-6815: named in its request
lane_stop: refused 2026-12-01T01:27:07Z
lane_stop_tip: 9b074bd257d89f878f0866eb9b9cf43fbbc29fa9
parked_tip: 9b074bd257d89f878f0866eb9b9cf43fbbc29fa9
parked_for: T-9536
---
# Fix review findings on T-6815: graph pack NEVER rule, md-append-bullet idempotent, card fuzz help, data --sql CSV/BOM/overflow/errors, night dry-run card fuzz
## Raw request
> Fix review findings on T-6815: graph pack NEVER rule, md-append-bullet idempotent, card fuzz help, data --sql CSV/BOM/overflow/errors, night dry-run card fuzz
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] the review findings on the T-6815 lane are fixed and their tests pass — verify with `python3 plugin/tests/run.py -k test_graph -k test_callcards -k test_instruments -k test_dataproof`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] fix each finding test-first in its file, then run the tests  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 9442cc3efb9f] (2026-11-30T05:52:33Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 9442cc3efb9f] (2026-11-30T05:52:34Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 99f79316d10e] (2026-11-30T07:21:15Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 99f79316d10e] (2026-11-30T07:21:17Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 5e0a15fd675b] (2026-11-30T07:31:02Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 5e0a15fd675b] (2026-11-30T07:31:02Z)
- (audit intent) `fm audit run (findings deferred to T-8703)` → ok [tree 5e0a15fd675b] (2026-11-30T07:31:04Z)
- (audit edge) `fm audit run (findings deferred to T-8703)` → ok [tree 5e0a15fd675b] (2026-11-30T07:31:05Z)
- (audit maintainer) `fm audit run (findings deferred to T-8703)` → ok [tree 5e0a15fd675b] (2026-11-30T07:31:06Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 5883f37dee75] (2026-11-30T09:10:09Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 5883f37dee75] (2026-11-30T09:10:09Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 5883f37dee75] (2026-11-30T09:10:09Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 8ee851ca3342] (2026-11-30T18:08:25Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 8ee851ca3342] (2026-11-30T18:08:25Z)
- (audit intent) `fm audit run (findings deferred to T-8983)` → ok [tree 8ee851ca3342] (2026-11-30T18:08:26Z)
- (audit operator) `fm audit run (findings deferred to T-8983)` → ok [tree 8ee851ca3342] (2026-11-30T18:08:27Z)
- (audit maintainer) `fm audit run (findings deferred to T-8983)` → ok [tree 8ee851ca3342] (2026-11-30T18:08:27Z)
- (ac 1) `python3 plugin/tests/run.py -k test_graph -k test_callcards -k test_instruments -k test_dataproof` → exit 0 · Ran 293 tests in 74.8s (90 jobs, 16 at a time; slowest: Seeds 34s, ModelStep 16s, Hooks.test_the_overhead_of_a_hook_over_a_no_op_script_is_measured_and_printed 16s; cpu 66.0 s; waited 59 s of 75 s wall for a slot (79%), 552 s summed over jobs) / OK [ran] [tree 469c4585fe68dbfce9aa25ca85c4bdb603f310c5] [world c30dcdb9a4] (2026-11-30T19:06:30Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 469c4585fe68] (2026-11-30T19:15:43Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 469c4585fe68] (2026-11-30T19:15:44Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree f058d330a5e7] (2026-11-30T19:27:48Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 17c7828dff90] (2026-11-30T19:48:03Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 17c7828dff90] (2026-11-30T19:48:03Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 17c7828dff90] (2026-11-30T19:48:03Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree e0285be73ab4] (2026-11-30T19:58:01Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree e0285be73ab4] (2026-11-30T19:58:02Z)
- (audit intent) `fm audit run (findings deferred to T-9040)` → ok [tree e0285be73ab4] (2026-11-30T19:58:03Z)
- (audit edge) `fm audit run (findings deferred to T-9040)` → ok [tree e0285be73ab4] (2026-11-30T19:58:04Z)
- (audit operator) `fm audit run (findings deferred to T-9040)` → ok [tree e0285be73ab4] (2026-11-30T19:58:05Z)
## Log
- 2026-11-29T18:00:59Z created
- 2026-11-29T18:01:05Z focused
- 2026-11-29T18:01:05Z predicted from its closes: 12 min, 1 attempt(s)
- 2026-11-29T18:01:14Z focused
- 2026-11-29T19:36:42Z lane pilot: changes needed: intent, adversary, edge, operator, maintainer with no fix round run (the lane holds uncommitted work before the fix session (plugin/lib/sampo/callcards.py): the fix commit would take it); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-29T20:51:30Z lane pilot: reviewed at 0eda97d7cd78, changes needed: waiting for the builder's next commit
- 2026-11-29T21:52:31Z lane pilot: reviewed at 0eda97d7cd78, changes needed: waiting for the builder's next commit
- 2026-11-30T03:37:00Z lane pilot: reviewed at 0eda97d7cd78, changes needed: waiting for the builder's next commit
- 2026-11-30T04:27:15Z lane pilot: reviewed at 0eda97d7cd78, changes needed: waiting for the builder's next commit
- 2026-11-30T05:23:29Z lane pilot: reviewed at 0eda97d7cd78, changes needed: waiting for the builder's next commit
- 2026-11-30T06:17:47Z lane pilot: reviewed at 0eda97d7cd78, changes needed: waiting for the builder's next commit
- 2026-11-30T08:55:07Z left out of a merge train: its merge turns the repo-shape classes red (test_rename_aliases.RenameAliases)
- 2026-11-30T08:58:50Z land: parked: its merge turns the repo-shape classes red (test_rename_aliases.RenameAliases)
- 2026-11-30T09:10:11Z lane pilot: changes needed: adversary, edge after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-30T12:15:44Z lane pilot: reviewed at b805aa1f5d4d, changes needed: waiting for the builder's next commit
- 2026-11-30T14:29:36Z lane pilot: reviewed at b805aa1f5d4d, changes needed: waiting for the builder's next commit
- 2026-11-30T16:25:26Z lane pilot: reviewed at b805aa1f5d4d, changes needed: waiting for the builder's next commit
- 2026-11-30T18:08:38Z speed note: 2 child process line(s) moved or replaced within their file (net 0 or less there, not blocked): plugin/lib/sampo/hooks.py: proc = subprocess.Popen([os.path.join(c.PLUGIN_ROOT, "bin", "fm"), "lane", "sta…; plugin/lib/sampo/hooks.py: proc.wait(timeout=LANE_START_S)
- 2026-11-30T18:08:38Z speed note: 13 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/cli.py: add = run("add", "-A", "--", *addable) if addable else subprocess.CompletedProc…; plugin/lib/sampo/cli.py: subprocess.run([*git, "reset", "-q", "--", *files], capture_output=True); plugin/lib/sampo/cli.py: if add.returncode == 0 and not subprocess.run( (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
- 2026-11-30T19:01:24Z land: parked: conflicts with foreman/build: plugin/lib/sampo/cardauthor.py (not a pure insertion on both sides that compiles with no repeated name)
- 2026-11-30T19:05:05Z lane pilot: a headless agent resolved the merge conflict; it returns to the review
- 2026-11-30T19:27:50Z lane pilot: changes needed: intent, adversary, edge, maintainer after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-30T19:34:56Z lane pilot: reviewed at e826ee38fa4c, changes needed: waiting for the builder's next commit
- 2026-11-30T19:41:19Z lane pilot: a headless agent resolved the changes the review asked for; it returns to the review
- 2026-11-30T19:58:18Z speed note: 2 child process line(s) moved or replaced within their file (net 0 or less there, not blocked): plugin/lib/sampo/hooks.py: proc = subprocess.Popen([os.path.join(c.PLUGIN_ROOT, "bin", "fm"), "lane", "sta…; plugin/lib/sampo/hooks.py: proc.wait(timeout=LANE_START_S)
- 2026-11-30T19:58:18Z speed note: 13 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/cli.py: add = run("add", "-A", "--", *addable) if addable else subprocess.CompletedProc…; plugin/lib/sampo/cli.py: subprocess.run([*git, "reset", "-q", "--", *files], capture_output=True); plugin/lib/sampo/cli.py: if add.returncode == 0 and not subprocess.run( (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
- 2026-12-01T01:24:12Z left out of a merge train: its merge turns the repo-shape classes red (test_rename_aliases.RenameAliases)
- 2026-12-01T01:27:07Z land: parked: its merge turns the repo-shape classes red (test_rename_aliases.RenameAliases)
- 2026-12-01T01:50:18Z blocked: the land parked the lane: red_after_merge; its andon: # ANDON: scope of the idempotence check (callcards.py:257, :2544) (decide it with your default, record it with sampo decide, then run sampo lane andon in the lane) (resumed 3 times by the queue runner, the last on sonnet: no more resumes)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6815 [FEATURE L, done, 8 steps] Batch: `sampo digest` ends with one `cards:` l…; `sampo graph pack WORDS --budget N` ret…; `sampo data FILE --sql "<sel… — lesson: a mo…
- research T-6815-review: Verdict: approve with nits. No HIGH or CRITICAL finding verified. Four LOW items are unverified observations from reading.
- decision 2026-11-29: [confidence: 85%] T-6815: md-append-bullet declares idempotent false (its card.json), scope widened for card.json and night.py and test_night.py, lo…
- T-5628 [FEATURE M, done, 0 steps] `sampo data FILE --sql "<select>"` answers a read-only query on a csv, jsonl or sqlite…
- similar past tasks were L: consider --tier L
- similar finished tasks took 0–8 steps
