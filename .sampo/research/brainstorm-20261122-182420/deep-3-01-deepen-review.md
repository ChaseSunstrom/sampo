# Brainstorm — lens: deepen: review

- **Make findings typed records, not prose** — FIX — value 5 — effort M — risk low — category: review schema
  Why: the T-6028 and T-6011 parse bugs lost every pilot verdict for hours because two prompts asked for different formats. The pilot's `{lanes:[…]}` also never matched pilotsig's `{tid,outcome}`. Reviewers write findings through one schema (`id, lens, class, file:line, severity, patch?, check?`) into a per-lane finding ledger. Prose is never parsed. The same ledger gives truthful round counts. This replaces `auditrun.parse`, `CLOSING` and `_REVIEW_OUT`.
  Done when: a fuzzed reviewer reply (duplicate headers, missing sections, trailing prose) produces either a valid ledger entry or an explicit refuse, and never "no JSON answer".

- **Make findings carry patches and fix them with no builder turn** — FEATURE — value 5 — effort L — risk med — category: fix rounds
  Why: today the lead relays findings back by SendMessage, which costs lead turns, and the resumed builder carries about 778k of context. A reviewer emits a unified diff plus the check that fails without it. The pilot applies it to the lane's worktree and runs the check. Only patches that don't apply go to a cold Haiku fixer holding the failing check and a file slice. This replaces the relay, the resumed builder and T-5707's session handoff.
  Done when: on a replay of 30 historical changes-needed lanes, at least 60% reach green with zero lead turns and zero builder resumes.

- **Turn every finding into a permanent pre-review check** — FEATURE — value 5 — effort L — risk med — category: review-as-code
  Why: review rounds are 1.64 and reviewers repeat classes (credential link roots, fail-open fallbacks, state writes). Each accepted finding's `class` plus `check` is promoted into a repo-local lint or test corpus. The builder's commit hook runs the corpus, so the class is caught before a reviewer reads the diff. This is class-sweep done as code. It replaces reviewer re-discovery and shrinks the reviewer's job each week.
  Done when: the share of round-1 findings that match an existing corpus class falls below 10%, and mean rounds per lane drops under 1.3.

- **Stream review at each criterion commit** — PERFORMANCE — value 4 — effort M — risk med — category: pipeline shape
  Why: done→landed is a median of 67.5 min, and the reviewers start only when the builder returns. The builder commits per criterion, and a cached-diff reviewer session reviews each delta as it arrives. A finding is fed back into the builder's own next turn as a hook message. This replaces the post-return review phase with a rolling one.
  Done when: median builder-return→verdict is under 3 min on 50 lanes, with round-1 findings caught before the builder returns.

- **Gate reviews with a content-addressed attestation** — PERFORMANCE — value 5 — effort M — risk med — category: attestation
  Why: no push to main for 2 days, because each ship spent about 66 min re-judging 20 commits in the push hold. Review verdicts are keyed by `tree-hash + lens-set + policy-version`. Accept writes the attestation, and the train, verify and ship only check that it exists and still matches. This replaces re-judging and extends T-6031's memo into the system's single source of truth.
  Done when: a ship's hold phase takes under 2 min with 20 attested direct commits, and a changed tree invalidates its attestation.

- **Route by risk tier and skip review where gates suffice** — FEATURE — value 5 — effort M — risk med — category: routing
  Why: briefs ≤8k chars land first time 93% of the time, so most diffs don't need seven lenses. Tier 0 (docs, tests-only, no guard paths) gets deterministic gates only. Tier 1 gets one combined-lens small-model pass. Tier 2 (hooks, guards, credentials, one-way steps) gets the full panel with the adversary lens in round 1. Tier is computed from touched paths, size and Ward proximity. This replaces uniform review.
  Done when: reviewer tokens per lane fall at least 3x with no rise in post-merge reverts over 200 lanes.

- **Replay history to calibrate any new reviewer** — FEATURE — value 4 — effort M — risk low — category: calibration
  Why: the open questions are "which lanes are local-safe" and "which chore runs as isolated jurors first". A harness replays 390 past diffs against a candidate reviewer (local 27B, merged-lens session, tiered router) and scores it against recorded findings and later reverts. Review is the best first juror chore, because it already has labelled history. This replaces trust-by-hunch with a measured pass rate.
  Done when: a report shows precision and recall per lens and per model, and rollout is blocked below a stored bar.

- **Require adversary findings to be failing tests** — FEATURE — value 4 — effort M — risk med — category: adversary
  Why: disputed or speculative findings cost fix rounds and rival reads. A finding in the adversary or edge lens counts as MEDIUM+ only if it ships a test that fails on the diff and passes on the proposed patch. Anything else is logged as a note and never opens a round. This replaces prose severity arguments.
  Done when: false-positive MEDIUM+ findings (those the builder disputes and the lead sides with) fall to near zero over 100 lanes.

- **Plan round 0: lint criteria and split by review cost** — FEATURE — value 4 — effort M — risk low — category: plan review
  Why: briefs over 16k chars land first time only 48% of the time. Before a builder starts, the diff lenses run on PLANS.json. Each `verify` command must fail on base, and the brief size is estimated. Oversized plans are auto-split into lanes under 8k chars. This replaces refused-plan re-planning by the lead.
  Done when: no lane launches with a verify command that already passes on base, and the share of briefs over 16k falls under 5%.

- **Wild: land optimistically and review after the merge** — FEATURE — value 5 — effort L — risk high — category: optimistic merge
  Why (wild): verify already bisects and reverts culprits. For tier-0 and tier-1 lanes, merge on green gates immediately and review asynchronously against the attestation. A bad finding becomes an auto-revert plus a fix lane. This removes the pre-merge review wait for most lanes.
  Done when: tier-0 lanes land within 5 min of builder return, with a revert rate no higher than today's.

- **Wild: the next builder on the same files reviews the previous diff** — FEATURE — value 3 — effort M — risk med — category: free review
  Why (wild): that builder already has the files loaded in context. Its brief gets an attached "review debt" list of unreviewed diffs that touch its files, and it logs findings into the ledger. This replaces a cold reviewer's context load, which is the dominant reviewer cost.
  Done when: for 30 lanes, builder-side reviews agree with the panel on at least 70% of MEDIUM+ findings at under 10% of the tokens.

- **Wild: review hook and guard changes as a golden-traffic behavior diff** — FEATURE — value 4 — effort L — risk med — category: behavior diff
  Why (wild): the self-gate hook bench runs for minutes per commit, and reviewers reading guard code is where credential and state-write follow-ups keep arising. Record a corpus of real tool calls with their allow/deny outcomes. Replay it on base and on the diff, and show reviewers only the changed outcomes. A newly allowed credential path fails the lane without a lens.
  Done when: a seeded guard weakening is caught by the replay with no model read, and the replay takes under 20 s.

- **Wild: three cheap jurors vote, and only splits escalate** — FEATURE — value 4 — effort M — risk med — category: jurors
  Why (wild): the LAN box's free models make juries cheap. Three isolated local jurors review each diff. Unanimous OK on tier 1 goes through, and splits escalate to one Claude reviewer holding only the disputed findings. This replaces a Claude read on every lane.
  Done when: Claude review tokens fall 5x and the jurors' agreement with Claude on a 100-lane replay is at least 90%.

Next question: What fraction of the 1.64 review rounds comes from findings the builder could have prevented from the lens text alone, as against ones that need a cross-file or cross-lane view?
Next question: What cost of a wrongly merged low-risk lane (revert, lost time, user trust) will the user accept in exchange for optimistic merge?
