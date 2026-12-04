# Brainstorm — lens: user value

- **Write a finish-line card before any climb** — FEATURE — value 5 — effort M — risk low — category: goal-to-finish
  Why: gen-0 §2 #4 says the plan must know when it is "actually done rather than merely stopped", but T-3843's towers wait on session steps with no stated end. Each goal gets a one-screen card in plain words with 5–10 checks, each bound to a command or an observable. Kalevala stops only when every check passes.
  Done when: `sampo goal show <id>` prints the card, and a tower with one failing check cannot be marked finished.

- **Freeze the finish line and park everything beyond it** — FEATURE — value 5 — effort S — risk low — category: scope
  Why: the steer "no idea is killed for ambition" plus an endless idea list means a tower can climb forever. New ideas that arrive mid-climb go to an "after done" list. The line moves only on a recorded user yes.
  Done when: a test adds an idea mid-climb, the tower still finishes on the original card, and the idea shows under "after done".

- **Offer an ambition dial at goal capture** — FEATURE — value 4 — effort M — risk med — category: intake
  Why: the user's vague goals ("Sampo's own README gets the readme-visuals treatment") hide how much they want. Show three short end states (minimum, solid, best-in-class), each with a days and spend estimate, and size the plan to the pick. The default stands if there is no reply.
  Done when: a vague goal yields three labelled plans, and the chosen one changes the number of steps in the tower.

- **Forecast days and spend from similar closed goals** — FEATURE — value 4 — effort M — risk med — category: planning
  Why: Kalevala has a spend cap per round and the user pays by the week, but nobody says what a goal will cost. Fit the forecast to the task and session history of closed towers, and assume cold-start priors until there are about five towers.
  Done when: `sampo goal new` prints "about N days, about $X (range)", and a replay on closed towers shows the median forecast within 2x of actual.

- **Show a burn-up toward the finish line with an ETA** — FEATURE — value 4 — effort S — risk low — category: progress
  Why: the user steers by feel today ("what moved?"). Plot checks passed against time per goal, with an ETA from recent pace and a "stalled" flag when two ticks pass with no check moving.
  Done when: the Board and the CLI show the same burn-up, and a stalled tower is flagged within two ticks.

- **Stop at good enough when marginal progress per dollar collapses** — FEATURE — value 4 — effort M — risk med — category: stop rule
  Why: the stop rules in the earlier list govern thinking depth. Nothing governs when a whole goal at 85% stops paying for itself. The user sets a floor ("don't spend more than $X per newly passed check"), and the tower reports "stopped at N of M, the rest listed" rather than grinding on.
  Done when: a fixture with a flat tail of checks stops at the floor and files the remainder as a clearly labelled leftover list.

- **Steer a live climb with one sentence** — FEATURE — value 5 — effort M — risk med — category: control
  Why: the user steers constantly ("skip the site", "make it lean"). Today that means a restart or a hand edit. `sampo goal say "..."` records the steer, re-plans only the unfinished steps, and shows a diff of what changed.
  Done when: after `say`, finished steps are untouched, the remaining plan changes, and the diff names the quoted clause.

- **Brief the user on return in at most 3 needs** — FEATURE — value 4 — effort S — risk low — category: return
  Why: the user came back to 22 "unmerged" lanes and hours of unshipped code and had to find out by hand. One screen shows where the goal stands, what changed, and at most three things only they can do, each with a default that stands.
  Done when: the first message after 12+ hours away carries the brief, and it never lists more than 3 asks.

- **Hand the result to a stranger before calling it done** — FEATURE — value 4 — effort M — risk med — category: acceptance
  Why: Sampo's own checks are all authored by Sampo. A cold buyer child gets only the deliverable and the goal in one line and tries to use it. Passing is an extra gate on the finish card. (wild)
  Done when: a planted unusable deliverable fails the buyer test while the same repo passes its own checks.

- **Write a goal-level release note the user can show others** — FEATURE — value 3 — effort S — risk low — category: close-out
  Why: the user asked for README visuals and shareable output, and the pack has per-task receipts but nothing at goal level. At finish, write what is now possible, in the user's vocabulary, with before and after screenshots when there is a UI.
  Done when: finishing a goal writes `notes/<goal>.md` with every line traceable to a closed task.

- **Rehearse the plan with stubs to find missing dependencies** — FEATURE — value 3 — effort L — risk med — category: planning
  Why: sequencing mistakes show up as mid-climb blocks ("blocked: needs libappindicator"). A stub run of every step, no real edits, flags steps whose inputs nothing produces. (wild)
  Done when: a plan with a planted missing prerequisite is caught by the rehearsal before any spend.

- **Let margin notes on the goal page become steers** — FEATURE — value 3 — effort M — risk med — category: delight
  Why: the user's steers arrive as scattered sentences. On the live goal page, selecting a check and typing a note records it as a standing steer attached to that check. (wild)
  Done when: a note typed on a check appears in `sampo decide --list` with the check's id and changes the next plan.

- **Put a doneness thermometer in the statusline** — FEATURE — value 2 — effort S — risk low — category: delight
  Why: assumption: the user likes glanceable state, as with the work bar in the demo. The statusline shows "goal: 7/10 · ETA Thu".
  Done when: the statusline matches `sampo goal show` within one tick.

Next question: How often does a user-visible "done" claim from Kalevala get reopened within a week, and is that rate recorded per goal?
Next question: What does the user do in the first minute after returning from a multi-day absence, and does the brief answer that first?
