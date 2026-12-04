# Brainstorm — lens: deepen: depth governor

- **Fuse the stop rules into one governor verb** — FEATURE — value 5 — effort M — risk med — category: depth governor
  Why: the category holds ~8 near-duplicates ("stop on marginal yield/novelty", "not by count"); they need one definition. `sampo think` keeps a novelty curve (new failure modes, new readings, new kill reasons per pass) and stops when two consecutive angles add nothing new. Assumption: a "new" item can be judged by cheap text dedup plus a distinct-failure-mode check.
  Done when: a thinking pass on a fixture with 3 planted distinct failure modes stops after finding all 3 and at most 2 further empty angles, and the stop reason is logged.

- **Score the governor against planted late readings** — FEATURE — value 5 — effort M — risk low — category: exam
  Why: the exam kinds (ambiguous, exists, race; 27 scenarios, 9 held out) score readings against an answer key, but nothing scores *premature stopping*. Plant the key's rarest reading last in the natural order and report the stop-too-early rate per tier.
  Done when: `fm exam` prints a per-tier "missed-late-reading" rate on the held-out set, and a governor that stops after 2 angles scores visibly worse than one that doesn't.

- **Fit stop thresholds per tier from outcome history** — PERFORMANCE — value 4 — effort M — risk med — category: calibration
  Why: S/M/L tiers fix depth by label, and the task outcomes (`fm outcomes`) already record first-time pass vs rework. Fit each tier's patience (empty angles tolerated) so rework per tier falls without raising tokens per verified result.
  Done when: thresholds live in a data file written by a fit command; the fit is reproducible from the outcomes log, and a before/after on the held-out exam shows tokens per verified result flat or lower.

- **Re-tier from blast radius, then audit the label** — FIX — value 4 — effort S — risk low — category: tiering
  Why: tier is chosen by the filer, but `fm graph blast` already computes fan-out. A task labelled S whose blast touches fix-heavy files (`sampo hotfn`) is escalated, and the audit lists tasks whose label was wrong afterward.
  Done when: filing an S task that edits a function with 20+ dependents prints "tier raised to M: blast 23" and records the reason.

- **Pre-register the thinking budget, flag deviations** — FEATURE — value 3 — effort S — risk low — category: depth governor
  Why: it keeps the governor honest; without a recorded plan, "stopped early" and "ran long" are indistinguishable from drift. Write the planned angle count and token cap at start; the close audit reports actual vs planned.
  Done when: `fm task finish` shows "planned 4 angles/6k tokens, used 7/11k: over by 1.8x" and the line lands in the scorecard.

- **Probe before you race** — PERFORMANCE — value 4 — effort M — risk med — category: lanes
  Why: lane races cost full builds. Run the cheapest discriminating probe per candidate first (grep, a type check, one test) and race only candidates the probes can't separate, spending probe budget on the weakest kill (ledger-style).
  Done when: on a fixture with 3 candidates where probes eliminate 2, no lane is spawned for those, and the kill reasons are written with probe output.

- **Make the ledger charge by cost of a wrong kill** — FEATURE — value 4 — effort M — risk med — category: straw-man ledger
  Why: a straw-man ledger on every S task is the ritual-list failure from the inversion lens. Probe duty scales with undo cost: a rename in one file needs a one-line kill reason, a schema or hook change needs a probe per rejected option.
  Done when: an S task with a one-file diff passes the close audit with unprobed kill reasons, and an L task with a hook change fails it until each rejected option has a probe result.

- **Add hysteresis to mid-flight escalation** — FIX — value 3 — effort S — risk low — category: depth governor
  Why: with a mid-task "this is bigger than I thought" trigger, one noisy signal (a single failing test) can flip a task up and back. Escalate on two independent signals and de-escalate only after a clean gate.
  Done when: a replayed trace with one flapping signal causes zero tier changes, and one with two signals causes exactly one.

- **Cap the governor's own spend** — SECURITY — value 3 — effort S — risk low — category: budget
  Why: a thinking governor that thinks about thinking is the paralysis failure. Give it a hard ceiling (e.g. 10% of the task's expected tokens) and a measured per-call cost, and print its share on the scorecard.
  Done when: a task's governor spend is never above the cap in a 20-task replay, and the scorecard shows governor tokens as a percentage of the total.

- **Show a depth ROI line on the scorecard** — FEATURE — value 3 — effort S — risk low — category: scorecard
  Why: `sampo scorecard` computes the direction's measures model-free, but no line says whether extra thinking bought anything. Report, per tier, the rework avoided per 1k thinking tokens, and flag a tier whose extra depth has shown no gain for two ticks (the lean-substance rule).
  Done when: the scorecard prints "depth ROI" per tier and a tier with zero gain over its window files a subtraction task.

- **Wild: compile survivors into reflexes** — FEATURE — value 4 — effort L — risk med — category: self-modification (wild)
  Why: when the same rejected approach or failure mode recurs across 5+ tasks, the full search is waste. Promote it to a cached reflex: a rule or hook check that fires instantly ("this edit shape has failed 6 times: probe X first"), so deep thinking is spent only on new ground.
  Done when: `sampo repeats` proposes a reflex from 5 matching ledger entries, and a replayed task that matches it skips the matching angle and cites the reflex id.

- **Wild: race the instinct edit against the deep pass** — FEATURE — value 4 — effort M — risk med — category: calibration (wild)
  Why: it tests whether depth earns its cost. On a sample of tasks, run first-instinct and exhaustive in parallel lanes, pick by evidence, and record which won. The win rate is the real price of depth per tier and feeds the threshold fit above. Assumption: the sample can stay at ~5% of tasks.
  Done when: the log holds instinct-vs-deep results for 20 tasks, and the scorecard shows each tier's deep-win rate with a count.

- **Wild: price depth in a model's own uncertainty** — FEATURE — value 3 — effort L — risk high — category: local models (wild)
  Why: for `sampo smith` on local models, token logprobs on the plan are free signals. Low-confidence plan tokens trigger another angle, and high-confidence plans on S tasks skip. Assumption: the local engine exposes logprobs reliably, and they track correctness at all (to be tested against outcomes).
  Done when: on a local model, logprob-gated depth shows a correlation with first-pass failure on 50 tasks, or the idea is recorded as dead with the measured r.

Next question: What does a wrong stop cost the user in practice (a re-open, a reviewer catch, a regression), and is it recorded anywhere so the stop rule can be scored against it, not just against the exam?
Next question: Does depth ever need to differ by who is thinking (Opus, Haiku, a local model), and should the governor's thresholds be keyed by model as well as tier?
