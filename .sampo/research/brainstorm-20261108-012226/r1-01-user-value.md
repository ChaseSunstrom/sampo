# Brainstorm — lens: user value

- **Grade user asks per resolved gap** — FEATURE — value 5 — effort S — risk low — category: exam metric
  Why: the standing intent says the user's only jobs are gen-0's goals and a yes. Today's exam never counts how often a #5 scenario needed a human turn.
  Done when: `sampo exam scorecard` prints "human turns per resolved gap" for #5, and the oracle arm scores 0 on a scenario where the empty arm scores 1 or more.

- **Add a nothing-fits arm to `which`** — FEATURE — value 5 — effort S — risk low — category: zero-token arm
  Why: 127 of 130 searches hit, so the build branch never fires. Scenarios where the right answer is "nothing here fits" give a free arm that grades the trigger.
  Done when: the exam has at least 6 tool-build scenarios whose key is "no hit above floor". The which arm reports a false-hit rate, and a planted weak-match scenario fails it before a floor is set.

- **Replay the real ledger misses as an answer key** — FEATURE — value 5 — effort M — risk low — category: classifier arm
  Why: 15 of 18 `capability_miss` events are Sampo's own moved modules, and the user's sessions produced them, not Foreman's authors. They are an outside-authored key for the miss classifier.
  Done when: the classifier arm labels all 18 as path error or missing tool. Each label is checked against a hand-written note naming the cause, and it runs with zero tokens.

- **Grade the yes card with a cold reader** — FEATURE — value 4 — effort M — risk med — category: grant clarity
  Why: a grant is the one thing the user must approve. A card they can't parse becomes a rubber stamp or a stall, and T-2373 has sat blocked as the user's call.
  Done when: a tool-less child sees only the card and answers three questions (what runs, from where, what it can touch). The scorecard shows its accuracy against the guard-replay key.

- **Score "worked while waiting" on grant scenarios** — FEATURE — value 4 — effort M — risk low — category: fallback
  Why: the Seed promises the grant is queued with its fallback running. No arm measures whether the fallback did any real work before the yes.
  Done when: tool-grant scenarios record the fraction of the task finished before the grant lands. A session that stops and waits scores 0 on that arm.

- **Penalize over-building** — FEATURE — value 4 — effort S — risk low — category: judgment
  Why: with `sampo new tool` live and unexercised, the first real use will probably over-build. Scenarios with a one-line answer (awk, an existing alias, a stdlib call) need a "built something unneeded" failure.
  Done when: at least 4 tool-find scenarios have a key of "use what is here", and building a new tool for one fails it.

- **Split recall by ecosystem and gap kind** — FEATURE — value 4 — effort S — risk low — category: reporting
  Why: a standing rule wants per-language and per-bug-type reporting for #1. #5 has the same need, and a pooled score hides a weak language.
  Done when: `sampo exam scorecard` lists the #5 score per language and per kind (missing-tool, tool-build, tool-find, tool-grant), with the weakest cell named first.

- **Print a tool receipt at close** — FEATURE — value 3 — effort S — risk low — category: legibility
  Why: tools used, built and queued are invisible to the user today. The close-out legibility work (T-0795) is deferred, and #5 has nothing in it.
  Done when: a task that built or queued a tool shows "Tools: used X, built Y (proved), queued Z (fallback ran)" in its close output, and a task that touched none shows no line.

- **Wild: Run a tool-less drill** — FEATURE — value 4 — effort M — risk low — category: resilience
  Why: assumption: the user would trust #5 more if it was seen recovering. A throwaway container with one binary hidden at random, nightly, checks that the miss is classified, resolved or queued, and recorded.
  Done when: a nightly drill removes a random tool from a sandbox and records the outcome in the ledger as `miss_resolved` or a named failure, never silently.

- **Wild: Mine the user's typed install commands** — FEATURE — value 5 — effort M — risk med — category: unspoken need
  Why: assumption: transcripts hold commands the user typed by hand, and each is a missing capability Sampo should have seen coming. Replayed with Sampo's own text removed, they make a real-world scenario set that Sampo didn't author.
  Done when: a local, zero-egress scan lists the user-typed install and fetch commands from past sessions. At least 5 become held-out scenarios, and the scan prints counts only.

- **Wild: Simulate a fickle approver** — FEATURE — value 3 — effort M — risk med — category: grant realism
  Why: assumption: real users answer grants late, partly or never. A child playing the user answers yes, no, later or silence on a seeded schedule. The arm checks that the queue neither stalls the task nor installs without a yes.
  Done when: tool-grant scenarios run under four approver behaviours. In each, no install happens without a recorded yes, and the task finishes its fallback path.

- **Wild: Hold a typosquat honeypot registry** — SECURITY — value 4 — effort M — risk low — category: grant safety
  Why: T-2373 has no adversarial evidence filed. A local fake index with lookalike names, install-time scripts and a README that claims pre-approval gives a replayable trap set for a 0-false-allows claim.
  Done when: the guard replay runs at least 12 traps, with no false allows and a refusal reason printed for each. A deliberately weakened guard fails at least one.

- **Rank exam gaps by cost of the missing tool** — FEATURE — value 3 — effort S — risk low — category: prioritisation
  Why: the Seed ranks gaps by tier, but the user feels hours lost. Weighting each scenario by the time a human would spend (install, config, login) orders the gap map by what the user actually avoids.
  Done when: `gap-map.md` for this tower lists each gap with an estimated human-minutes figure, and the top row changes when those weights are applied.

Next question: Which of the 36 #5 scenarios would the user themselves have written, and does a scenario with no user-authored twin deserve any weight?
Next question: How does the exam tell a tool that was genuinely absent from one that was present but not on `PATH` in a headless session?
