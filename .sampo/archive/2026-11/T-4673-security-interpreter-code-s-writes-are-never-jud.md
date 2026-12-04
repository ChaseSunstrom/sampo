---
id: T-4673
type: SECURITY
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-14T20:35:05Z
updated: 2026-11-15T10:09:37Z
builder_model: haiku
base: cf3319e7150b2b6d8c04b8ef8de6de2643bd4970
base_tree: 771026a2b0521fd11e43ba01d3daf24a0289fd5c
predict_minutes: 14
predict_attempts: 1
plan0_at: 2026-11-15T02:01:43Z
plan0_scope: []
group: hook guard refusals and interpreter code
builder_returned: 2026-11-15T04:36:07Z
lane_stop: merged 2026-11-15T10:05:00Z
lane_verified: 48b5d0aaba37c847d1dd77867a4d76e667bee2d1
verified: strong
unproven: [docs, meaning]
---
# SECURITY: interpreter code's writes are never judged as the system category at any path…
## Raw request
> SECURITY: interpreter code's writes are never judged as the system category at any path (python -c "open('/etc/x','w')" passes the guard; _GUARDED_BY_PATH omits system), and a tracked 'cd link/..' collapses lexically so a later relative write can land elsewhere than judged (noticed by T-4667's builder; prove each red first)
## Interpretation
Reading 1 (chosen): two gaps T-4667's builder noticed in plugin/lib/fmguard.py (read _judge, _walk, _GUARDED_BY_PATH, the interpreter-code scanner and the cd tracker; T-4667's commit 6feb805c8 sits on branch worktree-agent-a63c2ffa37b1c5904 and may not be on the trunk yet: build on the trunk as it is, and say in the report if the two would conflict). (1) Interpreter code's writes are never judged as the system category: python3 -c "open('/etc/x','w')" (and the perl, node and ruby forms the scanner already reads for other categories) passes the guard although a shell redirect to the same path is refused; the table that maps a written path to a category for interpreter code omits system. (2) A tracked 'cd link/..' collapses lexically: after 'cd <scratch link>/..' a relative write is judged against the lexical folder, not the one the shell is really in, so it can land in a guarded place judged as scratch. Wanted: interpreter writes are judged by the same path-to-category function shell writes use (every category, system included); the cd tracker resolves a climbing cd through the real path as T-4666 and T-4667 do for file tokens (only a cd with a '..' part pays). Each proved red first with fixtures in a temp folder; no test writes to a real system path (the classifier is called, nothing is executed). Reading 2 (ruled out): refuse all interpreter one-liners that open a file for writing; honest scratch scripts do it constantly. Reading 3 (ruled out): only document; the guard's promise is that the category does not depend on which tool writes.
## Assumptions (confidence)
## Acceptance criteria
- [x] interpreter code that writes a system path is judged as system in each language the scanner reads, and a relative write after a climbing cd through a link is judged by the real folder — verify with `python3 plugin/tests/run.py test_guard_evasions test_guard_hardening`
- [x] nothing released today is refused and the guard's timing holds — verify with `python3 plugin/tests/run.py test_guard_overrefusal test_guard_cpu`
## Non-goals
No new guard category and no change to how one is granted; commands without interpreter writes or a climbing cd pay nothing; the rules file is not touched.
## Approach (options → choice → why)
1) use what exists: classify_write and the interpreter scanner in fmguard.py, T-4666's _Climbed/_resolve real-path reading, tests test_guard_evasions.py and test_guard_overrefusal.py, the guard timing module. Measure: failing tests first (an interpreter write to a system path in python, perl, node and ruby forms is judged system; a relative write after a climbing cd through a temp symlink is judged by the real folder); then test_guard, test_guard_evasions, test_guard_hardening, test_guard_overrefusal, test_guard_cpu green. Likely outcome: the interpreter table replaced by a call into the shared classifier and one realpath in the cd tracker, under 50 lines; fails if: the shared classifier refuses interpreter writes that are released today (then keep each such release and name it in the report). 2) add system to the interpreter table only. Likely outcome: gap 1 closed; fails if: the next category added to shell writes is forgotten there again. 3) do less: tests as pins that document both gaps. fails if: they stay open. Choice 1 (80%).
## Risks and rollback
Risk: an honest interpreter write is refused where it passed (measured by test_guard_overrefusal). Rollback: revert the commit.
Blast radius (sampo graph blast): co-changes plugin/tests/test_guard.py, plugin/tests/test_guard_overrefusal.py, plugin/tests/test_guard_exec_vectors.py, plugin/tests/test_guard_verb.py, CHANGELOG.md; past FIXes T-2629, T-2634, T-2665, T-2859, T-3223.
## Execution prompt
## Steps
1. [x] failing tests first; interpreter writes through the shared classifier; the cd tracker's real path; guard modules green
## Resume here
<!-- auto -->
- 2026-11-15T04:12:45Z steps 1/1 done
- git: worktree-agent-a1072a09a95353157; 2 uncommitted: plugin/lib/fmguard.py, plugin/tests/test_guard_evasions.py
- touched since last checkpoint: plugin/tests/test_guard_evasions.py, plugin/lib/fmguard.py
## Docs impact
docs/map/ops-3.md
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_guard_evasions test_guard_hardening test_guard_overrefusal test_guard_cpu test_guard` → exit 0 · Ran 38 tests in 185.8s (15 jobs, 8 at a time; slowest: Hook 3s, FrictionFalseBlocks 1s, RuleIds 1s; cpu 13.9 s; waited 173 s of 186 s wall for a slot (93%), 675 s summed over jobs); 406 more green in the cache / OK [ran] [tree fc131fbaf46c] [world c30dcdb9a4] (2026-11-15T02:53:22Z)
- (step 1) `python3 plugin/tests/run.py test_guard_cpu` → exit 0 · Ran 0 tests in 4.6s (0 jobs, 8 at a time; slowest: ; cpu 2.1 s); 3 more green in the cache / OK [ran] [tree 2d089266c0b1] [world c30dcdb9a4] (2026-11-15T03:49:32Z)
- (step 1) `python3 plugin/tests/run.py test_guard_evasions test_guard_hardening test_guard_overrefusal` → exit 0 · Ran 29 tests in 465.1s (16 jobs, 8 at a time; slowest: Mutation 29s, Oracle.test_the_allow_corpus_agrees 6s, InterpreterSystemWritesRoundTwo 1s; cpu 30.0 s; waited 456 s of 465 s wall for a slot (98%), 1263 s summed over jobs); 79 more green in the cache / OK [ran] [tree 2d089266c0b1] [world c30dcdb9a4] (2026-11-15T03:57:20Z)
- (step 1) `python3 plugin/tests/run.py test_guard_evasions -k RoundThree` → exit 0 · Ran 7 tests in 1.0s (1 jobs, 8 at a time; slowest: InterpreterSystemWritesRoundThree 0s; cpu 0.8 s) / OK [ran] [tree ee6b32063b00] [world c30dcdb9a4] (2026-11-15T04:33:18Z)
- (audit self) `read the round 3 test class against the round 2 review's six items` → each item has its own test with both a judged and a not-judged case (xargs-fed code, env -C / --chdir, every cap ending in the unknown, no-space calls, in-code chdir in five languages, the anchored pattern's timing); builder reports 456 guard tests green incl. overrefusal and cpu; I ran none [tree a481cde19b1d] (2026-11-15T04:37:50Z)
- (audit intent) `the task's ask (interpreter code writing a system path is judged; a climbing cd judged by the real folder; nothing released newly refused)` → met per the builder's runs and two independent reads; deliberate fail-closed choices can over-refuse (a name bound more than three hops, a value past 3000 characters, more than 8 picks, a brace/if/loop with a cd) [tree a481cde19b1d] (2026-11-15T04:37:50Z)
- (audit adversary) `two independent reviewer passes (round 1: five blockers; round 2: no blockers, six should-fixes), round 3 fixes spot-read by me` → round 1's five fixed; round 2's six fixed with tests. Still open, known: shell strings spawned from non-python code (node execSync, perl/ruby/php system), a ternary path, R -e as an inline run, python forms left unresolved (function parameters, __import__, extractall, comprehensions), env -S splitting a --chdir. A tripwire, not a sandbox [tree a481cde19b1d] (2026-11-15T04:37:51Z)
- (ac 1) `python3 plugin/tests/run.py test_guard_evasions test_guard_hardening` → exit 0 · Ran 35 tests in 40.2s (19 jobs, 8 at a time; slowest: Mutation 31s, Oracle.test_the_allow_corpus_agrees 7s, Trust 3s; cpu 30.2 s; waited 6 s of 40 s wall for a slot (14%), 22 s summed over jobs); 42 more green in the cache / OK [ran] [tree 2d06c1026a49] [world c30dcdb9a4] (2026-11-15T10:09:05Z)
- (ac 2) `python3 plugin/tests/run.py test_guard_overrefusal test_guard_cpu` → exit 0 · Ran 5 tests in 8.1s (2 jobs, 8 at a time; slowest: HeredocFilterTail 1s, CpuCap 0s; cpu 5.1 s); 36 more green in the cache / OK [ran] [tree 2d06c1026a49] [world c30dcdb9a4] (2026-11-15T10:09:05Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 2ed98586d)` → as recorded before the merge, after lane tip 2ed98586d [tree 2d06c1026a49] (2026-11-15T10:09:05Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 2ed98586d)` → as recorded before the merge, after lane tip 2ed98586d [tree 2d06c1026a49] (2026-11-15T10:09:05Z)
## Log
- 2026-11-14T20:35:05Z created
- 2026-11-14T20:38:11Z planned: it has criteria and steps
- 2026-11-15T02:01:20Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4673.builder.md
- 2026-11-15T02:01:43Z focused
- 2026-11-15T02:01:43Z predicted from its closes: 14 min, 1 attempt(s)
- 2026-11-15T02:56:32Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-15T04:00:37Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-15T04:36:07Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-15T07:25:16Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py on 559 affected test module(s), failing test_map_room.MapRoom, test_selfcheck.SelfCheck, test_train_machine_first.MachineLine; blamed: the failure output names docs/map/ops-3.md
    ==== test_map_room.MapRoom
    ======================================================================
    FAIL: test_the_trunk_master_keeps_10_kb_of_room_under_its_cap (test_map_room.MapRoom.test_the_trunk_master_keeps_10_kb_of_room_under_its_cap)
    ----------------------------------------------------------------------
    Traceback (most recent call last):
      File "/tmp/sampo-train-fdbrvo7w/plugin/tests/test_map_room.py", line 50, in test_the_trunk_master_keeps_10_kb_of_room_under_its_cap
        self.assertIsNone(selfcheck.map_room(types.SimpleNamespace(root=ROOT), [], time.time()))
        ~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: 'docs/map/ops-3.md has 29 bytes left of its 90000 → split it: move a block of entries to a new docs/map shard and their MASTER.md index links with it' is not None
    
    ----------------------------------------------------------------------
    Ran 6 tests in 0.643s
    
    FAILED (failures=1)
