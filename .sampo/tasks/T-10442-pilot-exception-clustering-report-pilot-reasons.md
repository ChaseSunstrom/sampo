---
id: T-10442
type: FEATURE
tier: S
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T16:57:35Z
updated: 2026-12-03T16:58:06Z
asked: derived
---
# Pilot exception clustering report: pilot reasons grouped by signature, ranked by distinct tasks hit
## Raw request
> Pilot exception clustering report: pilot reasons grouped by signature, ranked by distinct tasks hit
## Interpretation
Reading 1 (chosen): a read-only report verb (sampo lane exceptions) that reads each task brief's stored pilot_reason (pilot_outcome exception), normalizes it with recall.failure_signature, groups equal signatures and ranks clusters by distinct task ids, 3 sample reasons each. Reading 2 (ruled out): clustering reasons by fuzzy token overlap as cardmine does for titles, because failure_signature already exists to make the same failure match across ids, paths and hashes and a second normalizer would drift from it.
## Assumptions (confidence)
## Acceptance criteria
- [ ] sampo lane exceptions lists clusters of pilot_reason (normalized by recall.failure_signature) from a fixture ledger, each with distinct-task count and 3 sample reasons, ranked by distinct tasks not lanes — verify with `python3 plugin/tests/run.py test_lanepilot -k ExceptionClusters`
## Non-goals
## Approach (options → choice → why)
Option 1: new small function exception_clusters(briefs) in lanepilot.py plus a lane exceptions action in cli.py; likely outcome: one pass over load_briefs, deterministic, tested on fixture briefs. Option 2: use-what-exists: call recall.failure_signature on each pilot_reason and group with collections; likely outcome: this is the core of option 1, no new normalizer. Option 3: do-less: print raw reasons sorted by count with no normalization; fails if: reasons carry tips, ids and numbers so almost every one is its own cluster and the report shows no shared cause. Option 4: jaccard token clustering like cardmine; fails if: cluster names and membership shift between runs and it duplicates failure_signature. Choice 2 (80%): reuse failure_signature inside a small function in lanepilot.py, rank by len(set(task ids)), expose as a read-only lane action.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write the failing ExceptionClusters tests in plugin/tests/test_lanepilot.py: fixture briefs with pilot_outcome=exception and varied pilot_reason, asserting cluster count, distinct-task ranking, 3 samples  <- CURRENT
2. [ ] Add exception_clusters(briefs) in lanepilot.py normalizing each reason with recall.failure_signature and ranking clusters by distinct task ids
3. [ ] Wire the read-only verb sampo lane exceptions in plugin/lib/sampo/cli.py, run the tests and sampo check --affected
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k ExceptionClusters` → ✗ exit 1 · run.py: no test matches test_lanepilot with -k ExceptionClusters [ran] [world c30dcdb9a4] (2026-12-03T16:58:06Z)
## Log
- 2026-12-03T16:57:35Z created
## Follow-ups captured
