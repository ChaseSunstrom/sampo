# Brainstorm — lens: one-shot lanes (first-pass correctness by construction)

- **Pre-stage the co-change closure as failing stubs** — FEATURE — value 5 — effort M — risk low — category: first-pass
  Why: close-gate refusals (~49 hand closes), pinned-inventory reds (T-6024) and missing docs-impact or smoke targets are files the builder didn't know to touch. Assumption: git history plus the existing pin/inventory files give a usable co-change map.
  Done when: `sampo lane brief` lists the closure for any touched file, the builder branch starts with empty, red stubs for each, and hand closes for "missing artifact" reasons drop to 0 over 50 lanes.

- **Fence the builder's write tool to the predicted scope** — FEATURE — value 4 — effort M — risk med — category: scope
  Why: conflicts gave up 18 times today, and fix rounds often touch files the plan never named. Assumption: the edit hook can see the lane's scope.
  Done when: a write outside scope plus its closure is refused with the exact `expand-scope <file> <reason>` call, and each expansion is logged. Conflict give-ups per day are measured against today's 18.

- **Retrieve the nearest landed sibling lane as the brief's exemplar** — FEATURE — value 5 — effort M — risk low — category: brief quality
  Why: this answers the earlier question about a diff-addressable index. Briefs ≤8k chars land first time 93% of the time, which suggests concrete context is what drives one-shots. Assumption: most lanes resemble a past one by file and kind.
  Done when: for 20 sampled lanes the brief embeds the diff of the closest accepted lane (same files and kind, trunk-applicable), and the first-pass rate of the exemplar arm beats the control arm.

- **Let builders abstain in their first turns** — FEATURE — value 4 — effort S — risk low — category: waste
  Why: builders average 778k tokens per lane, and lanes that need a split or an answer burn most of that before anyone learns it. Assumption: the builder can recognise this early.
  Done when: a builder can end its run with a typed `ABSTAIN: split|ask|stale` before its 10th tool call, the pilot routes it without a lead turn, and abstain-lane tokens come in under 15% of the median.

- **Stamp briefs with base hashes and re-render at launch** — FIX — value 3 — effort S — risk low — category: staleness
  Why: lanes wait behind trains and verifies, so briefs go stale, and 67.5 min median done→landed implies long queues. Assumption: stale assumptions cause some of the 1.64 rounds per lane.
  Done when: launch compares each cited file's hash with trunk, re-renders on drift, and the count of re-renders is on the Board.

- **Land a verified-clean undo patch with every lane** — FEATURE — value 4 — effort M — risk med — category: land speed — wild
  Why: post-merge verify bisects and reverts culprits, and 264 merges sat unverified for over 30 min. A pre-proven undo makes revert a ref operation, so land can trust green evidence and verify can lag safely. Assumption: the land gate accepts the undo as the safety net.
  Done when: every landed lane has an undo patch that applied cleanly against the merged tip, and a forced red-culprit drill reverts in under 60 s without a resolver.

- **Run a cheat-implementation check on the acceptance criteria** — FEATURE — value 5 — effort M — risk low — category: criteria strength — wild
  Why: reviewers find missed behaviour after the builder passes its own criteria, so the criteria are too weak. A cold cheap model gets only the criteria and writes the laziest diff that passes them. If that diff succeeds, the criteria are tightened before any builder launches.
  Done when: on 30 historical lanes that needed a fix round, the cheat check flags at least 40% of them pre-build.

- **Require assumptions as checkable predicates** — FEATURE — value 4 — effort M — risk low — category: report contract — wild
  Why: reviewers spend tokens re-verifying "no other caller", "function exists" and "path expanded", and lens ASKs such as T-6019's unexpanded `~` are exactly this class. Builders submit a list like `no_callers(fn)` or `fails_closed(x)`, a script checks each one, and the reviewer sees only predicates that fail or can't be encoded.
  Done when: submit refuses an unchecked predicate list, and reviewer tokens per lane fall at least 20% on lanes that include one.

- **Run a per-surface hostile corpus in builder tests** — FEATURE — value 4 — effort M — risk low — category: security / quality
  Why: T-6019, T-6025 and T-6028 are recurring shapes: unexpanded `~`, fail-open fallbacks, "first cut kept forever", double headers. The security lens is already wanted in round 1. Each surface type (guard, parser, ledger) carries a standing input corpus the builder's tests must run.
  Done when: a lane touching a registered surface cannot submit without the corpus passing, and the security lens's round-1 findings on those lanes drop by at least 50%.

- **Stress new tests at author time** — FEATURE — value 4 — effort S — risk low — category: test quality
  Why: test CPU is 69.5 CPU-s per landed lane, flaky or order-dependent tests become blame fights at land, and T-6024 was a hermeticity red. Assumption: a few reruns are cheaper than one bad land.
  Done when: new or changed test files run 3x shuffled, in parallel and with the real `HOME` unreachable inside the builder loop, and post-land reds attributable to new tests drop to near 0.

- **Measure scope-prediction divergence as the ambiguity score** — FEATURE — value 3 — effort S — risk low — category: brief quality
  Why: the comprehension probe is binary and subjective. Two independent cheap predictions of the touched-file set are numeric. High Jaccard distance means the brief is ambiguous, so split or sharpen it before building.
  Done when: Jaccard distance is logged per lane, and its correlation with fix rounds over 100 lanes is reported. A low correlation kills the idea.

- **Rebase and re-verify as the builder's last step** — FEATURE — value 4 — effort M — risk med — category: conflicts
  Why: 18 resolver give-ups, many on lanes that sat behind a train. A builder that rebases onto the current trunk tip and re-runs verify at submit resolves conflicts with full context, instead of a resolver arriving cold. Assumption: the trunk tip can be read cheaply at submit.
  Done when: resolver invocations per 100 lanes fall by at least half, with submit-time rebase cost under 5% of builder tokens.

- **Make one-shot the lane's only success state** — FEATURE — value 5 — effort L — risk med — category: pipeline shape
  Why: today's flat 1.5M tokens per lane and 1.64 rounds suggest incremental fixes don't move the number. Every lane that needs a fix round files a `why-not-one-shot` record naming the stage that could have prevented it, drawn from a closed set. Assumption: the closed set stays small, around 8 classes.
  Done when: each fix round carries a class, and a weekly report ranks classes by tokens wasted, with the top class addressed first.

- **Wild: let the first failing review round write the next lane's tests** — FEATURE — value 4 — effort M — risk med — category: learning loop — wild
  Why: a finding that becomes a standing test pins that class permanently, and a reviewer-authored test is cheaper to verify than prose. Assumption: findings can be encoded as tests more than half the time.
  Done when: at least half of the MEDIUM+ findings in a week arrive as a failing test, and the same finding never appears twice.

Next question: Which of the roughly eight fix-round causes accounts for the most wasted tokens today, and is that measurement available before any of these ideas ships?
Next question: Does the builder have a cheap way to see the same hook and guard behaviour the pilot and land gates enforce, so it can fail early inside its own worktree?
