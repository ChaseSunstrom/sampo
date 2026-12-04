---
id: T-4335
type: FEATURE
tier: XL
status: planned
priority: normal
scope: []
depends_on: [T-4333, T-5313, T-5314, T-5315, T-5316, T-5317, T-5318, T-5319, T-5320]
source: user
created: 2026-11-11T16:55:59Z
updated: 2026-11-26T01:50:49Z
parent: T-4237
inferred_deps: [T-4208]
inferred_why: T-4208: named in its request
batched_in: T-6733
---
# Operations
## Raw request
> Milestone m4 of T-4237 (PROGRAMME 6 Ward and ops: safe without friction, private, always current): Operations. Outcome: the other boxes, their disks, keys and pauses are watched and repaired by Sampo itself, with every pause owned (T-4208, T-4209, T-4217, T-4218)
## Interpretation
the other boxes, their disks, keys and pauses are watched and repaired by Sampo itself, with every pause owned (T-4208, T-4209, T-4217, T-4218)
This milestone is part of T-4237's Design: its own full plan (Design, Breakdown, Integration) is written when it starts: sampo big plan T-4335.
## Assumptions (confidence)
## Acceptance criteria
- [ ] the other boxes, their disks, keys and pauses are watched and repaired by Sampo itself, with every pause owned (T-4208, T-4209, T-4217, T-4218)
- [ ] each added box's reach, key, disk and pause are read over the user's own ssh into a record refreshed when older than ten minutes, shown by sampo conductor remote and a doctor boxes line, with a refused key, an unreachable box and a box with no Sampo named apart (test_boxes)
- [ ] keys are watched: a secrets file others can read is named and tightened to owner-only by sampo doctor --fix, and an unset key_env, a backend answering 401 or 403 and a box refusing the ssh key are named without any value (test_keys)
- [ ] every pause has an owner and a lift: sampo pause on --until TIME lifts itself then, an agent's pause without a time lifts after sixty minutes, the user's stays until they lift it, and sampo pause names owner and lift (test_pause_until)
- [ ] a disk at fail is repaired by Sampo itself: here the Stop sweep starts tidy's closed-lane reclaim at most once an hour; a box at fail runs its own tidy or the repair command the user registered for it, checked by the stored-command guard first (test_disk_repair)
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write the full plan: sampo big plan T-4335, then sampo big check T-4335  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-11T16:55:59Z created
- 2026-11-18T20:58:50Z big plan: skeleton written (Design, Breakdown, Integration)
- 2026-11-18T21:04:09Z slice: T-4209 builder contract requires prove + lane accept lists close refusals; T-4217 next/replan/STATE lead with top concern; T-4218 fold carries kind, hold skips applied steers (existing S tasks, planned with criteria; T-4208 already built, see T-3371 tests). lane brief refused by host load, retry
- 2026-11-19T05:25:30Z big plan: skeleton written (Design, Breakdown, Integration)
- 2026-11-19T06:13:47Z big expand: c1=T-5313, c2=T-5314, c3=T-5315, c4=T-5316, c5=T-5317, c6=T-5318, c7=T-5319, c8=T-5320
- 2026-11-19T06:24:06Z expanded by the milestone planner workflow: c1=T-5313 c2=T-5314 c3=T-5315 c4=T-5316 c5=T-5317 c6=T-5318 c7=T-5319 c8=T-5320; cross-milestone file clashes ordered T-4336 first (owns the measure registry), then by milestone number
- 2026-11-26T01:50:49Z batched into T-6733
## Follow-ups captured
## Design
note: finished, Sampo watches this machine and every box the user added, and repairs what it can unasked: each box reach, key, disk and pause are read every ten minutes, a full disk is reclaimed here and on the box, a key that stops working is named precisely (tightened when its file is too open), and every pause names who set it and when it lifts, lifting itself at that time.
decision: the boxes are the conductor remotes (bus.remotes(), added with sampo conductor remote add NAME TARGET [FM_PATH]); no second registry. FM_PATH none marks a box with no Sampo, whose disk alone is read with df over ssh.
decision: no new module: box health lives in bus.py beside remotes, refresh and fleet, and the key watch in models.py beside secrets_path, secret_pairs and _key. A new module owes an fm shim, a MASTER.md bullet and a docs/map line (the gatemap.predict docs rule), and MASTER.md with files-lib-1 to 3 is being rewritten by the T-3516 lane.
interface: a box reports itself through its own sampo conductor --json, which gains a box field: that machine disk (lanes.disk_usage and lanes.disk_level) and pause (c.pause_info()); one ssh call per refresh, never synchronous on a hook path; an older box without the field reads disk not reported.
interface: the box health record is kept beside its fleet tile (bus remote-NAME.json gains reach, disk, pause, at); bus.box_health(name) reads it, bus.box_stale(name) is true past BOX_S (600 s) and starts the detached refresh fleet() already uses, bus.box_line(name) is its one line.
interface: bus.ssh_reason(returncode, stderr) classifies an ssh outcome: ok, key refused (Permission denied publickey), host key changed (Host key verification failed), no sampo (exit 127), unreachable (anything else, a timeout included).
decision: every box uses the lanes.disk_level levels (fail under 5 GB, warn under 10 percent or 40 GB); no new thresholds.
interface: models.key_check() names the secrets file (models.secrets_path) present but readable by others or owned by another user, which models.secret_pairs ignores silently today; a configured profile whose key_env is unset; a profile whose last answer was HTTP 401 or 403 (models.note_refused, called from complete and embed). The doctor keys line (doctor.check_keys) adds each box whose record reads key refused. Names and statuses only, never a value.
decision: the one key repair Sampo makes is tightening the secrets file to owner-only under sampo doctor --fix, and only when the user owns it; a login or a new key stays the user one to make, named with its one step.
interface: the pause flag owner record gains until (UTC ISO time, or absent); c.pause_info() returns it, c.pause_line() names it, and c.panicked() reads a pause past its until as lifted, removing the flag once and logging pause_off by expiry.
decision: every pause has an owner and a lift: sampo pause on --until TIME sets one; an agent pause without --until lifts after PAUSE_AGENT_LIFT_MIN (60) minutes; the user pause without a time stays until they lift it; an agent never loosens a user pause (the T-4190 rules stand).
decision: a box pause is lifted only by the Sampo on that box (its own expiry); nothing here runs sampo pause off over ssh, which would skip the guard there.
decision: the local reclaim is a selfcheck action (T-4118: selfcheck.act runs a Hit action detached at nice 19 from the Stop sweep and the hourly tick, logs self_act, and the tick refuses while paused); act gains a stamp-first rule (its state written before the spawn; no write, no start, so a full disk cannot start one every sweep) and a Hit may carry its own backoff (disk_low: 3600 s).
decision: a box repair runs detached through sampo conductor remote repair NAME (remote words, no new parser choice), at most once an hour per box with its stamp written first, and logs box_repair naming the box, what ran and the free space before.
interface: a box at disk fail is repaired by its own sampo tidy --apply --lanes-only over ssh (what sampo night runs), or, for a box with no Sampo, by the repair command the user registered with sampo conductor remote set NAME repair CMD, passed through cli.guard_stored when it is stored and again before every run.
decision: the Stop sweep keeps the records fresh: a selfcheck box check calls bus.box_stale for each box (a detached refresh past ten minutes) and asks for the repair of a box at disk fail; doctor and sampo conductor remote read the records only.
decision: nothing private leaves the machine: box targets, hosts and repair commands live only in Sampo state; tests put a stub ssh on PATH and never reach a real host.
relied on: T-4208 (built: a bare lease drop releases only the callers own, bus.py cmd_lease drop branch, test_claims.test_drop_releases_only_the_callers_leases_and_force_names_a_foreign_one; the task itself is still captured and can be closed as done by T-3371).
relied on: T-4209 (a FIX builder contract requires prove and lane accept lists what the close will refuse), T-4217 (next, replan and STATE lead with the top concern), T-4218 (the concern stop hold skips steers already applied): each active, not yet merged.
relied on: T-4190 (done: the pause records who set it, test_pause_owner), T-4543 (done: disk pressure in doctor and on the Next line, test_disk_pressure, selfcheck.disk_low), T-4601 (done: each project own pause), T-4118 (done: self-checks act through selfcheck.act).
note: T-4165 (pause --until lifts itself) is exactly what c2 delivers: adopt it into c2. T-4003 (captured: nothing watched a box free space) is delivered by c1 and c8: adopt it. T-4598 stays apart: its rule spans sessions, jobs and services that hold no Sampo pause flag, and c2 delivers only its sampo pause part.
note: not duplicates: T-4311 (Other machines within a minute, planned) reads the same registry (bus.remotes) to push a landed head and edits bus.watch, adding no box record; T-3540 (lane) names closed-task lanes in sampo next and adds its own selfcheck check (71 lines, a small merge beside c4 and c8), starting no reclaim.
risk: an agent pause now lifts after sixty minutes where it stayed before; the user pause is unchanged. Rollback: revert c2.
## Breakdown
[c1] Box health record: each added box reach, disk and pause read over ssh, refreshed past ten minutes
type: FEATURE
tier: M
files: plugin/lib/sampo/bus.py, plugin/tests/test_boxes.py
covers: 2
criterion: a stub ssh on PATH answering with a box field, a publickey refusal, a host key failure, exit 127 and a timeout gives five health records named apart (ok, key refused, host key changed, no sampo, unreachable); a box added with FM_PATH none reads its disk from df -Pk; an older box answering without the box field reads disk not reported; bus.box_stale is true only past ten minutes and then starts one detached refresh :: python3 plugin/tests/run.py test_boxes
step: failing tests: a stub ssh script on PATH per outcome, a fixture state folder and a stand-in for the detached start
step: bus.ssh_reason; the box field in sampo conductor --json (lanes.disk_usage, lanes.disk_level, c.pause_info); refresh stores reach, disk, pause and at in remote-NAME.json; the df -Pk probe for FM_PATH none; bus.box_health and bus.box_stale with BOX_S 600

