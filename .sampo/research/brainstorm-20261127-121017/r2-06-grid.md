# Brainstorm — lens: grid

- **Restart the runner without killing live builders** — FIX — value 5 — effort M — risk med — category: unattended safety
  Why: evidence: the runner's exit kills every live builder when a land holds the project lock past 5 s (T-7195). Cell: unattended run × unsafe.
  Done when: sending SIGTERM to the runner leaves builder processes alive, and the next runner pass adopts them, shown by a kill test on a fixture lane.

- **Resume orphaned lanes without a lead turn** — FIX — value 5 — effort S — risk low — category: unattended recovery
  Why: evidence: 18 lanes sat 'building' for 5 to 475 h after their builder died. Cell: unattended run × missing.
  Done when: a lane whose builder pid is dead is relaunched within one runner pass, proven by killing a fixture builder.

- **Have the pilot file its own findings as tasks** — FEATURE — value 5 — effort M — risk low — category: capture
  Why: evidence: the lead found causes A to F by reading logs hours or days later. Cell: pilot agent × slow.
  Done when: a refused lane creates exactly one deduped discovered task with its evidence line, checked by refusing the same fixture lane twice.

- **Label tool-denied lenses as blocked, not as changes needed** — FIX — value 5 — effort S — risk low — category: wrong verdicts
  Why: evidence: lens reviewers are denied Read and Grep outside allowed dirs, and the cheap lens then fails closed as 'changes needed' (T-6296). Cell: reviewer agent × wrong.
  Done when: a fixture lens with denied tools reports 'blocked: tool access', and the lane is not sent to exception.

- **Match changes-needed reasons by structured code, not text** — FIX — value 4 — effort M — risk low — category: resume logic
  Why: evidence: 8 lanes whose reason reads 'changes needed … after N fix round' miss resume_cause's string match. Cell: runner × wrong.
  Done when: every reason variant in a fixture table maps to the same resume cause.

- **Snapshot dirty worktrees into a WIP commit and resume them** — FEATURE — value 4 — effort M — risk med — category: missing recovery
  Why: evidence: 22 lanes with uncommitted files are never taken back. Cell: builder agent × missing.
  Done when: a dirty fixture lane becomes a WIP commit, and its next pass runs the builder against that commit.

- **Retry refused closes when their cause clears** — FEATURE — value 4 — effort S — risk low — category: slow closes
  Why: evidence: 26 refused closes were never retried after the cause went away. Cell: lead agent × slow.
  Done when: fixing a missing close field triggers the retry on the next pass with no lead turn.

- **Send an empty NUMBERS line back to its builder** — FIX — value 4 — effort S — risk low — category: builder hand-off
  Why: evidence: T-7386 blocks on an empty NUMBERS line with no prompt back to the builder. Cell: builder agent × unclear.
  Done when: a hot-path lane with an empty NUMBERS line gets a builder task within one pass, shown on a fixture lane.

- **Alarm within minutes when lanes pile up** — FEATURE — value 4 — effort S — risk low — category: alerting
  Why: evidence: 53 lanes returned and not landed, 16 parked past 2 h, and nothing fired. Cell: unattended run × slow.
  Done when: five parked fixture lanes produce one alarm within one tick, and a repeat inside 30 min becomes a digest line.

- **Show "waiting on you" only when it is true** — FIX — value 4 — effort S — risk low — category: unclear state
  Why: evidence: the user has to know when a decision is theirs, and a false prompt is noise. Cell: web Board × unclear.
  Done when: a fixture with no user action renders no banner, and one with a pending decision renders exactly one.

- **Replace three log files with one lane event journal** — CLEAN — value 4 — effort M — risk low — category: observability
  Why: evidence: run-foreman, land.log and pilot.log each hold part of one lane's story. Cell: CLI × unclear.
  Done when: one command prints a lane's full history from one file.

- **Approve or hold from a read-only phone view** — FEATURE — value 3 — effort M — risk med — category: remote surface
  Why: assumption: the lead's turns are the main cost, and a phone is the surface the user is away from. Cell: web Board × missing. Outward actions need a confirmation step.
  Done when: a phone-width page lists the pending decisions and writes a hold, and the write is tested in a mobile viewport.

- **Wild: a dead-man switch on the landing timer** — FEATURE — value 3 — effort S — risk low — category: watching the watchers
  Why: wild; assumption: a landing timer can stop silently. Cell: unattended run × unsafe.
  Done when: stopping the landing timer for 30 min sends one page.

- **Wild: the runner writes a postmortem when a pile-up clears** — FEATURE — value 3 — effort S — risk low — category: unattended reporting
  Why: wild; the pack has no postmortem path, so the cause is inferred from the pile-up figures. Cell: runner × unclear.
  Done when: a cleared fixture pile-up writes one Board entry naming the cause and the lanes it touched.

- **Wild: a Board one-line status read aloud** — FEATURE — value 2 — effort S — risk low — category: voice surface
  Why: wild; assumption: the user away from the screen would take a spoken state. Cell: voice × unclear.
  Done when: the spoken line matches the Board's headline on five fixture states.

Empty cells: voice and mobile have no pack evidence beyond the wild ideas. The CLI × unsafe and reviewer × unsafe cells have no logged example in the pack, so I did not invent one. Those are the cells the next brainstorm should fill with evidence.

Next question: Which of these cells (wrong, unsafe) has a logged example in the user's sessions, since most of the pack's evidence is slow or missing?
Next question: Does anyone besides the lead ever read the Board, and does the user ever act on it from a phone?
