---
id: T-10500
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: [T-10499]
source: discovered
created: 2026-12-03T19:02:44Z
updated: 2026-12-03T19:03:22Z
asked: derived
---
# Retrieval replay eval and site gate: score BM25, embedders, hybrid, hybrid+rerank on Sampo's own history (T-3761 part 2)
## Raw request
> Retrieval replay eval and site gate: score BM25, embedders, hybrid, hybrid+rerank on Sampo's own history (T-3761 part 2)
## Interpretation
Reading 1 (chosen): part 2 of T-3761 is the eval that gates every later switch: retrieval.replay scores BM25, each embedder, hybrid and hybrid+rerank on Sampo's own history (recall hits later used, duplicates later merged, which-verb queries and the verb run next) and retrieval.wins(report, site) answers whether a site may switch; tested on a fixture history with a fake embedder. Reading 2 (ruled out): run it live against bge-m3, qwen3-embedding and nomic here, because no model may run on this machine for the build and the numbers need the user's models; the harness is the deliverable, the live run is a follow-up.
## Assumptions (confidence)
## Acceptance criteria
- [ ] the replay eval scores BM25, each embedder, hybrid and hybrid+rerank on queries and the documents later used, from a fixture history, and reports hit@k and MRR per arm with the winner named — verify with `python3 plugin/tests/run.py test_retrieval -k Replay`
- [ ] retrieval.wins(report, site) is true only when an arm beats BM25 on hit@k and MRR by the margin, so no lookup site switches without a measured win and recall, which and callcards stay lexical today — verify with `python3 plugin/tests/run.py test_retrieval -k Gate`
## Non-goals
## Approach (options → choice → why)
Option 1: replay and wins() in retrieval.py over the lookup seam from T-10499, reading history from the task store and recall; likely outcome: one command prints hit@k and MRR per arm and a gate each site reads. Option 2: use-what-exists: extend louhi's retrieval bench (T-2975, 1,585 train / 200 held out) with the new arms; likely outcome: real data, but it measures a class vote not document lookup, so recall and which hits are not scored. Option 3: do-less: only hit@k on one corpus; fails if: the request names several lookup sites with different query shapes, so one corpus cannot decide each site. Option 4: gate with a fixed margin and no per-site report; fails if: a win on inbox dedupe would license recall, whose queries differ. Choice 1 (70%): per-site replay with a margin test, fixture-tested.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Test-first: classes Replay and Gate in plugin/tests/test_retrieval.py with a fixture history and fake embedder, red  <- CURRENT
2. [ ] Add retrieval.replay over recall hits later used, duplicates later merged, which-verb queries and the verb run next; print hit@k and MRR per arm with the winner
3. [ ] Add retrieval.wins(report, site) and capture one follow-up per other site (recall, which, callcards.rank, Solved-before hints, lib card choice, find --rank) with --source discovered
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T19:02:44Z created
- 2026-12-03T19:02:56Z set depends_on=['T-10499']
## Follow-ups captured
