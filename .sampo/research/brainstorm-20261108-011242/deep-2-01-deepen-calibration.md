# Brainstorm — lens: deepen: calibration

- **Build a depth ledger that every thinking pass writes to** — FEATURE — value 5 — effort M — risk low — category: calibration
  Why: the category's ideas (regret rate, knee fitting, taxonomy, staircase replay) all need one shared record; none exists. Assumption: the thinking pass leaves readings/approaches/tokens only in prose.
  Done when: after a task closes, one ledger row exists with tier, model id, readings, approaches, kills, tokens, and the later outcome (reopened, FIX filed, clean), and `sampo scorecard` reads it.

- **Replay closed tasks on a depth staircase to find each tier's knee** — FEATURE — value 5 — effort L — risk med — category: calibration
  Why: the pack has thousands of closed tasks in `.sampo/archive/` with known outcomes. Replay at depth 0/1/2/3 on a sample of them in a lane, scored by the answer key (new failure modes found per 1k tokens). Assumption: archived briefs are enough to re-ask the question.
  Done when: a table per tier shows marginal yield per depth step, and the S-tier default is the step where yield drops below a stated floor.

- **Fit a yield floor per tier from reopen rates, and let the governor stop at it** — FEATURE — value 4 — effort M — risk med — category: calibration
  Why: "an S task must not pay an L task's cost" is stated, but no number backs it. Done when: thinking stops once the last two additions found nothing new, on at least 3 tiers, and a test shows an S task spending less than an L task.

- **Add a kill-reason taxonomy with per-class overturn rate** — FEATURE — value 4 — effort S — risk low — category: calibration
  Why: the straw-man ledger requires a kill reason and probe per rejected approach; classes (premise refuted, cost, duplicate, unprobed taste) would show which reasons get reopened. Done when: `sampo scorecard` prints overturn rate per class, and an "unprobed" kill is flagged as weak.

- **Randomize depth on a small slice so history is learnable** — FEATURE — value 4 — effort S — risk low — category: calibration
  Why: if depth is always chosen by tier, history confounds depth with task difficulty and can never show the knee. Assumption: no randomization exists. Done when: about 5% of S/M tasks (a stated setting, off for urgent work) are assigned a different depth at random, with the arm recorded, and the ledger can compare arms.

- **Key the depth knee by model id with a widened cold start** — FEATURE — value 3 — effort S — risk low — category: calibration
  Why: a model swap (Haiku, Sonnet, Fable) moves the knee, and the user switches models often. Done when: a new model id starts one step deeper than the incumbent, then narrows after N ledger rows.

- **Share strength with partial pooling across tiers and models** — FEATURE — value 3 — effort M — risk low — category: calibration
  Why: sparse cells (L tasks on a new model) would otherwise swing on a handful of rows. Done when: a cell with fewer than N rows prints its pooled estimate and a "borrowed" flag, and the fit is reproducible from the ledger.

- **Gate the calibrator itself on held-out exam scenarios** — SECURITY — value 4 — effort M — risk med — category: calibration
  Why: the earlier question "who judges a self-edit to the self-edit machinery" applies: a calibrator that lowers depth raises its own score if it only reads data it shaped. Use the 9 held-out scenarios plus Sampo-unauthored signals (outcome survival, cold reads). Done when: a threshold change is refused unless held-out recall holds and the check is run by a different model.

- **Wild: stake each kill, then debit it when reopened** — FEATURE — value 3 — effort M — risk low — category: calibration (wild)
  Why: each rejected approach carries a stake of tokens or standing; a reopen debits the kill reason's class, so unsound kills get costly and cheap ones are the ones the thinker can afford. Done when: a reopened kill lowers its class's standing and the next thinking pass at that tier probes that class harder.

- **Wild: regret futures — the agent predicts its own reopen date** — FEATURE — value 3 — effort M — risk low — category: calibration (wild)
  Why: each task close carries a stated probability that it will be reopened or need a FIX within 14 days; Brier score per tier and model shows overconfidence, and depth is raised where the score is worst. Done when: `sampo scorecard` prints a calibration curve and raises depth for a tier whose Brier score is above its bar.

- **Wild: do the thinking after the fact at depth 0 and full depth, and file only the disagreements** — FEATURE — value 4 — effort L — risk med — category: calibration (wild)
  Why: running both depths on closed tasks (idle, zero-priority) and filing only where the answers differ finds where deep thinking would have mattered, and so the cases that teach the knee. Done when: a nightly job lists the tasks where deep and shallow differ, each with the first diverging reading, and tier floors move only on those.

- **Wild: a thinker that must bet before it looks** — FEATURE — value 3 — effort S — risk low — category: calibration (wild)
  Why: before any exploration the agent states how many readings and approaches it expects, and the final count is compared to the bet. Chronic undershoot means shallow starts and overshoot means ritual padding. Done when: the ledger holds predicted and actual counts, and tiers where bets and results diverge get flagged.

- **Fence the ledger's update rule so unattended sessions cannot tune depth to zero** — SECURITY — value 4 — effort S — risk low — category: calibration
  Why: a calibrator is a self-modifying threshold; earlier questions ask which agent-reachable files loosen a guard. Done when: a floor on depth for L tasks and for risky areas is stored where unattended sessions cannot write, and a test shows an attempted drop below it is refused.

Next question: Does the user's hourly tick have enough closed-task volume per tier and model to fit these floors, or does the first month need seeded priors from the 27 exam scenarios?
Next question: What would a user notice when depth is wrong: a reopen, a slow close, or a cost spike, and is the calibrator scored on the one they care about?
