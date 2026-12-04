# Brainstorm — lens: self-modification

- **Replay the user's own history through every self-edit** — FEATURE — value 5 — effort M — risk low — category: user value
  Why: assumption: the user rarely reads self-edit diffs, but they notice a changed answer immediately. They also keep asking for "pre-draft my pushback" and "what did you stop doing".
  Done when: a self-edit that touches hooks or context emits a receipt showing 3 real past prompts or commands with before/after hook output, and the receipt is absent only if all outputs are byte-identical.

- **Earn autonomy from the revert rate** — FEATURE — value 5 — effort M — risk med — category: governance
  Why: the "tower advances itself" and "never interrupt" steers give the tower wide latitude, but nothing ties that latitude to how often its edits were undone. Assumption: reverts are detectable from git.
  Done when: two reverted or hand-fixed self-edits in 7 days drop the tower from "merge" to "propose only" for core areas, `sampo doctor` shows the current rung, and a clean week restores it. A test replays a ledger and checks both transitions.

- **Turn a repeated correction into a drafted patch** — FEATURE — value 5 — effort M — risk med — category: user value
  Why: the steers say every steer becomes a rule plus a check. Code-level fixes stop at a rule file, and "also"-style follow-ups keep recurring in the asks.
  Done when: the second time a correction matches a stored one (embedding or lexical), a lane opens with a failing test and a ≤20-line patch, and the user sees one line to accept or reject.

- **Cap an edit's scope by where its idea came from** — SECURITY — value 4 — effort M — risk low — category: injection
  Why: Kalevala sessions read research notes, web pages and tool output. A self-edit rationale that cites tainted text could steer a guard edit. Assumption: idea provenance is recorded on the brief.
  Done when: a brief whose cited sources include a tool result or web page cannot declare Ward, hook-wiring or `plugin/rules` paths, and a fixture brief citing a planted note is refused at merge-train entry.

- **Make `sampo update` refuse history rewrites, rollbacks and unsigned tips** — SECURITY — value 4 — effort S — risk low — category: supply chain
  Why: T-3874 added automatic daily updates. A force-pushed or older origin tip would be applied to every machine without notice.
  Done when: updating to a non-fast-forward, older or unsigned tip exits non-zero with one reason line, and a test with a rewound bare remote proves it.

- **Verify a user-signed guard manifest once per session** — SECURITY — value 4 — effort M — risk med — category: guard integrity
  Why: the Ward's source can be edited by the same system it judges. The p95 hook bar rules out hashing on every hook. Assumption: an ssh-keygen signature is acceptable as the signing mechanism.
  Done when: SessionStart hashes the guard files against a manifest signed with the user's key, using a stat fast path that adds under 5 ms, and a tampered Ward file makes the session start in a visible "guard unverified" state.

- **Anchor the self-edit ledger where lanes can't write** — SECURITY — value 4 — effort M — risk low — category: audit
  Why: lanes and Kalevala sessions can currently touch the same state tree they are audited from. Assumption: that includes the ledger.
  Done when: each self-edit appends a hash-chained entry (task, tree hash, reviewer verdict, predicted effect) to a store with owner-only write, and a lane process attempting to modify or truncate it fails in a test.

- **Remember reverted self-edits and block near-duplicate re-proposals** — FEATURE — value 4 — effort S — risk low — category: learning
  Why: the open question about not re-proposing a lost upgrade has no answer in the pack. The tower's "failed spike gets 2+ approaches" rule needs a way to tell "different" from "the same again".
  Done when: a new self-edit brief with high similarity to a reverted diff must cite what differs, or it is held, and a test re-submits a reverted diff and sees it held.

- **Flag suite-wide assertion loss in any self-edit** — SECURITY — value 3 — effort S — risk low — category: test integrity
  Why: leanness work can pass by deleting or skipping tests. Assumption: the existing assertion-count ratchet covers only guard tests.
  Done when: a diff that lowers total assertions, adds skips or loosens a `timeout`/bench constant is held for a second review unless the brief names it, and a fixture diff proves the hold.

- **Weekly self-change digest, silent unless something user-visible moved** — FEATURE — value 3 — effort S — risk low — category: legibility
  Why: assumption: the user wants less noise, not more, which fits the "never interrupt" steer.
  Done when: one paragraph a week lists only edits that changed hook output, injected bytes or a verb's default, and a week with none produces no message.

- **Gate self-edits on answering "why did you change this?"** — FEATURE — value 4 — effort M — risk low — category: user value — wild
  Why: assumption: a model can predict the user's likeliest question from their message history.
  Done when: the edit receipt contains a ≤2-line answer to a generated user-voice question, and a vague or contradictory answer fails a cold read.

- **Run overnight mutant siblings scored on the user's last day** — FEATURE — value 4 — effort L — risk med — category: evolution — wild
  Why: the standing "recursively self-improves" steer plus idle GPU. Assumption: a replay of one day of real hook traffic is a usable fitness test.
  Done when: nightly, N mutant builds of the hot path run against a scrubbed replay, the winner beats baseline on latency or bytes with identical Ward verdicts, and it appears as a proposal, never auto-merged.

- **Require two lineages to co-sign guard-adjacent edits** — SECURITY — value 4 — effort L — risk med — category: governance — wild
  Why: a self-edit judged only by its own descendants can drift together with its judge. A frozen seed lineage could hold the second key.
  Done when: a Ward or hook-wiring edit merges only with a verdict from a frozen build, and a seeded weakening diff approved by the live reviewer but refused by the frozen one is blocked.

- **Let the user spectate and pause a self-editing session** — FEATURE — value 3 — effort M — risk low — category: transparency — wild
  Why: the steer to publish work in progress, plus the live page already serving.
  Done when: a Kalevala session editing a core area streams its tool calls to the live page with a pause control that halts the next tool call.

Next question: What fraction of self-edits in the last month would have changed a hook's output on the user's own real prompts, and is any record kept to measure that?
Next question: Who or what judges a self-edit to the self-edit machinery itself (Kalevala, the merge train), given that the reviewers run on code those edits change?
