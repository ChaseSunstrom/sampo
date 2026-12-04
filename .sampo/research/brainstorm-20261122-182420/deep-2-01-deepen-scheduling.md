# Brainstorm — lens: deepen: scheduling

- **Replace the lock files, suite slot and ship hold with one distance-to-push broker** — FEATURE — value 5 — effort L — risk med — category: scheduling
  Replaces: land lock, suite slot, file/function leases, niced verify, ship's own hold. Mechanism: a single daemon owns every scarce resource (CPU-seconds, suite slot, land turn). Each request carries (task, distance-to-main, work-kind, age). Higher-priority waiters donate priority to holders (inheritance), and a holder at lower priority is preempted, checkpointed or resumed rather than asked politely to end. The ship's suite is credited to verify, so one suite run serves both.
  Why: the 2-day push stall came from a niced verify holding the slot, the ship's own re-judge, and the 7200 s cap; 264 merges sat unverified >30 min because verify yields to ships. Both are priority inversions that a pile of locks can't see.
  Done when: replaying the 11-20..11-22 ledger trace through the broker yields a push within 20 min of a trunk commit, and no suite run is duplicated for the same sha.

- **Credit one suite run to everyone with sha-keyed test results** — PERFORMANCE — value 5 — effort M — risk med — category: scheduling
  Replaces: builder run, land-gate run, verify run and ship run each running the same tests. Mechanism: a content-addressed result store keyed by (test file, hash of the files and imports it touches, python/env). Every actor asks "has this exact tree already passed this test?" before running it. Scheduling then hands out only the delta tests, and a batch's merged tree reuses the results of its components wherever the touched files are disjoint.
  Why: 69.5 CPU-s per landed lane, machine at 15.5/16 load, and the same commits re-judged by every stage. 711 test files means most runs are repeats.
  Done when: CPU-s per landed lane falls ≥3x on a 24 h sample, and a forced rerun of an unchanged tree runs zero tests.

- **Admit lanes by marginal throughput, with a congestion-control loop on the whole pipeline** — FEATURE — value 4 — effort M — risk low — category: scheduling
  Replaces: "~100 agents" launched at will. Mechanism: AIMD on the number of in-flight builders, with the signal being done→landed latency and load average (not a fixed cores/2). Rising latency or load >15 halves admission and rising throughput adds one. Per-class windows (builder, reviewer, test worker) so a reviewer flood cannot starve the land.
  Why: load 15.5/16 all day, a 67.5 min builder-done→landed median. Past saturation, more agents only lengthen the queue.
  Done when: median done→landed drops below 30 min at equal or better lanes/day in a one-week A/B against the current admission.

- **Schedule by lane dependency graph and file-overlap clustering, not by arrival order** — FEATURE — value 4 — effort M — risk low — category: scheduling
  Replaces: FIFO trains where lanes conflict at merge and the resolver gives up (18 today). Mechanism: the scheduler holds a conflict graph from predicted touched files (brief scope plus past diffs). Disjoint lanes batch into one train; overlapping lanes serialise in the same builder session or run back to back so the second builds on the first's tip. Conflicts get avoided rather than resolved.
  Why: 18 resolver give-ups and ~49 hand-close lanes; the leases on files and functions already exist and give the overlap data.
  Done when: merge-conflict give-ups drop to ≤2/day with no fall in lanes landed.

- **Make bundling a scheduler decision: convoy small disjoint tasks through one warm builder** — FEATURE — value 4 — effort M — risk med — category: scheduling
  Replaces: one builder session per task (778k tokens each, repeatedly re-reading the same repo context). Mechanism: the scheduler picks 3-5 small tasks with disjoint scope and one subsystem, starts one builder with a shared prefix and cached repo map, then splits the result back into per-task commits/lanes so the gates still see each task separately.
  Why: briefs ≤8k chars land 93% first time, so small tasks are safe to pack; the builder is the largest token line (778k).
  Done when: builder tokens per landed lane fall ≥40% on convoyed tasks with unchanged first-pass rate.

- **Predict cost and lane risk at intake and route on it** — FEATURE — value 4 — effort M — risk low — category: scheduling
  Replaces: the lead guessing which model, how many lenses and which rival reads. Mechanism: a model trained on the ledger (brief length, scope, task kind, past outcomes) predicts review rounds, tokens and first-pass chance. Short low-risk lanes go to a cheap builder with one merged review; risky ones get the heavy path or are split before they start. Briefs >16k chars (48% first-time) are auto-split.
  Why: the numbers show a clear size cliff (93% vs 48%) and a 1.64 round average.
  Done when: the predicted-vs-actual first-pass calibration is within 10 points, and mean tokens per lane fall with first-pass rate not lower.

