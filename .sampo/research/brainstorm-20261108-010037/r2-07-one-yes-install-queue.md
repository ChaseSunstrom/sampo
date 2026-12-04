# Brainstorm — lens: one-yes install queue

- **Install one dispatcher unit, then add triggers as table rows** — FEATURE — value 5 — effort M — risk med — category: simplicity
  Why: the pack's `--print-timer` only prints, and a unit per trigger means a new yes and new systemd surface each time. Assumption: the "hourly tick" in the scorecard task is a natural single entry point.
  Done when: after the one-time install, adding 3 triggers creates 0 new files under `~/.config/systemd/user`, and a trigger that widens beyond its declared envelope (tier, token budget, paths) is refused and re-queued.

- **Pin unit ExecStart to an immutable snapshot behind a stable shim** — SECURITY — value 5 — effort M — risk low — category: supply chain
  Why: T-3874 makes Sampo auto-update, and a dev checkout like `foreman/build` changes under its own merges. An approved unit would then run code nobody approved. The Foreman→Sampo rename also moves paths under installed units.
  Done when: a test updates and renames the checkout and the installed unit still runs the approved hash. A change to anything the unit executes produces a new queue entry.

- **Rehearse each queued unit under systemd's bare environment before asking** — FIX — value 4 — effort S — risk low — category: install correctness
  Why: assumption: units start with a minimal PATH/HOME, so a hand-tested command that works in a session fails silently at 03:00.
  Done when: the yes card shows `env -i` dry-run output for each unit. A planted fixture that needs `$PATH` from the user's shell is flagged before approval.

- **Gate unit files on `systemd-analyze verify` and a security-score ceiling** — SECURITY — value 4 — effort S — risk low — category: hardening
  Why: assumption: generated units have no hardening by default.
  Done when: every generated unit carries NoNewPrivileges, ProtectSystem and a ReadWritePaths limited to the project and state dirs. A hand-edited unit scoring over the ceiling is not offered for yes.

- **Offer the yes as a plain, readable apply script** — FEATURE — value 4 — effort S — risk low — category: auditability
  Why: "do less" approach. The user's yes is running `sampo-apply-<date>.sh`, a `set -e` script with echoed steps and a matching undo script, so the agent never holds install privilege.
  Done when: the script installs and then fully undoes a fixture trigger on a scratch `$HOME`, and the agent has no code path that applies without it.

- **Make apply transactional and crash-tested** — FIX — value 4 — effort M — risk low — category: reliability
  Why: a half-installed timer with no service, or the reverse, is the usual failure of unattended installs. The exam should prove atomicity, not assume it.
  Done when: killing the apply with SIGKILL at each of N step boundaries leaves either the old state or the full new state, and a rerun converges.

- **Start with a tonight-only yes using transient units** — FEATURE — value 4 — effort M — risk low — category: trust ramp
  Why: assumption: the first yes is the hardest, and a permanent install is a big ask for an untested trigger. A `systemd-run --user` unit that dies at 07:00 leaves nothing on disk.
  Done when: a one-night arm produces a morning card with its fired events and leaves no unit files. A "keep it" step promotes it only after the user confirms N clean nights.

- **Remember declines with their reason and don't re-queue them** — FEATURE — value 4 — effort S — risk low — category: queue hygiene
  Why: earlier asks included retrying only on a new model. Without a decline ledger, a daily re-proposal trains the user to stop reading the queue.
  Done when: a declined entry with the same manifest hash is not offered again until its stated condition changes, and `sampo queue declined` lists reasons.

- **Lint calendars and stagger fire times with a next-five-fires preview** — PERFORMANCE — value 3 — effort S — risk low — category: scheduling
  Why: assumption: several projects each pick a round hour, and `fm run` all-projects then contends for the GPU and CPU.
  Done when: the card shows the next five elapse times from `systemd-analyze calendar` and flags any collision with another timer or the user's active hours. Triggers get a deterministic jitter.

- **Render one queue entry per target through init adapters** — FEATURE — value 3 — effort M — risk med — category: portability
  Why: assumption: the user also has non-systemd surfaces (WSL, a Mac, a laptop without linger). Today the install is hard-wired to one scheduler.
  Done when: one abstract trigger renders to systemd, cron and launchd, and a fixture asserts each adapter's undo removes exactly what it added.

- **Show the queue at session start or close, never mid-task, with an interruption budget** — FEATURE — value 3 — effort S — risk low — category: delight
  Why: pack questions ask what a false alarm costs this user. One short card at a seam, capped at once a day, respects that.
  Done when: with 5 pending entries, nothing prints mid-task and a single ranked card shows at the next session boundary.

- **wild — Show the cost of waiting on each pending entry** — FEATURE — value 4 — effort S — risk low — category: motivation
  Why: the ledger knows what each trigger would have fired on. The card reads "would have started 6 tasks this week, 2 of them accepted-type".
  Done when: each queue entry shows a missed-fire count computed from the last 14 days of the ledger, labelled unproven if there are fewer than 3 events.

- **wild — Run a dress rehearsal on a throwaway twin before the yes** — FEATURE — value 4 — effort L — risk med — category: proof
  Why: the exam can only fake clocks. A `systemd-nspawn` or scratch-`$HOME` twin running the real units for a simulated night gives a real fired-and-finished record. Whatever it can't cover is labelled unproven.
  Done when: the yes card attaches the twin's morning report, and a unit that never fires in the twin is blocked.

- **wild — Add `sampo machine rewind <date>` over a git-tracked unattended state** — FEATURE — value 3 — effort M — risk med — category: reversibility
  Why: every apply is committed to a local state repo, so "what ran while I slept on the 1st" and its full undo are one command.
  Done when: after three applies, rewinding to the first restores the exact unit set and table, verified by hash.

- **Sweep orphaned units whose project is gone** — CLEAN — value 2 — effort S — risk low — category: hygiene
  Why: assumption: lanes and projects are deleted often, and units keep firing on missing paths.
  Done when: a unit whose project path is missing is queued for removal, with its undo, at the next yes.

Next question: What does the user have to type for a first-time yes on a machine with no linger, no systemd user session, or a hardened kernel that blocks user units, and has anyone run that install path end to end?
Next question: How should a yes be authenticated so that an agent can't forge it through a pipe or a file write, and which part of that is provable in the exam rather than asserted?
