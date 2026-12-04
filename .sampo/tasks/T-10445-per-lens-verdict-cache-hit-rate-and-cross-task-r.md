---
id: T-10445
type: FEATURE
tier: S
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T16:57:38Z
updated: 2026-12-03T16:58:10Z
asked: derived
---
# Per-lens verdict-cache hit-rate and cross-task recurrence report
## Raw request
> Per-lens verdict-cache hit-rate and cross-task recurrence report
## Interpretation
Reading 1 (chosen): a read-only report over the pilot_lens ledger rows, per lens hits and misses over 14 days plus how often one (diff, lens, model) recurs under different task ids; the rows need a task-free diff key to count that. Reading 2 (ruled out): changing the cache key or evicting entries, because T-8620 owns eviction and this only measures.
## Assumptions (confidence)
## Acceptance criteria
- [ ] sampo lane stats --cache prints hit rate per lens over 14 days and a cross-task recurrence count from a fixture ledger — verify with `python3 plugin/tests/run.py test_lanepilot -k CacheHitReport`
## Non-goals
## Approach (options → choice → why)
Option 1: add a task-free dkey (sha256 of diff bytes, lens, model) to each pilot_lens row, and a pure lanepilot.cache_report(events, days) that groups by lens and by dkey, printed by sampo lane stats --cache; likely outcome: hit rate and recurrence both exact from new rows, old rows count for hit rate only. Option 2: use-what-exists: read only the cached flag from existing rows; likely outcome: hit rate works, recurrence is impossible because no row carries a diff identity. Option 3: do-less: hit rate only, no recurrence; fails if: the point is to decide whether a cross-task cache can pay. Option 4: recompute dkeys from the lane branches at report time; fails if: lane branches are merged or deleted, and it is slow. Choice 1 (85%): exact, cheap, read-only, and old rows still give a hit rate.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] lanepilot.cache_report(events, days): per-lens hits and misses from pilot_lens rows, and the count of one (diff, lens, model) key seen under 2+ task ids  <- CURRENT
2. [ ] pilot_lens rows gain a diff-only dkey field; sampo lane stats --cache prints the report, read-only
3. [ ] test class CacheHitReport in test_lanepilot.py with a fixture ledger: hit rate per lens and a cross-task count
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k CacheHitReport` → ✗ exit 1 · run.py: no test matches test_lanepilot with -k CacheHitReport [ran] [world c30dcdb9a4] (2026-12-03T16:58:10Z)
## Log
- 2026-12-03T16:57:38Z created
## Follow-ups captured
