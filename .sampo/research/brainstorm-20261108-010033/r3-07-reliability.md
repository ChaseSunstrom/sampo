# Brainstorm — lens: reliability

- **Alarm when the tower stops climbing** — FIX — value 5 — effort S — risk low — category: watchdog
  Why: all 26 towers failed on 2026-11-06 and no round ran since, and it took a human to notice. A scheduled check should compare "rounds advanced in N hours" with "open work exists" and raise one task.
  Done when: a fixture ledger with open work and no new round for N hours produces exactly one stall task naming the last failure, and no task when work is idle.

- **Dry-run every session step for satisfiability** — FEATURE — value 5 — effort M — risk low — category: preflight
  Why: a tower's spec step needed exam scenarios that towers may not write, so it could never pass. Before a step runs, a fake-model dry run checks its required outputs against its tool, permission and rule fences.
  Done when: the T-3841 rule/step contradiction, replayed, fails the preflight with a message naming both the step and the rule.

- **Collapse same-signature failures into one root-cause task** — FIX — value 4 — effort M — risk low — category: failure triage
  Why: 26 towers failed for one reason, and `sampo night` stopped after two jobs that both hit a held moons store. Fingerprint the failure text and fan out once, not N times.
  Done when: N jobs failing with one signature yield one task listing all N, and the fan-out pauses until it closes.

- **Flag processes running older code than HEAD** — FIX — value 4 — effort S — risk low — category: version skew
  Why: sampo-live.service served stale code for hours until a hand restart on 2026-11-08. Each long-lived process records its start commit, `sampo doctor` flags skew, and the drive restarts it at an idle tick.
  Done when: after a merge touching the live server, doctor shows "skew" and the next idle tick restarts it with no hand step.

- **Derive caps and counters from git, never from stored flags** — FIX — value 4 — effort M — risk med — category: state truth
  Why: 22 "unmerged" lanes, mostly merged and awaiting a hand close, refused every builder. Counters for UNMERGED_MAX and the builder cap should be recomputed from branch ancestry.
  Done when: a fixture with merged-but-open lanes counts zero against both caps, and the stored flag can be wrong without changing the result.

- **Alarm on ship lag** — FIX — value 4 — effort S — risk low — category: delivery
  Why: GitHub got no code from 13:16 to 23:5x on 2026-11-07 because priority trains never shipped. Alert when the oldest merged-but-unpublished commit exceeds a threshold.
  Done when: a merged commit left unpublished past the threshold raises one item, and a train that ships clears it.

- **Hand running sessions a capability-hash handshake** — FEATURE — value 3 — effort M — risk low — category: session sync
  Why: parlor's session never saw a skill that landed after it started or one renamed under the new plugin. At each prompt, compare the session's loaded skill and hook manifest hash with the installed one, and print one line if they differ.
  Done when: adding a skill mid-session makes the next prompt show "1 new skill; reload", and no output otherwise.

- **Refuse durable state in volatile storage** — SECURITY — value 3 — effort S — risk low — category: durability
  Why: the working directory sits under `/run/user/1000` (tmpfs), so a reboot or ENOSPC can erase run state. Doctor checks every state path's filesystem type and free space.
  Done when: pointing a state path at tmpfs fails doctor with the path and a fix, and low free space pauses unprompted jobs.

- **Reconcile booked spend against provider-reported spend** — FIX — value 3 — effort M — risk low — category: cost integrity
  Why: timeouts are booked at the cap and SESSION_K now has a new rationale, so the books are estimates. Nightly, compare the ledger total with the usage report and alarm on drift past a set percentage.
  Done when: a fixture with a 20% under-booking raises a drift item naming the session class that contributes most.

- **Rehearse undo nightly** — FEATURE — value 3 — effort M — risk low — category: reversibility
  Why: "unprompted actions stay local and reversible" is only a claim until undo is exercised. In a clone, apply the day's unprompted fix, run its undo, and compare tree hashes.
  Done when: a deliberately broken undo fails the rehearsal and names the file that differs.

- **Run a clean-room install-and-update soak** — FEATURE — value 4 — effort M — risk low — category: install
  Why: T-3874 adds `sampo update`, auto-update and a rewritten `install.sh`, and nothing proves they work on a blank machine. A nightly container does fresh install, update, and a migration from a Foreman-era home, with no claude on PATH.
  Done when: the soak passes on a blank image, and breaking one `install.sh` step turns it red with the step name.

- **wild — Generate a gremlin matrix from the incident ledger** — FEATURE — value 4 — effort L — risk med — category: chaos
  Why: assumption: each past incident (held store, pid reuse, full disk, stale server, rename alias) reduces to a perturbation. A nightly clone applies one and checks the drive recovers without help.
  Done when: reintroducing the pid-354727 lock hold in the clone makes the drive wait and resume, and the report lists which perturbations were tried.

- **wild — Freeze features by error-budget burn** — FEATURE — value 3 — effort M — risk med — category: governance
  Why: assumption: failures cluster in the newest subsystems. When a capability spends its weekly failure budget, Kalevala may file only fixes there until it recovers.
  Done when: a fixture capability over budget gets no FEATURE task filed against it, and one fix restores eligibility.

- **wild — Track mean time to human notice** — FEATURE — value 3 — effort M — risk low — category: observability
  Why: the 11-06 outage and the stale server both waited on the user. For each failure, record when it happened and when the user first reacted, and rank subsystems by the gap.
  Done when: `sampo scorecard` prints per-class time-to-notice from the ledger, and a class over its bar becomes a task.

Next question: Which of the user's recent "asked" items were discovered by the user after hours of silent breakage, and what alarm would have surfaced each within the hour?
Next question: Does any unattended path write outside the repo or Sampo home (ssh, git config, systemd units), and has a lane ever done so while broken?
