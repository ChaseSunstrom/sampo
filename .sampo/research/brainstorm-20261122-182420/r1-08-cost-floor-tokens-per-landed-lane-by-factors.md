# Brainstorm — lens: cost floor (tokens per landed lane, by factors)

- **Close already-true tasks at intake** — FEATURE — value 4 — effort S — risk low — category: intake
  Why: the dropped list shows 3 of 5 throwaway tasks were already met on trunk (T-4519, "already green on trunk", the already-met `--lock` message). Each still paid for a plan, a brief and a builder.
  Replaces: today criteria are only run after the build. Intake would run every `text :: verify cmd` against trunk HEAD first. All green closes the task with zero builder tokens. A mix of red and green produces a brief that lists only the red criteria.
  Done when: a task whose criteria all pass on HEAD closes with no builder launch, and the per-lane cost reader records 0 builder tokens for it.

- **Fan out the 7 review lenses on one cached prefix** — PERFORMANCE — value 4 — effort S — risk low — category: reviewers
  Why: reviewers use 293k tokens per lane, and each lens child re-sends the same diff with its own system prompt. Assumption: the 293k is mostly the diff and prompt repeated ~7 times.
  Replaces: 7 independent prompts. Instead each child gets a byte-identical prefix (system prompt + diff + shared context), with only the lens instruction last. The first child starts, and the other six launch after its first token so they hit the prompt cache at about 10% of the input price.
  Done when: reviewer dollar-cost per lane drops ≥50% with identical verdict text on a replayed 20-lane sample. I'd meter dollar-weighted cost, not raw tokens, since cache reads count as tokens.

- **Fold follow-ups into the unlanded parent lane** — CLEAN — value 4 — effort M — risk med — category: lane graph
  Why: T-6019→T-5987, T-6025→T-5968, T-6028→T-6011 and T-6031/32 are all follow-ups to fresh lanes. Each paid a full plan, brief and builder cold start, and each cost the user a message.
  Replaces: "review finding after accept → new task". The parent stays amendable until it lands, and findings and follow-ups become commits on the parent branch, resumed from its checkpoint.
  Done when: the share of landed lanes with a `follow-up to T-` parent within 48 h falls from today's baseline to under half of it.

- **Review a train once, not each lane** — PERFORMANCE — value 3 — effort M — risk med — category: review shape
  Why: 294 lanes landed in 78 trains, about 3.8 lanes per train, and neighbouring lanes touch the same hot modules. Today each lane's reviewers re-read those modules.
  Replaces: per-lane reviewer children with one reviewer session per train window, with findings tagged by lane. It also catches cross-lane interaction before the land does.
  Done when: reviewer tokens per lane drop ≥35% on a 2-week A/B with no rise in post-merge red reverts.

- **Dedupe reads with a per-session read ledger** — PERFORMANCE — value 4 — effort S — risk low — category: tool results
  Why: builders use 778k tokens per lane, and agents re-read the same large modules (229 modules, some over 2000 lines) several times in one session. The hooks already see every tool call.
  Replaces: stateless Read results. The hook keeps a content-hash ledger per session and returns "unchanged since turn N, hash H" or only the changed hunks. This differs from generic tool-result dieting because it is stateful.
  Done when: repeated-read bytes per builder session drop ≥70% and first-pass rate does not fall.

- **Split every builder into explore → edit with a context reset** — FEATURE — value 5 — effort M — risk med — category: builder shape
  Why: cache-read cost grows with turns × context. A builder that explores, edits and tests in one 778k-token session pays for its exploration on every later turn.
  Replaces: the single long builder session. A Haiku explorer writes a ≤3k-token working-set note (symbols, line ranges, test names). A fresh Sonnet editor starts from the brief plus that note, and a script runs the verify.
  Done when: median builder tokens per lane ≤400k at equal or better first-pass rate on 50 lanes.

- **Convoy small disjoint lanes through one builder session** — FEATURE — value 3 — effort M — risk med — category: scheduling
  Why: the fixed overhead (brief, repo orientation, system prompt) is paid once per lane, and many lanes are tiny.
  Replaces: one builder per lane. The scheduler packs 3–4 file-disjoint lanes with ≤8k-char briefs into one session. Each lane still gets its own branch, evidence and review.
  Done when: builder tokens per lane for convoy lanes are ≤55% of solo lanes, with per-lane commits intact.

- **Split any brief over 8k chars into a lane chain** — FEATURE — value 4 — effort M — risk low — category: planning
  Why: briefs ≤8k chars land first time 93% of the time, and briefs >16k only 48%. That is a measured cliff, not a tweak.
  Replaces: the lead writing whatever size the plan needs. A planner stage must decompose into sequential lanes, each ≤8k chars, linked by the dependency ledger.
  Done when: the share of lanes with briefs >8k chars falls below 5%, and review rounds per lane fall from 1.64.

- **Race the cheapest builders on small lanes (wild)** — FEATURE — value 3 — effort M — risk med — category: model tiering
  Why: assumption: the Haiku and free local-model runtimes are priced low enough that two parallel attempts on a ≤8k-char lane cost less than one Sonnet attempt plus its fix round.
  Replaces: choosing one builder. A local 27B/35B and Haiku start together, the first branch to pass its verify and a self-review wins, and the other is killed.
  Done when: on 50 lanes, the cost per landed lane is lower than Sonnet-only, or the idea is killed.

- **Replay the cheapest past lane as a trace (wild)** — FEATURE — value 5 — effort L — risk med — category: learned procedures
  Why: 123 cards exist but only 13 were ever used (11%), because humans wrote them. 390 lanes a week already leave tool-call traces.
  Replaces: hand-authored cards. The cheapest accepted lane per task class is stored as a parameterized edit trace. A new lane of that class replays it, and the model repairs only the steps that diverge.
  Done when: the top 5 repeating task classes land at ≤150k builder tokens at the same pass rate.

- **Send off-path model work through the Batch API (wild)** — PERFORMANCE — value 3 — effort M — risk med — category: pricing
  Why: lesson writing, docs-impact drafting, bisect analysis and card growth are not on the critical path. Assumption: the Batch API's ~50% discount is reachable from headless runs.
  Replaces: synchronous `claude -p` for off-path jobs, queued and submitted in hourly batches.
  Done when: ≥25% of daily non-lead tokens are billed through batch, with no stage on the 67.5 min path moved to it.

- **Pay a bonus for net-negative diffs (wild)** — FEATURE — value 3 — effort M — risk med — category: codebase size
  Why: 197k lines make every builder and reviewer context larger. The Do-less option exists in plans but is never rewarded.
  Replaces: plans where Do-less is only an option. A deleter lane proposes dead-code and duplicate removals per touched module, and the cost ratchet credits net-removed lines.
  Done when: the touched-module line count falls ≥3% in 30 days, with median builder reads per lane down.

Next question: Of the 1.5M tokens per lane, how many are cache reads, cache writes, fresh input and output, and what does the dollar split look like by role?
Next question: Which lane classes cover 60% of the volume (294 a day), and what is the first-pass rate and cost distribution of each?
