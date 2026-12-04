# Brainstorm — lens: simplicity

- **Drain the runner before every restart** — FIX — value 4 — effort S — risk med — category: runner restart
  Why: T-7195 showed the runner's exit kills every live builder, and T-7409 restarted it by hand onto new code. A single verb that stops new lanes, waits for live builders to land or park, then restarts would remove the hand step.
  Done when: a test that kills the runner mid-lane shows zero orphaned builders after `sampo runner restart`, and the new runner resumes that lane from its state file.

- **Dedupe brainstorm output by normalized title at intake** — CLEAN — value 4 — effort S — risk low — category: idea dedupe
  Why: the pack's "Ideas so far" repeats the same idea several times, for example "Merge Sampo's Stop hooks into one dispatcher" and "Inventory every transcript row type", each about six times. Duplicates cost tokens and make the backlog harder to read.
  Done when: two titles that differ only by case, punctuation or a leading verb produce one entry, and a pack built from the current list has no repeated normalized title.

- **Put each lane's brief, verdict and close in one file** — SIMPLIFY — value 4 — effort M — risk med — category: lane state
  Why: about 52 lanes need a hand close because close fields, verdicts and briefs sit in different places (cause C in the lead's measurements). Assumption: one per-lane file is simpler for the runner to read and easier to audit than several.
  Done when: every lane folder holds exactly one file for brief, verdict and close, and a lane with all three filled closes with no lead turn in a test.

- **Say everything through one verb: `sampo <sentence>`** — FEATURE — wild — value 4 — effort L — risk high — category: entry point
  Why: wild; the user asked for "literally everything possible", and the verb list is split between `fm` and `sampo` with many subcommands. Routing plain sentences to a verb would be the simplest front door.
  Done when: a table of 20 sample sentences routes each to the expected verb, and an unrouted sentence shows the three closest verbs and runs nothing.

- **Replace the flag combinations with named profiles** — CLEAN — value 3 — effort S — risk low — category: settings
  Why: runs need long strings such as `--rounds 4 --deepen 3 --lens … --seen`, plus separate flags for drive pace, round-first and exam `--final`/`--regressing N`. Assumption: most runs reuse the same few combinations.
  Done when: `fm ideas --profile <name>` produces the same arguments as the current Run line, and the docs list each profile once.

- **Move paused exam tiers out of the live code** — CLEAN — value 3 — effort S — risk low — category: dead code
  Why: the long-horizon tier and the full exam are paused until the end of the run, but their code stays in the default tree, which adds surface to read and test.
  Done when: the default run never imports the paused tier, its files sit in one archive folder with a restore note, and the test suite still passes.

- **Cut the standing rules to one check each** — CLEAN — value 3 — effort M — risk med — category: docs
  Why: the pack lists about 60 standing rules, several superseded or overlapping, and each carries its own check and wording. Assumption: a rule without a check is a note, not a rule.
  Done when: every rule in the rule sheet maps to one named check, rules without a check are listed for removal, and the count drops.

- **Print the whole state as one plain text file** — FEATURE — wild — value 3 — effort S — risk low — category: status surface
  Why: wild; state is spread across the Board, logs and task files. A `STATUS.txt` rewritten on every change would give the lead and user one thing to read, which fits a simplicity goal.
  Done when: after each state change `STATUS.txt` shows every running, waiting and landed lane in under 80 columns, and a test confirms it matches the Board's counts.

- **Store task verdicts as git notes on the trunk commit** — FEATURE — wild — value 2 — effort M — risk med — category: state storage
  Why: wild; verdicts live in local files that a fresh clone does not carry. Assumption: git notes travel with pushes and survive a clone, so a verdict could be read with `git log` alone.
  Done when: in a fresh clone, `git log --notes` shows the verdict for a landed task and matches the local task file.

Next question: Which of the lead's measured lanes would still need a hand close after the single lane file, and which of those gaps are missing information rather than missing storage?
Next question: Which verbs and flags does the user type by hand in a normal week, so the profile and one-verb ideas can be tested against real sentences rather than guessed ones?
