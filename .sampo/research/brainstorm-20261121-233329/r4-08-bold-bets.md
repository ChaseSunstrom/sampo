# Brainstorm — lens: bold bets

- **Resolve lane conflicts by replaying card receipts on the new trunk** — FEATURE — value 5 — effort L — risk med — category: conflicts
  Why: wild. The user asked for conflict prevention and measured the hot files behind the last 200 lane conflicts. Applied card calls already record inputs and a file hash, so they can be replayed. On a conflict, drop the lane's mechanical hunks and re-run the recorded calls on the new trunk. The checker confirms the result, and only the hand-written hunks are left to merge.
  Done when: a test lane containing one rename-card call and one hand edit conflicts with trunk, and `sampo land` resolves it by replay with the same checker verdict and no hand merge of the card hunks.

- **Plan over cards with a symbolic planner** — FEATURE — value 5 — effort L — risk med — category: agents
  Why: wild. Today `pick()` ranks cards one at a time, and a miss files a request, which is why 92 requests have piled up. If each card declares preconditions and effects over typed facts (for example "tests red in module X" or "registry file exceeds cap"), a deterministic planner can search for a chain from the current state to the goal. Local models then only fill slots in a chain they never had to invent.
  Done when: given a seeded repo with one red docs-cap check, the planner emits a 2-card chain (reader → fixer) with no model call, and the chain applies and passes.

- **Add campaign cards that fan a mechanical change out into disjoint lanes** — FEATURE — value 4 — effort L — risk med — category: lanes
  Why: wild. Cards today edit one scope. The project already has parallel lanes and a merge train. A "campaign" kind would slice a repo-wide rename or version bump by file footprint, run one card call per lane, and queue the slices as one batch (the express-lane batch already exists).
  Done when: `sampo card call rename-symbol --campaign` on a fixture repo opens N lanes with disjoint footprints, lands them in one train, and the full suite is green.

- **Measure whether Claude actually used each card's output** — FEATURE — value 4 — effort M — risk low — category: effectiveness
  Why: the user's own phrasing is "actually have them be used", and exists ≠ used ≠ effective. A pass/fail ledger can't tell a card that was called from one that changed the next move. Compare each fact card's output (files, symbols, line numbers) with the session's next five tool calls and edits, and record an uptake score per call.
  Done when: replaying a recorded session fixture gives `py-callers` an uptake of 1 when its symbols appear in the next edits and 0 when they don't, and the score shows in the card scoreboard.

- **Make a proven card the default path in its area** — FEATURE — value 4 — effort M — risk med — category: adoption
  Why: assumption. Nudges get ignored. Once a card has at least N passing calls and an uptake score, a raw Edit or Bash of the same shape in that area must carry a one-line reason. The reason is logged. Either it becomes a card miss or it shows the card is wrong.
  Done when: in a fixture session, a hand-made None-guard edit is allowed once with a reason, the reason shows up in `card requests`, and a second one with no reason is stopped with the card named.

- **Run card generators and checkers under a pinned hermetic interpreter** — SECURITY — value 4 — effort S — risk low — category: supply-chain
  Why: assumption. The confined runner jails files and sockets, but `gen.py` and `check.py` may still import from site-packages or the current directory. The environment notes warn that a planted `json.py` runs on `import json`. Run cards with `python -I`, an empty site path and vendored, hash-pinned dependencies. `sampo doctor` checks this.
  Done when: a test card containing `import json` next to a planted `json.py` loads the stdlib module, and a card importing an unpinned third-party package returns `environment`.

- **Propagate false-pass counterexamples to every card in the same checker family** — SECURITY — value 3 — effort M — risk low — category: verification
  Why: assumption. The ideas so far fuzz and mutation-test one card at a time. When a checker is shown to accept bad output, that input becomes a permanent negative test for every sibling card (css-*, html-*, json-*, jsonl-*), which share most of their checker logic.
  Done when: adding one counterexample to a json audit card's `tests.json` runs it against the other json cards in `sampo card test --family`, and any that accept it fail.

- **Add prose cards whose checkers trace every claim to a diff** — FEATURE — value 4 — effort M — risk low — category: writing
  Why: T-0795 (close-out legibility) and T-0365 (generated docs section) are deferred, and the current deck has nothing outside code and SVG. Cover changelog entries, PR bodies, close-out receipts and ADRs. A model card drafts the text. The checker rejects any sentence naming a file, task id or number that the diff or ledger doesn't contain, and any link that doesn't resolve.
  Done when: a close-out card run on a finished task fixture yields text where every task id and path exists in the diff, and a planted invented path makes the checker fail.

- **Ship a SQL and data card pack with a jailed sqlite/duckdb checker** — FEATURE — value 3 — effort M — risk low — category: data
  Why: T-1583 says nothing runs or version-checks the SQL in playbooks. A checker card that executes a query against a generated fixture schema in the jail closes that gap. It also adds a data area to a deck that has none.
  Done when: a playbook SQL block with a bad column fails the card, and a corrected one passes in `sampo card test` with no network.

- **Run card guilds: one owner agent per area with a regression budget** — FEATURE — value 4 — effort L — risk med — category: agents
  Why: assumption. 92 card requests are waiting and the standing rules say to keep going unattended. Give each area its own specialist (refactor, deps, UI, release, data, prose). Each takes its slice of the backlog, authors cards through `card grow`, and is scored weekly on uptake and false-pass rate. An area that regresses is frozen.
  Done when: a dry-run assigns every one of the 92 requests to exactly one guild, and a guild report lists cards admitted, uptake and freezes.

- **Add `sampo card why` to explain every offer and every miss** — FEATURE — value 3 — effort S — risk low — category: developer experience
  Why: assumption. When a card isn't used, nobody can tell whether it was unranked, not offered, offered and skipped, or never relevant. `card why NAME --task T-id` prints the ranker's score terms and whether the brief named it.
  Done when: for a fixture task, `card why py-outline` prints a score breakdown and "named in brief: yes/no" that matches the brief file.

- **Generate a characterization test before a refactor card applies** — FEATURE — value 4 — effort L — risk med — category: verification
  Why: assumption. The checker's scratch copy covers only the files in scope, so callers elsewhere can break unseen. Record the module's behaviour on generated inputs before the change, and replay it after, as a golden master.
  Done when: a rename card that silently changes a default argument fails its checker on a fixture, and a behaviour-preserving one passes.

- **Run each applying call in two different jails and require identical bytes** — SECURITY — value 3 — effort M — risk med — category: sandbox
  Why: wild. Landlock is the only barrier today, and a bug in it, or a nondeterministic generator, would pass unnoticed. Run high-blast cards a second time under a different mechanism (bubblewrap or a rootless container) and apply only if both produce byte-identical output.
  Done when: a card that writes a timestamp is refused as nondeterministic, and a clean card applies after both runs agree.

- **Hold a monthly "no-card" drill on one lane** — FEATURE — value 3 — effort M — risk low — category: measurement
  Why: wild. Turn off the deck for one randomly chosen lane in an area where cards exist, then compare turns, cost and fix rounds with its card-using twins. It gives a real-work A/B without extra spend, which the bench alone can't.
  Done when: the drill picks a lane, records `cards=off` in its metadata, and the scoreboard shows the paired delta after landing.

Next question: Which of these should the kith session's own work gate on, and how will we know each card programme step finished without stalling that session?
Next question: Does the confined runner currently see project-wide effects at all, and if not, what is the cheapest check a pure checker can make beyond the files in its scope?
