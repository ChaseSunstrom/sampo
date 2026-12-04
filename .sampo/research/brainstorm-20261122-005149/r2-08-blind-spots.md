# Brainstorm — lens: blind spots

- **Build a "missed-ask" regression test for every brainstorm** — FIX — 5 — M — med — blind spots
  Why: the pack's "What earlier brainstorms missed" lists eight asks (T-5683, T-5684, T-5686–5704, T-5718–5720) that users had to type. The question a brainstorm should have asked: "which recurring user phrases are *not* yet a named capability?" Now: run the user's own words through a tool-less child that files a task for each phrase with no matching verb. Else missing: a "would a verb catch this" tag on every red-trunk and drop.
  Done when: `sampo why <user-phrase>` returns the owning task, and a nightly sweep files a task for any phrase in the last 30 days with no match.

- **Turn every "dropped" request into a spec for what NOT to build** — FEATURE — 4 — S — low — blind spots
  Why: the user dropped six requests (e.g., "run.py fails a named module that -k matches nothing," T-5064 throwaway). The unasked question: "which of these are by-design failures we should *document*, not fix?" Now: create a `not-yet.md` entry per drop with the design rationale. Else missing: a "dropped" section in `sampo doctor` that warns if a drop was a real bug.
  Done when: each drop has a `not-yet.md` entry; `sampo doctor` lists drops with a "by-design" or "bug" tag.

- **Predict trunk red before accept, not after** — FIX — 5 — M — med — blind spots
  Why: T-5718 blocks closes T-3265, T-3510 on a missing `select.md` line. The unasked question: "which lane's *pre-accept* check would have caught the missing file?" Now: run a pre-accept "select.md completeness" card. Else missing: predict every "Landed: no GIANT task recorded" class before the merge train.
  Done when: a lane with an incomplete `select.md` is refused at accept with the missing line named, not discovered at close.

- **Auto-file cross-task blockers as their own tasks** — FEATURE — 5 — S — low — blind spots
  Why: T-5718 (trunk red) blocks two closes, but no task exists *for* the trunk red. The unasked question: "when a blocker has no owner, who files it?" Now: a hook that creates a `FIX S` task for any red-trunk or missing-file class. Else missing: auto-file when a "missing hook or MCP exposure" (from the earlier-brainstorms-left questions) is detected.
  Done when: a red trunk with no open task spawns one within one hook cycle; `sampo doctor` lists "blockers without owners" as zero.

- **Make "no-lead" a conformance suite, not a goal** — WILD — 5 — L — high — blind spots
  Why: the mission says "lead makes near-zero tool calls," but the unasked question is: "how do we *prove* it?" Now: record the lead's current tool calls as the baseline, then run a "no-lead drill" where the lead's tool calls are forbidden and the pipeline must still close a task. Else missing: a "would a hook / MCP / card have caught this" post-mortem tag on every failed drill.
  Done when: `sampo run --auto --no-lead` closes a S-sized task end-to-end with zero lead tool calls, and a regression test fails if any lead call is logged.

- **Recover the user's hand-baseline as the first measured unit** — FIX — 5 — M — med — blind spots
  Why: the earlier-brainstorms-left questions ask "which card calls would a Claude session have made by hand?" and "what is the minimal sample size?" The unasked question: "what is the *baseline* for 'saved turns'?" Now: record the lead's pre-automation sessions as the hand-baseline; every "saved N" claim must reference it. Else missing: a "card or hand" receipt on every close that shows the hand-done equivalent.
  Done when: every "saved N turns" in a receipt links to a hand-baseline transcript; `sampo doctor` flags any receipt without one.

- **Treat the state folder and ledgers as a growth-bounded, secret-scanned store** — SECURITY — 4 — M — med — blind spots
  Why: the pack shows `requests.jsonl` written unredacted (T-5687), and the state folder grows (2836 files in `.sampo/research/`). The unasked question: "what happens when a secret or a poisoned card description lands in the state folder?" Now: scan the state folder for secrets and untrusted text at every session start; gate writes into it. Else missing: a "state-folder integrity check" as a doctor failure, and a "fence card catalogue against a poisoned card description" check.
  Done when: `sampo doctor` fails if any file in `.sampo/` matches a secret pattern or an untrusted-text sink; a redacted `requests.jsonl` is the only write path.