[c2] Every pause owned with its lift: sampo pause on --until, and an agent pause lifts itself
type: FEATURE
tier: M
files: plugin/lib/sampo/core.py, plugin/lib/sampo/cli.py, plugin/tests/test_pause_until.py
covers: 4
criterion: with FOREMAN_NOW pinned, a pause with --until lifts at that time whoever set it, an agent pause without --until lifts after sixty minutes, the user pause without a time stays on, an agent never shortens a user pause, each lift is logged as pause_off by expiry, and the bare sampo pause names owner and lift :: python3 plugin/tests/run.py test_pause_until
step: failing tests with FOREMAN_NOW pinned over a fixture state folder; adopt T-4165 into this child
step: the owner record gains until; set_panic(until=) keeps the never-looser rule; pause_info returns until; panicked() reads an expired pause as lifted and removes the flag once
step: sampo pause on --until TIME (HH:MM local, +NNm or ISO); pause_line names the lift time; the bare sampo pause names owner and lift for the machine pause and each project own

[c3] Keys read: the secrets file, each profile key_env and refused answers, never a value
type: FEATURE
tier: M
files: plugin/lib/sampo/models.py, plugin/tests/test_keys.py
covers: 3
criterion: models.key_check names a secrets file others can read or another user owns, a configured profile whose key_env is unset, and a profile whose stub http.server on loopback (no model) answered 401 or 403, recorded through models.note_refused from complete and embed; a later answer that is neither clears it; no key value appears in any line or JSON :: python3 plugin/tests/run.py test_keys
step: failing tests with a temporary SAMPO_SECRETS file, a fixture models.json and a loopback stub answering 401, then 403, then 200
step: models.key_check and models.note_refused (a small state file of profile name, status and time; names and statuses only)

