---
id: T-4495
type: FEATURE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-12T16:18:22Z
updated: 2026-11-29T22:18:18Z
steer_method_rate: 0.218
done_in: T-6680
---
# When testing or evaluating Sampo, cover every stage where a local model can be used, not…
## Raw request
> Are you also testing the local model writing the plan? etc.? and you can use the smaller local models on this machine along with the 27b one
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- When testing or evaluating Sampo, cover every stage where a local model can be used, not only the one being discussed. That includes writing the plan, proving or verifying, finishing, summarizing and any other step the harness delegates. Don't stop at the stage that was named first.
- Treat "the local model writing the plan" as an explicit test target. Run it on real planning tasks and check the plans for completeness, concreteness, correct scope, and whether they can be executed and verified.
- Use the 27b local model and the smaller local models already installed on this machine. Discover them by listing what the local runtime actually serves. Don't assume names or sizes.
- Test each stage with more than one model size, for example the 27b against each smaller model, on the same inputs. Compare results side by side. Don't swap in one model and call that a test.
- Record each run so it can be checked. Note which model played which role, the input, the output, pass or fail with the evidence, and anything skipped or failing to load. Report failures and skipped combinations plainly.
- Act on this. Run the tests and report the results instead of only answering whether they could be run. Answer the original question directly: say which stages were and weren't tested.
- Keep the testing local. Don't download or pull new models, install software, or call paid or external model APIs without the user's explicit grant. Only models already on the machine are covered by this permission.
- Don't modify, delete or overwrite the user's project files, model files or configs as part of testing. Use fresh scratch directories for outputs, and look at a target before replacing anything.
- Watch resources. Run the 27b and the smaller models in a way that won't exhaust memory or GPU, and run them one at a time if they won't fit together. Report if a model couldn't run for that reason.
- When the tests are done, summarize which model is good enough for which role, with the evidence, and recommend a default assignment.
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
- 2026-11-12T16:18:22Z created
- 2026-11-26T01:50:22Z batched into T-6680
- 2026-11-29T22:18:18Z done in T-6680 (batch)
## Follow-ups captured
