# Brainstorm — lens: self-modification

- **Gate guard loosening behind a time lock** — SECURITY — value 5 — effort M — risk low — category: guard
  Why: the pack's guard ideas treat tightening and loosening the same. Self-edits chasing "lean" are most likely to relax a refusal. assumption: Ward rules live in identifiable files.
  Done when: a diff that removes or narrows a Ward refusal is classified `loosening`, cannot merge before 24h, appears on the morning card, and a test shows one tightening diff merges at once while one loosening diff waits.

- **Lock the yardstick files against the builder** — SECURITY — value 5 — effort S — risk low — category: self-edit
  Why: Kalevala sessions already get no file-editing tools. Lanes that edit hooks can still edit `bench_hooks.py`, the refusal corpus or the ratchet file, so a lean win could be a rewritten measure. assumption: a merge-train path check is cheap to add.
  Done when: the train refuses any lane diff touching measurement paths together with hot-path code, unless the diff only appends to the corpus, and a planted test lane is refused.

- **Run proofs by touched surface** — FEATURE — value 4 — effort M — risk low — category: gates
  Why: the gate list runs `bench_hooks --runs 20` and the roundtrip e2e on every lane. A proof-obligation table would map each self-edit to the surfaces it touches (hot path, resident context, guard) and demand only the matching proofs. assumption: the hook import closure can be computed statically.
  Done when: a docs-only diff runs no bench, a diff inside the hook import closure runs the bench plus the guard corpus, and the choice is printed in the close receipt.

- **Run a footprint debt ledger** — FEATURE — value 4 — effort M — risk med — category: lean
  Why: the request is "hooks fast, context small". Earlier ideas ratchet or diff footprint. This one allows a growth but records a debt that a named deletion must repay within N merges, and blocks further growth while any debt is overdue. assumption: resident bytes and hook ms are measurable per commit.
  Done when: a self-edit growing resident bytes files a debt entry, a second growth is refused while the first is unpaid, and a repaying deletion clears it.

- **Add a post-merge sentinel with auto-revert** — SAFETY-as-FIX — FIX — value 5 — effort M — risk med — category: recovery
  Why: merged lanes today are checked before the merge, not after, and 2026-11-07 showed merges sitting unnoticed for hours. A sentinel would re-run the hook bench and the guard corpus on main after each train and open a revert lane for the culprit merge. assumption: the train knows which merge it just landed.
  Done when: an injected slow-hook merge on a scratch repo is detected within one train and a revert lane is filed without human action.

- **Stamp constants with their premise** — CLEAN — value 3 — effort S — risk low — category: self-edit
  Why: the 2026-11-08 steer changed `SESSION_K` from 2 to 4 because Claude Code lost its 5-hour window, and nothing flagged the constant's premise as stale. assumption: constants like caps and pacing values are few enough to annotate.
  Done when: each tuned constant carries a `premise:` comment plus a probe, and `sampo doctor` lists any whose probe says the premise changed.

- **Rebuild from a clean room nightly** — FIX — value 4 — effort M — risk low — category: reproducibility
  Why: self-edits can quietly depend on local state in `.sampo/` or `~/.claude`. A nightly fresh clone with an empty home would run the install, the guard corpus and the hook bench. assumption: install.sh runs headless, which the T-3874 install cleanup is moving toward.
  Done when: a clean-room job fails on a planted dependency on a local file and passes on main, and its result lands in `sampo scorecard`.

- **Weight proof by churn** — PERFORMANCE — value 3 — effort S — risk low — category: gates
  Why: `sampo hotfn` already ranks functions by churn × size × FIX touches. Hot-path functions with high churn deserve extra mutation tests before a self-edit lands. assumption: the existing mutate verb accepts a function list.
  Done when: a self-edit to a top-10 hotfn runs `bench guard --mutate` for that function and reports surviving flips before merging.

- **Score self-edit predictions** — FEATURE — value 3 — effort M — risk low — category: calibration
  Why: Kalevala drives unattended self-edits, and nothing says which authors can be trusted. Each edit would declare the predicted change in hook ms, bytes and pass rate, and the error would set that lane's autonomy tier. assumption: the metrics are cheap to collect at filing and at close.
  Done when: a close prints predicted vs actual, and a lane whose last three predictions missed by more than 30% is routed to review.

- **Leave an undo letter per generation (wild)** — FEATURE — value 3 — effort M — risk low — category: trust
  Why: wild. At the end of each Kalevala generation Sampo writes one page listing each change it made to itself, why, and a tested undo command, so the user can reverse any step without reading diffs. assumption: self-edits are tagged per generation.
  Done when: running each undo command in a scratch clone restores that edit's footprint numbers and the corpus still passes.

- **Hold a tightening-only fast lane (wild)** — SECURITY — value 4 — effort S — risk low — category: guard
  Why: wild. A one-way ratchet for the guard: appending refusal fixtures or Ward rules merges with minimal gates because it can only make things safer, while every other guard change goes slow. assumption: "append-only" is checkable by diff shape.
  Done when: a fixture-only diff merges in one train with just the corpus gate, and a diff that edits an existing rule is refused the fast lane.

- **Freeze the self-edit prompts (wild)** — CLEAN — value 2 — effort M — risk med — category: lean
  Why: wild. Session-step prompts are context too, and they get edited by the same loop. Hash each step's prompt and size, and let a change merge only with a measured cost line, so the tower can't make its own thinking fatter.
  Done when: editing a Kalevala session prompt without updating its size entry fails a test, and the entry shows tokens per step.

Next question: Which lane or session step has never had its token cost measured, so that no ratchet could bind it?
Next question: When a self-edit is reverted, does the next brainstorm know the revert reason, or can the same lean idea be re-filed?
