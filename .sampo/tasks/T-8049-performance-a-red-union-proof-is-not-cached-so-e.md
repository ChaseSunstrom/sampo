---
id: T-8049
type: PERFORMANCE
tier: S
status: planned
priority: normal
scope: [plugin/lib/sampo/train.py]
depends_on: []
source: discovered
created: 2026-11-29T14:53:04Z
updated: 2026-12-03T08:01:30Z
asked: derived
---
# PERFORMANCE: a red union proof is not cached, so each build reruns it up to 3 x 900 s;…
## Raw request
> PERFORMANCE: a red union proof is not cached, so each build reruns it up to 3 x 900 s; cache the red answer per (lane, merged tree) for the land's life (T-5937 review)
## Interpretation
Reading 1 (chosen): train._proved (plugin/lib/sampo/train.py ~810) caches only a green union proof in _UNION_PROOFS; make it also keep a red answer that names failing test classes (why starts with 'failing '), keyed as today by (project dir, merged tree sha, files), so a rebuild of the same merged tree (first build, each bisection rebuild, batch check) does not rerun up to 3 x 900 s. The merged tree sha already identifies lane + merge. Reading 2 (ruled out): a persistent on-disk cache across lands, because the request says for the land's life, and the dict is per process. Timeouts, 'ran none' and bare exit-code reds stay uncached, because the existing docstring says a busy machine can cause those.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a red union proof naming failing classes is run once across repeated builds of the same merged tree, while a timeout answer is still proved again — verify with `python3 plugin/tests/run.py test_train -k RedUnionProofCache`
## Non-goals
## Approach (options → choice → why)
Option 1: in _proved, store the answer when it is '' or starts with 'failing ' (a red named by test class that already survived the rerun and the base check); update the docstring and the 256-entry cap stays. likely outcome: red lane rebuilds skip the proof, one test flips. Option 2: use-what-exists: reuse the existing _UNION_PROOFS dict and key, no new structure. likely outcome: same as option 1, which is this. Option 3: do-less: leave as is. fails if: the lane is parked red and each bisection rebuild reruns 3 x 900 s, the reported cost. Option 4: cache every non-empty answer including timeouts. fails if: a timeout on a busy machine then parks the lane for the whole land though a rerun would pass. Choice 1 (90%): smallest change on the existing cache; green-only rule relaxed only for a deterministic named-class red.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Test first: add a NEW class RedUnionProofCache in plugin/tests/test_train.py (next to InsertionUnionLib, reusing its fixtures, e.g. as a subclass) with test_a_named_class_red_is_proved_once_per_merged_tree (_union_proof mocked to 'failing t.A', 2 builds via _merge_in, assert 1 proof call and the lane logged left out both times) and test_a_timeout_red_is_proved_again (mocked 'their tests timed out', 2 calls). Run python3 plugin/tests/run.py test_train -k RedUnionProofCache red.  <- CURRENT
2. [ ] In InsertionUnionLib.test_a_rebuild_reuses_the_proof_of_a_union_it_already_made change the red half (assert len(red)==2 'a red union is proved again') to the new rule, or move it into the new class.
3. [ ] In plugin/lib/sampo/train.py _proved: cache when the answer is '' or starts with 'failing ', keep the 256-entry eviction and the clean/_Lost handling; update the _proved and _UNION_PROOFS comments. Run test_train -k RedUnionProofCache and -k InsertionUnionLib green, then sampo check --affected.
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_train -k RedUnionProofCache` → ✗ exit 1 · run.py: no test matches test_train with -k RedUnionProofCache [ran] [world c30dcdb9a4] (2026-12-03T08:01:30Z)
## Log
- 2026-11-29T14:53:04Z created
## Follow-ups captured
