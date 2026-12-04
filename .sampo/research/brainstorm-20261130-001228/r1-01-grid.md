# Brainstorm — lens: grid

- **Charge each lead turn to the lane it acted on** — FIX — value 5 — effort S — risk low — category: cost attribution
  Why: Cell lead × ledger × wrong. `cost.py` per_lane charges each lead reply to every lane open at the time, so long-lived lanes absorb lead spend (T-3843 USD 487, T-2981 USD 270). Assumption: each lead turn can name its target lane from the tool call it makes.
  Done when: on a replayed week, per-lane USD sums to total priced spend within 1%, and no turn that named lane A is charged to lane B.

- **Key close audits by tree hash, not commit time** — FIX — value 5 — effort S — risk low — category: close audits
  Why: Cell reviewer × CLI × wrong. "Audits predate the lane tip" caused 876 refusals and 896 h. Freshness uses the tip's commit time, so a no-op commit voids a valid audit of an identical tree.
  Done when: a commit that leaves the tree unchanged keeps the existing audit, and a test shows a real edit after the audit still forces a re-audit.

- **Sweep a whole class as one train of disjoint lanes** — FEATURE — value 5 — effort M — risk med — category: batch work
  Why: Cell lead × headless run × slow. The steer asks for huge batch tasks that land in one train within hours. Today a class fix is filed per instance (T-8636 only lists the sites). Assumption: the import graph can partition a rename or class sweep into file sets with no overlap.
  Done when: a 40-file rename on a scratch repo lands in one train in under 3 h, with no two lanes editing the same file.

- **Expire tool grants with the lane that asked for them** — SECURITY — value 3 — effort S — risk low — category: grants
  Why: Cell sub-agent × CLI × unsafe. The publish grant is spent on use, but sub-agent tool sets and ask grants can outlive the lane that requested them.
  Done when: a grant issued to lane X is refused for lane Y and for lane X after its close, verified by a test.

- **Answer each finding item by item in fix rounds** — FIX — value 4 — effort S — risk low — category: fix rounds
  Why: Cell fixer × headless run × unclear. 723 of 955 fix rounds were followed by another changes_asked, and the fixer receives findings as prose. Each finding becomes a numbered item that must be answered with a hunk or "not applicable: reason".
  Done when: a round with an unanswered item is rejected before any reviewer model call is spent.

- **Stop reviews from timing out into exceptions; return partial verdicts** — FIX — value 3 — effort S — risk low — category: pilot outcomes
  Why: Cell reviewer × headless run × slow. 1,623 of 1,859 pilot reviews ended as exception outcomes, and a timed-out lens currently counts as a lost run. Assumption: most lenses return usable findings before the limit.
  Done when: a timed-out lens returns its findings tagged partial, and the outcome is never classed as an exception.

- **Answer scout questions by commit and reuse the answer** — PERFORMANCE — value 3 — effort S — risk low — category: scout cache
  Why: Cell scout × headless run × slow. Scouts, research and card writers record no USD and rerun the same questions across lanes. Repeated raw reads are rare, so the saving is in answers, not file reads.
  Done when: a second lane asking the same question about the same commit gets the cached answer at zero model tokens.

- **Show the top cost line on every receipt** — UI — value 3 — effort S — risk low — category: cost clarity
  Why: Cell user × web UI × unclear. Receipts show totals, but the user cannot see which line drove the cost. Assumption: each priced row already carries a role and lane id.
  Done when: every landed receipt names its largest cost line and that line's share of the total.

- **Wild: Plant known-bad diffs in every review week and score each lens** — FEATURE — value 4 — effort M — risk low — category: review quality
  Why: Cell reviewer × unattended run × wrong. The question "is any cold reviewer checked against a known-bad diff?" has no answer in the pack. Planted diffs, built by a tool-less child, would give a signal the pipeline did not author.
  Done when: each week's planted diff is either caught by each lens or the lens is flagged on the Board.

- **Wild: Prefetch the lead's next reads in a side session** — PERFORMANCE — value 3 — effort L — risk med — category: lead reads
  Why: Cell lead × CLI × slow. 19,273 of 20,934 lead turns were started by a tool result, and each re-reads about 130k of context. A cheap side session could predict the next read targets from the last tool output and stage them as a delta. Assumption: the hit rate is high enough to pay for the side session.
  Done when: on a replayed session, lead cache-read tokens per turn fall by 20% and no turn waits on the prefetch.

Cells left empty: watch, car and voice surfaces (the pack names no evidence for them). Site × builder (the site is published from Genesis, not built by lanes). Shell prompt × reviewer (reviewers never run there). Phone view × reviewer (the phone view is read-only and shows verdicts only).

Next question: Which cells does the pack's failure data show for the headless runner without the lead, and do those runs record a lane id on every paid call?
Next question: Does any reviewer get a known-bad diff with a known answer during a normal week, and if none does, who chooses the planted cases?
