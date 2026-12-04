---
id: T-5953
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: []
depends_on: [T-5947]
source: discovered
created: 2026-11-22T19:40:40Z
updated: 2026-11-22T20:29:42Z
asked: derived
builder_model: sonnet
base: 5ae7177a1858269e098882678fb222ff965f762b
base_tree: 68409d29cc542014c6481a262dc31cb6467d209c
predict_minutes: 31
predict_attempts: 1
plan0_at: 2026-11-22T19:41:57Z
plan0_scope: []
pilot_for: 2026-11-22T19:51:20Z
review_tree: f436e7579d30
changes_asked: a0bf0359ddb0e45f3
changes_asked_at: 2026-11-22T19:48:25Z
changes_asked_tree: f436e7579d30
builder_returned: 2026-11-22T19:51:20Z
reviewed_tip: 1145ab79278293f1ab36b7fbbbf2ee31514719f8
ptier: normal
ptier_why: claimed M; 6 files; 345 changed lines; no linked test for plugin/lib/sampo/cli.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanes.py
accepted_at: 1795377184.7
lane_stop: merged 2026-11-22T20:00:07Z
verified: strong
unproven: [docs, perf-typed]
---
# sampo lane say T-X delta|fix|merge-trunk: the round message built from the lane tip and the last review's findings, zero model tokens
## Raw request
> sampo lane say T-X delta|fix|merge-trunk: the round message built from the lane tip and the last review's findings, zero model tokens
## Interpretation
Part of the shorthand task (user: 'specify things that expand out, for anything, with very little token usage'). Every builder round today is a 150-250 word message the lead writes by hand from facts Sampo holds: the lane's tip and branch, the last review's findings with file:line and severity, the standing safety line (never let a stubbed Popen's pid reach os.kill), the tests the brief names. Reading 1 (chosen): a verb that renders the message from those records, the lead adding at most a one-line steer. Reading 2: a Haiku writer; ruled out because the facts are all in state.
## Assumptions (confidence)
## Acceptance criteria
- [x] sampo lane say T-X fix prints a message naming the lane's tip, each open finding (severity, file:line, fix), the tests to rerun and the safety line; delta prints the reviewer request with the commit range since its last round; merge-trunk names the conflicting files from the land's park line — verify with `python3 plugin/tests/run.py test_lanes -k LaneSay`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: the review file the reviewer returns (lens sections) saved by sampo audit prep's path, the lane record's tip, the brief's tests and safety lines; render with a fixed template per kind. fails if: a review's text has no parseable lens sections (falls back to quoting it whole). 2) Haiku renders. fails if: tokens for deterministic text. 3) Do less: a snippet file. fails if: the lead still fills it. Choice 1 (85%).
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first with a fixture review and lane record; implement in lanes.py beside the brief writer
## Resume here
<!-- auto -->
- 2026-11-22T19:49:01Z steps 1/1 done
- git: worktree-agent-afadb24f34ba11c33; 2 uncommitted: plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py
- touched since last checkpoint: plugin/lib/sampo/hooks.py, plugin/lib/sampo/cli.py, plugin/tests/test_hooks_subagent.py, docs/map/ops-1.md, plugin/tests/test_lanes.py, plugin/lib/sampo/lanes.py
## Docs impact
docs/map/ops-1.md (round messages bullet)
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lanes -k LaneSay 2>&1 | tail -40` → ✗ exit 1 · Ran 9 tests in 4.7s (1 jobs, 16 at a time; slowest: LaneSay 1s; cpu 4.3 s) / FAILED (1 classes: test_lanes.LaneSay) [ran] [tree 6d76c48d7fa9] [world c30dcdb9a4] (2026-11-22T19:44:56Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k LaneSay` → exit 0 · Ran 9 tests in 3.5s (1 jobs, 16 at a time; slowest: LaneSay 2s; cpu 2.6 s) / OK [ran] [tree e243afc75719] [world c30dcdb9a4] (2026-11-22T19:45:47Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k LaneSay 2>&1 | grep -E "^(FAIL|ERROR|OK|Ran)"` → ✗ exit 1 · Ran 13 tests in 2.5s (1 jobs, 16 at a time; slowest: LaneSay 2s; cpu 2.1 s) / FAILED (1 classes: test_lanes.LaneSay) [ran] [tree 454e40e3a082] [world c30dcdb9a4] (2026-11-22T19:48:52Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k LaneSay` → ✗ exit 1 · Ran 13 tests in 4.4s (1 jobs, 16 at a time; slowest: LaneSay 3s; cpu 3.5 s) / FAILED (1 classes: test_lanes.LaneSay) [ran] [tree 8c99f82ae964] [world c30dcdb9a4] (2026-11-22T19:49:58Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k LaneSay` → exit 0 · Ran 13 tests in 3.0s (1 jobs, 16 at a time; slowest: LaneSay 2s; cpu 2.7 s) / OK [ran] [tree 0638f0951b45] [world c30dcdb9a4] (2026-11-22T19:50:05Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k LaneSay` → exit 0 · Ran 13 tests in 2.6s (1 jobs, 16 at a time; slowest: LaneSay 2s; cpu 2.3 s) / OK [ran] [tree 3f403f874b22] [world c30dcdb9a4] (2026-11-22T19:50:12Z)
- (audit adversary) `fm-reviewer rounds 1-2 on trunk quoting, data framing, park regex, --json rows` → clean: all four round-1 findings closed (lanes.py 1981/1987, _data at 1956/1962/1976, anchored regex 1903, _say_row) [tree 3f403f874b22] (2026-11-22T19:52:56Z)
- (audit intent) `fm-reviewer round 2` → criteria met; LOW: reviewed_tip stamped only by accept, so delta after an unaccepted round spans the lane (it says so): T-5961 [tree 3f403f874b22] (2026-11-22T19:52:57Z)
- (audit edge) `fm-reviewer round 2` → LOWs to T-5961: lane_conflict fallback tail without kinds; a cut park line's trailing ellipsis [tree 3f403f874b22] (2026-11-22T19:52:58Z)
- (audit operator) `fm-reviewer round 2: cost per call` → clean: one ledger tail plus 4-8 git calls, no model [tree 3f403f874b22] (2026-11-22T19:52:58Z)
- (audit maintainer) `fm-reviewer round 2` → LOW to T-5961: fixes() duplicates _say_finding without defang [tree 3f403f874b22] (2026-11-22T19:52:59Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k LaneSay` → exit 0 · Ran 13 tests in 5.8s (1 jobs, 16 at a time; slowest: LaneSay 4s; cpu 3.5 s) / OK [ran] [tree 41d112ab95d0] [world c30dcdb9a4] (2026-11-22T20:29:15Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 1145ab792)` → as recorded before the merge, after lane tip 1145ab792 [tree 41d112ab95d0] (2026-11-22T20:29:15Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 1145ab792)` → as recorded before the merge, after lane tip 1145ab792 [tree 41d112ab95d0] (2026-11-22T20:29:15Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 1145ab792)` → as recorded before the merge, after lane tip 1145ab792 [tree 41d112ab95d0] (2026-11-22T20:29:15Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 1145ab792)` → as recorded before the merge, after lane tip 1145ab792 [tree 41d112ab95d0] (2026-11-22T20:29:15Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 1145ab792)` → as recorded before the merge, after lane tip 1145ab792 [tree 41d112ab95d0] (2026-11-22T20:29:15Z)
## Log
- 2026-11-22T19:40:40Z created
- 2026-11-22T19:41:47Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5953.builder.md
- 2026-11-22T19:41:57Z focused
- 2026-11-22T19:41:57Z predicted from its closes: 31 min, 1 attempt(s)
- 2026-11-22T19:46:44Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, lenses
- 2026-11-22T19:51:20Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-22T20:00:07Z merged worktree-agent-afadb24f34ba11c33 in merge train
- 2026-11-22T20:29:30Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T20:29:35Z done
- 2026-11-22T20:29:35Z land: close commit pending
- 2026-11-22T20:29:41Z committed 46ba8aa03 (1 file)
- 2026-11-22T20:29:42Z land: close committed
- 2026-11-22T20:29:42Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-afadb24f34ba11c33
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5952 [PERFORMANCE L, planned, 1 steps] Shorthand that expands: the lead writes terse specs, templates or a cheap model expand them, checked by the same gates
- T-5584 [FEATURE M, planned, 5 steps] **Claude gate:** Run no benchmark, eval, or comparison that calls a Claude model until…
- T-4185 [FEATURE L, done, 4 steps] STEER 2026-11-10 (verbatim): 'and its not just those things either, i want the AI to… — lesson: A parent whose parts each closed with t…
- decision 2026-11-04: [cites: user steer 2026-11-04: MOON CATALOGUE AT SCALE: grow the Moons catalogue to 10,000 candidate moons, all about what Sampo can do for its user…
- similar past tasks were L: consider --tier L
- the similar finished task took 4 steps
## Close fields
CHANGELOG: sampo lane say ID fix|delta|merge-trunk [steer] prints the builder's or reviewer's round message from the lane tip, the review's findings (now with their fix), the brief's tests and the standing safety line, with no model call (T-5953).
TITLE: sampo lane say renders the round message with zero model tokens (T-5953)
LESSON: a message the lead writes by hand from facts Sampo already holds is a verb: render it from the records and leave the lead one line of steer.
NUMBERS: none: a new verb; its cost is a ledger tail read and three git calls, no model
DOCS: docs/map/ops-1.md (round messages bullet)
LENSES: cost: one ledger tail (4000 lines) plus about 4 git calls per call, a few calls per round across ~100 agents, no model; error: bad kind, no finding, no new commit or no conflict is refused with a message, nothing is sent or written; races: reads the ledger and git as they are, a finding logged after the read shows on the next call; test: LaneSay.test_fix_names_the_tip_each_finding_the_tests_and_the_safety_line fails without the change (no `say` action); input: findings, commit subjects and file names are untrusted, so each is flattened to one printable line and capped, and the steer is capped at 300.
## Measurements
none: a new verb; its cost is a ledger tail read and three git calls, no model
## Lessons
- a message the lead writes by hand from facts Sampo already holds is a verb: render it from the records and leave the lead one line of steer.
## Files touched
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/hooks.py
- plugin/tests/test_lanes.py
- plugin/lib/sampo/cli.py
- plugin/tests/test_hooks_subagent.py
- docs/map/ops-1.md
