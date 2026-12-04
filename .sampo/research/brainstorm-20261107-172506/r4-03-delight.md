# Brainstorm — lens: delight

- **Show the match as a lit phrase** — FEATURE — value 4 — effort S — risk low — category: retrieval polish
  Why: recall, which and "Solved before" hints are lexical or embedding with no visible reason; the user can't tell why a lesson surfaced. Highlighting the matched stems, or the nearest sentence by embedding, makes a hit trustworthy and a miss legible.
  Done when: every injected lesson or `sampo which` result prints its matching phrase, and a test asserts the phrase is a substring of the source note.

- **Mark the cascade with a staircase glyph** — FEATURE — value 3 — effort S — risk low — category: status line
  Why: assumption: small-model-first cascades will exist; escalations are invisible, so the user can't feel that cheap stages did the work. A one-character tier mark (▁▃▅) beside each model-made decision shows which rung answered.
  Done when: `sampo status` and close receipts show a tier glyph per model-made decision, and a no-Ollama run shows the zero-model rung.

- **Print "caught before you saw it" at close** — FEATURE — value 5 — effort M — risk low — category: close receipt
  Why: the user's complaint is that Sampo improves only after they name a miss (the empty grid slot, CPU). Pre-show critics fixing things silently earn no credit, so the feed-forward value is invisible.
  Done when: a close receipt lists each critic fix made before first display (e.g. "layout: empty slot beside TESTS filled"), one line each, and is absent when nothing was caught.

- **Side-by-side reference versus render for UI work** — FEATURE — value 4 — effort M — risk low — category: UI QA
  Why: T-3755 exists because the user spotted a flaw; they steered toward "the reference board look". A single composite image (reference left, render right, flagged cells ringed) makes the check a thing people can glance at and show.
  Done when: a UI task close attaches one composite PNG, and a seeded empty-slot fixture shows its ring.

- **Fold merged inbox items visibly** — FEATURE — value 3 — effort S — risk low — category: inbox
  Why: 325-item inbox; dedupe by embedding is proposed elsewhere, but silent merges feel like loss. Showing "3 → 1" with expandable originals makes the cleanup satisfying and reversible.
  Done when: `sampo inbox` shows a fold marker with count, the originals remain listable, and an unfold command restores them.

- **Show a first-time-right rate that climbs** — FEATURE — value 4 — effort M — risk low — category: motivation metric
  Why: the whole run is about not needing failure first. A rolling number (tasks closed with zero user corrections after "done") as a small sparkline in the morning card turns the goal into something watchable.
  Done when: the morning card shows the rate with a 30-day sparkline computed from closes and follow-up steers, and a fixture with known corrections yields the expected number.

- **Let a ceiling announce itself when it binds** — FEATURE — value 4 — effort M — risk low — category: ceilings
  Why: ponytail notes ("embeddings if synonyms matter") never fire because nothing measures them. A one-line banner "recall: 4 synonym misses this week, upgrade ready" turns a dormant comment into a visible, welcome nudge.
  Done when: a registered ceiling probe crossing its threshold prints exactly one banner in `sampo doctor` and the next session start, then stays quiet once acknowledged.

- **Preview the predicted correction before close** — FEATURE — value 5 — effort M — risk med — category: pre-mortem
  Why: the user says "I shouldn't even need to say that". Showing "you'd probably say: …" drawn from the nearest past steers, and fixing it first, makes the system feel like it knows them. Assumption: a local model can phrase it adequately.
  Done when: before close, up to two predicted objections with the steer each came from are shown, and a replay of three past misses produces the matching prediction.

- **Meter the free-token dividend** — FEATURE — value 3 — effort S — risk low — category: cost visibility
  Why: local models are free and frontier tokens scarce; the user can't see local stages paying off. A weekly "local stages handled N calls, ~X frontier tokens avoided" line makes the pipeline's worth tangible.
  Done when: `sampo doctor` prints the dividend, computed from logged stage calls and their would-be prompt sizes.

- **Draw failing lexical-vs-semantic disagreements as a tiny "second opinion" bar** — FEATURE — value 3 — effort S — risk low — category: retrieval polish
  Why: shadow-comparing BM25 and embeddings yields free disagreement data; surfacing "lexical and semantic agree ▮▮▮ / split ▮▮▯" on a lookup makes the trust level felt.
  Done when: lookup output carries an agreement mark, and a synonym-only query shows "split".

- **Wild: Ghost reviewer that says one sentence about the screenshot** — FEATURE — value 4 — effort M — risk med — category: visual QA
  Why: wild. A local vision model looks at the rendered pane and writes one plain sentence ("the TESTS panel has an empty cell on its right") before the user sees it; reading a human sentence is more convincing than a lint code.
  Done when: each UI task close includes the sentence, and a seeded flawed layout yields a sentence naming the flaw.

- **Wild: Speculative prefetch, ready when you type** — PERFORMANCE — value 4 — effort L — risk med — category: latency feel
  Why: wild. Local GPU is idle while the user thinks; embedding and reranking likely lessons for the open task in advance means the injected context appears instantly and the hook stays inside its budget.
  Done when: a hook with a warm prefetch cache answers with zero model calls and is measurably faster in `bench_hooks.py`.

- **Wild: Pre-mortem postcard in the user's voice** — FEATURE — value 3 — effort M — risk low — category: planning
  Why: wild. Before a big plan, a short postcard "Dear future me, the user was annoyed because…" generated from past steers makes risk review something people share and laugh at, while carrying real checks.
  Done when: tasks tagged big show a postcard of three lines, each citing a retrieved steer id.

- **Wild: Free-GPU dream morning** — FEATURE — value 4 — effort L — risk med — category: overnight
  Why: wild. Overnight, idle GPU replays yesterday's closes against current local models and writes "things I'd have flagged" into the morning card, so the user wakes to catches rather than complaints.
  Done when: after a scheduled run the morning card lists regrets with task ids, empty runs print nothing, and without Ollama the run is skipped with a one-line note.

Next question: Which of these signals does the user actually read at close versus ignore, so we know where a one-line delight earns attention instead of becoming noise?
Next question: What does a "caught before you saw it" tally look like when critics are wrong, and how does the user mark a false catch cheaply?
