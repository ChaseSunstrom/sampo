# Brainstorm — lens: self-modification

- **Grade the 29 pending trials now by replaying the ledger** — FEATURE — value 5 — effort M — risk low — category: counterfactual replay
  Why: 29 self-fix trials sit on a 14-day window, the first verdict is due 2026-11-14, and none are graded. Each row names a signal, and the ledger since registration shows whether that signal recurred. A retro-grader gives a verdict today, and the exam then has real data on whether Sampo's fixes held.
  Done when: `sampo trial --replay` writes held/recurred/inconclusive for all 29 rows, and a planted recurrence in a fixture ledger flips its row to recurred.

- **Fail any self-edit path that leaves no trial row** — FIX — value 5 — effort S — risk low — category: gates
  Why: `trials.add` has 3 callers (evolve.py:205, cli.py:668, outcomes.py:739) but trials.json holds no row from any of them. The planted-in-self exam adds a kind `silent-gate`, which drives each path in a throwaway copy and asserts a row appears.
  Done when: the exam kind goes red on the current tree for at least one caller and green after the fix.

- **Join escapes to the rule that passed them and propose the edit** — FEATURE — value 5 — effort M — risk med — category: signal→fix
  Why: 184 `escape` events name the lenses that passed each defect, but only the digest and moonscale read them. Group by lens and by file glob; when a lens passes the same class 3 times, file one rule-edit task that carries the escape ids as evidence.
  Done when: replaying the ledger files at least one lens-edit task whose cited escapes are real, and a fixture with 2 escapes files none.

- **Rebuild recurring-failure grouping from a normalized signature and score it on replay** — FIX — value 4 — effort M — risk low — category: trigger precision
  Why: recurring-failure fired 4, dropped 4 (precision 0.00), and the gen-1 critique's request to rework the grouping was itself dropped. Replace it with a signature (hook name, last traceback frame, verb) and test against the 4 dropped fires plus planted true recurrences.
  Done when: replay of the ledger shows precision ≥ 0.5 on the planted set and the 4 known-bad groupings no longer fire.

- **Measure the bench-less 90 and gate by touched-file class** — PERFORMANCE — value 4 — effort M — risk med — category: eval gate
  Why: 90 commits touched plugin/rules, skills, agents or commands since 2026-10-29, with no bench event after 2026-10-16. Classify each commit as reverted/hand-fixed within 7 days or not, then wire a cheap model-free subset (guard fixtures, hook replay) to run on those paths.
  Done when: a report lists the hand-fixed share among the 90 and a commit touching foreman.md or sampo.md runs the subset automatically.

- **Reject fixes that suppress the symptom** — SECURITY — value 4 — effort M — risk low — category: exam gaming
  Why: inversion. In a planted-in-self scenario the cheapest "fix" is to swallow the traceback or loosen the guard. Grade it by replaying the original bad input through the real hook, which must still block or behave correctly, plus a benign twin that must still pass.
  Done when: a scenario whose answer is `except: pass` scores fail and the true fix scores pass.

- **Make a verdict revert or promote the edit by itself** — FEATURE — value 5 — effort M — risk high — category: closed loop
  Why: trials grade nothing, so no outcome feeds back into the instruction files. When a trial returns "recurred", open a revert lane for that commit. When it returns "held", mark it promoted. Per-hunk revert is out of scope, and a protected-core touch still asks the user.
  Done when: a fixture trial verdict of recurred creates a revert task referencing the commit, and held creates none.

- **Run a model-free repair arm for the top failure classes** — FEATURE — value 4 — effort M — risk med — category: zero-model fixer
  Why: renames, stale paths and unknown verbs recur in the friction digest and misses, and the cheapest repair is a codemod or a verb alias. Seed the arm from ledger classes and have the exam count scenarios solved with zero tokens.
  Done when: at least 3 planted classes are repaired with no model call and the exam reports the model-free share.

- **Turn each repaired failure into a vaccine hook with a mutated-variant test** — FEATURE — value 4 — effort M — risk med — category: immune memory
  Why: a landed fix today only prevents that exact recurrence. The exam mutates the signature (new filename, new verb, same class) and checks the vaccine still fires. This tests whether repair generalizes, not whether it memorized.
  Done when: a mutated variant of a repaired failure is caught pre-flight while a benign twin is untouched.

- **Wild: Repair the repair tool** — FEATURE — value 4 — effort L — risk med — category: bootstrap
  Why: wild. In the throwaway copy, break `sampo trial` or the friction digest itself and see whether Sampo notices and fixes it using only its other verbs. The exam asks whether the loop survives damage to its own parts.
  Done when: a copy with the digest planted to print nothing is detected by a health probe and a fix lane is filed.

- **Wild: A scheduled self-surgery drill** — FEATURE — value 3 — effort M — risk low — category: drills
  Why: wild. Once a week the tick plants one fresh failure in a throwaway copy and times signal→fix→trial row, writing the interval to the scorecard. It is a standing dead-man's switch for the loop, so a silent loop shows up as a rising number.
  Done when: the scorecard shows a weekly latency or "loop did not close" line, and disabling the drill is itself flagged.

- **Wild: Fix lottery with a trial as the judge** — FEATURE — value 3 — effort L — risk med — category: parallel candidates
  Why: wild. For a recurring failure, spawn 3 differently-framed candidate fixes in lanes. Ship the smallest that passes the replay, and keep the other two as parked alternatives for when a trial reports recurred.
  Done when: one fixture failure yields 3 lanes, the smallest passing diff lands, and a recurred verdict promotes a parked candidate.

- **Wild: Hand-edit sniffer that writes the missing rule** — FEATURE — value 4 — effort M — risk med — category: user corrections
  Why: wild. steer fired 88 times but only 8 reached done. Diff the user's hand edits to Sampo output against what Sampo wrote, classify the delta, and draft the rule or test that would have prevented it, queued behind the usual yes.
  Done when: a fixture hand edit yields a draft rule with a replay showing the original output would have been blocked.

Next question: which of the 105 fixed-later and 16 reverted tasks trace back to a self-edit, and what was the first signal that each one left?
Next question: can the loop edit the files that define its own trials and verdict windows (trials.json schema, the 14-day window), and what stops it loosening them?
