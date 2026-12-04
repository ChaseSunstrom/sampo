# Brainstorm — lens: delight

- **Print a "card saved you" receipt after every call** — FEATURE — value 4 — effort S — risk low — category: feedback
  Why: no calls.jsonl exists and nobody sees cards work; a one-line receipt (turns avoided, seconds, the by-hand equivalent) is the first visible proof. Assumption: the by-hand turn count can be estimated from the card's declared steps.
  Done when: `sampo card call py-outline file=x.py` ends with a line like `saved ~3 reads · 0.4 s · by hand: grep -n "def " x.py`, and a test asserts it.

- **Deal a three-card hand at session start** — FEATURE — value 4 — effort M — risk low — category: session start
  Why: "exists ≠ used": the catalogue is invisible to Claude sessions. A hand of three cards ranked for the open task, byte-stable for the prompt cache, shown in the statusline and the first brief line. Assumption: the existing `pick()` ranker is good enough to deal from.
  Done when: a new session prints three named cards with a one-line purpose each, and the same task yields the same hand twice.

- **Stamp every result as a card** — FEATURE — value 3 — effort S — risk low — category: terminal polish
  Why: results are typed (applied, facts, bad_input, stale…) but a bare typed result is dull. A small boxed result with name, outcome glyph and next step makes the outcome scannable and screenshot-able. Assumption: terminal supports box drawing; fall back to ASCII.
  Done when: each of the six result types renders a distinct stamp and the plain mode is identical in `--plain`.

- **Light the card on the Board when it is called** — FEATURE — value 4 — effort M — risk low — category: Board motion
  Why: the Board already has a "card and moon library" panel, but with no ledger it is an empty state. A call pulses the card in forge-heat colour and fades, so cards visibly "play". Assumption: the ledger from earlier ideas exists.
  Done when: a call in a test run makes the Board snapshot carry a `last_called` entry and the panel renders an animated highlight honouring reduced motion.

- **Give the empty card panel a starter hand** — FIX — value 3 — effort S — risk low — category: empty state
  Why: with zero real calls the panel has nothing to show; an illustrated empty state with "try `sampo card try py-outline`" turns a dead panel into an invitation.
  Done when: with no calls the panel shows three runnable example commands, and a snapshot test covers it.

- **Add `sampo card try`, a zero-risk demo on a built-in sample file** — FEATURE — value 4 — effort S — risk low — category: onboarding
  Why: nobody has called a card outside tests; a try verb runs any card on a bundled sample in scratch, showing input, output and checker verdict, with no repo touched.
  Done when: `sampo card try NAME` works for every built-in non-SVG card and exits 0 offline.

- **Celebrate the first real call of each card** — FEATURE — value 2 — effort S — risk low — category: delight
  Why: 73 cards have never fired; marking "first call ever" with a distinct line and a ledger flag makes adoption a visible milestone. Assumption: the ledger exists.
  Done when: the first call of a card prints `first call ever`, the second does not.

- **Print any card as a shareable trading-card SVG** — FEATURE — value 3 — effort M — risk low — category: sharing
  Why: the project already has SVG drawers and a strong visual identity (Kirjokansi, forge). A card face with name, kind, purpose, measured savings and rarity is something people show others. Assumption: savings data exists from the ledger.
  Done when: `sampo card print NAME > card.svg` yields a valid SVG that renders deterministically (golden-file test).

- **Wild: Collect cards like a deck, rarity set by measured value** — FEATURE — value 3 — effort M — risk med — category: gamification
  Why: wild. Rarity from real saved turns and pass rate makes "use cards" a collecting habit, and a legendary card is one that actually earned its place. Assumption: rarity is derived only from measured data, never from vanity counts, to avoid gaming.
  Done when: `sampo card deck` lists owned cards by rarity, and rarity changes only when ledger numbers cross documented thresholds.

- **Wild: Spectator duel: a local model and Claude race the same card scenario** — FEATURE — value 4 — effort L — risk med — category: Board
  Why: wild. The bench already has cards-on and cards-off arms; rendering them as two lanes racing on the Board turns a dull benchmark into something to watch, and shows the user whether local-plus-cards closes the gap.
  Done when: `sampo watch --web` shows a duel view with two progress lanes, cost and elapsed per arm, fed from a recorded bench run.

- **Wild: Let a failed call apologise usefully** — FEATURE — value 3 — effort S — risk low — category: error text
  Why: wild. Failed calls (`checker_failed`, `stale`, `environment`) are where trust is lost; a one-sentence, human-voiced explanation plus the single next step, with the by-hand fallback, makes failure feel like help.
  Done when: every non-applied result type returns a `say` field of at most 2 sentences naming the next command, checked by a test over all result types.

- **Wild: Draw a three-card spread for the day's queue** — FEATURE — value 3 — effort S — risk low — category: queue
  Why: wild, playful: `sampo spread` reads the open queue and lays out past (last closed), present (in focus) and future (next task) with the best card for each, a charming entry point to the ranker.
  Done when: `sampo spread` prints three labelled slots each with a ranked card, and is deterministic for a fixed queue.

- **Show a "new in your deck" digest at session start** — FEATURE — value 3 — effort S — risk low — category: session start
  Why: 92 requests and authored cards arrive in the background and the user never hears of them; one line saying which cards were added or proved since last session closes the loop on "actually have them be used".
  Done when: after a card is added, the next session start prints it exactly once.

- **Give each card a one-line flavour name and glyph** — FEATURE — value 2 — effort S — risk low — category: identity
  Why: ~70 cards named `css-*`, `json-*` blur together; a short human phrase (e.g. "the outline-drawer") makes them memorable to say and see in the statusline. Assumption: text-only glyphs, no emoji, per prior steer on style.
  Done when: `sampo card list` shows a flavour column and every card has one, enforced by the admission check.

Next question: What would make a user want to open the card panel on their own, with no prompt from Sampo, and what number would they check first?
Next question: Which delight touches are free of token cost and could ship without waiting for the card ledger?
