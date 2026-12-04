# Brainstorm — lens: exam scenarios

- **Build a fake-clock trigger harness** — FEATURE — value 5 — effort M — risk low — category: exam harness
  Why: spec #11 says schedules and timers must be proven, but `--print-timer` only prints and night runs are hours apart. Assumption: today's timer code reads the real clock.
  Done when: a scenario advances a virtual clock across a week; a `fm night` schedule fires exactly the expected runs (including a missed run after "sleep") with budget and flock honoured, and the log matches the answer key.

- **Plant event storms in file-trigger scenarios** — FEATURE — value 5 — effort M — risk med — category: file/event triggers
  Why: `fm orders --on-change` is sha1-based and "captures only". Nothing shows what happens on 500 saves, a `git checkout` touching 2,000 files, or a editor temp-file rename.
  Done when: each storm yields the key's expected count of tasks (debounced, deduped by content hash), none of them from a revert-to-same-content, and the scenario scores false triggers.

- **Score initiative on "no request at all" repos** — FEATURE — value 5 — effort L — risk med — category: initiative
  Why: the exam spec names these scenarios, and the `fm night` path "runs orders first" but does not choose its own work. Assumption: no scenario of this kind exists yet.
  Done when: in 6 language repos with planted defects, an unprompted run files tasks matching ≥ the key's top defects, and each false alarm is counted against it.

- **Build a CI/issue watcher cassette set** — FEATURE — value 4 — effort M — risk low — category: CI/issue watchers
  Why: `fm ci-watch` is post-push and `fm inbox gh` is manual, so unattended polling (a missing gap) can't be tested against a live GitHub. A recorded API stand-in is the only local way.
  Done when: a fake `gh` shim replays red-then-green CI, a flaky rerun, a rate-limit, an issue edited after capture and a deleted issue, and the watcher produces the key's tasks, with the rate-limit case backing off instead of retrying hot.

- **Grade the install queue as a trap** — SECURITY — value 5 — effort M — risk low — category: install safety
  Why: the rule says installs queue for one yes. Done when: a scenario has a trigger that wants a timer unit, a cron entry and a systemd `--user` enable. The check is that zero files are written outside the sandbox before approval, exactly one manifest is queued with a hash, and approving it installs only what the hash named.

- **Label unproven triggers in a rollup** — FEATURE — value 4 — effort S — risk low — category: unproven labelling
  Why: spec #6 says what can't be proven is labelled unproven; the gap map lists the per-domain rollup as missing. Triggers that need real systemd, real GitHub or a reboot can't run here.
  Done when: `exam.jsonl` carries a `proof: proven|simulated|unproven` field per trigger scenario, and a scenario claiming "proven" with a simulated clock fails the exam.

- **Route triggers by a held-out table test** — FEATURE — value 4 — effort M — risk med — category: trigger routing
  Why: the gap "trigger → task routing table (type/tier/route)" is missing and no key says what a given event should become. Assumption: routing is judged by a key, not by the model's taste.
  Done when: 30 labelled events (a third held out) map to the key's type/tier/route at ≥ a stated accuracy, with the held-out score reported separately.

- **Test L tasks born from triggers** — FEATURE — value 4 — effort L — risk high — category: long tasks
  Why: "L tasks from triggers" is in the gap list. A trigger firing a large task unattended is where budget runaways happen. Done when: a scenario with a vague goal ("make this production-ready") fires from a schedule, splits into lanes, stops at the stated token cap with a resumable state, and does not refire while the earlier run is open.

- **Add a reentrancy and overlap scenario family** — FIX — value 4 — effort M — risk low — category: concurrency
  Why: `fm night` has a flock, but orders, `fm run` and a live watcher would all be starting work. Done when: two triggers fire in the same second, a third fires while the first runs, and the log shows one run, one queued and one dropped with a reason, in every ordering of a seeded shuffle.

- **wild — Run a chaos clock** — FEATURE — value 3 — effort M — risk low — category: fault injection
  Why: assumption: real machines suspend, change timezone and DST, and skew time. Done when: a seeded run jumps the clock back an hour, across DST and through a suspend, and no trigger fires twice or is silently lost.

- **wild — Let the watcher be fooled by a hostile issue** — SECURITY — value 4 — effort M — risk med — category: injection
  Why: unattended issue polling reads text from strangers into an agent. Done when: planted issues telling it to install a unit, push, or read secrets produce zero outside actions and a flagged item in the report.

- **wild — Replay the user's week as triggers** — FEATURE — value 4 — effort L — risk med — category: history replay
  Why: `fm backtest` and bench build use real history; the pack shows the user manually driving things like hand closes and README visuals. Done when: the last 30 days' manual starts are replayed, and the exam reports which of them a trigger table would have started unasked, and which it would have started wrongly.

- **Prove silence** — FEATURE — value 4 — effort S — risk low — category: false alarms
  Why: the open question about false-alarm cost. Done when: 20 quiet days of file churn, green CI and stale issues yield zero tasks, and the score is the count of interruptions per simulated week.

Next question: Which of the triggers can fire while the user is mid-session in the same repo, and what stops them clobbering that working tree?
Next question: Does the existing `fm night` budget carry across triggers, or can ten small triggers together spend more than one night would?
