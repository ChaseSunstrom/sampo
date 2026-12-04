---
id: T-3778
type: FEATURE
tier: M
status: active
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-08T00:02:02Z
updated: 2026-12-04T01:08:43Z
builder: 2026-12-04T00:54:48Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|4374|1448734
lane: ~/.claude/foreman/.claude/worktrees/wf_6d4234eb-e87-129
lane_branch: worktree-wf_6d4234eb-e87-129
base: 52d370569bfbd8255ba6fb6153b03fd5a2ef6b4e
base_tree: 241c7cf1b43de099d5a28e5842588c15fa7dbaed
predict_minutes: 43
predict_attempts: 1
plan0_at: 2026-12-04T01:08:23Z
plan0_scope: []
base_note: Calibration: this plan states Choice 70% where FEATURE M closes (968) held on the first finish 96% of the time: 26 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
lane_started: 2026-12-04T01:08:43Z
---
# Classifier pipeline beside Louhi's decider (C19, C20, C21, C22, C35). Retrieve the k…
## Raw request
> FEATURE: Classifier pipeline beside Louhi's decider (C19, C20, C21, C22, C35). Retrieve the k nearest closed briefs (the T-2975 bge-m3 kNN), rerank them, hand the best as worked examples to the classifier, calibrate its abstain threshold from held-out rows, and on a thin margin cascade: three cheap samples voting, then a bigger model, logging every escalation. Route each stage by model purpose (T-3744). A deadline passes down every stage; without an embedder it falls back to today's path. DONE-WHEN: the louhi bench shows accuracy and abstain rate for retrieve+rerank+classify vs today's decider on the held-out split, and live use switches over only where it wins.
> CONTEXT: From T-3765's brainstorm (research note brainstorm-2026-11-07-ai-pipelines: 500 ideas, 40 grounded clusters). The user asked why Sampo never used embeddings or rerankers though its code names them as the upgrade, what to add beside the classifier, what else AI and pipelines could do, and for quality output without needing failures or feedback first. Every feature degrades cleanly without Ollama or a GPU, keeps hook latency budgets, and is eval-gated: switched on only where it measurably wins.
## Interpretation
Reading 1 (chosen): a new contestant for louhi's leave-one-project-out bench and its adopt gate, in a new module plugin/lib/sampo/louhi_pipeline.py: retrieve the k nearest closed briefs (louhi's own _bm25 and cosine over the cached bge-m3 vectors), rerank them, hand the best as worked examples to the classifier backend, calibrate the abstain threshold from held-out rows, and on a thin margin cascade (three cheap samples voting, then a bigger model) with every escalation logged, each stage routed by models.for_purpose, one deadline passed down, and with no embedder the BM25 path of today. Live use switches over only where the existing gate (louhi._gate, models.resolve_use) says it wins. Reading 2 (ruled out): build a general retrieval layer for every Sampo lookup site; that is T-3761 and its children T-10499, T-10500, T-10503, which this task does not wait for because the classifier uses louhi's own retrieval helpers. Reading 3 (ruled out): train a new classifier model; the request says to use the existing backends as classifiers with worked examples.
## Assumptions (confidence)
## Acceptance criteria
- [ ] retrieve+rerank gives the worked examples: the k nearest train briefs by BM25 (and by cosine when an embedder answers, fused), reranked by a reranker profile chosen with models.for_purpose('rerank') when one answers, else by the fused order, and with no embedder or a failing one it returns the BM25 order without raising — verify with `python3 plugin/tests/run.py test_louhi_pipeline -k Retrieve`
- [ ] the classifier prompt carries the best examples as worked examples with their labels, and the abstain threshold is calibrated from held-out rows so the calibrated one gives accuracy on the answered rows at least the fixed 0.8 threshold on a fixture — verify with `python3 plugin/tests/run.py test_louhi_pipeline -k Calibrate`
- [ ] a thin margin cascades: three cheap samples vote, a majority answers, else the bigger model answers, every escalation appends one row naming the stage and why, a deadline passed in stops the next stage and falls back to the path, and each stage's profile is chosen by purpose — verify with `python3 plugin/tests/run.py test_louhi_pipeline -k Cascade`
- [ ] the pipeline is a loo_models contestant: the bench rows show accuracy and abstain rate for it beside today's path, majority and BM25 on the held-out split, and adoption comes only from the existing gate, so a pipeline that loses on one project is not adopted and live use stays on the path — verify with `python3 plugin/tests/run.py test_louhi_pipeline -k Bench`
- [ ] the existing louhi paths are unchanged — verify with `python3 plugin/tests/run.py test_louhi_models`
## Non-goals
## Approach (options → choice → why)
Option 1: a new louhi_pipeline.py holding retrieve, rerank, examples prompt, calibrate, cascade and a make(train, use) contestant that plugs into loo_models(contestants=...), tests with fake embedder, fake reranker and fake backends (no model here); likely outcome: the bench prints accuracy and abstain rate for retrieve+rerank+classify beside the majority, BM25 vote and today's path on the held-out split, and the gate decides adoption. Option 2: use-what-exists: only extend _bm25_vote with a larger k and a calibrated threshold; likely outcome: tiny, but there is no rerank, no worked-example classifier and no cascade, so most of the request is unmet. Option 3: do-less: calibrate only the abstain threshold on the existing bench; fails if: the request names rerank, examples, cascade and escalation logging, so four of its five parts would be missing. Option 4: wait for T-10499 and build on its retrieval.py; fails if: that task is unlanded and this one would block for days on a seam it only needs a small part of. Choice 1 (70%): self-contained module over louhi's own helpers, plugging into the existing contestant interface so the gate and fallback are reused, not rebuilt.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Test-first: plugin/tests/test_louhi_pipeline.py with classes Retrieve, Calibrate, Cascade and Bench using a fake embedder, fake reranker and fake classifier backends (no model, no network), all red  <- CURRENT
2. [ ] Write plugin/lib/sampo/louhi_pipeline.py: retrieve (louhi._bm25, cached cosine vectors, rank fusion, optional rerank by purpose with BM25 fallback), the worked-example prompt, calibrate (threshold from held-out rows), cascade (three cheap samples then a bigger model, an escalation log row each, one deadline passed down)
3. [ ] Plug the pipeline into louhi.loo_models as a contestant and the models bench arm as rows, reusing _gate and resolve_use so adoption and fallback stay the one rule; add a docs map line and CHANGELOG line; run test_louhi_pipeline, test_louhi_models, test_louhi
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_louhi_pipeline -k Retrieve` → ✗ exit 1 · run.py: no test matches test_louhi_pipeline with -k Retrieve [ran] [world c30dcdb9a4] (2026-12-03T19:08:46Z)
- (ac 2) `python3 plugin/tests/run.py test_louhi_pipeline -k Calibrate` → ✗ exit 1 · run.py: no test matches test_louhi_pipeline with -k Calibrate [ran] [world c30dcdb9a4] (2026-12-03T19:08:46Z)
- (ac 3) `python3 plugin/tests/run.py test_louhi_pipeline -k Cascade` → ✗ exit 1 · run.py: no test matches test_louhi_pipeline with -k Cascade [ran] [world c30dcdb9a4] (2026-12-03T19:08:46Z)
- (ac 4) `python3 plugin/tests/run.py test_louhi_pipeline -k Bench` → ✗ exit 1 · run.py: no test matches test_louhi_pipeline with -k Bench [ran] [world c30dcdb9a4] (2026-12-03T19:08:46Z)
- (ac 1) `python3 plugin/tests/run.py test_louhi_pipeline -k Retrieve` → ✗ exit 1 · run.py: no test matches test_louhi_pipeline with -k Retrieve [ran] [world c30dcdb9a4] (2026-12-04T00:54:23Z)
- (ac 2) `python3 plugin/tests/run.py test_louhi_pipeline -k Calibrate` → ✗ exit 1 · run.py: no test matches test_louhi_pipeline with -k Calibrate [ran] [world c30dcdb9a4] (2026-12-04T00:54:23Z)
- (ac 3) `python3 plugin/tests/run.py test_louhi_pipeline -k Cascade` → ✗ exit 1 · run.py: no test matches test_louhi_pipeline with -k Cascade [ran] [world c30dcdb9a4] (2026-12-04T00:54:23Z)
- (ac 4) `python3 plugin/tests/run.py test_louhi_pipeline -k Bench` → ✗ exit 1 · run.py: no test matches test_louhi_pipeline with -k Bench [ran] [world c30dcdb9a4] (2026-12-04T00:54:23Z)
## Log
- 2026-11-08T00:02:02Z created
- 2026-12-04T00:54:48Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3778.builder.md
- 2026-12-04T01:08:23Z focused
- 2026-12-04T01:08:23Z predicted from its closes: 43 min, 1 attempt(s)
- 2026-12-04T01:08:38Z focused
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3761 [FEATURE L, blocked, 5 steps] Semantic retrieval across Sampo: embeddings plus a reranker wherever Sampo looks things…
- T-3781 [PERFORMANCE M, planned, 4 steps] Per-turn context packer (C08, C12). Hook context is cut by plain truncation at the…
- T-6688 [FEATURE L, blocked, 5 steps] Batch: Pre-show critic from the user's own ste…; 'Would Sampo have caught it' exam (C18)…; FEATURE: an overseer keeps t…
- decision 2026-11-08: Slate from 500 ideas / 40 grounded clusters (research note brainstorm-2026-11-07-ai-pipelines; checklist page https://claude.ai/artifact/6ng8Pe7f2dT…
