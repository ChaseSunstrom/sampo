# Brainstorm — lens: one-shot quality: fewer review rounds, fewer escapes, class-level fixes

- **Lint each brief's Done-when into a runnable check before a lane starts** — FEATURE — value 5 — effort S — risk low — category: brief quality
  Why: The one-shot rate is 34.6%, and close:audit refusals (1,582) show the builder starts without a clear pass condition, then gets refused after the work. Assumption: most Done-when lines are prose that no command can run.
  Done when: A brief whose Done-when maps to no runnable command is refused at intake, and on 50 past briefs the refused set's one-shot rate is below the accepted set's.

- **Carry footprint-matched past escapes into the brief as named checks** — FEATURE — value 5 — effort M — risk low — category: escape memory
  Why: There are 163 escapes, and about 208 of 307 WHY-NOT-CAUGHT lines say no test covered the case. The same files keep producing escapes, but a new brief doesn't carry them.
  Done when: A brief touching a file with a recorded escape lists that case as a named check, and the lane is held if the test diff doesn't add it.

- **Predict one-shot odds from brief features and split low-odds briefs before a builder runs** — FEATURE — value 4 — effort M — risk med — category: dispatch
  Why: 234 of 676 lane tasks one-shot. Footprint size, Done-when count and prior escapes in the footprint are already in the ledger. Assumption: those features separate passes from fails on held-out data.
  Done when: On a held-out month, the low-odds bucket's one-shot rate is at least 15 points under the high-odds bucket, and split lanes land at a higher rate than unsplit ones.

- **Count a review finding as blocking only when it ships a failing reproducer** — FIX — value 5 — effort M — risk med — category: review signal
  Why: There are 17,344 round-2+ findings, LOW is 65% of all findings, and "edge" and "untested claims" drive much of the rework. A finding with a failing test is a fact. One without is an opinion that still spends a fix round.
  Done when: A finding with no failing test is filed as a non-blocking note, and replaying 100 recent findings shows fewer blocking findings with no rise in escapes over the next 30 days.

- **Reproduce each green verdict in a fresh clone before landing** — FIX — value 4 — effort S — risk low — category: landing integrity
  Why: Escapes include tmpfs-vs-ext4 and PATH-shape differences, and 95 lane_train_red events came from lanes green only in their own worktree.
  Done when: A seeded PATH-dependent test passes in the lane and fails the clone check, and the lane is held with the difference named.

- **Snapshot the public surface a diff touches and refuse changes the brief didn't declare** — FEATURE — value 4 — effort M — risk low — category: contract safety
  Why: Escapes include "builder contract text drifted from the constant the pilot reads" and hand lists that mirror code. No check compares the names a diff changes with the names the brief declared.
  Done when: A diff that changes an undeclared public name or constant is refused with that name, and a seeded drift is caught inside the lane.

- **Run three fix candidates in scratch trees and keep the one the finding's test accepts** — FEATURE — value 3 — effort M — risk med — category: fix rounds
  Why: 913 of 941 fix rounds ran no test, and 723 of 955 were followed by another changes_asked. Assumption: three cheap candidates cost less than one extra review round.
  Done when: On 30 findings with reproducers, best-of-three passes the reproducer at least as often as one fix, and the fix-round count per finding falls.

- **Wild: Make the builder answer each lens's question list in its report before any lens is paid** — FEATURE — value 4 — effort S — risk low — category: self-review
  Why: Wild: each answer carries a file and line, so reviewers check only the answers that are wrong instead of rediscovering the whole review. Assumption: builders answer honestly when the answers are spot-checked.
  Done when: A report with an unanswered lens question is returned without a reviewer run, and reviewer spend per lane falls on a sample of 50 lanes.

- **Wild: A second model writes the acceptance tests from the brief and never reads the implementation** — FEATURE — value 4 — effort M — risk low — category: blind tests
  Why: Wild: builder-written tests share the builder's blind spots, and mock-only tests and guard-spelling gaps escape. A writer working only from the spec tests the spec, not the code.
  Done when: On a seeded bug set, blind tests catch at least as many defects as builder tests, and a lane that passes only its own tests is held.

- **Wild: Re-mutate landed code each week and file a task for each surviving mutant** — FEATURE — value 3 — effort M — risk low — category: retro-audit
  Why: Wild: a landed test can stop biting as code around it changes. The filed mutation ideas target new changes; this audits old landings.
  Done when: A weekly run over a fixed set of landed files reports survivors per file, and each survivor files one deduplicated task containing the mutant.

- **Split a lane when it reaches its third changes_asked, not the next round after that** — CLEAN — value 4 — effort S — risk low — category: review rounds
  Why: The standing cap is two review rounds, and the pack shows repeated changes_asked. A third request usually means the lane is too big for one shot. On the open question: at least three of the seven recent FIX asks (gates, plan gate, pilot outcomes) sit on the same refusal path, so collapsing that path is plausible but unproven.
  Done when: A lane reaching its third changes_asked is split into footprint-disjoint lanes automatically, and a test trace shows no lane with more than two review rounds.

- **Show the one-shot rate per role and lane kind on the Board** — CLEAN — value 3 — effort S — risk low — category: observability
  Why: The one-shot rate is in the ledger but not in front of the user, so a regression stays hidden until a cost review. Assumption: the user acts on a number they see every day.
  Done when: The Board shows one-shot rate by role and lane kind for the last 7 days, and a seeded drop in a test ledger changes the displayed figure.

Next question: Which of these checks would a lane's own builder write, and which must the lander or a separate model write before anyone can trust the result?
Next question: Do the 64 tasks that hold 72% of gate refusals share a footprint, so one brief-level fix could remove most of them?
