# Brainstorm — lens: foreseeing breakage

- **Pre-register every fix's recurrence probe, then fire it after the next host update** — FEATURE — value 4 — effort M — risk low — category: regression
  Why: the pack shows repeat classes (stale services after merges, `task prove` passing on the start tree in T-3841/T-3842, lane caps refusing builders). Existing ideas cover tripwires per fix but not *when* to re-fire them. assumption: Claude Code release notes and `sampo update` are the two moments environment premises change.
  Done when: closing a FIX stores a runnable probe plus trigger events (host version change, `sampo update`, N merges) and a test shows the probe re-runs on a faked version bump and files a task when it goes red.

- **Run a rename-residue canary across every old-name path** — FIX — value 4 — effort M — risk med — category: migration
  Why: the rename is mid-flight (`~/.claude/foreman`, `mods/foreman-ui`, `foreman.lanes`, shim plugins, a session still on plugin 'foreman' that never saw a new skill). Each folder move is a breakage site for hooks, services, and state paths.
  Done when: a scenario creates a pre-rename home dir, runs the folder move, then exercises hooks, the live server, lanes, and skill discovery under both names, and fails if any reads or writes the old path after the move.

- **Forecast the weekly share-exhaustion date from the Kalevala spend ledger** — FEATURE — value 4 — effort S — risk low — category: budget
  Why: the 2026-11-08 steer changed SESSION_K from 2 to 4 because the 5-hour window vanished; the cap now bounds spend only between share checks, so a wrong constant spends silently. assumption: a weekly share exists and is readable.
  Done when: `sampo scorecard` prints a projected exhaustion date from booked spend, and a fixture with accelerating spend flips it to a warning at least a day before the cap hits.

- **Alarm when merged work waits for a ship longer than a train cadence** — FEATURE — value 4 — effort S — risk low — category: delivery
  Why: GitHub got no code from 13:16 to 23:5x on 2026-11-07 because priority trains never ship; it was noticed by hand.
  Done when: a fixture with merged-unshipped commits older than a configured age produces a `doctor` line and a task, and a priority-train-only history triggers it.

- **Model-check lane admission with merged-but-open lanes** — FIX — value 4 — effort M — risk low — category: concurrency
  Why: 22 "unmerged" lanes, mostly merged and left open after a hand close, refused every builder. The fix was a count rule, but the state space (merged/open/closing/hand-closed/dropped) is unexplored.
  Done when: a bounded enumerator over lane states and events (create, merge, hand close, drop, crash) asserts no state where capacity is zero with no live work, and a seeded counterexample is caught.

- **Detect long-lived processes running code older than HEAD** — SECURITY — value 4 — effort M — risk low — category: staleness
  Why: sampo-live.service served stale code for hours; sessions miss new skills. Same class, many processes.
  Done when: `sampo doctor` lists each Sampo-owned process (service, drive, lanes) whose start time precedes the last change to its imported files, and a test with a touched module reports it.

- **Make a hand-closed task replay the close gates in dry-run** — FIX — value 3 — effort M — risk low — category: close
  Why: hand closes left lanes behind, dropped tasks reference closed lanes, and close fields vary. Hand-work is where silent skips accumulate.
  Done when: `sampo task close --hand --dry-run` reports which gates the hand path skipped, and a test shows a hand close on a lane with no red-first test is flagged.

- **Check that every Kalevala session step is satisfiable before launch** — FEATURE — value 4 — effort M — risk low — category: unattended
  Why: towers wait on session steps nothing drove; sessions have no file-editing tools, so a step requiring an edit can never pass and gets held after two failures.
  Done when: each step declares required tools and outputs; a pre-launch check rejects a step needing an unavailable tool, tested with a step that demands Edit.

- **Wild: Fake-host-from-the-future exam** — FEATURE — value 4 — effort L — risk med — category: host drift
  Why: assumption: Claude Code already dropped one premise (the 5-hour window). A stub host that renames a hook field, drops an event, or changes a flag would reveal how many Sampo assumptions are unregistered.
  Done when: a stub host variant per change runs the hook corpus, and every failure maps to a named premise or files a task naming the unregistered one.

- **Wild: Cassandra lane paid only for predictions that come true** — FEATURE — value 3 — effort L — risk med — category: prediction
  Why: assumption: cheap predictions are plentiful, true ones scarce. Scoring by lead time and charging false alarms keeps it honest.
  Done when: a lane files predictions with a probe; it earns only when a later FIX or reopen matches, and a ledger shows precision per week.

- **Wild: Pre-run tomorrow's queue as a dry run on idle hardware** — FEATURE — value 3 — effort L — risk med — category: rehearsal
  Why: failures such as unsatisfiable steps, lane caps, and gate flakes appear only at execution; a dry-run copy would surface them overnight.
  Done when: a nightly job plans the top N queue items in a scratch copy and reports each that would be refused, with the reason, before the real run.

- **Capture the cause when a counter and the truth disagree** — CLEAN — value 3 — effort S — risk low — category: invariants
  Why: lane counts, spend counters, and "unmerged" flags drifted from git reality (the caps pattern). 
  Done when: a doctor check recomputes each stored counter from git and the ledger and prints any mismatch, tested with a corrupted counter.

Next question: Which of these failures reached the user as a surprise versus were caught by Sampo first, and is that split recorded anywhere?
Next question: What premises does Sampo hold about the host (hook payload shape, usage windows, plugin naming) that nothing registers or probes?
