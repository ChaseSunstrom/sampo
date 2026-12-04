---
id: T-6106
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-23T03:02:05Z
updated: 2026-11-23T03:46:19Z
asked: verbatim
builder_model: haiku
base: d248c57be2177b97ac781194842bee5652d470d3
base_tree: d5f24c3294e0461f780ff238d8476fe36c337cd8
predict_minutes: 48
predict_attempts: 1
plan0_at: 2026-11-23T03:13:32Z
plan0_scope: []
builder_returned: 2026-11-23T03:17:04Z
pilot_for: 2026-11-23T03:17:04Z
review_tree: 8cac3800cba5
pilot_tip: ea752153facd986eef90a70e408492eda714e47c
pilot_ok: []
pilot_done_for: 2026-11-23T03:17:04Z
pilot_done_tip: ea752153facd986eef90a70e408492eda714e47c
pilot_outcome: changes
reviewed_tip: ea752153facd986eef90a70e408492eda714e47c
ptier: trivial
ptier_why: tests only
accepted_tip: ea752153facd986eef90a70e408492eda714e47c
accepted_at: 1795403886.6
lane_stop: merged 2026-11-23T03:25:18Z
verified: strong
---
# Builder briefs never ask for a report file the harness refuses: the final message is the…
## Raw request
> FIX: builder briefs never ask for a report file the harness refuses: the final message is the report (CHANGELOG/TITLE/LESSON lines included) and Sampo reads it from the agent's return; check 9f4e05a92's report.txt path is not refused the same way.
> CONTEXT: the user (2026-11-22 21:0x): "try to use haiku for everything instead of sonnet, so we can get more done with the little usage we have left, and for every single failure/possible failure, have automations or something in place so stuff like that doesn't happen again, and cost is saved, and performance, and its faster".
> CONTEXT: failures seen this evening, each needing a lead turn: T-6090 parked on a lanes.py conflict twice, T-5707 and T-6061 parked (lanepilot.py, test_child_launch.py, lanes.py); T-6048 and T-6062 each grew a docs/map line past 2000 chars (test_docs.MapShards red at land); sampo lane recover refused T-6090 "builder's process is alive" after its agent had returned; sampo lane brief refused T-6089 "waits on T-6044: still building" after T-6044's merge 0ec3dc293 was in foreman/build; four builders lost a turn when the harness refused their .fm-scratch/report.md write ("Subagents should return findings as text"); T-6088's local run spent its output budget thinking 3 times and hit the deadline before step 1; sampo task prove refuses a test-only repair of a trunk red.
> DONE-WHEN: the builder brief names no file write for the report, and the close reads the lines from the returned text :: python3 plugin/tests/run.py test_lane_brief -k ReportInMessage
## Interpretation
Reading 1 (chosen): the report file is already gone from the rules. agents/fm-builder.md (line 104) says to write no report file, and tests/test_agent_report_cap.py (line 47) pins that from T-5963. The report.txt path in commit 9f4e05a92 was a CHANGELOG line only (that commit touches CHANGELOG.md alone) and never reached an agent file or a brief, so no code names it now. The brief's rules come from the agent file (lanes.brief_contract at 1322, contract at 1309), and the close reads the lines from the returned message (hooks._close_fields, hooks.py 8874), falling back to the tip-commit trailers. What remains is to pin it: the test ReportInMessage scans every agent file and one rendered builder brief (lanes.builder_brief, 5340) for a report file write, and runs the close on a returned message with no trailers. Reading 2: name a new report path in the brief (for example under .fm-scratch): ruled out, because the harness refused the .fm-scratch/report.md write itself (this task's failure), so any file path repeats it, and the returned message is the one channel that always arrives.
## Assumptions (confidence)
## Acceptance criteria
- [x] the builder brief names no file write for the report, and the close reads the lines from the returned text — verify with `python3 plugin/tests/run.py test_lane_brief -k ReportInMessage`
- [x] the report.txt path from T-5963 (9f4e05a92) is written by Sampo from the returned text, and no brief line asks a builder to write it — verify with `python3 plugin/tests/run.py test_lane_brief -k ReportInMessage`
## Non-goals
## Approach (options → choice → why)
1) Reuse tests/test_agent_report_cap.py (line 47) and the rule text that lanes.brief_contract (1322) carries: ReportInMessage scans every agent file and one rendered builder brief for a report file write, and runs hooks._close_fields (8874) on a returned message with no trailers. fails if: a report wording lives only in a generated brief section that an agent-file scan misses, so the test renders the brief rather than reading the file alone. 2) Edit the history (the CHANGELOG line of 9f4e05a92). fails for nothing and changes no behaviour, so not done. 3) Teach the close to read a report file when one exists. fails if: the harness refuses the write again, the failure this task names. Choice 1 (80%). Security: adversary review (the close fields come from a subagent's returned text and touch hooks.py if a case is red). Never let a stubbed Popen's pid reach os.kill/os.killpg; never write real home paths, user names or hosts into tests or commits. 4) Do less: tell builders a refused report write is fine. fails if: each builder still spends the turn.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/cli.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/moonscale.py, plugin/tests/test_moons_scale.py, plugin/lib/sampo/train.py; past FIXes T-2895, T-2949, T-3130, T-3265, T-3364.
## Execution prompt
## Steps
1. [x] test-first: ReportInMessage on trunk (cases: a rendered builder brief or an agent file that names a report file write fails; a returned message with CHANGELOG and TITLE lines and no commit trailers has them read; a returned message with no close lines closes with no error; if the agent-file case is already green, the test pins it and its docstring says so)
2. [x] implementation only where a case is red: lanes.builder_brief (5340) or hooks._close_fields (8874); no docs/map line
## Resume here
## Docs impact
none: test file only, no docs or map line
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lane_brief -k ReportInMessage` → exit 0 · Ran 5 tests in 7.5s (1 jobs, 16 at a time; slowest: ReportInMessage 1s; cpu 5.9 s) / OK [ran] [tree 37da40e1476c] [world c30dcdb9a4] (2026-11-23T03:15:27Z)
- (step 1) `python3 plugin/tests/run.py test_lane_brief -k ReportInMessage` → exit 0 · Ran 5 tests in 2.6s (1 jobs, 16 at a time; slowest: ReportInMessage 1s; cpu 2.0 s) / OK [ran] [tree 1d92759510fd] [world c30dcdb9a4] (2026-11-23T03:15:39Z)
- (step 1) `python3 plugin/tests/run.py test_lane_brief -k ReportInMessage` → exit 0 · Ran 5 tests in 2.1s (1 jobs, 16 at a time; slowest: ReportInMessage 1s; cpu 1.7 s) / OK [ran] [tree 8cac3800cba5] [world c30dcdb9a4] (2026-11-23T03:16:23Z)
- `python3 plugin/tests/run.py test_lane_brief -k ReportInMessage` → exit 0 · Ran 5 tests in 6.1s (1 jobs, 16 at a time; slowest: ReportInMessage 1s; cpu 5.5 s) / OK (start tree + this task's tests) [ran] [tree 8cac3800cba5] [world c30dcdb9a4] (2026-11-23T03:16:39Z)
- `python3 plugin/tests/run.py test_lane_brief -k ReportInMessage` → exit 0 · Ran 5 tests in 1.6s (1 jobs, 16 at a time; slowest: ReportInMessage 1s; cpu 1.4 s) / OK [ran] [tree 8cac3800cba5] [world c30dcdb9a4] (2026-11-23T03:16:39Z)
- (audit intent) `ea752153f: test-only pin (ReportInMessage, 5 tests): no agent file or rendered brief asks for a report file, the close reads CHANGELOG/TITLE/LESSON from the returned text; the rule already held on trunk` → ok: pin only [tree 8cac3800cba5] (2026-11-23T03:18:05Z)
- (audit edge) `a paraphrased report-file instruction would pass the regex; prove refuses a pin that passes on trunk (T-6108's neighbour)` → ok [tree 8cac3800cba5] (2026-11-23T03:18:05Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_brief -k ReportInMessage` → exit 0 · Ran 5 tests in 2.2s (1 jobs, 16 at a time; slowest: ReportInMessage 1s; cpu 1.9 s) / OK [ran] [tree b2dcfc7c3a66] [world c30dcdb9a4] (2026-11-23T03:27:19Z)
- (ac 2) `python3 plugin/tests/run.py test_lane_brief -k ReportInMessage` → exit 0 · Ran 5 tests in 2.2s (1 jobs, 16 at a time; slowest: ReportInMessage 1s; cpu 1.9 s) / OK [ran] [tree b2dcfc7c3a66] [world c30dcdb9a4] (2026-11-23T03:27:19Z)
- (step 2) `python3 plugin/tests/run.py test_lane_brief -k ReportInMessage` → exit 0 · Ran 5 tests in 2.2s (1 jobs, 16 at a time; slowest: ReportInMessage 1s; cpu 1.9 s) / OK [ran] [tree b2dcfc7c3a66] [world c30dcdb9a4] (2026-11-23T03:27:19Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip ea752153f)` → as recorded before the merge, after lane tip ea752153f [tree b2dcfc7c3a66] (2026-11-23T03:27:19Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip ea752153f)` → as recorded before the merge, after lane tip ea752153f [tree b2dcfc7c3a66] (2026-11-23T03:27:19Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip ea752153f)` → as recorded before the merge, after lane tip ea752153f [tree b2dcfc7c3a66] (2026-11-23T03:27:19Z)
## Log
- 2026-11-23T03:02:05Z created
- 2026-11-23T03:12:33Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6106.builder.md
- 2026-11-23T03:13:32Z focused
- 2026-11-23T03:13:32Z predicted from its closes: 48 min, 1 attempt(s)
- 2026-11-23T03:17:04Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught, lenses
- 2026-11-23T03:25:18Z merged worktree-agent-a89d9a4b5a6783b4c in merge train
- 2026-11-23T03:27:09Z steps settled (land): step 2 took criterion 1's run (python3 plugin/tests/run.py test_lane_brief -k ReportInMess…)
- 2026-11-23T03:27:21Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-23T03:27:26Z done
- 2026-11-23T03:27:26Z land: close commit pending
- 2026-11-23T03:46:18Z committed 50464aa95 (1 file)
- 2026-11-23T03:46:18Z land: close committed
- 2026-11-23T03:46:19Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a89d9a4b5a6783b4c
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6105 [FIX M, planned, 2 steps] A dependency whose merge is already in the integration branch counts as met at brief…
- T-6103 [FIX M, planned, 2 steps] A builder returns a lane that would pass the land's repo-shape gate: its finish check…
- T-6108 [FIX M, planned, 2 steps] Sampo task prove accepts a test-only repair of a trunk red: red on the start tree's HEAD…
- decision 2026-11-19: T-5365: a train's confirm after a lane is left out reruns only the red names (and flaky ones) and the other gates whole, no longer every test the le…
## Close fields
CHANGELOG: Builder briefs and agent files are pinned to ask for no report file, and the close reads the close lines from the returned message (T-6106).
TITLE: Pin the builder report rule: the final message is the report (T-6106)
LESSON: A rule the harness enforces gets a test that scans every agent file and a rendered brief, so no wording can bring a refused file write back.
NUMBERS: none: a test-only pin, no runtime change to measure
DOCS: none: test file only, no docs or map line
WHY-NOT-CAUGHT: the rule was pinned only by one agent's test (test_agent_report_cap); nothing scanned the rendered builder brief or a returned message with no trailers, so a brief asking for a report file would pass until a builder lost a turn.
LENSES: cost: one test module, about 2 s per run, no runtime path; error: test-only, a red test fails closed; races: none, tests use self.tmp; test: none fails on trunk, and test_no_agent_file_asks_for_a_report_file fails if fm-builder.md asks for a report file again; input: fixed repo files and fixed hook payloads, no untrusted text
## Regression test
none: a pin-only change; the rule (no report file, the close reads the returned message) already held on trunk, and ReportInMessage now fails if any agent file or rendered brief asks for a report file again
## Measurements
none: a test-only pin, no runtime change to measure
## Why not caught
the rule was pinned only by one agent's test (test_agent_report_cap); nothing scanned the rendered builder brief or a returned message with no trailers, so a brief asking for a report file would pass until a builder lost a turn.
## Lessons
- A rule the harness enforces gets a test that scans every agent file and a rendered brief, so no wording can bring a refused file write back.
## Files touched
- plugin/tests/test_lane_brief.py