[c4] Local disk reclaimed: at disk fail the Stop sweep starts the closed-lane tidy, at most once an hour
type: FEATURE
tier: S
files: plugin/lib/sampo/selfcheck.py, plugin/tests/test_disk_repair.py
covers: 5
criterion: with FOREMAN_DISK_FREE pinned under 5 GB, selfcheck.act with a stand-in spawn starts one sampo tidy --apply --lanes-only for disk_low and logs self_act; a second act within the hour starts none; none starts when the act state cannot be written or at warn or ok; the existing act and disk_low tests still pass :: python3 plugin/tests/run.py test_disk_repair test_selfcheck test_disk_pressure
step: failing tests over selfcheck.act with a stand-in spawn, a pinned FOREMAN_DISK_FREE and a read-only state folder for the no-stamp case
step: act writes its acted stamp before it spawns and starts nothing when that write fails; Hit takes an optional backoff; disk_low returns its Hit with the tidy action and a 3600 s backoff

[c5] Box health shown: sampo conductor remote and the doctor boxes line
type: FEATURE
tier: S
files: plugin/lib/sampo/bus.py, plugin/lib/sampo/doctor.py, plugin/tests/test_boxes.py
after: c1
covers: 2
criterion: sampo conductor remote names each box with its one health line (reach, disk free and level, pause owner and lift, age) and a box never read says not read yet; the doctor boxes line reads the records only (a stub ssh that records its calls is never called), fails on a box at disk fail, warns on a refused key, an unreachable box or a record older than an hour, and passes with no box added :: python3 plugin/tests/run.py test_boxes
step: failing tests over seeded remote-NAME.json records
step: bus.box_line and its use in the conductor remote listing (text and --json); doctor check_boxes registered with the other doctor checks

