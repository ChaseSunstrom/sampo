# Brainstorm — lens: simplicity: delete and merge machinery

- **Collapse the .sampo layout into one store** — CLEAN — value 4 — effort M — risk med — category: state layout
  Why: `.sampo/` holds about 2,800 research files, 2,400 task files, and 1,200 archive files, each read by its own path code. Assumption: the three directories are separate formats for one record type. Store tasks, research and archive as rows in one SQLite file with views for each old path, then delete the per-file writers.
  Done when: every `fm` read and write goes through one store module, the three directories are gone, and the full suite passes on a copy of the current state.

- **Make one event log the only write path** — CLEAN — value 4 — effort M — risk med — category: telemetry
  Why: cost, outcome, usage and gate verdicts are written by separate code paths, and T-8635 asks for usage rows everywhere, which adds another writer. Assumption: the derived tables can be rebuilt from events. Write one append-only event per action and compute every table as a query.
  Done when: deleting the derived tables and rebuilding them from the log reproduces the current `fm outcomes` and cost totals exactly.

- **Replace the per-gate hook scripts with one dispatcher and one table** — CLEAN — value 3 — effort S — risk low — category: hooks
  Why: each gate is a separate hook script wired by hand into PreToolUse, PostToolUse, Stop and AfterAgent. Route all of them through one dispatcher that reads a table of (event, matcher, gate). Adding a gate becomes one row, and the Claude Code and headless paths share one list.
  Done when: `fm doctor` prints the table, every hook fires from the dispatcher in both plugin and headless runs, and the hook file count drops to one.

- **Cut the flag matrix on `fm drive` to three named profiles** — CLEAN — value 3 — effort S — risk low — category: CLI surface
  Why: the steers added `--round-first`, `--pace off`, `--final`, `--regressing N` and others, so the verb takes combinations nobody tests. Assumption: most combinations are never used. Ship `drive --profile unattended | interactive | cheap`, with each profile's flags written out in one table.
  Done when: `fm drive --help` lists three profiles, the old flags still parse and print a deprecation line, and a test covers each profile.

- **Delete the Genesis paperwork that no session reads** — CLEAN — value 4 — effort M — risk med — category: genesis
  Why: Genesis keeps coverage.md, lineage.md, frame.md, the tower, cold reads and the steer ledger, and the ledger shows most of these are written and not consumed. Assumption: each file has a reader, which the check should confirm. Keep one scorecard that reads outcomes, and delete any file whose only reader is another generated file.
  Done when: `fm genesis check` reports zero files with no reader, and `fm genesis sweep` still passes on the existing outcomes.

- **Reduce the CLI to next, run and done** — CLEAN — value 3 — effort M — risk med — category: CLI surface
  Why: `fm` has many verbs, and the refusals show the lead often picks the wrong one ("T-5731 is a builder's task" and similar). Keep three verbs for the lead. Move the rest behind `fm admin` with the same behaviour.
  Done when: the lead's command list in the brief has three entries, and the refusal count for wrong-verb calls drops to zero in a replayed session.

- **Use a plain git merge queue for landing instead of the train** — CLEAN — value 4 — effort L — risk high — category: landing
  Why: the land train has its own cut, ordering, express lane and red-bisect logic (290 trains recorded). Assumption: a standard merge queue (GitHub's or a local `git merge --no-ff` loop with a lock) serializes landings with fewer moving parts. Keep only the lane-freshness check as a pre-queue step.
  Done when: a three-lane disjoint batch lands in order through the queue, a red lane is ejected with its name, and the train module is deleted.

- **Delete the separate lane-lease ledger and check the pathspec at land** — CLEAN — value 4 — effort M — risk med — category: leases
  Why: T-8615 shows 1,360 forced drops and 1,060 blocks from leases, which are a second source of truth beside git. Assumption: a lane's write set is already the git diff against its base. Check the declared pathspec once at land time and delete the lease store.
  Done when: two lanes with overlapping footprints still fail on the second land, forced drops are 0 in a replayed run, and the lease file is gone.

- **Derive cards from the repo's own config files** — CLEAN — value 3 — effort S — risk low — category: cards
  Why: cards (cargo, rust, python, cc-plugin-release) are hand-written, and each drifts from the config it describes. Assumption: `Cargo.toml`, `pyproject.toml`, `package.json` and CI files hold the facts a card states. Generate the card from them and delete the hand text.
  Done when: `fm lib show` for each card matches the config file's values, and no card file is hand-edited in the last 30 days of commits.

- **Wild: Run the whole loop as one Opus session with a 300-line brief as the baseline** — CLEAN — value 4 — effort S — risk med — category: baseline
  Why: the stack is 3.75x plain Claude Code per lane, and nothing shows the machinery beats a single strong session on the same tasks. Assumption: the baseline is cheap to measure on the 169 finished tasks. Run that plain path on them as the control, and delete any stage that does not beat it on cost per escape.
  Done when: the scorecard shows cost per escape for plain and for the stack on the same held-out tasks, and the stack is kept only where it wins.

- **Wild: Replace the review roster with one reviewer that runs a fixed checklist** — CLEAN — value 3 — effort M — risk med — category: review
  Why: five lenses, each with its own prompt and round logic, add turns and cache reads. Assumption: one reviewer with a checklist built from the escape classes catches most of what the lenses catch. Keep the lens prompts as checklist items and delete the separate runners.
  Done when: on the 163 recorded escapes, the single reviewer flags at least as many as the five lenses did, measured by replay.

- **Wild: Keep state as git refs and delete every file the lead reads from disk** — CLEAN — value 4 — effort L — risk high — category: state
  Why: the lead re-reads state files on each turn (about 130k of context per call), and many of those files are copies of git facts. Assumption: task, lane and gate status can live in refs and notes (`refs/sampo/*`), read through `git` plumbing. Store status as a note on the lane's commit and let `fm next` read refs directly.
  Done when: `fm next` returns the same answer as before on a replayed session and reads no `.sampo/tasks` file.

Next question: Which of the current verbs and files have zero readers outside the code that writes them, and what would a `fm doctor --dead` report show for the last 60 days?
Next question: If the lead were given only the brief and the git state, which of its reads in the last 24 hours would it still need, and which would change its decision?
