---
id: T-7478
type: FIX
tier: S
status: planned
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-27T21:17:30Z
updated: 2026-12-03T15:04:34Z
asked: derived
lane_branch: foreman/T-6626
base: db76a3293fb618dd81963c5a805061a5c12028af
base_tree: ebbfdf470e97a315289bd4c7e305047818523a7b
predict_minutes: 12
predict_attempts: 1
plan0_at: 2026-11-27T21:17:34Z
plan0_scope: []
review_tree: 5913957e8fd5
pilot_for: tip:ff9d37efca4abfb32991bff257cba33f95d60c2e
pilot_outcome: exception
pilot_reason: changes needed: intent, adversary, edge, operator, maintainer after 1 fix round (tip moved during review (lane was at 1796fb5134d7, now 1796fb5134d7); nothing accepted, rerun the pilot); marked changes_asked, not accepted: sampo next names the relay
pilot_done_for: tip:ff9d37efca4abfb32991bff257cba33f95d60c2e
pilot_done_tip: ff9d37efca4abfb32991bff257cba33f95d60c2e
pilot_done_at: 2026-11-27T21:52:51Z
pilot_exc_tip: ff9d37efca4abfb32991bff257cba33f95d60c2e
pilot_exc_tries: 1
pilot_tip: 1796fb5134d72d9f559db94cc31eff40e7f0b36d
pilot_code: 7965867329f5
pilot_ok: []
changes_asked: adc4d30693b2a6220
changes_asked_at: 2026-11-30T16:59:56Z
changes_asked_tree: df24ae7135cc
run_kept: ~/.claude/foreman.lanes/T-6626
builder_model: sonnet
inferred_deps: [T-6626]
inferred_why: T-6626: named in its request
resume_why: its builder stopped with nothing running in its lane for 31.0 h and never returned (its andon: # ANDON: T-6168 fix round 1: one edit blocked by a lease); its uncommitted work, if any, is still in the lane: read `git status` and continue from it
parked_tip: 1796fb5134d72d9f559db94cc31eff40e7f0b36d
parked_for: T-9763
---
# Address lane review findings for T-6626: guard from-import reads, focused computed-path writes, doctor jail probe, card guard on read cards
## Raw request
> Address lane review findings for T-6626: guard from-import reads, focused computed-path writes, doctor jail probe, card guard on read cards
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] from-import reads pass and a built path is refused under focus — verify with `python3 plugin/tests/run.py -k test_guard`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] fix the guard, doctor and callcards findings with tests
## Resume here
<!-- auto -->
- 2026-11-30T17:24:24Z steps 1/1 done
- git: foreman/T-6626; 5 uncommitted: CHANGELOG.md, plugin/lib/fmguard.py, plugin/lib/sampo/callcards.py, plugin/tests/test_callcards.py, plugin/tests/test_guard.py
## Docs impact
## Verification evidence
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree ebbfdf470e97] (2026-11-27T21:26:35Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 6e582cdae1d0] (2026-11-27T21:34:50Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 6e582cdae1d0] (2026-11-27T21:34:51Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 6508885be326] (2026-11-27T21:47:42Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 6508885be326] (2026-11-27T21:47:42Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 6508885be326] (2026-11-27T21:52:49Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree a83fcca9cfe9] (2026-11-27T21:55:16Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 7510d8d1ed96] (2026-11-27T22:08:27Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree a7b92bec6776] (2026-11-27T22:15:42Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree a7b92bec6776] (2026-11-27T22:15:43Z)
- (step 1) `cd plugin/tests && python3 -m unittest test_guard.ReviewGuards test_guard.InterpreterReads test_guard.InterpreterConfine test_callcards` → exit 0 · Ran 223 tests in 69.563s / OK [ran] [tree 5913957e8fd5] [world c30dcdb9a4] (2026-11-30T17:20:58Z)
- (step 1) `cd plugin/tests && python3 -m unittest test_guard.ReviewGuards test_callcards` → ✗ exit 1 · Ran 194 tests in 74.001s / FAILED (failures=6, errors=2) (start tree + this task's tests) [ran] [tree 5913957e8fd5] [world c30dcdb9a4] (2026-11-30T17:22:33Z)
- (step 1) `cd plugin/tests && python3 -m unittest test_guard.ReviewGuards test_callcards` → exit 0 · Ran 194 tests in 65.489s / OK [ran] [tree 5913957e8fd5] [world c30dcdb9a4] (2026-11-30T17:22:33Z)
- (audit adversary) `fm-reviewer adversary pass, then each lead probed by hand against the lane and HEAD` → 4 leads: check_output+literal blocked system (no), computed-path join under home is today's elsewhere-in-home verdict (no); from glob import os and the __subclasses__/__globals__ chain passed (pre-existing at HEAD) -> fixed: _OBJECT_REACH/_NAME_REACH and os bound by any from-import are level 2; test_os_bound_from_another_module_or_the_object_graph_is_refused [tree 85048ca87d7d] (2026-11-30T17:26:47Z)
- (audit self) `re-read the diff: level 1/2 split, _FROM_MODULE_READS, planted-module from-import, callcards text unbound fix` → no open defects; read-only dunders (__class__.__name__, __name__=='__main__') still pass, pinned in the new test [tree 85048ca87d7d] (2026-11-30T17:26:49Z)
- (step 1) `cd plugin/tests && python3 -m unittest test_guard.ReviewGuards test_guard.InterpreterReads test_guard.InterpreterConfine test_callcards test_guard_overrefusal` → exit 0 · OK / <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-4132197-kvyn32bw/.runlock' mode='w' encoding='UTF-8'> [ran] [tree 85048ca87d7d] [world c30dcdb9a4] (2026-11-30T17:28:47Z)
- (step 1) `cd plugin/tests && python3 -m unittest test_guard.ReviewGuards` → ✗ exit 1 · Ran 8 tests in 1.018s / FAILED (failures=5, errors=1) (start tree + this task's tests) [ran] [tree 85048ca87d7d] [world c30dcdb9a4] (2026-11-30T17:29:03Z)
- (step 1) `cd plugin/tests && python3 -m unittest test_guard.ReviewGuards` → exit 0 · Ran 8 tests in 0.637s / OK [ran] [tree 85048ca87d7d] [world c30dcdb9a4] (2026-11-30T17:29:03Z)
- (ac 1) `python3 plugin/tests/run.py -k test_guard` → ✗ exit 1 · Ran 888 tests in 1381.5s (282 jobs, 16 at a time; slowest: GuardAgainstBash.test_every_form_that_runs_a_dangerous_call_is_blocked 41s, GuardAgainstBas … l_unblocked 31s, ScriptReadSpeed 27s; cpu 388.4 s; waited 1329 s of 1381 s wall for a slot (96%), 16610 s summed over jobs; left free slots to others: a priority run 76 s of 1381 s wall) / FAILED (11 classes: test_guard_cases.AllowCorpus.test_every_everyday_command_passes, test_guard.PluginChanges, test_guard.NativeBuild, test_guard_writer_index.Reach, test_guard_cases.AllowCorpus.test_an_inherited_pythonpath_doesnt_change_the_replay, +6 more) [ran] [tree 85048ca87d7d] [world c30dcdb9a4] (2026-11-30T17:52:33Z)
- (ac 1) `python3 plugin/tests/run.py -k test_guard` → ✗ exit 124 · not run class: test_guard_state_key.ScriptVerdictKey / run.py: stopped at its deadline [ran] [world c30dcdb9a4] (2026-12-03T15:04:34Z)
## Log
- 2026-11-27T21:17:30Z created
- 2026-11-27T21:17:34Z focused
- 2026-11-27T21:17:34Z predicted from its closes: 12 min, 1 attempt(s)
- 2026-11-27T21:17:45Z focused
- 2026-11-27T21:52:51Z lane pilot: tip moved during review (lane was at 755d54b504a1, now 06fe247c161b); nothing accepted, rerun the pilot
- 2026-11-27T23:37:06Z blocked: Acceptance (python3 plugin/tests/run.py -k test_guard) still red: 13 classes after 4 runs. Fixed so far (uncommitted in fmguard.py/callcards.py/CHANGELOG.md): glob restored as pure, _is_pure_from restored, from-import of non-reader names from reach modules refused, literal-path brief rule narrowed, os read list extended (readlink/access/constants), callcards _fill OverflowError + _values_line + empty text prints nothing, CHANGELOG wording. Still failing: AllowCorpus every_everyday/pythonpath (in-lane literal README.md write now blocked as brief), LaneAutoFocus x3, Reach literal __import__/importlib, NativeBuild installer, PluginChanges evasions, InterpreterReads (getenv chain, os.open flags, io.open/os attrs, from-import writers), ReadCardGuard state file, InterpreterHardlinks os.symlink secret. No baseline run on the trunk (hooks refused it), so pre-existing vs new is unknown. test_doctor not run yet.
- 2026-11-30T04:00:34Z reopened: plugin/tests/run.py changed since it was blocked
- 2026-11-30T16:41:55Z focused
- 2026-11-30T16:54:53Z scope: guard (fmguard.py), callcards text form, test_guard, CHANGELOG line for the guard change — all review findings of T-6626
- 2026-12-02T00:29:09Z blocked: its builder stopped with nothing running in its lane for 31.0 h and never returned (its andon: # ANDON: T-6168 fix round 1: one edit blocked by a lease); its uncommitted work, if any, is still in the lane: read `git status` and continue from it (resumed 3 times by the queue runner, the last on sonnet: no more resumes)
- 2026-12-03T15:01:13Z lane removed: ~/.claude/foreman.lanes/T-6626 (branch foreman/T-6626 kept: not merged)
- 2026-12-03T15:01:15Z unblocked
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6626 [FIX M, done, 8 steps] Batch: Guard over-refusal: a fed python heredo…; The edit guard reads a comparison insid…; FIX: the guard calls a read-… — lesson: a proof …
- research T-6626-review: Verdict: changes needed (one MEDIUM test defect, one MEDIUM claim-vs-code gap).** Nothing was executed; all findings come from reading the lane a…
- T-5674 [FIX M, done, 0 steps] Card requests are redacted before they are filed: pick() writes the task text unredacted…
- decision 2026-11-27: CHANGELOG: narrow the guard claim (briefed from-import writer at a computed path judged by scope, not refused) rather than widen the refusal
- similar past tasks were M: consider --tier M
- similar finished tasks took 0–8 steps
