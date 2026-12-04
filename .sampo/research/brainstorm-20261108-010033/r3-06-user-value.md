# Brainstorm — lens: user value

- **Turn a hunch into a failing test** — FEATURE — value 5 — effort M — risk low — category: developer experience
  Why: assumption: users often suspect a bug ("login breaks with a + in the email") before any detector does. The pack covers reproducing open issues, but not a hunch typed in one sentence.
  Done when: `sampo hunch "<sentence>"` on a planted-defect repo produces a test that fails on the start tree, or says "could not reproduce" with the attempts it made.

- **Export findings as SARIF and LSP diagnostics** — FEATURE — value 5 — effort M — risk low — category: devices
  Why: assumption: the user lives in an editor and GitHub, not only the terminal. Findings that appear as squiggles and code-scanning alerts reach them where they work.
  Done when: `sampo scout --sarif` output validates against the SARIF schema, and a stub LSP client receives a diagnostic at the finding's file and line.

- **Build a keyboard triage deck in the web UI** — FEATURE — value 4 — effort M — risk low — category: ui
  Why: the pack's surface is the web UI, and "remember dismissals" exists only as a backend. A deck shows one finding per card, with j/k to move, a to accept, d to dismiss and f to fix on a lane, plus a proof tab. Dismissals are stored as fingerprints.
  Done when: a test drives the deck with keystrokes only, and a dismissed finding does not return on the next scan.

- **Write every finding with a plain-words impact line** — FEATURE — value 4 — effort S — risk low — category: developer experience
  Why: assumption: ranking by detector score reads as noise to a newcomer. A line such as "can lose saved data" or "slows every request" tells them why it matters.
  Done when: every surfaced finding carries one impact sentence, and a cold read of ten findings finds none that is vague or wrong.

- **Show a portfolio page across all the user's repos** — FEATURE — value 4 — effort M — risk low — category: ui
  Why: assumption: the user has several repos, and per-repo scans leave them guessing which needs attention first. One page would rank repos by proven open findings, age and CI health.
  Done when: with three scanned repos the page lists them in order, and the top row links to its first proven finding.

- **Export a self-contained shareable report** — FEATURE — value 4 — effort S — risk low — category: devices
  Why: assumption: users need to show a teammate or a phone what was found. A single static HTML file with findings, proofs and repro commands, and no network calls, travels anywhere.
  Done when: `sampo scout --report out.html` opens offline with no external requests, and the secrets scan finds nothing in it.

- **Emit an agent-ready fix brief for any harness** — FEATURE — value 5 — effort S — risk low — category: agents
  Why: Sampo is the discipline layer for Claude Code, Codex, Gemini CLI and opencode. A finding exported as a brief (repro, done-when, files in scope) lets any of them take it up.
  Done when: `sampo scout --brief F-12` prints a brief that a headless agent run turns into a passing red-first test.

- **Run a live adversary on the user's last save** — FEATURE — value 4 — effort L — risk med — category: agents
  Why: assumption: the cheapest bug to fix is the one found seconds after it is written. After a save, a shadow lane fuzzes or mutates the changed function using `bench guard --mutate`, and it posts only proven failures.
  Done when: planting a boundary bug in an edited function yields a failing input within 60 seconds, and an unchanged file produces no output.

- **Draw a test-gap heatmap of hot untested code** — FEATURE — value 3 — effort M — risk low — category: ui
  Why: `sampo hotfn` and mutation survivors already exist but print as lists. A treemap sized by churn and coloured by surviving mutants shows where a test would pay off most.
  Done when: the web view renders a planted repo's weakest module as the largest red tile, and clicking it opens the survivors.

- **Cap pushes at one per proven finding class, with quiet hours** — FEATURE — value 3 — effort S — risk low — category: devices
  Why: assumption: the false-alarm cost question left open earlier is really a notification question. Pushes limited to proven findings, one per class per day, keep the trust.
  Done when: ten findings of one class produce one notification, and none arrive inside quiet hours.

- **Show a statusline ticker in the terminal** — FEATURE — value 3 — effort S — risk low — category: delight
  Why: a quiet "scout: 2 proven · 0 new" that changes colour only on a new proven item gives ambient awareness without a dashboard.
  Done when: the ticker updates within 5 seconds of a new proven finding and shows nothing when the repo is clean.

- **Read the overnight summary aloud** — FEATURE — value 3 — effort M — risk low — category: devices — wild
  Why: assumption: a 30-second spoken briefing on the commute ("two bugs proven, one fixed, nothing needs you") uses a local text-to-speech engine, so nothing leaves the machine.
  Done when: `sampo scout --speak` makes an audio file under 45 seconds using only local tools, and its text matches the morning card.

- **Scout the user's machine, not just repos** — FEATURE — value 4 — effort M — risk med — category: capability — wild
  Why: assumption: dotfiles, cron jobs, systemd units and shell scripts break quietly, and the same map, find and prove loop could apply to them. It would stay read-only, with fixes written to a patch file.
  Done when: a planted broken unit file and a cron line with a bad path are both found with a proof, and no file outside the scratch area changes.

- **Mine shell history for repo bugs** — FEATURE — value 4 — effort M — risk med — category: capability — wild
  Why: assumption: a command the user ran four times and that kept failing points at a broken script or a flaky target. It is opt-in, local, and records only the command shape.
  Done when: a history with a repeated failing `make` target yields one finding naming the target, and with the setting off the history file is never read.

Next question: How much of the first hour's value comes from what the user sees in the first ten minutes, and has anyone timed that on a repo the user has never opened before?
Next question: Which of these surfaces (editor, phone, web deck or report) would the user open unprompted in the first week, and what do their own past habits say?