- **Run an event-driven pilot instead of polling lead turns** — FEATURE — value 5 — effort M — risk med — category: scheduling
  Replaces: the lead polling and relaying, plus 4,686 lead turns/day at 180k cache read each. Mechanism: the scheduler emits state-change events (builder done, review verdict, train landed, verify red) and a small deterministic state machine reacts to them (fix round, accept, requeue). The lead is woken only for decisions, with one digest.
  Why: the user said "stuff like this where you have to keep messaging agents… is wasteful"; the lead spends most turns relaying and polling.
  Done when: lead turns per landed lane fall ≥5x and the lead's cache-read tokens per day fall ≥70%.

- **Wild: Sleep-lane time-shifting with a deadline market** — FEATURE — value 3 — effort L — risk med — category: scheduling
  Replaces: running every job now. Mechanism: each job bids with a deadline and value, and bulk work (lesson mining, full-suite sweeps, card generation, speculative reviews) runs on the LAN local models and idle cores overnight. A job promotes to the daytime pool only when its deadline nears.
  Why: assumption: the LAN box sits idle at night and the user's usage is bursty; the local models are allowed for bulk work.
  Done when: ≥30% of non-urgent token volume runs on local models with no deadline misses over a week.
  wild

- **Wild: Speculative pre-builds on trunk-forecast** — FEATURE — value 3 — effort L — risk high — category: scheduling
  Replaces: waiting for the first builder to finish before queued follow-ups start. Mechanism: when a lane is likely to land (reviewers all ok), the scheduler starts dependent lanes on its tip and merges the work after the actual landing. Wrong guesses are cheap because the worktrees are throwaway.
  Why: assumption: dependent chains are common and the idle time between lanes is where hours go.
  Done when: chain completion time falls ≥40% with wasted builder tokens below 10%.
  wild

- **Wild: Lane that lands itself by default; the user's budget is a throttle dial** — FEATURE — value 4 — effort M — risk low — category: scheduling
  Replaces: a fixed policy of everything running everywhere. Mechanism: one user-set number (tokens/day) feeds an SLO governor that sets admission, model tier, review depth and local-model share. The scheduler spends the budget on the highest value-per-token lanes first and defers the rest, reporting what was deferred.
  Why: unanswered earlier question about the hard ceiling (50k/task, 300k/day?). A single dial turns it into behaviour.
  Done when: a week's Claude token spend lands within ±10% of the set budget with the highest-priority lanes unaffected.
  wild

- **Replace "ship waits for the suite" with continuous incremental pushing** — PERFORMANCE — value 5 — effort M — risk med — category: scheduling
  Replaces: a ship pipeline that batches ~20 commits, re-judges each and runs a full suite under 2 h caps. Mechanism: each train that passes its own batch tests gets a signed "green" attestation for its tip. The push moves origin main to the newest attested-green commit, with the full suite running after the push as a gate on the next one, and a revert if it fails. The self-gate verdict is memoised per sha.
  Why: no push since 11-20; 66 min re-judging the same 20 commits.
  Done when: median done→pushed under 15 min and no unverified commit stays pushed >2 h.

- **Give the broker a fairness and starvation audit so inversions are caught by test** — CLEAN — value 3 — effort S — risk low — category: scheduling
  Replaces: finding stalls by reading ledgers by hand. Mechanism: a replay harness feeds recorded traces (and synthetic ones) to the scheduler and asserts no waiter exceeds its bound and no low-priority holder blocks a high one. It runs in the suite.
  Why: three separate inversions (verify vs ship, hold vs suite, lease vs lane) appeared in two days.
  Done when: a test fails if a niced holder blocks a ship for longer than N seconds in the replay.

- **Auto-retry and park by reason class with an exponential cool-off** — FEATURE — value 3 — effort S — risk low — category: scheduling
  Replaces: lanes waiting for a person after 2 resolver tries and ~49 hand closes. Mechanism: refusal and failure reasons are classified (missing audit line, docs impact, smoke target, conflict). Each class has a scheduled auto-remedy job (regenerate the line, rebase onto the new tip, rerun after the conflicting lane lands), and only an unknown class escalates.
  Why: hand closes are refused for a short list of mechanical gate reasons.
  Done when: hand closes fall below 5/day.

Next question: What is the empirical distribution of done→landed time by stage (queue, review, train wait, verify) so the broker's priorities target the real critical path?
Next question: Which of the stalled resources (suite slot, land lock, hold) can be preempted safely mid-run, and what must a checkpoint contain?
