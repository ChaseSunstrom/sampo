# Brainstorm — lens: delight

- **Show "caught before you saw it" as a ticking tally** — FEATURE — value 5 — effort S — risk low — category: close receipt
  Why: the user said "I shouldn't even need to say stuff like that"; the joy is evidence that the miss never reached them. Assumption: pre-show critics log each catch.
  Done when: closing a UI task prints one line such as "3 caught before you saw it: empty grid slot, clipped label, off-palette colour", sourced from critic logs, and prints nothing when the count is zero.

- **Open every UI change as reference-versus-render** — FEATURE — value 5 — effort M — risk low — category: visual QA
  Why: the empty grid slot beside TESTS (T-3755) was found by the user; the reference board look exists (T-3659). A side-by-side with differences circled is the thing people show others.
  Done when: a UI task close attaches one image pairing the reference with the render, and the deliberate-flaw fixture shows its flaw outlined.

- **Light the phrase that made a retrieval match** — FEATURE — value 4 — effort S — risk low — category: retrieval explainability
  Why: recall, which and callcards are lexical or vector with no visible reason. Seeing why a lesson matched builds trust and shows when synonyms bind. Assumption: shadow semantic scoring can return the best-matching span.
  Done when: `sampo recall` output marks the matched span for each hit, and a synonym-only hit reads "matched by meaning: X ≈ Y".

- **Draw the cascade as a small staircase glyph** — FEATURE — value 3 — effort S — risk low — category: cascade visibility
  Why: small-first, escalate-on-low-margin is invisible today, so free local work goes unnoticed. A glyph like ▁▃▇ on each decision shows how far it climbed.
  Done when: every cascaded decision in `sampo status` or the Board shows its stage, and a test forces an escalation and checks the glyph.

- **Let a ceiling announce itself when it binds** — FEATURE — value 5 — effort M — risk med — category: meta-miss
  Why: ponytail notes ("if synonyms start to matter") never fire because nothing measures them. A tripwire that reads "recall's lexical ceiling just bound: 12% of queries missed by synonym" is the opposite of the user finding out first.
  Done when: one ceiling has a live probe and a fixture that trips it, surfacing a single-line notice once per ceiling.

- **Predicted-correction preview before close** — FEATURE — value 5 — effort M — risk med — category: feed-forward quality
  Why: the user's pattern is correcting after the fact. A local model reads past steers and writes "you would probably say: …" as a check before showing. Assumption: embedding-retrieved steers plus a local generator are enough.
  Done when: a seeded replay of 10 past corrections has the preview naming the right one in at least 6, and it never blocks the close.

- **Show the first-time-right rate as a climbing number** — FEATURE — value 4 — effort S — risk low — category: progress
  Why: the whole ask is "right the first time". One number in `sampo doctor` and the Board, the share of closes with no user correction in the next session, lets them see it rise.
  Done when: the number is computed from ledger data, with its sample size, and degrades to "not enough data" under 10 closes.

- **Fold the 325-item inbox into themes with a visible merge** — FEATURE — value 4 — effort M — risk low — category: inbox
  Why: 325 items is a pile. A "folded 41 near-duplicates into 9 themes" moment, with an undo, is satisfying and uses the local embedders.
  Done when: a dedupe run proposes clusters, applies none without confirmation, and one undo restores the original items byte-for-byte.

- **Show a "free-token dividend" meter** — FEATURE — value 4 — effort S — risk low — category: cost
  Why: local models are free and frontier tokens scarce, but nobody sees the exchange rate. "Local stages absorbed 184k tokens this week" makes the pipeline worth having.
  Done when: each pipeline stage logs tokens it kept from frontier calls, and `sampo doctor` prints the weekly sum.

- **Wild: a pre-mortem postcard in the user's voice** — FEATURE — value 3 — effort M — risk low — category: pre-mortem
  Why: the three likeliest things you'd complain about, written as three terse lines before a big task. Assumption: the user's past messages give enough style to imitate without being annoying.
  Done when: tasks above size M carry a three-line postcard in the brief, and an off setting hides it.

- **Wild: a three-model chorus that votes with a tiny bar** — FEATURE — value 3 — effort M — risk low — category: self-consistency
  Why: qwen3.5:9b, gemma4 and gpt-oss:20b are installed and free. On a contested decision, show a three-segment bar, with agreement as quiet and a split as a lit "they disagree here".
  Done when: one decision type runs three local models, renders the bar, and escalates to a frontier model only on a split.

- **Wild: a ghost reviewer that screenshots the pane and says one sentence** — FEATURE — value 4 — effort L — risk med — category: visual critic
  Why: UI flaws like the empty slot are visible to a vision model before the user sees them. One honest sentence ("TESTS leaves a gap on the right at 3 columns") is delight and a gate. Assumption: a local vision model fits the 16 GB card.
  Done when: running it on the known-bad Board fixture names the empty slot, and on a clean Board it stays silent.

- **Wild: a speculative pre-fetch that is ready when you type** — PERFORMANCE — value 3 — effort M — risk low — category: latency
  Why: while the user is idle, the local reranker can precompute the likely next injection under the 10 KB budget, so the first turn feels instant. Assumption: the next-ask prediction is good enough to hit.
  Done when: a measured fraction of turns reuse a prefetched pack with no added hook latency, and a miss costs nothing.

Next question: Which one of these pre-show catches would the user be most pleased to see in the first week, so that is the one to build and prove first?
Next question: Does a pleasant surprise (a caught flaw, a folded inbox) need to be rare to stay delightful, and what is the quiet threshold?
