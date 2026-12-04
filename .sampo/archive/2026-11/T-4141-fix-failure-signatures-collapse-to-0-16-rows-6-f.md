---
id: T-4141
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: self
created: 2026-11-11T04:53:34Z
updated: 2026-11-11T16:05:31Z
group: mined JARVIS log fixes
predict_minutes: 14
predict_attempts: 1
plan0_at: 2026-11-11T05:39:11Z
plan0_scope: []
base: f626ca1240cdcb1a281d26d94e68c515ddeabd48
base_tree: b1920c5772915f191dc090020ec9d48ba4603704
lane_stop: merged 2026-11-11T15:49:06Z
lane_stop_tip: da571f9388f3121da0fcc2339ad980382dc352f7
verified: strong
unproven: [meaning]
lane_verified: f79dc2a1723be1ebdd0b9f220c6150efdc993953
---
# FIX: failure signatures collapse to '0' (16 rows, 6 fixes.md entries keyed 0), so…
## Raw request
> FIX: failure signatures collapse to '0' (16 rows, 6 fixes.md entries keyed 0), so lessons attach to unrelated commands; the normalizer must not reduce a line to digits CONTEXT: from mining the JARVIS session's logs 2026-11-10 (T-4134; data ~/.cache/claude-ops/jarvis-data); not yet checked against current code: prove it first
## Interpretation
Reading 1 (taken): the failure-signature normalizer reduces some error lines to a bare '0' (seen: 16 ledger rows and 6 fixes.md entries keyed 0 in another project), so a lesson learned for one failure is shown for unrelated commands; a signature must keep words. Reading 2 (ruled out): delete the '0' entries by hand there: the normalizer would make them again.
A complete version has: a signature is never empty, digits-only or under 3 word characters: pick the next informative line (e.g. skip 'Exit code 1', blank and numeric-only lines, take the last line with letters); existing stores are migrated on read (rows keyed by a digits-only signature are ignored and dropped at the next write); the lesson lookup never matches a degenerate key.
## Assumptions (confidence)
## Acceptance criteria
- [x] no signature is digits-only or empty, and degenerate stored keys never match — verify with `python3 plugin/tests/run.py test_fixes -k degenerate`
- [x] fixes suites stay green — verify with `python3 plugin/tests/run.py test_fixes test_session_fixes`
## Non-goals
## Approach (options → choice → why)
1) Guard the normalizer and the lookup, migrate on read; fails if: the fallback picks a line that varies per run (a temp path), so numbers and paths stay masked as today, only the choice of line changes.
2) Hash the whole output; fails if: no two failures ever match, lessons stop attaching.
3) use what exists: test_fixes/test_session_fixes and the normalizer in fmfixes; likely outcome: a few lines there.
4) do less: only refuse to store key '0'; fails if: other degenerate keys ('1', '') recur.
Choice: 1 with 3 (85%).
## Risks and rollback
## Execution prompt
## Steps
1. [x] red tests: outputs that today normalize to '0' get a worded signature; a store holding key '0' is ignored and cleaned
2. [x] implement
3. [x] test_fixes test_session_fixes green
## Resume here
## Docs impact
none: internal behaviour of recall.failure_signature and fixes.read.
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_fixes -k degenerate` → ✗ exit 1 · run.py: no test matches test_fixes with -k degenerate [ran] [tree d737165db7d1] [world c30dcdb9a4] (2026-11-11T05:39:17Z)
- (ac 2) `python3 plugin/tests/run.py test_fixes test_session_fixes` → exit 0 · Ran 0 tests in 4.1s (0 jobs, 16 at a time; slowest: ; cpu 3.1 s); 25 more green in the cache / OK [ran] [tree d737165db7d1] [world c30dcdb9a4] (2026-11-11T05:39:23Z)
- (ac 1) `python3 plugin/tests/run.py test_fixes -k degenerate` → ✗ exit 1 · run.py: no test matches test_fixes with -k degenerate [ran] [tree dc8a10457283] [world c30dcdb9a4] (2026-11-11T10:06:07Z)
- (ac 2) `python3 plugin/tests/run.py test_fixes test_session_fixes` → exit 0 · Ran 0 tests in 3.0s (0 jobs, 16 at a time; slowest: ; cpu 2.6 s); 25 more green in the cache / OK [ran] [tree dc8a10457283] [world c30dcdb9a4] (2026-11-11T10:06:11Z)
- (ac 1) `python3 plugin/tests/run.py test_fixes -k degenerate` → ✗ exit 1 · (no output) [ran] [tree bfcbf97d52c1] [world c30dcdb9a4] (2026-11-11T10:31:59Z)
- (audit intent) `read the local model's 52-line diff: recall.failure_signature returns None when nothing but digits and spaces is left, fixes.read skips a stored record whose sig has no letter, one test pins both` → pass: both criteria green in the lane (test_fixes -k degenerate; test_fixes test_session_fixes) [tree bfcbf97d52c1] (2026-11-11T11:18:06Z)
- (audit edge) `every caller of failure_signature already treats a missing signature as 'nothing to record' (fixes.on_failure, recall.note_failure, the recurring-failure filer, others; fixes.cmd and eco fall back to the plain text)` → pass [tree bfcbf97d52c1] (2026-11-11T11:18:06Z)
- (audit maintainer) `three small edits in two modules and one test, each marked with the task id` → pass [tree bfcbf97d52c1] (2026-11-11T11:19:23Z)
- (audit edge) `the train's gate dropped the first tip: on the merged tree test_recall.Tally was red (the fix returned None where the contract is the empty string); corrected in the lane (93158ebb9) and the trial merge re-run` → test_fixes, test_recall and test_eco green on the trial merge of 93158ebb9 into the build head; every caller of failure_signature tests the result for truth [tree 831f5dd38ee2] (2026-11-11T12:14:56Z)
- (ac 1) `python3 plugin/tests/run.py test_fixes -k degenerate` → exit 0 · Ran 1 tests in 1.0s (1 jobs, 16 at a time; slowest: KnownFixes 0s; cpu 0.7 s) / OK [ran] [tree 8c0f00c6de6d] [world c30dcdb9a4] (2026-11-11T15:49:46Z)
- (ac 2) `python3 plugin/tests/run.py test_fixes test_session_fixes` → exit 0 · Ran 0 tests in 3.4s (0 jobs, 16 at a time; slowest: ; cpu 2.9 s); 26 more green in the cache / OK [ran] [tree 8c0f00c6de6d] [world c30dcdb9a4] (2026-11-11T15:49:46Z)
- (step 1) `python3 plugin/tests/run.py test_fixes -k degenerate` → exit 0 · Ran 1 tests in 1.0s (1 jobs, 16 at a time; slowest: KnownFixes 0s; cpu 0.7 s) / OK [ran] [tree 8c0f00c6de6d] [world c30dcdb9a4] (2026-11-11T15:49:46Z)
- (step 2) `python3 plugin/tests/run.py test_fixes -k degenerate` → exit 0 · Ran 1 tests in 1.0s (1 jobs, 16 at a time; slowest: KnownFixes 0s; cpu 0.7 s) / OK [ran] [tree 8c0f00c6de6d] [world c30dcdb9a4] (2026-11-11T15:49:46Z)
- (step 3) `python3 plugin/tests/run.py test_fixes -k degenerate` → exit 0 · Ran 1 tests in 1.0s (1 jobs, 16 at a time; slowest: KnownFixes 0s; cpu 0.7 s) / OK [ran] [tree 8c0f00c6de6d] [world c30dcdb9a4] (2026-11-11T15:49:46Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 93158ebb9)` → as recorded before the merge, after lane tip 93158ebb9 [tree 8c0f00c6de6d] (2026-11-11T15:49:46Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 93158ebb9)` → as recorded before the merge, after lane tip 93158ebb9 [tree 8c0f00c6de6d] (2026-11-11T15:49:46Z)
## Log
- 2026-11-11T04:53:34Z created
- 2026-11-11T05:03:05Z planned: it has criteria and steps
- 2026-11-11T05:29:06Z lane: ~/.claude/foreman.lanes/T-4141 on foreman/T-4141
- 2026-11-11T05:39:11Z focused
- 2026-11-11T05:39:11Z predicted from its closes: 14 min, 1 attempt(s)
- 2026-11-11T07:33:43Z lane removed: ~/.claude/foreman.lanes/T-4141
- 2026-11-11T07:33:44Z lane: ~/.claude/foreman.lanes/T-4141 on foreman/T-4141
- 2026-11-11T07:34:45Z focused
- 2026-11-11T08:22:39Z lane removed: ~/.claude/foreman.lanes/T-4141
- 2026-11-11T08:28:21Z lane: ~/.claude/foreman.lanes/T-4141 on foreman/T-4141
- 2026-11-11T08:28:22Z focused
- 2026-11-11T10:05:52Z lane removed: ~/.claude/foreman.lanes/T-4141
- 2026-11-11T10:05:54Z lane: ~/.claude/foreman.lanes/T-4141 on foreman/T-4141
- 2026-11-11T10:06:02Z focused
- 2026-11-11T11:59:33Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py on 280 affected test module(s), failing test_recall.Tally; blamed: bisection, 2 probe(s) of only test_recall.Tally
      File "/tmp/sampo-train-adjare8m/plugin/tests/test_recall.py", line 172, in test_doctors_tally_is_never_its_signature
        self.assertEqual(recall.failure_signature("\nfm doctor: FAILED (0 pass, 0 warn, 3 fail)"), "")
        ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: None != ''
    
    ----------------------------------------------------------------------
    Ran 2 tests in 0.032s
    
    FAILED (failures=2)
    
      failed class: test_recall.Tally
    
    Ran 4822 tests in 410.4s (1128 jobs, 16 at a time; slowest: Rendered 94s, Ship 50s, Long 46s; cpu 2907.2 s; waited 290 s for a slot); 2164 more green in the cache
    
    FAILED (1 classes: test_recall.Tally)
