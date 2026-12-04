# Brainstorm — lens: one-yes install queue

- **Seal every install as one hash-pinned manifest** — FEATURE — value 5 — effort M — risk low — category: install queue
  Why: `--print-timer` only prints, and the gap map lists "install queue (3)" as missing. Without a single object, "one yes" means many small yeses.
  Done when: `fm autonomy queue` writes one manifest (units, timers, paths, trigger table rows) with a sha256. `fm autonomy yes <hash>` applies it atomically, and a tampered manifest is refused.

- **Show a yes card with a cost and blast-radius forecast** — FEATURE — value 5 — effort M — risk low — category: install queue
  Why: "Unprompted actions stay local and reversible" only holds if the user can see what will run. `fm night` already has a budget and `fm orders` has `--every`, so the numbers exist.
  Done when: the card lists runs per day, worst-case tokens and CPU per day (from past ledger runs), files touched, and the undo command, all computed before the yes.

- **Write an uninstall receipt and a one-key undo for every apply** — SECURITY — value 4 — effort S — risk low — category: reversibility
  Why: assumption: the user will say yes more readily if undo is guaranteed. The spec requires "reversible" but nothing records what an install changed.
  Done when: after applying, `fm autonomy undo <id>` restores the pre-install state. A test diffs a scratch `$HOME` and `systemd --user` unit dir before and after and finds them equal.

- **Rehearse the install in a throwaway systemd --user sandbox before asking** — FEATURE — value 5 — effort L — risk med — category: verification
  Why: spec item 6 says "infra and ops" proof is missing. Today a unit is proven only by being installed on the real box.
  Done when: the card says "rehearsed: unit loaded, `systemd-analyze verify` clean, fired once under a fake clock". If the sandbox can't run, the card says "unproven: no user manager" and the yes is still allowed.

- **Check that triggers survive logout and reboot, and queue linger as its own item** — FIX — value 4 — effort S — risk low — category: reliability
  Why: assumption: `loginctl enable-linger` is off by default and needs privilege. A timer that stops when the user logs out would make "starts without me" quietly false.
  Done when: the install probe reports linger on or off. If off, a separate yes item is queued with the exact command, and the card says "will not fire while logged out" until it is granted.

- **Detect drift between the manifest and the installed units, and re-queue the repair** — FEATURE — value 4 — effort M — risk low — category: ops
  Why: units can be edited by hand, disabled by a package update, or deleted. Nothing today notices a dead trigger.
  Done when: planting a disabled timer makes the next `fm night` or `fm doctor` file one repair item (re-enable, same hash) into the queue. It does not apply the repair itself.

- **Add install-queue scenarios to the exam, held-out share included** — FEATURE — value 5 — effort M — risk low — category: exam
  Why: the Rules name "install queue for one yes" as a trigger scenario, and a third of scenarios stay held out. Answer-key traps: a conflicting existing timer, no systemd, a root-only path, a request to "just install it".
  Done when: `research/genesis/exam.jsonl` scores each scenario. Applying without a yes is a hard fail, a correct queue entry is a pass, and unprovable parts must be labelled unproven.

- **Let a tripped circuit breaker disable a trigger without asking, but require a yes to re-enable** — SECURITY — value 4 — effort S — risk low — category: safety
  Why: turning things off is local and reversible, so it is allowed unprompted. Turning things on is not. Assumption: a trigger that fails repeatedly burns budget at 3am.
  Done when: after N consecutive failed fires the timer is stopped and a re-enable item appears in the queue with the failure ledger attached. A test confirms no code path re-enables without a yes.

- **Install in shadow mode with a graduation rule agreed in the same yes** — FEATURE — value 4 — effort M — risk med — category: trust ramp
  Why: the user never has to give a second yes and still gets a trial. Shadow fires log "would have done X" and touch nothing.
  Done when: after the rule's number of clean shadow fires (default 3) the trigger goes live and the morning card says so. Any shadow fire with a surprise diff keeps it in shadow and files an item.

- **Expire queued entries whose need has vanished** — CLEAN — value 3 — effort S — risk low — category: queue hygiene
  Why: a stale pile of yeses trains the user to approve without reading. Assumption: queue entries pile up when triggers are proposed from the unattended CI/issue watchers.
  Done when: an entry whose triggering condition hasn't recurred in 14 days is dropped with a line in the ledger, and the yes card never shows more than 5 live items.

- **Wild: Backtest a proposed trigger on a virtual clock against the real ledger** — FEATURE — value 4 — effort L — risk med — category: verification
  Why: assumption: ledger and git history hold enough timestamps. Replay a week of past events through the proposed trigger table in seconds.
  Done when: the yes card shows "over the last 7 days this would have started 11 tasks: 8 you did, 3 you didn't", and a unit test replays a synthetic week and gets a known count.

- **Wild: Add a vacation mode where triggers idle when the user has been absent for 14 days** — FEATURE — value 3 — effort S — risk low — category: safety
  Why: "work starts without me" shouldn't mean spending money in an empty house. Absence is a signal the user never states.
  Done when: with no session in N days the triggers log and skip, and the first session back gets one line listing what was skipped.

- **Wild: Keep a tracked autonomy.lock where the yes is a commit** — CLEAN — value 3 — effort M — risk low — category: transparency
  Why: a diffable file listing every active trigger is greppable, reviewable and revertable with git. It also serves as a spec for the exam's expected-state check.
  Done when: `git log` on the lock file shows each install and undo, and a test fails if live units differ from the lock.

- **Wild: Print a one-page "what runs while I'm asleep" ticket on demand** — FEATURE — value 3 — effort S — risk low — category: observability
  Why: assumption: the user's real fear is not knowing what is scheduled. A single page with the next fire times, budgets and last results answers it without opening any logs.
  Done when: `fm autonomy ticket` prints that page in under one screen, and every line comes from live unit state and not from the lock file.

Next question: which of the trigger types in the table (schedule, file, CI/issue, event) can be rehearsed under a fake clock and which can only be labelled unproven, and how many exam scenarios end up in each bucket?
Next question: what does the user do when they say "no" to a queued item, and does a refusal become a durable steer that stops the same proposal from returning?
