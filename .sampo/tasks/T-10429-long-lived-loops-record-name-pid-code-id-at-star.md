---
id: T-10429
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T15:38:52Z
updated: 2026-12-03T15:39:22Z
asked: derived
---
# Long-lived loops record {name, pid, code_id} at start and sampo procs --stale flags loops running pre-fix code
## Raw request
> Long-lived loops record {name, pid, code_id} at start and sampo procs --stale flags loops running pre-fix code
## Interpretation
Reading 1 (chosen): each long-lived loop records {name, pid, start ticks, code_id} at start; a new `sampo procs --stale` reads the records and exits non-zero when a live loop's code_id differs from the code id at trunk HEAD; reach.py names the loops that import plugin/lib at start. Reading 2 (ruled out): only widen T-6169 re-exec on wake, because that fixes a loop that wakes but says nothing about a loop that never wakes or whose restart wrapper pins old code (the run_keeper case), and 'fixed' needs the process shown loaded.
## Assumptions (confidence)
## Acceptance criteria
- [ ] each long-lived loop (runner, land, verify, pilot, live) writes a {name, pid, start ticks, code_id} record at start, and sampo procs --stale exits non-zero naming any live loop whose code_id differs from reach.code_id at trunk HEAD, zero when all match — verify with `python3 plugin/tests/run.py test_procs -k StaleLoop`
- [ ] reach.py marks plugin/lib paths that a long-lived loop imports at start as restart-needed for those loops, naming them — verify with `python3 plugin/tests/run.py test_procs -k ReachLoops`
## Non-goals
## Approach (options → choice → why)
Option 1: a small procs.py module holding the record writer and reader, called at each loop start, plus a procs verb; likely outcome: small, testable, one record per live pid. Option 2: use-what-exists: scan ps for sampo processes and compare their start time with the last merge time via core.proc_ticks; likely outcome: no new state, but start time cannot say which code a process imported and a merge that did not touch plugin code gives false stale reports. Option 3: do-less: only change reach.py PATTERNS to say restart for loop-imported paths; fails if: nobody can then see which running loop is behind. Option 4: make every loop poll and re-exec (T-6169 already does for runner, land, pilot); fails if: a loop restarted by an outer wrapper with old argv, or one never waking, stays old and unreported. Choice 1 (80%): the record is exact (code id of the tree the process loaded), cheap (one small file write at start, one git ls-tree at check) and reuses reach.code_id and core.proc_ticks.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write failing test_procs.py first (StaleLoop, ReachLoops), then add plugin/lib/sampo/procs.py with the record writer and reader (name, pid, proc_ticks, code_id from reach.code_id), dropping records whose pid or ticks no longer match  <- CURRENT
2. [ ] Call the writer at start of the runner (serve.py), land (train.py), verify and pilot (lanes.py) and live (live.py); add the sampo procs verb with --stale (exit 1 when any live loop is behind trunk)
3. [ ] Teach reach.py to name the loops that import a plugin/lib path at start, and add a sampo watch template that exits after its first report; run affected gates
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_procs -k StaleLoop` → ✗ exit 1 · run.py: no test matches test_procs with -k StaleLoop [ran] [world c30dcdb9a4] (2026-12-03T15:39:22Z)
- (ac 2) `python3 plugin/tests/run.py test_procs -k ReachLoops` → ✗ exit 1 · run.py: no test matches test_procs with -k ReachLoops [ran] [world c30dcdb9a4] (2026-12-03T15:39:22Z)
## Log
- 2026-12-03T15:38:52Z created
## Follow-ups captured
