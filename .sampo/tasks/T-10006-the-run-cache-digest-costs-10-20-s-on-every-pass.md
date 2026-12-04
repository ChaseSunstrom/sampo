---
id: T-10006
type: PERFORMANCE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T10:25:10Z
updated: 2026-12-03T18:33:47Z
asked: derived
---
# The run-cache digest costs ~10-20 s on every pass even when every class is cached:…
## Raw request
> the run-cache digest costs ~10-20 s on every pass even when every class is cached: units() walks the tree and ast.dump()s each .py (run.py digest -> _units -> _own, 6 s of ast.dump in a 25 s profile)
> (a follow-up captured on T-3149)
## Interpretation
Reading 1 (chosen): run.py's _units(repo, rel, blob) memoises units() only in the process (_UNITS), so every pass re-parses and ast.dump()s each tracked .py its class records name, 10-20 s even when every class is cached; persist units() per blob sha on disk in the run-cache folder so a later pass reads a file instead of parsing. Reading 2 (ruled out): make units() itself faster (skip ast.dump, hash a cheaper form) because it changes the hash every cached record holds and so reruns every class once, and the cost is in doing the work again for unchanged blobs, not in the work being slow.
## Assumptions (confidence)
## Acceptance criteria
- [ ] A second process-fresh _units() of an unchanged blob reads the disk store and does not call units() — verify with `python3 plugin/tests/run.py test_run_cache -k UnitsDisk`
- [ ] A changed blob, an edited units() source revision and a corrupt store file each fall back to parsing and give the right parts — verify with `python3 plugin/tests/run.py test_run_cache -k UnitsDisk`
## Non-goals
## Approach (options → choice → why)
Option 1: add a disk store under _cache_dir() (units/<rev>/<sha>.json, written atomically) read and written by _units around the _UNITS memo; the key rev is a hash of the units/_own source plus the Python version so an edited units() or another Python never reads stale hashes; likely outcome: a pass with unchanged blobs does no ast work, the 6 s of ast.dump goes to a few file reads. Option 2: use-what-exists: reuse _cache_dir, _write_json and the repo_id layout that the class records and times files already use, one JSON file per sha so concurrent runners never contend on a lock; likely outcome: least new code, no new lock. Option 3: do-less: a warm in-process pool only; fails if: every pass is a fresh process, so nothing is reused (the cost the capture names). Option 4: one big units.json file loaded whole; fails if: it grows with every blob ever seen, is read in full by every pass, and two runners writing it race. Choice 2 (75%): per-sha files keyed by a units() code revision, atomic write, a corrupt or unreadable file is a miss that falls back to parsing, and old revisions are pruned by age.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Red first: in plugin/tests/test_run_cache.py add class UnitsDisk (XDG_CACHE_HOME in a temp dir, _UNITS cleared between calls, units patched to count): the second _units of the same blob must not call units(), a new blob, a changed revision and a corrupt file each must; it fails today because nothing is stored on disk  <- CURRENT
2. [ ] In plugin/tests/run.py add the disk store beside _UNITS: path under _cache_dir() keyed by a revision (sha of the source of units, _own, _yields, _notes plus sys.version_info), atomic write via the existing _write_json, any OSError or bad JSON a miss, stale revision folders pruned by age
3. [ ] Time a full cached pass before and after (the digest share) and run test_run_cache and test_hooks.Approvals twice to confirm the second pass is cached; record the numbers in the task evidence
4. [ ] Close with sampo task finish and the lens 'edge: an edited units() or another Python version never reads stale hashes'
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_run_cache -k UnitsDisk` → ✗ exit 1 · run.py: no test matches test_run_cache with -k UnitsDisk [ran] [world c30dcdb9a4] (2026-12-03T18:33:47Z)
- (ac 2) `python3 plugin/tests/run.py test_run_cache -k UnitsDisk` → ✗ exit 1 · run.py: no test matches test_run_cache with -k UnitsDisk [ran] [world c30dcdb9a4] (2026-12-03T18:33:47Z)
## Log
- 2026-12-02T10:25:10Z created
## Follow-ups captured
