# Brainstorm — lens: blind spots

- **Roll back an update that fails its first session** — FEATURE — value 5 — effort M — risk med — category: update lifecycle
  Why: T-3874 asks for on-demand and automatic updates plus migrations, but nothing in the pack covers a bad update. Earlier ideas undo individual applies and edits; none keeps a last-known-good release.
  Done when: a fixture update that breaks `sampo doctor` or the guard canary at the next SessionStart restores the prior release and its migrated state, and prints one line saying so.

- **Hold automatic updates behind a cooldown ring** — SECURITY — value 4 — effort S — risk low — category: update trust
  Why: assumption: auto-update on by default means the user's machine pulls the tip of origin. A bad or hijacked commit would reach every install at once. Existing ideas sign guard files but don't stage when the update lands.
  Done when: with the cooldown set to 3 days, a release 1 day old is skipped with its reason shown, and a security-flagged release bypasses the wait.

- **List every outbound connection Sampo makes in `sampo egress`** — SECURITY — value 4 — effort M — risk low — category: privacy
  Why: T-3874 adds a network fetch to SessionStart, and models, GitHub pushes and ships already reach out. The pack has no single place that says what leaves the box or when, and privacy is listed as thin.
  Done when: a session that updates, ships and calls a model leaves one line per destination, and a gate fails if a code path opens a socket the ledger doesn't know.

- **Scrub drafted skills of secrets and personal paths** — SECURITY — value 5 — effort M — risk med — category: privacy
  Why: T-3859 drafts skills from repeated commands in transcripts, which contain tokens, hostnames and the home path. A drafted skill is written to a shared library file, and can end up in a published repo.
  Done when: a planted fixture transcript with a token and an email yields a draft containing neither, and the scrub rate is shown.

- **Quarantine drafted skills until they pass provenance and policy lint** — SECURITY — value 5 — effort M — risk med — category: skill trust
  Why: assumption: a hook loads skills as instructions. A skill distilled from a session that read hostile tool output becomes a persistent injection that outlives the session. Skill steps are also not checked against Ward rules or steers.
  Done when: a draft containing `git push --force` or text copied from a tool result stays unloaded until the user promotes it, and the lint names the rule it broke.

- **Resolve every command named in a skill against the live CLI** — FIX — value 4 — effort S — risk low — category: skill rot
  Why: the rename is in progress (foreman to sampo, folders, plugin ids), and skills, playbooks and calling cards are growing in the same weeks. A stale verb name fails silently when the model follows it.
  Done when: a skill that cites a removed verb or flag fails `sampo check`, and the report names the file, line and nearest live verb.

- **Wild: promote a skill only after a cold follower reproduces the hand work** — FEATURE — value 4 — effort L — risk med — category: skill trust
  Why: wild. T-3859 can draft a skill that sounds right but doesn't reproduce the routine. A different-model child in a throwaway lane follows only the skill text against the original starting state.
  Done when: a draft whose cold run reaches a different end state is rejected with the diff, and one that matches is promoted.

- **Measure whether each model follows an offered skill** — FEATURE — value 4 — effort M — risk low — category: skill measurement
  Why: T-3858 asks that skill use be measured and routed "for every model". Routing shows a skill was offered, not that Haiku or a local model followed it.
  Done when: `sampo scorecard` shows offered, opened and followed rates per skill and model from transcripts, with zero model calls.

- **Plant repeated procedures in a synthetic history and score the drafter's recall** — FEATURE — value 4 — effort M — risk low — category: exam
  Why: T-3859 grows `sampo repeats` from repeated commands to repeated procedures. No fixture exists to say whether it finds hand closes, train triage or README visuals when they are interleaved with noise.
  Done when: a fixture history with 5 planted procedures and 20 noise sequences yields at least 4 drafts and at most 1 false one.

- **Update fixture homes built from every past release** — FEATURE — value 4 — effort M — risk low — category: migration test
  Why: T-3874 promises to run every migration, including the Foreman-to-Sampo move. No test starts from a real older layout, such as `~/.claude/foreman.lanes` or a plugin id still named `foreman`.
  Done when: CI builds a home for each past tag, runs `sampo update` to HEAD, and `sampo doctor` is green on all of them.

- **Show a Library page on the Board** — FEATURE — value 3 — effort M — risk low — category: ui
  Why: skills, playbooks, lib cards and calling cards become one index (T-3858), but the user can only see them through the CLI. Ui is listed as thin.
  Done when: the page lists each item with last-offered, use count, followed rate and a retire button, and shows an empty state before any skill exists.

- **Add `sampo forget <topic>` with a receipt** — FEATURE — value 4 — effort M — risk med — category: privacy
  Why: assumption: skills and memories drafted from history keep facts the user wants gone, such as a client name or a leaked credential. Sampo has no verb that removes a topic from skills, memory, the lake and ledgers together.
  Done when: after forgetting a planted term, a grep of `.sampo/`, memory and drafts finds none, and a receipt lists what was removed.

- **Wild: rehearse the update in a ghost home, then swap atomically** — PERFORMANCE — value 4 — effort L — risk med — category: update lifecycle
  Why: wild. Copy the home to a temp dir, apply the update there and replay 20 recorded hook payloads. Live sessions never see a half-updated tree, and the swap is a single symlink flip.
  Done when: killing the updater at any step leaves the live tree untouched, and hooks run during the update never see mixed versions.

- **Wild: write a skill obituary with a resurrection trigger** — FEATURE — value 3 — effort S — risk low — category: skill lifecycle
  Why: wild. A retired skill records why it died, such as never offered, superseded or renamed, plus the condition that would revive it. The drafter reads the obituaries so it doesn't re-draft a dead skill.
  Done when: retiring a skill writes the note, and a draft within a set similarity of a dead skill is blocked with a link to it.

Next question: which of the user's hand-work days left no ask at all because Sampo's own tracker hid the problem, and what would show them?
Next question: what does the user do after an update that breaks a running lane, and does anything record how long they take to notice?
