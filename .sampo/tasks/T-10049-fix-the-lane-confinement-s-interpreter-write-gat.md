---
id: T-10049
type: FIX
tier: M
status: active
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-12-02T13:52:09Z
updated: 2026-12-03T19:18:09Z
asked: derived
builder: 2026-12-03T18:29:10Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|4374|1448734
lane: ~/.claude/foreman/.claude/worktrees/wf_9d2a4fda-4f5-74
lane_branch: worktree-wf_9d2a4fda-4f5-74
base: edfdf46c8314fb0fd09d10b4fb57d0263822e213
base_tree: e7c9c1531afd618580bcf1a82cb45749b7ac1752
predict_minutes: 57
predict_attempts: 1
plan0_at: 2026-12-03T18:44:31Z
plan0_scope: []
base_note: Calibration: this plan states Choice 65% where FIX M closes (506) held on the first finish 91% of the time: 26 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
lane_started: 2026-12-03T18:44:53Z
---
# FIX: The lane confinement's interpreter-write gate in fmguard.py misses computed and…
## Raw request
> FIX: The lane confinement's interpreter-write gate in fmguard.py misses computed and env-built write targets: open(os.path.join(os.getenv('HOM'+'E'),'.cache/claude-ops/x'),'w') (no HOME text), open() nested deeper than three paren levels, perl open(F,">$ENV{HOME}/...") through _OUT_PREFIXED, zipfile.ZipFile(...) under the [^)]* flaw. Fail closed: a confined interpreter write whose target the guard can't prove inside the lane is refused.
## Interpretation
Reading 1 (chosen): in a session confined to its lane (ctx.confine set), an interpreter-code write whose target the guard cannot prove lies inside the lane is refused with the confine category. The four named misses are the proof cases: (a) python open(os.path.join(os.getenv('HOM'+'E'), '.cache/claude-ops/x'), 'w') where no 'HOME' text exists and the target is env-built, (b) open() nested more than three paren levels so the [^)]* in _WRITE_API and _CONFINED_WRITE_API stops at the first ')' and the text gate sees no write, (c) perl open(F, ">$ENV{HOME}/...") whose target is not a quoted literal so _OUT_PREFIXED and _out_prefixed_paths never see it, (d) zipfile.ZipFile(...) and FileIO whose argument holds a call so the [^)]* flaw hides the write mode. Reading 2 (ruled out): refuse every interpreter write in a confined session, even a literal in-lane one, because the T-6166 tests pin in-lane writes and read-only scripts naming outside paths as passing, and builders need in-lane scripts. Also ruled out: touching unconfined verdicts, which must not move.
## Assumptions (confidence)
## Acceptance criteria
- [ ] the four named escapes (env-built os.path.join(os.getenv('HOM'+'E'), ...) open for write, open() nested deeper than three parens, perl open(F, ">$ENV{HOME}/..."), zipfile.ZipFile(<call>, 'w')) and a computed ruby/node write target are refused with the confine category from a confined lane session, python -c and heredoc forms; in-lane literal writes, lane-rooted joins and read-only scripts pass; an unconfined session's verdicts do not move — verify with `python3 plugin/tests/run.py test_guard_confine_computed`
- [ ] the T-6166 confine corpus and the whole guard suite stay green — verify with `python3 plugin/tests/run.py test_guard -k InterpreterConfine`
## Non-goals
## Approach (options → choice → why)
1) A depth-aware scan plus a fail-closed gate for confined sessions only: replace the [^)]* spans with a balanced-paren argument finder, and refuse a write call whose target is not a literal, a lane-rooted join or a name bound to one; likely outcome: all four named misses refused, in-lane literal writes and read-only scripts still pass. 2) Use what exists: run _computed_path_write (today gated on ctx.unbriefed) and _py_system_targets (which marks unknown parts) also when ctx.confine is set; likely outcome: covers the env-built python target and part of the nesting miss, but not perl or ZipFile with a call argument, because those never reach it. 3) Do less: only raise the regex nesting depth; fails if the env-built target and the perl $ENV target stay open, which are the reported escapes. 4) Refuse any confined interpreter script that uses a write API with any non-literal; fails if in-lane builder scripts with lane-rooted joins start being refused, which the T-6166 in-lane tests pin as passing. Choice 1 (65%): the scoped fail-closed gate reusing the target resolver where it exists; it closes all four classes without moving unconfined verdicts, and option 2 is its first step.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py, plugin/lib/sampo/lanepilot.py, docs/map/ops-1.md, plugin/tests/test_lanes.py; past FIXes T-6677, T-6698, T-6896, T-8282.
## Execution prompt
## Steps
1. [x] test-first: new plugin/tests/test_guard_confine_computed.py with a class built like test_guard.InterpreterConfine: red cases for the four named escapes plus ruby/node computed targets, deeper nesting (5+ levels), green controls (in-lane literal, lane-rooted join, read-only script naming outside paths, unconfined session verdict unchanged)
2. [x] fmguard.py: a paren-balanced argument scan replacing the [^)]* spans in _WRITE_API, _CONFINED_WRITE_API and _OPEN spans for confined sessions only, and a fail-closed confine finding when a write call's target is not provably inside the lane (env/getenv/ENV reads, computed parts, perl open with an interpolated target)
3. [x] run python3 plugin/tests/run.py test_guard -k InterpreterConfine and the guard classes touching the interpreter scan (test_guard, test_guard_interp_leftovers, test_guard_evasions); add the new cases to the guard's case corpus and a map line in the docs; sampo check
## Resume here
<!-- auto -->
- 2026-12-03T19:17:00Z step 1/3: test-first: new plugin/tests/test_guard_confine_computed.py with a class built like test_guard.InterpreterConfine: red cases for the four named escapes plus ruby/node computed targets, deeper nesting (5+ levels), green controls (in-lane literal, lane-rooted join, read-only script naming outside paths, unconfined session verdict unchanged)
- git: worktree-wf_9d2a4fda-4f5-74; 2 uncommitted: plugin/lib/fmguard.py, plugin/tests/test_guard_confine_computed.py
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_guard_confine_computed` → ✗ exit 1 · run.py: no test matches test_guard_confine_computed [ran] [world c30dcdb9a4] (2026-12-03T18:28:58Z)
- (ac 1) `nice -n 15 python3 plugin/tests/run.py test_guard_confine_computed 2>&1 | tail -60` → ✗ exit 1 · Ran 14 tests in 26.8s (1 jobs, 16 at a time; slowest: ConfineComputed 1s; cpu 6.4 s; waited 16 s of 27 s wall for a slot (58%), 16 s summed over jobs) / FAILED (1 classes: test_guard_confine_computed.ConfineComputed) [ran] [tree e01ca7f48458] [world c30dcdb9a4] (2026-12-03T18:48:29Z)
- (ac 1) `nice -n 15 python3 plugin/tests/run.py test_guard_confine_computed 2>&1 | head -120` → exit 0 · Ran 14 tests in 5.4s (1 jobs, 16 at a time; slowest: ConfineComputed 1s; cpu 3.9 s) / OK [ran] [tree 32db26acd05e] [world c30dcdb9a4] (2026-12-03T18:56:53Z)
- (step 2) `nice -n 15 python3 plugin/tests/run.py test_guard_confine_computed 2>&1 | head -120` → exit 0 · Ran 14 tests in 5.4s (1 jobs, 16 at a time; slowest: ConfineComputed 1s; cpu 3.9 s) / OK [ran] [tree 32db26acd05e] [world c30dcdb9a4] (2026-12-03T18:56:53Z)
- (ac 1) `nice -n 15 python3 plugin/tests/run.py test_guard test_guard_interp_leftovers test_guard_evasions test_guard_confine_computed` → exit 0 · run.py: waiting for a CPU slot, 5 s / run.py: got a CPU slot after 46 s [ran] [tree 32db26acd05e] [world c30dcdb9a4] (2026-12-03T19:06:57Z)
- (step 3) `nice -n 15 python3 plugin/tests/run.py test_guard test_guard_interp_leftovers test_guard_evasions test_guard_confine_computed` → exit 0 · run.py: waiting for a CPU slot, 5 s / run.py: got a CPU slot after 46 s [ran] [tree 32db26acd05e] [world c30dcdb9a4] (2026-12-03T19:06:57Z)
- (ac 1) `nice -n 15 python3 plugin/tests/run.py test_guard_confine_computed` → exit 0 · Ran 14 tests in 4.3s (1 jobs, 16 at a time; slowest: ConfineComputed 1s; cpu 3.6 s) / OK [ran] [tree 32db26acd05e] [world c30dcdb9a4] (2026-12-03T19:18:05Z)
- (step 1) `nice -n 15 python3 plugin/tests/run.py test_guard_confine_computed` → exit 0 · Ran 14 tests in 4.3s (1 jobs, 16 at a time; slowest: ConfineComputed 1s; cpu 3.6 s) / OK [ran] [tree 32db26acd05e] [world c30dcdb9a4] (2026-12-03T19:18:05Z)
- (ac 2) `nice -n 15 python3 plugin/tests/run.py test_guard -k InterpreterConfine` → exit 0 · Ran 14 tests in 3.0s (1 jobs, 16 at a time; slowest: InterpreterConfine 1s; cpu 2.3 s) / OK [ran] [tree 32db26acd05e] [world c30dcdb9a4] (2026-12-03T19:18:09Z)
## Log
- 2026-12-02T13:52:09Z created
- 2026-12-03T18:29:10Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-10049.builder.md
- 2026-12-03T18:44:31Z focused
- 2026-12-03T18:44:31Z predicted from its closes: 57 min, 1 attempt(s)
- 2026-12-03T18:44:47Z focused
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6625 [SECURITY M, active, 2 steps] Batch: Guard: _proved_writes trusts exec(open(…; Guard follow-ups from T-4736's review: … — lesson: a check keyed on exec-call nodes…
- T-6668 [FIX L, blocked, 8 steps] Batch: The guard refuses scratch .py drafts th…; Builders hit Claude Code's worktree iso…; A heredoc write of a scratch… — lesson: a new…
- T-6675 [FIX M, active, 9 steps] Batch: The Ward resolves a relative path writt…; Ward: a builder in another project's la…; FIX: the coordinator can't m…
- decision 2026-12-02: A write-mode string on the same line as an open() reading a sibling path is not refined (over-refusal accepted)
