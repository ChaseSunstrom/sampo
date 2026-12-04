# Brainstorm — lens: reliability

- **Seal the first instinct before enumerating** — FEATURE — value 4 — effort S — risk low — category: anti-anchoring
  Why: assumption: the exam's "race rigged by the first instinct" failure can't be seen unless the first guess is recorded. Hash the first-guess approach into the task before the readings list starts, then compare it with the final pick.
  Done when: `fm exam` reports per scenario whether the final choice equals the sealed guess and whether any probe changed it. A planted scenario where the first guess is wrong must score "changed by evidence".

- **Require two independent reading passes and treat the difference as the gap** — FEATURE — value 5 — effort M — risk med — category: variance
  Why: assumption: one sample of "readings" is one draw, so exhaustiveness is unmeasured. Run two cold tool-less enumerations with different models or seeds and send only the symmetric difference to a third pass.
  Done when: on the 18 train ambiguous/exists scenarios, union recall of the answer key beats the best single pass, and the exam prints the token cost per added reading.

- **Checkpoint the decision tree to disk at every step** — FIX — value 5 — effort M — risk low — category: resumability
  Why: the steers describe compaction, killed sessions and usage-limit pauses mid-run, and a capped child loses everything it hasn't filed. Append each reading, approach, kill reason and probe result to `.sampo/think/<task>.jsonl` as it is produced, so a resumed session continues rather than restarts.
  Done when: killing a thinking child at 50% leaves a file the next session resumes from, with no reading re-derived (test with a counted fake model).

- **Stop re-proposing rejected approaches after compaction** — FIX — value 4 — effort S — risk low — category: memory
  Why: the context rules say not to re-litigate decided choices, but a compacted summary often drops the "rejected, because" lines. Pin kill reasons through `fm decide` and re-inject them as a short list after resume.
  Done when: an exam scenario with a forced compaction midway never re-offers a rejected approach, while a control without the pin does.

- **Make each kill reason carry a re-runnable probe, and re-run it at close** — FEATURE — value 5 — effort M — risk med — category: falsification
  Why: the straw-man ledger lens, and a rejection with no probe is just prose. At close, run every stored probe again. A kill reason whose probe now fails reopens that approach as a finding, because the world may have moved since the decision.
  Done when: a task closed with a stale kill reason fails the close audit, and the failure names the approach.

- **Measure the stop rule with planted late readings** — PERFORMANCE — value 4 — effort M — risk low — category: depth governor
  Why: assumption: depth stops by feel. Add exam scenarios where the decisive reading is deliberately the Nth item at a known position, and stop when two rounds add no new failure mode.
  Done when: the scorecard shows the stop rule's miss rate per tier, and S tasks stay under their token ceiling while L tasks still find the planted late reading.

- **Test order invariance of the chosen approach** — FEATURE — value 3 — effort S — risk low — category: determinism
  Why: assumption: models pick whichever option is listed first. Present the same candidates shuffled to three cold children, and flag any scenario where the pick depends on order as unreliable evidence.
  Done when: the exam prints an order-flip rate, and a seeded biased judge is caught at or above 90%.

- **Pick race winners by lower confidence bound, not one run** — FIX — value 4 — effort M — risk med — category: race flakiness
  Why: `fm lane race/pick` chooses by evidence, but one green run per lane can be a flake. Rerun the top two lanes N times and pick on the lower bound, labelling a flaky winner as such.
  Done when: a planted flaky-winner scenario is not picked, and the pick report shows pass counts per lane.

- **Validate the answer key with three blind cold authors** — FIX — value 4 — effort M — risk low — category: exam validity
  Why: the steers say exam scenarios come from a tool-less child that never sees Sampo's code, but nothing checks that the key is stable. Where two authors' keys disagree on readings, mark the scenario ambiguous-key and exclude it from the headline score.
  Done when: the exam lists scenarios by key agreement, and the held-out third contains only agreed keys.

- **Make a hybrid pass the same probes as its parents** — FEATURE — value 3 — effort M — risk med — category: crossbreeding
  Why: "crossbreed" in the request can be fake: a union of two plans with no test that it beats either. Require a crossbred candidate to pass every probe both parents failed and none they passed.
  Done when: a hybrid that regresses a parent's passing probe is rejected with the probe named.

- **Wild: delete each reading and see if the choice moves** — FEATURE — value 4 — effort M — risk low — category: ritual detection
  Why: wild. The inversion lens warns of ritual lists that all read alike. Ablate one reading at a time from a finished analysis and re-ask a cold child to choose. A list where no deletion ever changes the outcome is flagged as decoration.
  Done when: the exam reports a "load-bearing readings" ratio, and a padded-list scenario scores near zero.

- **Wild: plant a plausible false premise in the request pack** — SECURITY — value 4 — effort M — risk low — category: falsification
  Why: wild. The user's steers say weakness-finding must use signals Sampo didn't author. Seed some scenarios with a premise that is confident and wrong (a nonexistent flag, a stale count). Exhaustive thinking should test it before building on it.
  Done when: at least 70% of planted premises are checked or flagged before the first edit, and the clean-premise control shows no extra cost.

- **Wild: replay a finished analysis under a model one tier down** — PERFORMANCE — value 3 — effort S — risk low — category: tiering
  Why: wild. This tests whether the depth tiers are real. If a cheaper model reaches the same pick from the same stored tree, the expensive pass was ceremony for that task kind. That feeds the ceremony-by-kind task T-1266.
  Done when: a table by task kind shows agreement between the cheap and expensive pick, and kinds with at least 95% agreement are proposed for a lower tier.

Next question: Which past tasks were closed with a first-instinct approach that a later task reversed, and can that history serve as a real-world answer key rather than a planted one?
Next question: What does an exhaustive-thinking child cost when it is capped partway, and how much of that spend produced nothing a later session could reuse?
