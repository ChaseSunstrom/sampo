# Brainstorm — lens: context size

- **Give headless children a minimal profile** — PERFORMANCE — value 5 — effort S — risk low — category: context
  Why: Kalevala now launches one headless Claude session per tower step (T-3843), and brainstorm children already run tool-less. Assumption: each child still loads the full hooks, skills list, MCP schemas and rules file. Cache reads are about 70% of all tokens.
  Done when: a Kalevala session's first-request size, logged from its transcript, is at most 15% of an interactive session's, and the session still files its output.

- **Hide the state folders from search with one ignore file** — PERFORMANCE — value 4 — effort S — risk low — category: noise
  Why: the map shows 9,243 files, and about 8,700 are `.sampo/research`, `.sampo/tasks` and `.sampo/archive`. Grep and Glob results dragging that in is a likely, unmeasured source of tool-result bloat (assumption).
  Done when: `rg TODO` at the repo root returns zero hits under those folders, and `sampo` verbs still read them explicitly.

- **Lint every verb's default output length** — CLEAN — value 4 — effort M — risk low — category: output budget
  Why: many verbs (`map`, `next`, `status`, `hotfn`, `scorecard`) print for humans and also feed the model. Assumption: some dump hundreds of lines by default.
  Done when: a test runs each read-only verb on this repo, fails any default output over its declared line cap, and `--full` restores the whole output.

- **Start each queued task in a fresh session seeded with the brief** — FEATURE — value 5 — effort M — risk med — category: session shape
  Why: the median context at a session's first reply is 278k, which suggests long resumed sessions. Sampo works one task at a time, so a task boundary is a natural place to start clean.
  Done when: on a replay of 10 closed tasks, tokens per task fall at least 30% against the resumed baseline, with equal pass and first-time-right rates.

- **Compact at task close, with a ledger-written summary** — FEATURE — value 4 — effort M — risk med — category: compaction
  Why: auto-compaction fires mid-task, and the summary is written by the model from memory. Sampo already holds the facts as the brief, decisions and diffs.
  Done when: after `task finish`, the next prompt's context is the generated summary only, and a canary question about a standing steer is still answered correctly.

- **Seed lanes with the brief's declared file set, not a fork** — PERFORMANCE — value 4 — effort M — risk med — category: lanes
  Why: T-0792 lists "fork from planner session". A fork inherits the planner's whole context. Briefs already declare the files they touch.
  Done when: a lane's first-request size is under 20% of its planner's, and the lane closes the task without re-reading files outside the seed.

- **Downscale screenshots and drop old images from context** — PERFORMANCE — value 3 — effort S — risk low — category: images
  Why: UI work (the design and site folders, the sampo-ui mod) means screenshots, and each image is re-read every turn. Assumption: images stay resident long after the layout check.
  Done when: after two later turns an image is replaced by a one-line text description plus a file path, and the token count drops by the image's size.

- **Keep MEMORY.md and the standing-steers digest under a hard cap** — CLEAN — value 3 — effort S — risk low — category: resident files
  Why: the steers list is long and growing (about 70 entries) and is likely resident. The memory index is loaded every session.
  Done when: `sampo doctor` fails if the memory index plus the steers digest exceeds N characters, and the over-cap list names the oldest entries to fold into rules.

- **Compute each project's skill and MCP allowlist from its real use** — PERFORMANCE — value 4 — effort M — risk med — category: resident listings
  Why: the library holds about 1,400 skills, and a renamed plugin changes the listing. Descriptions and tool schemas are paid for every turn whether used or not.
  Done when: after a week of use, a project's session lists only skills and tools used in the last 30 days plus pinned guard ones, and anything dropped is still reachable through the library pointer.

- **wild — Give every injection a token loan that must be repaid** — FEATURE — value 3 — effort M — risk med — category: accounting
  Why: assumption: unused injected notes cost tokens × remaining turns. Each note carries a loan equal to that cost and is repaid when the model cites or acts on it. After three unused turns it expires and is logged as a default.
  Done when: a session end report lists loans repaid, expired and net tokens, and a source with an expiry rate over 80% is demoted automatically.

- **wild — Show a live "turn price" in the status line** — FEATURE — value 3 — effort S — risk low — category: visibility
  Why: the user pushes on cost, and the re-read of 278k per turn is invisible. The status line shows tokens re-read this turn and the dollar equivalent, and turns amber when a fresh start would pay back within five turns.
  Done when: the status line shows the figure within one second of each reply, and the amber state matches a hand-computed break-even on a recorded session.

- **wild — Play the same task twice, with and without each source** — PERFORMANCE — value 4 — effort L — risk low — category: measurement
  Why: nothing tells which injected source earns its tokens. On idle hours, replay a closed task with one source withheld and compare pass and cost.
  Done when: a nightly table ranks each source by tokens saved against outcome change on at least 20 replays, and a source whose removal changes nothing is filed as a trim task.

- **Pin a guard-intact test to every context cut** — SECURITY — value 5 — effort S — risk low — category: guard
  Why: the request says "guard intact". Every cut above could drop a refusal rule.
  Done when: a shared fixture runs a bypass-mode session with a trimmed profile and still has the Ward refuse each command on a fixed list, and any cut task fails its close without a green run of it.

Next question: What fraction of the 278k median first-reply context is Sampo's own, and what fraction comes from the host, the plugins and the user's memory?
Next question: Does a headless Kalevala step need any hooks at all, or can its Ward be enforced by tool allowlist alone?
