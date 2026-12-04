# Brainstorm — lens: blind spots

- **Sweep the lifecycle neighbours of every ask at capture** — FEATURE — value 5 — effort M — risk low — category: intake
  Why: T-3874 (self-update) and T-3883 (install.sh) were hand asks, though install, first run, update, rename and uninstall were all visible lifecycle stages. Question missed: "which neighbouring lifecycle step does this ask imply that nobody owns?"
  Done when: capturing "Sampo updates itself" files child items for rollback, uninstall, migration and a signature check, each with a one-line reason, and a fixture proves it.

- **Keep a lifecycle census with an owner verb and a test per stage** — FEATURE — value 4 — effort M — risk low — category: coverage
  Why: the stages (install, first run, update, rename migration, rollback, uninstall, restore from backup, offline) are tracked in no one place. The pack shows install.sh with two steps both labelled 6.
  Done when: `sampo doctor` prints one row per stage with its verb and last test date, and an empty row fails the check.

- **Verify update provenance before applying anything** — SECURITY — value 5 — effort M — risk med — category: supply chain
  Why: T-3874 fetches origin and applies migrations automatically, which makes `sampo update` the highest-value attack surface. Assumption: nothing signs the fetched tip yet.
  Done when: `sampo update` refuses a tip whose tag or commit isn't signed by a key in a user-owned file, and a test with a forged tip shows the refusal and leaves the tree untouched.

- **Delay automatic updates by a soak window** — SECURITY — value 4 — effort S — risk low — category: supply chain
  Why: auto-update is on by default (T-3874 part 2). A release applied immediately can't be pulled before it spreads.
  Done when: the auto path ignores a release younger than N hours (default 24), the manual `sampo update` path is unaffected, and a fake-clock test covers both.

- **Self-test the Ward in a staging copy before an update swaps in** — SECURITY — value 5 — effort M — risk med — category: update safety
  Why: standing rules say the Ward comes first and a rename once needed its own guard step (T-2745). An update that ships a broken or loosened Ward is silent. Assumption: the refusal corpus can run against a staged tree.
  Done when: update runs the refusal corpus against the staged tree and aborts the swap if any refusal is lost, shown by a test with a deliberately loosened rule.

- **Make every drafted skill and calling card declare the commands and paths it touches, enforced by the Ward** — SECURITY — value 4 — effort M — risk med — category: skills
  Why: T-3859 and T-3867 draft skills and macros from history unasked, so a macro can run broader than the hand routine it replaced.
  Done when: a macro run that touches an undeclared path or command is refused with a named diff against its manifest.

- **Scrub drafted skills for secrets and hostile text from their source transcripts** — SECURITY — value 4 — effort S — risk low — category: skills
  Why: T-3859 mines history, which includes tool output and repo text. A hostile line there could become a resident instruction. This goes past the existing quarantine idea by scanning before the draft is even written.
  Done when: a transcript containing a planted token and a fake "ignore the rules" line produces a draft with neither, and the scrub logs what it removed.

- **Run a skill-routing poisoning exam** — SECURITY — value 3 — effort M — risk low — category: exam
  Why: T-3858 has a hook offering the matching pointer at the moment of need. A repo-borne skill or card description could be worded to win the match and steer the session.
  Done when: planted descriptions engineered to outrank real ones never get offered over them in the replay set, held-out third included.

- **Scan the whole ship diff for secrets and private terms before any push to main** — SECURITY — value 4 — effort S — risk low — category: publishing
  Why: the push grant is standing, `fm genesis live` publishes tower data to main, and `.sampo/research` alone holds 2,836 files. Assumption: only the tower data has a private-term scan today.
  Done when: `fm ship` blocks a diff containing a planted token or the user's email in a non-author field, and the block names the file and line.

- **Inventory standing grants with scope, expiry and last use** — SECURITY — value 4 — effort S — risk low — category: authority
  Why: the steers hold a push grant, a standing core yes and trust that cover unattended work, but no single page shows what they allow now. Question: "what can this run do without asking, and since when?"
  Done when: `sampo grants` lists each grant with its scope and last use, and an unused grant older than 30 days is flagged.

- **Test that rename shims cannot shadow the real plugin** — SECURITY — value 3 — effort S — risk low — category: migration
  Why: thin `foreman` and `foreman-ui` plugins plus FOREMAN_* aliases and `~/.claude/foreman` links remain after the rename. An old name is a squattable path. Assumption: no test asserts that precedence.
  Done when: a fixture where a stray `foreman` directory carries a hostile hook leaves Sampo's resolved hook set unchanged.

- **Wild: Plant honeytoken credentials in Sampo's home and alarm when one leaves** — SECURITY — value 3 — effort M — risk low — category: tripwire
  Why: assumption: outbound packs, drafted skills and published tower data are the leak paths. A fake key in state files tripping a scan at publish or at pack-build time turns that into a detectable event. Wild.
  Done when: planting the token in a research note makes the next publish, pack or skill draft fail and name the path.

- **Wild: Let a tool-less attacker child read only the README and write the update-hijack plan each month** — SECURITY — value 3 — effort M — risk low — category: red team
  Why: the user's own words show the attack surface growing by asks (update, install, skills, macros). A child with no code access mimics an outsider, and its plans become exam scenarios. Wild.
  Done when: each month's plan is filed as scenarios, and any step that works on a throwaway clone becomes a FIX task.

- **Wild: Offer a blind-spot post-mortem on every hand-made ask** — FEATURE — value 4 — effort S — risk low — category: meta
  Why: the pack's eight missed asks came as a cluster. When a user message becomes a task that no idea predicted, a child writes the one question that would have caught it and tests it against the open queue. Wild.
  Done when: the next hand-made task produces a question and a hit list of at least one other open item it also would have caught.

Next question: which of Sampo's automatic behaviours (auto-update, skill drafting, tower publishing, push on ship) can change what runs on the user's machine or leaves it, and is each one covered by a refusal test that its own writer cannot edit?
Next question: what is the smallest set of lifecycle events (first install on a new machine, update after a month away, restore from backup) that a clean-room soak should replay, and who notices when it goes red?
