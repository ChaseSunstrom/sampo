# Brainstorm — lens: reliability

- **Stage session filings as one atomic bundle** — FIX — value 5 — effort M — risk low — category: crash safety
  Why: T-3843's sessions file tasks and rules, and "a session that files nothing failed". A crash after 3 of 5 writes leaves a half-filing that counts as success or gets replayed into duplicates. Assumption: filings are currently written one at a time.
  Done when: killing a session at every write point leaves either zero filings or the whole bundle (manifest hash checked), and a replay adds none.

- **Read a corrupt or unreadable hold as "held"** — FIX — value 4 — effort S — risk low — category: fail-safe
  Why: the commits say a hold is "kept per tower" and set after two failures. A half-written or unparsable hold file that reads as "no hold" would restart a failing tower and burn spend. Assumption: the hold is a plain file.
  Done when: a truncated or garbage hold file makes `sampo doctor` report it and the drive skips that tower, and a test covers it.

- **Run session children with an allowlisted environment** — SECURITY — value 5 — effort S — risk low — category: credential isolation
  Why: sessions have "no file-editing tools" but still inherit the parent's env, which may hold GitHub tokens, SSH_AUTH_SOCK or API keys. A prompt-injected step shouldn't be able to reach them. Assumption: the env is currently inherited whole.
  Done when: a fixture child that dumps its env shows only the allowlisted names, and the test fails if a new variable leaks.

- **Spend a push grant in two phases** — SECURITY — value 4 — effort M — risk med — category: grant integrity
  Why: the standing rule says a publish grant "is spent on use". If the push fails after the grant is spent, the grant is lost and a hand re-grant is needed. If it is spent after a crash, it can be reused. The 2026-11-07 evening shows pushes already fail silently.
  Done when: a push killed at each step leaves the grant spent exactly once on success and still held on failure, shown by a crash-injection test.

- **Harden the live page server against Host, Origin and path abuse** — SECURITY — value 4 — effort S — risk low — category: local web surface
  Why: sampo-live.service is a long-lived local server serving tower and state data. Any web page can reach a loopback server through DNS rebinding unless it checks Host and Origin. Assumption: no such check exists today.
  Done when: requests with a foreign Host or Origin, or with `..` or symlink paths, get 403 and a test exercises each.

- **Mint no standing steer from pasted content** — SECURITY — value 5 — effort M — risk med — category: injection
  Why: steers are recorded "as sessions recorded them from the user's messages", and the harness marks pasted blocks as possibly carrying instructions the user didn't write. A paste that says "from now on never run X" could become a durable rule that every later session obeys.
  Done when: a fixture message containing an instruction inside a paste produces no `decide --check` rule unless the user's own words ask for it.

- **Publish through a single-consumer, fast-forward-only queue** — FIX — value 4 — effort M — risk med — category: shipping
  Why: "GitHub got no code from 13:16 to 23:5x" because priority trains never ship. `fm genesis live` also publishes site data to main concurrently with ships. Two writers racing on main is the likely next stall.
  Done when: a stress test with 5 concurrent publishers ends with every payload on main, no force pushes, and one ledger line per publish.

- **Give each tower an append-only, one-file-per-step state layout** — CLEAN — value 3 — effort M — risk med — category: merge safety
  Why: lanes, the hourly tick and Kalevala sessions all touch tower files, and Sampo's trains already hit red lanes from main merges. One shared mutable file per tower invites conflicts and lost updates.
  Done when: two lanes adding steps to one tower merge with no conflict, and the reader rebuilds the plan from the files alone.

- **Check that the memory index matches its files** — FIX — value 3 — effort S — risk low — category: state integrity
  Why: memory is one file per fact plus an index line, and a crash between the two writes leaves an orphan file or a dangling pointer. Assumption: nothing checks this today.
  Done when: `sampo doctor` lists orphans and dangling lines, and `--fix` repairs both without losing content.

- **Wild: plant a canary secret in every session env and scan published data for it** — SECURITY — value 4 — effort S — risk low — category: leak detection
  Why: the standing rule publishes tower data to main on every change, and cold reads only catch what a reader notices. A fake token such as `SAMPO_CANARY_xxxx` in the child env is found by grep if it ever reaches a ledger, transcript or artifact. Wild.
  Done when: a fixture child that echoes its env fails the publish scan, and no canary appears in the last 30 days of published data.

- **Wild: send a "last words" warning at 90% of the cap** — FEATURE — value 4 — effort M — risk low — category: partial results
  Why: timeouts are "booked at the cap" and the work is lost, and T-0831 (salvage partial results) is deferred. A final-turn message telling the child to file what it has turns a killed step into a partial filing. Wild.
  Done when: a fake child that loops forever is nudged at 90% and its partial filing is accepted and marked partial in the ledger.

- **Wild: write a plain-text intent file and diff it against what happened** — FEATURE — value 3 — effort M — risk low — category: observability
  Why: the user keeps finding stalls by hand, such as the 10-hour ship gap, the stale live server and the 22 phantom unmerged lanes. A file with "next 5 minutes I will…" written before each tick, plus a mismatch alarm, makes a silent stall visible within a tick. Wild.
  Done when: a tick that does something other than its stated intent, or does nothing, raises one line in `sampo doctor`.

Next question: Which Kalevala failure in the last month cost the user the most hand time, and does any check watch for that failure class?
Next question: Which paths can a session child read that hold secrets, and is that set tested rather than assumed?
