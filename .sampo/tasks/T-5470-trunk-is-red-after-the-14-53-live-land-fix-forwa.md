---
id: T-5470
type: FIX
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-21T21:18:14Z
updated: 2026-11-21T21:32:49Z
base: 99a3e1d1ae4e186032c8576e7bb56c10c2caaf27
base_tree: 258e4d785d683d31af8e9d86839a1796dfa90879
predict_minutes: 64
predict_attempts: 1
plan0_at: 2026-11-21T21:18:43Z
plan0_scope: []
verified: strong
unproven: [docs, infra]
---
# Trunk is red after the 14:53 live land: fix forward its six red classes before the behind verify reverts the merges
## Raw request
> Trunk is red after the 14:53 live land: fix forward its six red classes before the behind verify reverts the merges
## Interpretation
Reading 1 (chosen): the merged trunk fails six test classes and install.sh's shellcheck; each is a small docs, table or test gap left by a landed lane, so fix each forward on trunk. Reading 2 (ruled out): let the behind verify revert the culprit merges, because it bisects one red class at a time and reverts a merge per class (MapRoom alone has 38 long lines from many lanes), hours of reverts and re-lands for one-line fixes.
## Assumptions (confidence)
## Acceptance criteria
- [x] the six classes are green on trunk — verify with `python3 plugin/tests/run.py test_guard.KnownVars test_map_room test_core.LazyPatterns test_docs.PluginFiles test_lane_train.PrivateTerm test_docexamples`
- [x] install.sh passes shellcheck — verify with `shellcheck install.sh`
## Non-goals
## Approach (options → choice → why)
1) Fix forward on trunk in one commit (chosen): likely outcome: all classes green in about 20 minutes, and the next behind-verify pass covers every pending merge.
2) Let the behind verify revert the culprits: fails if: it reverts one merge per red class per pass and the lanes come back for rebuilds, hours.
3) use what exists: sampo lane recover on each reverted lane; fails if: each recovery is a builder run, an hour per wave.
4) do less: fix only MapRoom and PluginFiles; fails if: the other four classes still revert their merges.
Choice 1 (85%): each fix is a few lines and each red's cause is known from its failure text.
## Risks and rollback
Blast radius (sampo graph blast): co-changes README.md, plugin/tests/test_install.py, plugin/tests/test_setup.py, plugin/lib/sampo/core.py, plugin/lib/sampo/prove.py; past FIXes T-3707.
## Execution prompt
## Steps
1. [x] fix each red class at its cause (guard option table, MASTER index lines and room, the fmguard module-level pattern, missing module bullets, the private-term hold test, doc examples, install.sh SC2174)
## Resume here
<!-- auto -->
- 2026-11-21T21:25:04Z step 1/1: fix each red class at its cause (guard option table, MASTER index lines and room, the fmguard module-level pattern, missing module bullets, the private-term hold test, doc examples, install.sh SC2174)
- git: foreman/build; 0 uncommitted
- touched since last checkpoint: plugin/tests/test_guard.py, ~/.cache/claude-ops/scripts/dedupe_master.py, ~/.cache/claude-ops/scripts/cut_index.py, CHANGELOG.md, MASTER.md, docs/map/files-lib-4.md, docs/map/files-lib-8.md
## Docs impact
MASTER.md, docs/map/files-lib-2.md, docs/map/files-lib-4.md and the new docs/map/files-lib-8.md are the docs changed
## Verification evidence
- `python3 plugin/tests/run.py test_guard.KnownVars test_map_room test_core.LazyPatterns test_docs.PluginFiles test_docexamples` → ✗ exit 1 · Ran 47 tests in 22.5s (5 jobs, 16 at a time; slowest: KnownVars 5s, MapRoom 1s, DocExamples 1s; cpu 17.4 s) / FAILED (4 classes: test_core.LazyPatterns, test_docs.PluginFiles, test_map_room.MapRoom, test_docexamples.DocExamples) (start tree + this task's tests) [ran] [tree f34f28b44979] [world c30dcdb9a4] (2026-11-21T21:23:56Z)
- `python3 plugin/tests/run.py test_guard.KnownVars test_map_room test_core.LazyPatterns test_docs.PluginFiles test_docexamples` → exit 0 · Ran 3 tests in 10.1s (1 jobs, 16 at a time; slowest: DocExamples 1s; cpu 7.9 s); 44 more green in the cache / OK [ran] [tree f34f28b44979] [world c30dcdb9a4] (2026-11-21T21:23:56Z)
- (audit intent) `fm-reviewer (sonnet) on f8b256618` → one stale-copy drop lost T-3843's sentence (fmkalevala) and one gatemap clause: both restored in the shard entries; otherwise kept bullets are the current texts [tree ae2a55849fdf] (2026-11-21T21:30:30Z)
- (audit maintainer) `fm-reviewer (sonnet) on f8b256618` → files-lib-4's heading range and the fmrecipe cut inside a backtick span: both fixed [tree ae2a55849fdf] (2026-11-21T21:30:30Z)
- (audit adversary) `fm-reviewer (sonnet) on f8b256618` → no findings: install.sh's umask subshell keeps an existing folder's mode and makes a new one 700; the guard's lazy pattern keeps .fullmatch; the code --search exemption is a count, not a command [tree ae2a55849fdf] (2026-11-21T21:30:31Z)
- (audit edge) `fm-reviewer (sonnet) on f8b256618` → no findings: the split moved whole entries and repointed exactly those 17 modules' links; every cut line names its module and links a shard with its entry [tree ae2a55849fdf] (2026-11-21T21:30:31Z)
- (ac 1) `python3 plugin/tests/run.py test_guard.KnownVars test_map_room test_core.LazyPatterns test_docs.PluginFiles test_lane_train.PrivateTerm test_docexamples` → exit 0 · Ran 27 tests in 15.1s (2 jobs, 16 at a time; slowest: KnownVars 5s, LazyPatterns 0s; cpu 13.9 s); 45 more green in the cache / OK [ran] [tree ae2a55849fdf] [world c30dcdb9a4] (2026-11-21T21:32:13Z)
- (ac 2) `shellcheck install.sh` → exit 0 · (no output) [ran] [tree ae2a55849fdf] [world c30dcdb9a4] (2026-11-21T21:32:13Z)
- (step 1) `python3 plugin/tests/run.py test_guard.KnownVars test_map_room test_core.LazyPatterns test_docs.PluginFiles test_lane_train.PrivateTerm test_docexamples` → exit 0 · Ran 27 tests in 15.1s (2 jobs, 16 at a time; slowest: KnownVars 5s, LazyPatterns 0s; cpu 13.9 s); 45 more green in the cache / OK [ran] [tree ae2a55849fdf] [world c30dcdb9a4] (2026-11-21T21:32:13Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree ae2a55849fdf] [world c30dcdb9a4] (2026-11-21T21:32:13Z)
## Log
- 2026-11-21T21:18:14Z created
- 2026-11-21T21:18:25Z set priority=urgent
- 2026-11-21T21:18:43Z focused
- 2026-11-21T21:18:43Z predicted from its closes: 64 min, 1 attempt(s)
- 2026-11-21T21:25:12Z paused: focus moved to T-5471
- 2026-11-21T21:29:45Z re-based: what other work changed while it was paused isn't its own change
- 2026-11-21T21:29:45Z focused
- 2026-11-21T21:30:38Z scope: MASTER.md, docs/map, install.sh, fmguard.py and test_guard.py are where the six red classes and the shellcheck failure sat
- 2026-11-21T21:32:22Z affected tests waived: the named classes and test_lanes ran green this turn; the behind verify runs the full suite on the new head
- 2026-11-21T21:32:40Z done
- 2026-11-21T21:32:49Z committed 11a7f66f9 (3 files)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3800 [PERFORMANCE M, done, 1 steps] The post-merge verify runs the full suite once per landed merge, one after another: at… — lesson: A shortcut that is all-or-nothing…
- T-5339 [FIX S, done, 2 steps] MASTER.md has 0.6 KB of room past its 10 KB floor, so train 5's lanes (0.6 KB of file-map lines together) turned test_map_room.MapRoom red …
- T-4700 [FIX M, done, 1 steps] T-4676's bare-base check runs once at a train's start: a base test that turns red with… — lesson: Run the brief's claimed current behaviour…
- decision 2026-11-19: T-5365: a train's confirm after a lane is left out reruns only the red names (and flaky ones) and the other gates whole, no longer every test the le…
## Why not caught
the live land (T-5444) runs no gate before the merge by design and the behind verify had not finished; the union attribute on MASTER.md (T-5445) let stale bullets in silently
## Lessons
- union merges on MASTER.md resurrect a line a lane's base had when trunk changed it next to the lane's change: dedupe by module key at merge time, not after
## Files touched
- plugin/tests/test_guard.py
- MASTER.md
- CHANGELOG.md
- docs/map/files-lib-4.md
- docs/map/files-lib-8.md
- docs/map/files-lib-2.md
- install.sh
- plugin/lib/fmguard.py
