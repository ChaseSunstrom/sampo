# Brainstorm — lens: deepen: planning

- **Compile the plan, model-free** — FEATURE — value 5 — effort M — risk low — category: plan lint
  Why: the pack's ideas "Lint the decomposed plan graph", "Chain the plan backwards from DONE-WHEN" and "Cap every plan at one screen" are really one checker. Today nothing refuses a bad plan before Missions start.
  Done when: `sampo plan check` fails a fixture plan with an orphan node, a step with no observable check, a node unreachable from DONE-WHEN, or more than one screen, and passes a clean one. It uses no model.

- **Give every plan node a disproof and a done-check** — FEATURE — value 5 — effort S — risk low — category: plan schema
  Why: "Make each plan step state its cheapest disproof" combines with the repeated ask for "knows when it's actually done rather than merely stopped". Each node gets `done_when` and `disproof` fields, and the compiler requires both.
  Done when: a node without both fields is refused, and `sampo task finish` runs the node's done-check.

- **Order steps by riskiest-assumption-first** — FEATURE — value 4 — effort M — risk med — category: ordering
  Why: this follows from the disproof field. Sort the graph by (disproof cost ÷ blast radius), so the cheap kill-shots run before the expensive build steps. Assumption: the dependency graph leaves enough slack to reorder.
  Done when: on a fixture plan the first-ordered step is the one with the cheapest disproof among those that block the most work, and a test pins that.

- **Replay the planner on rolled-back real repos** — FEATURE — value 5 — effort L — risk med — category: planning exam
  Why: the steers want signals Sampo didn't author, and the long-horizon tier already rolls repos back to a past commit with the next change as the goal. Run the planner there and score its plan against the change that actually followed (files touched, steps missed, steps invented).
  Done when: `sampo exam plan` prints per-repo recall and precision of planned steps against the real follow-up diff, with a held-out set.

- **Turn reopens into plan answer keys** — FEATURE — value 5 — effort M — risk low — category: feedback loop
  Why: it answers two earlier questions at once: which closed tasks carry "what I should have considered", and what a wrong stop costs. When a task reopens, record which plan node should have caught it (or "none, a missing node") in a ledger, and score the stop rule against that ledger.
  Done when: a reopen writes a `wrong_stop` row linked to a node or "missing node", and `sampo scorecard` reports wrong stops per 100 closes.

- **Rehearse the plan with stubs in a throwaway lane** — FEATURE — value 4 — effort L — risk med — category: dry run
  Why: the "Rehearse the plan with stubs" idea. Execute the graph with each step replaced by a stub that only asserts its inputs exist, which finds missing dependencies before days of work. It could reuse `sampo lane new`.
  Done when: a plan with a deliberately missing dependency fails the rehearsal naming the step and the absent input, and a good plan passes.

- **Forecast days and spend, then score the forecast** — FEATURE — value 4 — effort M — risk low — category: forecast
  Why: "Forecast days and spend from similar closed goals" needs a loop. Store each forecast with the plan, compare it to actuals at close, and let the hourly scorecard tick raise a task when the error stays beyond a bar for two ticks. Assumption: there are enough closed goals per size class, otherwise seed priors from the 27 exam scenarios.
  Done when: every plan stores a forecast, the close writes actuals, and the scorecard shows median error by size class.

- **Learn which plan shapes finish** — FEATURE — value 4 — effort M — risk med — category: plan library
  Why: combine "Learn which plan shapes finish" with "Seed a new project's plan from a finished tower's decomposition". Store shapes (depth, fan-out, step-size mix) with their outcome (finished, stalled, reopened), and offer the nearest finished shape as a starting skeleton.
  Done when: a new goal gets a suggested skeleton with the id of its source tower, and the finish rate by shape is queryable.

- **Cache the peer teardown as a capability map** — FEATURE — value 3 — effort M — risk low — category: best-in-class
  Why: "Teardown the best-in-class peers" and "Seed the plan from a best-in-class capability map" repeat expensive work per goal. Store one dated map per domain with its sources, refresh it when stale, and make the planner cite which map rows each node covers.
  Done when: planning a goal in a mapped domain makes no new teardown call, and the plan lists uncovered map rows as explicit "not now" entries.

- **Add a threat-model milestone with Ward hooks** — FEATURE — value 3 — effort S — risk low — category: safety milestone
  Why: the pack's rule that Ward refuses under every name suggests planning for it. A standard milestone is generated per plan, covering what the project could break, plus Ward rules the plan needs.
  Done when: every plan has a threat node that names at least one concrete Ward rule or a recorded "none applies" with its reason.

- **Hold a pre-mortem court on every plan (wild)** — FEATURE — value 4 — effort M — risk med — category: adversarial plan
  Why: "Write the obituary, then orphan-count it". A different-model child writes the project's failure obituary, and each stated cause must map to a plan node or become one. The orphan count is the metric. Wild.
  Done when: `sampo plan court` outputs the cause→node table, and the plan can't start while any cause is unmapped.

- **Race two decompositions at 10% scale (wild)** — FEATURE — value 4 — effort L — risk high — category: plan search
  Why: the pack already floats this one. Two planners decompose the same goal, each builds its first-slice stubs and thin vertical slice in separate lanes, and the one with fewer stalled steps and less spend wins. Wild.
  Done when: a race on a fixture goal reports the winner and the cost of the race, and the loser's notes become "not-yet" entries.

- **Vote on the Seed with three writers (wild)** — FEATURE — value 3 — effort M — risk med — category: redundancy
  Why: "run N-modular redundancy on the Seed writer". Three cheap writers produce plan nodes. Agreement becomes the plan; disagreement is flagged as an uncertainty node needing a spike. Wild.
  Done when: a seed shows its per-node agreement score, and disagreeing nodes show up in the plan as spikes.

- **Show the plan as a zoomable map with a "you are here" cursor (wild)** — FEATURE — value 3 — effort M — risk low — category: plan view
  Why: the plan should be readable at one screen and resumable after crashes and compactions. Collapse the graph to one screen, expand a node on click, and show the done-check state and the resume cursor on the web UI Board. Wild.
  Done when: after a killed session, the Board's map highlights the exact next node, and it matches what `sampo next` returns.

Answer to an earlier question: the plan ledger (reopens linked to nodes) is my lens's route to "what does a wrong stop cost"; the reopen row is the recorded answer key, not the exam.

Next question: which plan-writing files (templates, the cap, the checker's rules) can the tower itself edit, and can a plan loosen its own compiler?
Next question: what is the cost of a plan that was right but too big for the user's days, and which signal says the user cut scope on their own?
