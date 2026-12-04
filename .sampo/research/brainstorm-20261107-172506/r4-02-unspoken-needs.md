# Brainstorm — lens: unspoken needs

- **Name the unspoken ask behind each "how come you never…?"** — FEATURE — value 5 — effort M — risk low — category: meta-miss
  Why: The user's chain ("600 tasks ago", "I shouldn't need to say that", "how come you never did that either") shows the need is "stop making me be the detector of what's missing." Assumption: each such sentence has a repeatable class (missing capability, regressed fix, UI flaw, unused resource).
  Done when: `sampo missed` takes a user sentence, classifies it into one of ≤5 miss classes, and files a sibling-sweep task listing 3+ other instances of that class found in the repo.

- **Run a capability-vs-resource census: every installed model and tool with its call sites** — FEATURE — value 5 — effort S — risk low — category: unused assets
  Why: Three embedders, a 20B, an 80B and a VLM-capable box sit installed, yet embeddings appear in three places and no reranker exists. The user found this by asking.
  Done when: `sampo census` prints each installed model/tool and the Sampo call sites using it, and flags any with zero call sites; the output is checked in a test against `ollama list` fixtures.

- **Make each ponytail ceiling a registered probe that fires on its own** — FEATURE — value 5 — effort M — risk low — category: self-upgrade
  Why: Modules say "embeddings if synonyms start to matter" and nothing measures it, so none ever fired. Unspoken need: upgrades arrive before the user asks.
  Done when: a scan lists every "if X starts to matter" comment with a probe function, and one fixture where the probe binds files a gated upgrade task automatically.

- **Replay the user's past misses as a "would it have caught it" exam** — FEATURE — value 5 — effort M — risk med — category: feed-forward quality
  Why: Misses (empty grid slot, CPU regressing, no embeddings) were named by the user, and each only became a gate afterwards. Assumption: the steer history records the original wording and the commit that fixed it.
  Done when: the exam checks out the pre-fix commit for 5+ past misses and reports, per miss, whether the current gates flag it; any uncaught one becomes a task.

- **Run a user-voice pre-flight critic built from the user's own message history** — FEATURE — value 4 — effort M — risk med — category: pre-ship critic
  Why: The user says "I shouldn't even need to say stuff like that." A local model with the nearest past steers retrieved (bge-m3) lists the 3 likeliest objections before close. Assumption: the message history is stored locally.
  Done when: on a held-out set of 10 past corrections, the critic names the matching objection for at least 6 when run on the pre-correction output.

- **Probe whether a lexical lookup's synonym ceiling binds, on replayed real queries** — FIX — value 4 — effort S — risk low — category: retrieval measure
  Why: Nothing measures recall, which, or callcards misses. Build the measure first, before upgrading, and let the number decide.
  Done when: a replay of ≥50 past queries prints recall@5 for lexical, embedding and hybrid per module, with a pass/fail against a stated threshold.

- **Fold a premise check into capture** — FEATURE — value 4 — effort S — risk low — category: intake
  Why: The dropped items ("premise refuted by review", "green on HEAD") show tasks filed on stale premises. Unspoken need: no effort wasted on a claim that is already false.
  Done when: capturing a "baseline red" or "X is missing" item runs the stated command or grep first, and the item is annotated "premise holds/refuted" with its output.

- **Expire every "fixed" claim and re-measure it at 100 and 300 tasks** — FEATURE — value 4 — effort M — risk low — category: regression
  Why: The user asked why CPU is a problem "600 tasks ago it was fixed." Each fix needs a stored measure and a re-check date.
  Done when: closing a PERFORMANCE or FIX task requires a command and threshold, and a scheduled job re-runs them, filing a task on any failure.

- **Compute a multi-clause ask ledger for each user message** — FEATURE — value 4 — effort S — risk low — category: ask coverage
  Why: The latest message has four asks (embeddings, the classifier, other AI/pipelining, feed-forward quality). Assumption: clauses get dropped after the first lands.
  Done when: each user message is split into clauses, each mapped to a task id or "declined, with reason", and close refuses while any clause is unmapped.

- **Wild: Hold a one-time taste calibration session** — FEATURE — value 4 — effort M — risk low — category: user model
  Why: Assumption: ~20 side-by-side UI and wording choices, answered once, give the critic a rubric no steer has covered yet. (wild)
  Done when: the session writes a rubric file under 10 KB and the pre-flight critic cites it on at least one check.

- **Wild: Run a time-capsule twin of Sampo from 600 tasks ago against HEAD on the same exam** — FEATURE — value 3 — effort L — risk med — category: regression
  Why: The user's suspicion that things regress silently; the twin gives a direct number. (wild)
  Done when: the exam prints per-capability old-vs-new scores and flags any capability where old beats new.

- **Wild: Interrogate every capability of rival agents with "how come you never…?"** — FEATURE — value 3 — effort M — risk low — category: gap census
  Why: The user finds gaps by comparing to what's obvious elsewhere. A weekly job lists rival capabilities with no Sampo path. (wild)
  Done when: a weekly report lists ≥10 rival capabilities with a verdict (have, deferred, or missing) and files tasks for the missing.

- **Check the README and site claims against the repo** — CLEAN — value 3 — effort S — risk low — category: honesty
  Why: The README promises "proves its work", "one task at a time"; stale claims produce more "how come" moments.
  Done when: each numbered claim maps to a test or command, and `sampo doctor` flags any claim without one.

Next question: Which of the user's past corrections can be tied to an exact commit pair, so the "would it have caught it" exam has real fixtures rather than paraphrases?
Next question: When the user asks "won't X help massively?", how often has the answer been measurable in under an hour, and could `sampo try` answer it instead of a conversation?
