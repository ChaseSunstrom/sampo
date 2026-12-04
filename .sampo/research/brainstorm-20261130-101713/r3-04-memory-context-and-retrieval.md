# Brainstorm — lens: memory, context and retrieval

- **Mine logical coupling from git history into every brief and review** — FEATURE — value 4 — effort S — risk low — category: retrieval
  Why: train reds (95 `lane_train_red`) and changes rounds (p90 9) often come from files that should have changed together. Co-change mining ("files that changed with X in 70% of commits") needs only `git log` and works in any language and repo. It finds what a symbol graph misses: configs, docs, fixtures. Assumption: some reds and changes asks are "forgot the sibling file."
  Done when: the brief lists co-change partners above a threshold, and a replay over 30 days shows what share of train reds touched an unlisted partner.

- **Default the builder to skeleton views of files and expand on demand** — PERFORMANCE — value 4 — effort M — risk med — category: context
  Why: lane context grows from 3k to 40k tokens, and every local turn slows with it. A signatures-and-docstrings view (a repo map), with a `read --expand symbol` tool, caps the growth. This is a read mode, not a compaction step.
  Done when: the shadow-lane median context at turn 20 drops by 40% or more, with no fall in the exam pass rate.

- **Verify retrieved doc chunks against the live verb registry before they enter a brief** — FIX — value 4 — effort S — risk low — category: memory hygiene
  Why: the baseline went red because MASTER.md:669 names `sampo run --service`, which is not on trunk. Stale self-docs retrieved into briefs teach builders verbs that don't exist.
  Done when: a brief that would cite a missing verb or flag drops the line, and a stale-doc finding is filed.

- **Fence durable memory by provenance: only survived lanes write it** — SECURITY — value 4 — effort S — risk low — category: memory poisoning
  Why: lane output, tool results and pasted content can carry injected text. If lessons and exemplars come from unaccepted or unsurvived lanes, one poisoned lane steers every later brief. Each memory record carries its source task, its outcome and a survival-window flag. Unfenced records stay scratch-only.
  Done when: a planted instruction in a rejected lane's output never appears in any later brief (red-team test).

- **Retrieve applicable steers per task instead of carrying all of them** — PERFORMANCE — value 3 — effort S — risk med — category: context
  Why: there are 79+ steers and the count only grows. Most don't apply to a given lane. Index the steers by the paths, verbs and stages they mention, then load only the matches plus a small always-on core.
  Done when: brief token count falls with no rise in steer-violation findings over a 2-week A/B.

- **Treat review precedents as case law: the reviewer cites one or marks a departure** — FEATURE — value 4 — effort M — risk med — category: retrieval
  Why: a changes-round p90 of 9 suggests reviewers re-litigate settled questions. Retrieve past findings by diff shape, not by file. The reviewer must either cite a precedent or state why this case differs, which makes verdicts consistent and lets builders read the precedents first.
  Done when: the share of findings that contradict an earlier accepted pattern (sampled) halves.

- **Record a context manifest per lane and diff failed lanes against similar landed ones** — FEATURE — value 4 — effort M — risk low — category: diagnosis
  Why: this is a second-order step on "log retrieved items used". When a lane needs a fix round, compare its manifest with the nearest first-pass lanes. The missing item is the diagnosis, and it feeds the next brief automatically.
  Done when: the fix-round brief names "context the similar landed lanes had" for 80% of fix rounds.

- **Score localization recall@k nightly against landed diffs** — FEATURE — value 3 — effort S — risk low — category: measurement
  Why: there is no metric yet for whether retrieval found the right files. The files a landed diff touched are free gold labels. Track recall@5 and @10 per repo and per stage, and gate retrieval changes on it.
  Done when: `sampo doctor` prints localization recall@10 with a 7-day trend.

- **Add `sampo recall --why T-xxxx`, a local ledger Q&A for developers** — FEATURE — value 3 — effort M — risk low — category: developer experience
  Why: questions like "why 14 fix rounds?" or "why did this lane die?" currently need manual ledger digging. The 27B answers on jarvis over the ledger, briefs and review findings, with citations. Nothing leaves the LAN.
  Done when: 10 sampled "why" questions get cited answers that a human marks correct in at least 8 of 10.

- **Expire memory by code churn, not by age, with a per-record half-life** — CLEAN — value 3 — effort S — risk low — category: memory hygiene
  Why: this extends "invalidate stale memory." Records tied to files that churn fast decay fast, and lessons on stable code persist. That keeps recall small without hand pruning.
  Done when: recall size stays bounded over 30 days while the lesson-hit rate holds.

- **Wild: retrieve the trajectory, not only the diff** — FEATURE — value 4 — effort M — risk med — category: episodic memory
  Why (wild): diff exemplars show where a lane ended up, not the dead ends it hit. A one-page replay of the nearest past lane's turns ("tried X, the test said Y, switched to Z") gives the 27B the search history. That is how a small model can borrow a frontier model's earlier exploration.
  Done when: in a shadow A/B, trajectory-briefed lanes need fewer turns to green.

- **Wild: decide per fact whether it lives in weights or in retrieval** — FEATURE — value 3 — effort L — risk high — category: memory tiering
  Why (wild): facts retrieved in more than N% of lanes go into the nightly LoRA, freeing context. Cold facts stay retrieved. Access logs drive the split, and promotion is reversed if exam recall drops.
  Done when: the hot-fact share of brief tokens falls and the nightly memory exam holds.

- **Wild: let a new lane ask the last lane that touched the file** — FEATURE — value 3 — effort M — risk med — category: agent memory
  Why (wild): keep each finished lane's compacted state queryable on jarvis. A builder can ask "why did you guard this branch?" and get the answer from the agent that wrote it. This is institutional memory you can talk to.
  Done when: at least 30% of such queries in a pilot cite a reason that is absent from the commit message.

Answers to earlier questions through this lens:
- *Repeat reads (19,273 lead turns):* measure them with the context manifest above, by hashing each tool output per session. That gives the count directly, and the skeleton view shrinks what repeats.
- *The 381 unreturned reports:* lane manifests plus the trajectory record show what each dead lane knew. That makes salvage a retrieval step and not a rerun.

Next question: Which retrieved items correlate with *negative* outcomes? Does extra context ever cause fix rounds, and how often?
Next question: How large is the brief today, broken down by token source (steers, cards, recall, exemplars)?
