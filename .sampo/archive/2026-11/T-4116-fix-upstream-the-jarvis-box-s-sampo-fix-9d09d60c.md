---
id: T-4116
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-10T14:34:18Z
updated: 2026-11-11T05:16:29Z
base: 2c947d0268d4e455a7b8e95201e7254f22627c08
verified: strong
unproven: [meaning]
base_tree: 103a69f3e44e2dabe2b7d47916d0eed2bbb76af4
lane_stop: merged 2026-11-11T05:06:30Z
lane_verified: c2d529d34c9c11f4bc6b4afcfcbbea8f02566e11
---
# FIX: upstream the JARVIS box's Sampo fix 9d09d60c: Task.add_evidence kept newlines in…
## Raw request
> FIX: upstream the JARVIS box's Sampo fix 9d09d60c: Task.add_evidence kept newlines in the command, so evidence() (which reads only '- ' lines) dropped a heredoc run's '→ exit 0' and a multi-line run could never close a step or a miss; the box's sync now stops until it lands here (laying this tree over it would drop it)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a multi-line command's run is one evidence line that keeps its exit and passes its step — verify with `python3 plugin/tests/run.py test_evidence_quality -k multi_line`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
## Resume here
## Docs impact
none: evidence's own format
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_evidence_quality -k multi_line` → red as expected (exit 1) · Ran 1 tests in 0.6s (1 jobs, 16 at a time; slowest: Inconclusive 0s; cpu 0.5 s) / FAILED (1 classes: test_evidence_quality.Inconclusive) [ran] [tree 2eb3c965ce22] [world c30dcdb9a4] (2026-11-10T14:34:40Z)
- (step 2) `python3 plugin/tests/run.py test_evidence_quality` → exit 0 · Ran 0 tests in 0.9s (0 jobs, 16 at a time; slowest: ; cpu 0.7 s); 20 more green in the cache / OK [ran] [tree 2136a13de17f] [world c30dcdb9a4] (2026-11-10T14:35:06Z)
- (ac 1) `python3 plugin/tests/run.py test_evidence_quality -k multi_line` → exit 0 · Ran 1 tests in 0.6s (1 jobs, 16 at a time; slowest: Inconclusive 0s; cpu 0.5 s) / OK [ran] [tree 2136a13de17f] [world c30dcdb9a4] (2026-11-10T14:35:07Z)
- `python3 plugin/tests/run.py test_evidence_quality -k multi_line` → ✗ exit 1 · Ran 1 tests in 2.2s (1 jobs, 16 at a time; slowest: Inconclusive 0s; cpu 2.1 s) / FAILED (1 classes: test_evidence_quality.Inconclusive) (start tree + this task's tests) [ran] [tree 2136a13de17f] [world c30dcdb9a4] (2026-11-10T14:35:10Z)
- `python3 plugin/tests/run.py test_evidence_quality -k multi_line` → exit 0 · Ran 1 tests in 0.6s (1 jobs, 16 at a time; slowest: Inconclusive 0s; cpu 0.4 s) / OK [ran] [tree 2136a13de17f] [world c30dcdb9a4] (2026-11-10T14:35:10Z)
- (ac 1) `python3 plugin/tests/run.py test_evidence_quality -k multi_line` → exit 0 · reused: the same command passed on this tree and world at 2026-11-10T14:35:10Z [ran] [tree 2136a13de17f] [world c30dcdb9a4] (2026-11-10T14:35:13Z)
- (audit intent) `self: read the box's diff (cherry-picked as is): add_evidence turns newlines in the command into spaces, as it already did for the result, so evidence(), which reads only '- ' lines, sees the whole run with its exit; redaction and backtick escaping happen before, as before; the new test records a heredoc run and finds one line with '→ exit 0'; test_evidence_quality green` → the box's fix is kept rather than overwritten by the next sync, and it is tested here before it lands [tree 2136a13de17f] (2026-11-10T14:35:13Z)
- (audit edge) `self: read the box's diff (cherry-picked as is): add_evidence turns newlines in the command into spaces, as it already did for the result, so evidence(), which reads only '- ' lines, sees the whole run with its exit; redaction and backtick escaping happen before, as before; the new test records a heredoc run and finds one line with '→ exit 0'; test_evidence_quality green` → evidence written before stays split (the box's commit says so); a command whose meaning depends on its newlines is only recorded, never rerun from this line (fm reruns the criterion's own verify command) [tree 2136a13de17f] (2026-11-10T14:35:13Z)
- (audit self) `self: read the box's diff (cherry-picked as is): add_evidence turns newlines in the command into spaces, as it already did for the result, so evidence(), which reads only '- ' lines, sees the whole run with its exit; redaction and backtick escaping happen before, as before; the new test records a heredoc run and finds one line with '→ exit 0'; test_evidence_quality green` → no findings [tree 2136a13de17f] (2026-11-10T14:35:13Z)
## Log
- 2026-11-10T14:34:18Z created
- 2026-11-10T14:34:25Z lane: ~/.claude/foreman.lanes/T-4116 on foreman/T-4116
- 2026-11-10T14:34:40Z start point recorded late (no focus had kept one): its diff starts at 5511e78
- 2026-11-10T14:43:39Z done
- 2026-11-10T14:43:46Z committed 31966d360 (1 file)
- 2026-11-11T05:06:30Z merged foreman/T-4116 in merge train
- 2026-11-11T05:06:31Z lane removed: ~/.claude/foreman.lanes/T-4116
- 2026-11-11T05:16:29Z verified: the full suite is green on c2d529d34
## Follow-ups captured
## Close fields
CHANGELOG: a multi-line command (a heredoc run) is recorded as one evidence line, so its exit is read and it can close a step or a miss; the fix came from the JARVIS box's own Sampo session (T-4116)
TITLE: a heredoc run's evidence keeps its exit (T-4116)
LESSON: a fix a remote box's session makes to Sampo is real work: the sync that laid this tree over the box would have dropped it, so the sync now stops until the box's own commits are upstreamed
NUMBERS: one line in core.py; the box's sync failed 11 times today on the unknown parent before it was seen
DOCS: none: evidence's own format
## Measurements
one line in core.py; the box's sync failed 11 times today on the unknown parent before it was seen
## Why not caught
no evidence test recorded a multi-line command; only results were ever multi-line in tests
## Lessons
- a fix a remote box's session makes to Sampo is real work: the sync that laid this tree over the box would have dropped it, so the sync now stops until the box's own commits are upstreamed
## Files touched
- plugin/lib/sampo/core.py
- plugin/tests/test_evidence_quality.py
