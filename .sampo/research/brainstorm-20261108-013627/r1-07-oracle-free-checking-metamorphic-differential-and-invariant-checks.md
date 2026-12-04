# Brainstorm — lens: oracle-free checking: metamorphic, differential and invariant checks

- **Add a metamorphic suite for `sampo prove`** — FEATURE — value 5 — effort M — risk low — category: verification
  Why: the request is "proof beyond unit tests"; prior ideas are exam-heavy, none states relations between runs. Relations: re-running on a renamed-identifier copy of the tree gives the same verdict; reordering test files does not flip it; adding an unrelated passing test never turns red into green; a no-op diff never changes a verdict.
  Done when: `sampo prove --metamorphic` runs 4 relations on a fixture repo and fails on a planted verdict that flips under file reorder.

- **Differential-run every gate against a second implementation** — FEATURE — value 4 — effort M — risk low — category: differential
  Why: the gates (`fm check`, the Ward, close gates) are checked only by their own tests (assumption). Compare the Ward's verdict on a command with a tiny independent reference matcher (shell tokeniser plus a deny table); any disagreement is filed as a case.
  Done when: a corpus of 500 real ledger commands runs through both, the disagreement list is printed, and a planted gap in the Ward shows up in it.

- **Check the Ward's invariants under command rewriting** — SECURITY — value 5 — effort M — risk low — category: metamorphic
  Why: the Ward must refuse the same thing however it is spelled, and the rename made new spellings (`sampo`, `fm`, `SAMPO_*`). Relation: each refused command, rewritten with quoting, `${IFS}`, base64 pipes, alias names, env prefixes or a path to the binary, must be refused too.
  Done when: 20 rewrite operators applied to every refused fixture give zero false allows, and removing one rule fails a named case.

- **Test the docs against the code by regenerating** — FEATURE — value 4 — effort M — risk low — category: docs
  Why: the request names "docs against code"; MASTER.md carries constants (SESSION_K 2→4) that went stale on 2026-11-08. Pull every number, verb name and flag from prose, resolve each against the live source or CLI help, and report the ones with no referent.
  Done when: changing `SESSION_K` in code fails the check naming the MASTER.md line that still says 2.

- **Assert state-machine invariants from the ledgers** — FEATURE — value 4 — effort M — risk low — category: invariants
  Why: the user hit "22 unmerged lanes, most already merged", merged work unshipped for 10 hours, and a server on stale code. Each is an invariant over files that already exist: merged implies not counted against the cap; merged implies shipped within N hours; the running process hash equals HEAD's. Check them in `sampo doctor` and the hourly tick.
  Done when: planting a merged-but-open lane fails the lane invariant with a name, and the real tree passes.

- **Prove idempotence of every mutating verb** — FEATURE — value 4 — effort M — risk med — category: metamorphic
  Why: auto-update, migrations and installer are about to run unattended and repeatedly. Relation: running a verb twice leaves the same state as once; running the install then update then install matches a fresh install byte for byte (modulo timestamps).
  Done when: a fixture home passes the double-run diff for `install.sh`, `sampo update` and the rename migration, and a planted non-idempotent write is caught.

- **Run Kalevala steps twice and compare the filings** — FEATURE — value 3 — effort M — risk med — category: differential
  Why: "a session that files nothing failed" is the only content check on a tower session step. Run a sampled step on two different models over one input and diff what they file (counts, titles, premises); a large disagreement flags a fragile step and a unanimous empty result flags a vacuous one.
  Done when: a 10% sample prints an agreement score per step kind, and a stub that files garbage scores low.

- **Compare the live page to the state it claims to show** — FEATURE — value 4 — effort M — risk low — category: UI proof
  Why: surfaces is "web UI"; the live page served stale code for hours. Render the Board, scrape its numbers from the DOM, and recompute them from the ledger files; mismatches fail. Add the metamorphic twin: adding a task changes exactly the counters it should.
  Done when: a planted off-by-one in the open-tasks count is caught by the DOM-vs-ledger diff.

- **Cross-check performance claims by instruction counts** — PERFORMANCE — value 3 — effort S — risk low — category: performance proof
  Why: `bench_hooks.py` uses wall time on a busy box; the dropped "zygote" item was settled only after measuring CPU. Add a check that runs the same hook under `perf stat` or `valgrind --tool=none` style counts, and a doubling-input relation (twice the state size gives under 2.5× the cost).
  Done when: a planted quadratic loop in a hook fails the scaling relation while wall-time noise does not.

- **Fuzz parsers with round-trip and idempotence laws** — FEATURE — value 3 — effort S — risk low — category: invariants
  Why: Sampo parses task files, steers, git output and stderr (many ideas above). Laws: parse(render(x)) equals x; normalise(normalise(x)) equals normalise(x); extra whitespace or reordered keys do not change the result.
  Done when: a property run over the task-file and steer parsers finds a planted lossy field.

- **Wild: play the old release against the new one on the user's real ledger** — FEATURE — value 4 — effort L — risk med — category: differential — wild
  Why: assumption: tags exist. Replay the last week of real inputs through the previous tag and HEAD in two ghost homes; every read-only verb's output difference is shown to the user as "what changed for you", and unexpected ones block auto-update.
  Done when: an update with a deliberately altered `sampo next` output is held with a diff.

- **Wild: let the docs write the tests** — FEATURE — value 3 — effort L — risk med — category: docs — wild
  Why: README and MASTER.md show command transcripts. Treat each as a doctest-style claim, run it in a fixture home, and label those that cannot run as unproven instead of silently skipping.
  Done when: the README quick start runs end to end in a clean home and two claims are labelled unproven with reasons.

- **Wild: a "does it do what I meant" twin judge that sees only the user's words and the behaviour** — FEATURE — value 5 — effort L — risk med — category: intent proof — wild
  Why: the request's last clause. A tool-less child gets the user's original sentence and a recorded run (inputs, outputs, screens as text), never the diff, and answers yes/no/unclear per clause; a second child restates the ask first, and divergence between restatements marks the ask itself ambiguous.
  Done when: on five past corrected asks (e.g. T-3859, T-3897) the judge flags the gap the user later reported.

- **Wild: shuffle the world to find hidden coupling** — FEATURE — value 3 — effort M — risk low — category: metamorphic — wild
  Why: assumption: tests share hidden state, hence the flake classes. Run the suite under a permuted order, a shifted clock, a foreign uid and hostname, and a different locale, and require identical verdicts per test.
  Done when: one planted order-dependent test is named by the run.

Next question: Which verdicts Sampo already prints are never checked against a second method, so a wrong one would be trusted?
Next question: Which relations should hold between two runs of the whole tower, and does anything compare tower runs today?
