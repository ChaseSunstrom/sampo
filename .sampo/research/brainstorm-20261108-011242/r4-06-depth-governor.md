# Brainstorm — lens: depth governor

- **Race the instinct edit against the deep pass** — FEATURE — value 4 — effort M — risk med — category: depth governor
  Why: assumption: depth is spent serially before the first edit, so S tasks pay latency for thinking that usually confirms the first instinct. The 27 exam scenarios and the first-instinct rig could show how often it flips.
  Done when: on a reversible S task, the instinct edit is built in a lane while a tool-less deep pass runs, and the close receipt records which one won and the wall-time saved against serial.

- **Weight depth by dependency fan-out** — FEATURE — value 4 — effort M — risk low — category: depth governor
  Why: `fm graph blast` exists, but depth is set per task by S/M/L, not by how many open tasks stand on this one. A wrong Approach in a task three others depend on costs more than the same error in a leaf.
  Done when: given a task with in-degree ≥3 and a leaf of equal tier, `sampo think plan` assigns the first a strictly larger budget and prints the dependents that justified it.

- **Predict required depth from the brief before any thinking** — FEATURE — value 3 — effort M — risk low — category: tiering
  Why: assumption: tier is labelled by a person or a model reading the brief. A zero-model logistic score over brief features (touched-file count, FIX-heavy paths, ambiguity words, steer hits) trained on the depth ledger would be free and could be checked against re-tiering from the actual diff.
  Done when: the predictor's tier agrees with diff-based re-tier on ≥X% of a held-out set of closed tasks, and it adds 0 model calls.

- **Cap the governor's own cost** — SECURITY — value 3 — effort S — risk low — category: depth governor
  Why: assumption: the stop rules, yield estimates and knee fits are themselves model-judged, so the governor can become the token burn it exists to prevent.
  Done when: the ledger books governor tokens separately; above N% of the thinking it governs, it falls back to fixed per-tier defaults, and a test forces that fallback.

- **Property-test the governor with metamorphic checks** — CLEAN — value 4 — effort S — risk low — category: tests
  Why: assumption: depth rules are tuned by exam score alone. Invariants are free to check with no model: more risk never gives less depth, the result is bounded by the tier cap, the same ledger gives the same budget, and the order of the readings changes nothing.
  Done when: a test fails on a deliberately non-monotone policy and passes on the current one.

- **Add hysteresis to mid-flight escalation** — FIX — value 3 — effort S — risk low — category: depth governor
  Why: "Escalate depth on a probe surprise" and "tune from the ledger" invite flapping. A task could go up, down, then up again, burning tokens each time.
  Done when: a task may escalate at most once per probe-surprise class, a de-escalation needs a minimum dwell of K steps, and a replayed oscillating ledger shows ≤1 change.

- **Treat interrupts as depth labels** — FEATURE — value 4 — effort M — risk med — category: user value
  Why: the user's words show they steer on pace ("just do it" style steers, "don't stop or skip work"). An Esc during thinking, a "go deeper", or a hand reopen carries a free per-area label that the exam never sees.
  Done when: the ledger records each interrupt or deepen request with area and tier, and `sampo depth why <area>` shows the label counts feeding that area's knee.

- **Fund extra depth from idle share slack** — PERFORMANCE — value 3 — effort M — risk med — category: budget
  Why: SESSION_K was just re-set because Claude Code has no 5-hour window, so spend is bounded by share checks, not a clock. Slack at the hourly tick could deepen queued L briefs, never the live task.
  Done when: the tick picks the top queued L brief and deepens it only when projected share stays under the cap, and the deepening stops on cap pressure in a test with a faked share meter.

- **Stop a depth A/B early with a sequential test** — PERFORMANCE — value 3 — effort M — risk low — category: experiments
  Why: assumption: a randomized depth trial needs a fixed sample size. A sequential probability ratio test reaches "this policy is worse" or "no difference" in fewer tasks, so tuning cycles cost less.
  Done when: on simulated ledgers with a planted effect, the test decides in fewer tasks than a fixed-n test at the same error rates.

- **Replay closed tasks on a depth staircase to find the knee** — FEATURE — value 4 — effort L — risk low — category: calibration
  Why: the ideas so far fit knees from history, but history contains only the depth that was used. Replaying reopened FIX tasks at levels 0 to 4 on idle hardware finds the smallest level that would have caught the later fix.
  Done when: for each area with ≥10 reopened tasks, a per-area curve of catch-rate against tokens is written and the tuner reads its knee from it.

- **Gate depth on a plan-confidence logprob** — FEATURE — value 3 — effort M — risk med — category: depth governor
  Why: assumption: depth is set before the plan exists. After a cheap first plan, a one-token "would you bet on this?" read from logprobs gives a model-free signal for spending more, and it can be calibrated against reopen outcomes.
  Done when: confidence bins show a reopen rate that falls monotonically with confidence on closed tasks, and only the lowest bin triggers a deeper pass.

- **Wild: Sleep on it** — FEATURE — value 3 — effort M — risk low — category: capability
  Why: wild; assumption: reversible, expensive L decisions are forced at once. Parking the choice and re-reading it overnight with fresh evidence, such as new commits, probe results and sibling closes, might change answers more often than extra tokens now.
  Done when: for 10 parked decisions, the report states how many changed overnight and what evidence changed them.

- **Wild: Harness-enforced tourniquet with a map of what was left unexplored** — FEATURE — value 4 — effort M — risk low — category: reliability
  Why: wild; T-0831 notes capped `claude -p` children lose their partial results. The harness would enforce the hard budget, and the partial tree plus an "uncovered angles" list would be the required output, not a failure.
  Done when: a child killed at its cap still leaves a file with the readings so far and the angles it never reached, and the next pass starts from that file.

- **Wild: A thinker that must bet before it looks** — FEATURE — value 3 — effort S — risk low — category: calibration
  Why: wild; assumption: a prediction made before the research (likely approach, likely failure mode) scored against the outcome shows when thinking added nothing. That is a cheap, honest measure of the marginal value of the next reading.
  Done when: every L task stores a pre-look guess, and the close reports whether depth changed it, with a rolling "depth changed the answer" rate per tier.

Next question: Does the depth ledger record the depth that was used and the depth that would have sufficed, or only the first, so that a knee can't be learned from it without replay?
Next question: Which thinking steps are model-judged and which are measured, and does any stop rule rely on a judgement that the thinker itself can inflate?
