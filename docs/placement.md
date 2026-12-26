# Where a captured request goes

Run `sampo capture "FIX: Restore the timeline labels" --json` to see the
decision in `placed`. A typed tag and an explicit `--tier` take precedence.
Sampo decides the type before it estimates the size. Placement then uses
the time left in the same budget.

| Verdict | What happens |
| --- | --- |
| `new` | Sampo files a separate task. |
| `join` | A related open task can receive a step with the new ID. A small repeat of the same type can instead go directly on the host log, without a new ID. |
| `merge` | A matching task of the same type is open. A near duplicate can be refused. Use `--anyway` to keep both. |
| `duplicate` | Completed work looks similar. Compare the two before deciding whether the new task is needed. |
| `child` | A live decision can fold the request into an eligible open big task. The fold rechecks the parent and the captured brief. |

Use `--new` to keep work separate even when the placement suggests a join.
A merge or duplicate suggestion alone never closes a task.

## Read the evidence

The JSON reply and the capture event carry the same `placed` record. The
brief log summarizes the decisions, reasons and rounded probabilities.

- `type` and `tier` give the selected `choice`. The `place` decision gives
  `where` and `target`. A new request has no target.
- Each decision names its `backend`, `probability` and `reason`. The record
  repeats the placement fields at the top level for older readers.
- Where available, `rule` records the original answer. The optional `model`
  records its choice, backend, probability and whether it `cleared` the bar.
- `new` holds the filed task ID, `step` the exact added step and `next`
  the suggested follow-up when applicable.

## How placement goes live

`placebench.adopt` requires a saved, graded capture-place exam. It compares
the model's lower confidence bound with rule accuracy on the same resolved
cases. The model must beat the rule on at least the configured minimum
sample size. Child outcomes are excluded from this comparison. The decision
cites the exam. A later measured loss with enough cases returns the use to
shadow.

During capture only eligible local backends can answer placement. A missing
backend, expired deadline, low confidence or sensitive project leaves the
rule in charge. Intake type and tier have separate live decisions.
