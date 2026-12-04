---
id: T-4112
type: FEATURE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-10T14:20:15Z
updated: 2026-11-30T02:45:28Z
steer_method_rate: 0.218
done_in: T-6656
---
# Don't limit the solution to a classification model. Treat classification as one option…
## Raw request
> and it doesn't need to just be a classification model
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- Don't limit the solution to a classification model. Treat classification as one option among several when choosing an approach, and pick the model type that fits the problem.
- Before settling on an approach, consider the other families that could serve the goal: regression, ranking, retrieval or embedding-based search, clustering, anomaly detection, sequence or generative models, LLM prompting or fine-tuning, and non-ML rules or heuristics.
- Choose on evidence. Name the candidates considered, say why the chosen one fits the task, data and constraints, and say why the others were set aside.
- Apply this to every surface the choice touches: data preparation and labels, training or inference code, the evaluation metrics (don't default to accuracy or F1 if the model isn't a classifier), tests, configs, docs and naming.
- Where existing code, names, interfaces or docs assume a classifier (a "classifier" module, label-only outputs, class-based metrics), generalize them to match the chosen model type instead of working around them.
- Check the result with a measure that fits the model type, such as an error metric, ranking quality, retrieval recall or output quality, and report it faithfully, including when a simpler or non-ML baseline does as well.
- Act on this directly. Make the choice, state it briefly and proceed, and only ask when the options differ materially in cost, risk or scope.
- Keep outward, costly or irreversible steps behind the user's grant. That includes paid API or training runs, uploading data to external services, and deleting or overwriting existing models or artifacts.
## Assumptions (confidence)
## Acceptance criteria
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-10T14:20:15Z created
- 2026-11-26T01:50:08Z batched into T-6656
- 2026-11-30T02:45:28Z done in T-6656 (batch)
## Follow-ups captured