- 2026-11-15T10:05:00Z merged worktree-agent-a1072a09a95353157 in merge train
- 2026-11-15T10:09:19Z verified: the full suite is green on 7d0e6b68a, which contains 48b5d0aab
- 2026-11-15T10:09:29Z done
- 2026-11-15T10:09:34Z committed 6db4cef8a (1 file)
- 2026-11-15T10:09:37Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a1072a09a95353157
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4667 [SECURITY M, done, 1 steps] SECURITY: fmguard._resolve collapses '..' with normpath before judging, so a path… — lesson: Carry a resolved path as a returned pair …
- research T-1585-rereview: Changes needed.** I had no shell tool, so I ran nothing and traced the code instead. Each finding below is a trace, not a measured result.
- research T-1585-review: Verdict: changes needed.** I could not run anything, so every finding is traced by reading `~/.claude/foreman/plugin/lib/fmguard.py`. T…
- decision 2026-11-03: [outward] [cites: user steer: read SAMPO.md (plugin foreman@foreman becomes sampo@sampo; nothing a user already has may break)] [check: pending T-27…
- the similar finished task took 1 steps
## Close fields
CHANGELOG: The guard judges interpreter code that writes a system path in python, node, perl, ruby, php, lua, deno, bun, R, julia and tcl, and a relative write after a `cd` that climbs through a link by both the link's and the real folder (T-4673).
TITLE: Judge interpreter system writes and climbing-cd relative writes (T-4673)
LESSON: A guard that judges one reading of a path (lexical or real) or one category of write must judge every reading and category the same way, and a new scanner needs a test that its simplest case fires before the wide ones.
NUMBERS: test_guard_overrefusal: 38 → 38 tests, all green (`python3 plugin/tests/run.py test_guard_overrefusal`)
DOCS: docs/map/ops-3.md
WHY-NOT-CAUGHT: none: the interpreter system-write gap was never covered by a test, and test_guard_hardening's Mutation tests drop categories, not the interpreters' own scope.
## Measurements
test_guard_overrefusal: 38 → 38 tests, all green (`python3 plugin/tests/run.py test_guard_overrefusal`)
## Why not caught
none: the interpreter system-write gap was never covered by a test, and test_guard_hardening's Mutation tests drop categories, not the interpreters' own scope.
## Lessons
- A guard that judges one reading of a path (lexical or real) or one category of write must judge every reading and category the same way, and a new scanner needs a test that its simplest case fires before the wide ones.
## Files touched
- plugin/tests/test_guard_evasions.py
- plugin/lib/fmguard.py
- .fm-scratch/probe.py
- .fm-scratch/probe2.py
- docs/map/ops-3.md
- .fm-scratch/new_walk.py
- plugin/tests/test_guard_cpu.py
- plugin/tests/test_zz_probe_t4673.py
