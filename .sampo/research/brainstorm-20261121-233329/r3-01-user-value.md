# Brainstorm — lens: user value

- **Scope every request into a card coverage receipt** — FEATURE — value 5 — effort M — risk low — category: user value
  Why: the user's ask ("a crap ton more cards... in all possible areas") has no way to be answered with a measurable result. `sampo card rank` only files misses one task at a time. Assumption: area × stage cells from the coverage grid can be mapped to cards.
  Done when: `sampo card scope "<request>"` prints, per area, which cards already cover it, which don't, an estimated authoring cost and a pointer to the filed requests, and the output is stable across two runs.

- **Triage the ~40 deferred tasks into card-doable now** — FEATURE — value 4 — effort M — risk low — category: backlog
  Why: more than 30 "Later from T-0xxx" tasks sit deferred, and T-0788 to T-0799 are catch-alls. Many are mechanical chores. Assumption: a tool-less pass can tell mechanical tasks from judgment tasks.
  Done when: a report labels each deferred task "card-doable / needs a model / needs the user", and at least 5 tasks become card requests with an acceptance test each.

- **Reinvest the savings into the backlog** — FEATURE — value 4 — effort M — risk med — category: budget
  Why: the user asked for faster and cheaper agents and for a usage horizon that pace follows. Savings that just sit unspent are invisible. Assumption: `sampo budget` can report headroom per week.
  Done when: when a week's headroom exceeds a set threshold, the drive picks the top deferred card-doable task and runs it, and the weekly receipt lists "freed N turns, spent them on T-xxxx".

- **Add a hardware probe that says which cards your machine can run** — FEATURE — value 4 — effort S — risk low — category: local models
  Why: the ask wants cards that local models can use, but nothing tells the user which model cards their own engine and RAM can run well. Assumption: the existing bench can time one tiny scenario per model card.
  Done when: `sampo card fit` prints each model card as fast, slow or won't fit on this machine, with a measured latency per card.

- **Use a free local second-read as the cold reviewer card** — FEATURE — value 4 — effort M — risk med — category: review cost
  Why: standing rules require a cold Haiku read on every tower file, with Sonnet deciding on non-pass. That costs tokens on every write. Assumption: a local model with a quote-the-line rubric can pre-filter obvious passes without lowering recall.
  Done when: a model card runs the rubric first, and on a held-out set its false-pass rate is no worse than Haiku's, with Haiku called only on its non-passes.

- **Show the cost of not using a card in the request reply** — FEATURE — value 4 — effort S — risk low — category: use
  Why: the user wants cards "actually used", and a nudge sent at the moment of need is more persuasive with a price on it. Assumption: a measured typical turn and token cost exists per card from the bench.
  Done when: a card nudge reads "card X: ~1 call vs ~8 turns by hand, last verified <date>", and it appears only for cards with a measured saving.

- **Add a trust line to every card result** — FEATURE — value 3 — effort S — risk low — category: trust
  Why: a big model or the user will skip a card whose output they can't check. Assumption: the checker verdict and test count are already available in the typed result.
  Done when: every result ends with one line (checker name, tests passed, last pass date, files touched), and a missing checker makes the result say "unverified".

- **Run a bounded card blitz with a burn-down on the Board** — FEATURE — value 4 — effort M — risk med — category: authoring
  Why: usage limits are lifted for now, and 92 requests are waiting. The user wants volume but has no view of progress. Assumption: `grow` already records admit/reject per draft.
  Done when: `sampo card blitz --cap $N` drains requests in value order and stops at the cap, and the Board panel shows drafted, admitted, rejected and dollars spent, live.

- **Mark each card as egress-free and prove it** — SECURITY — value 3 — effort S — risk low — category: privacy
  Why: the pack's rule is that nothing leaves the owner's machine without an explicit setting, and a card catalogue that is shared across projects raises that risk. Assumption: the Landlock jail already blocks sockets for py cards.
  Done when: each card's listing shows `egress: none`, a model card using a non-local endpoint is refused unless a setting allows it, and `sampo doctor` fails on a violation.

- **Wild: answer a spoken or phone-typed chore with a card draft** — FEATURE — value 3 — effort M — risk med — category: devices
  Why: assumption: the user thinks of chores away from the terminal ("the CPU panel again"), and the phone triage idea already assumes a notification channel exists. A one-line note becomes a card request with the nearest existing cards attached. wild
  Done when: a note sent via the phone channel produces a filed request that names the closest existing card, and the user sees a draft the next time they open the Board.

- **Wild: let the user's complaint history generate a "never again" deck** — FEATURE — value 5 — effort L — risk med — category: user value
  Why: the user's own words list the same classes again and again: red trunk from caps or eager compiles, CPU panels with impossible numbers, unescaped model text in sinks. Each complaint class becomes a pre-land checker card, and a complaint that repeats after its card exists becomes a bug in the card. wild
  Done when: for the last 20 "asked:" items, a map shows which have a card that would have caught it, and replaying 5 of them against a pre-fix commit makes the card fail red.

- **Wild: let a card owner's savings be pooled into a "card dividend" you can spend on the big model** — FEATURE — value 3 — effort M — risk low — category: budget
  Why: assumption: seeing "cards saved you $X this week" is abstract, but "you have X extra Opus turns to spend on the T-1231 duel" is concrete. wild
  Done when: the weekly receipt converts measured savings into a named allotment the drive spends on a chosen task, and the next receipt reports how it was spent.

- **Write a plain-words "what changed in your queue because of cards" digest** — FEATURE — value 3 — effort S — risk low — category: legibility
  Why: T-0795 (close-out legibility) is deferred, and the user keeps asking for receipts that don't need decoding. Assumption: ledger rows exist once the call ledger lands.
  Done when: a digest, shown at session start, lists in plain sentences the cards called, tasks they helped close, and the one card that failed most, and it fits in 8 lines.

Next question: what does the user actually do by hand each week that no brainstorm has measured, and can a week of transcripts give us a ranked list to build cards from first?
Next question: which "big model" card kinds (checklist, fact pack, verifier) does Claude follow when it is offered one, as opposed to ignoring it, and how would we measure that before we write a hundred of them?
