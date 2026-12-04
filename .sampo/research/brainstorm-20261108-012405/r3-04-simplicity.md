# Brainstorm — lens: simplicity

- **Pass every child process a ten-variable environment** — SECURITY — value 4 — effort S — risk low — category: unattended safety
  Why: assumption: Kalevala session steps and lanes inherit the user's full environment, tokens included. Prior ideas fence tools, paths and proof runs, but none narrows what a child can read.
  Done when: a test spawns a session step and a lane with `AWS_SECRET=x` set, and the child's `env` shows neither that nor anything outside the allowlist.

- **Route all subprocess calls through one `run()` wrapper** — CLEAN — value 4 — effort M — risk low — category: attack surface
  Why: assumption: subprocess calls are scattered, and the pack has separate timeout, env and git-hardening ideas that all need one place to live. A lint forbids `subprocess` and `shell=True` anywhere else.
  Done when: grep finds `subprocess` only in `run()`, and a test shows `run()` applies timeout, kill-group and env allowlist.

- **Make a single egress function the only way out** — SECURITY — value 4 — effort M — risk low — category: privacy
  Why: the user's standing rule is "nothing sent without an explicit setting". The pack has an `offline` switch and an egress manifest, but nothing makes one function the lone exit they could both hang on.
  Done when: a lint fails if any module outside `egress()` imports `urllib`, `socket` or `http`, and `offline` makes `egress()` raise.

- **List every durable grant in one `sampo grants` view** — FEATURE — value 4 — effort S — risk low — category: authorization
  Why: the steers hold a push grant, a standing core yes and a trust grant, scattered across rules and tasks. The user can't see what is currently allowed without reading steers.
  Done when: `sampo grants` prints each standing authorization with scope, expiry and times spent, and `sampo doctor` flags any grant with no expiry.

- **Add an unattended verb allowlist table** — SECURITY — value 5 — effort M — risk med — category: attack surface
  Why: Kalevala, the drive and triggers call verbs that were written for a human at a keyboard. One table of safe, reversible and forbidden verbs, with the runner refusing anything unlisted, is simpler than judging each verb separately.
  Done when: an unattended session calling an unlisted verb is refused, and a test lists every verb with a table entry.

- **Let only `sampo ship` hold push credentials** — SECURITY — value 4 — effort S — risk low — category: unattended safety
  Why: the user granted push to main only through `fm ship`, gated by the full suite. Lanes and session steps currently run in a user account that could push by other routes.
  Done when: in a session step, `git push` fails for lack of credentials, and `sampo ship` still pushes.

- **Cap Ward rules at one reviewable file with a fixture per rule** — CLEAN — value 4 — effort S — risk low — category: guard
  Why: the pack has many "ratchet the corpus" ideas but no bound on the rule table's size or fixture coverage. A rule with no fixture is deleted by the lint.
  Done when: `sampo doctor` fails on a Ward rule lacking a refusal fixture or a benign twin.

- **Measure how often bypass mode is actually needed** — FEATURE — value 3 — effort M — risk low — category: permissions
  Why: the README sells the Ward as the thing that makes bypass mode safe. The simpler route is to need bypass less, by suggesting narrow allow-rules from the commands the user always approves.
  Done when: after a week of use, `sampo doctor` prints "N approvals would be covered by M allow-rules" with the rules ready to paste.

- **Redact at the ledger's single append function** — SECURITY — value 3 — effort S — risk low — category: data hygiene
  Why: the pack proposes redacting refusals, packs, published data and transcripts one at a time. Doing it once at the shared write path covers the ones nobody remembered.
  Done when: a fake token written through any ledger API appears redacted in the file.

- **Stay stdlib-only in the plugin, enforced by test** — SECURITY — value 3 — effort S — risk low — category: supply chain
  Why: T-0791 defers supply-chain defenses as eighteen ideas. Zero third-party imports in hooks makes most of them moot (assumption: this is already near true).
  Done when: a test parses `plugin/` imports and fails on anything outside the stdlib and Sampo itself.

- **Wild: Publish a single attack-surface number that may only fall** — FEATURE — value 4 — effort M — risk med — category: scorecard
  Why: wild. Count verbs reachable unattended, writable paths, passed env vars and egress sites, then print the total in `sampo scorecard` with a ratchet. Subtraction gets a visible reward.
  Done when: the scorecard shows the number, and a commit that raises it fails the ship gate unless it carries a recorded waiver.

- **Wild: Keep the Ward short enough to read in ten minutes** — CLEAN — value 3 — effort S — risk low — category: guard
  Why: wild. A guard people can't read is a guard they can't trust. A line and word ceiling, with a cold child asked to summarise it correctly, makes auditability a tested property.
  Done when: a cold child reading only the Ward file names its refusal classes correctly, and the file stays under its ceiling.

- **Wild: Delete the riskiest unused verb each quarter** — CLEAN — value 3 — effort S — risk med — category: attack surface
  Why: wild. Rank verbs by (unattended reach × write power) ÷ uses in 90 days, file the top one as a delete task, and keep an alias stub that explains where it went.
  Done when: the quarterly job files exactly one delete task naming the verb, its use count and its reach score.

- **Wild: Issue a one-line plain-words refusal ID** — FEATURE — value 3 — effort S — risk low — category: guard
  Why: wild. Each Ward refusal ends in "Ward rule 7: deletes outside the repo. Allow once: `sampo allow 7`", so the user can see the reason and the override in one place.
  Done when: every refusal prints a rule ID and a one-key allow-once command, and the allow is logged in `sampo grants`.

Next question: Which of the guards named in the pack have never fired in real use, and which would the user be unable to tell was off?
Next question: If the user could keep only three of Sampo's unattended capabilities, which would they keep, and what does that say about which security work matters?
