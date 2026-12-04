# Brainstorm — lens: approaches

- **Cap every brief at 8k chars by auto-splitting at intake** — FEATURE — value 5 — effort M — risk low — category: decomposition
  Why: Replaces "one brief per ask, any size". Briefs ≤8k land first time 93%, >16k only 48%, so size is the strongest lever in the pack. Intake splits a plan into a chain of ≤8k-char sub-lanes with dependencies. Expected: first-pass rate from the current mix to ~90%, review rounds 1.64 → ~1.2, and builder tokens fall because each context is smaller. Trade-off: more lanes and a dependency chain, so it needs the bundling idea below.
  Done when: over 7 days, 90% of landed lanes have briefs ≤8k and the first-pass land rate is ≥85%, compared against the current 93%/48% split.

- **Push the green watermark, not the trunk** — FIX — value 5 — effort M — risk med — category: ship
  Why: Replaces the hold, self-gate and full-suite steps in front of every push. Ship becomes `git push <sha>:main`, where sha is the newest trunk commit whose tree already has recorded green evidence from verify or the train. The self-gate and full suite run after the push on the watermark, and a red result reverts. No push has gone out for 2 days because each ship spends ~66 min re-judging and then waits for the suite slot. Expected: done→pushed from hours to under 5 min. Trade-off: bad code can sit on GitHub main briefly, which matches the user's "keep pushing to main".
  Done when: p95 time from lane land to push is under 10 min over 3 days, and a deliberately red commit is reverted automatically.

- **Let builders fast-forward trunk through one sequencer** — FEATURE — value 4 — effort L — risk high — category: land
  Why: Replaces lane branches, the train, the resolver and the 2-strike person handoff. A builder rebases, runs affected tests, then asks one sequencer daemon (in place of the land lock) for a fast-forward. Conflicts go back to the builder, who still has context, with `git rerere` caching resolutions. 18 resolver give-ups today, 264 merges unverified more than 30 min, and 67.5 min from builder done to landed. Trade-off: this is a big rewrite, and serializing the fast-forwards caps throughput. Assumption: most conflicts are on hot files.
  Done when: a 50-lane replay lands with median done→landed under 10 min and zero person handoffs for textual conflicts.

- **Bundle small tasks into one lane** — FEATURE — value 4 — effort M — risk med — category: scheduling
  Why: Replaces one lane per task. The ~1.5M tokens per lane includes a fixed overhead (brief read, setup, 7 reviewers, close gates) that is paid per task. Bundling by file affinity cuts that overhead for tiny changes. Do-less variant: fewer, larger-but-still-≤8k lanes. Assumption: a large share of the 294 daily lanes are under 50 changed lines.
  Done when: bundled lanes show ≥40% fewer tokens per task than the matched unbundled median, with first-pass rate unchanged.

- **Run all seven review lenses as turns of one session on a cached diff** — PERFORMANCE — value 4 — effort M — risk low — category: review
  Why: Replaces 7 cold headless children that each re-read the diff, 293k tokens per lane. One session loads the diff once and asks each lens in turn, so lens 2–7 are cache hits. It also removes the contradictory-prompt parse bug class, since one prompt owns the output format. Expected: reviewer tokens down 3–5x. Trade-off: lenses can anchor on each other, so tell each lens to ignore the earlier ones' findings.
  Done when: on 50 replayed lanes, reviewer tokens fall ≥60% and the MEDIUM+ finding overlap with the 7-child baseline is ≥90%.

- **Split authorship: an independent cold model writes the acceptance tests first** — FEATURE — value 4 — effort M — risk med — category: quality
  Why: Replaces the intent and edge review lenses as the main correctness catch. A cheap model sees only the criteria (`text :: verify cmd`) and writes red tests, and the builder then has to make them green. Review rounds are 1.64 mostly because builders grade their own homework. Expected: rounds → ~1.2, and the intent/edge lenses become spot-checks. Trade-off: bad tests mislead the builder, so the criteria must be precise.
  Done when: on a 30-lane A/B, the split-authorship arm needs ≥30% fewer fix rounds.

- **Move the full suite to the LAN box and drop the machine suite slot** — PERFORMANCE — value 3 — effort M — risk med — category: test infra
  Why: Replaces the single local slot that causes the priority inversion between ship and verify. The machine sits at 15.5/16 load with 69.5 CPU-s of tests per lane. Ship and verify suites then run on separate remote workers. Assumption: the LAN box has spare cores and can be fed a tree snapshot. Trade-off: sync latency, and a suite that depends on local state.
  Done when: ship and verify suites run concurrently, local load stays under 12/16, and no suite waits on a slot for more than 1 min.

- **Keep a warm per-subsystem builder session that takes consecutive lanes** — PERFORMANCE — value 3 — effort L — risk high — category: builders
  Why: Replaces a cold fm-builder per lane, 778k tokens each. Related lanes reuse the loaded module context and cache. Assumption: most of that 778k is re-reading code that is shared between neighbouring lanes. Trade-off: context drift and stale state, so it must reset after N lanes.
  Done when: the second and later lanes in a session cost ≥40% fewer tokens than cold builders on the same subsystem.

- **Wild: run a cheap-builder tournament** — FEATURE — value 3 — effort M — risk med — category: builders
  Why: Replaces "one Sonnet builder plus a fix round". Three Haiku or local builders attempt the same brief in parallel, and the first to pass the verify commands wins while the rest are killed. A cheap miss costs less than a fix round. Assumption: ≥50% of lanes are simple enough for a cheap model to pass the gates. Trade-off: this adds CPU load, which is already saturated.
  Done when: on 40 lanes, cost per landed lane (tokens × price) falls ≥50% with first-pass rate at or above Sonnet-only.

- **Wild: review hook and lib changes by differential replay of the real call logs** — FEATURE — value 4 — effort M — risk low — category: verification
  Why: Replaces the intent, edge and operator reading lenses and the minutes-long hook bench for hook/lib diffs. The JSONL call logs already hold thousands of real hook invocations. Run the old and new code over the last N of them and diff the outputs; any unexplained change goes to a reviewer, and an identical output needs no lens. Expected: no model tokens for most hook changes, and a self-gate in seconds.
  Done when: replay catches 5 of 5 seeded behaviour regressions and a hook lane's gate finishes in under 60 s.

- **Wild: let the next builder on the same files review the previous diff** — FEATURE — value 2 — effort S — risk med — category: review
  Why: Replaces one reviewer's cold read. The builder that touches the same module next already has it loaded, so its first step is a lens review of the last accepted diff and findings become a follow-up lane. Assumption: consecutive same-module lanes are common. Trade-off: review lags the merge, so it needs the revert path.
  Done when: for lanes with a same-module successor, the successor's review catches ≥70% of what a dedicated reviewer would.

Next question: which stage dominates the 778k builder tokens: file reading, tool output or retries? (Without that split, the per-lane token cuts can't be sized.)
Next question: what share of the 294 daily lanes are under 50 lines or hook-only? That decides whether bundling and replay review pay off.
