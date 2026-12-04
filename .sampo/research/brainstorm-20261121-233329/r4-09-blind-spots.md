# Brainstorm — lens: blind spots

- **Share one machine-wide resource arbiter across sessions, lanes, mods and card daemons** — PERFORMANCE — value 5 — effort L — risk med — category: resources
  Why: the sampo-ui mod burns half a core per busy session, an open Board costs about a core, and `/api/state?project=all` took 10.8 s at load 22. Each was fixed alone. The question nobody asked is "what happens when everything Sampo owns runs at once on one box?"
  Done when: with 3 busy sessions, 4 lanes and an open Board, a test shows total Sampo CPU stays under a configured cap, and the biggest consumer is named in `sampo doctor`.

- **Bisect red trunk automatically and name the culprit lane** — FEATURE — value 4 — effort M — risk low — category: gates
  Why: T-5552 and T-5553 were hand-reported reds (docs caps, an import-time compile, an animateTransform). Each came from a recent lane, and nothing says which. Predicting red is already listed; locating it after the fact is not.
  Done when: a seeded red commit on a scratch trunk produces a task naming the lane, the commit and the failing module within one train cycle.

- **Run a class-sibling sweep at every close** — FEATURE — value 5 — effort M — risk med — category: agents
  Why: T-5560 is an attacker URL in one sink, T-5553 a second eager compile, and T-5557 a status that ignores `joined`. Each close fixed one instance. A close should ask "what else is in this class?" and file or fix the siblings through a search card.
  Done when: closing a task tagged with a finding class lists at least the grep-able siblings, filed as tasks or marked "none found", before the close completes.

- **Add `sampo why <thing>` to explain any wait, denial or red state** — FEATURE — value 4 — effort M — risk low — category: developer experience
  Why: stale lanes sitting out a round on `_stale_affected` (T-5561), guard hard-denies (T-5379) and "waiting for the first snapshot" (T-5549) all needed the user or a lead to work out why. Assumption: the data to answer each exists in state.
  Done when: for a lane, a task, a denied command and a blank Board panel, `sampo why` prints the one blocking cause and the next command, each covered by a test.

- **Scan the state folder for secrets and untrusted text, then gate writes into it** — SECURITY — value 4 — effort M — risk low — category: privacy
  Why: `.sampo/research` (2836 files), `tasks` (2418) and `archive` (1206) hold model output and pasted text. T-5560 shows model text reaching a sink unescaped. Assumption: nothing scans these folders for keys, tokens or injected URLs.
  Done when: the sweep finds a planted fake key in each folder, and a write containing one is refused or redacted.

- **Put a growth budget on the state folder** — CLEAN — value 3 — effort M — risk low — category: simplicity
  Why: the map is 9732 files, and most of them are Sampo's own state. That cost shows up in map time, search noise and the Board's cold load. Assumption: archived tasks are rarely read.
  Done when: `sampo doctor` reports state size and file count against a budget, and a compaction pass moves cold archives into one packed file without changing `sampo recall` results.

- **Resolve `sampo ask` from the standing steers before it reaches the user** — FEATURE — value 4 — effort M — risk med — category: agents
  Why: the steers say "never block on the user for rules, gates or process" and "never interrupt mid-run", yet the user still files asks like T-5561 for things the system could settle. A cold resolver that matches steers first would honour those steers.
  Done when: a replayed sample of past asks shows the resolver answers the ones a steer covers, and the rest reach the user with the matched steers quoted.

- **Run a clean-room install canary with no `claude` on PATH** — FIX — value 4 — effort M — risk low — category: release
  Why: the standing rule says install, `fm`, `fm doctor` and the task loop must work without Claude. The 5379 guard and the plugin-id rename show how easily drift breaks a fresh install. Assumption: no nightly fresh-clone install runs today.
  Done when: a container job runs `install.sh`, `sampo doctor` and a smoke task on a bare Linux image and fails the build on any step.

- **Meter fixed overhead per queue to find the next batching win** — PERFORMANCE — value 4 — effort S — risk low — category: throughput
  Why: six express lanes took six serial trains (~30 min) where one would do (T-5561 and the express-lane ask). The land train, the 92 card requests and the inbox are queues with the same shape. The question is "which serial queue pays a fixed cost per item?"
  Done when: `sampo doctor` prints per-queue seconds of fixed overhead per item and flags any queue where batching would cut over 30%.

- **Wild: Turn the Board into an ambient lamp** — FEATURE — value 2 — effort S — risk low — category: surfaces
  Why: wild. Heat already means "running now" in Sampo's look. A webhook to a smart bulb or an LED strip, or a tray colour, glows steady for fine, pulses for waiting on you and goes dark for idle. That gives the user a way to know without opening the page.
  Done when: a state change from running to blocked-on-user changes the configured webhook colour within 5 s, in a test with a fake endpoint.

- **Wild: Paste a red CI log and get a lane back** — FEATURE — value 4 — effort M — risk med — category: developer experience
  Why: wild. The "trunk red in N places" asks are pasted failures. A paste-aware command could turn a log into a classified task, a matching fix card if one exists, and a draft lane. The harness already treats pasted text as untrusted data, so the log is read as data and never obeyed.
  Done when: pasting a fixture log with two failing modules creates two tasks, each with a scope and a named card or "no card", and no instruction inside the log is followed.

- **Wild: Attribute user attention to features** — FEATURE — value 3 — effort M — risk low — category: measurement
  Why: wild. Every user-filed ask costs them attention, and none of Sampo's metrics count it. Tagging each ask with the feature that should have prevented it would give a "user-asks per week" figure that drops when the system gets better.
  Done when: the weekly digest lists user-filed asks by feature area with a trend against the prior four weeks.

- **Make the hot-file claim in subagent policy checkable: log every spawn with its model, reason and cost** — SECURITY — value 3 — effort S — risk low — category: agents
  Why: T-5562 makes Agent and Workflow launches follow the usage horizon. Without a spawn ledger, nobody can show any launch actually obeyed it. Assumption: no per-spawn record exists today.
  Done when: every Agent launch appends a row with the model chosen and whether pace overrode it, and a test shows a paced launch logged as haiku.

Next question: Which of these blind-spot classes recur across projects other than Sampo, so that fixes belong in the shipped plugin rather than in Sampo's own repo?
Next question: What does Sampo do when the user is away for a week, and which of these queues and waits grow without anyone noticing?
