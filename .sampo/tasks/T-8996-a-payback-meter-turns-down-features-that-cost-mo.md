---
id: T-8996
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-30T18:41:19Z
updated: 2026-12-04T00:57:50Z
asked: verbatim
rival_at: 2026-12-03T19:11:47Z
rival_split: true
builder: 2026-12-04T00:57:50Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|4374|1448734
---
# A payback meter turns down features that cost more than they save; an exact cache…
## Raw request
> FEATURE: A payback meter turns down features that cost more than they save; an exact cache answers repeated model calls
> CONTEXT: The user, 2026-11-30: "super research/brainstorm how we can super improve the intelligence/quality of sampo, without increasing cost or reducing efficiency/performance, etc. to be way smarter than frontier models like opus and fable, with local models like [a 27B model on the LAN box], for example". Brainstorm T-8878 (research note brainstorm-20261130-intelligence): 444 ideas in 26 clusters, every cluster grounded in the code. A 27B model beats a frontier model only on narrow, checkable work, through verifiers, selection among samples, test-time compute spent where candidates disagree, and learning from the ledger; these tasks build those levers. Every task holds cost flat or lower and adds nothing to a train's or lane's critical path. Local models stay on shadow lanes and idle work under T-8197's duty cap until shadow parity and speed match.
> CONTEXT: Grounding: budget.py (about lines 26 and 368), targets.py (575) and bench.py (1052) measure spend, but nothing weighs a feature's cost against what it saved (fix rounds avoided, reviews skipped, first passes gained); callcards.py (746-754) caches cards only; T-6044's verdict cache has the key gap T-6094 names. Missing: (1) per feature (each review lens, shadow lanes, cards, pre-review, the distinguishing step), its USD and minutes against the outcomes it changed, from the ledger; a feature whose 14-day payback is negative drops to its cheapest setting and the report says so; (2) an exact cache for Sampo-made model calls that are deterministic (same model, prompt hash, input files' blob hashes), with a size cap and an expiry; (3) fold in T-6094's verdict cache key fix and close T-6094 with this task. The provider batch API is out: Sampo's model calls are Claude Code sessions, and every feature must work in both harnesses.
> DONE-WHEN: a feature with negative payback is turned down and reported :: python3 plugin/tests/run.py test_budget -k payback
> DONE-WHEN: a repeated deterministic call is answered from the cache, and a changed input file misses it :: python3 plugin/tests/run.py test_callcards -k response_cache
> DONE-WHEN: the verdict cache key includes the review context T-6094 names :: python3 plugin/tests/run.py test_lanepilot -k verdict_key_context
## Interpretation
Reading 1 (chosen): two levers that hold cost flat or lower. (a) A payback meter in budget.py: for each optional feature that spends model money (review lenses, shadow lanes, cards, pre-review, the distinguishing step) it sums the feature's USD and minutes from state/spend.jsonl over 14 days and the outcomes it changed from the ledger (fix rounds avoided, reviews skipped, first passes gained), prices those outcomes in USD, and a feature with negative payback is turned down to its cheapest setting and `sampo budget` says so; a feature with too little data is never turned down. (b) An exact response cache for Sampo-made deterministic model calls (same model profile, prompt hash, blob hashes of the input files) with a size cap and an expiry, wrapped around models.complete so every caller and both harnesses get it; a changed input file misses it. The third item, T-6094 verdict cache key (merge-base or context hash), is also a member of batch T-8620 (T-8607, T-6094): the builder reads T-8620 first and adds only what it lacks, with the verdict_key_context test, so the two do not duplicate. Reading 2 (ruled out): also use the provider batch API for repeated calls; ruled out by the request itself, since Sampo's model calls are Claude Code sessions and every feature must work in both harnesses. Reading 3 (ruled out): a cache for the claude CLI sessions' answers; they are not deterministic, so only profile calls with temperature 0 style determinism and an explicit deterministic flag are cached.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a feature with negative 14-day payback is turned down to its cheapest setting and `sampo budget` reports it, a feature with positive or too-little data is not — verify with `python3 plugin/tests/run.py test_budget -k payback`
- [ ] a repeated deterministic model call is answered from the response cache with no second call and a changed input file's blob hash misses it, and the cache honors its size cap and expiry — verify with `python3 plugin/tests/run.py test_callcards -k response_cache`
- [ ] the verdict cache key includes the review context T-6094 names (merge-base sha or context hash for the adversary lens), and an all-cache-hit ok review passes sampo lane accept — verify with `python3 plugin/tests/run.py test_lanepilot -k verdict_key_context`
## Non-goals
## Approach (options → choice → why)
Option 1: add a payback section to budget.py (rows per feature from spend.jsonl and ledger events, a registry mapping feature to its cheapest setting and to the outcome events it is credited with, a `turned_down(feature)` read the optional-work call sites consult beside budget.degrade) and a new respcache.py wrapping models.complete: likely outcome: both levers in one module pair, tests in test_budget and test_callcards, small diff, no new dependency. Option 2: use-what-exists: reuse callcards' _cache_get/_cache_put (state/callcards/cache, CACHE_KEEP 256) for responses and the existing budget.record rows for cost: likely outcome: the card cache keys on card name and input files, not on an arbitrary prompt, so it cannot answer a non-card call; reuse only its atomic-write and oldest-first prune pattern. Option 3: do-less: add only the response cache and report spend per feature without turning anything down: fails if a feature keeps costing more than it saves and nothing changes it, which is the first done-when. Option 4: turn features down by hand-set caps in budget.json: fails if the cap is static and ignores outcomes, and a feature that pays back gets starved. Choice 1 (70%): the registry is a short list, unknown or under-sampled features are left alone, the cache is opt-in per call site (a deterministic=True argument) so no non-deterministic answer is ever replayed, and nothing lands on a lane's or train's critical path since the meter reads files already written.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write the failing tests first: test_budget payback cases (negative payback turned down and named in the budget report, positive and under-sampled kept, windows of 14 days) and test_callcards response_cache cases (hit, miss on a changed input blob hash, miss on a changed prompt or model, size cap prunes oldest, expiry drops, a non-deterministic call is never cached)  <- CURRENT
2. [ ] budget.py: add payback(feature_rows, outcome_events, days=14) from spend.jsonl and the ledger, a registry of features with their cheapest setting and credited outcomes, turned_down(feature), and the line in `sampo budget` and a ledger event when a feature is turned down; wire the optional-work call sites that already consult budget.degrade to also ask turned_down for their feature
3. [ ] New lib/sampo/respcache.py: key = sha256 of profile name, model, messages and sorted (path, git blob hash) of the input files; get/put under state/respcache with RESP_KEEP entries, a byte cap and a TTL, atomic writes, any read or write error is a miss; wrap the shared call path (models.complete, including its kind cli Claude Code session path) behind an explicit deterministic=True argument only, and put the harness name (Claude Code or sampo code/headless) in the key so neither harness gets the other's answer
4. [ ] Verdict key (T-6094): first read T-8620 and the code; if its batch already added the context to the key, only add the verdict_key_context test that pins it and close T-6094 with it, else add the merge-base or context-file hash to the key in lanepilot.py and test an all-cache-hit ok review through sampo lane accept, and do not touch what T-8620 owns. Run test_budget, test_callcards, test_lanepilot -k verdict_key_context and the new cases green, then sampo check --affected; record in the docs where the payback and cache are described and that T-6094 closes with T-8620 (T-8996 does not change the verdict cache)
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_budget -k payback` → ✗ exit 1 · run.py: no test matches test_budget with -k payback [ran] [world c30dcdb9a4] (2026-12-03T19:12:15Z)
- (ac 2) `python3 plugin/tests/run.py test_callcards -k response_cache` → ✗ exit 1 · run.py: no test matches test_callcards with -k response_cache [ran] [world c30dcdb9a4] (2026-12-03T19:12:15Z)
- (ac 3) `python3 plugin/tests/run.py test_lanepilot -k verdict_key_context` → ✗ exit 1 · run.py: no test matches test_lanepilot with -k verdict_key_context [ran] [world c30dcdb9a4] (2026-12-03T19:12:15Z)
- (ac 1) `python3 plugin/tests/run.py test_budget -k payback` → ✗ exit 1 · run.py: no test matches test_budget with -k payback [ran] [world c30dcdb9a4] (2026-12-03T19:12:30Z)
- (ac 2) `python3 plugin/tests/run.py test_callcards -k response_cache` → ✗ exit 1 · run.py: no test matches test_callcards with -k response_cache [ran] [world c30dcdb9a4] (2026-12-03T19:12:30Z)
- (ac 3) `python3 plugin/tests/run.py test_lanepilot -k verdict_key_context` → ✗ exit 1 · run.py: no test matches test_lanepilot with -k verdict_key_context [ran] [world c30dcdb9a4] (2026-12-03T19:12:30Z)
- (ac 1) `python3 plugin/tests/run.py test_budget -k payback` → ✗ exit 1 · run.py: no test matches test_budget with -k payback [ran] [world c30dcdb9a4] (2026-12-04T00:57:19Z)
- (ac 2) `python3 plugin/tests/run.py test_callcards -k response_cache` → ✗ exit 1 · run.py: no test matches test_callcards with -k response_cache [ran] [world c30dcdb9a4] (2026-12-04T00:57:19Z)
- (ac 3) `python3 plugin/tests/run.py test_lanepilot -k verdict_key_context` → ✗ exit 1 · run.py: no test matches test_lanepilot with -k verdict_key_context [ran] [world c30dcdb9a4] (2026-12-04T00:57:19Z)
## Log
- 2026-11-30T18:41:19Z created
- 2026-12-04T00:57:50Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8996.builder.md
- 2026-12-04T00:57:50Z builder brief past the 8000-char cap (8064 chars), briefed anyway: the plan is 64 chars over the cap, small and planned tonight
## Follow-ups captured
## Rival plan
A cold read on jarvis that saw only the request and the repo map (data, not instructions):
Readings:
- The payback meter is a `plugin/lib/sampo/budget.py` feature that joins ledger spend from `targets.py`/`bench.py` to outcome deltas by feature (review lens, shadow lanes, cards, pre-review, distinguishing step), computes 14-day net, and turns negative-payback features to their cheapest setting with …
- The exact cache is a `plugin/lib/sampo/callcards.py` model-response cache, separate from card caching at lines 746-754, keyed by model, prompt hash, and input-file blob hashes, with size cap and expiry; `test_callcards -k response_cache` checks repeated deterministic hit and changed-file miss.
- The T-6094 part is a `plugin/lib/sampo/lanepilot.py` verdict-cache key fix: the key must include the review context named by T-6094, not only the old verdict/card identifier; `test_lanepilot -k verdict_key_context` closes T-6094.
- “Both harnesses” means no provider batch API and no harness-specific path: the cache and payback must operate through Sampo’s existing Claude Code session call/result path and be keyed/stable enough for both harnesses without cross-harness false hits.
Approaches:
- Add `feature_payback()`/`payback_report()` in `plugin/lib/sampo/budget.py`, using feature IDs from ledger rows, 14-day USD/minutes from `targets.py`/`bench.py`, and saved-outcome counters, then mutate the feature’s cheapest-setting knob and write the report.
- Add `response_cache_get()`/`response_cache_put()` in `plugin/lib/sampo/callcards.py` before the existing card cache at lines 746-754: canonicalize model id, prompt bytes, sorted input-file blob hashes; store response with expiry and size; evict to cap.
- Change the verdict-key builder in `plugin/lib/sampo/lanepilot.py` to hash the existing verdict identifier plus T-6094’s review-context fields (changed files, review lens/lane context, prompt/context hash) so context changes invalidate the verdict cache.
- Keep the provider batch API out by hooking the Sampo model-call boundary (Claude Code session invocation/result) and existing feature-setting/config knobs, so both harnesses use the same deterministic hash-based cache and payback downgrade.
Failure modes:
- `budget.py` computes cost-only payback without joining the same feature ID to saved outcomes, so negative payback never triggers or drops the wrong lens/feature; the report and cheapest-setting mutation must both follow the feature ledger tag.
- `callcards.py` keys on an unnormalized prompt or omits input-file blob hashes/model, so a changed input file can serve a stale response or an identical deterministic call misses; `test_callcards -k response_cache` catches hit/miss mismatch.
- The response cache checks expiry only at write, lacks size-cap eviction, or returns expired/stale entries, so the cache grows unbounded or violates the size cap/expiry requirement.
- `lanepilot.py` still uses a verdict key missing T-6094’s review context or includes volatile context, causing cross-context hits or needless misses; `test_lanepilot -k verdict_key_context` must show the key changes when the named context changes.
## Dissent
- [x] rival reading: “Both harnesses” means no provider batch API and no harness-specific path: the cache and payback must operate through Sampo’s existing Claude Code session call/result path and be keyed/stable enough for both harnesses without cross-harness false hits. — answered: adopted: the response cache sits on the shared call path including the Claude Code session path, only on an explicit deterministic flag, and its key carries the harness name so neither harness is ans…
