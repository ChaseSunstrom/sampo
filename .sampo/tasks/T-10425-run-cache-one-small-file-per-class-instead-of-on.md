---
id: T-10425
type: PERFORMANCE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T15:38:40Z
updated: 2026-12-03T15:39:08Z
asked: derived
---
# Run-cache: one small file per class instead of one big JSON, reap pid temp files, and let the ship reuse green classes with a 10% resample
## Raw request
> Run-cache: one small file per class instead of one big JSON, reap pid temp files, and let the ship reuse green classes with a 10% resample
## Interpretation
Reading 1 (chosen): the test run-cache is one JSON file that every run.py call parses whole and rewrites whole, dead-pid temp files pile up beside it, and the ship's whole run bypasses the cache; shard the cache one file per class, reap orphans, and give the ship cached reuse with the 10% resample. Reading 2 (ruled out): only lazy-decode classes inside the one file (what T-9091 does, blocked in a lane) because the file is still parsed and rewritten whole, so the 1-class run and the rewrite cost stay.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a run naming one class reads and parses only that class's cache file, not the whole cache — verify with `python3 plugin/tests/run.py test_run_cache -k CachePerClassFile`
- [ ] orphaned .json.<pid> temp files (pid gone) in the run-cache folder are removed on save — verify with `python3 plugin/tests/run.py test_run_cache -k CachePerClassFile`
- [ ] the ship's whole run takes the cached-class reuse with a 10% resample, so green classes are not rerun — verify with `python3 plugin/tests/run.py test_run_cache -k ShipReuse`
## Non-goals
## Approach (options → choice → why)
Option 1: per-class files in a folder next to the old path (hash-named, one record list each), a migration that reads the old file once, save writes only the touched classes; likely outcome: a 1-class run reads one small file, the save rewrites a few KB. Option 2: use-what-exists: finish T-9091's lazy decode of the single file; likely outcome: parse cost stays (json.load of the whole text), rewrite stays whole. Option 3: do-less: only reap orphans and give the ship reuse; fails if: the 3 s floor and the whole-file rewrite stay, so the done-when's 'does not parse more than the selected records' is unmet. Option 4: sqlite store; fails if: a new lock and concurrency model across worktrees for a cache that already has a file lock per path, more risk than files. Choice 1 (70%): smallest change that meets the criteria and keeps the existing per-path lock idea, per class.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write the failing tests first: a per-class file store (one record file per class, read only for the selected classes), the pid-temp reaper, and the ship's reuse with resample  <- CURRENT
2. [ ] Shard the cache in plugin/tests/run.py: load_cache/save_cache/load_why read and write per-class files, with a migration that reads the old single file once, and reap dead-pid temp files on save
3. [ ] Let the ship's whole run set the cached-class reuse (SAMPO_CACHE_FULL) with the 10% resample, at the site that builds its command (lanes.pm_cmd), then run the full gates
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_run_cache -k CachePerClassFile` → ✗ exit 1 · run.py: no test matches test_run_cache with -k CachePerClassFile [ran] [world c30dcdb9a4] (2026-12-03T15:39:08Z)
- (ac 2) `python3 plugin/tests/run.py test_run_cache -k CachePerClassFile` → ✗ exit 1 · run.py: no test matches test_run_cache with -k CachePerClassFile [ran] [world c30dcdb9a4] (2026-12-03T15:39:08Z)
- (ac 3) `python3 plugin/tests/run.py test_run_cache -k ShipReuse` → ✗ exit 1 · run.py: no test matches test_run_cache with -k ShipReuse [ran] [world c30dcdb9a4] (2026-12-03T15:39:08Z)
## Log
- 2026-12-03T15:38:40Z created
## Follow-ups captured
