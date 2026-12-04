# Brainstorm — lens: user value

- **Lint every verb for commands handed to the user** — FIX — value 5 — effort S — risk low — category: simplicity
  Why: mcp.py:468-469 ends with `claude mcp add …` for the user to type, against their rule "never hand the user a command". The same pattern probably exists in other verbs and in install output.
  Done when: a zero-model scan of the strings Sampo prints fails on any imperative shell line aimed at the user, except lines marked as the one allowed yes. It flags mcp.py today and passes after the fix.

- **Check which session class can resolve each scenario** — FEATURE — value 4 — effort M — risk low — category: reliability
  Why: Kalevala sessions now run with no file-editing tools (T-3843 review commit). A tool-build scenario that only a file-editing session could solve would quietly make a tower step stall. Assumption: the permission sets are readable from the session config.
  Done when: each scenario declares its expected session class (interactive, lane builder, Kalevala step). A free arm marks any scenario whose class lacks the tools to resolve it as unreachable, with the missing permission named.

- **Mine transcripts for silent give-ups** — FEATURE — value 4 — effort M — risk low — category: developer experience
  Why: misses are detected only from three stderr strings, but #6 failures look like "I couldn't verify X" or "no browser here" with no stderr at all. Assumption: transcripts are greppable on this machine.
  Done when: the miss-classifier arm runs over saved session transcripts and labels give-up phrasings as missing capability, path error or other. It reports the count the stderr hook missed, with at least 5 gold-labelled examples.

- **Test that the calling-card shelf survives the Sampo rename and `sampo update`** — FIX — value 4 — effort S — risk med — category: reliability
  Why: the folder move (`~/.claude/foreman` to `~/.claude/sampo`) and T-3874's migrations are both pending. Cards live under `state/callcards`, and a card that vanishes after an update undoes the "outlives its project" promise.
  Done when: an exam scenario builds a card, runs the migration on a copy of the state, and `sampo which` still serves the card first.

- **Measure how long a new tool takes to reach sessions already running** — FEATURE — value 3 — effort M — risk low — category: reliability
  Why: a running session never learned a skill that landed after it started (parlor, 2026-11-07). A tool built in one lane has the same blind spot.
  Done when: a scenario builds a tool in lane A and checks that a lane B session started earlier finds it within N seconds or turns, or is told it needs a refresh.

- **Probe whether this host can sandbox a trial** — FEATURE — value 3 — effort S — risk low — category: security
  Why: the OS is a hardened kernel where user namespaces and bwrap may be disabled, so Mission 3's throwaway-folder trial could fail silently. Assumption: that hardening is what blocks sandboxing here.
  Done when: the inventory records "can sandbox: yes/no, because …", and a scenario on a no-sandbox host falls back to a plain temp folder with a stated lower assurance rather than skipping the trial.

- **Age queued grants** — FEATURE — value 4 — effort M — risk low — category: simplicity
  Why: T-0325 (libappindicator via pacman), T-0335 and T-0337 have sat blocked for weeks. A grant that waits forever is advice with extra steps.
  Done when: a grant with no yes after N days is re-asked once as a smaller bundle, or its fallback becomes the default and the need is dropped, with the reason recorded. A fake-clock scenario checks both paths.

- **Run only the affected free arms in `task prove` and ship** — PERFORMANCE — value 3 — effort S — risk low — category: developer experience
  Why: the which, guard-replay and miss-classifier arms are zero-token, so they can gate every edit to hooks.py `_capability_miss`, tool_search or mcp.py. That catches regressions before the hourly tick does.
  Done when: touching a #5 file runs its arms in under 10 seconds and fails the task on a regression, and untouched files run none.

- **Export each failing scenario as a red-first unit test** — FEATURE — value 4 — effort M — risk low — category: developer experience
  Why: the user's rule is red-first tests, and a gap-map row nobody turns into a test gets re-read forever.
  Done when: `sampo exam export-test <scenario>` writes a test under plugin/tests that fails on HEAD for exactly the scenario's reason, and `sampo task prove` reports it red on the start tree.

- **Prove the guard replay never executes** — SECURITY — value 4 — effort S — risk low — category: security
  Why: child-authored tool-grant scenarios will contain real-looking `curl | sh` and install lines. A harness bug that ran one would be a worse incident than any miss.
  Done when: the replay runs under a spawn trap, and a planted scenario that tries to exec makes the arm fail loudly with zero subprocesses started.

- **Show "tools I got myself, N; asked you, M" in the morning card** — FEATURE — value 3 — effort S — risk low — category: delight
  Why: the user's goal is that they only say yes to outward actions, so the visible number is how few they had to touch.
  Done when: the card lists the day's resolved misses with the rung each reached, and the count of asks matches the grant queue.

- **Wild: Start a wishing well** — FEATURE — value 3 — effort M — risk low — category: agents
  Why: wild. Any session or child can append one line to a well file ("wanted X, did Y by hand") at no cost. The exam's child authors read the well for scenarios, so the user's real pain seeds the exam with no token spend.
  Done when: `sampo wish "…"` appends a line, and the next exam round includes at least one scenario traced to a well line.

- **Wild: Run project famine nights** — FEATURE — value 4 — effort M — risk med — category: reliability
  Why: wild. At night, hide one real tool from PATH in a lane and run the project's own gates. The failures are that project's actual #5 gaps, and the tower files them with no human involved.
  Done when: a lane run with `rg` hidden produces a filed gap naming what failed, and the user's PATH is unchanged afterwards.

- **Wild: Run a tool on another of the user's machines when this one can't install it** — FEATURE — value 3 — effort L — risk high — category: devices
  Why: wild. Sudo, hardened-kernel limits or a missing package manager can make an install impossible here. An opt-in setting (off by default, nothing sent without it) would let one call run on a second owned machine with the tool.
  Done when: with the setting off, nothing leaves the machine, as a checked test. With it on, a stub tool call goes to a fake peer and the result comes back.

Next question: which of the 36 s21-013 scenarios could a no-op "empty" arm pass, which would show the template-authored set is too easy to rank gaps?
Next question: when a miss is resolved, what does the user do differently the next day, and does any log show it, so "value" is measured by their behaviour rather than by our scenarios?
