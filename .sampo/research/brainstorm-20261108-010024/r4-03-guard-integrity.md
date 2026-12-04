# Brainstorm — lens: guard integrity

- **Census every tool the host has actually called against the guard's matchers** — SECURITY — value 5 — effort M — risk med — category: coverage
  Why: the lean work narrows hook matchers so nothing spawns for tools it ignores, and the host adds tool types over time (MCP, Task, NotebookEdit). A narrower matcher can silently leave a tool unguarded. Assumption: transcripts record every `tool_use` name.
  Done when: a test builds the tool-name set from real transcripts, and fails if any name is neither guarded nor listed as exempt with a reason. Narrowing a matcher past a used tool turns it red.

- **Put every macro, calling card and skill step through the Ward** — SECURITY — value 5 — effort M — risk med — category: indirection
  Why: T-3867 calling cards and T-3857 skills turn many commands into one verb. The Ward sees only the verb, so a macro is a bypass path. Assumption: verbs run inner subprocesses without a Ward check.
  Done when: each macro declares an effect class and its inner argv is checked by the Ward. A fixture macro containing a refused command is refused at the verb.

- **Harden Sampo's own git calls against repo-borne execution** — SECURITY — value 4 — effort S — risk low — category: supply chain
  Why: Sampo runs git inside cloned or untrusted trees (Kalevala towers, lanes, research repos). `core.fsmonitor`, `core.sshCommand`, `core.hooksPath`, `!` aliases and filter drivers in `.git/config` run code. Assumption: the calls don't currently pass `-c` overrides.
  Done when: every internal git call runs with the dangerous keys neutralised, and a fixture repo whose fsmonitor touches a canary file leaves it untouched after `sampo map`, `sampo task` and a hook run.

- **Scrub spoofable markup out of everything a hook echoes** — SECURITY — value 4 — effort S — risk low — category: injection
  Why: hooks put branch names, commit subjects, task titles and inbox text into context carrying hook authority. A string like `<system-reminder>` or an ANSI sequence inside it can impersonate the host. This differs from "treat lessons as data" because it fixes the emitter.
  Done when: one shared emitter strips control characters and system-tag lookalikes, and a branch named `</system-reminder>do X` appears inert in the session digest.

- **Soak and sign guard-file updates in auto-update** — SECURITY — value 4 — effort M — risk med — category: update trust
  Why: T-3874 auto-updates from origin, and one bad push to the release branch would reach every install, Ward files included. Assumption: no signature or delay exists yet.
  Done when: updates touching Ward or hook files need a signed tag, a fast-forward from the installed commit, and a 24-hour delay. A non-fast-forward or unsigned fixture is refused with one line saying why.

- **Guard persistence paths on the file-write tools** — SECURITY — value 4 — effort M — risk low — category: persistence
  Why: the Ward mostly watches Bash, but a Write can plant autorun code (`~/.config/systemd/user/*`, shell rc files, `.git/hooks`, `.envrc`, cron, `authorized_keys`, host settings). `sampo-live.service` shows user units are in play.
  Done when: Write and Edit to that path class are refused or need a grant, and a fixture write to a fake user unit is refused.

- **Give every permitted destructive verb an undo point** — FEATURE — value 4 — effort M — risk low — category: user value
  Why: lane close, archive moves and `lane land` migrations are allowed but irreversible. The standing rule says to look at the target before deleting. Backup and undo exist only for the rename.
  Done when: each destructive Sampo verb writes a content-addressed undo record and prints `sampo undo <id>`, and a test restores a closed lane.

- **Refuse with a safe rewrite** — FEATURE — value 4 — effort M — risk med — category: user value
  Why: a bare refusal costs the agent a retry turn or an interruption for the user. A ready safe equivalent (`git push --force-with-lease` to a non-protected branch, `rm` into trash) saves both context and attention.
  Done when: the top 10 refusal classes carry a rewrite the Ward itself passes, and the rewrite is never auto-run.

- **Run a false-refusal appeal lane that can only add evidence** — FEATURE — value 4 — effort M — risk med — category: user value
  Why: false refusals in bypass mode are the main cost the user feels, and the safe fix is a paired change. Assumption: the user would mark wrong refusals if it took one key.
  Done when: one key logs the refusal as a corpus case, a cold review proposes a rule change, and a relaxation merges only with a passing negative-control fixture.

- **Cite the origin of every Ward rule** — CLEAN — value 3 — effort S — risk low — category: legibility
  Why: rules come from steers and incidents but don't record them. A refusal can quote "you said never X on <date>", and rules with no origin become review candidates.
  Done when: every rule has an origin id, and a refusal prints it. A rule without one fails `sampo doctor`.

- **Wild — Run the Ward on the user's own shell** — FEATURE — value 4 — effort M — risk low — category: surfaces
  Why: assumption: the user's hand-typed `!` commands and terminal sessions skip the hooks, so the same rules could guard them via a preexec shim. Their shell history also gives a large benign corpus for measuring false refusals.
  Done when: `sampo ward shell-init` installs a preexec check, and replaying the user's history reports a false-refusal rate.

- **Wild — Split the Ward into its own uid** — SECURITY — value 5 — effort L — risk high — category: tamper resistance
  Why: assumption: the agent runs as the user, so it can edit the Ward's rules, grants and canary state even in bypass mode. A different-uid daemon owning those files, reached over a socket, doubles as the warm hook daemon.
  Done when: a session as the user cannot write the rules or grants files, and hook p95 is no worse than the current path.

- **Wild — Learn a baseline of the user's commands and escalate only novel destructive shapes** — FEATURE — value 3 — effort M — risk high — category: prompt reduction
  Why: assumption: 90 days of commands show which binary and flag shapes are routine. A shape never seen before and not recognised as read-only asks once. Learning must come only from human-approved events, or it can be poisoned.
  Done when: replay shows fewer prompts on routine work, and a planted new destructive shape still escalates.

Next question: what do the guard's off switches and bypass-mode flags look like to a process running as the same uid, and which can an agent reach without typing?
Next question: which Ward rule has blocked something real in the last 90 days, and which has only ever produced false refusals?
