---
id: T-10577
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T19:10:51Z
updated: 2026-12-03T19:11:46Z
asked: derived
---
# Lessons scored against outcomes: record the lessons each task was shown and print sampo lessons score (part 1 of T-8640)
## Raw request
> Lessons scored against outcomes: record the lessons each task was shown and print sampo lessons score (part 1 of T-8640)
## Interpretation
Reading 1 (chosen): record which finished-task lessons each working task was shown (focus recall already logs the viewing task; the edit tripwire event names only the lesson's own task, so it gains a viewer field) and add a new sampo lessons score verb that, per lesson, prints the first-pass rate of the tasks that saw it against those that did not, review rounds, the gap, both counts, flags no measurable effect, calls an item under a minimum view count too few to judge, and lists each flagged lesson with a rewrite-or-retire proposal. Reading 2 (ruled out): extend recall --lessons only, because that table counts how often a lesson's own task was shown and compares nothing to outcomes, and the request names a sampo lessons score verb.
## Assumptions (confidence)
## Acceptance criteria
- [ ] each task's seen lessons are recorded for focus recall and edit tripwires (the tripwire event names the viewing task) — verify with `python3 plugin/tests/run.py test_lesson_score -k Seen`
- [ ] sampo lessons score prints each lesson's first-pass rate with it shown vs without, review rounds, the gap and the counts, flags no measurable effect, and calls items under the minimum views too few to judge — verify with `python3 plugin/tests/run.py test_lesson_score -k Score`
- [ ] flagged lessons are listed with a rewrite-or-retire proposal (text, rates, tasks it recurred in) — verify with `python3 plugin/tests/run.py test_lesson_score -k Rewrite`
- [ ] the verb is in help and the existing playbook tests still pass — verify with `python3 plugin/tests/run.py test_lesson_score test_playbook_use test_playbook_evals test_help`
## Non-goals
## Approach (options → choice → why)
Option 1: new module lessonscore.py with a pure score function over seen sets, outcomes._first_finish and lanes.rounds_all, and a thin verb in cli.py; likely outcome: small, ledger reads only, testable on a fixture ledger. Option 2: use-what-exists: add a with/without column to recall.lessons; likely outcome: no new verb, but recall.py grows and the spec names the verb. Option 3: do-less: only add the viewer field and print counts; fails if nobody can tell a lesson with no effect from one with, which is the stated problem. Option 4: matched comparison (same type and tier arm) instead of all other tasks; fails if matched arms are too small to judge: print n for both arms and keep the all-tasks arm as the headline, the matched arm as a second column if cheap. Choice 1 (75%): measured, cheap, no model call, and a floor on views keeps noise from being flagged.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Red tests first in plugin/tests/test_lesson_score.py for Seen, Score and Rewrite on a fixture ledger  <- CURRENT
2. [ ] Add the viewer field to the tripwire lesson_shown event in hooks.py (act.id) and a seen-by reader in recall.py over both event shapes; a row without a viewer is skipped
3. [ ] New plugin/lib/sampo/lessonscore.py: score(p) joining seen sets with outcomes._first_finish, lanes.rounds_all and refusals; register the sampo lessons verb with score, --json and --min-n in cli.py with help and verb-docs
4. [ ] Run the criteria and the help tests; run sampo lessons score on the live ledger and read the real output
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lesson_score -k Seen` → ✗ exit 1 · run.py: no test matches test_lesson_score with -k Seen [ran] [world c30dcdb9a4] (2026-12-03T19:11:46Z)
- (ac 2) `python3 plugin/tests/run.py test_lesson_score -k Score` → ✗ exit 1 · run.py: no test matches test_lesson_score with -k Score [ran] [world c30dcdb9a4] (2026-12-03T19:11:46Z)
- (ac 3) `python3 plugin/tests/run.py test_lesson_score -k Rewrite` → ✗ exit 1 · run.py: no test matches test_lesson_score with -k Rewrite [ran] [world c30dcdb9a4] (2026-12-03T19:11:46Z)
- (ac 4) `python3 plugin/tests/run.py test_lesson_score test_playbook_use test_playbook_evals test_help` → ✗ exit 1 · run.py: no test matches test_lesson_score [ran] [world c30dcdb9a4] (2026-12-03T19:11:46Z)
## Log
- 2026-12-03T19:10:51Z created
## Follow-ups captured
