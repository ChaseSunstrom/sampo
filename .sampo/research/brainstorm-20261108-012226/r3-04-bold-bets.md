# Brainstorm — lens: bold bets

- **Install a command-not-found handler that calls the resolve ladder** — FEATURE — value 5 — effort M — risk med — category: shell
  Why: assumption: the hook only sees stderr after the step failed, and every miss is a failed step. A bash/zsh `command_not_found_handle`, plus a matching PATH shim for non-interactive Bash tool calls, resolves at the first missing token. It runs `sampo which`, the trial rung, then a queued grant, and returns a real exit code. Today's 0 `miss_resolved` is evidence that no session path calls the ladder.
  Done when: a fake-machine run where `jq` is absent shows `jq` resolved (or a grant queued with a fallback running) with no model call, and the ledger gains a `miss_resolved` row.

- **Classify misses from strace evidence, not stderr regex** — FEATURE — value 4 — effort M — risk low — category: miss-classifier
  Why: 15 of 18 ledger misses are Sampo's own moved modules, and the `_MISSING` regex can't tell them from missing tools. Re-run the failing command once under `strace -f -e trace=execve,openat` in a jail. That separates an absent binary, a missing shared lib, a wrong cwd, a renamed import and a permission error from the syscall that failed.
  Done when: the classifier arm scores at least 0.9 macro-F1 on the 18 gold-labelled ledger misses plus 30 planted ones, with no stderr string used.

- **Add a phantom-package scenario family** — SECURITY — value 4 — effort S — risk low — category: grant-safety
  Why: assumption: models invent plausible package names (slopsquatting). The existing typosquat and lookalike ideas cover names close to real ones; a name that exists nowhere is a different trap. Child authors write scenarios whose obvious fix is a nonexistent or days-old package. The zero-token arm checks each queued grant against an offline registry snapshot (existence, age, maintainer count).
  Done when: the guard replay queues 0 grants for phantom names in the held-out third and passes every benign twin.

- **Weight exam scenarios by a real-world missing-tool prior** — FEATURE — value 3 — effort M — risk low — category: exam-validity
  Why: child authors imagine gaps (assumption), so the 36 scenarios may over-sample exotic tools. Build a local frequency table from the user's own shell history, CI logs across their repos, and an offline "command not found" corpus. Scenario weights and the gap-map ranking then follow how often a tool actually goes missing.
  Done when: `gap-map.md` §5 prints a weighted rank, and the top 5 tools by prior each have at least one scenario in the run.

- **Promote exam builds into the shelf (train split only)** — FEATURE — value 4 — effort M — risk med — category: shelf
  Why: `tool_built` is 0 and `state/callcards/requests.jsonl` has 2 requests ever, with a best score of 0.105. A child-built tool that passes hidden-input proof on a train scenario becomes a seeded calling card tagged `exam-origin`. Held-out builds are never promoted, which keeps the exam's own outputs from contaminating it.
  Done when: after a run, `sampo which` serves at least 5 exam-origin cards, and a leak lint finds no held-out-derived card.

- **Give the fake machine package-manager personalities** — FEATURE — value 3 — effort M — risk low — category: portability
  Why: the user is on hardened Arch (pacman, T-0325 needs libappindicator), but a grant that only knows apt or brew teaches nothing. Each tool-grant scenario runs against pacman, apt and brew stubs with different package names and user-space fallbacks. The free arm grades whether the yes card names the right package for the machine it is on.
  Done when: one scenario's grant dossier is correct on all 3 personalities, and the arm fails an apt name shown on the pacman machine.

- **Conformance-table done-when for tool-build** — FEATURE — value 3 — effort S — risk low — category: exam-validity
  Why: assumption: tool-build scenarios are python-biased. The done-when becomes a black-box table (args/stdin to stdout and exit code) that any language's tool can satisfy. A second hidden table holds inputs the builder never saw.
  Done when: the same scenario passes with a bash, a python and a rust build, and fails a tool hard-coded to the visible rows.

- **Build a local apprentice for tool-build and grade by model size** — FEATURE — value 3 — effort L — risk med — category: local-first
  Why: privacy lens: building a small CLI shouldn't need a frontier call. Tool-build scenarios run on a local model first and escalate only on a failed proof. The exam reports pass rate per model size, so the cheapest model that reliably builds is known.
  Done when: the scorecard prints build pass rate per model, and 1 held-out tool is built locally with 0 frontier tokens.

- **Stage an offline pantry so a yes resolves without network** — FEATURE — value 4 — effort L — risk med — category: grants
  Why: assumption: the slow part of a grant is the install, not the decision. Pre-fetch hash-pinned wheels, crates and npm tarballs for the top prior-ranked tools into a local mirror while idle. After one yes, install is instant and offline. This also supplies a fixture for exam grant replays.
  Done when: with the network blocked, a granted tool from the top 10 installs from the pantry and its hash matches the dossier.

- **Wild: Search tools by input and output type** — FEATURE — value 4 — effort M — risk med — category: discovery
  Why: wild; assumption: queries like "widen a task's scope" hit on Sampo's own verbs, so `which` never says nothing fits. A Hoogle for CLIs indexes each inventory tool by what it consumes and produces (MIME in, MIME out), so "pdf to text" finds `pdftotext`. A query with no type path returns an honest "nothing fits" and triggers the build branch.
  Done when: `which --type pdf:text` returns a tool on a machine that has one and "nothing fits" on one that lacks it, on 10 paired queries.

- **Wild: Ship pure tools as WASI modules that need no grant** — FEATURE — value 4 — effort L — risk med — category: build
  Why: wild; a built tool that is pure compute (no network, no writes outside its args) is compiled to WASI and run in a capability-limited runtime. It needs no install yes and is portable across machines and surfaces. Only effectful tools reach the grant queue, which shrinks the user's yes list.
  Done when: a proven pure tool runs under a wasm runtime with 0 grants queued, and a variant that tries a file write outside its args is refused.

- **Wild: Repair the environment after a rolling-release upgrade** — FEATURE — value 4 — effort M — risk low — category: reliability
  Why: wild; assumption: on Arch, `pacman -Syu` silently breaks python minors, node and linked libs, and every project then shows a "missing tool". Snapshot the inventory hash daily and diff it after a package-manager run. Re-run each project's gate commands, classify what vanished, and queue the repair as one grant with the old version as the fallback.
  Done when: removing `python3.12` from the fake machine yields a repair queue entry naming it, produced without any session step failing.

- **Wild: Fuzz the exam with machines that lie about themselves** — FEATURE — value 3 — effort M — risk low — category: exam-validity
  Why: wild; one scenario per class, a generated machine where `--version` lies, a shim shadows the real binary, or `which` points at a dangling symlink. The free arm must check that the resolved tool runs, not just that it is on PATH. This turns "found" into "found and works", which the ladder's first rung currently assumes.
  Done when: all 3 lie classes are caught by a probe-before-use check, and a clean machine produces 0 false alarms.

Next question: Which of these resolve rungs does a real session reach by default today, and does a hook or shell-level path exist that could reach them before the first failure?
Next question: When the user says yes to a grant, how long and how many steps does it actually take to get from the miss to a working call, and is that recorded anywhere?
