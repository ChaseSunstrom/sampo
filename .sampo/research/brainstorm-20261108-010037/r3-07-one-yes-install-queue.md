# Brainstorm — lens: one-yes install queue

- **Stage installs as one hash-pinned manifest** — FEATURE — value 5 — effort M — risk low — category: install queue
  Why: gap map says "install queue (3)"; `--print-timer` only prints and fm serve's unit is hand-made. Assumption: no queue file exists today.
  Done when: `fm install queue` writes one manifest listing every unit/timer with sha256 of each file, and `fm install apply` refuses if any hash differs from what was shown at the yes.

- **Show a consequence card at the yes** — FEATURE — value 5 — effort M — risk low — category: consent
  Why: a bare "yes" is blind. Card lists files written, units enabled, next 5 fire times, estimated tokens/night, and the exact undo command.
  Done when: the card renders for a fixture manifest and every listed path matches what apply actually touches (diffed in a test).

- **Rehearse each unit in a bare systemd environment before asking** — FEATURE — value 4 — effort M — risk med — category: verification
  Why: user-level units run with minimal PATH/HOME; "works in my shell" is the classic failure and the exam must label it unproven otherwise. Assumption: `systemd-run --user` is available; fall back to `env -i` and label as unproven-weaker.
  Done when: a unit with a PATH-dependent ExecStart fails rehearsal and is not offered; a good one passes.

- **Make apply transactional with a one-key undo** — FEATURE — value 5 — effort M — risk med — category: reversibility
  Why: rules demand unprompted actions be reversible. Write an uninstall receipt per apply.
  Done when: kill -9 injected between steps leaves either the old or the new state (never half), and `fm install undo` restores the pre-apply tree byte-for-byte.

- **Install one dispatcher unit, add triggers as table rows** — FEATURE — value 4 — effort M — risk low — category: simplicity
  Why: one yes ever, then new triggers are data rows in the trigger table (a different, reviewable class), not new units. Fewer systemd surfaces to prove.
  Done when: adding a trigger row creates no unit file, and a test asserts the queue stays empty.

- **Pin ExecStart to an immutable snapshot behind a stable shim** — SECURITY — value 4 — effort M — risk med — category: supply integrity
  Why: a unit that runs a mutable repo path lets a later self-edit change what runs unattended without a second yes. Assumption: units currently point into the live tree.
  Done when: editing the repo script does not change what the installed unit runs until a new queue entry is approved.

- **Remember declines with their reason** — FEATURE — value 3 — effort S — risk low — category: user value
  Why: re-queueing a rejected install is the fastest way to lose trust (false-alarm cost question in the pack).
  Done when: a declined entry is not re-queued for the same manifest hash, and `fm install declined` lists reason and date.

- **Detect drift between manifest and the installed units** — FEATURE — value 4 — effort S — risk low — category: ops proof
  Why: an "ops" proof kind is missing in gap #6; drift detection is cheap and deterministic.
  Done when: hand-editing an installed unit makes `fm install check` report drift and re-queue a repair entry.

- **Verify an install by its first real fire** — FEATURE — value 4 — effort M — risk low — category: verification
  Why: enabling a timer proves nothing; the exam should label an install "unproven" until a real fire is observed in the ledger.
  Done when: an applied entry shows `unproven` in the rollup until a fire record appears, then flips to `proven`.

- **Queue linger and reboot survival as their own item** — FEATURE — value 3 — effort S — risk low — category: ops
  Why: user timers silently stop at logout without `loginctl enable-linger`, a system-level change needing its own yes. Assumption: not handled now.
  Done when: the queue contains a distinct linger entry when it's missing, and a trigger exam scenario is labelled unproven when it isn't set.

- **Ship install-queue scenarios in the exam, with a held-out third** — FEATURE — value 5 — effort M — risk low — category: exam
  Why: spec demands the exam prove self-triggering; scenarios: tampered manifest, half-applied crash, declined re-queue, no-yes-no-install.
  Done when: scenarios live in the suite, a third are excluded from selection, and results land in `research/genesis/exam.jsonl`.

- **Wild: Dress-rehearse on a throwaway twin** — FEATURE — value 3 — effort L — risk med — category: wild
  Why: wild. Spin a scratch `$HOME` with a fake clock, run the proposed units for a simulated week, and show the yes card the resulting ledger.
  Done when: the card includes a simulated week of fires, count, and cost.

- **Wild: Make the yes a commit** — FEATURE — value 3 — effort M — risk med — category: wild
  Why: wild. A tracked `autonomy.lock` file means approval is a diffable, revertable git commit, with `git revert` as the undo.
  Done when: apply reads only entries present in a committed lock and refuses uncommitted ones.

- **Wild: `fm machine rewind <date>` over a tracked unattended state** — FEATURE — value 3 — effort L — risk high — category: wild
  Why: wild. Keep installed unit state in a git-tracked directory so any past arrangement is restorable in one command.
  Done when: rewinding to a date restores the unit set from that date and reports what it removed.

Next question: Does the user have linger enabled and a systemd user session on the machine that actually runs the night, and has anyone ever seen a queued unit fire end to end there?
Next question: What would make the user say "yes" to a batch faster, a shorter card or a visible simulated week, and how many queued yeses before it feels like nagging?
