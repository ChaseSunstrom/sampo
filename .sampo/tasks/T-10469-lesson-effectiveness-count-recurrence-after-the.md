---
id: T-10469
type: FIX
tier: S
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T16:59:24Z
updated: 2026-12-03T16:59:46Z
asked: derived
---
# Lesson effectiveness: count recurrence after the lesson was shown, add a score column
## Raw request
> Lesson effectiveness: count recurrence after the lesson was shown, add a score column
## Interpretation
Reading 1 (chosen): recall.lessons counts a recurrence only if the failure came after the lesson was first shown, keys shown counts consistently, and adds a score (recurred or effective, unscored when never shown) to the rows and the --lessons text, with no automatic retirement; MASTER.md stops naming the removed backtest flag. Reading 2 (ruled out): retire lessons automatically on a bad score, because the spec says no automatic retirement.
## Assumptions (confidence)
## Acceptance criteria
- [ ] A fixture lesson shown then followed by a recurrence scores 'recurred'; one never followed scores 'effective'; tripwire rows are not double counted in shown — verify with `python3 plugin/tests/run.py test_recall -k LessonScore`
- [ ] MASTER.md fmrecall line names no removed backtest flag — verify with `! grep -n 'backtest-built' MASTER.md`
## Non-goals
## Approach (options → choice → why)
Option 1: in lessons() read lesson_shown events with their timestamps, take the first shown time per task, count a recurrence only when the failure time is later than it, add score to each row and a column in _render_lessons; likely outcome: three small tests green, about 40 lines. Option 2: use-what-exists: keep the closed-time comparison and only add the column; likely outcome: the score stays wrong because shown is ignored. Option 3: do-less: only fix the MASTER.md line; fails if: the LessonScore tests stay red. Option 4: new ledger of per-lesson outcomes; fails if: it adds a second store and a scan on a hot path. Choice 1 (85%): smallest change that makes the measure correct.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Add failing LessonScore tests in plugin/tests/test_recall.py (shown then recurred, never recurred, tripwire not double counted)  <- CURRENT
2. [ ] In recall.lessons compare failure time to the lesson_shown timestamp, fix the shown key mismatch (log_shown 'of' vs b.id), add a score field; render it in _render_lessons with no auto retirement
3. [ ] Correct the MASTER.md fmrecall line naming the removed backtest flag; run the test
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_recall -k LessonScore` → ✗ exit 1 · run.py: no test matches test_recall with -k LessonScore [ran] [world c30dcdb9a4] (2026-12-03T16:59:46Z)
- (ac 2) `! grep -n 'backtest-built' MASTER.md` → ✗ exit 1 · 261:- `fmrecall` (T-2546's MASTER-clause matcher and `sampo recall --backtest-built`… [→ files-lib-3](docs/map/files-lib-3.md) [ran] [world c30dcdb9a4] (2026-12-03T16:59:46Z)
## Log
- 2026-12-03T16:59:24Z created
## Follow-ups captured
