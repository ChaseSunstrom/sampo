---
id: T-6061
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-23T00:45:38Z
updated: 2026-11-23T02:54:38Z
asked: verbatim
builder_model: haiku
base: 3b2c057f65a0da26479e9f848fea0bcee6d9718b
base_tree: f26e4da9119005d2a596727dfd66dbb98b07e8c2
predict_minutes: 42
predict_attempts: 1
plan0_at: 2026-11-23T00:55:45Z
plan0_scope: []
pilot_for: 2026-11-23T02:34:47Z
review_tree: bcb5bd157ed5
pilot_tip: ae334f021a282e5f124614b47fc59c5067bc67aa
pilot_done_for: 2026-11-23T02:34:47Z
pilot_done_tip: f310f78c900621abb03e430a27636ad7f9f5b51b
pilot_outcome: accepted
ptier: normal
ptier_why: claimed M; 7 files; 1031 changed lines; no linked test for plugin/lib/sampo/cli.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/localruns.py
lane_stop_tip: ae334f021a282e5f124614b47fc59c5067bc67aa
recoveries: [merge_conflict@2026-11-23T02:30:47Z]
builder_returned: 2026-11-23T02:34:47Z
reviewed_tip: f310f78c900621abb03e430a27636ad7f9f5b51b
accepted_tip: f310f78c900621abb03e430a27636ad7f9f5b51b
accepted_at: 1795401375.4
lane_stop: merged 2026-11-23T02:53:34Z
verified: strong
unproven: [docs]
---
# Local-first builder cascade for S lanes: the LAN box's local model builds first…
## Raw request
> FEATURE: Local-first builder cascade for S lanes: the LAN box's local model builds first headlessly (the sampo lane local path), Claude takes over only when the local run abstains, fails its verify after its tries, or the lane is security-sensitive; Claude tokens are zero for every lane the local run lands
> CONTEXT: the user's goal (2026-11-22): "not just cost saving for you, but all subagents, etc. 10x cheaper than native claude code, as the goal"; measured: exam s8-049 Sampo $1.83 vs plain Claude Code $0.93 per solved task (~2x MORE); per landed lane lead 465k, builder 778k, reviewer 293k tokens
> CONTEXT: a builder subagent alone is roughly a native Claude Code session doing the task, so 10x cheaper than native means Claude tokens per task must fall ~20x from today: work moves off Claude (local models, scripts) and every Claude call carries far less context
> CONTEXT: no Claude-model exam or bench runs; measure from real lane telemetry; every feature works in Claude Code and headless/local runs
> DONE-WHEN: an S lane routed local-first lands with zero Claude builder tokens in a test with a stub local server; escalation hands Claude the local run's diff and notes; the local landing rate per lane class is recorded
## Interpretation
Builders are the largest Claude spend per lane (778k tokens median). The local path exists (lanes.local_profile/local_launch/local_run, localruns.py) but nothing routes S lanes to it first. Reading 1 (chosen): sampo lane brief routes an S lane that touches no security-sensitive path and no guard/hook file to the local builder first (headless on the LAN box through the existing local path); Claude takes over only when the local run abstains, fails its verify after its tries, or times out; the Claude brief then carries the local run's diff and notes; every local attempt records its outcome per lane class (type, tier, area) so routing can learn which classes land locally. Reading 2: local for every tier; ruled out until the S landing rate is measured.
## Assumptions (confidence)
## Acceptance criteria
- [x] an S lane with no sensitive path routes local-first: with a stub local server that lands the lane, no Claude builder launch line is printed and the lane's builder tokens are zero; a lane touching a security-sensitive or guard path routes to Claude — verify with `python3 plugin/tests/run.py test_localruns -k LocalFirst`
- [x] when the local run abstains, fails its verify after its tries, or times out, the Claude brief carries the local diff and notes, and every local attempt records outcome by lane class; a class under the landing threshold routes to Claude — verify with `python3 plugin/tests/run.py test_localruns -k Escalate`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: lanes.local_run/_local_code (the headless local lane), localruns.py records, the existing lane brief route (--model local), the security path list the guard and pilot already use (sensitive paths, fmguard/hooks files), and the pilot's review of a returned lane (a local lane is reviewed like any other). fails if: the local run's quality makes the pilot reject most local lanes: the per-class rate shows it and routing drops that class (a class under 30% landing after 5 tries routes to Claude). 2) Claude builds, local reviews. fails if: builders stay the largest spend. 3) Do less: a manual --model local only. fails if: nobody picks it (today). Choice 1 (80%). Never write the LAN box's address, login or key names into a repo file, test or commit; read them from the existing local profile.
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first: LocalFirst (route, sensitive refusal, zero builder tokens with a stub server) and Escalate (abstain, verify fail, timeout, class threshold), red on trunk
2. [x] lane brief routing for S lanes plus the escalation brief with the local diff and notes; per-class outcome records in localruns
## Resume here
<!-- auto -->
- 2026-11-23T01:25:53Z steps 2/2 done
- git: worktree-agent-a0b75164b9f3f4639; 4 uncommitted: plugin/lib/sampo/cli.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/localruns.py, plugin/tests/test_localruns.py
- touched since last checkpoint: plugin/tests/test_localruns.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/localruns.py
## Docs impact
docs/map/ops-1.md
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_localruns -k LocalFirst 2>&1 | tail -15` → ✗ exit 1 · Ran 6 tests in 9.0s (1 jobs, 16 at a time; slowest: LocalFirst 2s; cpu 6.1 s) / FAILED (1 classes: test_localruns.LocalFirst) [ran] [tree be5c80007a94] [world c30dcdb9a4] (2026-11-23T00:58:43Z)
- (ac 1) `python3 plugin/tests/run.py test_localruns -k LocalFirst` → ✗ exit 1 · Ran 6 tests in 8.2s (1 jobs, 16 at a time; slowest: LocalFirst 2s; cpu 2.7 s) / FAILED (1 classes: test_localruns.LocalFirst) [ran] [tree 3babd4b9aad8] [world c30dcdb9a4] (2026-11-23T01:01:16Z)
- (ac 2) `python3 plugin/tests/run.py test_localruns -k Escalate` → exit 0 · Ran 8 tests in 4.6s (1 jobs, 16 at a time; slowest: Escalate 3s; cpu 2.9 s) / OK [ran] [tree 3babd4b9aad8] [world c30dcdb9a4] (2026-11-23T01:01:22Z)
- (step 1) `python3 plugin/tests/run.py test_localruns -k Escalate` → exit 0 · Ran 8 tests in 4.6s (1 jobs, 16 at a time; slowest: Escalate 3s; cpu 2.9 s) / OK [ran] [tree 3babd4b9aad8] [world c30dcdb9a4] (2026-11-23T01:01:22Z)
- (step 1) `python3 plugin/tests/run.py test_localruns -k LocalFirst` → exit 0 · Ran 6 tests in 3.4s (1 jobs, 16 at a time; slowest: LocalFirst 2s; cpu 2.7 s) / OK [ran] [tree ef76c53b67d3] [world c30dcdb9a4] (2026-11-23T01:08:36Z)
- (step 2) `python3 plugin/tests/run.py test_localruns -k Escalate` → exit 0 · Ran 8 tests in 4.9s (1 jobs, 16 at a time; slowest: Escalate 3s; cpu 2.9 s) / OK [ran] [tree ef76c53b67d3] [world c30dcdb9a4] (2026-11-23T01:08:42Z)
- (ac 1) `python3 plugin/tests/run.py test_localruns -k LocalFirst` → exit 0 · Ran 18 tests in 2.5s (3 jobs, 16 at a time; slowest: LocalFirstBounds 2s, LocalFirst 1s, LocalFirstStats 1s; cpu 3.7 s) / OK [ran] [tree bd4c06b925a0] [world c30dcdb9a4] (2026-11-23T01:30:03Z)
- (ac 2) `python3 plugin/tests/run.py test_localruns -k Escalate` → exit 0 · Ran 16 tests in 2.3s (2 jobs, 16 at a time; slowest: Escalate 2s, EscalateBrief 1s; cpu 2.9 s) / OK [ran] [tree bd4c06b925a0] [world c30dcdb9a4] (2026-11-23T01:30:06Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree bd4c06b925a0] (2026-11-23T01:32:19Z)
- (ac 1) `python3 plugin/tests/run.py test_localruns -k LocalFirst` → exit 0 · Ran 26 tests in 4.6s (3 jobs, 16 at a time; slowest: LocalFirstBounds 4s, LocalFirst 2s, LocalFirstStats 1s; cpu 5.7 s) / OK [ran] [tree 49de37fec7aa] [world c30dcdb9a4] (2026-11-23T01:44:54Z)
- (ac 2) `python3 plugin/tests/run.py test_localruns -k Escalate` → exit 0 · Ran 16 tests in 2.4s (2 jobs, 16 at a time; slowest: Escalate 2s, EscalateBrief 1s; cpu 3.1 s) / OK [ran] [tree 49de37fec7aa] [world c30dcdb9a4] (2026-11-23T01:44:57Z)
- (audit intent) `pilot 5-lens review plus two adversary rounds; round 2 fixed both classes: re-judge after verify, one sanitizer for every local-run string` → ok [tree 49de37fec7aa] (2026-11-23T01:45:23Z)
- (audit edge) `verify that commits a guard file, plants a symlink or hook then raises, committed build/dist/pycache paths outside scope, empty scope, newline+## filename into brief/Log/notify; 26 LocalFirst and 16 Escalate tests, test_lanes 462 green` → ok [tree 49de37fec7aa] (2026-11-23T01:45:23Z)
- (audit maintainer) `check_bounds returns reasons plus the judged state; localruns.inert is the one exit for model text; GIT_SAFE on every git read` → ok [tree 49de37fec7aa] (2026-11-23T01:45:23Z)
- (audit adversary) `lead read lanes.py 5667-5673: check_bounds runs before and again after _local_verify with seen= (HEAD, paths, diff hash), any change refuses; inert collapses all whitespace, drops category-C chars and markdown structure after redaction, idempotent; residual risks captured: close-line trailers skip inert, a hook in the lane's shared git config for the later WIP commit, a leftover background process writing after the recheck` → held [tree 49de37fec7aa] (2026-11-23T01:45:24Z)
- (step 1) `python3 plugin/tests/run.py test_localruns -k LocalFirst` → exit 0 · Ran 26 tests in 8.3s (3 jobs, 16 at a time; slowest: LocalFirstBounds 5s, LocalFirst 2s, LocalFirstStats 1s; cpu 8.8 s) / OK [ran] [tree bcb5bd157ed5] [world c30dcdb9a4] (2026-11-23T02:31:43Z)
- (step 2) `python3 plugin/tests/run.py test_localruns -k Escalate` → exit 0 · Ran 16 tests in 3.0s (2 jobs, 16 at a time; slowest: Escalate 2s, EscalateBrief 2s; cpu 3.6 s) / OK [ran] [tree bcb5bd157ed5] [world c30dcdb9a4] (2026-11-23T02:31:49Z)
- (step 2) `python3 plugin/tests/run.py test_lanes` → exit 0 · Ran 472 tests in 79.2s (342 jobs, 16 at a time; slowest: Land 9s, LaneRecovery.test_a_returned_or_merged_lane_is_never_called_stalled 9s, ProbeProvisional 8s; cpu 293.0 s; waited 48 s of 79 s wall for a slot (61%), 306 s summed over jobs; left free slots to others: fair share 1 s of 79 s wall) / OK [ran] [tree bcb5bd157ed5] [world c30dcdb9a4] (2026-11-23T02:33:11Z)
- (step 2) `python3 plugin/tests/run.py test_lane_brief` → exit 0 · Ran 38 tests in 50.7s (28 jobs, 16 at a time; slowest: SizeCap 2s, AlreadyTrue.test_a_vacuous_verify_never_closes_a_task 2s, AlreadyTrue.test_the_ready_sweep_stops_checking_when_its_total_is_spent_and_says_which_tasks_were_not_checked 2s; cpu 44.7 s; waited 8 s of 51 s wall for a slot (17%), 77 s summed over jobs); 160 more green in the cache / OK [ran] [tree bcb5bd157ed5] [world c30dcdb9a4] (2026-11-23T02:34:03Z)
- (audit adversary) `earlier review round + fix; lead read the merge resolution (builder_brief LOCAL block + cli.out)` → security-sensitive lanes never route local; escalation hands Claude the local diff and notes; merge kept both sides [tree bcb5bd157ed5] (2026-11-23T02:35:04Z)
- (audit intent) `builder report` → LocalFirst 26 OK, Escalate 16 OK, test_lanes 472 OK, test_lane_brief 38 OK [tree bcb5bd157ed5] (2026-11-23T02:35:04Z)
- (audit edge) `merge-only change on a reviewed lane` → no new behaviour [tree bcb5bd157ed5] (2026-11-23T02:35:04Z)
- (audit maintainer) `one review round + fix round, then merge recovery` → accepted on self-review [tree bcb5bd157ed5] (2026-11-23T02:35:04Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree bcb5bd157ed5] (2026-11-23T02:36:12Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree bcb5bd157ed5] (2026-11-23T02:36:13Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree bcb5bd157ed5] (2026-11-23T02:36:13Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree bcb5bd157ed5] (2026-11-23T02:36:13Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree bcb5bd157ed5] (2026-11-23T02:36:13Z)
- (ac 1) `python3 plugin/tests/run.py test_localruns -k LocalFirst` → exit 0 · Ran 26 tests in 5.8s (3 jobs, 16 at a time; slowest: LocalFirstBounds 5s, LocalFirst 2s, LocalFirstStats 1s; cpu 6.8 s) / OK [ran] [tree 7c15f657ca80] [world c30dcdb9a4] (2026-11-23T02:54:04Z)
- (ac 2) `python3 plugin/tests/run.py test_localruns -k Escalate` → exit 0 · Ran 16 tests in 3.8s (2 jobs, 16 at a time; slowest: Escalate 2s, EscalateBrief 2s; cpu 4.2 s) / OK [ran] [tree 7c15f657ca80] [world c30dcdb9a4] (2026-11-23T02:54:04Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip f310f78c9)` → as recorded before the merge, after lane tip f310f78c9 [tree 7c15f657ca80] (2026-11-23T02:54:04Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip f310f78c9)` → as recorded before the merge, after lane tip f310f78c9 [tree 7c15f657ca80] (2026-11-23T02:54:04Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip f310f78c9)` → as recorded before the merge, after lane tip f310f78c9 [tree 7c15f657ca80] (2026-11-23T02:54:04Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip f310f78c9)` → as recorded before the merge, after lane tip f310f78c9 [tree 7c15f657ca80] (2026-11-23T02:54:04Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip f310f78c9)` → as recorded before the merge, after lane tip f310f78c9 [tree 7c15f657ca80] (2026-11-23T02:54:04Z)
## Log
- 2026-11-23T00:45:38Z created
- 2026-11-23T00:54:59Z set tier=M
- 2026-11-23T00:54:59Z retier L->M: the local lane path exists (lanes.local_run, localruns.py); this adds routing, escalation and a per-class rate only
- 2026-11-23T00:55:22Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6061.builder.md
- 2026-11-23T00:55:45Z focused
- 2026-11-23T00:55:45Z predicted from its closes: 42 min, 1 attempt(s)
- 2026-11-23T01:11:59Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, lenses
- 2026-11-23T01:30:18Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-23T01:45:10Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-23T02:01:21Z land: parked: conflicts with an earlier lane in the train: plugin/lib/sampo/lanes.py
- 2026-11-23T02:30:47Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a0b75164b9f3f4639 removed, work kept on worktree-agent-a0b75164b9f3f4639 — recovery 1 of 2: merge conflict
- 2026-11-23T02:30:49Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6061.builder.md
- 2026-11-23T02:31:05Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-ae946a40ef06fc308: its start point is now this checkout's (was 014c5f080); work done in the other is not in this diff
- 2026-11-23T02:31:05Z focused
- 2026-11-23T02:34:48Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-23T02:53:34Z merged worktree-agent-ae946a40ef06fc308 in merge train
- 2026-11-23T02:54:20Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-23T02:54:27Z done
- 2026-11-23T02:54:27Z land: close commit pending
- 2026-11-23T02:54:37Z committed ffcdb943c (1 file)
- 2026-11-23T02:54:38Z land: close committed
- 2026-11-23T02:54:38Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ae946a40ef06fc308
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6062 [PERFORMANCE M, planned, 2 steps] Builder explore/edit split: a cheap explorer (Haiku or local) writes a working-set note…
- T-6060 [FEATURE M, planned, 3 steps] Cost meter against native: dollars per landed lane across all roles (lead, builders,…
- T-6063 [PERFORMANCE M, planned, 2 steps] Close already-true tasks at intake: before a brief is written, each criterion's verify…
- decision 2026-11-22: [cites: user steer 2026-11-22] No Claude-model benchmark or exam runs (Sonnet, Opus, Fable, plain Claude Code or Sampo-in-Claude-Code) until the use…
## Close fields
CHANGELOG: An S lane now builds on the local model first and goes to a Claude builder, with the local diff and notes, only when the local run abstains, fails its verify, times out or touches a sensitive path; landings are recorded per lane class and a class under 30% of 5 tries routes to Claude (T-6061).
TITLE: Local-first builder cascade for S lanes (T-6061)
LESSON: Build a cascade's hand-over on the existing re-brief path (resume) plus a per-class record, so a cheap-tier failure costs one extra brief, not a new flow.
NUMBERS: none: routing change, measured by the per-class rows in local-first.jsonl once it runs
DOCS: docs/map/ops-1.md
LENSES: cost: one verify run plus one jsonl row per local lane, about 100 lanes, no model calls added; error: any escalation failure is logged and leaves the lane for `sampo lane recover`, so it fails closed; races: one attempt file and one meta stamp per lane, written before resume, so a second brief sees "already stopped"; test: `LocalFirst.test_a_stub_local_run_that_lands_the_lane_spends_no_claude_builder_tokens` fails without the change; input: the local log tail is redacted and capped at 4000 characters, scope paths are only matched, never executed.
## Measurements
none: routing change, measured by the per-class rows in local-first.jsonl once it runs
## Lessons
- Build a cascade's hand-over on the existing re-brief path (resume) plus a per-class record, so a cheap-tier failure costs one extra brief, not a new flow.
## Files touched
- plugin/tests/test_localruns.py
- plugin/lib/sampo/localruns.py
- plugin/lib/sampo/lanes.py
- plugin/tests/run.py
- docs/map/ops-1.md
- plugin/lib/sampo/cli.py
- plugin/tests/test_lanes.py
