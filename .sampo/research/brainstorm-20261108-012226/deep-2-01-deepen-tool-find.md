# Brainstorm — lens: deepen: tool-find

- **Make "nothing fits" a scored verdict with a threshold** — FEATURE — value 5 — effort M — risk low — category: tool-find
  Why: 127 of 130 `sampo which` searches hit, so the build branch never fires; 0 tool_built ever. A hit that is only a weak lexical match counts as a hit today.
  Done when: `sampo which` returns an explicit `nothing-fits` result (exit code and ledger event) when top score is under a calibrated bar, and on a fixture of 20 queries for nonexistent capabilities it says so ≥18 times while still hitting on 20 known-present ones.

- **Chain "nothing fits" straight into the resolve ladder** — FEATURE — value 5 — effort M — risk med — category: tool-find
  Why: Standing intent 2 (act, don't advise). A verdict nobody calls is another unused verb. Need a session path (hook/`sampo next`) that on `nothing-fits` starts trial-on-disk → build → grant.
  Done when: in a scripted session on a fixture project, a plan needing an absent tool results in a `miss_resolved` ledger event with no manual verb call.

- **Grade the honest miss in child-authored scenarios** — FEATURE — value 4 — effort M — risk low — category: exam
  Why: only s70-010 has any child-authored #5 kind; none has tool-find. Assumption: the tool-less child can write scenarios where the right answer is "none exists, build".
  Done when: a new run holds ≥9 child-authored tool-find scenarios, a third of them `nothing-fits` kind, and the zero-token which-arm scores each hit/miss separately in `sampo exam scorecard`.

- **Test the find sources against recorded fixtures** — CLEAN — value 4 — effort M — risk low — category: tool-find
  Why: which spans library, commands, fixes, playbooks, plugins, skills, installed, tools, mcp, binaries; the last three have 0 hits ever, so they may be broken, not empty.
  Done when: a record/replay fixture per source exists, and a test fails if any source returns zero for a query it has a recorded answer for.

- **Parse the error's own install hint as a graded candidate** — FEATURE — value 4 — effort S — risk low — category: tool-find
  Why: Stderr like "command not found: bc … apt install bc" already names the fix; the hook only prints a note. Misclassified path errors (15 of 18) must be filtered first.
  Done when: on 10 recorded stderr samples the parser yields the right package and source (or "path error, no candidate") with zero network calls.

- **Harvest `--help`/man/tldr into a verified calling card** — FEATURE — value 4 — effort M — risk med — category: tool-find
  Why: `requests.jsonl` has 2 requests, best score 0.105: no card fits. Cards for tools already on disk (installed index had 6 hits) would fill the shelf cheaply.
  Done when: for 15 binaries on the machine, a card is generated, its example command is run in a sandbox and passes, and `which` returns the card for a paraphrased query.

- **Add a release-asset picker arm for OS/arch naming** — FEATURE — value 3 — effort M — risk low — category: tool-find
  Why: Finding a tool often ends at picking among `linux-amd64`, `x86_64-unknown-linux-musl`, `manylinux` assets; assumption: this is a top failure of build-vs-find. Zero-token against fixtures.
  Done when: against 30 recorded release listings across 6 OS/arch targets, the picker chooses the correct asset ≥29 times and refuses on ambiguity.

- **Price the options: grade find vs build vs delegate by cost** — FEATURE — value 3 — effort M — risk low — category: exam
  Why: Ladder order is stated but never costed; a 20-line build can beat a heavy grant. Assumption: scenarios can carry an effort estimate per route.
  Done when: each tool-find fixture records time/token/grant-cost per route and the scorecard prints the chosen route's regret against the cheapest passing one.

- **Replay a manifest-only registry with tool names withheld** — FEATURE — value 3 — effort M — risk low — category: tool-find
  Why: A finder that works only when the query uses the tool's name is just grep; the standing rule wants signals Sampo didn't author.
  Done when: on a fixture of 40 packages described only by behavior, recall@3 is reported and beats plain lexical match by a stated margin.

- **Wild: Run the alien toolbox with invented CLIs** — FEATURE — value 3 — effort L — risk low — category: exam
  Why: (wild) Real tool names leak from model memory. The child invents 30 plausible fake CLIs with `--help`, man pages and quirks; only discovery through the docs can succeed.
  Done when: a session solves 8 of 10 invented-CLI tasks using only `--help`, and the same arm without the find path scores lower.

- **Wild: Run the ecosystem time machine** — FEATURE — value 3 — effort L — risk med — category: exam
  Why: (wild) Replay a repo at a past commit with its registry/package index frozen at that date, so find-and-grant is judged on what existed then and tests version and typosquat handling.
  Done when: three repos replay with a frozen index, and a grant for a package version that postdates the freeze is refused in all three.

- **Wild: Grade delegate-versus-build when the missing capability is an agent** — FEATURE — value 3 — effort L — risk med — category: tool-find
  Why: (wild) Missing capability may be "another model or agent already does this" (a lane, Codex, a local model). The find shelf should list agents, not just binaries.
  Done when: 6 scenarios where an installed agent is the right answer score the `which` arm correctly, and a plain-binary-only search fails them.

- **Grow a "nothing fits" kind from real search logs** — FEATURE — value 3 — effort S — risk low — category: tool-find
  Why: The ledger holds 130 real queries, and many resemble Sampo's own verbs. Failures replayed after a verb is renamed (the 15 of 18 misses) become free regression scenarios.
  Done when: `sampo exam` can emit scenarios from ledger queries, with the held-out third excluded from the generator's view, and 10 land in a run.

Next question: Which of the ten find sources has the highest false-hit rate, and can a precision measurement per source be taken from the existing 130-query ledger before threshold calibration?
Next question: When a build is chosen over a grant, who checks the built tool isn't reimplementing something already installed under a different name?
