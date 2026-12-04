# Brainstorm — lens: self-modification: Foreman improving its own verifiers

- **Stamp every verdict with its verifier's hash** — FEATURE — value 5 — effort S — risk low — category: provenance
  Why: assumption: verdicts and receipts don't record which verifier code produced them, so a self-edit to a verifier leaves old greens indistinguishable from new ones.
  Done when: a close receipt shows a verifier hash, and editing one verifier makes `sampo verdicts --stale` list exactly the closes that verifier judged.

- **Re-audit past closes when a verifier gets stricter** — FEATURE — value 5 — effort M — risk med — category: retro-verification
  Why: the pack's 2026-11-07/08 incidents (merged work never shipped, stale server) were green closes that a later check would have caught. Nothing replays stored evidence through an improved verifier.
  Done when: landing a stricter verifier replays the last N closes' stored evidence and files each newly-red close as a task, and a test shows a planted false-green being found.

- **Shadow-run each verifier edit beside the live one** — FEATURE — value 4 — effort M — risk low — category: safe self-edit
  Why: assumption: a verifier edit currently goes live on its own tests alone. Only trigger edits have a shadow stage in the ideas so far.
  Done when: a candidate verifier runs read-only for K real closes, writes a one-line-per-disagreement digest, and promotes only when the digest is empty or the user approved the differences.

- **Keep a catch ledger and order gates by cost per catch** — PERFORMANCE — value 4 — effort M — risk low — category: gate economy
  Why: the suite is the bottleneck (the CPU-bound test-run measurement in the dropped list). `sampo scorecard` has no per-verifier "defects caught per CPU-second".
  Done when: each verifier logs catches against its CPU-seconds, the merge train runs the highest-yield and cheapest first, and a verifier that has caught nothing in 90 days is flagged for review, not deleted.

- **Track false reds and gate overrides per verifier** — FIX — value 4 — effort S — risk low — category: verifier quality
  Why: lanes were hand-closed, and hand-fixes bypassed gates (the 22 'unmerged' lanes, the load-flake baseline drop). Every override means a verifier was wrong or slow, and none of them is counted against that verifier.
  Done when: each hand override records the verifier it bypassed, and two overrides on one verifier file a lane to fix its false red.

- **Learn the glob→proof table from catch history** — FEATURE — value 3 — effort M — risk med — category: proof routing
  Why: assumption: which proof applies to which files is hand-curated. The catch ledger above shows which proof actually found defects for which paths.
  Done when: a proposer drafts table rows from the ledger, only through the replay gate, and a test shows it adds a row for a path that had a proven miss.

- **Show a claim-kind × verifier grid with last real catch** — FEATURE — value 3 — effort S — risk low — category: coverage
  Why: the request lists UI, data, docs, infra, perf and intent. Nothing shows which of these have a verifier that has actually caught something recently versus one that only exists.
  Done when: `sampo prove --grid` prints a row per claim kind with verifier, last catch date and "never caught" in red, and the Board shows the same grid.

- **Write verifiers as a declarative spec compiled to a runner** — CLEAN — value 4 — effort L — risk med — category: verifier DSL
  Why: assumption: verifiers are Python modules, so a self-edit is a code diff that is hard to lint. A spec (observe, expect, negative control, unprovable reason) can be linted, diffed in plain words and loosened only by a visible field change.
  Done when: one existing verifier (docs-vs-code) is expressed as a spec, produces identical verdicts on the fixtures, and a lint rejects a spec with no negative control.

- **Fingerprint the verifier's environment and return "inconclusive" on drift** — FIX — value 3 — effort S — risk low — category: honest verdicts
  Why: the host (Claude Code, Python, pacman upgrades) changes under the verifiers. Silent drift is the failure class "unprovable things labelled unproven" is meant to prevent.
  Done when: a verdict records tool versions, and changing the pinned version of a probe tool turns the verdict "inconclusive: environment changed" rather than green.

- **Self-heal UI probe anchors without going green silently** — FEATURE — value 3 — effort M — risk med — category: UI verification
  Why: the pane/mod has already broken against Claude Code painting (T-1217 #262626). Anchors and selectors drift whenever the host changes.
  Done when: a moved anchor yields "inconclusive", a lane proposes the new anchor with a before/after frame, and the verdict stays inconclusive until that lane merges.

- **Wild: run today's verifiers over every past commit** — FEATURE — value 3 — effort M — risk low — category: time travel
  Why: wild. Verifiers only look forward. Replaying them on history, at idle priority, finds regressions that were never caught, with the commit that introduced each.
  Done when: `sampo prove --history --since <date>` lists commits where a current verifier is red and the previous commit was green, and one known past break is found.

- **Wild: breed verifier variants against a museum of real false-greens** — FEATURE — value 3 — effort L — risk med — category: evolution
  Why: wild. Reopens and hand-fixes give a natural corpus of false-greens plus known-clean closes. Variants that catch more and false-red less are kept, scored on a held-out slice of the museum.
  Done when: one verifier is bred on a museum train split, the winner catches strictly more held-out false-greens with zero extra false reds, and the user approves the diff.

- **Wild: pay a cross-lane bounty for proving a hole in a merged verifier** — FEATURE — value 2 — effort M — risk low — category: incentives
  Why: wild. Sessions have no reason to attack verifiers other lanes merged. A session that produces a red-first witness against a merged verifier would get a larger share of the Kalevala round's budget.
  Done when: a filed witness against a merged verifier that reproduces on HEAD raises that session role's next-round share, and a witness that doesn't reproduce earns nothing.

- **Wild: let the user veto a verifier edit with one plain-words diff line** — FEATURE — value 3 — effort S — risk low — category: user oversight
  Why: wild. The pack says the user reads outcomes, not receipts. A one-line "this check now refuses X" on the morning card, vetoed by reply, keeps the user in the loop without reading code.
  Done when: each landed verifier edit adds one line to the morning card, and replying "undo" reverts it through a lane with a test.

Next question: Which verifier edits has Sampo already made to itself since 2026-10-30, and for how many of them did the closing evidence include a check that the old verifier would have missed the planted defect?
Next question: When two verifiers disagree on the same close (for instance a unit gate green and a cold review red), which one has been right historically, and is that recorded anywhere a self-edit could learn from?
