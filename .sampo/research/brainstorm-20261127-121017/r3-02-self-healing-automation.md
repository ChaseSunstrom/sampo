# Brainstorm — lens: self-healing automation

- **Re-register hooks the host silently dropped** — FIX — value 4 — effort S — risk low — category: hooks
  Why: assumption: a Claude Code update can drop plugin hook entries, and nothing re-checks the settings file at session start. The pack's "mod silently didn't load or only half loaded" points the same way.
  Done when: deleting one Sampo hook entry from a test settings file and starting a session restores that entry, and the receipt names it.

- **Put a circuit breaker on every healer** — FEATURE — value 4 — effort S — risk low — category: reliability
  Why: the lane recovery cap (`RECOVERIES_MAX = 2`) protects lanes but not the healers. A healer that fires again and again on one signature can loop and burn turns.
  Done when: a healer that fires 3 times in 10 minutes on the same signature disables itself, files one task, and a test confirms its 4th call does not run.

- **Auto-prune under disk pressure, oldest merged first, with a receipt** — FEATURE — value 3 — effort M — risk med — category: resources
  Why: assumption: long runs fill worktrees, logs and caches. Existing cleanup is per lane and is not triggered by free space.
  Done when: with the threshold lowered in a test, the oldest merged worktree is removed, the receipt lists bytes freed, and no live lane is touched.

- **Regenerate generated files on conflict instead of refusing** — FIX — value 4 — effort S — risk med — category: land
  Why: assumption: some conflicts land on generated files (indexes, changelogs, lockfiles). Those currently wait for a lead turn, which is the main cost the pack names.
  Done when: a lane whose only conflict is a generated file lands after a regeneration step, with no lead turn and a line saying what was regenerated.

- **Rebuild the toolchain in a clean env before blaming a lane** — FIX — value 4 — effort M — risk low — category: verify
  Why: assumption: some red verifies come from a dependency version change, not the lane's code. "Fingerprint toolchain and pause on drift" pauses; this heals by rebuilding once and retrying.
  Done when: a lane red only from a changed dependency goes green after the rebuild and is marked "healed: rebuilt env", while a lane red from its own code still fails.

- **Quarantine flaky tests and rerun them alone** — FEATURE — value 4 — effort M — risk med — category: testing
  Why: assumption: flakes cause red trunk and some refusals. A test that fails then passes on reruns is currently treated the same as a real failure.
  Done when: a test that passes on two reruns after one failure is marked flaky, the lane lands, and a flake task with the seed is filed.

- **Restore each state file from its last good copy on parse failure** — FIX — value 4 — effort S — risk low — category: state
  Why: assumption: a truncated or corrupt JSON state file stops the runner or the Board. Keeping one last-known-good copy per file costs little.
  Done when: truncating a state file to half its bytes makes the next read restore the last good copy and log one receipt.

- **Pin the plugin to the last host version that passed the canary** — FEATURE — value 3 — effort M — risk med — category: compatibility
  Why: "Canary the next Claude Code release" detects a break, but nothing rolls the installed plugin back once a host update breaks it.
  Done when: a fixture host version marked bad makes the installer choose the previous passing plugin release, and `fm doctor` reports the pin.

- **Wild: Hot-restart only the failing stage and keep the lead's cache warm** — FEATURE — value 4 — effort M — risk med — category: recovery
  Why: wild: a broken stage is restarted alone, with its inputs replayed from the lane journal, so the lead's prompt prefix never goes cold and no whole-pipeline restart is needed.
  Done when: killing one stage mid-lane resumes it from its last checkpoint, and the lead's cache hit rate in the test run does not drop.

- **Wild: Paint healed scars across the code map** — FEATURE — value 3 — effort M — risk low — category: visibility
  Why: wild: each auto-repair leaves a faint mark on the files it touched, so the Board shows where the factory keeps healing and which areas need attention.
  Done when: a repaired file shows a scar on the map with a link to its receipt, and a file never repaired shows none.

- **Wild: Borrow a verified stage output from a sibling lane when footprints match** — FEATURE — value 3 — effort L — risk high — category: reuse
  Why: wild: when a lane's stage is broken and a sibling lane has the same footprint and a passing result, the sibling's output is offered as a candidate, and only the same tests may accept it.
  Done when: a broken stage with a matching sibling lands only after the same test set passes on the borrowed output, and a footprint mismatch refuses the borrow.

Next question: Which healer already logs a success, so that a healer which quietly does nothing can be told apart from one that repaired something?
Next question: Which failure classes recur often enough each month that a healer's saved lead turns can be measured against what it costs to run?
