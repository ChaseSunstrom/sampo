---
id: T-3423
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-06T10:23:39Z
updated: 2026-11-09T17:37:21Z
base: fc2569741b6e31acb29c818a3b7deac62f63677f
base_tree: e6664845a42c0b90472837338cce1f557f210536
predict_minutes: 2
predict_attempts: 1
plan0_at: 2026-11-06T10:24:36Z
plan0_scope: []
builder_returned: 2026-11-06T10:43:12Z
inferred_deps: [T-3419]
inferred_why: T-3419: named in its request
lane_stop: merged 2026-11-08T23:06:48Z
lane_verified: 3ea1d1592969744e5f531229af6e950eef3b2ed4
verified: strong
---
# hooks.log_error appends to state/logs/hooks.log with no size cap or rotation (repeated…
## Raw request
> FIX: hooks.log_error appends to state/logs/hooks.log with no size cap or rotation (repeated per-read notices such as T-3419's grow it); rotate at a size cap (keep one .1) and collapse an identical event+text written within a minute into a count
## Interpretation
Rotate hooks.log at 1 MB; skip identical event+text within 60 s
## Assumptions (confidence)
## Acceptance criteria
- [x] log_error rotates past the cap and collapses identical lines within 60 s — verify with `python3 plugin/tests/run.py test_hooks.LogError`
## Non-goals
## Approach (options → choice → why)
One stat per call; sidecar hooks.log.last; doctor reads .1
## Risks and rollback
## Execution prompt
## Steps
1. [x] test then implement log_error rotation and dedup
## Resume here
## Docs impact
none: the diff changed hooks.py, doctor.py, tidy.py and tests; no docs file.
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_hooks.LogErrorCap` → exit 0 · Ran 1 tests in 11.9s (1 jobs, 16 at a time; slowest: LogErrorCap 0s) / OK [ran] [tree efe2d7fb9757] [world 2f1906870a] (2026-11-06T10:27:15Z)
- (step 1) `python3 plugin/tests/run.py test_hooks.LogErrorCap` → exit 0 · Ran 1 tests in 145.9s (1 jobs, 16 at a time; slowest: LogErrorCap 0s) / OK [ran] [tree efe2d7fb9757] [world 2f1906870a] (2026-11-06T10:27:19Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_compact test_core test_doctor test_hooks test_left_out test_models test_rename_scan && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → exit 0 · 0 fail / Ran 174 tests across 6 files. [21.06s] [ran] [tree efe2d7fb9757] [world 2f1906870a] (2026-11-06T10:30:32Z)
- (step 1) `python3 plugin/tests/run.py test_hooks.LogErrorCap` → exit 0 · Ran 2 tests in 0.5s (1 jobs, 16 at a time; slowest: LogErrorCap 0s) / OK [ran] [tree 52c9de19e593] [world 2f1906870a] (2026-11-06T10:43:06Z)
- (audit self) `main-thread review of merge 3ea1d1592 (hooks.log_error, doctor.recent_hook_errors, tidy note, test_hooks)` → no findings: one stat per error, rotation by atomic rename at 1 MB, identical lines collapsed for 60 s through a sidecar whose read errors fall through to logging; doctor reads both halves [tree d35440978ebc] (2026-11-08T23:07:10Z)
- `python3 plugin/tests/run.py test_hooks` → ✗ exit 1 · Ran 314 tests in 148.4s (175 jobs, 16 at a time; slowest: Approvals 11s, NoTaskGateMulti 10s, PluginPins 9s; cpu 143.0 s) / FAILED (7 classes: test_hooks.ModelSwitchBack, test_hooks.PostToolUse, test_ (start tree + this task's tests) [ran] [tree a98fd7c0765a] [world 3c28630d6b] (2026-11-09T09:46:16Z)
- `python3 plugin/tests/run.py test_hooks` → exit 0 · Ran 297 tests in 74.9s (194 jobs, 16 at a time; slowest: PreToolUse 19s, NoTaskGateMulti.test_at_stop_the_requests_with_evidence_close_when_every_python_start_takes_0_4_s 10s, NoTaskGateQueue 5s; cpu [ran] [tree a98fd7c0765a] [world 3c28630d6b] (2026-11-09T09:46:16Z)
- (audit adversary) `read its merged diff: sha1 is the hooks.log dedupe digest of a redacted log line (hooks.log.last, '<epoch> <digest>'), never a credential or integrity check; a forged .last can only suppress one identical line for 60 s in the user's own state dir; rotation renames atomically` → held: no security use of sha1, nothing an attacker gains [tree a3e2d8e005f2] (2026-11-09T10:23:31Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks.LogError` → exit 0 · Ran 0 tests in 1.1s (0 jobs, 16 at a time; slowest: ; cpu 1.0 s); 2 more green in the cache / OK [ran] [tree 715d5362409a] [world 3c28630d6b] (2026-11-09T17:34:45Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7ed776cc2)` → as recorded before the merge, after lane tip 7ed776cc2 [tree 715d5362409a] (2026-11-09T17:34:45Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7ed776cc2)` → as recorded before the merge, after lane tip 7ed776cc2 [tree 715d5362409a] (2026-11-09T17:34:45Z)
## Log
- 2026-11-06T10:23:39Z created
- 2026-11-06T10:24:01Z set tier=S
- 2026-11-06T10:24:34Z planned: it has criteria and steps
- 2026-11-06T10:24:35Z focused
- 2026-11-06T10:24:36Z predicted from its closes: 2 min, 1 attempt(s)
- 2026-11-07T14:07:43Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py, failing test_breaker.Breaker, test_builder_mark.BuilderMark, test_drill.Drill, test_drill.StateErrors, test_foresight.Foresight, test_guard.CredentialReadHook, test_hooks.LogErrorCap, test_hooks.PreCompact, 6 left out; blamed: it changed plugin/tests/test_hooks.py, the failing test
    ERROR: test_rotates_past_the_cap_and_collapses_repeats (test_hooks.LogErrorCap.test_rotates_past_the_cap_and_collapses_repeats)
    ----------------------------------------------------------------------
    Traceback (most recent call last):
      File "/tmp/sampo-train-2w9tyfhp/plugin/tests/test_hooks.py", line 85, in test_rotates_past_the_cap_and_collapses_repeats
        hooks.log_error("Ev", "same")
        ~~~~~~~~~~~~~~~^^^^^^^^^^^^^^
      File "/tmp/sampo-train-2w9tyfhp/plugin/lib/sampo/hooks.py", line 235, in log_error
        now, digest = time.time(), hashlib.sha1(line.encode()).hexdigest()
                                   ^^^^^^^
    NameError: name 'hashlib' is not defined. Did you forget to import 'hashlib'?
    
    ----------------------------------------------------------------------
    Ran 2 tests in 0.045s
    
    FAILED (errors=2)
- 2026-11-08T23:06:48Z merged worktree-agent-af80c8128c6ebd118 in merge train
- 2026-11-08T23:09:50Z verified: the full suite is green on 3ea1d1592, which contains 3ea1d1592
- 2026-11-08T23:51:41Z land: close refused: T-3423 not finished, nothing ran:; no red→green proof: sampo task prove T-3423 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-3423 --run "<test cmd>", both times), or say why there is none (sampo task set T-3423 --section "Regression test" --text "none: <why>"); audit missing: adversary … @ 85293e13a7a1 7ed776cc2
- 2026-11-09T09:12:11Z land: close refused: T-3423 not finished, nothing ran:; no red→green proof: sampo task prove T-3423 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-3423 --run "<test cmd>", both times), or say why there is none (sampo task set T-3423 --section "Regression test" --text "none: <why>"); audit missing: adversary … @ 85293e13a7a1 7ed776cc2
- 2026-11-09T09:54:51Z land: close refused: T-3423 not finished, nothing ran:; audit missing: adversary (security-sensitive: sha1(); record it in this close: --lens "adversary: <what you tried and what held>"; its lane is kept @ 6e38fbd36788 7ed776cc2
- 2026-11-09T15:41:29Z land: close refused: T-3423: the newest full sampo check on this tree failed (fm doctor): fix it and run sampo check again before closing; its lane is kept @ 26caacd63efd 7ed776cc2
- 2026-11-09T17:37:13Z done
- 2026-11-09T17:37:16Z committed 54527c12b (1 file)
- 2026-11-09T17:37:21Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-af80c8128c6ebd118 (branch foreman/T-3423 kept: not merged)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- research T-1606-review: Verdict: changes needed.** The core works, but the note's "logs keep it redacted" claim is false on one path, and the report-and-file flow puts t…
- T-2865 [FEATURE L, done, 5 steps] Moons at scale: grow the Moons catalogue to 10,000 candidate moons about what Sampo can do for its user, by grid, through a cheap-first…
- research T-3014-review: Verdict:** approve with nits. The code is sound. The tests for the two acceptance criteria that matter most don't cover the real call path. [stal…
- decision 2026-11-02: [check: python3 plugin/tests/run.py test_loop] A command a drive line names may be called again: a repeat within minutes must not advance state.
## Close fields
CHANGELOG: The hook error log now rotates at 1 MB and collapses identical lines within 60 seconds, so a repeating error can no longer grow hooks.log without limit; doctor also reads the rotated file. (T-3423)
TITLE: hooks.log rotates and collapses repeats (T-3423)
DOCS: none: the diff changed hooks.py, doctor.py, tidy.py and tests; no docs file.
## Files touched
- plugin/tests/test_hooks.py
- plugin/lib/sampo/hooks.py
- plugin/lib/sampo/doctor.py
- plugin/lib/sampo/tidy.py
