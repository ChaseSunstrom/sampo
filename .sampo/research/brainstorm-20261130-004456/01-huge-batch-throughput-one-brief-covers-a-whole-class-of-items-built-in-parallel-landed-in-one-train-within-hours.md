# Brainstorm — lens: huge batch throughput: one brief covers a whole class of items, built in parallel, landed in one train within hours

- **Decide each shape cluster once, then verify every member** — FEATURE — value 5 — effort M — risk med — category: builder turns
  Why: Builder sessions scale with sites, not shapes. Assumption: a sweep's sites repeat a few local shapes, as the repeated refusals (64 tasks holding 72% of 4,730) suggest. Builder turns drop from one per site to one per shape cluster. First-pass quality rises because every member still runs its own test, so a cluster-level mistake shows up as a failed member, not a silent escape.
  Done when: a 200-site sweep with 12 shape clusters opens 12 builder sessions, and every member passes its own test before landing.

- **Replay the solved edit onto siblings with a three-way apply before any model turn** — FEATURE — value 4 — effort S — risk low — category: builder tokens
  Why: Assumption: many siblings match the solved hunk exactly. A clean `git apply -3` costs zero model tokens, and the test run is the check. Only the failed hunks go to a builder, which carries the failed hunk and not the whole file. Lead and builder tokens drop by the share of clean applies, which the pack's 1,518 USD-scale builder spend can't yet show.
  Done when: on a replayed sweep, siblings that apply cleanly and pass their tests record zero model turns, and the rest reach a builder with only the failed hunk.

- **Serve builders edit windows, not whole files** — PERFORMANCE — value 4 — effort M — risk med — category: subagent context
  Why: Subagent Read outputs total 294.8M tokens, and each subagent call starts at 55k. A ±40-line window plus the symbol's caller signatures from the import graph gives the builder the edit site and its callers. Full file reads happen only on request. Quality guard: the escape count on a canary sweep must not rise.
  Done when: a canary sweep's builder Read tokens fall by at least half, and its escape count matches the full-file baseline.

- **Pull sites from one shared queue instead of fixed shards** — PERFORMANCE — value 4 — effort M — risk med — category: wall-clock
  Why: Fixed shards finish unevenly. The pack shows builder completion with a p90 of 179 h and 20 parked past 2 h, so the slowest shard sets the sweep's end. Lanes that finish early pull the next site, so the sweep's wall time falls toward total site-work divided by lane count.
  Done when: on a sample with skewed site costs, the sweep finishes within 1.2× of total site-work divided by lane count.

- **Pool clean lanes in a group test before each land train** — PERFORMANCE — value 4 — effort M — risk med — category: gate runs
  Why: 290 land trains each run the trunk gates per lane, and 95 lane_train_red escapes show failures surface late. When most lanes pass, a Dorfman pool (test the group once, bisect only failing groups) cuts gate runs per lane. The fixer and builder aren't involved, so the cost falls on the gate runner.
  Done when: replayed on the 290-train history, gate runs fall, and every lane that was red is still named.

- **Enumerate the sweep's sites once into a manifest; builders never grep** — CLEAN — value 4 — effort S — risk low — category: subagent search
  Why: Subagent grep (106.7M) and sed (106.0M) re-reads are repeated per lane. One enumeration by the lead, written to a manifest file, replaces them. Builders read their assigned row only.
  Done when: a sweep's subagent tool log contains no grep or sed calls, and the manifest's site count equals the rule's match count.

- **Resume a sweep at site granularity after a lane dies** — FIX — value 4 — effort M — risk low — category: reliability
  Why: Restarts and execv in the middle of queued closes produced 4 escapes, and 381 builder reports never returned. A lane that dies should restart only its unfinished sites, with passed sites kept by content hash.
  Done when: killing a lane mid-sweep and resuming re-does zero sites that had already passed.

- **Make every sweep rule idempotent, and fail the sweep when it isn't** — FIX — value 3 — effort S — risk low — category: sweep churn
  Why: A rule that edits its own output causes churn: each re-sweep reopens landed sites. Running the rule twice on the landed tree should produce zero new edits; if it doesn't, the rule is wrong and the sweep stops before the train.
  Done when: applying the rule to the landed tree yields zero edits, and a deliberately non-idempotent rule fails the sweep before any train.

- **Edit the whole sweep in one overlay tree, then cut lanes from the diff** — FEATURE — value 4 — effort L — risk high — category: builder sessions — **wild**
  Why: Wild: the usual order is cut lanes, then edit. Reversing it means one copy-on-write tree takes every site edit, and the dependency graph cuts the resulting diff into footprint-disjoint lanes afterwards. Lane-start overhead (62k fixed prefix per session) is paid once. Assumption: the overlay diff splits cleanly along the graph.
  Done when: the lanes cut from the overlay diff union to the overlay diff, and each lane passes its tests alone.

- **Let a sweep's deadline choose its lane count** — FEATURE — value 3 — effort M — risk med — category: scheduling — **wild**
  Why: Wild: the user states a deadline ("done before morning"), and Sampo picks the lane count on the cost-time frontier from the sweep's quote, reporting the binding limit if the deadline can't be met. Speed and spend trade against each other here, so the choice is explicit.
  Done when: a sweep given a 3-hour deadline either finishes within it or reports the miss and its binding limit.

- **Merge small asks that share a rule into one sweep-shaped brief at intake** — FEATURE — value 3 — effort M — risk med — category: intake — **wild**
  Why: Wild: small asks that share a footprint and a rule (the morning's inbox) are turned into one sweep brief instead of separate lanes. Each separate lane pays its own lead turns and its own review round. The ledger's 413 paid re-reviews suggest that per-lane overhead is where the money goes.
  Done when: five asks sharing a footprint produce one sweep, and the total review rounds are fewer than the five separate lanes would have used.

Next question: Of the sites in past sweeps, how many share a normalised shape (ignoring identifiers and literals), and does the ledger record the per-site pass or fail with its shape, so cluster savings can be measured before anything is built?

Next question: Does the lead's per-lane cost fall when a sweep shares one manifest, or does it stay flat, and is there a recorded turn count per sweep that separates the lead's sweep overhead from its per-lane overhead?
