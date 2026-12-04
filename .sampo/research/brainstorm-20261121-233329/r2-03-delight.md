# Brainstorm — lens: delight

- **Print a one-line "card saved you" receipt after every call** — FEATURE — value 4 — effort S — risk low — category: feedback
  Why: no calls.jsonl exists, so nobody sees cards working; the pack's own gap is "exists ≠ used ≠ effective". A receipt such as `py-callers: 3 files not read, 0.4s, checker passed` makes use visible and gives the user something to show. Assumption: results already carry enough to estimate the saving.
  Done when: a `sampo card call` that applies prints one receipt line naming the card, the files not read and the time, and a test pins the format.

- **Give each card a name, a one-line personality and an emoji-free glyph** — FEATURE — value 3 — effort S — risk low — category: identity
  Why: 73 cards are a pile of slugs like `css-*` and `jsonl-*`. The Sampo look is runestone and forge, so a rune-stamped card name makes `sampo card list` read like a deck. Assumption: card.json can take an optional `glyph` and `blurb` field.
  Done when: `sampo card list` shows a glyph and blurb for each card, and a card without them still renders.

- **Show a card's result as an animated diff before apply** — FEATURE — value 4 — effort M — risk low — category: preview
  Why: apply only happens if the checker passed and the files are unchanged, so a preview is safe. Motion that explains state is the Sampo design language. Assumption: the Board can render a diff pane from scratch-copy bytes.
  Done when: `sampo card call NAME --preview` shows the unified diff and checker verdict in the terminal, writes nothing, and the Board shows the same diff with a fade-in per hunk.

- **Add a "card of the day" line to session start** — FEATURE — value 3 — effort S — risk low — category: discovery
  Why: Claude Code sessions never see cards, and the 73 cards are mostly unknown. A rotating, relevant example (ranked by the repo's stack) teaches by surprise. Assumption: pick() can rank with no task text, using the stack.
  Done when: session start prints one line `card: py-outline — try: sampo card call py-outline file=…` chosen from cards matching the repo's languages.

- **Light up the card on the Board when it is called** — FEATURE — value 3 — effort M — risk low — category: board
  Why: the Board already has a card and moon library panel, and heat is the "running now" signal in the forge design. A spark on the card tile at call time makes cards feel alive. Assumption: call events reach the snapshot.
  Done when: a call produces a visible glow on the matching tile for about 2 s, honouring reduced motion, and the snapshot fixture test covers it.

- **Write a plain-words explanation for every non-applied result** — FEATURE — value 4 — effort S — risk low — category: errors
  Why: results are typed (bad_input, checker_failed, stale, environment), and a bare type is a dead end for a model or a person. Each type gets a one-sentence cause and a next step. Assumption: the type set is closed.
  Done when: each of the six result types prints a cause and a next command, and a test asserts none is empty.

- **Give the empty card panel a starter hand** — FIX — value 3 — effort S — risk low — category: empty state
  Why: with no calls recorded, the panel has nothing to show. It could instead show "3 cards that fit this repo, none tried yet" with a copyable command each. Assumption: the panel can read pick() output.
  Done when: with an empty calls ledger, the panel lists up to three repo-fitting cards with a try-it command.

- **Add `sampo card try`, a zero-risk demo of any card on a built-in sample file** — FEATURE — value 3 — effort S — risk low — category: onboarding
  Why: a newcomer cannot judge a card without a real call, and a real call needs good inputs. Each card's `tests.json` already holds examples. Assumption: tests.json examples are runnable as is.
  Done when: `sampo card try NAME` runs the first test example in scratch, prints input, output and receipt, and touches no repo file.

- **Wild: Let a card print its own "boxed art" run, like a forge strike animation, in the terminal** — FEATURE — value 2 — effort M — risk low — category: motion
  Why: wild. The 33 panel/art SVG drawers already exist, but are used only as outputs. A tiny terminal animation (anvil strike, spark per file changed) on a successful apply makes people show it off. Assumption: the terminal renderer can take a small frame set, and this is off when not a TTY.
  Done when: on a TTY, an apply plays a under-1-second strike frame; piped output and `NO_COLOR` print only the receipt.

- **Wild: Collect cards like a deck, with rarity set by measured value** — FEATURE — value 3 — effort M — risk med — category: gamification
  Why: wild. The planned ledger offered → called → passed → saved can drive a visible rarity (common to rune-stamped) so a card that really saves turns earns a gold edge. Assumption: saved-turn estimates are honest enough not to mislead; otherwise it rewards the wrong cards.
  Done when: `sampo card list --deck` shows a rarity per card derived from ledger numbers, and a card with zero calls can never be above common.

- **Wild: Hold a "card duel" spectator view where a local model and Claude race the same card scenario, side by side** — FEATURE — value 3 — effort L — risk med — category: spectacle
  Why: wild. The bench already runs cards-on against cards-off for local models, and the user cares about the big-versus-local question. A two-lane replay with cost and time ticking up is a thing people would share. Assumption: bench runs record enough timing to replay.
  Done when: the Board can replay one bench scenario as two lanes with live cost and time counters, from recorded data only and with no new model calls.

- **Wild: Let a card sign off with a one-line haiku-style summary of what it changed in the commit trailer** — FEATURE — value 2 — effort S — risk low — category: charm
  Why: wild. Land messages for card-made edits are otherwise anonymous, and a short human line such as `by card json-sort-keys: 4 files, checker green` makes history legible. Assumption: a trailer does not break the merge train's message checks.
  Done when: a landed lane whose diff came from a card call carries a `Card:` trailer, and the train accepts it.

- **Celebrate the first real call of each card** — FEATURE — value 2 — effort S — risk low — category: milestone
  Why: 73 cards with no calls means a "first time used" moment is rare and informative. Assumption: the ledger can tell first from later calls.
  Done when: the first recorded call of a card prints a one-time "first use" line and later calls do not.

Next question: Which of these touches should be on by default, and which behind a setting so unattended sessions stay quiet and cheap?
Next question: What does a model (Claude or local) see in its own context when a receipt prints, and does it nudge it to use cards again or just add noise?
