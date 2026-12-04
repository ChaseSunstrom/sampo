# Brainstorm — lens: verification of the unprovable

- **Propagate unproven status through the claim graph** — FEATURE — value 5 — effort M — risk low — category: claim lineage
  Why: T-3841/T-3842 proved a red-first test on the start tree, and the premise was wrong, yet the verdict stayed "proven." Several dropped items were also refuted only after review, so their dependents were never demoted.
  Done when: marking one premise unproven flips every verdict that cites it to "unproven" in `sampo status` and on the morning card, and a fixture with a chain of three dependent claims shows all three flipping.

- **Print the smallest regression each "no regression" verdict could have seen** — FEATURE — value 4 — effort S — risk low — category: statistical power
  Why: the pack's own measurements show noise ("load-time flake", 0.064 CPU-s per job), yet "no regression" is printed without a detectable-effect size. Assumption: small slowdowns are routinely invisible.
  Done when: a planted 10% slowdown measured across 5 runs is labelled "inconclusive, minimum detectable effect 14%" rather than "no regression."

- **Stop verification with a sequential test and print the posterior** — FEATURE — value 4 — effort M — risk low — category: adaptive verification
  Why: the exam already scores "tokens per verified result," but every check runs a fixed count of reruns. Assumption: most checks settle after a few runs.
  Done when: on a planted 1-in-20 flake, the verdict is reached in fewer reruns than a fixed 20-run check, and the output prints the final posterior.

- **Name the discriminating probe between rival root causes before a fix is accepted** — FEATURE — value 4 — effort M — risk low — category: root cause
  Why: "premise refuted by review" (base never skipped a committed test file) means a hypothesis reached review with no probe that could separate it from its rival.
  Done when: for a planted bug with two candidate causes, the chosen probe's result excludes one cause, and the verdict names the surviving cause.

- **Sweep each stated constant to see which verdicts flip** — FEATURE — value 4 — effort M — risk low — category: spec sensitivity
  Why: the user changed SESSION_K from 2 to 4 mid-stream, and verdicts built on the old value were not flagged. Assumption: other stated constants have the same problem.
  Done when: changing one constant in a fixture spec relabels exactly the dependent verdicts as "stale-spec" and lists them by name.

- **Use a permutation test on every "faster or better" claim** — FEATURE — value 3 — effort S — risk low — category: statistical proof
  Why: a PERFORMANCE claim (`sampo lane land`) was found to rest on an outdated premise, so speedup claims need a noise baseline.
  Done when: a speedup computed from shuffled-noise history is labelled "inconclusive," and a real 3× speedup is labelled "proven, p < 0.01."

- **Prove UI changes on the accessibility tree, with pixels as the residual** — FEATURE — value 3 — effort M — risk low — category: UI proof
  Why: the readme-visuals work relies on screenshots as the only proof of the live Board, and a screenshot cannot show that a control still exists.
  Done when: moving a button without changing its tree node is flagged, and a pure colour change is labelled "visual-only; layout unproven."

- **Give each unproven label a 60-second human check** — FEATURE — value 3 — effort S — risk low — category: human verification
  Why: T-3841's proof was un-reproducible by the user without reading the lane, so an unproven label gave the user no way to check it.
  Done when: every unproven item on the morning card has a one-line command and its expected output, and running it by hand reproduces the verdict.

- **Wild: Write the false-pass story for each proof and test it** — FEATURE — value 4 — effort M — risk med — category: adversarial verification
  Why: the start-tree pass was a false pass the existing checks did not catch. Before a proof is accepted, the verifier writes how it could pass while the claim is false, then tests that story. This is wild.
  Done when: for a fixture where the proof checks the start tree, the generated story names that tree, and the story's test turns the verdict to "unproven."

- **Wild: Search history for prior refutations before accepting a claim** — FEATURE — value 3 — effort M — risk low — category: memory of failure
  Why: assumption: the same premise has been refuted before, in a revert or a dropped task, and nothing looks back. This is wild.
  Done when: a claim whose premise matches a reverted commit's stated premise is labelled "previously refuted, commit X," and the verdict is withheld until someone answers.

- **Wild: Have a cold reader restate the claim before seeing the verdict** — FEATURE — value 3 — effort S — risk low — category: claim clarity
  Why: the user's steers reword the same ask several times, so a claim can mean different things to different readers. This is wild.
  Done when: a restatement that differs from the claim's wording in a load-bearing term marks the claim "ambiguous" and blocks its "proven" label.

Next question: Which verdicts on the morning card cite a premise that no check has ever re-measured, and how many of them come from a constant the user has changed since?
