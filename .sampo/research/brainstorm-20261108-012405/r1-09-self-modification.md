# Brainstorm — lens: self-modification

Most of the obvious self-modification angles already appear in "Ideas so far", so these are second-order or specific to the pack's evidence. Each is marked with what it adds. Their value ratings are my own estimates.

- **Diff the host's changelog against Sampo's stated premises** — FEATURE — value 4 — effort M — risk low — category: self-maintenance
  Why: on 2026-11-08 Claude Code dropped its 5-hour window, and SESSION_K's rationale and value changed (2 → 4) only because the user said so. Existing ideas register assumptions with probes, but none triggers on the host version changing.
  Done when: a fake Claude Code version bump with a changelog line mentioning "usage window" files a task naming every constant and doc with a `premise:` tag matching that phrase.

- **Tell a running session what changed since it started** — FEATURE — value 4 — effort S — risk low — category: session sync
  Why: parlor's session (started 2026-11-07) never listed readme-visuals, and its plugin was still named `foreman`. Existing ideas detect stale sessions but never tell the session.
  Done when: a session started before a skill landed gets a one-line injection on its next prompt listing the new skill or rename, and no repeat afterwards.

- **Ablate one Kalevala step per round** — FEATURE — value 4 — effort M — risk med — category: process engine
  Why: the user steered that the process itself must self-improve, and T-3843 has drift, review, sweep and critique steps with no evidence any of them earns its spend. A designated step is skipped for one round and the round's filed and merged counts are compared against its neighbours.
  Done when: `sampo scorecard` prints a per-step "skipped-round delta" and flags a step whose skip changed nothing across 3 rounds.

- **Reallocate tower spend by merged-survival per dollar** — FEATURE — value 4 — effort M — risk med — category: spend
  Why: T-3843 notes the spend cap bounds spend between share checks, and towers with sessions that file nothing still draw a full share. Assumption: per-tower dollars are already booked.
  Done when: with two towers where one's merged work survives 7 days and the other's doesn't, the next round gives the first a larger K share, and the change is logged.

- **Shadow-offer drafted skills before they go resident** — FEATURE — value 3 — effort M — risk low — category: skills
  Why: T-3859 drafts skills from repeated procedures unasked. A bad draft adds resident tokens, and the user's lean-context complaint (~70% of tokens are cache reads) says that matters. A draft is logged as "would have offered" over replay and a week of live prompts before its pointer appears.
  Done when: a draft with fewer than N correct would-offer hits never becomes resident, and the hit table is viewable.

- **Prove reach from a real session trace after each self-edit merge** — FEATURE — value 3 — effort M — risk low — category: reach
  Why: the standing rule is that every capability must be called by a real session path. The existing reach check is static (verb named in missions versus session paths), so it can't see an edit that is reachable on paper but never fires.
  Done when: 7 days after a merge, `sampo genesis check` lists new verbs with zero live invocations and files one removal-or-wire task per verb.

- **Apply a self-edit to a copy of the live state first** — SECURITY — value 4 — effort M — risk low — category: migration safety
  Why: `sampo update` runs migrations (T-3874), and the folder/home rename (`~/.claude/foreman` → `sampo`) is a state move. A rehearsal on a snapshot catches a migration that corrupts real history.
  Done when: update's dry run applies the migration to a temp copy of `~/.claude/sampo`, runs `sampo doctor` against it, and refuses on any new warning.

- **Canary-tag self-edit commits so the live server can name its own staleness** — FIX — value 3 — effort S — risk low — category: hot reload
  Why: sampo-live.service served stale code for hours after T-3659 and T-3662 merged. The page footer shows the running commit versus HEAD and a "restart pending" chip.
  Done when: after a merge touching the server, the page shows "running abc123, HEAD def456" within one poll and clears after re-exec.

- **Wild: let the user drop a one-line wish and get the smallest self-edit plus its blast radius** — FEATURE — value 3 — effort L — risk med — category: wish well
  Why: the user's asks are large batches with the need behind them unstated, so Sampo previews the minimal edit, the files it touches and what it could break, then waits for yes. Assumption: the blast-radius estimator is reliable enough to show.
  Done when: `sampo wish "<text>"` prints a patch preview, a blast list and an undo command, and changes nothing until confirmed.

- **Wild: run a "year-ahead" self-review where a cold child reads only the commit log and writes the process Sampo should have adopted** — FEATURE — value 3 — effort M — risk low — category: foresight
  Why: it targets the gap between the user's "knowing everything" steer and the tower's reactive loop. The output is a ranked list of process changes, each with the commits that motivate it.
  Done when: running it on the last 100 commits yields at least 3 proposals, each citing real commit ids.

- **Wild: keep a "self-edit regret" jar filled by the user's own hand-edits to Sampo's output** — FEATURE — value 3 — effort M — risk low — category: feedback
  Why: T-3857 to T-3867 show the user listing the hand-work (merge-train triage, close-prep) Sampo should have done. Every manual fix to a landed edit becomes a labelled example of what the edit missed.
  Done when: a hand fix within 3 days of a self-edit merge is auto-linked to that edit, and the scorecard shows a regret rate per edit class.

- **Gate tower-written docs on a cold-read restore test** — CLEAN — value 2 — effort S — risk low — category: docs
  Why: MASTER.md was updated for Kalevala's session steps (T-3843). The test is whether a cold child can predict the right command from the doc alone.
  Done when: five questions generated from the diff are answered correctly from the new MASTER.md section, or the task doesn't close.

Next question: which of the user's own hand-fixes since the rename were avoidable by an edit Sampo already had the facts to make?
Next question: what is the smallest set of files the tower must never touch unattended, and is that set machine-enforced rather than listed in prose?
