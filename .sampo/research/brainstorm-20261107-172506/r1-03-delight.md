# Brainstorm — lens: delight

- **Show the retrieval answer's "why it matched" as a lit phrase** — FEATURE — value 4 — effort S — risk low — category: retrieval UX
  Why: lookups are BM25 today and users can't tell if a hit is lexical luck or semantic. Once embeddings and a reranker land, a hit that shares no words with the query ("synonym rescue") should be visibly marked.
  Done when: `sampo recall`/`which` output tags each hit "exact", "stem" or "meaning", and a test with a zero-word-overlap query shows the "meaning" tag.

- **Print a one-line "caught before you saw it" at close** — FEATURE — value 5 — effort M — risk low — category: feed-forward quality
  Why: the user's frustration is having to name misses ("I shouldn't even need to say stuff like that"). Pre-show critics that fix things silently are invisible; a count with the specific fix ("empty grid slot beside TESTS, fixed") makes the invisible work felt.
  Done when: a task that triggers a pre-show critic fix prints that line in the close receipt; one that triggers none prints nothing.

- **Open every UI change with a side-by-side: reference vs. render** — FEATURE — value 4 — effort M — risk low — category: visual QA
  Why: the Board work was steered by "like the reference"; T-3755's gate catches layout flaws but the user still has to compare by eye.
  Done when: finishing a UI task writes one PNG with reference left, render right, and a critic-model verdict strip, linked in the close.

- **Give each steer a "would they have to say this?" checkmark on the close** — FEATURE — value 4 — effort M — risk low — category: steer rubric
  Why: the standing steers list is long and each is a rubric already written. A local model scoring the diff against the five nearest steers (embedding-retrieved) turns past complaints into a pre-flight checklist.
  Done when: close shows "checked against N of your steers" with the nearest steers named, on a seeded diff that violates one, the check flags it.

- **Let upgrade ceilings announce themselves when they bind** — FEATURE — value 5 — effort M — risk low — category: meta-miss
  Why: ponytail notes name "if synonyms start to matter" but nothing measures it. A `sampo ceilings` verb lists each note with its measure and a green/amber/"bound" lamp.
  Done when: the verb lists every ponytail comment with a measure, and an injected synonym-miss case flips one lamp to "bound" in `sampo doctor`.

- **Make the cheap-model cascade visible as a small "stairs" glyph** — FEATURE — value 3 — effort S — risk low — category: observability
  Why: cascades (small model, escalate on low confidence) save frontier tokens, but the user can't see it working. A glyph per decision (stayed on step 1 / climbed to 3) makes the saving felt.
  Done when: the status line shows last-N decisions as stairs, and a forced low-confidence case shows a climb.

- **Offer a "did you mean this?" before the user types the correction** — FEATURE — value 4 — effort M — risk med — category: prediction
  Why: past corrections are in the steers/inbox. Retrieve-rerank the closest past correction to the draft's shape and show it as a ghost line the user can accept with one key.
  Done when: on a replayed history where the user later said X, the ghost line for X appears before the correction at ≥ a stated hit rate in a bench.

- **Dedupe the 325-item inbox with a visible "merged these" fold** — FEATURE — value 4 — effort M — risk low — category: inbox
  Why: 325 items and repeated "Later from T-xxxx" shells; embedding clusters would collapse them, and a fold animation/readout shows what merged and why.
  Done when: `sampo inbox` shows clusters with member counts, each expandable, and merging is undoable in one command.

- **Wild: let the Board's SESSIONS orbit show the model each session called** — FEATURE — value 3 — effort M — risk low — category: board delight — wild
  Why: SESSIONS already orbits live sessions; adding small moons for each local model call (embedder, reranker, classifier) with pulses makes the "free local stages" tangible.
  Done when: Board panel shows a pulse per local call over a recorded session replay, still under reduced motion.

- **Wild: a "pre-mortem postcard" written in the user's voice before big tasks** — FEATURE — value 4 — effort M — risk med — category: feed-forward — wild
  Why: the user's pushback has recognizable phrasing in steers. A local model drafts "I'll be annoyed if…" lines from history before work starts; the work is checked against them.
  Done when: a task start writes 3 postcards to the task note under 1 KB, and the close references each as held/not.

- **Wild: a "second opinion chorus" of three small models that votes with a tiny bar** — FEATURE — value 3 — effort M — risk low — category: self-consistency — wild
  Why: local inference is free; three small models agreeing is cheap self-consistency, and disagreement is the abstain signal. Showing votes as three notches makes confidence tangible.
  Done when: a classifier call returns the three votes, and the display shows 3/3, 2/3 or split; split routes to escalation.

- **Wild: a "ghost reviewer" that screenshots the pane and says one sentence aloud-in-text** — FEATURE — value 4 — effort L — risk med — category: visual QA — wild
  Why: the user found the empty grid slot by eye; a local vision model reading every UI render and writing one honest sentence ("TESTS has an empty slot beside it") is that eye.
  Done when: on the known empty-slot screenshot the critic's sentence names the gap, and a clean screenshot yields silence.

- **Show the first-time-right rate as a number that climbs** — FEATURE — value 4 — effort S — risk low — category: measurement
  Why: the whole ask is "right the first time"; tasks closed with zero user corrections afterward, as a rolling rate, is the honest scoreboard.
  Done when: `sampo doctor` prints the rate over last 30 tasks and the definition, computed from ledger data.

Next question: Which single pre-show critic (layout, steer rubric, or pre-mortem) catches the most real user corrections in a replay of the last 30 days, so it ships first?
