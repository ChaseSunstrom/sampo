# Brainstorm — lens: blind spots

Blind-spot question, put to the whole project now: for each ask the user had to make, which automatic check should have fired first, and is that check wired to a path a session actually runs?

- **Tell the Board how stale each scheduled job is** — FEATURE — value 4 — effort S — risk low — category: observability
  Why: The night's local bench hadn't run since 2026-11-06 and nothing announced it (T-3929). Absence reports exist, but no per-job age appears where the user looks.
  Done when: a job with no success in twice its declared cadence shows its age in days on the Board and in `sampo doctor`.

- **Refuse stop-rule settings that block the first queued job** — FIX — value 4 — effort S — risk low — category: reliability
  Why: A $0 limit fired the spend stop on the first job (T-3929). The rule is checked at run time, not at config time.
  Done when: `sampo config check` fails for any setting that stops the night before its first job, and the message names the job and the setting.

- **Score every frontier-gap row on the same item ids** — FEATURE — value 4 — effort M — risk low — category: measurement
  Why: T-3930 asks for identical held-out exams, but nothing stops a profile from being scored on a different subset.
  Done when: a row missing any id from the shared set is refused, and the refusal names the missing id.

- **Require a missed-ask root cause to cite the commit that adds its check** — FEATURE — value 3 — effort S — risk low — category: process
  Why: T-3931 asks for a root cause and a fix, but a closed row can point at a fix that doesn't exist.
  Done when: a missed-ask row closes only with a commit hash and a test that fails on the old behaviour.

- **Expire conductor messages to closed sessions** — FIX — value 3 — effort S — risk low — category: messaging
  Why: `conductor send` (T-3932) has no expiry or receipt, so a message to a closed session can sit unseen.
  Done when: a send to a closed session reports "expired, not delivered" within one tick and appears in the outbox.

- **Turn a detected repeated script into a deletion patch** — FEATURE — value 4 — effort M — risk medium — category: toil
  Why: T-3935 detects workaround scripts and stops at reporting them.
  Done when: `sampo repeats --patch` on a detected script produces a diff that removes it, calls the existing verb, and passes the script's own behaviour test.

- **Diff README figures on every release** — CLEAN — value 3 — effort S — risk low — category: docs
  Why: T-3956 found stale titles and versions. Numbers drift the same way and nothing checks them.
  Done when: a release fails if a README figure changed without a changelog line naming it.

- **Print a recovery receipt of resumed, skipped and refused items** — FEATURE — value 4 — effort S — risk low — category: recovery
  Why: Silent reboot recovery brings work back and never says what it declined.
  Done when: `sampo recover` prints one line per item marked resumed, skipped or refused, with the reason, and a test covers each state.

- **Have a subagent write a handoff note before its context fills** — FEATURE — value 3 — effort M — risk medium — category: agents
  Why: Continuing subagents through SendMessage (the JARVIS ask) loses state when a context fills.
  Done when: at 70% context a subagent writes a note file, and a fresh subagent resumes from it in one read, shown by a fixture.

- **Wild: Drill a missing check by withholding it for one day** — wild — value 4 — effort S — risk low — category: blind spots
  Why: Each blind spot in this pack went unnoticed until the user hit it, so checks are never tested for absence.
  Done when: withholding one automatic check for a day produces a missed-ask row within 24 hours, or the check is flagged as not earning its place.

- **Wild: Zero every stop rule in a scratch night and read its first line** — wild — value 3 — effort S — risk low — category: reliability
  Why: T-3929 shows the stop rules were never run at their extremes.
  Done when: the scratch night's first printed line names the rule that fired and the job it blocked.

- **Wild: Sort the user's typed asks into the classes the tower already has** — wild — value 3 — effort M — risk low — category: blind spots
  Why: A tool-less child can sort the pack's asks into classes without seeing the tower's own map, so mismatches show where the map is blind.
  Done when: every ask lands in a class, and each mismatch with the tower's own map is filed as a gap.

Next question: Which of the three existing "wild" blind-spot checks (withheld check, zeroed stop rules, typed-ask sorting) would catch the T-3929 failure earliest, and how many nights of silence would each allow?

Next question: Does any automatic check today run on the JARVIS box as well as this machine, and if not, which missed-ask class is the remote one blind to?
