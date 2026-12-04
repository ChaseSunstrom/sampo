# Brainstorm — lens: memory, context and retrieval

**Answers to earlier questions, from this lens:**
- *19,273 lead reads, how many repeat?* Unknown. Idea 4 makes it measurable by logging an output hash for every tool result.
- *381 unreturned reports, how much salvage?* Unknown. Idea 6 makes future deaths salvageable no matter what that number turns out to be.

---

- **Retrieve accepted diffs as exemplars in the brief** — FEATURE — value 5 — effort M — risk low — category: retrieval
  Why: the ledger is a labelled corpus of first-time accepts, and quality lost at first pass is the biggest sink (changes p90 9, fix p90 14). At brief time, pull the 2–3 nearest accepted diffs by touched files, symbols and task type, about 1.5k tokens each. This costs a few cents of tokens; one avoided changes round pays for it many times over. Plugs into: brief.
  Done when: shadow lanes on 30 held-out tasks, run with and without exemplars, show a higher first-review accept rate at equal or lower tokens per landed task.

- **Feed past review findings for the touched files into the brief** — FEATURE — value 5 — effort S — risk low — category: memory
  Why: five-lens reviews already record findings per file. Reviewers keep asking for the same things in the same modules. Put "reviewers asked for X here before" into the brief, capped at 10 lines, ranked by recency and repeat count. Plugs into: brief and review.
  Done when: on replayed ledger lanes, at least 30% of changes-round findings match an item that would have been injected beforehand. The live A/B then measures the drop in changes rounds.

- **Keep the local model's context fixed-size and its prefix warm** — PERFORMANCE — value 5 — effort M — risk med — category: context
  Why: context grows from 3k to 40k tokens per lane and a cold first call takes 168–235 s. Three parts:
  - Pin the spec, the failing test and the plan.
  - Keep a rolling 2-line summary of older turns and evict old tool output.
  - Save the stable system prompt and repo-map prefix as a llama.cpp/vLLM prompt-cache slot on jarvis.
  This removes per-turn slowdown and cold starts with no new cloud cost. Plugs into: shadow lanes and `sampo smith`.
  Done when: p90 shadow-lane turn latency is flat across the lane, the first call is under 30 s, and parity scores are unchanged.

- **Deduplicate repeated tool reads with an output hash** — PERFORMANCE — value 4 — effort S — risk low — category: context
  Why: there were 19,273 tool-result lead turns, and the repeat rate is unknown. Hash each output. On an exact repeat, return "unchanged since turn N" instead of the content. This also answers the open question. Plugs into: the tool-result path, as a cheap in-process dict, so nothing is added to any hook.
  Done when: the ledger reports the repeat-read rate, and tokens per lane fall by the measured share.

- **Carry a structured diagnosis between fix rounds** — FEATURE — value 5 — effort S — risk low — category: memory
  Why: each fix round is a full fresh builder session that re-reads everything (fix p90 14). Persist a short record of what failed, what was tried, the hypothesis and the files involved, and hand it to the next round. This pairs with T-8884's written diagnosis. Plugs into: fix.
  Done when: mean fix rounds per lane drop on lanes that reach round 2, and round-2+ sessions spend fewer turns before their first edit.

- **Checkpoint the lane scratchpad so dead builders resume** — FIX — value 4 — effort S — risk low — category: memory
  Why: 381 builder reports never returned. Every N turns, write the plan, the current step and the last green test to `.fm-scratch`. `resume()` reads it instead of starting cold.
  Done when: a killed builder's lane resumes and lands without redoing completed steps (observable in the session's turn log).

- **Wire lesson confidence into recall ranking** — FEATURE — value 4 — effort M — risk low — category: retrieval
  Why: T-0217 is deferred. Recall is useful only if it is ranked by outcome lift. Score each lesson by first-time-pass rate when it was recalled versus not, then drop lessons that hurt. Plugs into: recall at brief time.
  Done when: the ledger shows per-lesson lift, and lessons with negative lift stop being injected.

- **Retrieve correct tool-call exemplars for the local model** — FIX — value 4 — effort S — risk low — category: context
  Why: act-turn parse rate is 89.1% against a 95% gate. For each tool, include one past successful call verbatim, and pair it with GBNF grammar-constrained decoding on jarvis. Small-model mode failed because it cut context. This adds the right context instead.
  Done when: the shadow parse rate is at or above 95% over 500 turns.

- **Precompute localisation off the critical path** — PERFORMANCE — value 4 — effort M — risk med — category: retrieval
  Why: Agentless localises cheaply with a fixed pipeline. Build a symbol graph and embedding index on jarvis asynchronously at `fm map` time. The brief then names the likely files, so the builder's first turns aren't spent searching. This works in any language through tree-sitter. Plugs into: brief.
  Done when: in held-out lanes the gold-diff files appear in the top 5 at least 70% of the time, and turns-to-first-edit fall.

- **Record a negative memory of failed approaches** — FEATURE — value 3 — effort S — risk low — category: memory
  Why: the standing rule requires two or more *different* approaches after a failed spike. Store the approaches already tried, with the reason each failed, and inject them into redo, spike and fix sessions so the model doesn't repeat them.
  Done when: no `--redo` lane repeats a recorded failed approach, checked by a Haiku cold read.

- **Audit the context budget against what turns actually use** — CLEAN — value 3 — effort M — risk low — category: context
  Why: assumption: much of each brief is never referenced. Log which injected blocks (cards, recall, map) are quoted or acted on, then prune classes below a usage threshold.
  Done when: the report lists each context block with its use rate, and the brief shrinks with no accept-rate drop.

- **Select candidates by nearest past diffs** — FEATURE — value 5 — effort M — risk med — category: retrieval — wild
  Why: CodeMonkeys lost 12 points at selection. R2E-Gym shows execution-free plus execution verifiers together beat either alone. Score each candidate diff by its similarity to past accepted versus reverted or changes-asked diffs in the ledger. This adds an execution-free verifier with no training and no cloud calls. Plugs into: select.
  Done when: on replayed Best@N sets, kNN plus test selection beats tests alone.

- **Let jarvis dream overnight into a per-repo LoRA** — FEATURE — value 5 — effort L — risk high — category: memory — wild
  Why: SWE-Gym found LoRA beat full fine-tuning, and a verifier trained on the agent's own trajectories lifted 20.6% to 32.0%. On idle hours, distil the ledger's accepted trajectories into a repo adapter plus an outcome-reward-model head. Repo knowledge then lives in the weights instead of the context. Treat it as cost-neutral only if jarvis is otherwise idle (assumption).
  Done when: the adapter's shadow-lane parity beats the base 27B's 4 of 88 exam scenarios on held-out scenarios.

- **Exchange lessons across repos by stack card** — FEATURE — value 3 — effort M — risk med — category: retrieval — wild
  Why: assumption: Rust and Python pitfalls recur across the user's repos. Share lessons with lift above zero, keyed by stack card and redacted, through `sampo lib`, so a new repo starts with that memory.
  Done when: a fresh repo's first 20 lanes show a higher first-pass accept rate than its own baseline.

Next question: What fraction of changes-round findings and fix-round failures repeat an earlier finding on the same file or symbol? This sizes every memory idea above before anything is built.
Next question: How much idle GPU time does jarvis have per day, given that local inference is never allowed at 100%? That budget decides between KV caching, indexing and LoRA.