- 2026-11-11T13:39:18Z land: parked: its merge turns the gates red: python3 plugin/tests/run.py on 280 affected test module(s), failing test_recall.Tally; blamed: bisection, 2 probe(s) of only test_recall.Tally
      File "/tmp/sampo-train-adjare8m/plugin/tests/test_recall.py", line 172, in test_doctors_tally_is_never_its_signature
  …
- 2026-11-11T14:24:04Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py on 293 affected test module(s), failing test_lane_stall.LaneStall; blamed: bisection, 2 probe(s) of only test_lane_stall.LaneStall
        ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: {'T-0001': 0.017005725701649984} != {}
    - {'T-0001': 0.017005725701649984}
    + {} : cached: the 60 s old answer stands
    
    ----------------------------------------------------------------------
    Ran 5 tests in 14.182s
    
    FAILED (failures=1)
    
      failed class: test_lane_stall.LaneStall
    
    Ran 7026 tests in 408.3s (1718 jobs, 16 at a time; slowest: Rendered 74s, JudgmentKinds 69s, Ship 46s; cpu 3595.0 s; waited 1026 s for a slot); 60 more green in the cache
    
    FAILED (1 classes: test_lane_stall.LaneStall)
- 2026-11-11T15:49:06Z merged foreman/T-4141 in merge train
- 2026-11-11T15:50:00Z done
- 2026-11-11T15:50:05Z committed ed62233b4 (1 file)
- 2026-11-11T15:50:08Z lane removed: ~/.claude/foreman.lanes/T-4141
- 2026-11-11T16:05:31Z verified: the full suite is green on 60c077fb3, which contains f79dc2a17
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4155 [FIX M, planned, 8 steps] FIX: sampo check and the docs gates misfire in other projects: an unrelated project gate on every check, deleted tests …
- T-4154 [FIX M, planned, 9 steps] FIX: guard false positives from the JARVIS logs: data piped to python, words in text read as commands, visible variable…
- T-4138 [FIX M, active, 4 steps] FIX: the guard's file-write detector reads interpreter code fragments and unresolved…
- decision 2026-10-30: [cites: the user's steer 2026-10-30 (seventh): STANDING INTENT] [check: pending T-2191] The user's standing intent (on top of every earlier steer, u…
## Close fields
CHANGELOG: A failure whose text normalizes to digits only no longer gets the signature '0', and a stored fix keyed by digits is never matched (T-4141; built by the local 27B model through sampo code).
TITLE: A digits-only failure signature is never stored or matched (T-4141)
LESSON: A normalizer that replaces every number needs a floor: what is left must still name something.
NUMBERS: none: a correctness fix; the 16 rows and 6 entries keyed 0 stop matching.
DOCS: none: internal behaviour of recall.failure_signature and fixes.read.
## Why not caught
No test fed failure_signature a line that is only numbers, so the normalizer's output '0' was never seen as a key. The local model's first fix then returned None where test_recall.Tally pins the empty text: its own two criteria passed and the neighbours' tests were not run before the accept (now a step: the trial merge runs the touched module's own suites, T-4257).
## Measurements
none: a correctness fix; the 16 rows and 6 entries keyed 0 stop matching.
## Lessons
- A normalizer that replaces every number needs a floor: what is left must still name something.
## Files touched
- plugin/lib/sampo/fixes.py
- plugin/lib/sampo/recall.py
- plugin/tests/test_fixes.py
