---
id: T-3761
type: FEATURE
tier: L
status: blocked
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-07T23:19:24Z
updated: 2026-12-04T00:57:22Z
---
# Semantic retrieval across Sampo: embeddings plus a reranker wherever Sampo looks things…
## Raw request
> FEATURE: semantic retrieval across Sampo: embeddings plus a reranker wherever Sampo looks things up, eval-gated. User 2026-11-07: 'does sampo not natively use embedding/reranking models either? won't those help massively with the performance/quality of sampo?' Today only Louhi's retrieval decider (T-2975, bge-m3 kNN), moonscale's dedupe and the embedder bench use embeddings; recall (lessons, decisions, research: BM25), which (verb lookup), callcards.rank (idf cosine), the 'Solved before' hints, lib card choice, find --rank and capture's duplicate check are all lexical, each with a ponytail note naming synonyms as the ceiling; no reranker exists. Build: one retrieval layer (hybrid BM25 + local embedder, vectors cached incrementally by content hash; optional cross-encoder rerank of the top 20 via llama-server --reranking, e.g. bge-reranker-v2-m3 or Qwen3-Reranker) with BM25 alone as the fallback when no embedder answers (CC plugin parity: nothing breaks without Ollama or a GPU; hooks keep their latency budget). First an eval from Sampo's own history (which recall hits were used, duplicates later merged, which-verb queries and the verb run next, card picks that held) scoring BM25 vs bge-m3 / qwen3-embedding:8b / nomic vs hybrid vs hybrid+rerank; switch each site over only where it wins, with the numbers. Inbox dedupe (325 items) is the first consumer.
## Interpretation
Reading 1 (chosen): build the one retrieval layer the request names, as a first slice that ships and is measurable: a new module plugin/lib/sampo/retrieval.py with lookup(corpus, query, docs, k) doing hybrid BM25 (recall's tokens and formula) plus cosine over a local embedder (models.embed through models.embedding_profiles), fused by reciprocal rank, vectors cached incrementally by content hash, an optional cross-encoder rerank of the top 20 through a llama-server /rerank endpoint, and BM25 alone whenever no embedder or reranker answers (nothing breaks without Ollama or a GPU, hooks never call it); a replay eval built from Sampo's own history that scores BM25 vs each embedder vs hybrid vs hybrid+rerank and prints numbers; vectors of a sensitive project stay on loopback and are screened before disk; and the inbox near-duplicate check (cli.py near-duplicate shadow, T-1662) as the first consumer, shadow-only until the eval says it wins. The remaining sites (recall, which, callcards.rank, Solved-before hints, lib card choice, find --rank) switch over one at a time only where the replay wins, each captured as its own follow-up. Reading 2 (ruled out): switch every lookup site to embeddings in one task, because the request itself says eval-gated and switch each site only where it wins with numbers; a blind switch would add latency to hook paths and cannot be judged before the eval exists. The resident embed/rerank broker (C07) is also ruled out: its own capture T-3782 says later, when latency binds. The user's later question about multi-machine and organization features is a different subsystem and not part of this request.
## Assumptions (confidence)
## Acceptance criteria
- [ ] lookup() ranks by BM25 alone when no embedder answers, fuses BM25 and cosine by reciprocal rank when one does, reranks the top 20 when a reranker answers, and a failing embedder or reranker falls back without raising — verify with `python3 plugin/tests/run.py test_retrieval -k Layer`
- [ ] vectors are cached by content hash so an unchanged document is embedded once and an edited one again, and a sensitive project's texts are embedded only on a loopback profile and screened before the cache is written — verify with `python3 plugin/tests/run.py test_retrieval -k Cache`
- [ ] the replay eval scores BM25, each embedder, hybrid and hybrid+rerank on queries and the documents later used, from a fixture history, and reports hit@k and MRR per arm with the winner named — verify with `python3 plugin/tests/run.py test_retrieval -k Replay`
- [ ] the inbox near-duplicate check runs the hybrid arm in shadow beside the lexical one, records both, and changes no decision while shadowed — verify with `python3 plugin/tests/run.py test_retrieval -k InboxDedupe`
- [ ] embeddings and the reranker switch a lookup site over only where the replay shows a quality win: retrieval.wins(report, site) is true only when an arm beats BM25 on hit@k and MRR by the margin, and no site switches without it, so recall, which and callcards stay lexical today — verify with `python3 plugin/tests/run.py test_retrieval -k Gate`
## Non-goals
## Approach (options → choice → why)
Option 1: new retrieval.py seam plus replay eval plus inbox-dedupe shadow consumer, fake-embedder tests so it all passes with no model here; likely outcome: the layer and the numbers exist, one site wired in shadow, other sites follow on evidence. Option 2: use-what-exists: extend louhi._bm25 and its bench (T-2975 bge-m3 kNN) into the shared layer instead of a new module; likely outcome: reuses tested BM25 and bench code, but louhi is a vote-and-abstain decider with training splits, so bending it into a generic lookup couples every site to louhi and its bench data shapes. Option 3: do-less: only add a cosine arm to the inbox dedupe in cli.py; fails if: the request asks for one layer reusable by recall, which, callcards and lib, so a one-off arm is rebuilt for each site and never gets the shared cache, fallback or eval. Option 4: build the full broker plus rerank service plus all-site switch at once; fails if: it needs a live model and GPU that tests here cannot run, nothing can be eval-gated, and a hook path would gain latency. Choice 1 (75%): a small shared seam that borrows louhi's BM25 formula via recall's tokens, tested here with a fake embedder, so each later site switches on its own measured win.
## Risks and rollback
Risk: a model call on a hook path adds latency; lookup is never called from a hook, only from verbs, and the embedder has a short timeout then BM25 alone. Risk: vectors of a sensitive project leave the box; only loopback profiles embed it and texts are screened before the cache is written. Risk: a stale cache after an embedder swap; the cache key holds the model name. Rollback: the inbox arm is shadow only, so removing retrieval.py and its one call in cli.py restores today's behaviour; no state format changes.
## Execution prompt
## Steps
1. [ ] Test-first: add plugin/tests/test_retrieval.py with classes Layer, Cache, Replay and InboxDedupe using a fake embedder and fake reranker (no model, no network), all red  <- CURRENT
2. [ ] Write plugin/lib/sampo/retrieval.py: lookup(corpus, query, docs, k), BM25 from recall._tokens, cosine over models.embed vectors, reciprocal-rank fusion, optional rerank of the top 20, BM25-only fallback, content-hash vector cache under the project state dir, loopback-only and screened for a sensitive project
3. [ ] Add the replay eval (retrieval.replay) over Sampo's own history: recall hits later used, duplicates later merged, which-verb queries and the verb run next; print hit@k and MRR per arm with the winner
4. [ ] Wire the cosine arm into the inbox near-duplicate shadow in cli.py (T-1662 check) as shadow only; capture one follow-up task per other site (recall, which, callcards.rank, Solved-before hints, lib card choice, find --rank) with --source discovered
5. [ ] Run the four criteria, then python3 plugin/tests/run.py test_recall and test_louhi to confirm the lexical paths are unchanged; add a docs map line and CHANGELOG line
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-07T23:19:24Z created
- 2026-11-07T23:19:30Z set tier=L
- 2026-11-08T00:02:19Z T-3765 brainstorm folds in: C03 replay bench of real past lookups (lexical vs embed vs hybrid+rerank), C04 one lookup(corpus, query) seam with a shadow ledger (shadow_uses, models.py:1584), C05 rerank stage (RRF of BM25+cosine, then a cross-encoder on the top 20), C06 embed at write time, C13 MUST: vectors of a sensitive project never leave loopback and are screened before disk, C26 inbox dedupe as first consumer (cosine arm in the cli.py:337 near-duplicate shadow). Catalogue: research note brainstorm-2026-11-07-ai-pipelines
- 2026-12-03T19:02:57Z split: umbrella; M children T-10499 (layer), T-10500 (replay and gate), T-10503 (inbox shadow); T-3761 closes when all three land
- 2026-12-04T00:57:22Z blocked: split into M children T-10499 (layer), T-10500 (replay and gate), T-10503 (inbox shadow); T-10499 is building in the user wave; the parent closes when its children land
## Follow-ups captured
