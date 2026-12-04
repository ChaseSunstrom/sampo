# Brainstorm — lens: user value

- **Route proven chores to local models by task kind** — FEATURE — value 5 — effort M — risk med — category: routing
  Why: the user pushes on cost, speed and the weekly horizon (T-5562), but cards are only called by `sampo code` and the bench. assumption: the bench already gives per-kind pass rates for local + cards vs Claude.
  Done when: for one S task kind with a measured local+cards pass rate above a threshold, `sampo next` hands it to smith, and the ledger shows the Claude tokens it avoided.

- **Show a weekly "hours given back" receipt in dollars, turns and horizon** — FEATURE — value 4 — effort S — risk low — category: observability
  Why: the user asked "have them actually be used". Nothing yet turns card use into the unit they care about, which is usage left before the horizon. assumption: call rows will exist once logging lands.
  Done when: `sampo card report --week` prints calls, turns saved and the shift in the budget-pace horizon, and prints "no calls" honestly when there are none.

- **Ship a registry-edit card pack that cannot conflict or bust caps** — FEATURE — value 5 — effort M — risk low — category: gate fixers
  Why: the user hit MASTER.md lines over 160 chars, a Skills listing at 2699 of 2600, PluginFiles drift, and wants shared registries conflict-free by construction (T-5552, T-5553). A card appends an entry in sorted position and refuses past the cap.
  Done when: adding a new module through the card leaves `test_docs` green and touches only its own sorted line in a two-lane merge.

- **Add profiler-reader cards for the user's CPU complaints** — FEATURE — value 4 — effort M — risk low — category: performance
  Why: the sampo-ui mod burns about half a core, `/api/state?project=all` took 10.8 s cold, and the CPU panel read 438 cores. A card that runs cProfile or py-spy under the jail and returns the top 3 frames with file:line lets Claude or a local model attack hotspots without reading traces.
  Done when: `sampo card call py-hotspots cmd=...` returns the top frames, and a planted slow function ranks first in its tests.

- **Check "will this get a fix round" before review** — FEATURE — value 4 — effort M — risk low — category: review
  Why: the user asked for fewer review fix rounds and a brief carrying the most frequent finding classes. Make each frequent class (unescaped model output in outside.py, import-time regex compile, a `joined` flag ignored) a checker-only card that runs on the lane diff.
  Done when: replaying T-5560 and T-5516's original diffs, the matching cards flag the same issues the reviewers did.

- **Add an undo window to every applied card call** — SECURITY — value 4 — effort S — risk low — category: trust
  Why: cards apply bytes to the user's files; local models will be doing this unattended. One-command revert makes it safer to let them. assumption: the apply step can snapshot the scoped files.
  Done when: `sampo card undo` restores the last call's files byte-for-byte, and refuses with a reason if they changed since.

- **Ship release-and-ship pipeline cards** — FEATURE — value 3 — effort M — risk low — category: ship
  Why: the user pushes through `sampo ship` (grant spent on use) and the repo wants changelogs, receipts, and landing-ladder text (T-0795). Cards write the plain close-out receipt and check the gate list.
  Done when: closing a task produces a receipt through a card with a checker verifying it names the commit, the tests run and the grant spent.

- **Rank the 92 card requests by value, not age** — FEATURE — value 4 — effort S — risk low — category: backlog
  Why: draining is already proposed, but 92 requests of unequal worth would burn author time on SVG-style low-value cards. Rank by repeat count × turns each costs, and show the top 5 at `sampo next`.
  Done when: `sampo card requests --top` lists the 5 with their evidence, and a request seen 4 times outranks a one-off.

- **Install a starter deck at first run, chosen by detected stack** — FEATURE — value 3 — effort S — risk low — category: onboarding
  Why: the map already detects cargo, rust and python; any new project starts with no cards and nothing teaches the user they exist. assumption: stack cards map to card packs.
  Done when: running `sampo init` in a Rust repo lists a starter deck of at least five cards, each with a passing self-test printed.

- **Wild: Turn a user's correction of a card's output into a test** — FEATURE — value 4 — effort M — risk med — category: learning
  Why: the user steers hard and often; when they edit a card result, that edit is the clearest signal the card was wrong. Record the input, the card's output and the user's fixed version as a new `tests.json` case. wild
  Done when: editing an applied card's output and running `sampo card learn` adds a failing case, then the card is fixed until it passes.

- **Wild: Triage card proposals on the phone, one swipe each** — FEATURE — value 3 — effort M — risk low — category: devices
  Why: the user dislikes being interrupted mid-run, and 53 proposals came from a local writer. A daily swipe deck (approve, retire, "ask me later") with the evidence and preview lets them steer cards in 30 seconds. wild
  Done when: the live page serves `/cards/triage` showing one proposal at a time, and a swipe writes an approve or retire record that `sampo card list` honours.

- **Wild: Let the weekly budget pace pick the model that fills each card** — PERFORMANCE — value 4 — effort M — risk med — category: cost
  Why: when pace holds, subagents drop to haiku (T-5562). The same signal can choose between a local model card, a Haiku fill and a Claude fill. Cards are the one place where model quality is checked afterwards by the checker, so it is safe to downshift. wild
  Done when: with pace holding, a model-kind card runs on the cheapest tier whose checker has passed it recently, and the ledger records which tier ran.

- **Explain a refusal in one sentence with the next step** — FIX — value 3 — effort S — risk low — category: docs
  Why: results come back as `stale`, `bad_input` or `environment`; a user or small model needs the fix, not the type. assumption: no plain-language mapping exists today.
  Done when: every non-applied result prints a "what to do" line, and a test asserts each of the six types has one.

Next question: which of the 37 built-in cards would the user miss if deleted tomorrow, and what does that say about which areas to fill first?
Next question: what does a "card-covered" task kind need to be trusted unattended: a pass rate, a sample size, or an undo window?
