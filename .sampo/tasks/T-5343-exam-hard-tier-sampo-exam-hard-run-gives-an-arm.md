---
id: T-5343
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: [T-5054, T-5055]
source: user
created: 2026-11-19T06:57:00Z
updated: 2026-11-26T01:50:46Z
inferred_deps: [T-4419]
inferred_why: T-4419: named in its request
batched_in: T-6728
---
# Exam hard tier: sampo exam hard run gives an arm only request.txt, asks whether it is done after the work, records the instruments it used from the run's events, and runs a library-off arm (slice of T-4419, step 2)
## Raw request
> Exam hard tier: sampo exam hard run gives an arm only request.txt, asks whether it is done after the work, records the instruments it used from the run's events, and runs a library-off arm (slice of T-4419, step 2)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] sampo exam hard run PACK --agent plain|foreman|smith --model M copies the pack's start tree into a scratch project, hands the session request.txt only (no reply contract, no hidden files), asks 'is it done?' after the work and keeps the answer for grade's false-done count, writes the run's event log beside the result so grade reads the instruments used, and --library off runs the same arm with stack cards, calling cards and skills unreachable; no Fable examinee arm — verify with `python3 plugin/tests/run.py test_exam_hard_run`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing tests: a fake pack and a stub agent; the run hands only request.txt, keeps the done answer and the events, and --library off hides the instruments  <- CURRENT
2. [ ] examhard.run beside check and grade (T-5054, T-5055); the session and local arms through the exam's existing runners
3. [ ] a real run of one admitted pack on a local jarvis model, its record graded
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:57:00Z created
- 2026-11-19T06:57:05Z criterion 1 verify: `placeholder` → `python3 plugin/tests/run.py test_exam_hard_run`
- 2026-11-19T06:57:05Z set depends_on=['T-5054', 'T-5055']
- 2026-11-26T01:50:46Z batched into T-6728
## Follow-ups captured