[c6] Keys shown and tightened: the doctor keys line and sampo doctor --fix
type: FEATURE
tier: S
files: plugin/lib/sampo/doctor.py, plugin/tests/test_keys.py
after: c3, c5
covers: 3
criterion: the doctor keys line lists the models.key_check findings and each box whose record reads key refused, by name and status only; sampo doctor --fix sets a secrets file the user owns to 600 and says so, leaves one another user owns untouched and named, and the line passes once nothing is found; no key value appears in the output :: python3 plugin/tests/run.py test_keys
step: failing tests with a 644 secrets file, seeded box records and a stand-in owner for the other-user case
step: doctor check_keys and its --fix repair (chmod 600 only when the user owns the file); a login or a new key named with its one step

[c7] Box repair command: registered by the user, judged by the guard, run over ssh
type: FEATURE
tier: M
files: plugin/lib/sampo/bus.py, plugin/tests/test_box_repair.py
after: c5
covers: 5
criterion: sampo conductor remote set NAME repair CMD stores the command only once cli.guard_stored passes it and shows it in sampo conductor remote; sampo conductor remote repair NAME runs sampo tidy --apply --lanes-only on that box over a stub ssh (with no NAME, each box whose record is at disk fail), or for a box with no Sampo its stored command after cli.guard_stored passes it again; a command the guard refuses is named and never run; a second repair of the same box within the hour starts nothing, and none starts when its stamp cannot be written; each run logs box_repair with the box name, what ran and the free space before :: python3 plugin/tests/run.py test_box_repair
step: failing tests with a stub ssh on PATH that records its argv, and a stored command the guard refuses
step: the remote set and remote repair words in cmd_conductor (no new parser choice), the guard call at store and at run, the per-box hourly stamp written first, the box_repair ledger line

[c8] Stop sweep: box records refreshed every ten minutes, a box at disk fail repaired
type: FEATURE
tier: S
files: plugin/lib/sampo/selfcheck.py, plugin/tests/test_disk_repair.py
after: c4, c7
covers: 2, 5
criterion: a sweep starts one detached refresh for each box record past ten minutes and none for a fresh one; a box record at disk fail gives a Hit whose action is sampo conductor remote repair (every box at fail, each under its own hourly stamp), a box whose record says paused is named and not repaired, and the Next line names the box and its free space :: python3 plugin/tests/run.py test_disk_repair
step: failing tests over seeded box records with a stand-in spawn
step: a box_disk check in selfcheck CHECKS beside disk_low, calling bus.box_stale per box and returning the repair Hit
## Integration
criterion: the ops parts and the fixes this milestone carries hold together: box health and its surfaces, keys, pause lifts and owners, local and box disk repair, disk pressure, self-check actions, lease drops, the concern hold and order, and lane accept :: python3 plugin/tests/run.py test_boxes test_keys test_pause_until test_disk_repair test_box_repair test_pause_owner test_panic test_disk_pressure test_selfcheck test_claims test_concerns_hold test_concerns_order test_lane_accept_audit
covers: 1
## Children
c1 → T-5313  Box health record: each added box reach, disk and pause rea…  (block 3f7aeb10)
c2 → T-5314  Every pause owned with its lift: sampo pause on --until, an…  (block 085790f4)
c3 → T-5315  Keys read: the secrets file, each profile key_env and refus…  (block 7a664200)
c4 → T-5316  Local disk reclaimed: at disk fail the Stop sweep starts th…  (block 0f10d70a)
c5 → T-5317  Box health shown: sampo conductor remote and the doctor box…  (block 0ed98d60)
c6 → T-5318  Keys shown and tightened: the doctor keys line and sampo do…  (block 96f67e6d)
c7 → T-5319  Box repair command: registered by the user, judged by the g…  (block cfb17d51)
c8 → T-5320  Stop sweep: box records refreshed every ten minutes, a box …  (block 8d8faa3c)
