---
id: T-10499
type: FEATURE
tier: M
status: active
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T19:02:33Z
updated: 2026-12-04T01:07:26Z
asked: derived
builder: 2026-12-04T00:45:51Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|4374|1448734
lane: ~/.claude/foreman/.claude/worktrees/wf_6d4234eb-e87-122
lane_branch: worktree-wf_6d4234eb-e87-122
base: 52d370569bfbd8255ba6fb6153b03fd5a2ef6b4e
base_tree: 241c7cf1b43de099d5a28e5842588c15fa7dbaed
predict_minutes: 43
predict_attempts: 1
plan0_at: 2026-12-04T01:01:19Z
plan0_scope: []
lane_started: 2026-12-04T01:01:37Z
---
# Retrieval layer: hybrid BM25 plus embedder lookup with hash-cached vectors, rerank and BM25 fallback (T-3761 part 1)
## Raw request
> Retrieval layer: hybrid BM25 plus embedder lookup with hash-cached vectors, rerank and BM25 fallback (T-3761 part 1)
## Interpretation
Reading 1 (chosen): part 1 of the semantic retrieval request (T-3761) is the shared seam only: plugin/lib/sampo/retrieval.py with lookup(corpus, query, docs, k), hybrid BM25 plus cosine fused by reciprocal rank, an optional rerank of the top 20, hash-keyed vector cache, BM25 alone as the fallback, tested with a fake embedder so it passes with no model here. Reading 2 (ruled out): also switch recall, which and callcards over now, because the request says eval-gated and the eval is part 2; switching blind would add latency and risk quality.
## Assumptions (confidence)
## Acceptance criteria
- [ ] lookup() in plugin/lib/sampo/retrieval.py ranks by BM25 alone when no embedder answers, fuses BM25 and cosine by reciprocal rank when one does, reranks the top 20 when a reranker answers, and a failing embedder or reranker falls back without raising — verify with `python3 plugin/tests/run.py test_retrieval -k Layer`
- [ ] vectors are cached by content hash and model name so an unchanged document is embedded once and an edited one again, and a sensitive project's texts are embedded only on a loopback profile and screened before the cache is written — verify with `python3 plugin/tests/run.py test_retrieval -k Cache`
## Non-goals
## Approach (options → choice → why)
Option 1: new retrieval.py using recall._tokens for the BM25 and models.embed for vectors; likely outcome: small, testable seam each site can adopt later. Option 2: use-what-exists: reuse louhi._bm25 and its bench embedding code directly; likely outcome: less new code, but louhi is a vote-and-abstain decider tied to training splits, so every site would couple to its data shapes. Option 3: do-less: BM25 plus cosine with no rerank and no cache; fails if: the request asks for incremental vectors by content hash and a reranker option, so each caller would re-embed per call and cost latency. Option 4: a resident broker on a unix socket; fails if: it needs a live model and long-running process that tests here cannot run, and the request's own capture T-3782 defers it. Choice 1 (80%): the seam with cache and rerank behind switches, fake embedder tests.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Test-first: plugin/tests/test_retrieval.py classes Layer and Cache with a fake embedder and fake reranker (no model, no network), red
2. [ ] Write retrieval.py: lookup(corpus, query, docs, k) with BM25 from recall._tokens, cosine over models.embed vectors, reciprocal-rank fusion, optional top-20 rerank, BM25-only fallback  <- CURRENT
3. [ ] Content-hash vector cache under the project state dir (key holds the model name), loopback-only and screened for a sensitive project; run test_retrieval, test_recall, test_louhi
## Resume here
<!-- auto -->
- 2026-12-04T01:07:26Z step 2/3: Write retrieval.py: lookup(corpus, query, docs, k) with BM25 from recall._tokens, cosine over models.embed vectors, reciprocal-rank fusion, optional top-20 rerank, BM25-only fallback
- git: worktree-wf_6d4234eb-e87-122; 4 uncommitted: docs/map/files-lib-3.md, plugin/lib/fmretrieval.py, plugin/lib/sampo/retrieval.py, plugin/tests/test_retrieval.py
- touched since last checkpoint: plugin/lib/sampo/retrieval.py, plugin/tests/test_retrieval.py, plugin/lib/fmretrieval.py, docs/map/files-lib-3.md
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_retrieval -k Layer` → ✗ exit 1 · run.py: no test matches test_retrieval with -k Layer [ran] [world c30dcdb9a4] (2026-12-03T19:03:37Z)
- (ac 2) `python3 plugin/tests/run.py test_retrieval -k Cache` → ✗ exit 1 · run.py: no test matches test_retrieval with -k Cache [ran] [world c30dcdb9a4] (2026-12-03T19:03:37Z)
- (ac 1) `python3 plugin/tests/run.py test_retrieval -k Layer` → ✗ exit 1 · run.py: no test matches test_retrieval with -k Layer [ran] [world c30dcdb9a4] (2026-12-04T00:45:25Z)
- (ac 2) `python3 plugin/tests/run.py test_retrieval -k Cache` → ✗ exit 1 · run.py: no test matches test_retrieval with -k Cache [ran] [world c30dcdb9a4] (2026-12-04T00:45:25Z)
- (ac 2) `nice -n 15 python3 plugin/tests/run.py test_retrieval -k Cache` → ✗ exit 1 · Ran 16 tests in 2.8s (1 jobs, 16 at a time; slowest: Cache 0s; cpu 1.5 s) / FAILED (1 classes: test_retrieval.Cache) [ran] [tree a4793eeea062] [world c30dcdb9a4] (2026-12-04T01:06:29Z)
## Log
- 2026-12-03T19:02:33Z created
- 2026-12-04T00:45:51Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-10499.builder.md
- 2026-12-04T01:01:19Z focused
- 2026-12-04T01:01:19Z predicted from its closes: 43 min, 1 attempt(s)
- 2026-12-04T01:01:32Z focused
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3761 [FEATURE L, blocked, 5 steps] Semantic retrieval across Sampo: embeddings plus a reranker wherever Sampo looks things…
- T-10500 [FEATURE M, planned, 3 steps] Retrieval replay eval and site gate: score BM25, embedders, hybrid, hybrid+rerank on Sampo's own history (T-3761 part 2)
- T-3778 [FEATURE M, planned, 3 steps] Classifier pipeline beside Louhi's decider (C19, C20, C21, C22, C35). Retrieve the k…
- decision 2026-11-05: [costly] Parked T-3006 at a one-way, ambiguous step: failing tests with a fake model: the state message, the deliberate trigger, the check-before-ed…
