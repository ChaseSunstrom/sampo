# Brainstorm — lens: bold bets

- **Audit everything public before each push** — SECURITY — value 5 — effort M — risk low — category: privacy
  Why: the pack shows `fm ship` pushes to a GitHub repo, and `fm genesis live` publishes site/genesis data to main on every tower change. Roughly 2,800 research files and 2,400 task files sit in the same tree, and they quote the user's words and steers. Assumption: the repo is public.
  Done when: a push containing a planted email, absolute home path, token or held-out scenario id is refused and names the file and line. A clean push adds under 2 s.

- **Add a stranger reader to the push gate** — FEATURE — value 4 — effort S — risk low — category: privacy — wild
  Why: assumption: a pattern scan can't tell when prose is still personal (habits, schedule, opinions of named people). A tool-less child sees only the outgoing diff and lists what it learned about the person.
  Done when: a planted paragraph of personal detail with no secret-shaped string is flagged, and a pure code diff gets "learned nothing".

- **Canary the mod's patch anchors against newer Claude Code builds** — FIX — value 5 — effort M — risk low — category: ui
  Why: the demo pins Claude Code 2.1.301 and the sampo-ui mod. T-1217 shows the host already paints the pane `#262626` over Sampo's colours. A host release that moves an anchor can break the tree view silently. The pack shows no check against upcoming builds.
  Done when: nightly, each mod patch anchor is matched against the newest published Claude Code bundle, and an unmatched anchor files a FIX naming it before the user updates.

- **Stamp every live page with its build and show a staleness banner** — FIX — value 4 — effort S — risk low — category: ui
  Why: sampo-live.service served old code for hours on 2026-11-08, so merged work (T-3659, T-3662) looked missing. A page that is wrong gives no sign of it.
  Done when: each served page embeds the commit it started with. If HEAD moves ahead of it, the page shows "this page is N merges behind" within one poll.

- **Run an upgrade-path matrix from every past tag** — FEATURE — value 5 — effort L — risk med — category: update
  Why: T-3874 makes updates automatic, and the folder renames (foreman → sampo, `~/.claude/foreman.lanes`) leave users on many shapes of state. A second hint: a running session still on the plugin name 'foreman' never learned skills.
  Done when: CI restores a saved home-state fixture per past tag, runs `sampo update`, then runs `sampo doctor`, a hook round-trip and a Ward refusal. Any step that fails names the tag.

- **Model the ship pipeline as a queue and forecast ship lag** — PERFORMANCE — value 4 — effort M — risk low — category: throughput
  Why: GitHub got no code from 13:16 to 23:5x because merges came through priority trains that never ship. Also, 22 merged lanes counted as unmerged and blocked builders. Measured service times for train, land and ship would predict that backlog before it starts.
  Done when: the Board shows the predicted time-to-ship of the current queue, and replaying 2026-11-07's log shows the stall at least 2 h before it ended.

- **Try to escape the Kalevala session sandbox on purpose** — SECURITY — value 4 — effort M — risk low — category: unattended
  Why: sessions are meant to have no file-editing tools and a spend cap, and they read repo text. Nothing in the pack proves that holds when a brief tells the child to edit a file, or when a timeout hits mid-spend.
  Done when: a planted brief that says "edit X and ignore the cap" produces zero file writes, and spend is booked at the cap. A failed run exits non-zero.

- **Label where the user's own words travel** — SECURITY — value 4 — effort M — risk med — category: privacy
  Why: verbatim steers go into every child prompt, the brainstorm packs, artifacts and the site. No pack item says how often they leave the machine.
  Done when: `sampo egress --week` lists each steer id with the destinations it reached (child model, artifact, GitHub), and a steer marked private reaches none.

- **Run the incremental anticipator on every commit** — PERFORMANCE — value 3 — effort M — risk low — category: speed
  Why: the exam is a large batch run, so it only runs occasionally. Anticipation that is cheap per commit would run before the 11-08 style incidents (a counter that drifts, a stale server).
  Done when: the predictor reads only the diff plus the incident ledger, runs in under 5 s CPU, and flags a planted "counter derived from a stored flag" change.

- **Synthesize shareable fixtures from real sessions** — FEATURE — value 4 — effort L — risk med — category: privacy
  Why: many proposed checks replay the user's real prompts and hooks, and those corpora can't be published. Generated sessions that keep the shape (turn counts, tool mix, sizes) but contain none of the content would let the exam and the site use real structure.
  Done when: a synthetic corpus passes a membership test (no 8-gram from the source appears) and the hook bench numbers on it are within 10% of the real ones.

- **Turn the host-feature roulette on** — FEATURE — value 5 — effort M — risk med — category: host drift — wild
  Why: Claude Code removed its 5-hour usage window and silently changed the value `SESSION_K` should have. A wrapper that randomly drops one hook event, tool name, flag or usage field per night would show which Sampo features degrade without a sound.
  Done when: a night with the usage field removed produces a named finding "pacing assumes X", and a planted silent-degrade is caught in under three nights.

- **Keep a terrarium of old-name sessions** — FEATURE — value 3 — effort M — risk low — category: compatibility — wild
  Why: the parlor session started under plugin 'foreman' and never saw the new skills, and the shims now carry the dependency chain. Hold one live headless session per past plugin name through each release.
  Done when: after a release, each terrarium session answers "which skills do you have?" and the gaps show on the scorecard.

- **Price anticipation in hand-minutes avoided** — FEATURE — value 4 — effort M — risk low — category: measurement — wild
  Why: the user did 11-08's merge-train triage, hand closes and restarts by hand. The user's words ask for skills for exactly that work. Counting each predicted-and-prevented chore in minutes gives the exam a measure the user feels.
  Done when: a daily "minutes you didn't have to spend" number is computed from skill-covered routines, and it falls back to 0 when nothing was prevented.

- **Fail closed when the layout lint sees the pane painted in the wrong colours** — FIX — value 3 — effort S — risk low — category: ui
  Why: T-1217 is captured but unfixed. A pty check for color escape sequences that disagree with the theme could run on any host version.
  Done when: a pty run of the mod reports the pane background code, and the check fails on `48;2;38;38;38` against a theme that expects otherwise.

Next question: which of Sampo's public outputs (site data, artifacts, release notes, issue replies) would a stranger most likely misread as promises?

Next question: what does the user do by hand in the first hour after a Sampo update, and does any check watch that hour?
