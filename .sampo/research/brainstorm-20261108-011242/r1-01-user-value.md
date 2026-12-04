# Brainstorm — lens: user value

- **Make every rejected approach carry a kill reason and a probe** — FEATURE — value 5 — effort M — risk low — category: thinking quality
  Why: assumption: Approach sections list alternatives, but nothing checks that a rejection was tested, so a list can be decoration. Fits the straw-man ledger lens and the "fake alternatives" failure.
  Done when: `sampo task check` fails an L brief whose rejected options lack a one-line reason and a probe that was run, and passes one where each has both.

- **Print a depth receipt at close** — FEATURE — value 4 — effort S — risk low — category: observability
  Why: assumption: the user cannot tell whether exhaustive thinking happened or was worth its tokens. The receipt reads "3 readings, 4 approaches, 2 killed by probe, chosen differs from first instinct: yes/no, N tokens".
  Done when: closing an M or L task emits the receipt, and an S task emits at most one line.

- **Stop thinking when the next angle stops finding new failure modes** — PERFORMANCE — value 5 — effort M — risk med — category: depth governor
  Why: the pack's brief says an S task must not pay an L task's cost. The governor counts new failure modes found per reading and stops after two dry rounds, using per-tier thresholds fitted to history.
  Done when: replaying 20 closed S tasks spends at least 40% fewer thinking tokens with no drop in the exam's readings-covered score.

- **Add a falsifier child that must produce a runnable counterexample** — FEATURE — value 5 — effort M — risk med — category: falsification
  Why: the request says "falsify". A different-model tool-less child attacks the chosen design and wins only with a concrete failing input or scenario. A vague objection counts for nothing, which keeps it from becoming ritual criticism.
  Done when: on 5 planted flawed designs the falsifier produces a failing case for at least 4, and on 5 sound designs it concedes at least 4.

- **Crossbreed the race losers into a hybrid candidate** — FEATURE — value 4 — effort M — risk med — category: crossbreeding
  Why: `fm lane race/pick` picks one winner and discards the rest. The request names "crossbreed". A step takes the strongest measured part of each loser, builds one hybrid lane, and races it against the winner.
  Done when: a race records a hybrid lane next to the winner, and `fm lane pick` can choose it on evidence.

- **Measure instinct drift to catch ritual thinking** — FEATURE — value 4 — effort S — risk low — category: thinking quality
  Why: if the final choice always equals the first instinct, the extra thinking is theatre. Record the first-instinct approach before the analysis and compare it with the final pick.
  Done when: `sampo scorecard` shows the instinct-changed rate per tier, and a tier at 0% over 30 tasks is flagged as ritual.

- **Replay the user's real corrected asks as a readings exam** — FEATURE — value 5 — effort M — risk low — category: exam
  Why: the user's own words show repeated "I meant X" style corrections. Mine the past asks that were corrected and use the meant reading as the answer key. The 27 synthetic scenarios may not match how this user words things. Assumption: those corrections are recoverable from the transcripts.
  Done when: a held-out set of at least 10 real corrected asks is scored, and each scored run lists which reading was missed.

- **Ask only when readings diverge in blast radius** — FIX — value 4 — effort M — risk med — category: ambiguity
  Why: asking costs the user attention, and guessing costs rework. Compute the plausible readings and the diff size and blast radius each implies (`fm graph blast`). If the readings touch the same files, pick one and state it. If they diverge, ask one question.
  Done when: on the exam's ambiguous kind, the ask rate falls on same-footprint cases and stays above 90% on divergent ones.

- **Run a use-what-exists probe before any build approach** — FEATURE — value 4 — effort S — risk low — category: simplicity
  Why: the exam has an "exists" kind. Make the probe mandatory and cheap, and log its hit or miss: a repo search, `fm lib`, and installed tools. Do not rely on a model to recall that the thing exists.
  Done when: a brief that proposes new code shows a recorded existence probe, and the exists scenarios pass with zero build proposals.

- **Trace each later FIX back to the missed angle** — FEATURE — value 4 — effort M — risk low — category: reliability
  Why: when a task is reopened or fixed after closing, name the reading, approach or edge case the original thinking skipped. File it as a new exam scenario. Exhaustiveness then improves from what actually went wrong.
  Done when: a closed FIX task links to its source task with a "missed angle" line, and one new scenario is minted from it.

- **Wild: Show a summonable devil's seat for any rejected approach** — FEATURE — value 3 — effort S — risk low — category: delight — wild
  Why: assumption: the user sometimes distrusts a rejection but cannot afford a rerun. One keystroke or `sampo think why-not <approach>` shows the strongest version of the loser, its kill probe's output, and what evidence would flip the choice.
  Done when: the command prints the kill reason and probe output for any rejected option in a closed brief.

- **Wild: Preview three tiny spiked diffs before committing to an L task** — FEATURE — value 4 — effort L — risk med — category: user value — wild
  Why: reading three real 20-line spikes beats reading prose about three approaches. Build on lane spikes, show them side by side on the Board, and let evidence pick unless the user taps first.
  Done when: an L task offers three spikes with their test and size results, and the pick is recorded with the reason.

- **Wild: Put a morning card of unattended decisions with their killed alternatives** — FEATURE — value 4 — effort M — risk low — category: trust — wild
  Why: during the Kalevala nights the system decides alone, and the user sees only the winner. List each decision made while away, the options killed, and a one-key reopen.
  Done when: the card lists unattended choices with the killed options, and reopening one files a re-decision task.

- **Wild: Hold a monthly thinking-off week to price the value of exhaustive thinking** — FEATURE — value 3 — effort M — risk low — category: measurement — wild
  Why: the claim "exhaustive thinking helps" should be tested against a first-instinct arm on the same tasks. The result sets the depth dial per tier.
  Done when: a report gives first-time-pass rate and tokens per verified result for both arms, per tier.

Next question: What fraction of reopened or fixed tasks in the last 60 days trace to an angle that thinking could have caught, versus a bug in the execution?
Next question: Does the user read the Approach section at all, and what would they have to see to trust that thinking was thorough without reading it?
