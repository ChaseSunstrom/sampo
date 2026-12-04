---
id: T-4045
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/core.py, plugin/lib/sampo/recall.py, plugin/tests/test_recall.py, CHANGELOG.md]
depends_on: []
source: discovered
created: 2026-11-09T06:09:35Z
updated: 2026-11-09T08:34:14Z
inferred_deps: [T-3742]
inferred_why: T-3742: named in its request
group: running processes keep stale code
base: 49075ce319d41b5d809f9bb274f76f8394cb4f88
base_tree: 757df67373e4d9d83dd62c448c7e82c3bbbf6a66
predict_minutes: 26
predict_attempts: 1
plan0_at: 2026-11-09T06:50:19Z
plan0_scope: [plugin/lib/sampo/core.py, plugin/lib/sampo/recall.py, plugin/tests/test_recall.py, CHANGELOG.md]
verified: strong
lane_stop: merged 2026-11-09T08:26:11Z
lane_verified: fdcaa3bf172fc66b09bf3f4a2151a3a5446bbb36
---
# FIX: recall._kept (verb-docs cache, T-3667) can be poisoned for good: a process that…
## Raw request
> FIX: recall._kept (verb-docs cache, T-3667) can be poisoned for good: a process that imported sampo.cli before its source changed (a git merge mid-run, a long land process) stamps the new files' mtime and size but builds from the old module in memory, so the cache keeps the old verbs until another source edit (T-3742's lane: test_docs.PluginParity lost 'move' until the cache file was deleted); write the cache only when the loaded modules' own source stats match the stamp
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] the verb-docs cache is not written when a loaded .py is newer than the process's code load, and a process loaded after the change keeps it — verify with `python3 plugin/tests/run.py test_recall`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] red then green in test_recall.KeptVerbDocs; core.LOADED_NS and the check in recall._kept
## Resume here
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_recall` → exit 0 · Ran 4 tests in 275.7s (3 jobs, 16 at a time; slowest: Memory 1s, ExamGen 0s, NoBuiltMatcher 0s; cpu 6.9 s); 34 more green in the cache / OK [ran] [tree b5c9250492b4] [world 3c28630d6b] (2026-11-09T06:57:15Z)
- (ac 1) `python3 plugin/tests/run.py test_recall test_which test_docs` → exit 0 · Ran 152 tests in 69.1s (39 jobs, 16 at a time; slowest: Fences 17s, Which 6s, Shelves 5s; cpu 33.8 s); 34 more green in the cache / OK [ran] [tree b5c9250492b4] [world 3c28630d6b] (2026-11-09T06:58:25Z)
- `python3 plugin/tests/run.py test_recall` → ✗ exit 1 · Ran 37 tests in 365.3s (12 jobs, 16 at a time; slowest: Recall 9s, Consolidate 5s, OtherProjects 3s; cpu 28.3 s); 1 more green in the cache / FAILED (1 classes: test_recall.KeptVerbDocs) (start tree + this task's tests) [ran] [tree b5c9250492b4] [world 3c28630d6b] (2026-11-09T07:06:48Z)
- `python3 plugin/tests/run.py test_recall` → exit 0 · Ran 34 tests in 135.7s (17 jobs, 16 at a time; slowest: Consolidate 7s, OtherProjects 3s, Recall.test_an_m_task_records_a_lesson_at_done 2s; cpu 25.8 s); 4 more green in the cache / OK [ran] [tree b5c9250492b4] [world 3c28630d6b] (2026-11-09T07:06:48Z)
- (ac 1) `python3 plugin/tests/run.py test_recall` → exit 0 · reused: the same command passed on this tree and world at 2026-11-09T07:06:48Z [ran] [tree b5c9250492b4] [world 3c28630d6b] (2026-11-09T07:06:54Z)
- (audit edge) `self: read the recall.py and core.py diff: core stamps LOADED_NS when a process first imports Sampo; _kept still reads a cache whose stamp matches, builds on a miss, and writes only when every .py in its files is older than LOADED_NS, so a process that imported cli before a merge rewrote the sources builds its old verbs for itself but never stamps them with the new files' stat; data files (rules, playbooks) are read fresh by build() and don't block the write; a later process, loaded after the change, keeps the cache as before` → a source written within a coarse-clock tick after load (rare; the cache is then skipped once, never wrong), no .py among the files (always written), dont_write_bytecode (never written), a long-lived land process after a merge (builds each call, never poisons) [tree b5c9250492b4] (2026-11-09T07:06:54Z)
- (audit self) `self: read the recall.py and core.py diff: core stamps LOADED_NS when a process first imports Sampo; _kept still reads a cache whose stamp matches, builds on a miss, and writes only when every .py in its files is older than LOADED_NS, so a process that imported cli before a merge rewrote the sources builds its old verbs for itself but never stamps them with the new files' stat; data files (rules, playbooks) are read fresh by build() and don't block the write; a later process, loaded after the change, keeps the cache as before` → no findings [tree b5c9250492b4] (2026-11-09T07:06:54Z)
## Log
- 2026-11-09T06:09:35Z created
- 2026-11-09T06:44:08Z planned: it has criteria and steps
- 2026-11-09T06:44:09Z set status=planned, scope=['plugin/lib/sampo/core.py', 'plugin/lib/sampo/recall.py', 'plugin/tests/test_recall.py', 'CHANGELOG.md']
- 2026-11-09T06:45:14Z lane: ~/.claude/foreman.lanes/T-4045 on foreman/T-4045
- 2026-11-09T06:50:19Z focused
- 2026-11-09T06:50:19Z predicted from its closes: 26 min, 1 attempt(s)
- 2026-11-09T07:29:14Z done
- 2026-11-09T08:26:11Z merged foreman/T-4045 in merge train
- 2026-11-09T08:26:14Z lane removed: ~/.claude/foreman.lanes/T-4045
- 2026-11-09T08:34:14Z verified: the full suite is green on fdcaa3bf1, which contains fdcaa3bf1
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-2742 [FEATURE L, done, 9 steps] Rename Foreman to Sampo (SAMPO.md): sampo CLI, Smith, Rune, Moons, Louhi, Underworld and Ward, with every old name kept as an alias; a …
- T-3692 [PERFORMANCE M, done, 7 steps] Per-call CPU, round 2 (T-3677's notes): core.parse_ts's first strptime costs ~17 ms per… — lesson: Measure each per-call cost on th…
- T-2746 [FEATURE M, done, 3 steps] sampo migrate: move ~/.claude/foreman and its siblings (foreman.draft, foreman.evolve, foreman.lanes) to ~/.claude/sampo once, leave sy…
- decision 2026-11-06: No new builder lanes until T-3252's slot pool lands
- similar past tasks were L: consider --tier L
- similar finished tasks took 3–9 steps
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx, plugin/tests/test_core.py, plugin/tests/test_recall.py, plugin/tests/test_verify_alias.py, plugin/tests/test_verify_unittest_form.py
## Why not caught
the cache test wrote sources and read the cache in one process whose code never changed; nothing modelled code loaded before a source edit
## Lessons
- a cache stamped with the files' stat must also be built from those files: an in-memory module older than its source poisons it
## Files touched
- plugin/lib/sampo/core.py
- plugin/lib/sampo/recall.py
- plugin/tests/test_recall.py
## Close fields
CHANGELOG: the verb-docs cache is written only when no loaded source is newer than the process's code, so an edit made after Sampo loaded can't poison it (T-4045)
TITLE: the verb-docs cache never keeps docs built from code older than its sources (T-4045)
LESSON: a cache stamped with the files' stat must also be built from those files: an in-memory module older than its source poisons it
NUMBERS: none: a cache correctness fix, no metric
DOCS: none: internal cache rule
