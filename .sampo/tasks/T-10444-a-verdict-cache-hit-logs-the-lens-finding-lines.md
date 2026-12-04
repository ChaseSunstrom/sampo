---
id: T-10444
type: FIX
tier: S
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T16:57:36Z
updated: 2026-12-03T16:58:13Z
asked: derived
---
# A verdict-cache hit logs the lens finding lines so _settle_plan decides as it does for a fresh run
## Raw request
> A verdict-cache hit logs the lens finding lines so _settle_plan decides as it does for a fresh run
## Interpretation
Reading 1 (chosen): a verdict-cache hit in review_cached must queue the same per-finding ledger lines a fresh review writes (lens, verdict reported, redacted text, FINDING_LOG_CAP lines), so _settle_plan, which reads only ledger finding lines, decides the same for a replayed lens as for a fresh one. Reading 2 (ruled out): teach _settle_plan to read the verdict cache instead of the ledger, because the settle is a ledger-only decision with round and stamp rules, and a second source would split its audit trail.
## Assumptions (confidence)
## Acceptance criteria
- [ ] For a changes-needed lens replayed from the verdict cache, review_cached queues finding ledger lines with the same cap and text rules as a fresh review, and _settle_plan gives the same result as a fresh run of the same lens — verify with `python3 plugin/tests/run.py test_lanepilot -k CacheHitSettle`
## Non-goals
## Approach (options → choice → why)
Option 1: in review_cached queue finding lines for each changes-needed hit into the round's queue (written by _flush with the pilot_lens lines), using the auditrun redact, whitespace and 300-char rules and FINDING_LOG_CAP; likely outcome: a hit settles exactly as a fresh run, one lock take as before. Option 2: use-what-exists: write the lines straight with c.log_event under c.lock as auditrun does; likely outcome: works, but takes the lock between paid runs, which the queue exists to avoid (T-6164). Option 3: do-less: leave hits holding the lane and rely on the next fresh run; fails if the cache keeps answering the same lens, so the lane never converges. Option 4: have _settle_plan fall back to the cache store for lenses marked cached; fails if the cache entry was evicted or its key changed since the round, so the result differs from a fresh run. Choice 1 (80%): the queue is the existing path for ledger lines in this function and the flush already orders them with the pilot_lens line.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write test_lanepilot CacheHitSettle first: a fresh review run and a cache-hit run of the same changes-needed lens give the same _settle_plan result (red today: the hit gives None)  <- CURRENT
2. [ ] In review_cached queue a finding event per stored finding of each changes-needed hit (lens, verdict reported, redacted whitespace-joined text cut to 300 chars, at most FINDING_LOG_CAP) before the pilot_lens line
3. [ ] Run the lanepilot test classes and sampo check --affected; confirm a clean hit still logs no finding line
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k CacheHitSettle` → ✗ exit 1 · run.py: no test matches test_lanepilot with -k CacheHitSettle [ran] [world c30dcdb9a4] (2026-12-03T16:58:13Z)
## Log
- 2026-12-03T16:57:36Z created
## Follow-ups captured
