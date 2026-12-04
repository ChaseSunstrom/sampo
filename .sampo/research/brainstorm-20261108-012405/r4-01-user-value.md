# Brainstorm — lens: user value

- **Rank the next step by user-minutes returned** — FEATURE — value 5 — effort M — risk med — category: prioritization
  Why: The pack's hand-work days (2026-11-08: hand closes, train triage, README visuals, manual restarts) show where the user's time actually goes. Plan ordering currently runs on exam gaps and tower aspects. A ledger of minutes per hand-intervention category, before and after each shipped capability, would let the tower fund what returns the most time. Assumption: hand interventions can be counted from the ledger and transcripts.
  Done when: `sampo scorecard` prints minutes returned per shipped capability, and a fixture round picks the step with the larger measured return over one with the larger exam gap.

- **Require a "you'll notice" line on every plan step** — FEATURE — value 4 — effort S — risk low — category: plan quality
  Why: Many asks in the pack are things the user saw break (stale live page, 22 phantom unmerged lanes, no code on GitHub for hours). Steps with no user-visible sentence go into an infra bucket capped at a share of each round. Assumption: infra steps are currently uncapped.
  Done when: a plan lint fails a step with no noticeable-change line unless it sits in the capped bucket, and the cap is read from one limits file.

- **Merge sibling asks into one goal with a shared finish line** — FEATURE — value 4 — effort M — risk low — category: intake
  Why: T-3857/58/59/67 (skills) and T-3874 with T-3881/82/83 (update) were filed as separate pieces of one wish. Each piece got its own plan, and nothing says when the whole wish is done. Grouping them lets "done" mean the wish works end to end.
  Done when: filing the T-3881 to T-3883 fixture attaches them to T-3874's goal, and the goal closes only after one end-to-end check passes.

- **Emit a try-it card at the end of every round** — FEATURE — value 4 — effort S — risk low — category: close-out legibility
  Why: The user must discover each new capability by hand, and they asked for `sampo update` and skills to be usable at once. The card is one copy-paste command that exercises the newest capability on their own repo, dry-run first. Whether they run it is an adoption signal the stop rule can use.
  Done when: the round report includes a command that exits 0 in a scratch clone, and the ledger records whether it was run within 7 days.

- **Mirror spend against the user's words** — FEATURE — value 4 — effort M — risk low — category: priority alignment
  Why: The user's steers weigh specific areas (lean context, update, skills, README). Round spend is chosen by tower aspects. A weekly table of dollars by area against the share of the user's messages on that area would show the mismatch before it costs a month.
  Done when: the scorecard prints a two-column area table, and an area with over 3x spend share versus words share raises a task.

- **Add a "what you can do now" page generated from closed goals** — FEATURE — value 3 — effort M — risk low — category: legibility
  Why: The README overhaul ask and the live Board suggest the user shows the product to others. A page of verb-first capabilities, each backed by a passing check from a finished goal, stays honest. Assumption: closed goals carry a runnable check.
  Done when: the page lists only capabilities whose check passed in the last 7 days, and a failing check drops its line.

- **Report wasted climb time as its own figure** — PERFORMANCE — value 3 — effort S — risk low — category: cost visibility
  Why: The pack's "a session that files nothing failed" and timeouts booked at the cap mean spend can vanish with no output. Wasted dollars by cause (timeout, empty filing, hold, stale premise) shown per round let the user judge the change from SESSION_K 2 to 4.
  Done when: the round report splits spend into kept versus wasted with a cause label, and the two sum to the booked total.

- **Hand the user a plain "stuck on you" list with defaults** — FEATURE — value 4 — effort S — risk low — category: blockers
  Why: Blocked items (T-0325 needs a sudo pacman install, T-0335 through T-0337 need live harnesses) sit for months because only the user can unblock them. Each entry carries the exact command, a default, and what it unlocks. Items the user ignores for 30 days expire with a note.
  Done when: `sampo next` ends with at most 5 entries, each with a runnable line and an unlocks count, and ignored ones age out.

- **Wild: run a bedtime wager** — FEATURE — value 3 — effort M — risk med — category: unattended work
  Why: The user writes one wish and a dollar cap before sleeping. In the morning there is either a landed result with a try-it card, or a refund note saying what was learned, with unspent budget returned to the pool. This turns "climb unattended" into a promise the user can price. wild
  Done when: a fixture wish with a $5 cap ends in exactly one of those two outcomes with spend at or under the cap.

- **Wild: cut a round reel from real UI runs** — FEATURE — value 3 — effort L — risk med — category: delight
  Why: The README already carries `demo/live.svg`, a recorded run. A short reel is produced after each round by replaying the round's try-it cards in the Board and Claude Code mod and rendering frames. The user gets something to show, and it breaks visibly if a capability regresses. wild
  Done when: the round produces an SVG or GIF under a size cap from a scripted run, and a failing try-it card marks the frame red.

- **Wild: let the user veto a past "done" by reply** — FEATURE — value 3 — effort M — risk low — category: trust
  Why: The user has reopened closes by hand (the false premise drops, a test that passed on the start tree). A one-word reply to a "done" notice reopens the goal. The veto is logged against the stop rule, so wrong stops become data. wild
  Done when: a reply of "no" on a done notice reopens the goal with the stated reason, and the scorecard shows wrong stops per tower.

- **Quote the user's sentence in every round's opening line** — FEATURE — value 3 — effort S — risk low — category: alignment
  Why: Gen-0 steers want the user's own words as the anchor. Each round's report opens with the user's quoted sentence that the round served, or says "no user sentence behind this round". The second form is itself a signal.
  Done when: every round report starts with a quote that exists verbatim in the intake log, or the explicit no-sentence line.

Next question: Which of the user's asks in the last 30 days would a minutes-returned ranking have ordered differently than the exam-gap ranking did, and did the user's own order match it?
Next question: When the tower declares a goal finished, what is the first thing the user does by hand afterward, and is that recorded anywhere?
