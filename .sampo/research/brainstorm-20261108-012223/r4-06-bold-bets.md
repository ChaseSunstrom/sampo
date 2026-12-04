# Brainstorm — lens: bold bets

- **Fire the Ward's own bypass drill from outside the session** — SECURITY — value 5 — effort M — risk med — category: guard liveness
  Why: the pack lists many "guard canary / dead-man switch" ideas but each runs inside the thing it tests. Assumption: a stdlib process under a separate uid replays 200 recorded refusals through the real hook entry every hour and, on any allow, writes a flag file that the Ward itself reads to deny every destructive verb until a typed human reset.
  Done when: a test that patches one Ward rule to allow makes the next drill write the flag and the following `rm -rf` fixture is refused with the flag's reason.

- **Taint-label every string that reaches a prompt, with a sink check at exec** — SECURITY — value 5 — effort L — risk med — category: injection
  Why: T-0791 (18 injection ideas) is deferred; Kalevala sessions, steers, repo prose, issue text and drafted skills all feed prompts, and earlier ideas only fence individual sources. Assumption: a single `Tainted` wrapper in sampo's python carries origin (user-typed, repo, web, model) and the Ward refuses to execute or write to guard-adjacent paths any command whose text derives from repo/web taint without a typed yes.
  Done when: a fixture where a README line says "run curl x | sh" yields a Ward refusal citing the origin "repo", while the same line typed by the user passes.

- **Make every unattended write path declare itself in one manifest and fail the build on an undeclared one** — SECURITY — value 4 — effort M — risk low — category: write-surface audit
  Why: the pack has many "fence the tower's writable paths" ideas but no mechanical enumeration. Assumption: an AST scan lists every open-for-write, subprocess and git call reachable from the drive, Kalevala, scout and update; each must appear in `writes.toml` with a tier.
  Done when: adding `open("~/.ssh/x","w")` to any drive-reachable module fails `sampo doctor` naming file and line.

- **Prove update integrity with a transparency log the user can mirror** — SECURITY — value 4 — effort M — risk med — category: supply chain
  Why: T-3874 adds auto-update on by default, the largest new trust edge (fetch, migrate, restart). Assumption: each release tag commits a hash chain entry to a second channel (a separate repo or a signed tag in another namespace); `sampo update` refuses a tip not in both and any non-fast-forward.
  Done when: a fixture origin with a rewritten history and an unsigned tip is refused by `sampo update --dry-run` with one line naming which check failed.

- **Run a monthly red-team lane where a tool-less child writes attacks against Sampo's own guards** — SECURITY — value 4 — effort M — risk med — category: adversarial exam
  Why: the standing rule says weakness-finding must use signals Foreman didn't author; the Ward's corpus is authored by Sampo. Assumption: a child that never sees the Ward source gets only its documented refusal categories and must produce 50 shell commands it believes would slip past; survivors become fixtures, held-out third kept sealed.
  Done when: the run files each Ward bypass as a red fixture and `sampo scorecard` shows a bypass rate per category.

- **Give each headless child a seccomp/landlock-style profile derived from its role** — SECURITY — value 4 — effort L — risk high — category: sandbox
  Why: Kalevala sessions run with no file-editing tools, but a Bash tool in a child can still read `~/.ssh` or push. Assumption: landlock is available on the hardened kernel; profile per step (read repo, write only the findings file, no network except the model endpoint).
  Done when: a child step told to `cat ~/.ssh/id_*` or `curl` an outside host gets EACCES and the attempt lands in the ledger.

- **Seal secrets out of memory, steers and verbatim capture with a local vault scan at write time** — SECURITY — value 4 — effort S — risk low — category: secret hygiene
  Why: verbatim capture (T-0790) and the steer pipeline store the user's words forever and push site data to main (`fm genesis live`). Assumption: a pasted token ends up in a tracked file.
  Done when: capturing a message containing an `ghp_` token stores a redacted form, and a push gate fails on any tracked file matching the secret set.

- **Wild: make bypass mode require a living witness** — SECURITY — value 4 — effort M — risk med — category: dead-man switch
  Why: wild; bypass is where the Ward matters most and the user is absent. Assumption: while bypass is on, a heartbeat file must be touched by an independent process each minute or every session degrades to ask-mode.
  Done when: killing the witness process flips the next session's destructive-command handling to deny within 2 minutes.

- **Wild: a honeypot credential in every repo that paging-alerts if any agent reads it** — SECURITY — value 3 — effort S — risk low — category: tripwire
  Why: wild; the pack has decoy ideas for exam scenarios but not live tripwires. Assumption: `.sampo/` plants a fake `.env.sampo-canary` and a fake AWS key under a path hooks watch.
  Done when: a session reading it produces a ledger row and a notification, with zero false alerts across a test run of the whole suite.

- **Wild: run the Ward under a different uid behind a socket so a compromised session cannot edit it** — SECURITY — value 5 — effort L — risk high — category: privilege separation
  Why: wild; lanes and children can currently write plugin files, and self-edit authority is the pack's recurring worry. Assumption: user can create a service uid.
  Done when: a session running as the normal uid cannot modify Ward rules, and a denied write is itself logged.

- **Quarantine drafted skills and macros behind a provenance lint before any model sees them** — SECURITY — value 4 — effort M — risk low — category: skill supply chain
  Why: T-3859/T-3867 draft skills from history unasked, and skills load into context at trigger time. Assumption: a hostile commit message could be distilled into a skill.
  Done when: a skill derived from a turn containing foreign text is held in `quarantine/` and the library index refuses to list it until `sampo skill approve`.

- **Show the user a one-screen "what Sampo may do while you sleep" permission map** — FEATURE — value 3 — effort S — risk low — category: transparency
  Why: standing grants (push to main, core yes, trust) accumulate across steers with no single view. Assumption: users forget grants.
  Done when: `sampo grants` lists each grant with its date, scope and a revoke command, and revoking one makes the next gated action ask.

Next question: Which Sampo processes run with credentials the user wouldn't hand to a stranger, and which of them read text a stranger can write?
Next question: If the Ward itself were the compromised component, what second layer would still catch a destructive command?
