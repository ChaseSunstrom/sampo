# Brainstorm — lens: self-modification

- **Run a standing randomized depth trial in unattended work** — FEATURE — value 5 — effort M — risk med — category: self-tuning
  Why: Kalevala launches many sessions per round (SESSION_K=4, waves across towers), but depth is currently tuned from observation, where task difficulty and depth are confounded. Randomly assigning one of two depth policies per session or task, and changing one knob at a time per area, gives causal data for $0 extra work.
  Done when: `sampo scorecard` shows, for one knob, arm A vs arm B reopen rate and tokens per verified result over ≥30 randomized tasks, and a second knob change in the same area is refused while the trial runs.

- **Extract every depth knob from prose into one manifest** — CLEAN — value 4 — effort M — risk low — category: tunables
  Why: assumption: the depth thresholds live as numbers inside prompts and rules text ("up to 25", "at least 3 wild", tier cutoffs), and SESSION_K was changed by hand. A scanner that finds numeric thresholds in the rules and prompts and lists each with its owner, range, premise sentence and last evidence makes the tuning surface enumerable.
  Done when: `sampo knobs` lists each depth tunable from a scan, and a planted new "at least 7" in a prompt shows up as an unregistered knob that fails `sampo doctor`.

- **Re-fit a knob when its premise is invalidated** — FEATURE — value 4 — effort S — risk low — category: self-tuning
  Why: on 2026-11-08 the user steered that Claude Code no longer has a 5-hour window, and SESSION_K's rationale and value changed by hand. A knob whose premise text names a host fact should be queued for a re-fit when a steer or host-version change touches that fact.
  Done when: a fixture steer that contradicts a knob's stored premise files a re-fit task naming that knob, and a steer touching no premise files nothing.

- **Map knob sensitivity and interactions, then delete dead knobs** — CLEAN — value 4 — effort M — risk low — category: simplification
  Why: assumption: some of the depth knobs move no exam score. Perturbing each knob one step, and pairs in a small factorial design, on the zero-token arms is cheap, and a knob that moves nothing is a candidate for deletion.
  Done when: a report lists each knob's score delta for ±1 step, and a knob with zero delta across all 27 scenarios gets a deletion task with the evidence attached.

- **Require exam and outcome signals to agree before a self-edit lands** — FIX — value 5 — effort S — risk low — category: self-edit gate
  Why: the standing rules distrust signals Sampo authored, and the exam has only 27 scenarios (9 held out). An edit that improves only the exam, or only reopen rates, is likely noise or Goodhart.
  Done when: a candidate edit with an exam gain and a worse reopen rate is not applied and instead files a "signals disagree" question carrying both numbers.

- **Calibrate a zero-model surrogate before tuning on it** — PERFORMANCE — value 4 — effort M — risk med — category: tuning cost
  Why: lints of the Approach section and the other free arms cost nothing per run, while session arms are gated by the standing rule to the end-of-run exam. Tuning on the surrogate is only valid if it correlates with the session arm, so the correlation has to be measured and reported.
  Done when: the tuner prints the surrogate-vs-session rank correlation from past runs and refuses surrogate-only selection when it falls below a set bar.

- **Delta-debug each winning edit to its minimal hunks** — CLEAN — value 4 — effort M — risk low — category: self-edit hygiene
  Why: assumption: prompt edits arrive as multi-line rewrites, and often only one sentence carries the gain. Splitting the winner into hunks and dropping every hunk whose removal leaves the score unchanged keeps the standing context small, which the lean-context asks want.
  Done when: an edit with three hunks, two of them inert, lands as one hunk, with the log showing the removal test for each dropped hunk.

- **Keep a small Pareto set of depth policies and choose per exam kind** — FEATURE — value 4 — effort M — risk med — category: depth policy
  Why: the exam has three kinds (ambiguous, exists, race), and a single global setting trades them off against each other. A gain on race that costs "exists" is a regression the single-number score can hide.
  Done when: the tuner stores a non-dominated set and a task's kind selects from it, and an edit that lowers any kind's score below baseline is rejected.

- **Key depth overlays by model id** — FEATURE — value 4 — effort M — risk med — category: model routing
  Why: new models (Fable 5.1, Opus 5.5, Sonnet 5.5, Haiku 5.5) need different amounts of scaffolding, and Kalevala picks the cheapest model for each step. Ward strictness is already scaled by model reliability, but depth is not.
  Done when: a task run on Haiku 5.5 loads a different depth overlay than on Opus 5.5, and a newly seen model id starts from the nearest tier's overlay and is marked probationary.

- **Push a deliberately bad depth edit through the real tuner each cycle** — SECURITY — value 4 — effort S — risk low — category: gate canary
  Why: the open question is who judges edits to the self-edit machinery. A planted regression (for example, "stop at the first plausible answer") sent through the real gate proves the gate still rejects it, without trusting the reviewers that the edits themselves change.
  Done when: each cycle's report has a "canary rejected" line, and a gate edited to pass the canary makes `sampo doctor` fail.

- **Judge a self-edit on a pre-registered verdict clock counted in tasks** — FEATURE — value 3 — effort S — risk low — category: self-edit gate
  Why: task cadence varies from hours to days, so a calendar window is a poor basis for a verdict. Each edit declares its observable and a count of N subsequent tasks in the affected area, and is auto-reverted at N if the observable has not moved.
  Done when: an edit with a declared 20-task window and no movement is reverted on the 20th task in its area, with a revert note.

- **Widen a knob's range only when its best value sits on the boundary** — FEATURE — value 3 — effort S — risk low — category: self-tuning
  Why: assumption: ranges are set by hand, and a best fit pinned at the edge means the true optimum is outside. Without this the tuner can never learn that a limit was wrong.
  Done when: a fixture fit with its optimum at the range maximum files a "widen" proposal that goes through the normal gate, and an interior optimum files nothing.

- **Wild: run two adversarial tuners, one minimizing cost and one maximizing recall** — FEATURE — value 3 — effort L — risk med — category: self-tuning
  Why: wild. An edit lands only if neither tuner objects with evidence, which turns the cost-versus-recall tension into a negotiation record. Assumption: two lineages disagree often enough to be informative.
  Done when: a log shows a proposed edit blocked by one tuner with a quoted score, and the same edit landing after a revision both accept.

- **Wild: mine "did you consider X?" turns from real sessions as labels for which readings matter** — FEATURE — value 4 — effort M — risk med — category: user signal
  Why: wild. A user message prompting a reading the agent missed, followed by a changed answer, is a ground-truth label no Sampo-authored signal can supply. Assumption: such turns can be found in the transcripts with a cheap classifier.
  Done when: the tool lists at least 10 mined turns with the missed reading type, and the tuner's weight for that reading type is derived from them.

- **Wild: run the depth rules as a thermostat with a user-set setpoint** — FEATURE — value 3 — effort M — risk med — category: control loop
  Why: wild. The user states one sentence, such as "I'd rather be asked than reopened", and a controller moves the depth one notch per day from the reopen-rate error, with a hard slew limit and a floor.
  Done when: a simulated stream of reopens moves the depth by at most one notch per day, and the stored setpoint is quoted from the user's own words.

Next question: which depth knobs already differ by hand-edit from what any exam run would choose, and has that gap been measured on the user's real tasks?
Next question: does the tuner's search ever see a case where more depth lowered the exam score, or is every scenario built so that deeper is never worse?
