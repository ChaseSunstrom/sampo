# Brainstorm — lens: simplicity

- **Archive closed tasks into one pack file per month** — PERFORMANCE — value 4 — effort M — risk low — category: performance
  Why: the map counts 9243 files, and .sampo/tasks (2418) and .sampo/archive (1206) are about 40% of them. Every scan, map and search walks closed items nobody reopens.
  Done when: file count under .sampo/ falls by more than 3000 and `sampo task show T-0100` still returns the same text from a pack.

- **Retire the "Later from T-xxxx" pile into one expiring file** — CLEAN — value 4 — effort S — risk low — category: queue
  Why: the open list has about 30 deferred "Later from…" stubs (T-0788 to T-0869), each with a "later: needs evidence" clause. Each stub needs its own item only to say it is waiting.
  Done when: one `later.md` holds each stub's reason and trigger, the stubs are closed, and a stub unrefreshed for 60 days is dropped with its reason recorded.

- **Print one line per tower: done, stopped or waiting** — FEATURE — value 5 — effort S — risk low — category: goal-to-finish
  Why: gen-0 requires knowing "actually done rather than merely stopped", and the user said after T-3841 that towers "wait on a session step nothing drives". One line makes that visible.
  Done when: `sampo tower` prints exactly one line per tower with a state from the three, and a fixture tower stopped at the cap prints "stopped", never "done".

- **Stop a tower after two rounds that file nothing** — FEATURE — value 4 — effort S — risk med — category: stop rule
  Why: Kalevala already treats a session that files nothing as failed. A zero-model stop rule on filed-count needs no exam signal.
  Done when: a stub tower with two empty rounds goes to "stopped: idle", and one empty round does not stop it.

- **Keep every cap in one `limits.toml` that the code and docs both read** — CLEAN — value 3 — effort S — risk low — category: dev experience
  Why: SESSION_K moved from 2 to 4 on 2026-11-08 and its rationale had to be hand-edited in code and in the MASTER.md commit.
  Done when: changing SESSION_K in `limits.toml` alone changes the runner's behaviour and the generated MASTER.md line, and a test fails if the number is hard-coded anywhere else.

- **Give sessions one fixed tool profile named by role** — SECURITY — value 4 — effort M — risk med — category: agents
  Why: Kalevala sessions now run with no file-editing tools and a spend cap, and each of those rules is set separately. One profile per role (reader, filer, builder) is one table to audit.
  Done when: `sampo profile show filer` lists the tools and cap, and a session launched with no profile is refused.

- **Add a single `offline` switch for all outbound traffic** — SECURITY — value 4 — effort M — risk low — category: privacy
  Why: the user's standing intent keeps data local, but update checks, GitHub ship and local-model fetches are separate paths. One switch is easier to trust than three.
  Done when: with `SAMPO_OFFLINE=1`, a network-blocking test run makes zero outbound connection attempts across update, ship and the drive tick.

- **Give each alias a removal date** — CLEAN — value 3 — effort S — risk low — category: rename
  Why: the Foreman to Sampo rename keeps every old name working, and the shim plugins sit beside the new ones. Without a date the shims never go.
  Done when: each alias row carries a `remove_after` date and `sampo doctor` warns for one that is past due and unused for 30 days.

- **Make bare `sampo` print the one next action** — FEATURE — value 3 — effort S — risk low — category: dev experience
  Why: the verb surface is large (hot-function, bisect, lane, tower…), and the user keeps asking for things that already exist.
  Done when: `sampo` with no args prints a single line naming one verb and why, and that line is the same as `sampo next`.

- **Wild: write the finish line as three lines or fewer** — FEATURE — value 3 — effort S — risk low — category: goal-to-finish
  Why: assumption: a finish line that cannot be said in three lines is not yet a decision. wild.
  Done when: capturing a goal with more than three lines of done-when is refused with "which three matter?"

- **Wild: replace a finished tower with a tombstone check** — CLEAN — value 3 — effort M — risk med — category: goal-to-finish
  Why: assumption: a done tower's directory is just more files. A one-file runnable check keeps watching it. wild.
  Done when: a tower marked done is deleted down to one script, and the hourly tick reopens it if that script fails.

- **Wild: let a single yes/no "done?" answer any goal from the phone** — FEATURE — value 3 — effort M — risk low — category: surfaces
  Why: assumption: the user mostly wants one word, with "why" on request. wild.
  Done when: the phone card shows one of three words per goal and a tap on it reveals the one failing check.

- **Delete one unused verb per round** — CLEAN — value 4 — effort S — risk low — category: dev experience
  Why: the idea list is enormous, but each new capability needs a real session path (a standing steer). A round that deletes the verb with the fewest callers keeps the surface from growing.
  Done when: each Kalevala round's report names one verb removed with its call count at zero, or says none qualified.

Next question: which of the 325 inbox items and ~30 deferred stubs would the user be unhappy to lose, and how would the system learn that without asking?
Next question: if Sampo's own state (.sampo/) lived outside the repo, which gates and maps would stop needing special cases?
