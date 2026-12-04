---
id: T-4126
type: FEATURE
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-10T14:43:26Z
updated: 2026-11-26T01:49:37Z
steer_method_rate: 0.218
batched_in: T-6615
---
# Do not hardwire periodic, maintenance or background work (consolidation, cleanup,…
## Raw request
> why does everything have to be nightly, what if the user only has sessions open during the day and whastever
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- Do not hardwire periodic, maintenance or background work (consolidation, cleanup, indexing, reports, syncs, any "nightly" job) to a fixed overnight or off-hours clock time. Assume the machine or session may only be running during the day, or at irregular times.
- Trigger such work from events the user's own usage produces: session start, session end, an idle period, a threshold (N sessions, size or age of data) or an explicit command. Use a clock schedule only as one optional trigger among these.
- Make every scheduled job catch up. On the next opportunity (session start or any wake-up), check when the job last ran successfully and run it if its interval has elapsed. A missed run must never be silently skipped.
- Record last-run time and outcome durably (a state file or equivalent) so the catch-up check is a concrete comparison against stored timestamps, not a guess.
- Keep the cadence (interval, trigger type, time window) configurable. Choose defaults that work for a daytime-only user, and don't assume an always-on machine, a fixed timezone or off-hours availability.
- Run background work so it never blocks, slows or interrupts an active session. Defer it, run it in the background or yield to the user if they are mid-task, and make it safe to interrupt and resume.
- Make jobs idempotent and safe to run twice or run late, so overlapping triggers (a timer plus a session-start check) cannot double-apply or corrupt state. Use a lock or last-run guard.
- When you find existing "nightly" assumptions, sweep every surface: code, scheduler and cron entries, config defaults, tests, docs, comments, log and UI text, and rename or rewrite them to match the actual trigger. Don't fix one spot and leave the others.
- Add tests that simulate a daytime-only user. Cover several days with sessions only between working hours and no overnight run, and assert that the work still happens via catch-up and that it runs once per interval.
- Document the trigger model and the catch-up behavior, and state the default cadence and how to change it.
- Act on this directly in the code and config rather than only explaining the tradeoff. Anything outward-facing, destructive or irreversible that a job does (deleting data, sending, publishing, spending) stays behind the user's explicit grant, whatever the trigger.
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
- 2026-11-10T14:43:26Z created
- 2026-11-26T01:49:37Z batched into T-6615
## Follow-ups captured
