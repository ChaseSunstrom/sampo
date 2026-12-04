---
id: T-6704
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/agents/fm-builder.md, docs/map/ops-3.md, CHANGELOG.md, plugin/lib/sampo/cli.py, plugin/lib/sampo/serve.py, plugin/tests/test_docs.py, plugin/tests/test_cli.py, plugin/tests/test_lane_train.py, plugin/tests/test_serve.py, plugin/lib/sampo/board.py, plugin/tests/test_board.py]
depends_on: []
source: discovered
created: 2026-11-26T01:50:34Z
updated: 2026-12-01T03:56:10Z
asked: derived
batch: [T-3946, T-4372, T-4376, T-4725, T-4784, T-4904, T-4963, T-5693]
inferred_deps: [T-3811, T-4865]
inferred_why: T-3811: named in its request; T-4865: named in its request
---
# Batch: The board.collect docstring "as the boa…; Add a red-path test that records real e…; docs/map/ops-3.md` and `SCAF…
## Raw request
> T-3946: the board.collect docstring "as the board always did" is false. The `_KEYED` cache has no eviction. The hidden-stream test is string-match only
> (noticed by an agent; research T-3811-review)
> T-4372: add a red-path test that records real evidence; change fm-builder.md:29 to use `--hold
> (noticed by an agent; research T-4286-review)
> T-4376: docs/map/ops-3.md` and `SCAFFOLDS` name `Session.*` while the class is `Run`; check that an alias exists
> (noticed by an agent; research T-4357-review)
> T-4725: docs/map` and the CHANGELOG have no T-4717 line
> (noticed by an agent; research T-4717-review)
> T-4784: - `sampo check rm` and `add` (cli.py:5814-5831) show no lane or builder guard. If a builder session can run it, the project can be un-gated
> (noticed by an agent; research T-4756-review)
> T-4904: - No test covers the board.js sampo-panel stat
> (noticed by an agent; research T-4665-review)
> T-4963: guard hand `sampo lane train` and `sampo lane merge` with the same hold; add a test that an accept finishing mid-land re-admits a held lane
> (noticed by an agent; research T-4767-review)
> T-5693: - `serve._integrate_lane` (`fm run`) merges unchecked lanes with no affected-check hold
> (noticed by an agent; research T-4865-review)
## Interpretation
Eight small members, all noticed by an agent in research, in four areas. (a) T-3946 and T-4904: the board.collect docstring claims 'as the board always did' but is false; the cache has no eviction (plugin/lib/sampo/board.py:727 collect); the hidden-stream test only string-matches; no test covers the sampo stat in the board panel. (b) T-4372 and T-4376 and T-4725: a red-path test must record real evidence and fm-builder.md:29 should use --hold (plugin/agents/fm-builder.md); docs/map/ops-3.md and SCAFFOLDS name Session.* while the class is Run; docs/map and the CHANGELOG lack the T-4717 line. (c) T-4784 and T-4963: 'sampo check rm' and 'add' have no lane or builder guard, and 'lane train' and 'lane merge' lack the same hold that the other land verbs have. (d) T-5693: serve._integrate_lane (plugin/lib/sampo/serve.py:2636) merges unchecked lanes with no affected-check hold. Reading 1 (chosen): one batch, one plan read, one gate run, one review; each member is a small local fix with a test in its owning module. Reading 2 (ruled out): one harness for all eight; ruled out because the members are unrelated and the harness would outgrow the batch.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-3946 and T-4904: the board cache has an eviction bound, the hidden-stream test reads real output, and the stat panel has a test — verify with `python3 plugin/tests/run.py test_board`
- [ ] T-4372 and T-4376 and T-4725: fm-builder.md uses the hold, ops-3 names Run, and the CHANGELOG has the T-4717 line — verify with `python3 plugin/tests/run.py test_docs`
- [ ] T-4784 and T-4963: check rm and add are guarded for lane and builder sessions, and lane train and lane merge take the same hold — verify with `python3 plugin/tests/run.py test_cli test_lane_train`
- [ ] T-5693: serve._integrate_lane runs the affected check before merging an unchecked lane — verify with `python3 plugin/tests/run.py test_serve -k Integrate`
## Non-goals
## Approach (options → choice → why)
1. use what exists: each fix goes in its owning module with a test beside its neighbours (test_board, test_docs, test_cli, test_lane_train, test_serve); fails if: an owning module has no fixture for the case, then the test drives the public function. 2. one shared guard helper for every mutating verb; likely outcome: a broad change to cli.py and lanes that touches every verb's tests. 3. do less: fix the docs and docstring members only and leave the guards for a later batch; likely outcome: an unguarded check rm and an unheld merge remain. Choice 1 (80%): each member is local, and the guards reuse the existing hold that the land verbs already take.
## Risks and rollback
A guard on check rm or add can block a legitimate builder step: keep the guard to lane and builder sessions only. An affected-check hold in serve._integrate_lane slows the fm run path: the hold reads the affected map and adds no subprocess. The eviction bound on the board cache must not drop a live key.
## Execution prompt
## Steps
1. [ ] T-3946 and T-4904 red-first: cache-eviction, real-output and stat-panel cases in plugin/tests/test_board.py; fix the cache bound and docstring in plugin/lib/sampo/board.py collect.  <- CURRENT
2. [ ] T-4372 and T-4376 and T-4725 red-first: cases in plugin/tests/test_docs.py; edit plugin/agents/fm-builder.md line 29, docs/map/ops-3.md and CHANGELOG.md.
3. [ ] T-4784 and T-4963 red-first: a guard case in plugin/tests/test_cli.py and a hold case in plugin/tests/test_lane_train.py; add the guard in plugin/lib/sampo/cli.py (the check rm and add verbs, cited at 5814-5831 and to be confirmed) and the same hold to lane train and lane merge.
4. [ ] T-5693 red-first: an Integrate case in plugin/tests/test_serve.py; add the affected-check hold in plugin/lib/sampo/serve.py _integrate_lane (2636) before the merge.
5. [ ] Run only the new cases per step; the full gates and the review run once at close.
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:50:34Z created
- 2026-12-01T03:55:35Z set scope=['plugin/agents/fm-builder.md', 'docs/map/ops-3.md', 'CHANGELOG.md', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/serve.py', 'plugin/tests/test_docs.py', 'plugin/tests/test_cli.py', 'plugin/tests/test_lane_train.py', 'plugin/tests/test_serve.py']
- 2026-12-01T03:56:10Z set scope=['plugin/agents/fm-builder.md', 'docs/map/ops-3.md', 'CHANGELOG.md', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/serve.py', 'plugin/tests/test_docs.py', 'plugin/tests/test_cli.py', 'plugin/tests/test_lane_train.py', 'plugin/tests/test_serve.py', 'plugin/lib/sampo/board.py', 'plugin/tests/test_board.py']
## Follow-ups captured
