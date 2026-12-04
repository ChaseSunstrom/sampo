---
id: T-4117
type: FEATURE
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-10T14:37:02Z
updated: 2026-11-26T01:49:24Z
steer_method_rate: 0.218
batched_in: T-6598
---
# Train the models locally on this PC, using the JARVIS Sampo session data as the training…
## Raw request
> refreshno, I meant training on the JARVIS sampo session, train the models on this PC, also, how are we going to make it so this works on every project right away, and doesn't need to run forever to classify tasks in new projects and what not
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- Train the models locally on this PC, using the JARVIS Sampo session data as the training source. Do the training yourself (build the data pipeline, run it, save the artifacts) rather than describing how to do it.
- Keep all session data and trained weights on this machine. Don't upload transcripts, datasets or checkpoints to any outside service, hub or API without the user's explicit grant. Before any training run, check the GPU, disk and time it will use, and stay inside the machine's limits.
- Build the training set from the session records: task text, project context, the label or outcome of each task, and what the harness actually did. Dedupe it, strip secrets and personal details, and hold out a validation split by project and by time so the measured accuracy reflects unseen projects.
- Make the trained models work on any project from the first run, with no per-project warmup. Classification must rely on project-independent signals (task wording, the kind of change, file types, tool use, and the repo's own manifests and structure), not on memorized project names or paths.
- A new project must never need a long-running or always-on process to learn it. Inference is a short, one-shot call that returns a task class and a confidence score, with a cheap heuristic fallback when the model is absent or unsure. Cold start must finish in seconds.
- Learning from a new project is incremental and optional: record outcomes as they happen, and fold them in through a short scheduled or on-demand retrain. Never use an always-running trainer or classifier daemon.
- Package it as one repeatable entry point (a command or script), so a fresh project picks up the shipped model automatically with no manual setup.
- Prove it works before calling it done: report accuracy on the held-out projects, compare it with the no-model baseline, and test cold-start latency and behavior on at least one project the models never saw. Report failures and skipped steps plainly.
- Version the trained artifacts alongside their data snapshot, config and metrics. Make rollback a single step, and never overwrite the previous working model without keeping a copy.
- Update the docs and any config the change touches: how to retrain, where the data and models live, how a new project gets classified, and what the known limits are.
- Answer the "how do we make it work everywhere" question with a concrete recommendation and implement it. Don't give a survey of options.
- Ask before anything outward-facing, destructive or irreversible: publishing models or data, deleting existing models or sessions, or spending beyond the local machine's resources.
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
- 2026-11-10T14:37:02Z created
- 2026-11-26T01:49:24Z batched into T-6598
## Follow-ups captured
