---
id: T-10341
type: PERFORMANCE
tier: S
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T12:43:19Z
updated: 2026-12-03T15:37:55Z
asked: derived
---
# Lens verdict cache: keep entries for 2 days or per unfinished task, and log the miss reason
## Raw request
> Lens verdict cache: keep entries for 2 days or per unfinished task, and log the miss reason
## Interpretation
Reading 1 (chosen): the lens verdict cache in lanepilot.py evicts entries after only 200 newer stores (about 7 h), so same-tip reruns pay again; keep entries long enough (2 days or per unfinished task) and log why each lookup missed. Reading 2 (ruled out): change the cache key (tree hash plus brief inputs plus lens) because the key is sound and the loss is eviction, which the logged miss reason will confirm or refute.
## Assumptions (confidence)
## Acceptance criteria
- [ ] Entries of an unfinished task survive 200+ newer stores, and a miss logs pilot_cache_miss naming the differing key part — verify with `python3 plugin/tests/run.py test_lanepilot -k CacheKeepsOpenTasks`
- [ ] Existing verdict cache behaviour stays green — verify with `python3 plugin/tests/run.py test_lanepilot -k VerdictCache`
## Non-goals
## Approach (options → choice → why)
Option 1: raise CACHE_MAX to cover 2 days of stores and keep the trim-by-timestamp rule; likely outcome: most evicted reruns (297 of 720) stop, file grows a few hundred KB. Option 2: use-what-exists: keep the trim but exempt entries of an unfinished task and log a pilot_cache_miss queue line with the differing key part via the existing queue-line writer; likely outcome: bounded size and the reruns of open tasks hit. Option 3: do-less: only log the miss reason; fails if the evictions stay and the $54.5 keeps leaking. Option 4: move the cache to per-task files; fails if it breaks the one atomic write under the project lock and grows scope beyond S. Choice 2 (65%): exempting open-task entries plus a higher cap fixes the measured loss and keeps size bounded; the miss reason log answers the 59% unexplained reruns.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Failing tests first in plugin/tests/test_lanepilot.py class CacheKeepsOpenTasks: open-task entries survive 200+ newer stores, a miss logs pilot_cache_miss with the differing key part, and a store under a held project lock is not silently lost  <- CURRENT
2. [ ] In plugin/lib/sampo/lanepilot.py: raise CACHE_MAX or exempt unfinished-task entries from trimming in _store, record the miss reason as a pilot_cache_miss queue line, and make timeout=0 drops visible in the ledger
3. [ ] Run test_lanepilot -k VerdictCache and -k CacheKeepsOpenTasks green, then the full test_lanepilot once
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k CacheKeepsOpenTasks` → ✗ exit 1 · run.py: no test matches test_lanepilot with -k CacheKeepsOpenTasks [ran] [world c30dcdb9a4] (2026-12-03T15:37:55Z)
## Log
- 2026-12-03T12:43:19Z created
## Follow-ups captured
