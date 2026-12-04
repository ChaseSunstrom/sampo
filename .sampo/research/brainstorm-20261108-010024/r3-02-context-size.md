# Brainstorm — lens: context size

- **Trim the context when a session resumes after its cache has expired** — FEATURE — value 5 — effort M — risk med — category: cache economics
  Why: cache reads are about 70% of tokens and a session's first reply has a median 278k context. A session idle past the cache TTL re-pays for all of it. Assumption: a prompt-cache TTL of minutes applies to the user's plan.
  Done when: a resume after an idle gap longer than the TTL shows a one-line offer to restart from the ledger brief, and the offer is logged with its token delta.

- **Find sentences duplicated across resident sources** — CLEAN — value 4 — effort S — risk low — category: dedupe
  Why: rules, the steer digest, memory index, skill pointers and hook text overlap, and the pack shows near-identical steers (the lean and cold-read rules). Assumption: shingle overlap above ~40% is common.
  Done when: `sampo doctor` lists the top 10 duplicated spans across resident sources with bytes recoverable. Guard lines are marked exempt.

- **Shrink the brainstorm pack's own "ideas so far" list** — PERFORMANCE — value 4 — effort S — risk low — category: Sampo's own prompts
  Why: this pack carries several thousand idea titles, which each tool-less child re-reads, and many are near-duplicates (about ten phrasings of "ceiling register"). Every lens pays for them.
  Done when: the pack collapses ideas into clusters of "title × count + one example", stays under a set byte cap, and a test shows no cluster is dropped.

- **Cap turns per task kind alongside bytes** — FEATURE — value 4 — effort M — risk low — category: turns × context
  Why: cache-read cost is roughly turns × context, so a 40-turn task costs far more than the context alone suggests. Assumption: the transcripts give a per-kind median turn count.
  Done when: past the kind's p75 turn count, the drive prints one line ("turn 31, median 12; batch or hand to a calling card"), and the scorecard tracks turns-to-close.

- **Clear stale tool results inside the Smith loop** — FEATURE — value 4 — effort M — risk med — category: Smith / local models
  Why: Smith runs on small-window local models, and old tool outputs are the largest dead weight in a loop. Assumption: Smith owns its message list.
  Done when: tool results older than N turns are replaced by a one-line placeholder with a recall handle, and Smith's exam pass rate on the same scenarios doesn't drop.

- **Tag steers by area and keep only matching ones resident** — FEATURE — value 4 — effort M — risk med — category: steer digest
  Why: the standing-rules list runs to dozens of long entries injected as a digest, and most concern Genesis, the rename or the site, so they are irrelevant to a hooks task.
  Done when: the digest for a task on `plugin/hooks` holds only steers tagged for that area plus the guard and standing-intent set, others reachable by id, and a fixture proves no guard steer is ever omitted.

- **Make a first Read of a big file return an outline unless a range is given** — FEATURE — value 3 — effort M — risk med — category: tool-call shaping
  Why: whole-file reads of large modules are the commonest big result. `sampo map` already knows the symbols. Assumption: a PreToolUse deny with a hint is acceptable to Claude Code.
  Done when: a Read over N lines with no range gets a deny that carries the outline, and the follow-up ranged read succeeds. A bench shows added hook time stays under budget.

- **Route all hook output through one shared emitter with a byte cap** — CLEAN — value 3 — effort S — risk low — category: hook runtime
  Why: each hook currently decides its own output size, and lint only covers verbs. One emitter can cap, count and log overflow.
  Done when: no hook prints except through the emitter (static check), overflow lines appear in the context census, and Ward refusal text is exempt.

- **Race summariser prompts against replayed real sessions** — FEATURE — value 4 — effort L — risk low — category: compaction quality
  Why: the pack asks that guard survive compaction, but nothing compares summarisers. Assumption: sessions of 300k+ exist in the transcripts.
  Done when: for 5 real long sessions, each candidate summary is scored on facts needed by the next 10 turns plus guard-line retention, and the winner is shipped with its score.

- **wild — Keep a resume capsule updated at every task step** — FEATURE — value 5 — effort L — risk med — category: session lifecycle
  Why: if a ~5k-token capsule (brief, files touched, last result, next step) is always current in the ledger, compaction and cache-cold resumes become cheap restarts with nothing lost.
  Done when: killing a session mid-task and starting a fresh one from the capsule finishes the task, and the fresh session's first-reply context is under 30k.

- **wild — Require every new injected source to delete as many bytes as it adds** — CLEAN — value 3 — effort S — risk low — category: budget policy
  Why: ratchets only move down but still permit swaps in disguise. A zero-sum rule makes the cost of any addition visible.
  Done when: CI fails a change that raises total resident bytes without a named deletion in the same commit.

- **wild — Show the assistant's own narration as a share of context** — FEATURE — value 3 — effort S — risk low — category: output side
  Why: the model's long between-tool prose is re-read on every later turn. Assumption: it is a meaningful share (not measured in the pack).
  Done when: the census reports assistant-text bytes per session, and a prompt variant that trims narration is A/B tested for tokens-to-close and pass rate.

- **wild — Hold a nightly "starve the context" drill that checks guard first** — SECURITY — value 4 — effort M — risk low — category: guard intact
  Why: lean work risks quietly dropping guard text. Cut a session's context to 20% in priority order and see which rule breaks first.
  Done when: the drill outputs the order in which refusals fail, and the first failure is never a Ward rule.

Next question: what fraction of the 278k first-reply median comes from resumed or compacted sessions versus fresh ones, and does it differ by plan?
Next question: do headless Kalevala sessions inherit the full interactive hook and context set, and what do they cost per filed result?
