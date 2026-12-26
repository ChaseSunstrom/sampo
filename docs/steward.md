# Steward

Steward uses local CPU classifiers and deterministic checks. Start with
`sampo steward status` to see which heads have data and how they performed.
Add `--json` for machine-readable results. An empty score means there was
no usable holdout.

## Inspect and train

- `sampo steward classify TITLE` estimates type and tier. A new project
  uses a shared intake model when available, then keyword priors. Local
  history gains weight as more tasks finish.
- `sampo steward head` lists the trained classifiers and their choices.
- `sampo steward labels` counts training outcomes. Filter with
  `--use lead-triage` or `--use audit-LENS --lens edge`. Counts include
  archived tasks. A skipped unreadable brief contributes no label.
- `sampo steward train` updates local weights. `sampo steward train --shared`
  explicitly builds shared intake weights in machine state from eligible
  histories. Sensitive, opted-out and fixture projects are excluded.
- `sampo steward retrain` shows the background training threshold and
  progress. Background training respects the background switch, host
  pressure and project opt-outs.
- `sampo steward dup` lists similarity and fold candidates among open tasks.
  Review candidates before folding any work.
- `sampo steward stall` reports unusually quiet tasks and sessions from
  event gaps. Use `--top` to limit the list.
- `sampo steward gate ID` previews extra review lenses. A recommendation
  can add review only after a local win and a cited lens decision. The
  required review floor stays in force.

## Decisions

| Head | What the label represents |
| --- | --- |
| `intake-type` | Task type at close |
| `intake-tier` | Shipped size where recorded, then scope or filed tier |
| `lead-triage` | Real or noise from finder outcomes, including drops and reverts |
| `dedupe` | Same request from a duplicate drop or fold |
| `audit-intent`, `audit-adversary`, `audit-edge` | Whether that review lens found a fix |
| `audit-operator`, `audit-maintainer`, `audit-design` | Whether that review lens found a fix |

`sampo find --rank` shows the local triage guess beside the precision rule.
All findings stay visible. The first 20 keep their paired shadow records.
A missing or unrelated model abstains.

## Score without deploying

`sampo steward exam` trains temporary heads on earlier outcomes and tests
on the newest fifth. Tied timestamps stay together. An abstention uses the
baseline. Intake uses the untagged intake rule. Audit heads compare with
skipping the extra lens. Triage compares with the finder's own precision (the
rule `sampo find --rank` mutes a finder by) and dedupe with the title rule of
`sampo capture`. A capture kept with `--anyway` counts as two different
requests. The triage head holds a lead back only with a decision on file and
a newest exam that beats the rule on at least 20 held-out leads.

`sampo steward exam --shared` also scores intake across eligible local
projects. It reads up to 500 recent outcome events per project from the last
4 MiB of its active ledger, across at most 12 projects. Louhi holds out each
project. The cold-start comparison takes the first 20 eligible closes in
each retained sample and trains on other projects' earlier data. If there
is no earlier training pool, that project contributes no cold-start cases.
Only the requesting project's exam and benchmark records are written.

A `model-live` decision for the specific Steward intake use must cite the
latest matching exam. Live intake also requires matching weights and wins
on the time split, leave-one-project-out check and cold-start comparison.
A later `model-shadow` decision returns the use to shadow. The exam never
writes either decision. A Steward-only request falls back to its rule
without consulting a provider.

`sampo measure steward-ms` reports the median across exams of each exam's
slowest head median in milliseconds. `sampo measure steward-heldout` uses
the lowest scored head accuracy per exam. An empty exam contributes no
measurement. Review each head's test count and baseline in
`sampo steward status --json` before comparing projects.
