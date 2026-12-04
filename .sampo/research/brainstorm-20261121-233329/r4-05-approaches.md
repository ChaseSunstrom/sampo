# Brainstorm — lens: approaches

- **Start every card as a runbook and promote it by evidence** — FEATURE — value 5 — effort M — risk low — category: authoring
  Why: no calls.jsonl exists and 92 requests sit undrained, so code-first authoring is a bottleneck that nobody has shown pays. A markdown runbook (steps, commands, expected output) is usable by Claude and local models the same day. Trade-off: runbooks have no checker, so they are weaker until promoted. Ladder: note → runbook → checker-only → generator, with each rung unlocked by logged calls and passes.
  Done when: `sampo card list` shows a rung per card, and a runbook with 5 logged successful calls produces a promotion task automatically.

- **Promote the existing `sampo do` routines to cards first** — FEATURE — value 4 — effort S — risk low — category: simplicity
  Why: the pack says do-routines are used and cards have zero real calls. Wrapping proven routines gets real use data in a day, with no new authoring. Trade-off: it adds no new capability, only reach.
  Done when: the 5 most-called do-routines each have a card whose call is recorded in the ledger from a live session.

- **Hide a held-out test slice from the card writer** — SECURITY — value 4 — effort M — risk low — category: card integrity
  Why: local-model writers see tests.json, so a gen.py can hardcode the expected outputs and still pass. Assumption: the grow path hands the writer the full tests. The writer sees 70% of the cases and admission runs the rest. Trade-off: needs enough cases per card.
  Done when: a planted gen.py that hardcodes the visible cases fails admission on the hidden slice.

- **Admit generators only against a reference-tool differential** — FEATURE — value 4 — effort M — risk med — category: card quality
  Why: the readers (py-outline, py-callers) have reference oracles in ctags, tree-sitter or `python -m ast`. Where a standard tool exists, the new card must agree with it on a corpus. This catches wrong cards a self-written checker would miss. Trade-off: only works where a reference exists.
  Done when: a deliberately wrong py-callers variant is rejected by diffing against the reference output.

- **Allocate authoring budget to areas by observed use** — FEATURE — value 4 — effort S — risk low — category: agents
  Why: the user wants a "crap ton" of cards "and actually have them be used". Unconditional bulk authoring risks adding unused cards. A bandit gives each area 5 cards, measures offered→called, and funds the areas with use. Trade-off: slower in cold areas, so keep a small exploration share.
  Done when: the authoring queue prints each area's share and the use rate behind it, and a zero-use area stops growing after its quota.

- **Ship big-model cards as pinned subagent definitions** — FEATURE — value 4 — effort M — risk med — category: big models
  Why: Claude Code natively discovers agent files, and the pace rule already pins subagent models (T-5562). A review-lens or planning card becomes an `agents/*.md` file with a model, a tool allowlist and a rubric, so Claude uses it with no MCP work. Trade-off: it consumes subagent budget and is not deterministic.
  Done when: a generated card-agent is launched from a real session and its report passes the schema check.

- **Lift MUST/NEVER rules from stack-library prose into checker cards** — FEATURE — value 4 — effort M — risk med — category: coverage
  Why: `sampo lib` already holds per-language knowledge that agents read and may ignore. A cold model proposes one checker per rule, and each is admitted only with a violating and a clean fixture. Trade-off: many rules are not mechanically checkable, so skip those.
  Done when: one stack card yields at least 3 admitted checkers that flag a planted violation.

- **Add `sampo card why NAME` and a watch-mode dev loop** — FEATURE — value 3 — effort S — risk low — category: developer experience
  Why: the bottleneck is "exists ≠ used". `why` prints the rank score, the matched examples and the reason a card was or wasn't offered for a task. `dev` reruns tests and the checker on every save. Trade-off: it is a debugging aid, not a capability.
  Done when: `card why py-outline task=T-5565` lists the scoring terms, and `card dev` re-runs within 2 s of a save.

- **Plant honeytoken files in each card's scratch copy** — SECURITY — value 3 — effort S — risk low — category: card sandbox
  Why: authored cards run in the Landlock jail, but nothing shows that a gen.py never reads outside its declared files. A decoy secret file in scratch makes any read of it, or any appearance of it in output, an automatic `checker_failed` plus quarantine. Trade-off: it only catches reads inside the scratch tree.
  Done when: a test card that reads the decoy is rejected, and the honest card library passes untouched.

- **Wild: Use a card's checker as a `git bisect` predicate** — FEATURE — value 3 — effort M — risk low — category: debugging
  Why: assumption: checkers are cheap, deterministic and confined, which is what `bisect run` needs. `sampo card bisect css-audit good=HEAD~200` finds the commit where a check first went red. The 36 audit cards become history tools too.
  Done when: bisecting a planted regression across 30 commits returns the right commit in one command.

- **Wild: Offer a card to the human at their own shell prompt** — FEATURE — value 3 — effort S — risk low — category: surfaces
  Why: assumption: the user hand-runs many chores outside agent sessions. A bash/zsh preexec hook matches the typed command against card examples and prints a one-line "card X does this" hint. It never blocks and never runs anything. This is the only surface nobody listed that is not an agent.
  Done when: typing a matching `grep -rn def` prints the hint, and the hint appears in the ledger as an offer.

- **Wild: Let every Claude escalation return a card draft along with its answer** — FEATURE — value 4 — effort M — risk med — category: big models
  Why: `sampo code` already has one escalation per card. When the local model escalates to Claude, the prompt also asks for a `card.json` + checker sketch for the same chore. Each time the small model is stuck it pays down the deck, and the drafts go through the usual admission. Trade-off: slightly higher escalation cost.
  Done when: an escalation in the bench produces a draft that enters `card grow` and is admitted or rejected on tests.

- **Wild: Cap each area at 12 cards and fill the cap by tournament** — CLEAN — value 3 — effort M — risk low — category: simplicity
  Why: the user asks for "a crap ton" but the pack shows 73 cards with no use. A fixed area cap, with candidates competing on the bench and the loser retired, keeps catalogue growth proportional to measured gain. Trade-off: it limits breadth by design.
  Done when: the 13th card in an area is admitted only by displacing a measurably worse one.

Next question: do the 36 authored audit cards and the 37 built-ins give different use rates once any ledger exists, and is the gap a ranking problem or a naming problem?
Next question: which of the user's own listed chores (conflicts, fix rounds, red trunk) would a card with a checker actually have prevented, by replaying their closed tasks?
