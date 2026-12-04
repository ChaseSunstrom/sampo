# Brainstorm — lens: inversion

- **Scan tower output for private words before `fm genesis live` publishes** — SECURITY — value 4 — effort S — risk low — category: privacy
  Why: a standing rule pushes site/genesis data to public main on every tower change. Steers and tower files carry the user's words verbatim, and the session context carries an email address. Assumption: nothing scans the published data for emails, home paths or tokens today.
  Done when: a planted email, `/home/<user>/` path and API-key-shaped string in a tower file makes the publish step refuse and name the file and line.

- **Memoise a session step by its input hash** — PERFORMANCE — value 4 — effort M — risk low — category: cost
  Why: four sessions a round run on the spend cap, and cache reads are about 70% of all tokens. A step whose inputs (Seed, specs, exam lines) hash the same as its last clean run buys nothing new. Assumption: steps are not memoised today.
  Done when: a second round with unchanged inputs launches zero sessions for that step and prints "unchanged since <round>".

- **Tune K with an increase/back-off rule from waste and limit signals** — PERFORMANCE — value 4 — effort M — risk med — category: concurrency
  Why: SESSION_K went 2 → 4 by hand when the 5-hour window disappeared, so the user had to notice a premise change. K should instead rise slowly while sessions file work that survives, and halve on a rate-limit, a timeout at the cap, or a hold.
  Done when: on a fake-`claude` run with injected 429s, K falls within one wave and recovers over later waves, and the trace shows each change and its signal.

- **Let session steps be claimed from a board instead of pushed in waves** — FEATURE — value 3 — effort M — risk med — category: agents
  Why: the driver launches waves of K and holds a tower after two failures, so one slow step stalls its wave. A claim file with a lease lets any free slot take the next ready step, and a crashed claimer's lease just expires. Assumption: steps are independent enough to claim in any order.
  Done when: killing a session mid-step leaves its claim to expire and another slot completes the step, with no duplicate filing.

- **Judge "files nothing = failed" by survival, not by filing** — FIX — value 5 — effort S — risk low — category: incentives
  Why: a recent commit made a session that files nothing a failure, which rewards padding. The inbox already holds 325 items and the dropped list shows premise-refuted filings. A session should count as failed if most of what it filed is dropped within N days, and a proven-empty step should pass.
  Done when: a fake session filing five tasks that all get dropped scores failed, a session that files nothing but cites a satisfied check scores passed, and the scorecard shows both counts.

- **Close a plan step as "measured, not built"** — FEATURE — value 3 — effort S — risk low — category: plan state
  Why: the user's drops include "measured, not built: zygote would save ~4%" and "premise refuted". These are real finishes, but they look like abandonment. A step ending with a number and a threshold should count toward done and keep its evidence.
  Done when: a step closed that way shows as done in the burn-up, carries its measurement line, and reopens if the number later crosses its threshold.

- **Smoke the finished product with the tower switched off** — FEATURE — value 4 — effort M — risk low — category: independence
  Why: a standing rule says Sampo works with no claude on PATH. A goal is not finished if the install, doctor and task loop only work while Kalevala is running. Assumption: no test disables the tower.
  Done when: a CI job with the Kalevala drive stopped and `claude` absent runs install, `sampo doctor` and one red-first task, and fails if any of them calls a session step.

- **Count sessions that spend the cap and file nothing as a separate waste figure** — PERFORMANCE — value 3 — effort S — risk low — category: cost
  Why: timeouts are booked at the cap, so a hung step looks like normal spend. A dollars-on-failed-sessions figure per round feeds the K rule above and the scorecard.
  Done when: a round with one timed-out session reports its cap spend under "wasted" and the scorecard shows the weekly total.

- **Show a diff of the finish line against its first version** — FEATURE — value 3 — effort S — risk low — category: developer experience
  Why: the tower can loosen what "done" means as easily as it can meet it, and the user would only see that by reading files. A `sampo goal drift <tower>` command should print added, removed and reworded done-when rows against the frozen original.
  Done when: removing one done-when row in a test tower makes the command list it as removed and exit non-zero.

- **Wild: Make Genesis retire its own parts** — FEATURE — value 3 — effort L — risk med — category: self-obsolescence
  Why: wild. Invert the aim: one Mission per generation must replace a piece of tower machinery with plain data or code that runs without a session, measured by exam parity. Assumption: some steps are mechanical enough to move out of sessions.
  Done when: one session-step type is replaced by a deterministic verb, and the exam score is unchanged with zero sessions for it.

- **Wild: Have a stranger forge the user's next three asks, then score them** — FEATURE — value 3 — effort M — risk low — category: unspoken needs
  Why: wild. Eight recent asks (T-3857 to T-3883) were things no earlier brainstorm predicted. Seal three guessed asks per week in the user's wording, and score them against what the user actually asks.
  Done when: the next week's asks are matched against the sealed guesses and a hit rate is printed.

- **Wild: Write a resignation letter at each DONE** — FEATURE — value 2 — effort S — risk low — category: stop signal
  Why: wild. At DONE the tower writes one page naming what it would build with another $1000 and the predicted value per dollar, so "done" is a priced stop and not a silence.
  Done when: every tower stop produces a letter with at least one costed next step, and a stop without one fails the sweep.

Next question: which of the roughly two thousand ideas already listed have a session path, and which are still catalogue entries nobody will build?
Next question: what fraction of the user's last 30 days of asks was this aspect's plan able to produce unprompted, measured by replaying their messages?
