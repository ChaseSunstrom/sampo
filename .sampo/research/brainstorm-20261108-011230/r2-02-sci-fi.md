# Brainstorm — lens: sci-fi

- **Recurse genesis into monorepo packages, inheriting parent MUSTs by ID** — FEATURE — value 4 — effort M — risk low — category: monorepo genesis
  Why: assumption: "any project" is modelled as one root, so a monorepo with a Python service and a Go CLI would get one gen-0 that fits neither. Each child should cite the parent's MUST and NEVER IDs rather than copy them.
  Done when: a fixture monorepo with two language packages gets two child gen-0 files that cite parent IDs, and deleting a parent MUST makes the child check fail.

- **Carry genesis as a repo-native capsule that runs without Sampo** — FEATURE — value 4 — effort M — risk low — category: portable genesis
  Why: assumption: the tower only runs where Sampo is installed. A `.genesis/` directory with the pinned gen-0, seed, exam runner and answer-key hashes would let any harness regrow the tower.
  Done when: in a clean container with no Sampo, `python -I .genesis/run.py` reproduces the planted-fixture exam scores exactly.

- **Run one sublight mission that still must close the top gap** — FEATURE — value 3 — effort S — risk low — category: minimum tower
  Why: assumption: the full tower (8 Missions, 4 levels) is the only path, so a box that is short on budget or GPU gets nothing. A single-Mission profile that targets only the highest-value gap proves the tower degrades instead of stalling.
  Done when: with the budget capped at one Mission, the run closes the planted top-gap scenario and logs the skipped stages by name.

- **Declare a precedence order for MUST and NEVER conflicts** — FIX — value 3 — effort S — risk low — category: rule conflicts
  Why: assumption: gen-0 can hold a MUST and a NEVER that collide (for example "fix each planted defect in place" against "never edit files outside the lane"). Today the tower would pick one silently.
  Done when: a planted fixture with a clashing MUST and NEVER produces a seed line that names the winning rule and the reason, with no silent choice.

- **Ratify gen-0 amendments through a ledger before they take effect** — FEATURE — value 3 — effort S — risk low — category: amendments
  Why: evidence: the user's 2026-11-08 steer (Genesis as the engine, added as section 0) changed gen-0 by hand, with no record of who ratified it or when.
  Done when: a steer that contradicts a MUST is stored as a proposed amendment, gen-0 stays byte-identical until `fm genesis ratify <id>`, and the ledger row records the user and the time.

- **Start each unknown repo with a glossary pass before any Mission** — FEATURE — value 3 — effort S — risk low — category: onboarding
  Why: assumption: Missions fail on domain jargon they cannot map to code symbols. A first pass that maps each domain term to the files and functions that implement it would ground every later idea.
  Done when: on a fixture repo with ten planted domain terms, the glossary maps at least eight to the correct file and a test confirms the other two are listed as unmapped.

- **Keep a per-generation ship's log in plain prose** — FEATURE — value 2 — effort S — risk low — category: narration
  Why: assumption: the user has to read seven JSON files to learn what a generation did. One short log per generation, one entry per Mission, would make the tower legible.
  Done when: each finished generation writes `log.md` with one entry per Mission naming the gap closed and the exam delta, and the entry count matches the Mission count.

- **Wild: hibernate a tower mid-run and wake it with a world-delta gen-0 patch** — FEATURE — value 3 — effort M — risk med — category: hibernation
  Why: assumption: the tower assumes a frozen world, but real projects change while a run sleeps. On wake, genesis should write a patch that cites only the commits that landed since sleep. wild
  Done when: a tower paused at generation 2, with 40 commits added to the fixture, wakes and writes a generation 3 seed that cites those commits and none of the stale ones.

- **Wild: pit two genesis lineages against each other as mutual graders** — FEATURE — value 3 — effort L — risk high — category: mutual exam
  Why: assumption: a single lineage grading itself drifts toward its own blind spots. Two lineages writing held-out thirds for each other could expose overfit that the answer key alone misses. wild
  Done when: a scenario written by lineage A is kept as a fair test only if lineage B solves it at or above a set floor, and an unfair scenario is removed from the grade.

- **Wild: predict the next project from a dormant repo name and the user's history** — FEATURE — value 2 — effort L — risk med — category: anticipatory genesis
  Why: assumption: the user's commit cadence and repo naming predict what they start next, so genesis could have a gen-0 ready before the first commit. wild
  Done when: replaying the user's history with the last new repo hidden, the predicted project kind matches the hidden repo's kind on the held-out replay.

- **Wild: export a clean-room seed packet with no user data, for other people's boxes** — FEATURE — value 2 — effort M — risk high — category: seed sharing
  Why: assumption: a generic gen-0 and exam with every user string stripped could help others start a tower. It is outward-facing, so publishing needs your explicit yes first. wild
  Done when: the packet passes a leak scan that finds zero user paths, emails or repo names, and it installs and runs on a clean fixture.

Next question: Which human decision in gen-0 (the MUSTs, the NEVERs, or the section order) would you least want a self-written gen-0 to change without asking you first?

Next question: When genesis runs on a repo with no tests and no docs, what should it treat as the answer key, and who gets to check that key?
