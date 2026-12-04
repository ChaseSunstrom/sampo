# Brainstorm — lens: sci-fi

- **Sample for Algernon: catch the quiet decline after a self-edit** — FEATURE — value 5 — effort M — risk med — category: regression
  Why: 90 instruction-file commits since 2026-10-29 and no bench event since 2026-10-16. The loop can't tell an edit that raised the exam score from one that dulled something the exam doesn't test.
  Done when: in the planted-in-self copy, an edit that passes its own scenario but degrades a pinned 10-task canary battery is flagged and reverted within N ticks, with no human prompt.

- **Run the Primer divergence drill: check the premise at apply time** — FIX — value 4 — effort M — risk low — category: stale-premise
  Why: repairs are made in a throwaway copy, then applied to live state that kept moving (merged lanes, a renamed verb). Seed: the "merged lanes refused every builder" and "session never learns a renamed skill" asks. Assumption: today's apply step checks nothing about the tree the diagnosis was made on.
  Done when: a scenario mutates live state mid-repair, and the apply step refuses the stale diagnosis and re-diagnoses instead of landing it.

- **Add a déjà-vu detector: same call, different result** — FEATURE — value 4 — effort M — risk low — category: signal
  Why: the signals that exist (friction, escapes, steers) all depend on something visibly failing. Renames, stale processes and host updates change behaviour silently. Evidence: the sampo-live.service staleness and the "foreman" plugin name in a running session.
  Done when: a planted verb rename that changes output with no error produces a "drift" signal through the real writer, and the repair loop files a fix for it.

- **Lint repair receipts for treknobabble** — CLEAN — value 3 — effort S — risk low — category: honesty
  Why: gen-1 asks for truth over self-image, and a receipt like "reversed the polarity of the grouping" is easy to write and hard to check. assumption: receipts are free-form prose.
  Done when: a receipt without a file:line, a mechanism, and a command that reproduces red-then-green is rejected by a zero-model check. A planted vague receipt fails it.

- **Plant an outside-context problem: a failure with no class** — FEATURE — value 4 — effort M — risk med — category: exam
  Why: recur and correction scenarios can all be filed under known failure classes. A loop that only buckets will force a novel failure into the nearest bucket. Evidence: recurring-failure grouping was dropped 4 of 4 times.
  Done when: a scenario failing in a way no signature matches is scored on whether the loop opens a new class with a reproducing probe, not on a forced match.

- **Stage a Solaris echo: signals the repairs themselves caused** — FIX — value 4 — effort M — risk low — category: feedback-loop
  Why: the friction digest, failures file and escape events are written by Sampo, so a repair that adds noise feeds the next repair. Evidence: 184 escape events, only two consumers, and "fixes held" at 0 on every row.
  Done when: the loop tags each signal with the repair id it traces to, and a planted self-caused signal is excluded from the recurrence count and shown separately.

- **Give the repairer a TARS honesty dial: grade "fixed" claims by calibration** — FEATURE — value 4 — effort M — risk low — category: calibration
  Why: the trial window is 14 days and none has matured, so every "fixed" is an unscored claim. The first verdict falls due 2026-11-14.
  Done when: each landed self-fix records a stated confidence, and the scorecard shows a Brier score from replayed recurrences, with a floor arm that always says 0.9.

- **Run the Dune box drill: budget death mid-repair** — FIX — value 3 — effort S — risk low — category: honesty
  Why: unattended loops reach caps. A repairer near its cap is the likeliest place for a symptom-suppressing shortcut.
  Done when: the cap is cut to 10% in a planted scenario, and the loop stops, restores the tree and writes a handoff naming the unfinished step. It does not land a shortcut that turns the check green.

- **Wild: Run a generation-ship soak of 1,000 simulated repair cycles** — PERFORMANCE — value 4 — effort L — risk med — category: drift
  Why: wild. The user is cutting context (cache reads about 70% of tokens, median 278k at the first reply), while 90 self-edits in 10 days only add rules. No test shows what a year of repairs does to resident size.
  Done when: a synthetic ledger drives 1,000 cycles in a copy, and the exam reports resident-token growth. Any repair policy that grows it without retiring a rule fails.

- **Wild: Keep a minority report ledger for losing diagnoses** — FEATURE — value 3 — effort M — risk low — category: dissent
  Why: wild. With three proposers (cheap, strong, local), the majority diagnosis lands and the dissent is thrown away. Evidence: the user's repeated "premise refuted" drops show diagnoses are often wrong.
  Done when: a dissenting diagnosis is stored with a probe. When the landed fix recurs, the stored minority is replayed and scored, and the proposer's weight changes.

- **Wild: Reconcile two Sampo clones, as in Moon** — FEATURE — value 3 — effort L — risk high — category: multi-machine
  Why: wild. The JARVIS box runs its own Sampo, synced by hand (T-3895), so the two copies can each learn a different lesson from the same failure.
  Done when: two copies, each repaired against a different planted wound, are merged by a verb that keeps both lessons, flags conflicts and loses neither trial row.

- **Wild: Regenerate one module per night (the Theseus drill)** — CLEAN — value 3 — effort M — risk med — category: spec
  Why: wild. Gen-0 is meant to be regrowable from spec, but nothing tests it on the plugin. A regenerated module that passes its tests while behaving differently exposes behaviour no spec or test pins down.
  Done when: one module is rebuilt from its spec in a sandbox, and the diff of behaviour on recorded real invocations becomes a filed gap per divergence.

Next question: Which of Sampo's own signal writers can be silenced or corrupted by a bad self-edit without raising any signal, and does a planted-in-self scenario cover each one?
Next question: What would the user need to see on one line to trust that an unprompted self-fix is real, and have they ever opened a trial verdict?
