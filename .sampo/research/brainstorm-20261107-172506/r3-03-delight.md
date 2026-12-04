# Brainstorm — lens: delight

- **Show the lookup's matched phrase lit in the result** — FEATURE — value 4 — effort S — risk low — category: retrieval polish
  Why: recall, which and callcards are lexical or embedded with no "why it matched" shown; when semantic retrieval lands the user can't tell if a hit is a synonym or a stem. Seeing the lit phrase (or "matched by meaning: 'flaky' ≈ 'intermittent'") builds trust and exposes bad matches.
  Done when: `sampo recall <q>` prints each hit with the matched stems or nearest-sentence highlighted, and a test shows a synonym-only hit labelled "by meaning".

- **Print "caught before you saw it" at close** — FEATURE — value 5 — effort S — risk low — category: close receipt
  Why: the user's complaint is having to name misses ("I shouldn't even need to say that"). Feed-forward critics work invisibly, so the user never learns they helped. One line counting flaws a critic fixed pre-show makes the quiet win visible.
  Done when: closing a task that had a critic-driven fix prints one line naming it (e.g. "fixed an empty grid slot beside TESTS before showing"); none printed when nothing was caught.

- **Draw the cascade as a small staircase glyph** — FEATURE — value 3 — effort S — risk low — category: status line
  Why: small-to-large cascades (0.6B → kNN → 9B → frontier) are invisible. A `▁▃▅` glyph per decision showing which stage answered tells the user at a glance whether the free models are carrying the load.
  Done when: `sampo status` shows the last N decisions as stair glyphs with the answering stage, and the glyph degrades to a plain letter without a unicode terminal.

- **Side-by-side reference vs render for every UI change** — FEATURE — value 5 — effort M — risk med — category: UI QA
  Why: T-3755 exists because the user had to point out an empty grid slot; the reference board look is already a stated target. Showing the pair, with a critic's one-sentence verdict, makes the check tangible and shareable.
  Done when: a UI task close attaches a screenshot pair plus a layout-lint verdict; a deliberately broken grid produces a failing verdict in a test.

- **Let a ceiling announce itself when it binds** — FEATURE — value 4 — effort M — risk low — category: meta-miss
  Why: the meta-miss ask (ponytail "if synonyms start to matter" notes with no measure). A one-time toast at session start — "recall missed 3 synonym queries this week; the embedding upgrade is now worth it" — replaces the user asking "why never?".
  Done when: a seeded ceiling whose probe crosses its threshold prints exactly one announcement at the next session start and then stays quiet until it changes.

- **Predicted-correction preview before close** — FEATURE — value 5 — effort M — risk med — category: feed-forward quality
  Why: the user's recurring need is to not be the one who says it. A local model retrieves the nearest past steers and shows "you'd probably say: …" with a one-key fix or dismiss. Dismissals are logged so wrong guesses go quiet.
  Done when: a close on a diff resembling a past steer shows the preview citing that steer's id; a dismissed preview doesn't reappear for that steer on that artifact kind.

- **Free-token dividend meter** — FEATURE — value 4 — effort S — risk low — category: status line
  Why: local models are free and frontier tokens scarce, yet nothing shows what the cheap stages saved. A running "local stages absorbed ~38k frontier tokens today" makes the pipeline's payoff felt, and exposes stages that save nothing.
  Done when: `sampo status` and the morning card show tokens avoided per pipeline stage, computed from logged calls, not estimated.

- **Merged-fold view for inbox dedupe** — FEATURE — value 3 — effort S — risk low — category: inbox
  Why: 325 inbox items; dedupe by embedding is proposed elsewhere but the user won't trust silent merges. Show a collapsed row "7 items ▸ one theme" that expands to the originals, with an unmerge key.
  Done when: `sampo inbox` renders clusters as folds with member counts, and unmerge restores the exact original items.

- **Tell the user what a degraded run skipped** — FEATURE — value 4 — effort S — risk low — category: graceful degradation
  Why: constraint says features must degrade cleanly without Ollama or a GPU. Silent degradation makes quality look random; a dim one-liner "no reranker this session: results are keyword-only" explains a worse answer before the user blames Sampo.
  Done when: with Ollama stopped, the first lookup prints one degradation line naming the missing stage; with it running, nothing prints.

- **Wild — A pre-mortem postcard in the user's voice** — FEATURE — value 4 — effort M — risk med — category: pre-mortem (wild)
  Why: before big tasks a local model writes a short postcard — "it's Friday, I'm annoyed because the pane scrolls past the dock…" — drawn from retrieved past complaints. It's playful, memorable, and surfaces the likeliest miss before work starts.
  Done when: starting an L task prints a ≤3-line postcard citing at least one past steer id; turning the setting off prints nothing.

- **Wild — Second-opinion chorus with a tiny vote bar** — FEATURE — value 3 — effort M — risk low — category: self-consistency (wild)
  Why: self-consistency is free on local models. Three small models answer a classification; the intake line shows `▮▮▯` for agreement, and disagreement is the visible cue to escalate or ask.
  Done when: a decision made by 3-model vote shows its bar in the receipt, and a unanimous vote shows no extra text.

- **Wild — A ghost reviewer that narrates one sentence about the screenshot** — FEATURE — value 4 — effort L — risk med — category: visual QA (wild)
  Why: a local vision model glancing at the pane after each UI change and saying one blunt sentence ("the TESTS panel has an empty slot to its right") is the check the user keeps doing by hand, and gives UI work a personality.
  Done when: a UI change on a fixture with a planted empty slot produces a one-sentence critique naming that region; a clean fixture produces "looks fine".

- **Show the first-time-right rate as a number that climbs** — FEATURE — value 4 — effort S — risk low — category: trend metric
  Why: the whole ask is "right first time without a miss triggering it." Counting closes with zero user corrections afterwards gives that goal a visible rate and a motivating trend in the morning card.
  Done when: `sampo doctor` shows a 7-day first-time-right percentage from the ledger, with a test on a fixture of corrected and uncorrected closes.

- **Wild — Speculative prefetch that's ready when you type** — PERFORMANCE — value 3 — effort M — risk med — category: latency (wild)
  Why: local GPU time is idle between turns; prefetching likely lookups (lessons for the file being edited) makes the 10 KB injection feel instant and hides embed/rerank latency under the hook budget.
  Done when: a bench shows hook latency unchanged while a warmed context pack is served from prefetch on ≥50% of fixture turns.

Next question: Which one of these "visible win" lines would the user actually miss if it disappeared, so we show few enough that each stays a signal?
Next question: Does the user treat a critic's false alarm as more annoying than a miss, and what's the acceptable false-alarm rate before they disable it?
