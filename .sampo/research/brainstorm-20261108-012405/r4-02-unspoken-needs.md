# Brainstorm — lens: unspoken needs

- **Give every steer a headline when it is stored** — FIX — value 4 — effort S — risk low — category: memory
  Why: the standing-rules digest in this pack is cut mid-sentence (the report lists every category Foreman ad…, and "Cold-read rule" cuts off before its FAIL clause). Many rules carry their key clause past the cut.
  Done when: for every stored steer, the first 100 characters are a complete sentence stating the rule, and a test cutting the digest at 120 characters per steer loses no rule.

- **Stamp every context pack with what was cut and how stale it is** — FIX — value 4 — effort S — risk low — category: brainstorm input
  Why: the Request section ends at "(" mid-sentence, the map says "as of an older HEAD", and children cannot tell a cut from a complete section.
  Done when: the pack builder never ends a section mid-sentence. It also prints "cut: N chars; user's words kept first" and "map HEAD vs current HEAD", checked by a test on an oversize pack.

- **Scope the do-not-repeat list to this tower** — FEATURE — value 4 — effort M — risk med — category: brainstorm input
  Why: "Ideas so far" runs to well over a thousand items spanning triggers, scout, lean and local models. Most are irrelevant to Goal to finish, so the pack spends tokens on them. The assumption is that a one-line cluster label per foreign idea still catches repeats.
  Done when: a goal-to-finish pack lists only its own tower's ideas in full and others as cluster labels with counts. A planted repeat of a foreign idea is still flagged.

- **Let a new tower inherit the root tower's artifacts as provisional** — FEATURE — value 4 — effort M — risk low — category: tower bootstrap
  Why: gen-1's Seed says this tower "has no gap map, coverage, not-yet or exam line of its own yet", so it reads the root tower's. Without inheritance it starts blind.
  Done when: creating a tower copies the root's relevant rows, tagged "provisional-from-root". The tower's cold read passes, and each row is replaced or confirmed by the tower's first sweep.

- **Show a dropped task's reason and measured number when a similar one is filed** — FEATURE — value 4 — effort M — risk low — category: task intake
  Why: of the drops in this pack, three are premise refuted, already covered, or measured-not-built (interpreter start-up is 4.5% of test CPU). The same performance ideas keep returning in the brainstorm piles.
  Done when: filing a task whose area matches a dropped one prints the drop reason and its figure. A test re-files the fork-server idea and gets the 4.5% line.

- **Make the public launch a tower whose finish is a stranger's 15-minute run** — FEATURE — value 5 — effort L — risk med — category: release
  Why: the asks cluster around a first public impression: README visuals, `sampo update`, install.sh cleanup, the folder rename, GitHub publishing. Nothing joins them into one finish line. Assumption: a public launch is where the user is heading.
  Done when: one checklist (fresh clone, install, `sampo doctor`, demo, update, uninstall) is executed on a clean account by a tool-less-narrated cold child. It must pass twice in a row, and each failure files a task.

- **Check every README anchor, image and link against what exists** — FIX — value 3 — effort S — risk low — category: docs
  Why: the README header links `#the-Ward`, but GitHub heading anchors are lowercase. Images reference `design/sampo/logo/…` after a rename and a new visuals pass.
  Done when: a test slugifies the headings and resolves every anchor, relative image and link in README and MASTER, and fails on `#the-Ward`.

- **Track what share of merges changed something a user can see** — FEATURE — value 4 — effort M — risk med — category: scorecard
  Why: tower, process and exam work dominates the commit log, while the user's own asks are about visible things (update, README, skills). Nothing measures process work against product work.
  Done when: `sampo scorecard` prints the share of last-week merges labelled user-visible by a cold reader of the diff, with a floor. Falling below it for two ticks files a task, as the existing scorecard rule does.

- **Run install and doctor on several distros and macOS in CI** — FEATURE — value 3 — effort M — risk low — category: release
  Why: T-0325 is blocked on an Arch-only package. The only CI shown is `test.yml`, and the user's box is Arch hardened. Assumption: CI covers one OS.
  Done when: the CI matrix runs install.sh, `sampo doctor` and the demo on Ubuntu, Fedora and macOS. A deliberately missing dependency turns it red with a distro-specific fix line.

- **Translate internal ids into plain release notes** — FEATURE — value 3 — effort S — risk low — category: public surface
  Why: GitHub-visible merges read "Merge T-3273: Moon C-001202 (partial)…", which is meaningless to a newcomer.
  Done when: generated release notes for a window of merges contain no bare T-/C- ids without a plain sentence, and a test fails on one.

- **Wild: let the user declare a calm day** — FEATURE — value 3 — effort M — risk low — category: stability
  Why: this pack records a session running stale skills and a server running old code after merges. One freeze keeps the instrument still on days the user is working.
  Done when: `sampo calm until 18:00` queues plugin-path merges and update checks, and tower sessions keep working on other paths. At the deadline the queue lands in order and the receipt lists what waited.

- **Wild: build a trophy shelf of small projects finished from one sentence** — FEATURE — value 4 — effort L — risk med — category: proof of finish
  Why: the tower mostly climbs Sampo itself, so "finishes a goal" is shown only on its own repo.
  Done when: three throwaway repos, each given one sentence, finish through Kalevala. A stranger runs each from a clean clone and the result is shown on the site.

- **Wild: publish a weekly failures ledger** — FEATURE — value 3 — effort M — risk med — category: trust
  Why: held-rate scorecards (T-0867) are deferred. Showing what Sampo could not do on its own repo is cheaper and more believable.
  Done when: a weekly generated page lists stuck, reverted and wrong-stop items from the ledgers with no private terms, behind the scan that already guards publishing.

Next question: which of the user's own recent sentences describe a visible result that no open task or tower covers?
Next question: when a pack arrives truncated, which brainstorm outputs went wrong because of it, and is that recorded anywhere?
