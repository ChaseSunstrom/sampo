# Brainstorm — lens: delight

- **Deal a visible hand in the statusline** — FEATURE — value 4 — effort M — risk low — category: terminal
  Why: assumption: the pack says Claude sessions never see cards and no calls.jsonl exists, so cards are invisible. A statusline segment such as `hand: py-outline · locate-function · failing-frame`, with a card dimming once played, keeps them in view without adding to context.
  Done when: a session's statusline lists the top-3 ranked cards for the active task, and a card dims within 1 s of being called.

- **Render every card result as a stamped card** — FEATURE — value 4 — effort S — risk low — category: output polish
  Why: results are typed (applied, facts, bad_input, checker_failed, stale, environment) but nothing says they have one shared look. A small ANSI card shows the title, kind, a stamp (APPLIED / STALE / REFUSED), the files touched and the time taken.
  Done when: `sampo card call` prints a boxed result with a stamp for each of the six result types, and the output has a snapshot test at 80 columns.

- **Close the loop on a missed card request** — FEATURE — value 5 — effort M — risk low — category: feedback
  Why: 92 card requests sit in a queue and a miss files one, but the pack shows no path that tells the user or agent when it is answered. Delight comes from "you asked, it now exists": the miss says "filed as R-xx, I'll tell you", and session start later says "the card you wanted arrived, try `…`".
  Done when: a request that is later grown into a card shows a one-line arrival notice, with a ready example call, at the next session start of the project that asked.

- **Give each card a spinner phrase and a flavour line** — FEATURE — value 3 — effort S — risk low — category: personality
  Why: art cards are SVG drawers and the world is Kalevala and forge themed, but cards are anonymous. A `doing` phrase ("Outlining Python…") feeds spinners and the statusline, and a one-line epithet on `card show` gives each card an identity. Both are optional fields in card.json.
  Done when: card.json accepts `doing` and `epithet`, and `sampo card show` and the spinner use them when present.

- **Add a "new in your deck" digest at session start** — FEATURE — value 3 — effort S — risk low — category: discovery
  Why: cards are authored and grown continuously (36 authored, 92 requests), yet users learn of them only by running `card list`. One line per new card since the last session, each with a working example, gives a small recurring pleasure.
  Done when: after a card lands, the next session start prints at most 3 lines naming new cards, and nothing prints when there are none.

- **Make `sampo card tour` run on your own repo** — FEATURE — value 4 — effort M — risk low — category: onboarding
  Why: `card try` on a built-in sample file proves a card works but not that it matters to this user. The tour picks the 3 best-fitting cards for the repo's stack, runs them on a scratch copy and narrates each with the hand-work it saved.
  Done when: running the tour in a repo with a Python file calls at least 2 cards on a scratch copy, leaves the working tree untouched and ends with a one-line summary.

- **Print any card as a shareable trading-card SVG** — FEATURE — value 3 — effort M — risk low — category: sharing
  Why: the forge look and the 33 SVG-drawer cards already give an art pipeline. `sampo card print NAME` makes a poster with the card's purpose, a real example and its measured pass rate and calls, in the design language people screenshot. It is distinct from the rarity deck idea because it is an exported artifact, not an in-app collection.
  Done when: the command writes an SVG that passes the repo's own SVG checks and shows only measured numbers (calls and pass rate), or "no calls yet" otherwise.

- **Let a file be dropped onto a card on the Board** — FEATURE — value 3 — effort M — risk med — category: web UI
  Why: the Board already has a card and moon panel and the web surface is the only one listed. Dropping a file or a function row onto a card fills its inputs from the schema and previews the result before apply. Assumption: the Board can send a call to the card runner.
  Done when: dropping a `.py` file onto `py-outline` in the Board shows the outline in a side drawer in under 2 s, with no write to disk.

- **Record a shareable "cards on vs off" reel** — FEATURE — value 4 — effort M — risk low — category: showcase
  Why: the bench already runs cards-on against cards-off arms for local models, and the user wants big and small models both to benefit. `sampo card reel` records a split-pane terminal cast of the same scenario with and without cards, so the result can be shown to others.
  Done when: the command produces a replayable cast file from one bench scenario with both arms' timing and outcome in its last frame.

- **Wild: Draw a three-card spread for the day's queue** — FEATURE — value 2 — effort S — risk low — category: playful
  Why: wild. `sampo card draw` deals "past" (the card that saved the most), "present" (the best-ranked for the open task) and "next" (the card whose request is closest to landing). It is a tarot-style joke that is built on real ranking data and surfaces real cards. Assumption: the ranking and request data exist, as the pack says.
  Done when: the command prints three named cards, each backed by a real ledger row or request, and prints a plain "no data yet" line when it has none.

- **Wild: Have the local model "sign" what it learned from a card** — FEATURE — value 3 — effort M — risk med — category: learning
  Why: wild. After a Claude session passes a card call, the card's tests.json gains the call as an example, and the session end prints "taught 2 examples to the local deck", so teaching the local model is felt. Assumption: tests.json can take appended cases without review.
  Done when: a passing real call appends one redacted example to tests.json, and the end-of-session line counts appended examples.

- **Wild: Give the Board a card-table view where cards fly to the lane that played them** — FEATURE — value 3 — effort L — risk med — category: motion
  Why: wild. The Board shows four builder lanes and a card library. A short animation of a card sliding from the library into a lane on each call turns the abstract "card call" into a visible event. It must honour reduced motion, because the pack records motion costing half a core per session.
  Done when: a card call produces a sub-second slide on the Board, the animation is skipped under reduced motion, and its CPU cost sits within the mod's idle budget.

- **Wild: Let a failed call apologise usefully** — FEATURE — value 3 — effort S — risk low — category: error states
  Why: wild. Today bad_input, stale and checker_failed are typed, but nothing says they read well. Each failed result ends with the one-line fix and a copyable corrected call, as if a colleague had caught the mistake.
  Done when: every non-applied result type prints a "try this" line holding a corrected, runnable call, and a test checks the line exists for each type.

Next question: Which of these touches (statusline, stamped result, arrival notices) can be measured to raise real card use, rather than only liked?
Next question: Does a Claude session in the user's terminal have a cheap, supported place to show a statusline or toast, or must that go through hooks?
