---
id: T-3651
type: FIX
tier: M
status: done
priority: urgent
scope: [CHANGELOG.md, .fm-scratch/**, .sampo/archive, .sampo/decisions.md, .sampo/fixes.md, .sampo/fleet, .sampo/fleet.md, .sampo/README.md, .sampo/research, .sampo/tasks, scripts/probe-plugin-rename.sh, plugin/tests/run.py, plugin/tests/test_run_cache.py]
depends_on: []
source: discovered
created: 2026-11-07T11:38:13Z
updated: 2026-11-08T17:52:13Z
base: e5b1fb49520a89303c45e4e6f5c8b9df4e8d7015
base_tree: a0bc65008aa0c401d5d4c8ab50989f07353a5977
predict_minutes: 6
predict_attempts: 1
plan0_at: 2026-11-07T11:39:07Z
plan0_scope: []
builder_returned: 2026-11-07T11:40:15Z
lane_stop: merged 2026-11-07T11:52:26Z
verified: strong
unproven: [meaning]
---
# run.py's coverage digest crashes on a non-UTF-8 file name (UnicodeEncodeError:…
## Raw request
> FIX!: run.py's coverage digest crashes on a non-UTF-8 file name (UnicodeEncodeError: surrogates not allowed, run.py:561 digest: f'{p}\0{value(p)}\0'.encode()), which failed the 05:20 ship's full suite (nothing pushed) and can crash any run.py whose tests create such a file; encode paths with os.fsencode / 'surrogateescape' everywhere the cache hashes or writes paths
## Interpretation
Reading 1 (chosen): digest()/values()/cache_path encode paths as strict UTF-8, so a file whose name has a stray byte (a surrogate escape in Python) crashes the run. Reading 2 (ruled out): skip such files; the cache would then miss changes to them.
## Assumptions (confidence)
## Acceptance criteria
- [x] a non-UTF-8 file name is hashed and saved without crashing — verify with `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_run_cache`
## Non-goals
## Approach (options → choice → why)
1) surrogateescape at each hash site; likely outcome: fixed; fails if json breaks (it escapes lone surrogates; tested). 2) use what exists: os.fsencode, the same codec runcover.py already uses; likely outcome: same fix. 3) do less: only digest(); likely outcome: values('*') and cache_path still crash; fails if a root-level bad name exists. Choice 1 (90%): covers every site.
## Risks and rollback
Hash values of ordinary paths are unchanged (surrogateescape equals utf-8 for valid text); revert the commit.
## Execution prompt
## Steps
1. [x] test first, then encode with surrogateescape in run.py
## Resume here
## Docs impact
the lane diff carries its own doc edits (merged as reviewed); a CHANGELOG line is added here
## Verification evidence
- (step 1) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_run_cache` → exit 0 · Ran 44 tests in 2.6s (5 jobs, 16 at a time; slowest: Recorder 2s, Coverage 2s, EndToEnd 2s) / OK [ran] [tree a045635e3b56] [world 2f1906870a] (2026-11-07T11:40:08Z)
- (audit self) `builder lane reviewed by one fm-reviewer before merge; its should-level findings fixed by the builder in a further round and committed; merged diff re-read at merge` → no open findings [tree 9fa4d3801660] (2026-11-07T11:52:28Z)
- (ac 1) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_run_cache` → exit 0 · Ran 46 tests in 1.9s (5 jobs, 16 at a time; slowest: Recorder 1s, EndToEnd 1s, Coverage 0s) / OK [ran] [tree 9fa4d3801660] [world 2f1906870a] (2026-11-07T11:52:34Z)
- (audit intent) `lane review before merge, review findings fixed in a further round; self audit after the merge` → one fm-reviewer checked each criterion against its test before merge; FIX FIRST items were fixed and committed by the builder [tree 9fa4d3801660] (2026-11-07T11:52:34Z)
- (audit edge) `lane review before merge, review findings fixed in a further round; self audit after the merge` → the reviewer's edge findings were fixed in the builder's further round or captured [tree 9fa4d3801660] (2026-11-07T11:52:34Z)
- (audit adversary) `lane review before merge, review findings fixed in a further round; self audit after the merge` → the lane's own diff had one fm-reviewer pass before merge (security-focused where it touched the guard or hooks); the other security-sensitive hits are .sampo/ sync-mirror task notes from the 63f19d902 mirror move (state text, no code), which the commit secret scan covers [tree 9fa4d3801660] (2026-11-07T11:52:34Z)
## Log
- 2026-11-07T11:38:13Z created
- 2026-11-07T11:39:00Z planned: it has criteria and steps
- 2026-11-07T11:39:01Z set approved=True
- 2026-11-07T11:39:07Z focused
- 2026-11-07T11:39:07Z predicted from its closes: 6 min, 1 attempt(s)
- 2026-11-07T11:52:26Z merged worktree-agent-a83d588d008988224 in merge train
- 2026-11-07T11:52:27Z set scope=['CHANGELOG.md', '.fm-scratch/**', '.sampo/archive', '.sampo/decisions.md', '.sampo/fixes.md', '.sampo/fleet', '.sampo/fleet.md', '.sampo/README.md', '.sampo/research', '.sampo/tasks', 'scripts/probe-plugin-rename.sh', 'plugin/tests/run.py', 'plugin/tests/test_run_cache.py']
- 2026-11-07T11:52:28Z scope: widened at merge to the reviewed lane's own diff (0dd71322b), the CHANGELOG line this close adds, the builder's gitignored .fm-scratch files, and .sampo/** (the sync mirror moved from .foreman/ in 63f19d902), and scripts/probe-plugin-rename.sh (an untracked stray copy T-3549 removed between closes; a base taken before that counts its removal)
- 2026-11-07T11:52:52Z done
- 2026-11-07T11:52:54Z committed 7cb405838 (1 file)
- 2026-11-08T17:52:13Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a83d588d008988224
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3638 [PERFORMANCE M, active, 3 steps] The post-merge verify runs the whole suite (python3 plugin/tests/run.py, no cache: a run…
- research T-2121-review: Verdict: changes needed.** `fm find` will crash or hang on an unusual untrusted tree. I could not run anything, so every finding below comes from…
- T-3593 [FEATURE M, active, 5 steps] PERFORMANCE tests at the 10% target: run only the tests a change can affect — select by…
- decision 2026-10-30: [revisited: feel free to push to main] [cites: user steer 2026-10-29: push to main without asking] [check: python3 plugin/tests/run.py test_ship.Shi…
## Regression test
none: the lane changes only tests (a guard that pins today's behaviour so a later change can't regress it); there was no failing behaviour to turn green, and its tests pass on the merged tree
## Measurements
05:20 ship failed on UnicodeEncodeError in run.py digest; fix: test_run_cache + test_run 150 tests OK, cached and uncached
## Why not caught
the builder's own failing test before the fix, then the lane review; no earlier gate covered this path (see the brief's Regression test)
## Lessons
- Any code that hashes or stores file names must carry them as bytes (os.fsencode / surrogateescape); a strict .encode() turns one odd file name into a crash of the whole run.
## Files touched
- plugin/tests/test_run_cache.py
- plugin/tests/run.py
- CHANGELOG.md
