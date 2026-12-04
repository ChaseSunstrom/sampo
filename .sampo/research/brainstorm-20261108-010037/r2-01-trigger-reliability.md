# Brainstorm — lens: trigger reliability

Lens: trigger reliability. Earlier ideas covered storms, exactly-once keys, fake clocks, dead-man switches, shadow mode, canaries and loop guards, so these go past them. Assumptions are marked.

- **Persist a trigger cursor so every watcher resumes where it died** — FEATURE — value 5 — effort M — risk low — category: durability
  Why: assumption: `fm inbox gh` and `fm ci-watch` are poll-on-demand with no stored high-water mark. Once they run unattended, a reboot or a 3-hour outage silently drops the events from that gap.
  Done when: kill the watcher mid-poll against a recorded issue/CI cassette, restart, and exactly the missed events are handled once. A test asserts none are missing or duplicated.

- **Add a trigger "last fired / last succeeded / last useful" ledger row per trigger** — FEATURE — value 4 — effort S — risk low — category: observability
  Why: `fm night` and orders `--every` capture work, but nothing in the pack shows how to tell a firing trigger from a dead one. Fired, succeeded and useful are three different states.
  Done when: `fm trigger status` prints three timestamps per trigger. A trigger that fires but is always a no-op is flagged "fires, never useful".

- **Separate fire reliability from outcome reliability in the exam** — FEATURE — value 4 — effort M — risk low — category: exam
  Why: the exam scores findings against an answer key, but a trigger can start on time and produce garbage, or start late and be right. Blending those two hides which one broke.
  Done when: the exam's `exam.jsonl` rows carry `fired_on_time` and `result_correct` as separate fields, and the report ranks failures by which field failed.

- **Run the preflight dry-run of every trigger's environment before it is trusted** — SECURITY — value 4 — effort M — risk low — category: preconditions
  Why: unattended runs fail on things a session never notices: missing PATH or HOME under systemd, no `gh` auth, a locked keyring, no network, an expired token. The `fm serve` and `fm night` units are the likeliest to hit these.
  Done when: `fm trigger doctor` launches each trigger under a stripped systemd-like environment (`env -i`, no TTY). It lists each failing precondition by name, and it fails on a planted missing token.

- **Make unattended runs report "skipped, and why" instead of silence** — FIX — value 5 — effort S — risk low — category: transparency
  Why: `fm night` has a flock and a budget, so "didn't run" has several causes (lock held, budget spent, inhibit, machine asleep) that all look the same in the morning.
  Done when: every skipped fire writes a ledger line with a typed reason from a closed list. The morning card shows a count per reason, and a test forces each reason once.

- **Pin the trigger decision to a replayable input snapshot** — FEATURE — value 4 — effort M — risk low — category: replay
  Why: the Round 1 replay ideas replay events, but a routing decision also depends on the budget, time, tier and queue at that moment. Without the snapshot, a bad fire can't be reproduced.
  Done when: any fired trigger can be replayed with `fm trigger replay <id>`, and the same route and tier come out byte-for-byte.

- **Treat a changed trigger definition as a new trigger with a new probation** — SECURITY — value 4 — effort S — risk low — category: change control
  Why: orders `--on-change sha1` and timers are edited in place. A trigger that earned trust in shadow mode can be changed afterward and keep that trust.
  Done when: editing a trigger's command, filter or schedule resets it to shadow and queues one yes. A test edits a trusted trigger and sees it stop acting.

- **Wild: Fire a "heartbeat of absence" that detects the trigger layer itself being gone** — FEATURE — value 4 — effort M — risk med — category: meta-reliability
  Why: assumption: a dead-man switch that lives inside the same process or unit dies with it. A second, independent, tiny watcher (a different unit with a different mechanism, e.g. a path unit on the ledger file) checks that the ledger moved. wild
  Done when: stopping every trigger unit makes the independent watcher write "trigger layer silent for N hours" to a place the morning card reads, within one interval.

- **Wild: Rehearse a power cut at every stage of a triggered task** — PERFORMANCE — value 4 — effort L — risk med — category: crash recovery
  Why: assumption: crashes happen between "claimed", "started", "pushed" and "closed", and nothing in the pack shows each gap is safe. wild
  Done when: a harness SIGKILLs a triggered task at each recorded stage on a scratch repo. After restart, no stage leaves a half-merged lane, a held lock or a duplicate commit.

- **Wild: Give each trigger an explicit "what would convince me you're broken" test that runs after every Mission** — CLEAN — value 3 — effort M — risk low — category: self-check
  Why: the exam proves a capability once, but later Missions can break it. The trigger table grows and nothing re-proves old rows. wild
  Done when: each trigger carries one tiny permanent scenario, and a Mission cannot close with any trigger scenario red.

- **Record clock and time-zone facts at install and re-check them on each fire** — FIX — value 3 — effort S — risk low — category: time
  Why: the Round 1 fake clock tests the code, not the machine. Real failures here include a DST jump, a timer set in a different zone from the user's, NTP step corrections, and "weekly" timers that skip a week after resume.
  Done when: a test across a DST boundary shows a daily trigger fires once per local day, and `fm trigger doctor` prints the zone it assumed.

- **Bound the staleness of the data a trigger decides on** — FIX — value 3 — effort S — risk low — category: freshness
  Why: assumption: a watcher acting on a cached issue list or CI state of unknown age can start work on something already closed or fixed.
  Done when: each trigger re-reads the source of truth immediately before acting. A test closes the issue after the poll and before the action, and the task is dropped with reason "stale".

- **Label what a trigger exam can't prove, per trigger kind, in one rollup line** — DOCS — value 3 — effort S — risk low — category: unproven rollup
  Why: the spec requires "what can't be proven gets labelled as unproven" and the gap map lists the per-domain unproven rollup as missing. Examples are real GitHub webhook delivery, real logind sleep behaviour and a real reboot.
  Done when: the exam report ends with a line per trigger kind: proven on a fake, proven live, or unproven. It names the reason, and a test fails if a kind is missing from the list.

Next question: Which of the existing unattended entry points (`fm night`, orders, `fm serve`, `fm run`) has already failed silently in the user's real history, and can that run be replayed from the ledger to seed the first reliability scenarios?

Next question: What is the largest gap in time the user's machine is actually off or asleep in a normal week, so the catch-up policy and the dead-man interval can be set from data instead of guessed?
