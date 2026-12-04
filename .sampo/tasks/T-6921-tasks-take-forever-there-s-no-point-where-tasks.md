---
id: T-6921
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: self
created: 2026-11-26T15:31:48Z
updated: 2026-12-03T18:42:58Z
explore: true
asked: derived
confirm: true
---
# "tasks take forever, there's no point where tasks get reclassified or merged together,…
## Raw request
> "tasks take forever, there's no point where tasks get reclassified or merged together, everything becomes a task, even small, that has to do the whole process, instead of being added to other ones"
> (fm second session: "tasks take forever, there's no point where tasks get reclassified or merged together, everything becomes a task, even small, that has to do the whole process, instead of being added to other ones" — "Ceremony profile per task kind" and the batched runner task only partly touch this. Nothing listed…)
## Interpretation
Reading 1 (chosen): the open queue has no automatic point where work is merged or re-sized. Today related items batch only when a person runs sampo batch --suggest --apply, or when lane brief --ready batches planned S tasks that name the same files (T-5478); the discovered and followup fold (T-4743) never touches the user's own captures; and a task keeps the tier it was captured with until someone runs task set. So a small ask becomes its own task with the whole process. Add one queue sweep that (a) batches related not-started items into one host through the existing _make_batch, and (b) re-tiers a not-started M task down to S when its plan is small (at most 2 concrete scope files, at most 3 steps, no dependency, not explore or confirm), logging the reason on the brief, and run it where the night already runs tidy --apply so it happens without a person. Reading 2 (ruled out): fold a new user capture into an open task at capture time, because it hides the user's ask inside another task before anyone has read it (T-4743 deliberately exempts the user's own captures); merging stays a reversible batch (sampo batch HOST --drop) that keeps every member's criteria. Not in scope: Jeff classification (T-7027), the lean S ceremony profile (T-1266, deferred), lane stage timings (T-5495).
## Assumptions (confidence)
## Acceptance criteria
- [ ] sampo tidy --apply makes one batch host from three related not-started captured tasks of one type, each member keeps its criteria and is marked batched_in the host, and a dry run lists the group without changing anything; explore, confirm, started and already-batched items are left alone — verify with `python3 plugin/tests/run.py test_queue_sweep -k batch_related`
- [ ] sampo tidy --apply re-tiers a not-started M task with at most 2 concrete scope files, at most 3 steps and no dependency to S, logs 'reclassified M to S' with the reason on the brief, and leaves an M task with 3+ scope files, a dependency, an explore or confirm flag, or an active lane alone — verify with `python3 plugin/tests/run.py test_queue_sweep -k retier_down`
- [ ] the sweep is idempotent (a second --apply changes nothing), a host past lanes.OWN_CAP is split or its members stay tasks of their own, and the night's tidy run includes the sweep — verify with `python3 plugin/tests/run.py test_queue_sweep -k idempotent_and_night`
## Non-goals
## Approach (options → choice → why)
Option 1: add tidy._sweep_queue(p, briefs, apply, actions) called from tidy.check_project: related_groups(briefs) split under the cap by cli._split_batch and made with cli._make_batch(held=True) under c.lock, plus a retier-down finding that sets tier=S with a logged 'reclassified M to S: <why>' line (the task_set event already feeds louhi.noise_ceiling); dry run lists both, --apply performs them; likely outcome: one seam reusing every existing batch guard, reversible, and the night already runs tidy. Option 2: use-what-exists: just run sampo batch --suggest --apply from the night and add nothing else; likely outcome: merging happens, but a task that is M by capture and S by plan still pays M ceremony, which is half of the complaint. Option 3: do-less: print a Next hint when the inbox holds 3+ related items; fails if: it is already printed today (core.next_action adds 'or sampo batch ...') and the user's complaint is that nothing acts on it. Option 4: fold at capture time inside sampo capture; fails if: the user's own ask is hidden inside an unrelated task and the existing batch gate (explore, confirm, evidence) is bypassed. Choice 1 (75%): the sweep reuses related_groups, _split_batch and _make_batch, so no new merge semantics, history stays (batched_in, drop), and the retier rule is small and logged.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write plugin/tests/test_queue_sweep.py first (red), in the style of test_tidy.py: three related captured FIX tasks batch under --apply and only list under a dry run; excluded items stay; an S-sized M task is re-tiered with a log line and a larger or dependent or explore M task is not; a second --apply is a no-op; the night's tidy argv includes the sweep  <- CURRENT
2. [ ] Add tidy._sweep_queue (batch_related and retier_down findings, auto=True, apply under c.lock through cli._make_batch(held=True) and cli.mutate task_set), call it from tidy.check_project, and make sure night.py's tidy --apply compost run reaches it (a lanes-only run keeps skipping it)
3. [ ] CHANGELOG line, docs/map entry for tidy.py, and one line in the tidy help text naming the two sweeps; capture as follow-ups: a re-tier up on outgrowing (already hinted in next_action) and the ceremony profile per kind (T-1266)
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T15:31:48Z created
- 2026-12-03T18:42:38Z set tier=M
## Follow-ups captured
