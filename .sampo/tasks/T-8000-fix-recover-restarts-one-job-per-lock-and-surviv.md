---
id: T-8000
type: FIX
tier: S
status: active
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-29T10:56:21Z
updated: 2026-12-03T07:20:37Z
asked: derived
base: 9357b03c286aa54a9662a14c50bd9c26378a7119
base_tree: 9f13433706ad939cba01b1c456497787552745ce
predict_minutes: 18
predict_attempts: 1
plan0_at: 2026-11-29T10:56:26Z
plan0_scope: []
run_kept: ~/.claude/foreman.lanes/T-7793
resume_why: its builder stopped with nothing running in its lane for 1.4 h and never returned; its uncommitted work, if any, is still in the lane: read `git status` and continue from it
recoveries: [run_unfinished@2026-11-29T11:43:04Z]
pilot_for: tip:a053bd56981a1726568b48ba1c85a73953de9aef
review_tree: 773a88f8c43f
pilot_tip: a053bd56981a1726568b48ba1c85a73953de9aef
pilot_inputs: 6de7b50e25894b0cda33bea45b95e1ec39151df239e3b5570c9d162fbd150ae7
pilot_code: f763ae50c11c
pilot_ok: [adversary:a053bd56981a1726568b48ba1c85a73953de9aef]
changes_asked: lane-pilot
changes_asked_at: 2026-11-29T14:45:35Z
changes_asked_tree: 773a88f8c43f
pilot_outcome: accepted
pilot_reason: 
deferred_to: T-8045
deferred_tree: 773a88f8c43f
reviewed_tip: 63bf998c617acf0f58c14d696e05616fc346a69e
ptier: risky
ptier_why: sensitive: plugin/lib/fmguard.py, plugin/lib/sampo/setup.py, plugin/tests/fixtures/guard_fuzz_escapes.txt, 2 left out; hook, guard, schema or migration path: plugin/lib/fmguard.py, plugin/tests/test_guard.py, plugin/tests/test_guard_diff.py, 2 left out
accepted_tip: 63bf998c617acf0f58c14d696e05616fc346a69e
accepted_at: 1795963632.7
pilot_done_for: tip:a053bd56981a1726568b48ba1c85a73953de9aef
pilot_done_tip: a053bd56981a1726568b48ba1c85a73953de9aef
pilot_done_at: 2026-11-29T14:46:50Z
lane_stop: merged 2026-11-29T15:42:57Z
hand_close: 2026-12-03T07:20:37Z
---
# FIX: recover restarts one job per lock and survives an out-of-range pid (review of T-7793)
## Raw request
> FIX: recover restarts one job per lock and survives an out-of-range pid (review of T-7793)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] one restart per lock group, the newest: test_recover.py test_recover_restarts_one_run_per_project_the_newest_and_drops_the_rest passes — verify with `python3 -m unittest test_recover`
- [ ] an out-of-range pid in running/ does not raise from journal(): test_recover.py overflow test passes — verify with `python3 -m unittest test_recover`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] group the lock key by LOCK_GROUP value, catch OverflowError in _alive, add the overflow test  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 062492699b74] (2026-11-29T14:45:06Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree 773a88f8c43f] (2026-11-29T14:45:36Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 773a88f8c43f] (2026-11-29T14:46:36Z)
- (audit adversary) `fm audit run (findings deferred to T-8045)` → ok [tree 773a88f8c43f] (2026-11-29T14:46:37Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 773a88f8c43f] (2026-11-29T14:47:07Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 773a88f8c43f] (2026-11-29T14:47:08Z)
## Log
- 2026-11-29T10:56:21Z created
- 2026-11-29T10:56:26Z focused
- 2026-11-29T10:56:26Z predicted from its closes: 18 min, 1 attempt(s)
- 2026-11-29T10:56:34Z focused
- 2026-11-29T14:46:43Z speed note: 1 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/serve.py: return subprocess.CompletedProcess(["systemctl", "--user", *args], 127, "", str… (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
- 2026-11-29T14:47:10Z speed note: 1 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/serve.py: return subprocess.CompletedProcess(["systemctl", "--user", *args], 127, "", str… (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
- 2026-11-29T15:42:57Z merged foreman/T-7793 in merge train
- 2026-12-03T07:20:37Z lane removed: ~/.claude/foreman.lanes/T-7793
- 2026-12-03T07:20:37Z left for a hand close T-8000: its merge is on trunk; its lane is removed
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-7999 [FIX S, active, 1 steps] FIX: recover restarts one job per lock and survives an out-of-range pid (review of T-7793)
- T-7061 [FEATURE S, done, 3 steps] Sentinel service and remedies: sampo sentinel --service on|off|status installs an enabled user unit (Restart=always, survives reboot) r…
- T-3926 [FEATURE M, done, 4 steps] sampo safe: one command puts everything in a safe state before a machine restart, and the next session picks it all back up — lesson: A…
- decision 2026-11-27: T-7060 deferred LOWs: journal read keeps its newest 2000 lines per poll; a FIFO source; pid reuse in --land-pid; the runner restart stays in T-7061 …
- similar finished tasks took 3–4 steps
