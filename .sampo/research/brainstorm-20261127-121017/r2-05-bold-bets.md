# Brainstorm — lens: bold bets

- **Spend a daily attention budget on decisions only** — FEATURE — value 5 — effort M — risk low — category: lead turns
  Why: the pack names fewer lead turns as the main lever, and 100 items wait at the pilot stage while the lead reads logs by hand. Assumption: a cap on user-facing messages per day forces every message to carry a decision or a landed fact.
  Done when: replaying the last 7 days of lead messages shows no day over the cap, and every message either asks for a decision or reports a landed change.

- **Land a lane's first blocker as a question with two pre-computed answers** — FEATURE — value 4 — effort M — risk low — category: unblocking
  Why: T-7386 is blocked on a missing NUMBERS line with no prompt back to its builder (cause F). Assumption: a stuck lane needs one answer, not a new lead turn.
  Done when: a lane with an empty NUMBERS line produces one card with two options and resumes on either choice without a lead message.

- **Rewind a lane to its last green tip with one command** — FEATURE — value 3 — effort S — risk low — category: recovery
  Why: 22 dirty lanes are never taken back (cause B), and resume_cause only matches a text string. Assumption: a green tip exists for most failing lanes.
  Done when: a lane with three failing commits rewinds to its last green commit and its suite passes there.

- **Harvest unfiled asks from session transcripts into the inbox** — FEATURE — value 4 — effort M — risk med — category: capture
  Why: the pack's own asks list shows requests such as "Run the queue runner 16 wide" that were dropped or steered, and the user had to repeat them. Assumption: transcripts hold the asks, and the scan stays local.
  Done when: a transcript with five asks, two already filed, yields exactly three inbox items each linked to its source line, and nothing leaves the machine.

- **Let idle machines on the LAN borrow lanes under signed receipts** — FEATURE — value 3 — effort L — risk high — category: fleet
  Why: the pack mentions moving the suite to the LAN box, but builders still run on one machine. Assumption: a second machine can build a lane without holding trunk keys.
  Done when: a lane signed by the owner's key lands from the second machine, and an unsigned lane is refused.

- **Publish a live landing ledger on the public site** — FEATURE — value 3 — effort M — risk med — category: transparency
  Why: the lead measured builder-done to trunk at a median of 39.97 h and p90 136 h, and users can't see this. Assumption: the owner wants it public after the redaction check.
  Done when: the site page shows the last 50 landings with cycle times, and a leak check on the outgoing page finds no private text.

- **Hold a lane past its deadline behind a dark flag with a rollback receipt** — FEATURE — value 3 — effort M — risk high — category: release
  Why: lanes sit held for days, and the pack's "land optimistically" ideas have no safe escape hatch. Assumption: trunk can run a feature flag with a reversible land.
  Done when: a flagged lane lands dark, and rollback restores trunk byte-identical to the state before the land.

- **Run a weekly sealed-bid auction for lane priority, paid in attention budget** — FEATURE — value 3 — effort M — risk med — category: scheduling
  Why: the pack asks for lanes to be ordered by value, but no idea prices priority. Assumption: the user will spend budget on the lanes that matter most to them.
  Done when: five lanes with bids allocate in bid order, and the top-bid lane lands first in the run log.

- **Wild: Give each stuck lane a courtroom case file argued by two local models** — FEATURE — value 2 — effort M — risk low — category: triage
  Why: wild. Assumption: a prosecutor and defence model argue the stuck lane's evidence, and the judge's summary is what the user reads.
  Done when: a stuck lane produces a one-page case file with both arguments and a verdict, and the verdict cites a log line.

- **Wild: Pulse the Board as a sound-free ambient glow across the room** — FEATURE — value 2 — effort S — risk low — category: delight
  Why: wild. Assumption: the user glances at a second screen while working, and one colour can show landing health.
  Done when: the glow turns amber within one minute of a landing flatline and returns to green after the next land.

- **Wild: Pay a bounty in lane credit to whoever finds a failing test** — FEATURE — value 2 — effort M — risk med — category: quality
  Why: wild. Assumption: finding failing tests earns credit, which can buy a faster lane.
  Done when: a newly failing test pays a credit to its finder, and the credit appears on that lane's receipt.

Next question: Which of the user's transcripts are safe to scan for unfiled asks, and where does that consent live?
Next question: What would the owner count as a landing that is "too late", so the dark-flag and auction ideas have a real threshold?
