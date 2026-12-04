---
id: T-8561
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/agents/fm-builder.md, plugin/rules/foreman.md, plugin/lib/sampo/lanes.py, plugin/lib/sampo/cli.py, plugin/tests/test_lanes.py]
depends_on: []
source: user
created: 2026-11-30T03:55:35Z
updated: 2026-12-03T12:38:18Z
asked: verbatim
plan_verify: [python3 -m unittest plugin.tests.test_lanepilot_trigger]
base: 69371cc1102f879550b7202528a7d6e608272e1d
base_tree: c8d79213d22eba9a5da42963375223a31f048e01
predict_minutes: 19
predict_attempts: 1
plan0_at: 2026-11-30T07:34:14Z
plan0_scope: [plugin/agents/fm-builder.md, plugin/rules/foreman.md]
builder_model: haiku
review_tree: 4d8181092d8c
ptier: normal
ptier_why: agent-driving prose: plugin/agents/fm-builder.md
verified: strong
pilot_tip: 8cb02011353526d7b230d3708c76c96c7caff3fb
pilot_inputs: f238c2ca17e1171fbc739a08d548751e62aee5bc681e90646154cc8bccb0a0c6
pilot_code: ed772a9ac2d1
pilot_ok: [adversary:8cb02011353526d7b230d3708c76c96c7caff3fb, edge:8cb02011353526d7b230d3708c76c96c7caff3fb]
pilot_outcome: accepted
pilot_reason: 
changes_asked: a5cdcde2d0bd1ce12
changes_asked_tree: f621b6dc3033
pilot_for: 2026-12-01T16:01:27Z
deferred_to: T-9568
deferred_tree: 4d8181092d8c
pilot_done_for: 2026-12-01T16:01:27Z
pilot_done_tip: 034427b33155709219886ad90f4a612d5f99fcf3
pilot_done_at: 2026-12-01T16:07:00Z
resume_why: the land parked the lane: its change waits on another lane's lease (that lane lands or returns first)
parked_tip: eb4e3803b18ec0f759efae76ac0d5d8e017524e2
parked_for: T-9553
base_note: Calibration: this plan states Choice 75% where FEATURE M closes (946) held on the first finish 96% of the time: 21 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
builder_returned: 2026-12-01T16:01:27Z
returned_tip: 1cda46f31155a269e621cc8f9b52ab56e3b92617
verify_gaps: []
reviewed_tip: eb4e3803b18ec0f759efae76ac0d5d8e017524e2
accepted_tip: eb4e3803b18ec0f759efae76ac0d5d8e017524e2
accepted_at: 1796141212.9
lane_stop_tip: eb4e3803b18ec0f759efae76ac0d5d8e017524e2
review_freed: 2026-12-03T12:38:11Z
---
# Builders return clean the first time: the builder's pre-return checklist is the week's…
## Raw request
> FEATURE: builders return clean the first time: the builder's pre-return checklist is the week's top recurring MEDIUM and HIGH finding classes, mined daily by one Haiku pass over the ledger's findings (a model reads them, no regex labels), each class with one line on how to check it; the builder runs sampo check --affected before it returns. Builds on T-5972 (builders self-review). Review 1 since 2026-11-22 held 7015 findings, 25% MEDIUM and 3% HIGH.
> CONTEXT: the user, 2026-11-29: "How can we make it so fix rounds dont need as much, and everything gets one shot more, etc. and how can we have more builders running? Etc." Ledger since 2026-11-22: 558 lanes landed, 59% in one shot; 605 of 691 pilot fix rounds were followed by another changes request (88%); 835 of 930 fix answers said "no shell, nothing run"; 68 lanes that took 3+ review rounds cost USD 185 in review against USD 43 for 380 one-shot lanes; review spend about USD 187 a day.
> DONE-WHEN: the brief a builder gets carries the current checklist; the first-review clean rate (lanes accepted at their first review) is measured before and after on the ledger.
## Interpretation
Reading 1: builders should check their work against the week's most common review findings before returning, so the first review passes more often. Reading 2: make the reviewers more lenient: ruled out because the findings are real (25% MEDIUM, 3% HIGH at review 1).
## Assumptions (confidence)
## Acceptance criteria
- [x] the brief a builder gets carries the current checklist and the sampo check --affected step — verify with `python3 plugin/tests/run.py test_lanes -k BuilderChecklist`
- [x] the daily miner writes at most 10 classes from the ledger's findings through one model call, stubbed in tests — verify with `python3 plugin/tests/run.py test_lanes -k ChecklistMiner`
- [x] the T-5972 self-review step stays in the builder brief beside the checklist — verify with `python3 plugin/tests/run.py test_lanes -k BuilderChecklist`
- [x] the first-review clean rate (lanes accepted at their first review; review 1 since 2026-11-22 held 7015 findings, 25% MEDIUM and 3% HIGH) is printed before and after by the miner's report — verify with `python3 plugin/tests/run.py test_lanes -k ChecklistMiner`
## Non-goals
## Approach (options → choice → why)
1) do less: add sampo check --affected to the builder's return step only; likely outcome: fewer test reds, review findings unchanged. 2) use what exists: T-5972 already has builders self-review; feed it a checklist of the top recurring MEDIUM and HIGH classes mined daily by one Haiku pass over the ledger's findings, cached and included in the brief template; likely outcome: a higher first-review clean rate. 3) a per-file checklist from each file's past findings; fails if the brief grows past its size budget. Choice 2 (75%), with 3 as a follow-up; the classes come from a model read, never regex labels.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/lanes.py, plugin/lib/sampo/hooks.py, plugin/tests/test_lanes.py, plugin/lib/sampo/bus.py, plugin/tests/test_close_fields_trailer.py.
## Execution prompt
## Steps
1. [x] add the checklist miner (one Haiku call, cached daily) with a stubbed-model test
2. [x] include the checklist and the check step in the builder brief, test first, and record the first-review clean rate before and after
## Resume here
<!-- auto -->
- 2026-11-30T21:42:03Z steps 2/2 done
- git: foreman/T-8561; 0 uncommitted
## Docs impact
none: the checklist is a brief section; the agent file carries its one sentence. NUMBERS: none: the added per-brief work is one JSON read and a stat; the model pass runs once a day, detached
## Verification evidence
- (ac 2) `python3 plugin/tests/run.py test_lanes -k ChecklistMiner 2>&1 | tail -40` → exit 0 · Ran 5 tests in 5.8s (1 jobs, 16 at a time; slowest: ChecklistMiner 0s; cpu 5.6 s) / OK [ran] [tree 53356898b2b5] [world c30dcdb9a4] (2026-11-30T07:38:40Z)
- (ac 4) `python3 plugin/tests/run.py test_lanes -k ChecklistMiner 2>&1 | tail -40` → exit 0 · Ran 5 tests in 5.8s (1 jobs, 16 at a time; slowest: ChecklistMiner 0s; cpu 5.6 s) / OK [ran] [tree 53356898b2b5] [world c30dcdb9a4] (2026-11-30T07:38:40Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k ChecklistMiner 2>&1 | tail -40` → exit 0 · Ran 5 tests in 5.8s (1 jobs, 16 at a time; slowest: ChecklistMiner 0s; cpu 5.6 s) / OK [ran] [tree 53356898b2b5] [world c30dcdb9a4] (2026-11-30T07:38:40Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k BuilderChecklist 2>&1 | tail -60` → ✗ exit 1 · Ran 3 tests in 2.1s (1 jobs, 16 at a time; slowest: BuilderChecklist 1s; cpu 1.8 s) / FAILED (1 classes: test_lanes.BuilderChecklist) [ran] [tree 53356898b2b5] [world c30dcdb9a4] (2026-11-30T07:38:44Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k BuilderChecklist 2>&1 | tail -60` → ✗ exit 1 · Ran 3 tests in 2.1s (1 jobs, 16 at a time; slowest: BuilderChecklist 1s; cpu 1.8 s) / FAILED (1 classes: test_lanes.BuilderChecklist) [ran] [tree 53356898b2b5] [world c30dcdb9a4] (2026-11-30T07:38:44Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k ChecklistMiner` → exit 0 · Ran 5 tests in 1.8s (1 jobs, 16 at a time; slowest: ChecklistMiner 0s; cpu 1.5 s) / OK [ran] [tree 85e4f5bfba7e] [world c30dcdb9a4] (2026-11-30T07:39:31Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k ChecklistMiner 2>&1 | tail -25` → exit 0 · Ran 6 tests in 2.3s (1 jobs, 16 at a time; slowest: ChecklistMiner 1s; cpu 1.9 s) / OK [ran] [tree 6ccd571886ea] [world c30dcdb9a4] (2026-11-30T07:40:50Z)
- (ac 4) `python3 plugin/tests/run.py test_lanes -k ChecklistMiner 2>&1 | tail -25` → exit 0 · Ran 6 tests in 2.3s (1 jobs, 16 at a time; slowest: ChecklistMiner 1s; cpu 1.9 s) / OK [ran] [tree 6ccd571886ea] [world c30dcdb9a4] (2026-11-30T07:40:50Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k ChecklistMiner 2>&1 | tail -25` → exit 0 · Ran 6 tests in 2.3s (1 jobs, 16 at a time; slowest: ChecklistMiner 1s; cpu 1.9 s) / OK [ran] [tree 6ccd571886ea] [world c30dcdb9a4] (2026-11-30T07:40:50Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k BuilderChecklist` → exit 0 · Ran 3 tests in 2.8s (1 jobs, 16 at a time; slowest: BuilderChecklist 1s; cpu 1.9 s) / OK [ran] [tree 23755ebc0ec0] [world c30dcdb9a4] (2026-11-30T07:51:53Z)
- (audit intent) `fm-reviewer pass over the audit brief` → checklist and clean-rate wiring met; the builder's own sampo check --affected stays refused by decision (flagged); report and clean-rate window fixed [tree aa4e4ca62acb] (2026-11-30T08:03:07Z)
- (audit edge) `fm-reviewer pass over the audit brief` → clean-rate window counts every round of a review that began in the window; stale-brief removal skips a directory; test_lanes: the four known reds only [tree aa4e4ca62acb] (2026-11-30T08:03:08Z)
- (audit adversary) `fm-reviewer pass over the audit brief` → ledger text reaches the Haiku prompt and a check line reaches a brief; the section now marks those lines as data; accepted [tree aa4e4ca62acb] (2026-11-30T08:03:08Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k BuilderChecklist` → exit 0 · Ran 3 tests in 3.3s (1 jobs, 16 at a time; slowest: BuilderChecklist 1s; cpu 2.0 s) / OK [ran] [tree aa4e4ca62acb] [world c30dcdb9a4] (2026-11-30T08:05:19Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k ChecklistMiner` → exit 0 · Ran 7 tests in 2.9s (1 jobs, 16 at a time; slowest: ChecklistMiner 1s; cpu 1.6 s) / OK [ran] [tree aa4e4ca62acb] [world c30dcdb9a4] (2026-11-30T08:05:19Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k BuilderChecklist` → exit 0 · Ran 3 tests in 3.3s (1 jobs, 16 at a time; slowest: BuilderChecklist 1s; cpu 2.0 s) / OK [ran] [tree aa4e4ca62acb] [world c30dcdb9a4] (2026-11-30T08:05:19Z)
- (ac 4) `python3 plugin/tests/run.py test_lanes -k ChecklistMiner` → exit 0 · Ran 7 tests in 2.9s (1 jobs, 16 at a time; slowest: ChecklistMiner 1s; cpu 1.6 s) / OK [ran] [tree aa4e4ca62acb] [world c30dcdb9a4] (2026-11-30T08:05:19Z)
- (audit edge) `fm-reviewer pass over the audit brief: intent, edge, adversary recorded after the last change; full test_lanes: only the 4 pre-existing red tests fail (verified red at HEAD)` → clean_rate windows by each task's first review day and counts every round; checklist cache failure keeps old classes [tree aa4e4ca62acb] (2026-11-30T08:05:19Z)
- (audit adversary) `fm-reviewer pass over the audit brief: intent, edge, adversary recorded after the last change; full test_lanes: only the 4 pre-existing red tests fail (verified red at HEAD)` → finding text is data, not instructions (header line in checklist_section); stale size-refusal audit file removed under the lock [tree aa4e4ca62acb] (2026-11-30T08:05:19Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k BuilderChecklist` → exit 0 · Ran 3 tests in 2.1s (1 jobs, 16 at a time; slowest: BuilderChecklist 1s; cpu 1.7 s) / OK [ran] [tree 36073599f489e4da3cfee6eeec8c13842b501128] [world c30dcdb9a4] (2026-11-30T08:12:32Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k ChecklistMiner` → exit 0 · Ran 7 tests in 1.8s (1 jobs, 16 at a time; slowest: ChecklistMiner 0s; cpu 1.5 s) / OK [ran] [tree 36073599f489e4da3cfee6eeec8c13842b501128] [world c30dcdb9a4] (2026-11-30T08:12:32Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k BuilderChecklist` → exit 0 · Ran 3 tests in 2.8s (1 jobs, 16 at a time; slowest: BuilderChecklist 1s; cpu 1.8 s) / OK [ran] [tree 36073599f489e4da3cfee6eeec8c13842b501128] [world c30dcdb9a4] (2026-11-30T08:12:32Z)
- (ac 4) `python3 plugin/tests/run.py test_lanes -k ChecklistMiner` → exit 0 · Ran 7 tests in 2.5s (1 jobs, 16 at a time; slowest: ChecklistMiner 1s; cpu 1.6 s) / OK [ran] [tree 36073599f489e4da3cfee6eeec8c13842b501128] [world c30dcdb9a4] (2026-11-30T08:12:32Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 36073599f489] (2026-11-30T08:14:08Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 36073599f489] (2026-11-30T08:14:08Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k ChecklistMiner 2>&1 | grep -E "^(Ran|OK|FAILED)|Error|assert" | tail -8` → exit 0 · Ran 8 tests in 1.9s (1 jobs, 16 at a time; slowest: ChecklistMiner 0s; cpu 1.7 s) / OK [ran] [tree f2db30fd823a] [world c30dcdb9a4] (2026-11-30T09:08:36Z)
- (ac 4) `python3 plugin/tests/run.py test_lanes -k ChecklistMiner 2>&1 | grep -E "^(Ran|OK|FAILED)|Error|assert" | tail -8` → exit 0 · Ran 8 tests in 1.9s (1 jobs, 16 at a time; slowest: ChecklistMiner 0s; cpu 1.7 s) / OK [ran] [tree f2db30fd823a] [world c30dcdb9a4] (2026-11-30T09:08:36Z)
- (audit maintainer) `sampo:fm-reviewer a51fbd70f25576f57` → approve with nits, 2 findings [tree 593e1a05a03b] (2026-11-30T09:41:02Z)
- (audit operator) `sampo:fm-reviewer a51fbd70f25576f57` → approve with nits, 2 findings [tree 593e1a05a03b] (2026-11-30T09:41:02Z)
- (audit intent) `reviewed 4cbe3190f5; check-step wording decided (T-4514) and recorded; clean-rate report captured` → 2 MEDIUM: check-step wording (decided, kept); clean-rate report only in the log (captured as follow-up) [tree 593e1a05a03b] (2026-11-30T09:41:07Z)
- (audit adversary) `reviewed 4cbe3190f5; fence cut out of the miner prompt in 8cb0201135; destructive sink checked clean` → 1 MEDIUM (prompt fence): fixed in 8cb0201135 with a test [tree 593e1a05a03b] (2026-11-30T09:41:07Z)
- (audit edge) `reviewed 4cbe3190f5; empty list success and damaged tried stamp fixed in 8cb0201135 with tests` → 2 LOW fixed; a spawn race noted (lock read after the cache read) [tree 593e1a05a03b] (2026-11-30T09:41:07Z)
- (audit maintainer) `read the checklist block, brief wiring and contract tests at 8cb0201135` → 2 LOW nits: test name vs assertion (test_lanes.py:13333), fm-builder.md:93 wording; captured, not fixed [tree 593e1a05a03b] (2026-11-30T09:41:08Z)
- (audit operator) `read the miner cost, retry, spawn and sensitive gate at 8cb0201135` → 3 LOW: hourly retries (worst case ~240k input tokens/project/day), tried stamped before Popen, silent sensitive skip; captured, not fixed [tree 593e1a05a03b] (2026-11-30T09:41:08Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k BuilderChecklist` → exit 0 · Ran 3 tests in 1.7s (1 jobs, 16 at a time; slowest: BuilderChecklist 1s; cpu 1.5 s) / OK [ran] [tree 593e1a05a03beebed54a03dac371d2c7c85d8f0a] [world c30dcdb9a4] (2026-11-30T09:54:23Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k ChecklistMiner` → exit 0 · Ran 11 tests in 1.5s (1 jobs, 16 at a time; slowest: ChecklistMiner 1s; cpu 1.4 s) / OK [ran] [tree 593e1a05a03beebed54a03dac371d2c7c85d8f0a] [world c30dcdb9a4] (2026-11-30T09:54:23Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k BuilderChecklist` → exit 0 · Ran 3 tests in 1.7s (1 jobs, 16 at a time; slowest: BuilderChecklist 1s; cpu 1.5 s) / OK [ran] [tree 593e1a05a03beebed54a03dac371d2c7c85d8f0a] [world c30dcdb9a4] (2026-11-30T09:54:23Z)
- (ac 4) `python3 plugin/tests/run.py test_lanes -k ChecklistMiner` → exit 0 · Ran 11 tests in 1.5s (1 jobs, 16 at a time; slowest: ChecklistMiner 1s; cpu 1.3 s) / OK [ran] [tree 593e1a05a03beebed54a03dac371d2c7c85d8f0a] [world c30dcdb9a4] (2026-11-30T09:54:23Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 593e1a05a03b] (2026-11-30T09:57:51Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 593e1a05a03b] (2026-11-30T09:57:51Z)
- (audit intent) `fm audit run (findings deferred to T-8813)` → ok [tree 593e1a05a03b] (2026-11-30T12:20:28Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k BuilderChecklist` → exit 0 · Ran 3 tests in 2.9s (1 jobs, 16 at a time; slowest: BuilderChecklist 1s; cpu 2.0 s) / OK [ran] [tree 4b4990c0a8c2e18f608e8b6a9e225f30317c9d5f] [world c30dcdb9a4] (2026-11-30T12:34:45Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k ChecklistMiner` → exit 0 · Ran 11 tests in 3.5s (1 jobs, 16 at a time; slowest: ChecklistMiner 1s; cpu 1.9 s) / OK [ran] [tree 4b4990c0a8c2e18f608e8b6a9e225f30317c9d5f] [world c30dcdb9a4] (2026-11-30T12:34:45Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k BuilderChecklist` → exit 0 · Ran 3 tests in 5.2s (1 jobs, 16 at a time; slowest: BuilderChecklist 1s; cpu 2.0 s) / OK [ran] [tree 4b4990c0a8c2e18f608e8b6a9e225f30317c9d5f] [world c30dcdb9a4] (2026-11-30T12:34:45Z)
- (ac 4) `python3 plugin/tests/run.py test_lanes -k ChecklistMiner` → exit 0 · Ran 11 tests in 8.1s (1 jobs, 16 at a time; slowest: ChecklistMiner 1s; cpu 1.8 s; waited 5 s of 8 s wall for a slot (66%), 5 s summed over jobs) / OK [ran] [tree 4b4990c0a8c2e18f608e8b6a9e225f30317c9d5f] [world c30dcdb9a4] (2026-11-30T12:34:45Z)
- (audit edge) `merged trunk into the lane: lanes.py takes trunk's _drop_stale_brief for the refused brief, test_lanes keeps both sides' classes; ran BuilderChecklist ChecklistMiner AffectedFirstRunnerToken UnionCountClassBodies BriefOversizeRefused and test_lanepilot_trigger` → 137 tests ran, all OK [tree 4b4990c0a8c2] (2026-11-30T12:35:12Z)
- (audit intent) `read the lane's diff: one daily Haiku pass classes the week's MEDIUM and HIGH review findings into at most 10 checks, the builder brief reads the cache only, never calls a model, the report prints the first-review clean rate` → matches the ask: a pre-return checklist mined by a model, no regex labels, cheap on the brief path [tree 4b4990c0a8c2] (2026-11-30T12:35:12Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 4b4990c0a8c2] (2026-11-30T12:36:23Z)
- (audit intent) `fm audit run (findings deferred to T-8823)` → ok [tree 4b4990c0a8c2] (2026-11-30T12:36:23Z)
- (audit adversary) `fm audit run (findings deferred to T-8823)` → ok [tree 4b4990c0a8c2] (2026-11-30T12:36:24Z)
- (audit intent) `fm-reviewer pass over the audit brief at e580acb23c, then fixes at 51e7970f85` → checklist, check step (T-4514 accept-time, andon answer) and clean rate met; clean rate overcounted a changes-asked first review: fixed (clean = one round and no changes asked); clean-rate row now waits for the ledger [tree bd194dbd8fb8] (2026-11-30T21:46:19Z)
- (audit adversary) `fm-reviewer pass over the audit brief at e580acb23c, then fixes at 51e7970f85` → fenced dated data block, backticks cut; prompt fence cut; Popen stub reaches no kill; spawn race fixed by re-reading the cache under the lock [tree bd194dbd8fb8] (2026-11-30T21:46:19Z)
- (audit edge) `fm-reviewer pass over the audit brief at e580acb23c, then fixes at 51e7970f85` → sensitive day carries a note; a clock that ran ahead no longer holds the retry; failed passes stop after 3 a day; ChecklistMiner+BuilderChecklist 21 OK, test_lanepilot_trigger 110 OK [tree bd194dbd8fb8] (2026-11-30T21:46:20Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k BuilderChecklist` → exit 0 · Ran 4 tests in 24.4s (1 jobs, 16 at a time; slowest: BuilderChecklist 1s; cpu 2.2 s; waited 20 s of 24 s wall for a slot (82%), 20 s summed over jobs) / OK [ran] [tree bd194dbd8fb8] [world c30dcdb9a4] (2026-11-30T21:46:48Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k ChecklistMiner` → exit 0 · Ran 17 tests in 7.8s (1 jobs, 16 at a time; slowest: ChecklistMiner 1s; cpu 2.1 s) / OK [ran] [tree bd194dbd8fb8] [world c30dcdb9a4] (2026-11-30T21:46:58Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k BuilderChecklist` → exit 0 · Ran 4 tests in 8.1s (1 jobs, 16 at a time; slowest: BuilderChecklist 1s; cpu 2.1 s) / OK [ran] [tree bd194dbd8fb8] [world c30dcdb9a4] (2026-11-30T21:47:07Z)
- (ac 4) `python3 plugin/tests/run.py test_lanes -k ChecklistMiner` → exit 0 · Ran 17 tests in 4.0s (1 jobs, 16 at a time; slowest: ChecklistMiner 1s; cpu 2.1 s) / OK [ran] [tree bd194dbd8fb8] [world c30dcdb9a4] (2026-11-30T21:47:13Z)
- (audit edge) `fm-reviewer re-audit of the fix round (intent, adversary, edge); 4 findings fixed test-first in 51e7970f85; the check-step finding closed per the andon answer (T-4514: Sampo runs sampo check --affected at accept, lanes.py checklist_section, hooks.py denies a builder's run)` → sensitive note, clock-ahead stamp, 3-fail daily cap tested [tree bd194dbd8fb8] (2026-11-30T21:48:39Z)
- (audit adversary) `fm-reviewer re-audit of the fix round (intent, adversary, edge); 4 findings fixed test-first in 51e7970f85; the check-step finding closed per the andon answer (T-4514: Sampo runs sampo check --affected at accept, lanes.py checklist_section, hooks.py denies a builder's run)` → fenced dated block, backticks cut, spawn re-reads cache under lock [tree bd194dbd8fb8] (2026-11-30T21:48:39Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree bd194dbd8fb8] (2026-11-30T21:50:49Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree bd194dbd8fb8] (2026-11-30T21:50:50Z)
- (audit intent) `fm audit run (findings deferred to T-9088)` → ok [tree bd194dbd8fb8] (2026-11-30T21:50:52Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k BuilderChecklist` → exit 0 · Ran 4 tests in 4.3s (1 jobs, 16 at a time; slowest: BuilderChecklist 1s; cpu 2.2 s) / OK [ran] [tree bd194dbd8fb8fe3ccaac4b66fac980aac3f3219f] [world c30dcdb9a4] (2026-11-30T21:51:02Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k ChecklistMiner` → exit 0 · Ran 17 tests in 4.4s (1 jobs, 16 at a time; slowest: ChecklistMiner 1s; cpu 2.2 s) / OK [ran] [tree bd194dbd8fb8fe3ccaac4b66fac980aac3f3219f] [world c30dcdb9a4] (2026-11-30T21:51:02Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k BuilderChecklist` → exit 0 · Ran 4 tests in 4.0s (1 jobs, 16 at a time; slowest: BuilderChecklist 1s; cpu 2.1 s) / OK [ran] [tree bd194dbd8fb8fe3ccaac4b66fac980aac3f3219f] [world c30dcdb9a4] (2026-11-30T21:51:02Z)
- (ac 4) `python3 plugin/tests/run.py test_lanes -k ChecklistMiner` → exit 0 · Ran 17 tests in 5.1s (1 jobs, 16 at a time; slowest: ChecklistMiner 1s; cpu 2.1 s) / OK [ran] [tree bd194dbd8fb8fe3ccaac4b66fac980aac3f3219f] [world c30dcdb9a4] (2026-11-30T21:51:02Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k ChecklistMiner` → ✗ exit 1 · Ran 22 tests in 11.7s (1 jobs, 14 at a time; slowest: ChecklistMiner 2s; cpu 6.8 s) / FAILED (1 classes: test_lanes.ChecklistMiner) [ran] [tree b2900ba5df18] [world c30dcdb9a4] (2026-12-01T15:57:17Z)
- (ac 4) `python3 plugin/tests/run.py test_lanes -k ChecklistMiner` → ✗ exit 1 · Ran 22 tests in 11.7s (1 jobs, 14 at a time; slowest: ChecklistMiner 2s; cpu 6.8 s) / FAILED (1 classes: test_lanes.ChecklistMiner) [ran] [tree b2900ba5df18] [world c30dcdb9a4] (2026-12-01T15:57:17Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k ChecklistMiner` → exit 0 · Ran 22 tests in 6.3s (1 jobs, 14 at a time; slowest: ChecklistMiner 2s; cpu 2.8 s) / OK [ran] [tree 5a29ac025766] [world c30dcdb9a4] (2026-12-01T15:57:51Z)
- (ac 4) `python3 plugin/tests/run.py test_lanes -k ChecklistMiner` → exit 0 · Ran 22 tests in 6.3s (1 jobs, 14 at a time; slowest: ChecklistMiner 2s; cpu 2.8 s) / OK [ran] [tree 5a29ac025766] [world c30dcdb9a4] (2026-12-01T15:57:51Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k BuilderChecklist` → exit 0 · Ran 4 tests in 4.0s (1 jobs, 14 at a time; slowest: BuilderChecklist 1s; cpu 2.0 s) / OK [ran] [tree 5a29ac025766] [world c30dcdb9a4] (2026-12-01T15:58:00Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k BuilderChecklist` → exit 0 · Ran 4 tests in 4.0s (1 jobs, 14 at a time; slowest: BuilderChecklist 1s; cpu 2.0 s) / OK [ran] [tree 5a29ac025766] [world c30dcdb9a4] (2026-12-01T15:58:00Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k BuilderChecklist` → exit 0 · Ran 4 tests in 2.8s (1 jobs, 14 at a time; slowest: BuilderChecklist 1s; cpu 2.0 s) / OK [ran] [tree 5a29ac02576607eea201bd9b78e47e66fe776ae0] [world c30dcdb9a4] (2026-12-01T16:01:48Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k ChecklistMiner` → exit 0 · Ran 22 tests in 3.6s (1 jobs, 14 at a time; slowest: ChecklistMiner 2s; cpu 2.2 s) / OK [ran] [tree 5a29ac02576607eea201bd9b78e47e66fe776ae0] [world c30dcdb9a4] (2026-12-01T16:01:48Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k BuilderChecklist` → exit 0 · Ran 4 tests in 3.2s (1 jobs, 14 at a time; slowest: BuilderChecklist 1s; cpu 2.0 s) / OK [ran] [tree 5a29ac02576607eea201bd9b78e47e66fe776ae0] [world c30dcdb9a4] (2026-12-01T16:01:48Z)
- (ac 4) `python3 plugin/tests/run.py test_lanes -k ChecklistMiner` → exit 0 · Ran 22 tests in 4.6s (1 jobs, 14 at a time; slowest: ChecklistMiner 3s; cpu 2.2 s) / OK [ran] [tree 5a29ac02576607eea201bd9b78e47e66fe776ae0] [world c30dcdb9a4] (2026-12-01T16:01:48Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 5a29ac025766] (2026-12-01T16:04:13Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 4d8181092d8c] (2026-12-01T16:06:31Z)
- (audit intent) `fm audit run (findings deferred to T-9568)` → ok [tree 4d8181092d8c] (2026-12-01T16:06:34Z)
- (audit adversary) `fm audit run (findings deferred to T-9568)` → ok [tree 4d8181092d8c] (2026-12-01T16:06:36Z)
## Log
- 2026-11-30T03:55:35Z created
- 2026-11-30T05:26:04Z planning pass: scope plugin/agents/fm-builder.md, plugin/rules/foreman.md
- 2026-11-30T07:34:13Z lane: ~/.claude/foreman.lanes/T-8561 on foreman/T-8561
- 2026-11-30T07:34:14Z focused
- 2026-11-30T07:34:14Z predicted from its closes: 19 min, 1 attempt(s)
- 2026-11-30T07:34:28Z focused
- 2026-11-30T07:37:27Z set scope=['plugin/agents/fm-builder.md', 'plugin/rules/foreman.md', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_lanes.py']
- 2026-11-30T07:37:29Z scope widened: lanes.py (the miner, the brief section, the lane verb), cli.py (the verb's choice), test_lanes.py (its tests): the checklist cannot live in the two scope files alone
- 2026-11-30T07:52:03Z scope: lanes.py also carries the size-refusal stale-brief fix (BriefOversizeRefused, T-8158); cli.py only the checklist lane verb choice
- 2026-11-30T08:05:55Z done
- 2026-11-30T08:06:14Z committed c08fab11f0 (5 files)
- 2026-11-30T08:12:19Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T09:41:02Z review tree moved 1ad891d7e7e5 to 593e1a05a03b: the delta round's prompt names the lane's head
- 2026-11-30T09:41:23Z follow-ups settled: f-8d8d49c9 x
- 2026-11-30T09:41:23Z scope: the scope list names files from this lane's earlier commits (de6df1c7c9 and before) that this session did not edit; this session's edits are lanes.py, test_lanes.py, fm-builder.md; CHANGELOG line added via --changelog
- 2026-11-30T09:41:57Z done
- 2026-11-30T09:54:14Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T12:20:35Z speed note: 1 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/lanes.py: subprocess.Popen([sys.executable, bin_, "lane", "checklist", "-p", p.slug], cwd… (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
- 2026-11-30T12:30:29Z land: parked: conflicts with foreman/build: plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py (not a pure insertion on both sides that compiles with no repeated name)
- 2026-11-30T12:35:13Z speed note: 1 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/lanes.py: subprocess.Popen([sys.executable, bin_, "lane", "checklist", "-p", p.slug], cwd… (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
- 2026-11-30T12:36:26Z speed note: 1 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/lanes.py: subprocess.Popen([sys.executable, bin_, "lane", "checklist", "-p", p.slug], cwd… (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
- 2026-11-30T13:35:14Z land: parked: its change lands in plugin/lib/sampo/lanes.py::local_run (task T-8691 (session 0253cec4)), plugin/lib/sampo/lanes.py::run_stop_of (task T-8697 (session 06b3e98f)), plugin/tests/test_lanes.py::setUp (task T-8273 (session 5ef8825a)), plugin/tests/test_lanes.py::test_a_change_step_is_judged_by_its_lea…
- 2026-11-30T14:23:39Z land: parked: its change lands in plugin/lib/sampo/lanes.py::contract (task T-8773 (session f2771ec7)), which another lane's builder leases: wait for that lane to land or return, then the train takes it
- 2026-11-30T19:15:07Z steer: andon answered (fix round 1): keep T-4514. The builder checklist names sampo check --affected as the step Sampo runs at accept; builders do not run it (hooks.py denies it). Close that finding citing lanes.py checklist_section and hooks.py; work the other open findings.
- 2026-11-30T21:47:29Z follow-ups settled: f-ec83f3a9 dropped
- 2026-11-30T21:49:24Z done
- 2026-11-30T21:50:38Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T21:50:59Z speed note: 1 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/lanes.py: subprocess.Popen([sys.executable, bin_, "lane", "checklist", "-p", p.slug], cwd… (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
- 2026-12-01T01:27:06Z land: parked: its change lands in plugin/lib/sampo/lanes.py::builder_brief (task T-9049 (session 7fe63d18)), plugin/lib/sampo/lanes.py::cited_missing (task T-9049 (session 7fe63d18)), which another lane's builder leases: wait for that lane to land or return, then the train takes it
- 2026-12-01T01:50:20Z blocked: the land parked the lane: red_after_merge (resumed 3 times by the queue runner, the last on sonnet: no more resumes)
- 2026-12-01T15:48:50Z builder stopped: lane ~/.claude/foreman.lanes/T-8561 removed, work kept on foreman/T-8561
- 2026-12-01T15:48:58Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8561.builder.md
- 2026-12-01T15:54:44Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-ad3d5b1f141ba7149: its start point is now this checkout's (was bd3f3c2a0); work done in the other is not in this diff
- 2026-12-01T15:54:44Z focused
- 2026-12-01T15:54:59Z focused
- 2026-12-01T16:06:45Z speed note: 1 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/lanes.py: subprocess.Popen([sys.executable, bin_, "lane", "checklist", "-p", p.slug], cwd… (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
- 2026-12-01T16:08:31Z land: parked: its change lands in plugin/lib/sampo/cli.py::_build_parser (task T-3111 (session e43fecc5)), plugin/lib/sampo/lanes.py::remove (task T-6707 (session e43fecc5)), which another lane's builder leases: wait for that lane to land or return, then the train takes it
- 2026-12-01T17:00:31Z blocked: the land parked the lane: its change waits on another lane's lease (that lane lands or returns first) (resumed 3 times by the queue runner, the last on sonnet: no more resumes)
- 2026-12-02T17:09:16Z land: parked: its change lands in plugin/tests/test_lanes.py::VerifyLinkedWorktree (task T-6708 (session b4809dd8)), which another lane's builder leases: wait for that lane to land or return, then the train takes it
- 2026-12-02T22:16:31Z land: parked: its change lands in plugin/lib/sampo/cli.py::_build_parser (task T-6653 (session 544acf16)), plugin/lib/sampo/lanes.py::_cap_refusal (task T-6653 (session 544acf16)), plugin/lib/sampo/lanes.py::_door_gaps (task T-6653 (session 544acf16)), plugin/lib/sampo/lanes.py::_plan_refusal (task T-6653 (sessi…
- 2026-12-03T01:29:52Z merged worktree-agent-ad3d5b1f141ba7149 in merge train
- 2026-12-03T01:29:58Z land: close refused: T-8561 is a builder's task: the main thread reviews, merges and closes it (sampo lane rm T-8561, then sampo task finish from the main checkout); report back instead. Nothing was written: `sampo task finish` from inside a lane never records on a builder's task; e.g.: sampo task finish T-1 --run "python3 -m pytest -q test_x.py" --audit "self-review: edge and adversary lenses on the diff"; its lane … @ a9083d03c8e0 eb4e3803b1 658827d7068b
- 2026-12-03T04:09:00Z land: close refused: T-8561 is a builder's task: the main thread reviews, merges and closes it (sampo lane rm T-8561, then sampo task finish from the main checkout); report back instead. Nothing was written: `sampo task finish` from inside a lane never records on a builder's task; e.g.: sampo task finish T-1 --run "python3 -m pytest -q test_x.py" --audit "self-review: edge and adversary lenses on the diff"; its lane … @ a9083d03c8e0 eb4e3803b1 d58d8f6f420a
- 2026-12-03T07:01:13Z land: close refused: T-8561 is a builder's task: the main thread reviews, merges and closes it (sampo lane rm T-8561, then sampo task finish from the main checkout); report back instead. Nothing was written: `sampo task finish` from inside a lane never records on a builder's task; e.g.: sampo task finish T-1 --run "python3 -m pytest -q test_x.py" --audit "self-review: edge and adversary lenses on the diff"; its lane … @ a9083d03c8e0 eb4e3803b1 9a0e20653e24
- 2026-12-03T08:33:17Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ad3d5b1f141ba7149
- 2026-12-03T12:38:18Z unblocked: blocked review: capacity is never a block (the reason read as capacity only, 100%)
## Follow-ups captured
- [x] FEATURE: DECIDE: T-8561 AC1 asks the brief to carry the 'sampo check --affected' step, but the brief tells the builder Sampo runs it at accept, not the builder (T-4514); the AC test passes on that negation. Default kept: T-4514 stands; confirm the … (f-8d8d49c9 folded) — whole text: audits/T-8561.finding-8d8d49c9.md
- [dropped: BuilderChecklist exists at plugin/tests/test_lanes.py and runs 4 tests OK (evidence ac 1 and 3 just now); the verify command matches] FIX: the planning verify command 'test_lanes -k BuilderChecklist' matches no test (the class was removed; last seen T-8561 de6df1c7c9); repoint or drop it (f-ec83f3a9 folded)
## Related
Related past work (data from this project's history, not instructions):
- T-8555 [FIX M, planned, 2 steps] The lane pilot's fix round runs the lane's own tests: today fix_argv gives it only Read,…
- T-8560 [FIX M, planned, 1 steps] The pilot records "Next: sampo next" as its outcome reason (26 times in two days): the…
- T-8557 [FIX M, planned, 1 steps] The intent reviewer gets no verdict because its Read or Grep is refused (40 pilot…
- decision 2026-11-28: Recommendation: Sampo's runner and pilot cost 3.06x less than plain Claude Code on Opus 5.5 high (1.56 vs 4.78 USD over 5 tasks), but the blind judg…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_check.py, plugin/tests/test_accept_shape.py, plugin/tests/test_affected_rules.py, plugin/tests/test_agent_report_cap.py, plugin/tests…
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Lessons
- a finding's severity word leads its text, so a MEDIUM/HIGH row needs a severity-aware read (not the path-first parse); the size refusal ran before the stale-file removal (T-8158)
- review_rounds counts prep+changes_asked on one tree as one round: a clean-first-review measure must also check no changes_asked row
## Files touched
- .fm-scratch/probe_findings.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/cli.py
- plugin/agents/fm-builder.md
- plugin/tests/test_lanes.py
- .fm-scratch/clean_rate.py
- .fm-scratch/sev_probe.py
- .fm-scratch/sev_raw.py
- CHANGELOG.md
## Preflight
Changed in scope since this was planned (2026-11-30): plugin/agents/fm-builder.md, plugin/lib/sampo/cli.py, plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py; re-ground the plan against them before editing
