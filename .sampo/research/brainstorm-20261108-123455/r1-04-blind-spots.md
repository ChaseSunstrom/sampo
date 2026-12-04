# Brainstorm — lens: blind spots

Blind-spot questions, asked of the whole project now:
- Where does a value the user sets (a limit, a name, a path, a field) get dropped or misread by a stage that never tested that exact value? Hits: the $0 limit, Tokens.svelte, Noticed lines, the compose override.
- What happens to in-flight work when the machine stops unannounced, and who notices? Hits: silent reboot, JARVIS sync, safe.
- Which figures does Sampo report about itself that nothing checks from outside? Hits: frontier gap, savings claims, README versions.

- **Make zero mean zero in every budget check** — FIX — value 5 — effort S — risk low — category: budget gates
  Why: the night's spend stop (`night_usd >= limit`) fires on the first job at a $0 limit, so the bench never runs. Assumption: the other caps use the same test and fail the same way at zero.
  Done when: with a $0 limit the night runs no paid jobs and logs "limit 0: no paid work", and a table test covers 0, unset and a tiny positive limit for every cap.

- **Trace a sentinel value through every stage that reads a setting** — FEATURE — value 4 — effort M — risk low — category: silent drops
  Why: Noticed lines, the compose override and the $0 limit each died at a stage that read only the shape it expected. Assumption: more such drops exist unseen.
  Done when: a fixture plants a unique token in a config value, a steer, a Noticed line and an override file, and the check fails if any token is missing from the stage that should emit it.

- **Lint every guard rule against the repo's own file names** — FIX — value 4 — effort S — risk low — category: guard precision
  Why: the Ward reads Tokens.svelte as a credentials file, so its name pattern has no word boundary. Assumption: other UI component names hit the same rule.
  Done when: every tracked path runs through the credentials rule, each hit is listed, Tokens.svelte passes, and token.json and .env still block.

- **Fail task finish on an unknown builder label instead of dropping it** — FIX — value 4 — effort S — risk low — category: report plumbing
  Why: `close_fields(tail=True)` ignores the Noticed: line the builder brief requires, so CHANGELOG, LESSON and NUMBERS never reach the close record.
  Done when: a report with a misspelled label makes `fm task finish` exit non-zero and name the line, and a correct report lands its lesson in the close record.

- **Prove infra against the files compose actually merges** — FIX — value 3 — effort S — risk low — category: infra proof
  Why: `prove --infra` judges docker-compose.gpu.yml alone and fails "neither an image nor a build". Assumption: any override file fails the same way.
  Done when: base plus override passes, and an override alone reports "partial file, checked with base" instead of failing.

- **Drill a reboot in the middle of a lane every week** — FEATURE — value 4 — effort M — risk low — category: recovery drills
  Why: `sampo safe` and `sampo recover` were added after an unannounced restart, and nothing rehearses them. Assumption: recover misses at least one state kind a drill would catch.
  Done when: a scratch box is killed during a lane, a land and a session, and `sampo recover` lists all three with one resume line each and the resumed lane passes its gate.

- **Compare the remote box's plugin tree hash with local after every sync** — FEATURE — value 4 — effort M — risk medium — category: cross-machine state
  Why: the JARVIS box must carry unpushed local commits and reload its plugins. A sync that reports success while the remote runs old code would go unseen.
  Done when: after a sync the remote reports the same tree hash as local, and a mismatch fails the sync and prints the unpushed commits.

- **Score each missed ask by whether an automatic check now covers it** — FEATURE — value 4 — effort M — risk low — category: ask accounting
  Why: the missed-asks list records root causes, but nothing records whether a test guards each one. Assumption: many entries have no test.
  Done when: each missed ask links the test that guards it, and the scorecard shows how many asks have none.

- **Put the frontier gap on the nightly scoreboard with a regression line** — FEATURE — value 4 — effort M — risk low — category: model parity
  Why: the frontier-gap ask needs each local profile's distance from Claude on the same held-out exams, tracked night over night. Nothing yet shows whether an uplift change closed the gap.
  Done when: the nightly run writes one row per profile, and the Board shows each row's change from the previous night.

- **Re-run every measured claim in the README from a script** — FEATURE — value 3 — effort M — risk medium — category: honest metrics
  Why: Sampo reports its own savings, token counts and "tested on" versions, and nothing outside the project checks them. Assumption: at least one published figure has drifted.
  Done when: a script re-measures each README claim, and any drift beyond its stated tolerance fails the docs gate.

- **Wild: Have a tool-less stranger answer "what should we have asked?" before each missed-ask fix is accepted** — FEATURE — value 3 — effort M — risk low — category: blind-spot review
  Why: wild. The root cause in the ledger is written by the system that missed the ask. An independent cold reader tests whether the named question would have caught it.
  Done when: each root cause carries a cold answer, and a fix whose cold answer disagrees with its recorded question is reopened.

- **Wild: Replay the last 30 days of user asks as a blind exam** — FEATURE — value 4 — effort L — risk medium — category: held-out replay
  Why: wild. The user's own asks are the only real answer key, and the current build's catch rate on them is unknown.
  Done when: the exam scores how many replayed asks the current build flags before the user does, and the figure appears on the scorecard.

- **Wild: Keep a tombstone of every setting the code no longer reads** — FIX — value 2 — effort S — risk low — category: dead config
  Why: wild. Settings that stop being read fail silently, which is the same class as the $0 limit and the Noticed lines.
  Done when: a setting removed from the code but still present in a user file produces a named warning at load, and the test fails if one is ignored without a warning.

Next question: Which user-settable values have no test that uses a boundary input (zero, empty, a name containing a secret-like substring, a file beside a sibling file)?
Next question: What would the user notice first if the morning card lied, and is any check run on that path before the card is written?
