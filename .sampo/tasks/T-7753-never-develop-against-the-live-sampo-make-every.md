---
id: T-7753
type: FEATURE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-28T21:34:05Z
updated: 2026-11-30T10:56:37Z
asked: derived
steer_method_rate: 0.218
done_in: T-8323
---
# Never develop against the live Sampo. Make every change, including Sampo's work on…
## Raw request
> and maybe instead of using the live sampo version of all work, have a copy of it that gets worked on instead, so we can have an always working version or something, and then move over new changes and such when everything is verified working? I am not sure'
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- Never develop against the live Sampo. Make every change, including Sampo's work on itself, in a separate development copy, and leave the running version untouched and usable throughout.
- Keep the development copy fully isolated, with its own code, state, config, ports, processes and data, so that building, testing or breaking it cannot affect the live version.
- Move changes from the copy to the live version only after verification passes on the exact revision being promoted: build, the full test suite, and an actual run of the copy that exercises the changed behaviour. Failed, skipped or unrun checks block promotion.
- Make promotion a single repeatable step that records which revision went live, handles work in progress and state or format changes safely, and checks the live version's health afterwards.
- Always keep the last known good version, with a tested way to roll back to it, and roll back if the promoted version fails its health check.
- Put any urgent fix made directly to the live version behind the user's explicit grant, and bring it back into the development copy at once so the two do not silently diverge.
- The user was unsure ("maybe", "I am not sure"), so first assess the current setup and propose the design, with its benefits, costs and a recommendation. Building the separation without changing the live version may follow, but switching over how the live version runs or is updated, or any destructi…
- Cover the new workflow with tests and docs: how to set up the copy, verify, promote and roll back. Measure that the live version stays working while the copy is changed or broken.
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
- 2026-11-28T21:34:05Z created
- 2026-11-29T23:25:57Z batched into T-8323
- 2026-11-30T10:56:37Z done in T-8323 (batch)
## Follow-ups captured
