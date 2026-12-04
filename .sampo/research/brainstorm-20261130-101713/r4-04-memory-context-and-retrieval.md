# Brainstorm — lens: memory, context and retrieval

- **Index failure fingerprints to the diffs that fixed them** — FEATURE — value 5 — effort M — risk low — category: retrieval
  Why: fix rounds have a p90 of 14, and each one is a full builder session. At land time, normalise every red test's stack trace and error message (strip paths, line numbers and literals) into a fingerprint, and key it to the hunk that turned it green. When a fix round or a train red opens, look up the fingerprint first and put the top past fix in the brief. Lookup is a hash, so it adds no latency.
  Done when: replaying the last 90 days of fix rounds, at least 25% of them hit a past fingerprint whose fix touches the same symbol.

- **Deduplicate the idea corpus by meaning before every brainstorm** — CLEAN — value 4 — effort S — risk low — category: memory
  Why: "Ideas so far" repeats the grammar-constrained tool call at least 4 times and the ledger-trained verifier at least 5 times, so `--seen` matches on strings. Embed ideas on the LAN box, cluster them, and pass one canonical line per cluster plus its build/skip/dropped status and reason. The pack gets shorter and children stop re-proposing.
  Done when: the next pack's idea list has no two items above 0.9 cosine similarity, and it is at least 30% shorter.

- **Mine retrieval misses from review findings** — FEATURE — value 5 — effort M — risk med — category: retrieval
  Why: the earlier idea "attribute findings to brief lines" covers what the brief contained. This covers what it left out. For each finding, search memory (lessons, case law, convention cards, past findings) for an item that would have prevented it. If one existed but wasn't retrieved, record a (task, item) positive pair and use it to tune retrieval. Assumption: at least some findings repeat stored knowledge.
  Done when: there is a weekly "missed-but-known" rate per memory kind, and it falls over 4 weeks.

- **Re-retrieve after the first edit, using the partial diff as the query** — FEATURE — value 4 — effort S — risk low — category: context
  Why: brief-time retrieval guesses from prose. After the first edit, the real touched symbols are known. One cheap refresh (embeddings plus symbol graph) at that point adds the relevant precedents and drops the irrelevant ones. It runs between turns, not at builder start.
  Done when: logged usage of retrieved items is higher for refresh items than for brief items on 50 lanes.

- **Retrieve on uncertainty: let the 27B's log-probs trigger lookups** — PERFORMANCE — value 4 — effort M — risk med — category: retrieval
  Why: context grows from 3k to 40k tokens and slows every turn. Instead of front-loading context, give the local model a small prefix. When token entropy spikes on an identifier or API name, pause, retrieve that symbol's signature and usage, then resume (FLARE-style). This keeps context small and targets the parse and identifier errors behind the 89.1% parse rate.
  Done when: in a shadow-lane A/B, median context drops at least 40% with no loss in the act-turn parse rate.

- **Rerank recall with the 27B at queue time and freeze the result into the brief** — PERFORMANCE — value 3 — effort S — risk low — category: retrieval
  Why: tasks wait hours in the queue (median 42.6 h). Use that idle LAN time to run a cross-encoder-style rerank over the top 50 recall candidates. A cached, hash-stamped top 8 then rides the brief at no critical-path cost.
  Done when: reranked top-8 used-rate beats embedding top-8 on a replay of 100 landed lanes.

- **Detect contradictions inside memory overnight** — FIX — value 4 — effort S — risk low — category: memory
  Why: there are 90+ steers, plus lessons and case law, and some conflict ("normal push, not force" vs grants). The 27B pairs items that touch the same area, flags conflicts, and sends them to the user's final report rather than letting builders guess.
  Done when: a nightly report lists conflicting pairs, each with both quotes, and `fm doctor` names any that are unresolved.

- **Re-validate the brief's cited files by blob hash before the build starts** — FIX — value 4 — effort S — risk low — category: context
  Why: briefs precomputed during a long wait go stale as trunk moves. Compare the git blob hashes of every file and snippet the brief cites (a millisecond check). If they drift, re-extract only the stale snippets.
  Done when: no lane starts with a cited snippet whose blob differs from trunk, and the check adds under 50 ms.

- **Mine builders' repeated questions into per-repo FAQ cards** — FEATURE — value 3 — effort S — risk low — category: memory
  Why: assumption: builders spend turns rediscovering the same facts, such as how to run one test or where configuration lives. The 19,273 tool-result lead turns suggest heavy re-reading. Cluster the first-N exploratory reads and greps across lanes and answer the top ones once in a card.
  Done when: median exploratory turns before the first edit drop at least 20% in lanes given the card.

- **Store conflict hotspots from train reds and retrieve them at plan time** — FEATURE — value 3 — effort S — risk low — category: memory
  Why: there were 95 lane_train_red. Record which file and symbol pairs broke when edited in parallel, even across different files (semantic conflicts). The planner reads this memory before it splits and schedules work.
  Done when: train reds caused by concurrent-lane interactions fall by half over a month.

- **Wild: run a kNN-LM over the repo's own tokens for the 27B** — FEATURE — value 4 — effort L — risk high — category: retrieval
  Why: wild. Build a datastore on the LAN box of hidden states mapped to next tokens from this repo plus landed diffs, and interpolate it at decode time. Repo identifiers and the project's tool-call format become far more likely without a LoRA. It runs entirely locally.
  Done when: on held-out landed diffs, per-token perplexity falls at least 15% and the act-turn parse rate crosses 95%.

- **Wild: retrieve frontier rationales, not just diffs** — FEATURE — value 4 — effort M — risk med — category: memory
  Why: wild. Store a short "why this approach" summary from the larger models' sessions on accepted lanes. On a similar task, hand it to the 27B. This distils by retrieval and needs no training run. The 27B gets the architect's plan and does the hands' work.
  Done when: shadow lanes given rationales pass more exam scenarios than lanes given diffs alone, measured as a change from 4/88.

- **Wild: a "memory diet" day that runs one lane class with memory off** — CLEAN — value 3 — effort S — risk low — category: memory
  Why: wild. Retrieval keeps growing and costs tokens. Once a week, run a rotating task class with recall disabled, and retire any memory kind whose absence changes nothing.
  Done when: each memory kind has a measured lift, and kinds with zero lift are auto-retired.

On the open question about repeat reads (19,273 lead turns): through this lens, hashing read outputs per session and across sessions answers it directly. Log the hash now. The FAQ card and fingerprint ideas only pay off if repeats are common.

Next question: How often does a brief's retrieved context go unused, and what share of lane tokens is spent on it, so retrieval cost can be charged per landed task?
Next question: Do failure fingerprints repeat across repos with the same stack card, making the index shareable without sharing code?
