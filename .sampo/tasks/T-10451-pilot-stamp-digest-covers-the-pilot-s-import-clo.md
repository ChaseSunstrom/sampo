---
id: T-10451
type: FIX
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T16:58:03Z
updated: 2026-12-03T16:59:00Z
asked: derived
---
# Pilot stamp digest covers the pilot's import closure, and the verdict-cache key includes it
## Raw request
> Pilot stamp digest covers the pilot's import closure, and the verdict-cache key includes it
## Interpretation
Reading 1 (chosen): _code_digest hashes the pilot's whole sampo import closure (lanepilot, pilotsig and every sampo module they import, top-level or function-local) and cache_key folds that digest in, so stamps and cached verdicts cannot outlive the code that made them. Reading 2 (ruled out): hash all of plugin/lib/sampo, because an unrelated edit would then void every stamp and cache entry, and the done-when says an unrelated module must not. T-10415 (narrow the digest to decision logic) and T-10441 (key retries on tip plus reason) are related and still planned; this task widens the input set by module, not by function, and stays compatible with a later narrowing.
## Assumptions (confidence)
## Acceptance criteria
- [ ] Editing a module the pilot imports changes _code_digest and misses the verdict cache; editing an unrelated module does not — verify with `python3 plugin/tests/run.py test_lanepilot -k PilotDigestClosure`
- [ ] The pilot tests stay green — verify with `python3 plugin/tests/run.py test_lanepilot test_pilotsig test_lanepilot_trigger`
## Non-goals
## Approach (options → choice → why)
Option 1: ast-walk the import closure from lanepilot.py and pilotsig.py, hash the sorted module bytes in _code_digest, pass the digest into cache_key; likely outcome: edits to imported modules void stamps and miss the cache, unrelated edits do not, one small ast pass per process. Option 2: use-what-exists: reuse selfgate's module-load detection if it already computes an import closure; likely outcome: less new code, but it targets the guard and may not cover function-local imports. Option 3: do-less: add only the digest to cache_key and keep the two-file digest; fails if: an edit to claude, steer, auditrun or other imported modules still leaves stamps valid. Option 4: hash every module in plugin/lib/sampo; fails if: any unrelated edit voids all stamps and cached verdicts, the hit rate collapses, and the done-when's unrelated-edit case breaks. Choice 1 (80%): it is exact for the stated requirement and cheap, with the digest read once per process as today.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Tests first: PilotDigestClosure (an edit to an imported sampo module changes the digest and the cache_key; an edit to an unrelated module changes neither), red on trunk  <- CURRENT
2. [ ] Compute the transitive sampo import closure of lanepilot and pilotsig with ast (top-level and function-local imports), hash it in _code_digest, and add the digest to cache_key
3. [ ] Run test_lanepilot, test_pilotsig, test_lanepilot_trigger; record the closure size and digest cost
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k PilotDigestClosure` → ✗ exit 1 · run.py: no test matches test_lanepilot with -k PilotDigestClosure [ran] [world c30dcdb9a4] (2026-12-03T16:59:00Z)
## Log
- 2026-12-03T16:58:03Z created
## Follow-ups captured
