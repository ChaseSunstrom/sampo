# Brainstorm — lens: lead turns and context per turn

- **Gate lead context growth and cache busts on a replayed session in CI** — PERFORMANCE — value 4 — effort S — risk low — category: lead context
  Why: 740 of 747 cache busts in one session came from context edits (about 89.6M input-equivalent lost), and nothing in CI would catch a new one. Assumption: a recorded fixture session can be replayed offline to count prefix-hash changes.
  Done when: CI fails if a replayed fixture shows a prefix-hash change between turns with no logged reason, or median re-read rises more than 5% over the stored baseline.

- **Triage tool results with a small model before the lead reads them** — FEATURE — value 4 — effort M — risk med — category: lead turns
  Why: 19,273 of 20,934 turns were started by a tool result, each a full 130k re-read. Assumption: most of these are pass or fail echoes that never change the next call.
  Done when: on a labelled replay, a pure pass result no longer starts a lead turn, and no decision changes on the labelled turns that still reach the lead.

- **Deliver monitor events only when their state field changes** — PERFORMANCE — value 3 — effort S — risk low — category: lead wake-ups
  Why: 145 turns were started by a monitor event. Assumption: many of them repeat the last delivered state.
  Done when: a 24-hour monitor replay delivers no event whose state equals the previously delivered state.

- **Require independent reads in one tool-call block** — PERFORMANCE — value 3 — effort S — risk low — category: lead turns
  Why: each sequential tool call is a full re-read of the context. Assumption: the lead often issues reads that share no input, one per turn.
  Done when: a replayed lead session has zero consecutive turns whose calls share no input, and median turns per lane falls against the baseline.

- **Pin the lane brief as one hashed cached block** — PERFORMANCE — value 3 — effort S — risk low — category: context
  Why: assumption: the brief is re-sent inside later lead calls of the same lane instead of being held as a stable block.
  Done when: in the replay, the brief's bytes appear once per lane, and every later turn reports a cache read for that block.

- **Evict acted-on lead replies once their state change is on disk** — CLEAN — value 3 — effort M — risk med — category: context
  Why: lead outputs are pasted back into every later call. Assumption: once the state file holds a decision, the reply text adds nothing the next turn needs.
  Done when: after 50 replayed turns, context token count is within 15% of a state-only session that makes the same decisions.

- **Return file reads as diffs against the lead's last view** — FEATURE — value 3 — effort M — risk med — category: tool results
  Why: assumption: the lead re-reads files it has already seen in the same session, which the 10k tool-output share per call would show.
  Done when: a second read of an unchanged file in one session returns under 200 bytes plus a matching content hash.

- **Wild: Page the lead's context like virtual memory** — FEATURE — value 4 — effort L — risk high — category: context
  Why: wild. The 56k "other parts" and 223.6M of main thinking stay resident for the whole session, though most are not needed on any given turn.
  Done when: a 130k session keeps under 40k resident, and sampled replayed decision turns match the full-context decisions on at least 95% of cases.

- **Wild: Make each lead turn stateless from a state digest** — FEATURE — value 4 — effort L — risk high — category: lead turns
  Why: wild. The cost of a turn is the whole transcript; rebuilding a 2k digest plus the brief each turn leaves only the cached prefix as the big cost.
  Done when: replayed decisions match the transcript-based lead on at least 95% of turns, and median non-prefix input per turn falls below 10k.

- **Wild: Speak to the lead in a fixed token dictionary** — CLEAN — value 2 — effort S — risk low — category: lead replies
  Why: wild. Lead replies are long and re-read on every later call. Assumption: a fixed dictionary of lane ids and verbs cuts reply tokens by about half.
  Done when: a replayed set of lead replies encodes losslessly in under half the tokens, and the runner parses every encoded reply.

Next question: Do lead turns started by a tool result ever change the next tool call, or do they only echo a pass, and is there a recorded field that tells the two apart?
