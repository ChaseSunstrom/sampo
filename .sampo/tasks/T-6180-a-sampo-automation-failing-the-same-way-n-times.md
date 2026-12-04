---
id: T-6180
type: FEATURE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-23T04:42:39Z
updated: 2026-11-23T05:40:06Z
asked: derived
builder_model: haiku
base: fd575b687c11640ee5b81e720bd6fccf76c71781
base_tree: da5da8f5eeca8730144b3bb5466505ca23f132f2
predict_minutes: 10
predict_attempts: 1
plan0_at: 2026-11-23T04:43:21Z
plan0_scope: []
pilot_for: 2026-11-23T04:55:23Z
pilot_done_for: 2026-11-23T04:55:23Z
pilot_done_tip: 755157ea46b17d2d42f6b9ff8842081ac00f74f5
pilot_outcome: exception
builder_returned: 2026-11-23T04:55:23Z
review_tree: db88b2922b50
pilot_tip: 755157ea46b17d2d42f6b9ff8842081ac00f74f5
pilot_ok: [intent:755157ea46b17d2d42f6b9ff8842081ac00f74f5, adversary:755157ea46b17d2d42f6b9ff8842081ac00f74f5]
changes_asked: lane-pilot
changes_asked_at: 2026-11-23T05:32:10Z
changes_asked_tree: db88b2922b50
lane_stop: merged 2026-11-23T05:39:36Z
ptier: small
ptier_why: claimed S
verified: strong
---
# A Sampo automation failing the same way N times in a row pages the lead: 35 lane pilots in a row ended in exception with one reason (the driver check) and nothing surfaced it, so the lead did their work by hand
## Raw request
> A Sampo automation failing the same way N times in a row pages the lead: 35 lane pilots in a row ended in exception with one reason (the driver check) and nothing surfaced it, so the lead did their work by hand
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] 3 consecutive pilot (or resolver, verify runner, ship) outcomes with the same exception reason raise one urgent andon in sampo next naming the reason and file one discovered task, once per reason per day — verify with `python3 plugin/tests/run.py test_lanepilot -k RepeatedException`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first: RepeatedException red on trunk
2. [x] a shared streak counter over the pilot_done, resolver and runner ledger events; andon plus task new --source discovered, deduped by reason
## Resume here
<!-- auto -->
- 2026-11-23T04:52:14Z step 1/2: test-first: RepeatedException red on trunk
- git: worktree-agent-a4438351903c7e441; 5 uncommitted: plugin/lib/sampo/core.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/pilotsig.py, plugin/lib/sampo/train.py, plugin/tests/test_lanepilot.py
- touched since last checkpoint: .fm-scratch/timing.py, plugin/lib/sampo/pilotsig.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py, plugin/lib/sampo/core.py, plugin/tests/test_lanepilot.py
## Docs impact
none: the rule is documented in the repeat_check and repeat_andons docstrings; no page lists the pilot's reasons.
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k RepeatedException` → ✗ exit 1 · Ran 5 tests in 14.4s (1 jobs, 16 at a time; slowest: RepeatedException 2s; cpu 6.1 s) / FAILED (1 classes: test_lanepilot.RepeatedException) [ran] [tree 266c61b9905f] [world c30dcdb9a4] (2026-11-23T04:45:01Z)
- (step 1) `python3 plugin/tests/run.py test_lanepilot -k RepeatedException` → ✗ exit 1 · Ran 5 tests in 5.2s (1 jobs, 16 at a time; slowest: RepeatedException 2s; cpu 2.3 s) / FAILED (1 classes: test_lanepilot.RepeatedException) [ran] [tree 7c0323d13202] [world c30dcdb9a4] (2026-11-23T04:45:14Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k RepeatedException` → exit 0 · Ran 5 tests in 4.7s (1 jobs, 16 at a time; slowest: RepeatedException 2s; cpu 2.8 s) / OK [ran] [tree 33f29555651f] [world c30dcdb9a4] (2026-11-23T04:45:45Z)
- (step 2) `python3 plugin/tests/run.py test_lanepilot -k RepeatedException` → exit 0 · Ran 5 tests in 3.9s (1 jobs, 16 at a time; slowest: RepeatedException 3s; cpu 2.7 s) / OK [ran] [tree 33f29555651f] [world c30dcdb9a4] (2026-11-23T04:45:54Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k RepeatedException` → ✗ exit 1 · Ran 9 tests in 10.1s (1 jobs, 16 at a time; slowest: RepeatedException 4s; cpu 4.1 s) / FAILED (1 classes: test_lanepilot.RepeatedException) [ran] [tree 68138874c18c] [world c30dcdb9a4] (2026-11-23T04:52:08Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k RepeatedException` → exit 0 · Ran 9 tests in 3.6s (1 jobs, 16 at a time; slowest: RepeatedException 3s; cpu 3.0 s) / OK [ran] [tree 89c06f9c6378] [world c30dcdb9a4] (2026-11-23T04:52:44Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k RepeatedException` → exit 0 · Ran 9 tests in 6.0s (1 jobs, 16 at a time; slowest: RepeatedException 4s; cpu 3.8 s) / OK [ran] [tree db88b2922b50] [world c30dcdb9a4] (2026-11-23T04:54:03Z)
- (step 1) `python3 plugin/tests/run.py test_lanepilot -k RepeatedException` → exit 0 · Ran 9 tests in 5.5s (1 jobs, 16 at a time; slowest: RepeatedException 4s; cpu 3.7 s) / OK [ran] [tree db88b2922b50] [world c30dcdb9a4] (2026-11-23T04:54:16Z)
- (step 2) `python3 plugin/tests/run.py test_ledger_kinds test_ledger_kinds_guard` → exit 0 · Ran 3 tests in 22.8s (1 jobs, 16 at a time; slowest: LedgerKindsGuard 9s; cpu 15.1 s); 8 more green in the cache / OK [ran] [tree db88b2922b50] [world c30dcdb9a4] (2026-11-23T04:54:41Z)
- (step 3) `python3 plugin/tests/run.py test_left_out test_docs` → exit 0 · Ran 27 tests in 22.1s (8 jobs, 16 at a time; slowest: DocsProof 4s, TaskLifecycle 2s, BoardClose 1s; cpu 17.5 s); 120 more green in the cache / OK [ran] [tree db88b2922b50] [world c30dcdb9a4] (2026-11-23T04:55:04Z)
- (step 4) `python3 plugin/tests/run.py test_train -k Ship` → exit 0 · Ran 21 tests in 5.4s (1 jobs, 16 at a time; slowest: StandingShip 3s; cpu 3.0 s) / OK [ran] [tree db88b2922b50] [world c30dcdb9a4] (2026-11-23T04:55:12Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree db88b2922b50] (2026-11-23T05:32:40Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree db88b2922b50] (2026-11-23T05:32:40Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k RepeatedException` → exit 0 · Ran 9 tests in 3.5s (1 jobs, 16 at a time; slowest: RepeatedException 3s; cpu 2.8 s) / OK [ran] [tree 0ffb5806eda3] [world c30dcdb9a4] (2026-11-23T05:39:47Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 755157ea4)` → as recorded before the merge, after lane tip 755157ea4 [tree 0ffb5806eda3] (2026-11-23T05:39:47Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 755157ea4)` → as recorded before the merge, after lane tip 755157ea4 [tree 0ffb5806eda3] (2026-11-23T05:39:47Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 755157ea4)` → as recorded before the merge, after lane tip 755157ea4 [tree 0ffb5806eda3] (2026-11-23T05:39:47Z)
## Log
- 2026-11-23T04:42:39Z created
- 2026-11-23T04:43:05Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6180.builder.md
- 2026-11-23T04:43:21Z focused
- 2026-11-23T04:43:21Z predicted from its closes: 10 min, 1 attempt(s)
- 2026-11-23T04:49:35Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, lenses
- 2026-11-23T04:49:35Z lane pilot: a git attributes file names a driver: .gitattributes sets merge=sampo-map, which the git config defines (git would run it in the pilot's own calls)
- 2026-11-23T04:55:23Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-23T04:55:25Z lane pilot: a git attributes file names a driver: .gitattributes sets merge=sampo-map, which the git config defines (git would run it in the pilot's own calls)
- 2026-11-23T05:39:36Z merged worktree-agent-a4438351903c7e441 in merge train
- 2026-11-23T05:39:53Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-23T05:39:57Z done
- 2026-11-23T05:39:57Z land: close commit pending
- 2026-11-23T05:40:05Z committed c449cc42e (1 file)
- 2026-11-23T05:40:05Z land: close committed
- 2026-11-23T05:40:06Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a4438351903c7e441
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6178 [FIX S, active, 2 steps] The lane pilot refuses every lane since 21:25: its driver check counts Sampo's own sampo-map merge driver (T-5472) as a planted one, so 3…
- T-6102 [FEATURE M, done, 2 steps] The land resolves its own parked conflicts with no lead turn: a lane parked for a code… — lesson: A parked lane the land can resolve co…
- T-6011 [FIX M, done, 4 steps] Lane pilot answers are lost: lanepilot prints {lanes:[…]} as indented JSON, pilotsig reads the last line as {tid,outcome} → every accept/ch…
- decision 2026-11-23: Re-architecture brainstorm slate (T-6036): build T-6042 verdict-loss alarms, T-6043 typed reviewer replies, T-6044 lens map + verdict cache, T-6045 …
## Close fields
CHANGELOG: A lane pilot failing with one reason three times in a row raises one urgent andon in sampo next and files one discovered task, once per reason per day (T-6180).
TITLE: Repeated pilot exceptions raise one urgent andon (T-6180)
LESSON: A failure that repeats the same way must surface itself: a streak check on the outcome ledger, deduped by reason and day, not a lead who finds it by hand.
NUMBERS: ledger reads per recorded pilot outcome: 0 → 1 bounded tail read (0.26 ms on the live ledger, 200 lines filtered to pilot_done); sampo next adds one 2000-line scan (1.61 ms, measured with _tail_rows on the live ledger)
DOCS: none: the rule is documented in the repeat_check and repeat_andons docstrings; no page lists the pilot's reasons.
LENSES: cost: one 200-line filtered tail read per recorded pilot outcome, plus a 2000-line scan on each `sampo next`; error: `repeat_check` swallows and logs, so the settle stays fail-open; races: the andon check runs outside the project lock, and a race can log a duplicate andon line; test: `test_three_exceptions_in_a_row_raise_one_andon_and_one_task` fails without the change; input: the reason comes from lane text, redacted and capped before it reaches the task.
## Measurements
ledger reads per recorded pilot outcome: 0 → 1 bounded tail read (0.26 ms on the live ledger, 200 lines filtered to pilot_done); sampo next adds one 2000-line scan (1.61 ms, measured with _tail_rows on the live ledger)
## Lessons
- A failure that repeats the same way must surface itself: a streak check on the outcome ledger, deduped by reason and day, not a lead who finds it by hand.
## Plan gaps
- failed first: step 1 test-first: RepeatedException red on trunk
## Files touched
- plugin/tests/test_lanepilot.py
- plugin/lib/sampo/pilotsig.py
- plugin/lib/sampo/core.py
- .fm-scratch/timing.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/train.py
