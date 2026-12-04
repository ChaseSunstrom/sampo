# Brainstorm — lens: deepen: land

**Answers to earlier questions (land lens):** The "no verdict lost" index question (diff-addressable index of accepted lanes) is answerable from the push-ref design: git notes on each landed commit store the diff hash, criteria and cert, so the index comes free. Which chore to automate first: hand closes, since a pre-receive schema removes them mechanically.

- **Make `git push` to a bare trunk the only accept** — FEATURE — value 5 — effort L — risk med — category: land
  Why: today accept → queue → train → close gates → resolver is five actors, and the lead relays findings (1.64 rounds, 67.5 min done→landed). Pre-receive runs the lane-level gates (rebase check, targeted tests, close-gate schema, audit lines). Rejection text is the fix prompt, delivered to the same warm builder session. Replaces accept, queue, train, lead relay.
  Done when: a replayed day of 294 lanes lands with median done→trunk under 10 min and zero lead SendMessage relays.

- **Run two refs: `trunk-hot` (merge instantly) and `trunk-cert` (certified)** — FEATURE — value 5 — effort L — risk high — category: land (wild)
  Why: wild. Optimistic landing means builders and dependent lanes see work in seconds. Review, tests and bisect run async against `trunk-hot`. A cert advances `trunk-cert` per commit, and failures auto-revert only the culprit. Ship pushes only `trunk-cert`. Deletes the wait between lanes.
  Done when: p50 lane-visible-on-trunk is under 60 s and zero uncertified commits reach GitHub over a 3-day shadow run.

- **Replace post-merge verify with certificates keyed by tree hash** — PERFORMANCE — value 5 — effort M — risk low — category: land/testing
  Why: 264 merges sat unverified over 30 min, and the ship's own suite isn't credited to verify. Suite results are content-addressed by (tree hash, test set). Verify, land gate and ship all read the same cache, so no suite runs twice on one tree.
  Done when: the same tree is never suite-run twice (log shows cache hits) and unverified-over-30-min merges are 0.

- **Ship continuously: fast-forward GitHub to the newest certified commit on a timer** — FIX — value 5 — effort M — risk low — category: ship
  Why: there was no push in 2 days because each ship spent 66 min re-judging 20 commits and then hit the 2 h cap. Self-gate verdicts are memoized by blob hash (not only commit sha), and the push is only an ff of an already certified ref. Replaces the prepare → hold → suite → push pipeline.
  Done when: GitHub main lags `trunk-cert` by under 10 min for 7 days, with no ship suite run.

- **Select tests by a symbol-level impact map instead of batch suites** — PERFORMANCE — value 4 — effort M — risk med — category: testing
  Why: test CPU is 69.5 CPU-s per lane with the machine at 15.5/16 load. A coverage map (symbol → tests) built once per cert runs only impacted tests per lane. The full suite runs nightly on the cert ref as a safety net.
  Done when: median per-lane test CPU falls below 15 CPU-s with zero escaped reds in a 2-week replay.

- **Turn close gates into a committed lane manifest validated at push** — CLEAN — value 4 — effort M — risk low — category: gates
  Why: about 49 hand closes came from missing audit lines, a bare-file docs-impact and a missing smoke target. A `lane.json` (audits, docs impact, CHANGELOG, lesson, smoke) is committed with the code, and pre-receive names the missing field. The ledger becomes a projection of git notes.
  Done when: hand closes per day drop from about 49 to under 3.

- **Predict footprints at brief time and schedule lanes by graph colouring** — FEATURE — value 4 — effort M — risk med — category: scheduling
  Why: the resolver gave up 18 times in a day. Merging the colouring idea with leases means colliding lanes are serialized or re-sliced before the builder starts. Pre-receive enforces the declared footprint, and an overrun bounces to the author.
  Done when: resolver invocations are under 2 per day, with conflict rate per 100 lanes measured before and after.

- **Merge at function granularity with an AST merge driver (Python)** — FEATURE — value 4 — effort M — risk med — category: merge
  Why: most of the 229 modules are Python stdlib code, and textual conflicts on adjacent function edits are false conflicts. A git merge driver using `ast` handles per-def, import and `__all__` merges and falls back to textual merge. Combined with edit-log replay.
  Done when: on 100 historical conflicts, at least 60% auto-resolve with a passing test and no LLM call.

- **Replay yesterday's lanes through the new land in a shadow harness** — FEATURE — value 4 — effort M — risk low — category: measurement
  Why: assumption: the user wants proof, not claims, and the rule requires a measurement per idea. Replay the logged lanes' branches through the bare-trunk land offline and report latency, CPU and conflicts against today's numbers.
  Done when: one command prints before/after for done→landed, CPU per lane and conflict count over 294 lanes.

- **Land the speculative merge queue: certify each lane on top of predicted trunk** — PERFORMANCE — value 4 — effort L — risk med — category: land
  Why: this merges "rolling candidate tree" with graph colouring. Disjoint-colour lanes certify in parallel on stacked trees, and a failure evicts only that lane. This removes whole-batch bisect and the one-compile-smoke-per-batch cost.
  Done when: a red lane never delays an unrelated lane, and bisect events are 0.

- **Race three cheap conflict resolutions on the LAN box and let tests pick** — FEATURE — value 3 — effort M — risk med — category: merge (wild)
  Why: wild. The 27B/35B local models are free, so resolutions run as best-of-3 judged by the impact-mapped tests. Only a unanimous failure bounces to the author's warm session, never a person.
  Done when: the "waiting for a person" conflict count is 0 for a week at zero Claude tokens.

- **Fire a lead digest from ref updates, not polling** — CLEAN — value 4 — effort S — risk low — category: lead turns
  Why: the lead spends turns polling and relaying, with a 180k cache read per turn. A post-receive hook appends one line per lane to an event file, and the lead is woken only for escalations or a daily digest.
  Done when: lead turns spent polling land state drop to 0 in the logs.

- **Mint a "land receipt" git note that lets the next brief skip re-derivation** — FEATURE — value 3 — effort S — risk low — category: learning (wild)
  Why: wild. Each landed commit carries a note (task kind, diff hash, rounds, tokens). The brief generator queries it for similar past diffs and starts builders from a proven pattern, aiming at one-shot lanes.
  Done when: briefs cite a prior accepted diff for at least 30% of lanes, and first-pass rate rises against the 93% baseline.

Next question: What fraction of the 1.64 review rounds are caused by conflicts, gates or tests that pre-receive could pre-empt versus genuine design findings that still need a model?
Next question: Which hook or lock actors (land lock, suite slot, leases) have no replacement in the bare-trunk design, and what is the cutover and rollback plan for the one machine running ~100 agents?
