# Brainstorm — lens: huge batch tasks: one brief sweeping a whole subsystem or class, built in parallel lanes, landed in one train within hours

- **Quote a sweep before any lane starts** — FEATURE — value 5 — effort S — risk low — category: cost preflight
  Why: The spend is known only after it lands (p50 USD 3.48, p90 USD 25.69 per lane). Assumption: a rule's match count times the class's median lane cost gives a usable quote. The lead does one dispatch turn, so a quote costs no extra turns.
  Done when: `sampo sweep --dry` prints site count, lane count and a USD range before any lane launches, and on a replayed past class the actual spend falls inside that range.

- **Order a sweep's trains by import depth** — FEATURE — value 4 — effort M — risk med — category: sequencing
  Why: Assumption: many of the 163 escapes come from lanes verified against an API that changed under them. Leaf modules landing first means each later lane is checked against the API it will really get.
  Done when: a sweep that renames one function and updates its 12 callers lands in at least two trains in depth order, and no lane's verify runs against a callee that changed after that lane started.

- **Verify commuting lanes in parallel within a train** — PERFORMANCE — value 4 — effort M — risk med — category: train speed
  Why: Train lanes are verified one after another. Assumption: two lane patches that touch disjoint test footprints commute, so their verify can run together. Builders stay idle less, and the lead gets fewer wake-ups.
  Done when: on a 40-lane sweep, train verify wall time falls, and the landed tree hash equals the hash from serial order.

- **Set a sweep-wide spend envelope with pro-rata lane budgets** — FEATURE — value 5 — effort S — risk low — category: cost control
  Why: The circuit breaker is per lane (3x median), but nothing caps a whole sweep. A sweep-level envelope stops new launches when projected spend passes the quote, and that stops lead turns across all lanes.
  Done when: a sweep given a USD 5 envelope stops launching lanes at the envelope, lands the finished lanes in one train, and writes a receipt that names the lanes it skipped.

- **Scan for near-miss sites the rule skipped** — FEATURE — value 4 — effort S — risk low — category: coverage
  Why: Guard-spelling escapes (7) show that literal rules miss parser-generated or alternate spellings. A looser complement pattern run after the sweep can name sites the rule skipped and list them as residue before merge.
  Done when: on a seeded class with one deliberate alternate spelling, the sweep receipt lists that site under residue, and the sweep still lands green.

- **Key each site's outcome by content and rule hash** — PERFORMANCE — value 3 — effort M — risk low — category: reuse
  Why: Revising a rule today re-spends the whole sweep. Assumption: site outcomes depend only on the site's content and the rule's hash, so unchanged pairs can be reused.
  Done when: re-running a 50-site sweep after editing a rule that changes 2 sites spends on only those 2, and the landed tree matches a full re-run.

- **Hot-patch a corrected rule into not-yet-started lanes** — FEATURE — value 3 — effort M — risk med — category: sweep correction
  Why: When a rule proves wrong mid-sweep, the remaining lanes still start from the bad brief. Lanes that have not started can take the corrected rule, and the lead does not need to re-dispatch them.
  Done when: a rule fix applied after 5 of 40 lanes have started leaves those 5 on the old rule, rebases the other 35 onto the new one, and records the change in each lane's brief.

- **Run two rule versions as a tournament on sampled sites** — wild — value 3 — effort M — risk med — category: rule selection
  Why: wild. Two rule versions each take 10 held-out sites, and the version with fewer escapes or refusals is promoted. This turns rule choice from opinion into a measured result, with the losing version kept as a receipt.
  Done when: on a seeded class where one rule misses a spelling, the tournament promotes the rule that catches it, and the losing receipt names the sites it missed.

- **Blind-taste the swept diff against the user's own past fixes** — wild — value 3 — effort M — risk low — category: review quality
  Why: wild. Assumption: the user accepts fixes that match their own style. A blind comparison, with the sweep's diff and a hand-written past fix from the same area, shows the user which one they would have written, and feeds the result back into the brief.
  Done when: for a swept file with a matching past fix, the user sees both diffs unlabelled and records a pick, and the pick is stored as a brief lesson.

- **Land a broad rename behind a one-release compatibility shim** — wild — value 3 — effort M — risk med — category: safe rollout
  Why: wild. A sweep that changes a public name can break callers the repo does not contain. Generating a shim that keeps the old name, with a dated expiry, lets the sweep land in one train without breaking outside consumers.
  Done when: a sweep renaming a public function lands with the old name still importable, `sampo doctor` flags the shim when its expiry date passes, and the shim is removed in a later sweep.

- **Show the sweep as a single gallery of before and after cells** — FEATURE — value 2 — effort S — risk low — category: review surface
  Why: Assumption: the user reviews one site at a time, and that costs them turns. A grid with one cell per site, showing the before and after and the lane that made it, lets one approval cover the whole sweep.
  Done when: a 30-site sweep is reviewable on one page, and one approval on the page lands every cell that was marked approved.

Next question: Which sweep classes come from one function's signature versus a convention spread over many files, since the rule form and the residue differ between those two?
Next question: How many of the 4,730 gate refusals sit in sweep-shaped tasks, and would a sweep-level refusal summary have cut the repeated retries?
