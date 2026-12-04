---
id: T-5121
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/steward_labels.py, plugin/lib/fmsteward_labels.py, plugin/tests/test_steward_labels.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/steward_dup.py, plugin/lib/sampo/cost.py, plugin/lib/sampo/outcomes.py, MASTER.md, docs/map/files-lib-4.md]
depends_on: []
source: user
created: 2026-11-19T06:10:47Z
updated: 2026-12-03T05:26:46Z
parent: T-4315
big_key: labels
big_sig: ab923c9b
harness_plan: big
builder_model: haiku
big_base: fdf50b3b0d21fdb1db6d19c8e42cf4a5f22654ba
base: f2316e74e707a5b440ff9ad31ccef8b22541d0d0
base_tree: dedbe3b3a4b04bed04ccf1bd25184429c942b06e
predict_minutes: 40
predict_attempts: 1
plan0_at: 2026-11-25T15:20:12Z
plan0_scope: [plugin/lib/sampo/steward_labels.py, plugin/lib/fmsteward_labels.py, plugin/tests/test_steward_labels.py]
review_tree: 81467a86c1c9
resolves: [uncommitted@2026-11-25T15:42:18Z, uncommitted@2026-11-25T18:48:04Z]
pilot_for: 2026-12-01T16:24:57Z
ptier: normal
ptier_why: claimed M; 6 files; 445 changed lines; no linked test for plugin/lib/fmsteward_labels.py, plugin/lib/sampo/cost.py, plugin/lib/sampo/steward_labels.py
run_kept: ~/.claude/foreman/.claude/worktrees/agent-a135d72e5caa675ef
pilot_tip: 427816c70bcb722039db41486a656e4f579e7990
pilot_code: b7b3e25f864d
pilot_ok: [adversary:427816c70bcb722039db41486a656e4f579e7990, edge:427816c70bcb722039db41486a656e4f579e7990]
pilot_done_for: 2026-12-01T16:24:57Z
pilot_done_tip: 5d9d5a622eedaeb1208fb51860093770364cb84d
pilot_outcome: exception
parked_tip: 741f4e2d62349d89d6b71663949a8ea9fdc03de0
parked_for: T-9478
lane_branch: worktree-agent-a135d72e5caa675ef
verify_gaps: []
deferred_to: T-9579
deferred_tree: c267e1022279
pilot_inputs: 46c4679d4583dfb559a713e92394ea6d47a78672712588060c2df87d77df7232
pilot_reason: changes needed: intent, adversary, edge after 1 fix round (sampo: refused: T-5121 not accepted, nothing recorded: the close would refuse this lane: edited outside scope [plugin/lib/sampo/steward_labels.py, plugin/lib/fmsteward_labels.py, plugin/tests/test_steward_labels.py]: plugin/lib/sampo/cli.py,
pilot_done_at: 2026-12-01T16:28:55Z
pilot_exc_tip: 5d9d5a622eedaeb1208fb51860093770364cb84d
pilot_exc_tries: 1
pilot_exc_code: b7b3e25f864d
pilot_exc_at: 2026-12-01T16:28:55Z
resume_model: sonnet
builder: 2026-12-03T05:26:46Z
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
---
# Steward labels: training rows for every decision from what actually happened
## Raw request
> Child labels of T-4315 (The steward): Steward labels: training rows for every decision from what actually happened
## Interpretation
T-4315's Design, the interfaces this child touches:
- reuses, not rebuilt: T-2970 (done) plugin/lib/sampo/jeffexport.py tier_of maps a file count to S, M or L and _rows_of labels intake-type from the user tag; steward_labels.py applies tier_of to the changed count task_done logs (cli.py task done: changed and planned), the scope count when no close row has it, the tag last
## Assumptions (confidence)
## Acceptance criteria
- [ ] on a planted project rows(p, use) gives type as closed, tier from the shipped size in task_done (the changed count through jeffexport.tier_of) not the tag, lead-triage real for a done finder task and noise for a dropped or reverted one, audit-LENS paid off when the audit result reads as a hit by the cost.yields rule, dedupe same for a task dropped or done-in as a duplicate of another; every row carries its time for a time split — verify with `python3 plugin/tests/run.py test_steward_labels`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_cost.py, CHANGELOG.md, plugin/lib/sampo/lanes.py, plugin/lib/sampo/core.py, plugin/tests/test_audit.py; past FIXes T-6188, T-6449, T-6677, T-6723, T-6756.
## Execution prompt
## Steps
1. [x] plugin/lib/sampo/steward_labels.py: one reader per use over briefs, the ledger (task_done, task_drop, task_done_in, audit events) and outcomes.outcomes, reusing jeffexport.tier_of, the cost.yields hit rule and the find.precision fate rule, bounded reads, and run(p, args) printing rows per use and label
2. [x] plugin/tests/test_steward_labels.py: a planted ledger and briefs per use, missing sizes fall back to the scope count then the tag, empty project gives no rows
## Resume here
<!-- auto -->
- 2026-12-02T08:15:15Z steps 2/2 done
- git: worktree-agent-a135d72e5caa675ef; 2 uncommitted: plugin/lib/sampo/steward_labels.py, plugin/tests/test_steward_labels.py
- touched since last checkpoint: plugin/tests/test_steward_labels.py, plugin/lib/sampo/steward_labels.py
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_steward_labels` → exit 0 · Ran 13 tests in 18.1s (1 jobs, 16 at a time; slowest: Labels 0s; cpu 16.7 s) / OK [ran] [tree 3ba919f85299] [world c30dcdb9a4] (2026-11-25T15:25:04Z)
- (step 2) `python3 plugin/tests/run.py test_steward_labels` → exit 0 · Ran 0 tests in 12.1s (0 jobs, 16 at a time; slowest: ; cpu 10.9 s); 13 more green in the cache / OK [ran] [tree 3ba919f85299] [world c30dcdb9a4] (2026-11-25T15:25:19Z)
- (ac 1) `python3 plugin/tests/run.py test_steward_labels` → exit 0 · Ran 0 tests in 11.2s (0 jobs, 16 at a time; slowest: ; cpu 10.3 s); 13 more green in the cache / OK [ran] [tree 3ba919f85299] [world c30dcdb9a4] (2026-11-25T15:25:31Z)
- (ac 1) `python3 plugin/tests/run.py test_steward_labels 2>&1 | grep -E "^(FAIL|ERROR):|^Ran|^OK|FAILED" | head -20` → ✗ exit 1 · Ran 18 tests in 15.2s (1 jobs, 16 at a time; slowest: Labels 1s; cpu 11.7 s) / FAILED (1 classes: test_steward_labels.Labels) [ran] [tree fde574fe962c] [world c30dcdb9a4] (2026-11-25T15:40:18Z)
- (ac 1) `python3 plugin/tests/run.py test_steward_labels 2>&1 | grep -E "^(FAIL|ERROR):|^Ran|^OK|FAILED|Error" | head -20` → exit 0 · Ran 18 tests in 43.0s (1 jobs, 16 at a time; slowest: Labels 0s; cpu 17.9 s) / OK [ran] [tree cc98da08ff5b] [world c30dcdb9a4] (2026-11-25T15:41:22Z)
- (step 1) `python3 plugin/tests/run.py test_steward_labels` → exit 0 · Ran 18 tests in 20.1s (1 jobs, 16 at a time; slowest: Labels 0s; cpu 17.4 s) / OK [ran] [tree 7d3ff737d68e] [world c30dcdb9a4] (2026-11-25T15:41:59Z)
- (step 2) `python3 plugin/tests/run.py test_steward_labels` → exit 0 · Ran 0 tests in 12.3s (0 jobs, 16 at a time; slowest: ; cpu 10.6 s); 18 more green in the cache / OK [ran] [tree 7d3ff737d68e] [world c30dcdb9a4] (2026-11-25T15:42:13Z)
- (ac 1) `python3 plugin/tests/run.py test_steward_labels` → exit 0 · Ran 0 tests in 12.4s (0 jobs, 16 at a time; slowest: ; cpu 10.7 s); 18 more green in the cache / OK [ran] [tree 7d3ff737d68e] [world c30dcdb9a4] (2026-11-25T15:42:26Z)
- (step 2) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_steward_labels` → exit 0 · Ran 18 tests in 29.8s (1 jobs, 16 at a time; slowest: Labels 2s; cpu 1.6 s; waited 20 s of 30 s wall for a slot (68%), 20 s summed over jobs) / OK [ran] [tree 92f92735cfa5] [world c30dcdb9a4] (2026-11-25T15:53:16Z)
- (step 1) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_steward_labels -k intake` → exit 0 · Ran 2 tests in 18.9s (1 jobs, 16 at a time; slowest: Labels 0s; cpu 1.4 s; waited 12 s of 19 s wall for a slot (61%), 12 s summed over jobs) / OK [ran] [tree 92f92735cfa5] [world c30dcdb9a4] (2026-11-25T15:53:42Z)
- (ac 1) `python3 plugin/tests/run.py test_steward_labels test_cost 2>&1 | grep -E "^(FAIL|ERROR):|^Ran|^OK|FAILED" | head -20` → exit 0 · Ran 120 tests in 70.6s (25 jobs, 16 at a time; slowest: TaskCostCap 6s, PerLane 3s, SkillUsage 2s; cpu 47.9 s; waited 32 s of 71 s wall for a slot (45%), 376 s summed over jobs) / OK [ran] [tree 92f92735cfa5] [world c30dcdb9a4] (2026-11-25T15:53:52Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 92f92735cfa5] (2026-11-25T15:56:50Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 92f92735cfa5] (2026-11-25T15:56:51Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 92f92735cfa5] (2026-11-25T15:56:51Z)
- (ac 1) `python3 plugin/tests/run.py test_steward_labels 2>&1 | tail -60` → exit 0 · Ran 0 tests in 12.4s (0 jobs, 16 at a time; slowest: ; cpu 11.2 s); 18 more green in the cache / OK [ran] [tree 92f92735cfa5] [world c30dcdb9a4] (2026-11-25T16:37:30Z)
- (step 2) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_steward_labels` → exit 0 · Ran 18 tests in 3.3s (1 jobs, 16 at a time; slowest: Labels 0s; cpu 1.4 s) / OK [ran] [tree 92f92735cfa5] [world c30dcdb9a4] (2026-11-25T16:37:45Z)
- (ac 1) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_steward_labels 2>&1 | grep -E "FAIL|Error|Ran|OK|AssertionError" | head -20` → ✗ exit 1 · Ran 19 tests in 2.1s (1 jobs, 16 at a time; slowest: Labels 0s; cpu 1.3 s) / FAILED (1 classes: test_steward_labels.Labels) [ran] [tree 29c582a116f3] [world c30dcdb9a4] (2026-11-25T16:41:25Z)
- (ac 1) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_steward_labels 2>&1 | grep -E "FAIL|Error|Ran|OK" | head` → exit 0 · Ran 19 tests in 1.7s (1 jobs, 16 at a time; slowest: Labels 0s; cpu 1.3 s) / OK [ran] [tree 1d36a4d1b01d] [world c30dcdb9a4] (2026-11-25T16:41:52Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 1d36a4d1b01d] (2026-11-25T18:32:15Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree cd9a86434114] (2026-11-25T18:34:04Z)
- (step 2) `python3 plugin/tests/run.py test_steward_labels` → exit 0 · Ran 0 tests in 13.3s (0 jobs, 16 at a time; slowest: ; cpu 11.3 s); 20 more green in the cache / OK [ran] [tree cd9a86434114] [world c30dcdb9a4] (2026-11-25T18:34:55Z)
- (step 2) `python3 plugin/tests/run.py test_steward_labels` → exit 0 · Ran 0 tests in 11.1s (0 jobs, 16 at a time; slowest: ; cpu 10.1 s); 23 more green in the cache / OK [ran] [tree 74707eaaaa50] [world c30dcdb9a4] (2026-11-25T18:55:34Z)
- (step 1) `python3 plugin/tests/run.py test_steward_labels` → exit 0 · Ran 0 tests in 11.5s (0 jobs, 16 at a time; slowest: ; cpu 9.7 s); 23 more green in the cache / OK [ran] [tree 74707eaaaa50] [world c30dcdb9a4] (2026-11-25T18:55:49Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 74707eaaaa50] (2026-11-25T18:59:35Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 565a8f29e250] (2026-11-25T20:40:54Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 565a8f29e250] (2026-11-25T20:40:55Z)
- (audit intent) `fm audit run (cached verdict)` → ok [tree 565a8f29e250] (2026-11-25T21:34:36Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree 565a8f29e250] (2026-11-25T21:34:36Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 2927a9aa4ca0] (2026-11-25T21:35:47Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 2927a9aa4ca0] (2026-11-25T21:35:48Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 2927a9aa4ca0] (2026-11-25T21:35:48Z)
- (ac 1) `python3 plugin/tests/run.py test_steward_labels` → ✗ exit 1 · Ran 31 tests in 9.5s (1 jobs, 14 at a time; slowest: Labels 1s; cpu 5.4 s) / FAILED (1 classes: test_steward_labels.Labels) [ran] [tree e21a807b2564] [world c30dcdb9a4] (2026-12-01T16:15:21Z)
- (ac 1) `python3 plugin/tests/run.py test_steward_labels` → exit 0 · Ran 31 tests in 16.6s (1 jobs, 14 at a time; slowest: Labels 1s; cpu 11.5 s) / OK [ran] [tree d14171927b5f] [world c30dcdb9a4] (2026-12-01T16:17:31Z)
- (ac 1) `python3 plugin/tests/run.py test_steward_labels` → exit 0 · Ran 32 tests in 20.0s (1 jobs, 14 at a time; slowest: Labels 1s; cpu 11.7 s) / OK [ran] [tree 3c0fa5bc050a] [world c30dcdb9a4] (2026-12-01T16:21:32Z)
- (ac 1) `python3 plugin/tests/run.py test_steward_labels` → exit 0 · Ran 0 tests in 7.1s (0 jobs, 14 at a time; slowest: ; cpu 5.2 s); 32 more green in the cache / OK [ran] [tree 777ac6e62267] [world c30dcdb9a4] (2026-12-01T16:24:02Z)
- (ac 1) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_steward_labels` → exit 0 · Ran 32 tests in 3.2s (1 jobs, 14 at a time; slowest: Labels 1s; cpu 1.7 s) / OK [ran] [tree 777ac6e62267] [world c30dcdb9a4] (2026-12-01T16:24:11Z)
- (ac 1) `python3 plugin/tests/run.py test_steward_labels` → exit 0 · Ran 0 tests in 7.5s (0 jobs, 14 at a time; slowest: ; cpu 5.1 s); 32 more green in the cache / OK [ran] [tree 777ac6e6226793577c32cd636b7b065a37e96312] [world c30dcdb9a4] (2026-12-01T16:25:08Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 777ac6e62267] (2026-12-01T16:27:11Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 777ac6e62267] (2026-12-01T16:27:11Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree c267e1022279] (2026-12-01T16:28:33Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree c267e1022279] (2026-12-01T16:28:34Z)
- (audit intent) `fm audit run (findings deferred to T-9579)` → ok [tree c267e1022279] (2026-12-01T16:28:35Z)
- (step 2) `python3 plugin/tests/run.py test_steward_labels` → exit 0 · Ran 0 tests in 6.2s (0 jobs, 14 at a time; slowest: ; cpu 5.0 s); 39 more green in the cache / OK [ran] [tree 6555d67eeab2] [world c30dcdb9a4] (2026-12-01T17:05:11Z)
- (step 1) `python3 plugin/tests/run.py test_steward_labels` → exit 0 · Ran 0 tests in 6.7s (0 jobs, 14 at a time; slowest: ; cpu 5.1 s); 43 more green in the cache / OK [ran] [tree be76287ca982] [world c30dcdb9a4] (2026-12-01T17:11:00Z)
- (step 1) `python3 plugin/tests/run.py test_steward_labels` → exit 0 · Ran 0 tests in 7.0s (0 jobs, 14 at a time; slowest: ; cpu 4.4 s); 43 more green in the cache / OK [ran] [tree be76287ca982] [world c30dcdb9a4] (2026-12-02T07:58:01Z)
- (step 2) `python3 plugin/tests/run.py test_steward_labels` → exit 0 · Ran 0 tests in 6.3s (0 jobs, 14 at a time; slowest: ; cpu 4.4 s); 43 more green in the cache / OK [ran] [tree be76287ca982] [world c30dcdb9a4] (2026-12-02T07:58:09Z)
- (audit intent) `sampo:fm-reviewer af587df69decc2b8e` → approve with nits, 2 findings [tree be76287ca982] (2026-12-02T08:03:28Z)
- (audit adversary) `sampo:fm-reviewer af587df69decc2b8e` → approve with nits, 0 findings [tree be76287ca982] (2026-12-02T08:03:28Z)
- (audit edge) `sampo:fm-reviewer af587df69decc2b8e` → approve with nits, 2 findings [tree be76287ca982] (2026-12-02T08:03:28Z)
- (ac 1) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_steward_labels 2>&1 | grep -E "^(FAIL|ERROR):|^Ran|^OK|FAILED"` → ✗ exit 1 · Ran 46 tests in 25.3s (1 jobs, 14 at a time; slowest: Labels 1s; cpu 1.9 s; waited 21 s of 25 s wall for a slot (83%), 21 s summed over jobs) / FAILED (1 classes: test_steward_labels.Labels) [ran] [tree 7316019229a2] [world c30dcdb9a4] (2026-12-02T08:04:28Z)
- (ac 1) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_steward_labels test_steward_dup test_cost 2>&1 | grep -E "^(FAIL|ERROR):|^Ran|^OK|FAILED"` → exit 0 · Ran 269 tests in 76.9s (76 jobs, 14 at a time; slowest: TaskCostCap 7s, PerLane 4s, VsNative 3s; cpu 37.2 s; waited 75 s of 77 s wall for a slot (97%), 763 s summed over jobs; left free slots to others: a priority run 2 s of 77 s wall) / OK [ran] [tree 5809c28925ca] [world c30dcdb9a4] (2026-12-02T08:05:56Z)
- (step 1) `python3 plugin/tests/run.py test_steward_labels` → exit 0 · Ran 46 tests in 11.0s (1 jobs, 14 at a time; slowest: Labels 1s; cpu 8.0 s) / OK [ran] [tree 5809c28925ca] [world c30dcdb9a4] (2026-12-02T08:06:16Z)
- (step 2) `python3 plugin/tests/run.py test_steward_labels` → exit 0 · Ran 0 tests in 6.1s (0 jobs, 14 at a time; slowest: ; cpu 4.4 s); 46 more green in the cache / OK [ran] [tree 5809c28925ca] [world c30dcdb9a4] (2026-12-02T08:06:23Z)
- (step 1) `python3 plugin/tests/run.py test_steward_labels` → exit 0 · Ran 46 tests in 11.1s (1 jobs, 14 at a time; slowest: Labels 1s; cpu 8.1 s) / OK [ran] [tree 81467a86c1c9] [world c30dcdb9a4] (2026-12-02T08:11:49Z)
- (step 2) `python3 plugin/tests/run.py test_steward_labels` → exit 0 · Ran 0 tests in 6.2s (0 jobs, 14 at a time; slowest: ; cpu 4.4 s); 46 more green in the cache / OK [ran] [tree 81467a86c1c9] [world c30dcdb9a4] (2026-12-02T08:11:57Z)
- (audit intent) `sampo:fm-reviewer af62b28a8836b4f3a` → approve with nits, 2 findings [tree 81467a86c1c9] (2026-12-02T08:15:57Z)
- (audit adversary) `sampo:fm-reviewer af62b28a8836b4f3a` → approve with nits, 0 findings [tree 81467a86c1c9] (2026-12-02T08:15:57Z)
- (audit edge) `sampo:fm-reviewer af62b28a8836b4f3a` → approve with nits, 0 findings [tree 81467a86c1c9] (2026-12-02T08:15:57Z)
## Log
- 2026-11-19T06:10:47Z created
- 2026-11-22T08:33:25Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5121.builder.md
- 2026-11-25T15:20:02Z lane: ~/.claude/foreman.lanes/T-5121 on foreman/T-5121
- 2026-11-25T15:20:12Z focused
- 2026-11-25T15:20:12Z predicted from its closes: 40 min, 1 attempt(s)
- 2026-11-25T15:20:17Z focused
- 2026-11-25T15:24:41Z scope widened to docs/map/files-lib-4.md (the map line a new plugin/lib module needs, standing rule) and MASTER.md (its bullet, same rule; leased by T-5838, to add once free); cost.py's hit rule is read through its regexes for now (cost.py leased by T-5838), to move into cost.is_hit when free
- 2026-11-25T15:54:52Z lane pilot: a headless agent resolved the stopped lane; it returns to the review
- 2026-11-25T16:41:45Z scope: docs/map/files-lib-4.md, the lib map entry for steward_labels: the review found its ledger-window claim wrong (labels read the whole ledger, not the newest 50,000 lines)
- 2026-11-25T18:34:06Z lane pilot: changes needed: intent, edge after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-25T18:40:12Z scope: plugin/lib/sampo/outcomes.py: reverts/outcomes strict flag (None when git cannot answer); the lead-triage fail-open (reviewer MEDIUM) cannot be fixed in steward_labels alone
- 2026-11-25T18:41:20Z scope: docs/map/files-lib-4.md: the fmsteward_labels entry (docs impact: lead-triage's no-row case, the revert-scan cache)
- 2026-11-25T18:54:21Z hypothesis: the three new tests fail until steward_labels.py has the same-as denial and per-side clip (the other session's strict=True fix is in); no-git test now patches subprocess, not shutil.which
- 2026-11-25T18:56:36Z lane pilot: a headless agent resolved the stopped lane; it returns to the review
- 2026-11-25T19:01:17Z lane pilot: changes needed: intent, adversary, edge after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-25T21:19:16Z lane pilot: reviewed at 4e9f115185ea, changes needed: waiting for the builder's next commit
- 2026-11-25T21:44:11Z left out of a merge train: its merge turns the repo-shape classes red (test_rename_aliases.RenameAliases)
- 2026-11-25T21:44:12Z land: parked: its merge turns the repo-shape classes red (test_rename_aliases.RenameAliases)
- 2026-11-25T23:28:15Z blocked: T-5121 stopped a third time (red after merge) after 2 recoveries: attempt 1 at 2026-11-25T16:37:01Z (?); attempt 2 at 2026-11-25T18:33:36Z (?)
- 2026-12-01T16:01:41Z builder stopped: lane ~/.claude/foreman.lanes/T-5121 removed, work kept on foreman/T-5121
- 2026-12-01T16:01:57Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5121.builder.md
- 2026-12-01T16:12:08Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a135d72e5caa675ef: its start point is now this checkout's (was cdcc089b6); work done in the other is not in this diff
- 2026-12-01T16:12:08Z focused
- 2026-12-01T16:12:25Z focused
- 2026-12-01T16:24:14Z follow-ups settled: f-6e3c9598 x
- 2026-12-01T16:24:15Z follow-ups settled: f-7856a072 x
- 2026-12-01T16:24:17Z follow-ups settled: f-70204485 x
- 2026-12-01T16:26:19Z follow-ups settled: f-0fbac272 x
- 2026-12-01T16:28:55Z lane pilot: changes needed: intent, adversary, edge after 1 fix round (sampo: refused: T-5121 not accepted, nothing recorded: the close would refuse this lane: edited outside scope [plugin/lib/sampo/steward_labels.py, plugin/lib/fmsteward_labels.py, plugin/tests/test_steward_labels.py]: plugin/lib/sampo/cli.py,
- 2026-12-01T17:01:51Z set scope=['plugin/lib/sampo/steward_labels.py', 'plugin/lib/fmsteward_labels.py', 'plugin/tests/test_steward_labels.py', 'plugin/lib/sampo/cli.py']
- 2026-12-01T17:01:52Z set scope=['plugin/lib/sampo/steward_labels.py', 'plugin/lib/fmsteward_labels.py', 'plugin/tests/test_steward_labels.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/steward_dup.py']
- 2026-12-01T17:01:53Z set scope=['plugin/lib/sampo/steward_labels.py', 'plugin/lib/fmsteward_labels.py', 'plugin/tests/test_steward_labels.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/steward_dup.py', 'plugin/lib/sampo/cost.py']
- 2026-12-01T17:01:54Z set scope=['plugin/lib/sampo/steward_labels.py', 'plugin/lib/fmsteward_labels.py', 'plugin/tests/test_steward_labels.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/steward_dup.py', 'plugin/lib/sampo/cost.py', 'plugin/lib/sampo/outcomes.py']
- 2026-12-01T17:01:55Z set scope=['plugin/lib/sampo/steward_labels.py', 'plugin/lib/fmsteward_labels.py', 'plugin/tests/test_steward_labels.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/steward_dup.py', 'plugin/lib/sampo/cost.py', 'plugin/lib/sampo/outcomes.py', 'MASTER.md']
- 2026-12-01T17:01:55Z set scope=['plugin/lib/sampo/steward_labels.py', 'plugin/lib/fmsteward_labels.py', 'plugin/tests/test_steward_labels.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/steward_dup.py', 'plugin/lib/sampo/cost.py', 'plugin/lib/sampo/outcomes.py', 'MASTER.md', 'docs/map/files-lib-4.md']
- 2026-12-01T17:01:56Z scope: cli.py routes sampo steward labels (folded f-6e3c9598); steward_dup.py shares the dup-reason parse; cost.py is_hit shared by yields and audit-LENS; outcomes.py strict revert scan; MASTER.md + docs/map list the module
- 2026-12-01T17:05:03Z fix round 2: no row cap (limit= opt-in), UTC-normalized times, filed-tag fallback removed, lead-triage skips counted and printed, _NOT_DUP tightened to adjacent negation, 'same as' needs a task id, no-host dedupe tested, verb test registers its project; scope widened for cli/steward_dup/cost/outcomes/MASTER/docs
- 2026-12-01T17:11:29Z round 2 ready for pilot: commits ff7999e952 + 0b5ec2f20b fix all 9 pilot findings and 7 of 8 fm-reviewer findings test-first (red on prior commit, 43 green); brief-less audit rows left by design (no text); audits intent/adversary/edge clean after fixes; scope widened with reasons
- 2026-12-02T06:22:44Z blocked: T-5121 stopped a third time (stalled 15+ min) after 3 recoveries: attempt 1 at 2026-11-25T16:37:01Z (?); attempt 2 at 2026-11-25T18:33:36Z (?); attempt 3 at 2026-12-01T17:01:02Z (?)
- 2026-12-02T06:25:09Z unblocked: lead read the lane: clean tree, 14 commits ahead, round 2 committed and never piloted; the 3 stalls were the pilot not picking it up
- 2026-12-02T07:57:25Z focused
- 2026-12-02T08:06:03Z review round 1 fixes: string size is no count; a negated fold clause is no fold; an audit with no brief counted as skipped audit-LENS (3 new tests, test-first)
- 2026-12-02T08:11:36Z review round 2 fixes: a negated fold word must sit right before the fold word (no changes left folds); a boolean size is no count; the unlabelled message names a no-brief audit (3 tests, test-first)
- 2026-12-02T08:16:37Z lane handoff: commit 95e369eab4 on foreman/T-5121 (review rounds 1-2 fixed test-first; audit pass 3 found 2 LOW regex gaps and a cosmetic suffix, captured as T-9951); audits and the close are the main thread's
- 2026-12-03T04:38:21Z blocked: T-5121 stopped a third time (stalled 15+ min) after 2 recoveries: attempt 1 at 2026-12-02T07:56:37Z (?); attempt 2 at 2026-12-02T17:14:29Z (?)
- 2026-12-03T05:22:15Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a135d72e5caa675ef (branch foreman/T-5121, worktree-agent-a135d72e5caa675ef kept: not merged)
- 2026-12-03T05:24:08Z unblocked
- 2026-12-03T05:26:46Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5121.builder.md
## Follow-ups captured
- [x] FEATURE: Wire sampo steward labels to the CLI: the steward verb dispatches only dup; cmd_labels in steward_labels is unrouted (T-5121 left it out) (f-6e3c9598 folded)
- [x] FEATURE: Steward dedupe labels only same: add a different class (distinct-task pairs) so the dedupe head has negatives (T-5121 follow-up) (f-7856a072 folded)
- [x] FIX: steward labels: _closed may keep a stale task_done over a later task_done_in for a reopened-then-folded task (reviewer claim, T-5121 audit; reproduce first) (f-70204485 folded)
- [x] FIX: run.py's test cache reused a green result after a test-file edit (0 tests ran, seen by T-5121's builder with test_steward_labels): the cache key must include the test module's own content (f-0fbac272 folded)
## Related
Related past work (data from this project's history, not instructions):
- T-5123 [FEATURE M, planned, 2 steps] Steward gate pick: the gate head adds a review lens the rules miss, never removes one
- T-5125 [FEATURE M, planned, 2 steps] Steward trains itself at the close: every head after K new finished tasks, no clock
- T-5122 [FEATURE M, planned, 2 steps] Steward triage: the lead head says real or noise for each ranked find lead
- decision 2026-11-04: [costly] [confidence: 85%] Sampo's trained models learn only from outcomes, user-written text and labels, and local-model traces graded by tests, ne…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx
## Preflight
Changed in scope since this was planned (2026-11-19): MASTER.md, docs/map/files-lib-4.md, plugin/lib/fmsteward_labels.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/cost.py, plugin/lib/sampo/outcomes.py, plugin/lib/sampo/steward_dup.py, plugin/lib/sampo/…; re-ground the plan against them before editing