- **Add a "would a card / hook / MCP have caught this" tag to every miss** — WILD — 4 — S — low — blind spots
  Why: the pack's "What earlier brainstorms missed" is a list of asks that *should* have been caught by an existing capability (a hook, a card, an MCP exposure). The unasked question: "for each miss, which *existing* surface would have fired if it had been wired?" Now: tag each miss with the surface (card, hook, MCP) that would have caught it. Else missing: a "missed-offer" ledger that tunes the nudge hook's ranking.
  Done when: every entry in "What earlier brainstorms missed" has a `caught-by: <surface>` tag; `sampo doctor` prints the missed-offer ledger.

- **Run a "no-card Friday" drill to measure true lift** — WILD — 4 — M — med — blind spots
  Why: the pack is saturated with card ideas, but the unasked question is: "how do we know a card *helps* vs. just *exists*?" Now: randomly withhold cards from one lane per week and compare saved turns, pass rate, and cost. Else missing: a "card on vs. off" receipt on every close, and an auto-retire rule for cards that lose the duel.
  Done when: a weekly drill log exists with per-card lift; `sampo doctor` flags any card whose 4-week lift is negative.

- **Make the lead a 5-token model, not Claude** — WILD — 5 — L — high — blind spots
  Why: the mission says "lead makes near-zero tool calls," but the unasked question is: "does the lead need to be *big* at all?" Now: replace the lead with a tiny local router that picks the chore, model, and tier; Claude only sees exceptions. Else missing: a "lead cost" meter on the Board, and a "lead context" cap that fails if the lead's context exceeds 5k tokens.
  Done when: the lead's context is ≤5k tokens, its model is a local jarvis, and `sampo doctor` fails if a Claude model is spawned for a chore that a local model could do.

- **Give every "missing capability" a named owner, not just a task** — CLEAN — 4 — S — low — blind spots
  Why: the capability-gap board (from earlier ideas) files tasks, but the unasked question is: "who *owns* the gap if the task is deferred?" Now: every gap on the board has an owner (a lane, a card, a hook) and a re-check date. Else missing: a "gap owner" field in `sampo doctor`, and a "no owner" failure.
  Done when: every row in the capability-gap board has an owner and a re-check date; `sampo doctor` fails if any gap has no owner.

- **Turn the user's corrections into a "never again" deck** — WILD — 4 — M — med — blind spots
  Why: the user's drops and corrections (e.g., "run.py fails a named module that -k matches nothing," T-5064) are a pattern: the user had to explain a by-design failure. The unasked question: "which corrections are *recurring* and should become a card or a hook?" Now: mine the user's corrections for repeated patterns; file a card request for each. Else missing: a "correction → card" pipeline with a "never again" receipt.
  Done when: every recurring correction (3+ instances) has a card or hook; `sampo doctor` lists "never again" items with their owner.

- **Predict which of the user's next asks would be a card** — FEATURE — 4 — M — med — blind spots
  Why: the earlier-brainstorms-left questions ask "which of the card calls in a real session path would a big model actually choose unprompted?" The unasked question: "can we *predict* the next ask before the user types it?" Now: use the user's ask history to draft a card for the most likely next ask. Else missing: a "predicted ask" field in `sampo next`, and a "prediction hit rate" metric.
  Done when: `sampo next` shows a "predicted next ask" with a confidence score; a monthly report shows the prediction hit rate.

- **Make "run X by hand" a lint error in any message Sampo prints** — FIX — 4 — S — low — blind spots
  Why: the pack's "What earlier brainstorms missed" includes T-5704 ("process cost scales with risk"), which the user had to explain by hand. The unasked question: "which messages *ask* the user to do something by hand?" Now: lint every message for "run X by hand" and fail the build if one is found. Else missing: a "hand-done" tag on every message that requires user action.
  Done when: `sampo doctor` fails if any printed message contains "run" + a verb without a card or hook reference.

- **Add a "state token" that survives compaction** — WILD — 5 — M — med — blind spots
  Why: the pack shows the lead re-reading ~180k context every turn. The unasked question: "can the lead's state be *compressed* into a token that survives compaction?" Now: write a 5k-token state token at every compaction; the lead reads only the token, not the full context. Else missing: a "state token" field in `sampo why`, and a "token drift" check that fails if the token and the actual state diverge.
  Done when: after a compaction, the lead's next tool call uses the state token, not the full context; `sampo doctor` verifies the token matches the actual state.
