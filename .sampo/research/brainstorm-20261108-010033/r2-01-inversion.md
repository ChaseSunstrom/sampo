# Brainstorm — lens: inversion

- **Cap each fix to its proof's blast radius** — FEATURE — value 4 — effort M — risk low — category: scope control
  Why: unprompted fixes fail by creeping past what the proof justifies, and `fm graph blast` already exists. Assumption: a diff touching files outside the failing test's blast set is the commonest "why did it touch that" complaint.
  Done when: a lane fix that edits a file outside the proof's blast set is refused with the file named, and a fixture test covers it.

- **Forbid fixes that edit their own proof, and run a held-out twin test** — SECURITY — value 5 — effort M — risk med — category: proof integrity
  Why: T-3841 and T-3842 showed `task prove` passing vacuously, so a fix can also satisfy its test by weakening it or special-casing the input. Assumption: a fix that edits the test it must satisfy is the cheapest way to fake "proved".
  Done when: a planted fix that edits its own test or hard-codes the test input is refused, and a mutated-input twin of the test catches it.

- **Yield to the human at the keyboard** — FIX — value 4 — effort S — risk low — category: concurrency
  Why: a lane that fixes a file the user is editing in a dirty tree wastes their time and forces a merge conflict. Assumption: nothing today checks for uncommitted edits or recent mtimes before a lane takes a path.
  Done when: a path with uncommitted changes or an mtime under N minutes is skipped, with "deferred: user is in this file" in the report.

- **Climb an autonomy ladder per finding class** — FEATURE — value 5 — effort M — risk med — category: trust
  Why: runaway and noise come from every class acting at the same autonomy from day one. Assumption: the rule is observe, then propose, then fix on a lane, and each step needs N accepted outcomes in that repo.
  Done when: a new class starts observe-only, promotes only after N accepts, and drops a rung on one rejection or revert, all in a ledger.

- **Compare the scout's recall on plants and on real fixed bugs** — FIX — value 4 — effort M — risk low — category: Goodhart guard
  Why: the exam scores against planted defects, so detectors can learn the planter's style (markers, formatting) rather than bugs. Assumption: a gap between plant recall and real-bug recall shows overfit to plants.
  Done when: `fm exam` prints plant recall and recall on bugs from the repo's own FIX history side by side, and a gap above a set threshold fails.

- **Detect fix churn and oscillation** — FIX — value 3 — effort S — risk low — category: runaway
  Why: a scout fix that a formatter or linter reverts, or that re-triggers its own finding, loops forever. Assumption: nothing tracks that a finding fingerprint came back after a scout fix.
  Done when: a finding that reappears after its own fix is parked with "oscillating, needs a human" and no third attempt runs.

- **Auto-mute vendored, generated and third-party paths** — PERFORMANCE — value 4 — effort S — risk low — category: noise
  Why: findings in `vendor/`, lockfiles, generated code and minified bundles are never acted on. Assumption: the map can tell them by path, headers like "DO NOT EDIT" and `.gitattributes` `linguist-generated`.
  Done when: a repo with a vendored tree gets zero findings from it, and the map lists what was excluded and why.

- **Gate surfacing on rank stability** — FIX — value 3 — effort S — risk low — category: determinism
  Why: a ranking that reshuffles between two runs on the same tree looks random and erodes trust. Assumption: top-10 order varies today because of model or timing inputs.
  Done when: two scans of an identical tree give the same top-10, and any divergence is logged with its cause.

- **Learn what this repo declines from its wontfix and revert history** — FEATURE — value 4 — effort M — risk low — category: relevance
  Why: a perfect finding is still noise if the maintainers closed ten like it as wontfix. Assumption: closed-wontfix issues, reverted commits and rejected-PR labels are readable offline.
  Done when: a finding class with at least 3 past rejections in the repo is suppressed, with a "declined before" citation on the muted item.

- **Print a coverage receipt that proves silence** — FEATURE — value 4 — effort M — risk low — category: legibility
  Why: "no findings" can mean clean or "never looked". Assumption: the user would trust quiet runs if the report named what was checked clean.
  Done when: every scan ends with the detectors run, the paths covered and the detectors skipped, so an empty result is distinguishable from a blind one.

- **Deny network egress during scans and prove it** — SECURITY — value 4 — effort M — risk med — category: containment
  Why: the mission says unprompted actions stay local, but a repo's own test or tool could call out, or open issues or push. Assumption: nothing enforces no-egress for the scout path.
  Done when: a scan under an egress-denied namespace passes, and a planted test that opens a socket is blocked and shown in the report.

- **Wild: inject a noisy detector canary to test the governor** — SECURITY — value 4 — effort M — risk low — category: meta-testing
  Why: the noise governor is only trusted if it has been seen muting something. Assumption: a deliberately bad detector (80% false positives) can run in shadow on a nightly scan.
  Done when: the canary is auto-muted within N scans and its mute is recorded, and a governor that fails to mute it fails the nightly gate.

- **Wild: write an obituary before each fix and skip on a match** — FEATURE — value 3 — effort M — risk med — category: prediction
  Why: fixes get reverted for reasons that were predictable at the start. Assumption: a one-line "this will be reverted because…" can be matched against past revert reasons in the ledger.
  Done when: a fix whose predicted obituary matches a past revert cause is held for review, and the match rate is logged.

- **Wild: simulate the repo's top reviewer on each proposed fix** — FEATURE — value 3 — effort L — risk med — category: review twin
  Why: scout fixes pass tests but fail review taste. Assumption: the top committer's past review comments are enough to predict objections. This is the per-repo cousin of the user-voice twin, and it is untested.
  Done when: each proposed diff carries a predicted objection list, and its objections are scored against the real review outcome over a month.

Next question: when the user returns to a morning full of lane results, which of the unprompted actions would they have wanted to be asked about first, and does anything record that ordering?
Next question: what happens to a half-finished lane when the machine suspends or the repo is force-pushed mid-scan?
