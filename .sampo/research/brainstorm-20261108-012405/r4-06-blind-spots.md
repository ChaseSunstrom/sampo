# Brainstorm — lens: blind spots

- **Pin a stable `current` path that update and rename never move** — FIX — value 5 — effort M — risk med — category: lifecycle
  Why: parlor's session kept the old plugin name `foreman` and never saw a new skill, and sampo-live served stale code for hours. Both are cases of a long-lived thing caching a path or name that later changed. Question a brainstorm should have asked: what identifiers does anything long-lived cache? Assumption: hosts, systemd units and settings.json store paths directly.
  Done when: after `sampo update` and a simulated rename, a running session and the live server still resolve hooks and skills through `~/.sampo/current`, with no stale path anywhere in a grep of the host configs.

- **Cut releases automatically so `sampo update` has something to fetch** — FEATURE — value 5 — effort M — risk med — category: release
  Why: T-3874 says update refuses a non-release branch, but nothing in the pack cuts releases (T-0352, publishing Desktop, is only "planned"). Question: what must exist upstream before this ask can work at all? Assumption: no release tags exist yet.
  Done when: after a clean train plus N quiet hours, a tag, a changelog and checksums are published, and `sampo update --check` on a clone reports that version.

- **Add a yank list so a bad release can't be auto-updated into** — SECURITY — value 4 — effort S — risk low — category: update
  Why: auto-update is on by default (T-3882) and rollback is already an idea, but there is no way to recall a release before machines pull it. Question: what happens when the update itself is the incident?
  Done when: marking a version yanked makes `sampo update` refuse it and print the reason, and a machine already on it is told to move off it at its next check.

- **Census the product nouns in the user's asks that no module owns** — FEATURE — value 4 — effort M — risk low — category: blind spots
  Why: update, installer, README visuals and the rename each arrived as an ask because no verb or skill owned that noun. Question: which words do users say that map to nothing in the repo?
  Done when: `sampo gaps nouns` lists nouns from the last 60 asks with zero owning verb, skill or test, and each is filed once.

- **Dogfood receipt: show which shipped skills and verbs Sampo's own repo used in 30 days** — CLEAN — value 3 — effort S — risk low — category: dogfood
  Why: Sampo's own README needed the readme-visuals treatment only after the user asked for it. Question: do we use what we ship?
  Done when: the receipt lists each skill or verb with its last use in this repo, and the unused ones appear in the scorecard.

- **Sniff hand edits to `.sampo` state and file each as a missing verb** — FEATURE — value 4 — effort M — risk low — category: toil
  Why: hand closes of merged lanes, which left 22 "unmerged" lanes, and a hand restart of the server. Question: where did a human or session touch state without a verb?
  Done when: a write to a tasks or ledger file outside a verb is recorded with a diff, and a repeat of the same shape files a task.

- **Keep a defaults ledger with a 30-day review** — CLEAN — value 3 — effort S — risk low — category: governance
  Why: the user asked for auto-update "on by default, one switch turns it off". Question: who decided each default-on behaviour, and is it still wanted?
  Done when: every default-on behaviour has a ledger row with its switch name and decision date, and `sampo doctor` flags rows older than 30 days with no review.

- **Add a per-distro installer probe that prints the exact missing-package command** — FEATURE — value 3 — effort M — risk low — category: installer
  Why: T-0325 is blocked on libappindicator-gtk3 on Arch, and T-3874 part 3 reworks install.sh. Question: what does a machine other than the author's lack?
  Done when: install.sh run in pacman, apt, dnf and brew containers ends with one copy-paste line per missing dependency.

- **Export skills per harness with a parity test** — FEATURE — value 3 — effort M — risk med — category: portability
  Why: the skill routing ask says "for every model". Question: does a skill reach Codex, Gemini and opencode, or only Claude Code?
  Done when: one skill source compiles to each harness's instruction format, and a fixture checks that each output keeps the skill's guard lines.

- **Fail the ship when a skill names a verb that no longer exists** — FIX — value 3 — effort S — risk low — category: skills
  Why: renames are in flight (mods/foreman-ui, rules/foreman.md), and a stale skill misleads a model with no error.
  Done when: a skill containing a verb or path absent from the live CLI fails `sampo check`.

- **Wild: replay the user's hand-work day overnight and show a tool-calls-saved diff** — FEATURE — value 4 — effort L — risk med — category: toil
  Why: wild. The 2026-11-08 hand work (train triage, close prep, README visuals) became T-3857 and T-3867 only after it happened. Assumption: transcripts can be mined for routines.
  Done when: the next morning's card shows each routine from yesterday with the macro that would have replaced it, and the call count saved.

- **Wild: spawn a lens from each missed-ask cluster** — FEATURE — value 3 — effort M — risk low — category: blind spots
  Why: wild. The pack lists eight misses that no lens predicted. Assumption: misses cluster into three or four classes.
  Done when: a new miss triggers a generated lens prompt, and a rerun of the old brainstorm with it would have proposed the missed ask.

- **Wild: `sampo install --as-of <date>` rebuilds an older version and state for bug repro** — FEATURE — value 2 — effort L — risk med — category: lifecycle
  Why: wild. Update bugs show up only on old state, and rollback is not a repro tool. Assumption: state schemas are versioned.
  Done when: running with a past tag in a scratch home reproduces that tag's `sampo doctor` output.

Next question: which of the user's 25 recent asks fixed a problem that only appeared after something else of Sampo's shipped, and what does that say about what should ship together?
Next question: what does a first outside user hit in their first week that the author has not hit in months?
