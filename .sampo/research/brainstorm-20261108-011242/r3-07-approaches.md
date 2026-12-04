# Brainstorm — lens: approaches

- **Gate S tasks on one executed falsifier** — FEATURE — value 4 — effort S — risk low — category: depth tiers
  Why: the pack says an S task must not pay an L task's cost, and every reading-list idea so far costs more than that. This is the do-less approach. The S floor is one sentence ("this is wrong if X") plus one command that checks X. `fm task finish` refuses a close without the command's output. Trade-off: it only catches the single most obvious failure.
  Done when: closing an S task with no falsifier output is refused, and the same task with one passing probe closes with no extra model call.

- **Turn each reading into a table of example inputs and outputs** — FEATURE — value 5 — effort M — risk med — category: ambiguity
  Why: the "ambiguous" exam kind scores readings against an answer key, and prose readings are cheap to fake. Each reading must emit 3 concrete examples. Readings whose examples are identical collapse into one, and only the rows where examples differ become the question or the spike. Trade-off: it is awkward for non-functional asks, so it falls back to prose there (assumption: most ambiguous asks are behavioural).
  Done when: two paraphrased readings of one scenario collapse to a single reading, and a genuine split produces a diff table naming the differing rows.

- **Count kills by a typed reason** — FEATURE — value 4 — effort S — risk low — category: ritual detection
  Why: the "ritual lists that all read alike" failure from the inversion lens. Each rejected approach carries a reason from a fixed set (premise false, already exists, cost, irreversible, breaks a steer, out of scope) plus a probe ref. The ledger counts uses per type per tier. A type that is never used, or one used on 95% of kills, shows a ritual. Trade-off: a fixed set can force-fit odd kills, so keep an "other" type that is itself counted.
  Done when: `fm` prints the kill-type histogram for the last 100 tasks, and a planted all-"cost" list is flagged.

- **Make the "use what exists" probe run for real before a build wins** — FIX — value 5 — effort S — risk low — category: exists exam
  Why: the "exists" exam kind is a named failure mode, and the Approach section only lists the option. A build approach cannot be chosen until `fm lib`/grep/`fm map` output for the capability is attached. Trade-off: it adds a few seconds of search per task, and lexical search can miss synonyms.
  Done when: on the exists scenarios, the plan cites the existing tool in 100% of the train set, and a build-first plan is refused with no probe output.

- **Plan on a scratch branch, with crossbreeding as a merge** — FEATURE — value 3 — effort M — risk med — category: crossbreed
  Why: "crossbreed" is in the request but has no mechanism today. Each surviving approach is a commit on a plan file in a scratch lane. The hybrid is `git merge`, and a conflict marks a real unresolved trade-off that has to be written down or asked about. Trade-off: it may be heavy for M tasks, so offer it only at L (assumption).
  Done when: two approaches with a conflicting step yield a merge conflict that is listed in the plan, and a compatible pair merges cleanly.

- **Split the work by model: a cheap model enumerates, a strong one picks** — PERFORMANCE — value 4 — effort M — risk med — category: cost per verified result
  Why: the capability is scored on tokens per verified result, and Kalevala already runs "the cheapest model that does it". A tool-less Haiku child lists readings, approaches and failure modes, and the main thread only chooses and falsifies. Trade-off: the cheap model may miss deep angles, and its misses are invisible without the answer key.
  Done when: on the 18 train scenarios, readings recall is within 5 points of single-model and tokens per verified result fall by at least 25%.

- **Deal 5 angles per task from a deck keyed to the blast radius** — FEATURE — value 3 — effort M — risk low — category: coverage
  Why: `fm graph blast` already gives the file set, and 2418 task records give each area's past misses. The angle deck is built from the reopened or FIX-after-FIX tasks, and each dealt angle must be answered "n/a because X" with a check. Trade-off: a fixed deck goes stale, so renew it from the ledger.
  Done when: a task touching a file with 3 past reopens is dealt those angles, and an unanswered angle blocks the plan.

- **Rank approaches by the tests that tell them apart, not by opinion** — FEATURE — value 4 — effort M — risk med — category: evidence
  Why: the request says "choose by evidence, not first instinct". Race lanes are costly, so first write the cheapest test that passes under one approach and fails under another. If no such test exists, the approaches are the same plan and collapse. Only the rest are raced. Trade-off: writing the discriminating test is itself work.
  Done when: a race is only launched when a discriminating test exists, and two near-duplicate approaches get merged instead of raced.

- **Seed the plan with the ask's neighbours from closed tasks** — FEATURE — value 3 — effort M — risk low — category: reuse
  Why: reuse existing history rather than think from zero. Retrieve the nearest 5 closed briefs with their chosen and killed approaches, and use them as the starting list that the new plan must confirm or change. Trade-off: it anchors the plan on the past and may suppress novelty, so label the seeds and also require one reading that none of them contains.
  Done when: a repeated-class task starts with the earlier kill reasons, and the plan states one new reading.

- **Wild: Replay a rejected approach's best case as a Board card** — FEATURE — value 3 — effort M — risk low — category: user trust
  Why: assumption: the user mostly distrusts the unseen alternative, not the chosen one. For each unattended choice the morning card shows the strongest rejected option, its kill probe, and a one-tap "try this instead", which spawns a spike lane.
  Done when: tapping a rejected option on the card starts a spike lane on that approach.

- **Wild: Do the thinking after the fact at depth 0 and full depth, and file only the disagreements** — PERFORMANCE — value 4 — effort L — risk med — category: calibration
  Why: no per-tier depth setting is grounded in data today. On idle hardware, re-plan closed S and M tasks at both depths and compare the choices. Depth is raised only where the shallow answer lost, and lowered where the two agreed every time. Trade-off: it burns idle compute, and "agreed" is only as good as the outcome label.
  Done when: each tier shows a regret rate for depth 0, and a tier with zero regret over 30 tasks has its floor lowered.

- **Wild: A thinker that must hand in a prediction before it looks** — FEATURE — value 3 — effort S — risk low — category: ritual detection
  Why: nothing measures whether the thinking changed the answer. Before the readings, write the instinct answer in one line and seal it. At close, record whether the final plan differs. A tier with a 0% change rate across many tasks is performing ritual. A tier that changes every time is exposed to rigged races.
  Done when: `fm scorecard` shows a changed-answer rate per tier.

- **Wild: Misread the ask on purpose to test the done-when** — FEATURE — value 3 — effort M — risk med — category: falsification
  Why: a done-when that a wrong reading also satisfies is weak. A tool-less child builds the most plausible wrong reading and checks whether the stated done-when still passes it. If it does, the done-when is rejected.
  Done when: planted weak done-whens are rejected on the ambiguous scenarios, and strong ones pass.

Next question: Which of these shows a gain over simply running the second cold read (`fm second`) on the plan, on the same 27 scenarios and at the same token cost?
Next question: What is the user's real reopen rate per tier, and does depth reduce it, or only the number of listed alternatives?
